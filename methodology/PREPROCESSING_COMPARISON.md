# So Sánh Phương Pháp Preprocessing Gốc của 3 Papers

> **Mục đích:** Phân tích chi tiết cách mỗi paper xử lý dữ liệu để hiểu rõ điểm khác biệt  
> **Căn cứ:** Phân tích source code gốc (LightAD/utils.py, LogFormer/preprocess/, LogRAG/utils/)  
> **Ngày:** 2026-12-01

---

## 📊 Tổng Quan So Sánh

| Khía Cạnh | LightAD | LogFormer | LogRAG |
|-----------|---------|-----------|--------|
| **Dataset tested** | HDFS, BGL, Spirit, TBird, Liberty | HDFS, BGL | BGL only |
| **Log parsing** | Manual regex | Drain | Drain (implicit) |
| **Grouping** | BlockId (HDFS), time window (BGL) | BlockId (HDFS), 20s window (BGL) | 30-min window (BGL) |
| **Vector representation** | Event count (sparse) | DistilBERT embedding (dense 768-dim) | BERT embedding + DeepSVDD |
| **Data split** | 80/20 random, 5 shuffles | 70/15/15 or 80/10/10 | 80/20 chronological |
| **Validation set** | ❌ None (fixed params) | ✅ Yes (early stopping) | △ 50 labeled samples |
| **Handle OOV events** | Ignore (use training vocab only) | Encode on-the-fly | Encode on-the-fly |
| **Deduplication** | Optional (--eliminate flag) | No | No |
| **Preprocessing time** | Tracked (reported in paper) | Not reported | Not reported |

---

## 🔍 Phân Tích Chi Tiết Từng Paper

### 1. LightAD (ICSE 2024)

#### Source Code: `LightAD/utils.py`

**Triết lý:** Lightweight preprocessing, focus on speed

#### HDFS Preprocessing

```python
# File: utils.py, class load_data, method load_and_split_hdfs()

# Step 1: Parse log lines
for line in lines:
    line = line.decode('utf-8')[:-2].split(' ')
    content = line[5:]  # Skip timestamp, pid, level, component
    
    # Extract BlockId
    for c in content:
        if c.startswith('blk_'):
            current_blk = c.strip('.')
    
    # Remove tokens containing digits
    new_content = []
    for c in content:
        flag = True
        for element in c:
            if element.isdigit():
                flag = False
                break
        if flag:
            new_content.append(c)
    
    # Store event template
    if new_content not in data_eliminated:
        data_eliminated.append(new_content)
    
    total_data[current_blk].append(new_content)
```

**Đặc điểm:**
- **Manual parsing:** Dùng regex đơn giản, không dùng Drain
- **Digit removal:** Loại bỏ toàn bộ token chứa số (aggressive)
- **Event templates:** Lưu dưới dạng list of tokens (không có EventId)

#### Vectorization: Event Count

```python
# File: utils.py, method naive_agg()

def naive_agg(self, data_eliminated, data_total):
    vec_data = []
    for data in data_total:
        temp_vector = [0]*len(data_eliminated)
        for d in data:
            vec_idx = data_eliminated.index(d)
            temp_vector[vec_idx] += 1  # Count occurrences
        vec_data.append(temp_vector)
    return vec_data
```

**Output vector:**
- Dimension: `len(data_eliminated)` = số event templates unique
- Type: Sparse integer vector
- Example: `[3, 0, 1, 0, 0, 2, ...]` (event E1 xuất hiện 3 lần, E3 xuất hiện 1 lần, ...)

#### Data Split

```python
# File: utils.py, method load_and_split_hdfs()

for t in range(times):  # times=5 (5 random shuffles)
    x_train_temp, x_test_temp, y_train, y_test = train_test_split(
        total_data_temp, 
        total_label, 
        test_size=1-train_ratio  # train_ratio=0.8
    )
    # NO stratification!
    # NO random_state seed!
    
    np.savez(f"shuffle_{t}.npz", 
             x_train=x_train, x_test=x_test, 
             y_train=y_train, y_test=y_test)
```

**Vấn đề:**
- Không có stratification → Tỷ lệ anomaly không đồng đều giữa splits
- Không có seed → Không reproducible
- 5 shuffles khác nhau → Khó so sánh với methods khác

#### BGL Preprocessing

```python
# File: utils.py, method load_and_split()

# Parse logs
for line in lines:
    line = line.split(' ')
    if self.dataset == 'bgl':
        content = line[8:]  # Skip metadata fields
    label = line[0]  # First character: '-' or error code
    
    # Preprocess content (remove digits, lowercase)
    new_content = []
    for c in content:
        flag = True
        char = False
        for element in c:
            if element.isdigit():
                flag = False
                break
            if element.isalpha():
                char = True
        if flag and char:
            new_content.append(c)
    
    total_data.append(new_content)
    total_label.append('+' if label != '-' else '-')

# Create windows
if count >= window_size + data_range[0] - 1:
    temp_data = total_data[count-window_size+1:count+1]
    total_data_window.append(temp_data[0])  # Only take FIRST event!
    
    # Window is anomaly if ANY event is anomaly
    if '+' in total_label[count-window_size+1:count+1]:
        total_label_window.append("+")
    else:
        total_label_window.append("-")
```

**Vấn đề:**
- `window_size=1` trong code gốc → Thực tế không dùng window!
- `total_data_window.append(temp_data[0])` → Chỉ lấy 1 event đầu tiên trong window
- Chronological split 80/20 (không có validation set)

**Kết luận LightAD:**
- ✅ Ưu điểm: Simple, fast, transparent (count vectors dễ hiểu)
- ❌ Nhược điểm: Không reproducible (no seed), không có validation set, preprocessing không consistent giữa datasets

---

### 2. LogFormer (AAAI 2024)

#### Source Code: `LogFormer/preprocess/preprocess_hdfs.py`

**Triết lý:** Semantic-aware preprocessing with pre-trained LM embeddings

#### HDFS Preprocessing

```python
# File: preprocess_hdfs.py

# Step 1: Parse logs with Drain
log_format = '<Date> <Time> <Pid> <Level> <Component>: <Content>'
regex = [
    r'blk_(|-)[0-9]+',  # Block ID
    r'(/|)([0-9]+\.){3}[0-9]+(:[0-9]+|)(:|)',  # IP
    r'(?<=[^A-Za-z0-9])(\-?\+?\d+)(?=[^A-Za-z0-9])|[0-9]+$',  # Numbers
]
st = 0.5  # Similarity threshold
depth = 4  # Depth of leaf nodes

parser = Drain.LogParser(log_format, indir=input_dir, 
                         outdir=output_dir, depth=depth, st=st, rex=regex)
parser.parse(log_name + '.log')
```

**Output:** `HDFS_2k.log_structured.csv` với các cột:
- `LineId`, `Date`, `Time`, `Pid`, `Level`, `Component`
- `Content` (raw log message)
- `EventId` (E1, E2, ..., EN)
- `EventTemplate` (abstracted template string)
- `ParameterList` (list of variable values)

#### Vectorization: DistilBERT Embeddings

```python
# File: preprocess_hdfs.py

# Step 2: Load SentenceTransformer
model = SentenceTransformer('distilbert-base-nli-mean-tokens', device=device)

# Step 3: Encode all unique templates
df_template = pd.read_csv('HDFS_2k.log_templates.csv')
embeddings = model.encode(df_template['EventTemplate'].tolist())
df_template['Vector'] = list(embeddings)

template_dict = df_template.set_index('EventTemplate')['Vector'].to_dict()

# Step 4: Convert logs to vectors
vectors = []
for idx, template in enumerate(df_structured['EventTemplate']):
    try:
        vectors.append(template_dict[template])
    except KeyError:
        # New template not in training vocab → encode on-the-fly
        vectors.append(model.encode(template))

df_structured['Vector'] = vectors
```

**Output vector:**
- Dimension: 768 (DistilBERT output)
- Type: Dense float vector
- Semantic similarity preserved (similar templates → similar vectors)

#### Extract BlockId

```python
# File: preprocess_hdfs.py

# Step 5: Extract BlockId from ParameterList
r1 = re.compile('^blk_-?[0-9]')
r2 = re.compile('.*blk_-?[0-9]')

paramlists = df_structured['ParameterList'].tolist()
blk_id_list = []

for paramlist in paramlists:
    paramlist = ast.literal_eval(paramlist)
    blk_id = list(filter(r1.match, paramlist))
    
    if len(blk_id) == 0:
        # Fallback: search in full string
        filter_str_list = list(filter(r2.match, paramlist))
        blk_id = filter_str_list[0].split(' ')[-1]
    else:
        blk_id = blk_id[0].split(' ')[0]
    
    blk_id_list.append(blk_id)

df_structured['BlockId'] = blk_id_list
```

#### Data Split

```python
# File: preprocess_hdfs.py

# Step 6: Split by BlockId with labels
df_label['Usage'] = 'testing'
train_index = df_label.sample(frac=0.2, random_state=123).index
df_label.iloc[train_index, df_label.columns.get_loc('Usage')] = 'training'

# Merge and group
df_structured = pd.merge(df_structured, df_label, on='BlockId')
df_structured.sort_values(by=['BlockId', 'LineId'], inplace=True)

df_test = df_structured[df_structured['Usage'] == 'testing']
df_train = df_structured[df_structured['Usage'] == 'training']
```

**Đặc điểm:**
- Split 80/20 (train_index = 20% → actually training on 20%?)
  - **BUG:** Code ghi `frac=0.2` nhưng comment gọi là "training" → Có thể ngược!
- Có random_state=123 (reproducible)
- Không có validation set trong code này (nhưng paper nói có val set)

#### Create Sequences

```python
# File: preprocess_hdfs.py, function preprocess_data()

def preprocess_data(df, mode):
    x_data, y_data = [], []
    pbar = tqdm(total=df['BlockId'].nunique(), desc=f'{mode} data collection')
    
    while len(df) > 0:
        blk_id = df.iloc[0]['BlockId']
        last_index = 0
        
        # Find all logs in this block
        for i in range(len(df)):
            if df.iloc[i]['BlockId'] != blk_id:
                break
            last_index += 1
        
        df_blk = df[:last_index]
        
        # Collect all embeddings in this block
        x_data.append(np.array(df_blk['Vector'].tolist()))
        
        # Label: Anomaly → [0,1], Normal → [1,0]
        y_index = int(df_blk.iloc[0]['Label'] == 'Anomaly')
        y = [0, 0]
        y[y_index] = 1
        y_data.append(y)
        
        df = df.iloc[last_index:]
        pbar.update()
    
    np.savez(f'{log_name}_{mode}.npz', x=x_data, y=y_data)
```

**Output:**
- `x`: List of variable-length embedding matrices (each block = one matrix)
- `y`: One-hot encoded labels [Normal, Anomaly]

#### BGL Preprocessing

```python
# File: preprocess_bgl.py

# Similar to HDFS but with fixed windows
window_size = 20  # Fixed 20 events per window
num_windows = len(df_structured) // 20
df_structured = df_structured.iloc[:num_windows * 20]  # Truncate

# Split 80/20
training_windows = (num_windows // 5) * 4
df_structured['Usage'] = 'testing'
df_structured.iloc[:training_windows*20, ...] = 'training'

# Create windows
def preprocess_data(df, mode):
    x_data, y_data = [], []
    num_windows = int(len(df) / 20)
    
    for i in range(num_windows):
        df_blk = df[i*20:i*20+20]
        x_data.append(np.array(df_blk["Vector"].tolist()))
        
        labels = df_blk["Label"].tolist()
        if labels == ['-'] * 20:
            y = [1, 0]  # Normal
        else:
            y = [0, 1]  # Anomaly
        y_data.append(y)
    
    np.savez(f'{log_name}_{mode}_data.npz', x=x_data, y=y_data)
```

**Đặc điểm:**
- Fixed window = 20 consecutive events (NO time-based window!)
- 80/20 chronological split
- No overlap between windows

**Kết luận LogFormer:**
- ✅ Ưu điểm: Semantic embeddings, Drain parsing (clean), reproducible (có seed)
- ❌ Nhược điểm: Validation set không rõ ràng trong code, bug trong split ratio, fixed window size (không theo time)

---

### 3. LogRAG (ISSRE 2024)

#### Source Code: `LogRAG/utils/dataloader.py`, `LogRAG/main.py`

**Triết lý:** End-to-end LLM-based, minimal manual preprocessing

#### BGL Preprocessing

```python
# File: utils/dataloader.py, function clean()

def clean(s):
    """Preprocess log message"""
    # Remove special characters
    s = re.sub('\]|\[|\)|\(|\=|\,|\;', ' ', s)
    
    # Normalize case (keep lowercase for all-uppercase words)
    s = " ".join([word.lower() if word.isupper() else word 
                  for word in s.strip().split()])
    
    # Split camelCase
    s = re.sub('([A-Z][a-z]+)', r' \1', re.sub('([A-Z]+)', r' \1', s))
    
    # Remove digits
    s = " ".join([word for word in s.split() if not bool(re.search(r'\d', word))])
    
    # Remove punctuation
    trantab = str.maketrans(dict.fromkeys(list(string.punctuation)))
    content = s.translate(trantab)
    
    s = " ".join([word.lower().strip() for word in content.strip().split()])
    return s
```

**Đặc điểm:**
- Rất aggressive normalization (remove digits, punctuation, split camelCase)
- Giữ semantic meaning nhưng mất structural info

#### Load and Tokenize

```python
# File: utils/dataloader.py, function load_log_tokens()

def load_log_tokens(dataset_name, log_file, train_ratio=1.0):
    with open(log_file, mode="r", encoding='utf8') as f:
        logs = f.readlines()
        logs = [x.strip() for x in logs]
    
    n_train = int(len(logs) * train_ratio)
    
    contents = []
    labels = []
    lineids = []
    
    for i in range(n_train):
        label = logs[i][0]  # First character
        content = logs[i][logs[i].find(' ') + 1:]  # Rest of line
        content = clean(content.lower())
        
        contents.append(content)
        labels.append(label)
        lineids.append(i)
    
    # Save to CSV
    data = list(zip(lineids, contents, labels))
    with open('BGL_log_tokens.csv', mode='w', ...) as file:
        writer = csv.writer(file)
        writer.writerow(['LineId', 'Content', 'Label'])
        writer.writerows(data)
    
    return 'BGL_log_tokens.csv'
```

**Output:** CSV với 3 cột (LineId, Content, Label)

#### Main Pipeline

```python
# File: main.py

def main():
    # Load config
    all_df = pd.read_csv(configs['log_structed_path'])
    num_train = int(configs['train_ratio'] * len(all_df))
    
    # Split
    train_df = all_df[:num_train]
    train_df = train_df[train_df['Label'] == '-']  # Only normal!
    test_df = all_df[num_train:]
    
    # Train DeepSVDD
    model_path = train_deepsvdd(train_log_structed_path)
    
    # Anomaly detection
    anomaly_logs_path, anomaly_lineid_list = anomaly_detection(
        model_path, test_log_structed_path
    )
    
    # RAG post-processing
    if configs['is_rag']:
        RagPoster = RAG.RAGPostProcessor(configs, ...)
        anomaly_lineid_list = RagPoster.post_process(
            anomaly_logs_path, test_log_structed_path
        )
    
    # Evaluate
    evaluate(configs, test_log_structed_path, anomaly_lineid_list, logger)
```

#### Vectorization: BERT + DeepSVDD

```python
# File: LogRAG/prelogad/DeepSVDD/src/datasets/main.py

def load_dataset(data_path, encoder_path):
    # Load BERT tokenizer and model
    tokenizer = BertTokenizer.from_pretrained(encoder_path)
    bert_model = TFBertModel.from_pretrained(encoder_path)
    
    # Load data
    df = pd.read_csv(data_path)
    
    # Encode each log line
    embeddings = []
    for content in df['Content']:
        inputs = tokenizer(content, return_tensors='tf', 
                          truncation=True, max_length=512)
        outputs = bert_model(inputs)
        # Use [CLS] token
        cls_emb = outputs.last_hidden_state[:, 0, :]
        embeddings.append(cls_emb.numpy())
    
    return embeddings, df['Label'].tolist()
```

#### Windowing

```python
# File: config.yaml

window_size: 200       # Number of log lines per window (NOT used in code!)
window_time: 1800      # 30 minutes window

# Actual implementation: LINE-LEVEL (no windowing in preprocessing!)
# Windowing happens implicitly in DeepSVDD anomaly scoring
```

**Vấn đề:**
- Config nói `window_time: 1800s` (30 phút) nhưng code không implement time window
- Thực tế xử lý ở line-level
- Chỉ có validation = 50 labeled anomalies (rất ít)

**Kết luận LogRAG:**
- ✅ Ưu điểm: End-to-end learnable, LLM reasoning for explainability
- ❌ Nhược điểm: Không có proper windowing, validation set quá nhỏ, không test trên HDFS

---

## 🎯 Lessons Learned

### 1. Inconsistency Issues

| Issue | LightAD | LogFormer | LogRAG |
|-------|---------|-----------|--------|
| **Random seed** | ❌ Không có | ✅ Có (123) | ❌ Không rõ |
| **Validation set** | ❌ Không có | △ Có nhưng unclear | △ 50 samples |
| **Stratification** | ❌ Không có | ❌ Không có | N/A (chronological) |
| **Data leakage check** | ❌ Không verify | ❌ Không verify | ❌ Không verify |

### 2. Window Strategy Issues

| Dataset | LightAD | LogFormer | LogRAG | Unified (Ours) |
|---------|---------|-----------|--------|----------------|
| **HDFS** | Block-based ✅ | Block-based ✅ | N/A | Block-based ✅ |
| **BGL** | window_size=1 (bug) | 20 events (not time) | Config says 30min but not implemented | 20s sliding window ✅ |

### 3. Vectorization Tradeoffs

| Method | Vector Type | Dimension | Pros | Cons |
|--------|-------------|-----------|------|------|
| **Count** (LightAD) | Sparse int | ~300-500 | Fast, interpretable | No semantics, no order |
| **DistilBERT** (LogFormer) | Dense float | 768 | Semantic similarity | Slower, needs GPU |
| **BERT+SVDD** (LogRAG) | Dense float | 768 | Semantic + anomaly score | Slowest, needs LLM |

---

## ✅ Unified Approach

Để đảm bảo **fair comparison**, chúng ta cần:

### Pipeline Thống Nhất

```
Raw Logs
   ↓
[1] Drain Parsing (depth=4, st=0.5) — CHUNG
   ↓
[2] Session Grouping
   - HDFS: BlockId grouping — CHUNG
   - BGL: 20s sliding window (10s step) — CHUNG
   ↓
[3] Data Splitting
   - HDFS: 80/10/10 stratified random (seed=42) — CHUNG
   - BGL: 70/15/15 chronological — CHUNG
   ↓
[4] Vectorization — RIÊNG BIỆT
   - LightAD: Event count
   - LogFormer: DistilBERT embeddings
   - LogRAG: BERT embeddings + DeepSVDD
```

### Key Fixes

1. **HDFS split:** Thêm stratification để đảm bảo tỷ lệ anomaly đều
2. **BGL windowing:** Dùng time-based window (20s/10s) thay vì event-based
3. **Validation set:** Tách riêng 10-15% cho tuning (threshold, early stopping)
4. **Random seed:** Cố định seed=42 cho reproducibility
5. **Data leakage:** Verify không có BlockId/Window nào xuất hiện ở nhiều splits

### Verification Checklist

```python
# Verify no data leakage
def verify_no_leakage(train_ids, val_ids, test_ids):
    assert len(train_ids & val_ids) == 0, "Train/Val overlap!"
    assert len(train_ids & test_ids) == 0, "Train/Test overlap!"
    assert len(val_ids & test_ids) == 0, "Val/Test overlap!"
    print("✓ No data leakage")

# Verify stratification
def verify_stratification(train_labels, val_labels, test_labels):
    train_ratio = train_labels.mean()
    val_ratio = val_labels.mean()
    test_ratio = test_labels.mean()
    
    print(f"Train anomaly rate: {train_ratio:.2%}")
    print(f"Val anomaly rate: {val_ratio:.2%}")
    print(f"Test anomaly rate: {test_ratio:.2%}")
    
    # Should be approximately equal (within 0.5%)
    assert abs(train_ratio - val_ratio) < 0.005
    assert abs(train_ratio - test_ratio) < 0.005
    print("✓ Stratification verified")
```

---

**Tài liệu liên quan:**
- `UNIFIED_DATA_PREPROCESSING.md` — Pipeline implementation chi tiết
- `UNIFIED_METHODOLOGY.md` — Toàn bộ giao thức thực nghiệm

**Version:** 1.0  
**Author:** Ruby Nguyen  
**Date:** 2026-12-01
