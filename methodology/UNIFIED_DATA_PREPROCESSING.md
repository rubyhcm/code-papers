# Phương Pháp Xử Lý Dữ Liệu Đầu Vào Chung

> **Mục đích:** Thiết lập pipeline tiền xử lý dữ liệu thống nhất cho 3 phương pháp (LightAD, LogFormer, LogRAG) đảm bảo so sánh công bằng  
> **Căn cứ:** Phân tích source code gốc + Đề cương luận văn (S01.QuiTrinh.Mẫu 2_De cuong LVThS.md)  
> **Ngày tạo:** 2026-12-01  
> **Trạng thái:** 🎯 DEFINITIVE

---

## 📋 Tổng Quan

### Thách Thức Hiện Tại
Mỗi paper sử dụng pipeline tiền xử lý khác nhau:

| Paper | HDFS Preprocessing | BGL Preprocessing | Vector Representation |
|-------|-------------------|-------------------|----------------------|
| **LightAD** | Block grouping → Event count vector | 20s sliding window → Event count | Sparse count vector |
| **LogFormer** | Block grouping → DistilBERT embeddings | 20s fixed window → DistilBERT embeddings | Dense embedding (768-dim) |
| **LogRAG** | N/A (không test HDFS) | 30-min window → BERT embeddings + DeepSVDD | Dense embedding + anomaly score |

### Giải Pháp Thống Nhất
Xây dựng **preprocessing pipeline 4 giai đoạn** cho cả 3 phương pháp:

```
Raw Logs → [1] Parsing → [2] Grouping → [3] Splitting → [4] Vectorization
            (Drain)      (Session)     (Train/Val/Test)  (Method-specific)
```

**Điểm mấu chốt:**
- Giai đoạn 1-3: **CHUNG** cho cả 3 phương pháp
- Giai đoạn 4: **Riêng biệt** theo yêu cầu từng phương pháp

---

## 🔧 Pipeline Chi Tiết

### Giai Đoạn 1: Log Parsing (CHUNG)

**Công cụ:** Drain (He et al., ICWS 2017)  
**Mục đích:** Chuyển log thô → event templates có cấu trúc

#### Cấu hình Drain cho HDFS_v1

```python
# Drain config for HDFS
log_format = '<Date> <Time> <Pid> <Level> <Component>: <Content>'

regex_patterns = [
    r'blk_(|-)[0-9]+',                                    # Block ID
    r'(/|)([0-9]+\.){3}[0-9]+(:[0-9]+|)(:|)',            # IP address
    r'(?<=[^A-Za-z0-9])(\-?\+?\d+)(?=[^A-Za-z0-9])|[0-9]+$',  # Numbers
]

depth = 4            # Fixed tree depth
similarity_threshold = 0.5

parser = Drain.LogParser(
    log_format=log_format,
    indir='data/raw/',
    outdir='data/parsed/',
    depth=depth,
    st=similarity_threshold,
    rex=regex_patterns
)
parser.parse('HDFS_v1.log')
```

**Output:** `HDFS_v1.log_structured.csv` với các cột:
- `LineId`: ID dòng log
- `Date`, `Time`, `Pid`, `Level`, `Component`: Metadata
- `Content`: Nội dung log gốc
- `EventId`: ID template (E1, E2, ...)
- `EventTemplate`: Template sau khi trừu tượng hóa
- `ParameterList`: Các tham số biến thiên

#### Cấu hình Drain cho BGL

```python
# Drain config for BGL
log_format = '<Label> <Id> <Date> <Code1> <Time> <Code2> <Component1> <Component2> <Level> <Content>'

regex_patterns = [
    r'(0x)[0-9a-fA-F]+',              # Hex values
    r'\d+\.\d+\.\d+\.\d+',            # IP address
    r'\d+',                            # Numbers
]

depth = 4
similarity_threshold = 0.5

parser = Drain.LogParser(
    log_format=log_format,
    indir='data/raw/',
    outdir='data/parsed/',
    depth=depth,
    st=similarity_threshold,
    rex=regex_patterns
)
parser.parse('BGL.log')
```

**Output:** `BGL.log_structured.csv`

**Lý do chọn Drain:**
- Hiệu suất cao (xử lý triệu dòng/giây)
- Không cần training (online parsing)
- Được cả 3 paper sử dụng hoặc tương thích

---

### Giai Đoạn 2: Session Grouping (CHUNG)

Nhóm các dòng log thành sessions/blocks để phát hiện collective anomalies.

#### Cho HDFS_v1: Block-based Grouping

```python
import pandas as pd
import re

# Load parsed logs
df = pd.read_csv('data/parsed/HDFS_v1.log_structured.csv')

# Extract BlockId from ParameterList
def extract_block_id(param_list):
    """
    Extract BlockId from parameter list
    Example: ['blk_-1608999687919862906'] → 'blk_-1608999687919862906'
    """
    r1 = re.compile('^blk_-?[0-9]+')
    r2 = re.compile('.*blk_-?[0-9]+')
    
    params = ast.literal_eval(param_list)
    blk_id = list(filter(r1.match, params))
    
    if len(blk_id) == 0:
        # Fallback: search in full string
        matched = list(filter(r2.match, params))
        if matched:
            blk_id = matched[0].split(' ')[-1]
        else:
            return None
    else:
        blk_id = blk_id[0].split(' ')[0]
    
    return blk_id

df['BlockId'] = df['ParameterList'].apply(extract_block_id)
df = df.dropna(subset=['BlockId'])  # Remove logs without BlockId

# Load labels
labels = pd.read_csv('data/raw/anomaly_label.csv')
# Labels format: BlockId, Label (Normal/Anomaly)

# Merge with labels
df = df.merge(labels, on='BlockId', how='left')
df['Label'] = df['Label'].fillna('Normal')

# Group by BlockId: each block = one session
sessions = []
for block_id, group in df.groupby('BlockId'):
    sessions.append({
        'BlockId': block_id,
        'EventSequence': group['EventTemplate'].tolist(),
        'EventIds': group['EventId'].tolist(),
        'Label': 'Anomaly' if group['Label'].iloc[0] == 'Anomaly' else 'Normal',
        'NumEvents': len(group)
    })

sessions_df = pd.DataFrame(sessions)
print(f"Total sessions: {len(sessions_df)}")
print(f"Anomaly rate: {(sessions_df['Label']=='Anomaly').mean():.2%}")

# Save
sessions_df.to_csv('data/processed/hdfs_sessions.csv', index=False)
```

**Output statistics (expected):**
- Total blocks: ~575,061
- Anomaly rate: ~2.93% (16,838 anomalous blocks)
- Avg events/block: ~25-30 events

#### Cho BGL: Time-window Grouping

```python
import pandas as pd
from datetime import datetime, timedelta

# Load parsed logs
df = pd.read_csv('data/parsed/BGL.log_structured.csv')

# Parse timestamp
df['Timestamp'] = pd.to_datetime(
    df['Date'] + ' ' + df['Time'],
    format='%Y-%m-%d %H:%M:%S'
)
df = df.sort_values('Timestamp').reset_index(drop=True)

# Sliding window parameters
WINDOW_SIZE = 20  # seconds
STEP_SIZE = 10    # seconds (50% overlap)

# Create windows
windows = []
start_time = df['Timestamp'].min()
end_time = df['Timestamp'].max()
current_time = start_time

window_id = 0
while current_time < end_time:
    window_end = current_time + timedelta(seconds=WINDOW_SIZE)
    
    # Get logs in this window
    mask = (df['Timestamp'] >= current_time) & (df['Timestamp'] < window_end)
    window_logs = df[mask]
    
    if len(window_logs) > 0:
        # Window is anomalous if ANY log has Label != '-'
        is_anomaly = (window_logs['Label'] != '-').any()
        
        windows.append({
            'WindowId': window_id,
            'StartTime': current_time,
            'EndTime': window_end,
            'EventSequence': window_logs['EventTemplate'].tolist(),
            'EventIds': window_logs['EventId'].tolist(),
            'Label': 'Anomaly' if is_anomaly else 'Normal',
            'NumEvents': len(window_logs)
        })
        
        window_id += 1
    
    current_time += timedelta(seconds=STEP_SIZE)

windows_df = pd.DataFrame(windows)
print(f"Total windows: {len(windows_df)}")
print(f"Anomaly rate: {(windows_df['Label']=='Anomaly').mean():.2%}")

# Save
windows_df.to_csv('data/processed/bgl_windows.csv', index=False)
```

**Output statistics (expected):**
- Total windows: ~86,000-90,000
- Anomaly rate: ~6-8%
- Avg events/window: ~40-60 events

---

### Giai Đoạn 3: Data Splitting (CHUNG)

Chia train/validation/test đảm bảo không có data leakage.

#### HDFS_v1: 80/10/10 Stratified Random Split

```python
from sklearn.model_selection import train_test_split
import numpy as np

# Load sessions
sessions_df = pd.read_csv('data/processed/hdfs_sessions.csv')

# Stratified split by label
train_sessions, temp_sessions = train_test_split(
    sessions_df,
    test_size=0.2,
    stratify=sessions_df['Label'],
    random_state=42
)

val_sessions, test_sessions = train_test_split(
    temp_sessions,
    test_size=0.5,
    stratify=temp_sessions['Label'],
    random_state=42
)

print(f"Train: {len(train_sessions)} sessions ({(train_sessions['Label']=='Anomaly').mean():.2%} anomaly)")
print(f"Val:   {len(val_sessions)} sessions ({(val_sessions['Label']=='Anomaly').mean():.2%} anomaly)")
print(f"Test:  {len(test_sessions)} sessions ({(test_sessions['Label']=='Anomaly').mean():.2%} anomaly)")

# Save splits
train_sessions.to_csv('data/splits/hdfs_train.csv', index=False)
val_sessions.to_csv('data/splits/hdfs_val.csv', index=False)
test_sessions.to_csv('data/splits/hdfs_test.csv', index=False)

# Verify no overlap
train_ids = set(train_sessions['BlockId'])
val_ids = set(val_sessions['BlockId'])
test_ids = set(test_sessions['BlockId'])

assert len(train_ids & val_ids) == 0, "Train/Val overlap detected!"
assert len(train_ids & test_ids) == 0, "Train/Test overlap detected!"
assert len(val_ids & test_ids) == 0, "Val/Test overlap detected!"
print("✓ No data leakage between splits")
```

**Expected split sizes:**
- Train: 460,049 blocks (80.0%) — ~2.93% anomaly
- Val: 57,506 blocks (10.0%) — ~2.93% anomaly
- Test: 57,506 blocks (10.0%) — ~2.93% anomaly

#### BGL: 70/15/15 Chronological Split

```python
import pandas as pd

# Load windows
windows_df = pd.read_csv('data/processed/bgl_windows.csv')

# Chronological split (NO shuffle)
n_total = len(windows_df)
n_train = int(0.7 * n_total)
n_val = int(0.15 * n_total)

train_windows = windows_df.iloc[:n_train]
val_windows = windows_df.iloc[n_train:n_train+n_val]
test_windows = windows_df.iloc[n_train+n_val:]

print(f"Train: {len(train_windows)} windows ({(train_windows['Label']=='Anomaly').mean():.2%} anomaly)")
print(f"Val:   {len(val_windows)} windows ({(val_windows['Label']=='Anomaly').mean():.2%} anomaly)")
print(f"Test:  {len(test_windows)} windows ({(test_windows['Label']=='Anomaly').mean():.2%} anomaly)")

# Save splits
train_windows.to_csv('data/splits/bgl_train.csv', index=False)
val_windows.to_csv('data/splits/bgl_val.csv', index=False)
test_windows.to_csv('data/splits/bgl_test.csv', index=False)

# Verify temporal ordering
assert train_windows['StartTime'].max() <= val_windows['StartTime'].min()
assert val_windows['StartTime'].max() <= test_windows['StartTime'].min()
print("✓ Temporal ordering verified")
```

**Expected split sizes:**
- Train: ~60,000 windows (70%) — ~8-9% anomaly
- Val: ~13,000 windows (15%) — ~6-7% anomaly
- Test: ~13,000 windows (15%) — ~5-6% anomaly

**Lưu ý:** Tỷ lệ anomaly giảm dần theo thời gian (temporal drift)

---

### Giai Đoạn 4: Vectorization (RIÊNG BIỆT)

Mỗi phương pháp có cách biểu diễn vector khác nhau.

#### 4A. LightAD: Event Count Vector

**Input:** `EventSequence` từ sessions/windows  
**Output:** Sparse count vector

```python
import numpy as np
from sklearn.preprocessing import LabelEncoder

# Load train split
train_df = pd.read_csv('data/splits/hdfs_train.csv')

# Step 1: Build vocabulary from training set
all_events = []
for seq in train_df['EventSequence']:
    all_events.extend(eval(seq))  # Parse string list

unique_events = sorted(list(set(all_events)))
event_to_idx = {event: idx for idx, event in enumerate(unique_events)}
vocab_size = len(unique_events)

print(f"Vocabulary size: {vocab_size} unique events")

# Step 2: Vectorize sequences
def vectorize_sequence(event_seq, event_to_idx, vocab_size):
    """Convert event sequence to count vector"""
    vector = np.zeros(vocab_size, dtype=np.int32)
    for event in event_seq:
        if event in event_to_idx:
            vector[event_to_idx[event]] += 1
    return vector

X_train = []
y_train = []

for idx, row in train_df.iterrows():
    seq = eval(row['EventSequence'])
    vec = vectorize_sequence(seq, event_to_idx, vocab_size)
    X_train.append(vec)
    y_train.append(1 if row['Label'] == 'Anomaly' else 0)

X_train = np.array(X_train)
y_train = np.array(y_train)

print(f"X_train shape: {X_train.shape}")
print(f"y_train shape: {y_train.shape}")
print(f"Sparsity: {(X_train == 0).mean():.2%}")

# Save vectorized data
np.savez('data/vectors/hdfs_lightad_train.npz',
         X=X_train, y=y_train, 
         vocabulary=unique_events,
         event_to_idx=event_to_idx)
```

**Đặc điểm:**
- Sparse vector (90-95% zeros)
- Fast computation (no neural encoding)
- Loss of sequential order information

#### 4B. LogFormer: Semantic Embeddings

**Input:** `EventSequence` từ sessions/windows  
**Output:** Dense embedding matrix (seq_len × 768)

```python
import torch
from sentence_transformers import SentenceTransformer

# Load pre-trained model
device = 'cuda' if torch.cuda.is_available() else 'cpu'
model = SentenceTransformer('distilbert-base-nli-mean-tokens', device=device)

# Load train split
train_df = pd.read_csv('data/splits/hdfs_train.csv')

# Step 1: Encode all unique event templates
all_events = []
for seq in train_df['EventSequence']:
    all_events.extend(eval(seq))

unique_events = sorted(list(set(all_events)))
print(f"Encoding {len(unique_events)} unique templates...")

# Batch encoding for efficiency
batch_size = 256
embeddings = model.encode(unique_events, 
                          batch_size=batch_size,
                          show_progress_bar=True)

# Create lookup dictionary
event_to_embedding = dict(zip(unique_events, embeddings))

# Step 2: Vectorize sequences as embedding matrices
X_train = []
y_train = []
seq_lengths = []

for idx, row in train_df.iterrows():
    seq = eval(row['EventSequence'])
    
    # Convert sequence to embedding matrix
    seq_embeddings = []
    for event in seq:
        if event in event_to_embedding:
            seq_embeddings.append(event_to_embedding[event])
        else:
            # Out-of-vocabulary: encode on-the-fly
            seq_embeddings.append(model.encode(event))
    
    seq_embeddings = np.array(seq_embeddings)  # shape: (seq_len, 768)
    
    X_train.append(seq_embeddings)
    y_train.append(1 if row['Label'] == 'Anomaly' else 0)
    seq_lengths.append(len(seq))

# Save with variable-length sequences
np.savez('data/vectors/hdfs_logformer_train.npz',
         X=X_train,  # List of arrays
         y=np.array(y_train),
         seq_lengths=np.array(seq_lengths),
         event_to_embedding=event_to_embedding)

print(f"Saved {len(X_train)} sequences")
print(f"Avg sequence length: {np.mean(seq_lengths):.1f}")
print(f"Max sequence length: {np.max(seq_lengths)}")
```

**Đặc điểm:**
- Dense embeddings (768-dim per event)
- Preserves semantic similarity
- Variable-length sequences (need padding in dataloader)

#### 4C. LogRAG: Hybrid Representation

**Input:** `EventSequence` + `EventTemplate` text  
**Output:** Embeddings + anomaly scores (DeepSVDD)

```python
import torch
from transformers import BertTokenizer, BertModel

# Load BERT model
tokenizer = BertTokenizer.from_pretrained('bert-base-uncased')
bert_model = BertModel.from_pretrained('bert-base-uncased')
device = 'cuda' if torch.cuda.is_available() else 'cpu'
bert_model.to(device)
bert_model.eval()

# Load train split
train_df = pd.read_csv('data/splits/bgl_train.csv')

# Filter only normal samples for DeepSVDD training
train_normal = train_df[train_df['Label'] == 'Normal']

print(f"Training samples: {len(train_normal)} (all normal)")

# Step 1: Encode event sequences with BERT
def encode_sequence(event_seq, tokenizer, model, device):
    """Encode event sequence with BERT"""
    # Join events with [SEP] token
    text = ' [SEP] '.join(event_seq)
    
    # Tokenize
    inputs = tokenizer(text, 
                      return_tensors='pt',
                      truncation=True,
                      max_length=512,
                      padding='max_length')
    
    inputs = {k: v.to(device) for k, v in inputs.items()}
    
    # Get BERT embeddings
    with torch.no_grad():
        outputs = model(**inputs)
        # Use [CLS] token embedding
        cls_embedding = outputs.last_hidden_state[:, 0, :].cpu().numpy()
    
    return cls_embedding[0]

X_train = []
for idx, row in train_normal.iterrows():
    seq = eval(row['EventSequence'])
    embedding = encode_sequence(seq, tokenizer, bert_model, device)
    X_train.append(embedding)
    
    if (idx + 1) % 100 == 0:
        print(f"Encoded {idx+1}/{len(train_normal)} sequences")

X_train = np.array(X_train)

# Save for DeepSVDD training
np.savez('data/vectors/bgl_lograg_train.npz',
         X=X_train,
         metadata=train_normal[['WindowId', 'StartTime', 'EndTime']].values)

print(f"X_train shape: {X_train.shape}")
```

**Đặc điểm:**
- BERT embeddings (768-dim per sequence)
- Only normal samples for DeepSVDD training
- Preserves full text for RAG retrieval

---

## 📦 Unified Output Format

Để đảm bảo compatibility cho cả 3 phương pháp, lưu unified splits dưới format `.npz`:

### HDFS Split Format

```python
# hdfs_split.npz structure
{
    # Raw data (common for all methods)
    'train_sessions': [...],  # List of dicts with BlockId, EventSequence, Label
    'val_sessions': [...],
    'test_sessions': [...],
    
    # Metadata
    'vocabulary': [...],      # List of unique event templates
    'anomaly_rate_train': 0.0293,
    'anomaly_rate_val': 0.0293,
    'anomaly_rate_test': 0.0293,
    'split_method': 'stratified_random',
    'random_seed': 42,
    'split_date': '2026-12-01',
    
    # Method-specific vectors (optional, can be regenerated)
    'lightad_X_train': [...],  # Count vectors
    'logformer_X_train': [...], # Embedding matrices
}
```

### BGL Split Format

```python
# bgl_split.npz structure
{
    # Raw data
    'train_windows': [...],  # List of dicts with WindowId, EventSequence, Label
    'val_windows': [...],
    'test_windows': [...],
    
    # Metadata
    'vocabulary': [...],
    'window_size': 20,
    'step_size': 10,
    'anomaly_rate_train': 0.085,
    'anomaly_rate_val': 0.065,
    'anomaly_rate_test': 0.055,
    'split_method': 'chronological',
    'split_date': '2026-12-01',
}
```

---

## 🔄 Quy Trình Sử Dụng Trong Notebooks

### Notebook 01: LightAD

```python
# Load unified split
data = np.load('data/splits/hdfs_split.npz', allow_pickle=True)

train_sessions = data['train_sessions']
val_sessions = data['val_sessions']
test_sessions = data['test_sessions']
vocabulary = data['vocabulary']

# Vectorize with event counts
X_train, y_train = vectorize_lightad(train_sessions, vocabulary)
X_val, y_val = vectorize_lightad(val_sessions, vocabulary)
X_test, y_test = vectorize_lightad(test_sessions, vocabulary)

# Train models
knn_model = KNN(n_neighbors=1)
knn_model.fit(X_train, y_train)

# Tune threshold on validation set
thresholds = np.linspace(0, 1, 100)
best_f1 = 0
best_threshold = 0

for threshold in thresholds:
    y_pred_val = knn_model.predict_proba(X_val)[:, 1] > threshold
    f1 = f1_score(y_val, y_pred_val)
    if f1 > best_f1:
        best_f1 = f1
        best_threshold = threshold

# Final evaluation on test set
y_pred_test = knn_model.predict_proba(X_test)[:, 1] > best_threshold
print(classification_report(y_test, y_pred_test))
```

### Notebook 02: LogFormer

```python
# Load unified split
data = np.load('data/splits/hdfs_split.npz', allow_pickle=True)

train_sessions = data['train_sessions']
val_sessions = data['val_sessions']
test_sessions = data['test_sessions']

# Vectorize with DistilBERT embeddings
model = SentenceTransformer('distilbert-base-nli-mean-tokens')
X_train, y_train = vectorize_logformer(train_sessions, model)
X_val, y_val = vectorize_logformer(val_sessions, model)
X_test, y_test = vectorize_logformer(test_sessions, model)

# Create dataloaders with padding
train_loader = DataLoader(
    LogDataset(X_train, y_train, window_size=50),
    batch_size=32,
    shuffle=True
)

# Train with early stopping on validation set
transformer_model = LogFormerModel(...)
best_val_loss = float('inf')
patience = 5

for epoch in range(100):
    train_loss = train_epoch(transformer_model, train_loader)
    val_loss = validate(transformer_model, val_loader)
    
    if val_loss < best_val_loss:
        best_val_loss = val_loss
        save_checkpoint(transformer_model)
        patience_counter = 0
    else:
        patience_counter += 1
        if patience_counter >= patience:
            break

# Load best model and evaluate on test set
transformer_model.load_checkpoint()
test_metrics = evaluate(transformer_model, test_loader)
print(test_metrics)
```

### Notebook 03: LogRAG

```python
# Load unified split
data = np.load('data/splits/bgl_split.npz', allow_pickle=True)

train_windows = data['train_windows']
val_windows = data['val_windows']
test_windows = data['test_windows']

# Step 1: Train DeepSVDD on normal training samples
train_normal = [w for w in train_windows if w['Label'] == 'Normal']
X_train_normal = vectorize_lograg(train_normal, bert_model)

deepsvdd = DeepSVDD(...)
deepsvdd.train(X_train_normal)

# Step 2: Tune threshold on validation set
X_val = vectorize_lograg(val_windows, bert_model)
y_val = [1 if w['Label'] == 'Anomaly' else 0 for w in val_windows]

anomaly_scores_val = deepsvdd.predict_scores(X_val)

# Find best threshold
best_f1 = 0
best_threshold = 0

for threshold in np.percentile(anomaly_scores_val, range(70, 100)):
    y_pred_val = anomaly_scores_val > threshold
    f1 = f1_score(y_val, y_pred_val)
    if f1 > best_f1:
        best_f1 = f1
        best_threshold = threshold

# Step 3: RAG post-processing on test set
X_test = vectorize_lograg(test_windows, bert_model)
y_test = [1 if w['Label'] == 'Anomaly' else 0 for w in test_windows]

anomaly_scores_test = deepsvdd.predict_scores(X_test)
candidate_anomalies = test_windows[anomaly_scores_test > best_threshold]

# RAG verification with LLM
verified_anomalies = rag_postprocess(candidate_anomalies, llm_model)

# Final metrics
y_pred_test = compute_final_predictions(test_windows, verified_anomalies)
print(classification_report(y_test, y_pred_test))
```

---

## ✅ Checklist Xác Minh

### Trước khi chạy experiments:

- [ ] **Parsing:** Drain output có đúng format không? (EventId, EventTemplate)
- [ ] **Grouping:** HDFS có extract được BlockId không? BGL có đúng time window không?
- [ ] **Splitting:** 
  - [ ] HDFS: Train/Val/Test = 80/10/10 với tỷ lệ anomaly đều ~2.93%?
  - [ ] BGL: Train/Val/Test = 70/15/15 theo thứ tự thời gian?
  - [ ] Không có overlap giữa các splits?
- [ ] **Vectorization:**
  - [ ] LightAD: Count vector có đúng vocab size không?
  - [ ] LogFormer: Embeddings có đúng (seq_len, 768) không?
  - [ ] LogRAG: BERT encoding có lỗi OOM không?
- [ ] **Reproducibility:** Random seed = 42 ở mọi nơi?

### Sau khi chạy experiments:

- [ ] Kết quả có hợp lý không? (F1 > 0.8 cho HDFS, F1 > 0.6 cho BGL)
- [ ] Có data leakage không? (Test performance quá cao đáng ngờ?)
- [ ] Chi phí tính toán có trong giới hạn? (< 24h training trên Kaggle)

---

## 📚 Tham Khảo

**Source code gốc:**
1. LightAD: `utils.py` (naive_agg, load_and_split_hdfs, load_and_split)
2. LogFormer: `preprocess/preprocess_hdfs.py`, `preprocess/preprocess_bgl.py`
3. LogRAG: `utils/dataloader.py` (clean, load_log_tokens)

**Papers:**
1. He, P. et al. (2017). Drain: An Online Log Parsing Approach with Fixed Depth Tree. ICWS.
2. Yu, B. et al. (2024). Deep Learning or Classical Machine Learning? LightAD. ICSE.
3. Guo, H. et al. (2024). LogFormer: Pre-train and Tuning Pipeline. AAAI.
4. Jiang, C. et al. (2024). LogRAG: RAG-Enhanced LLM. ISSRE.

**Đề cương luận văn:**
- File: `S01.QuiTrinh.Mẫu 2_De cuong LVThS.md`
- Mục 4: Phương pháp thực hiện → Giao thức chia dữ liệu train/val/test

---

**Version:** 1.0  
**Author:** Ruby Nguyen  
**Last updated:** 2026-12-01
