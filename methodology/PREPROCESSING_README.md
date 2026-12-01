# Phương Pháp Xử Lý Dữ Liệu Đầu Vào Chung

> **Tóm tắt:** Hệ thống hóa preprocessing pipeline thống nhất cho 3 phương pháp LogAD  
> **Ngày:** 2026-12-01  
> **Tác giả:** Ruby Nguyen

---

## 🎯 Vấn Đề

Mỗi paper (LightAD, LogFormer, LogRAG) sử dụng **preprocessing pipeline khác nhau**:

| Paper | HDFS Split | BGL Window | Vector | Validation | Reproducible |
|-------|-----------|------------|--------|------------|--------------|
| LightAD | 80/20 random, 5 shuffles | window=1 (bug) | Count vector | ❌ No | ❌ No seed |
| LogFormer | 80/20 random (unclear) | 20 events (not time) | DistilBERT | △ Unclear | ✅ seed=123 |
| LogRAG | N/A | Config says 30min but not implemented | BERT+SVDD | △ 50 samples | ❌ No seed |

➡️ **Không thể so sánh công bằng** vì dữ liệu test khác nhau!

---

## ✅ Giải Pháp

### Pipeline 4 Giai Đoạn

```
Raw Logs
   ↓
[1] Log Parsing (Drain) ................ CHUNG cho cả 3 methods
   ↓
[2] Session Grouping ................... CHUNG cho cả 3 methods
   ↓
[3] Data Splitting (Train/Val/Test) .... CHUNG cho cả 3 methods
   ↓
[4] Vectorization ...................... RIÊNG BIỆT theo từng method
```

**Điểm mấu chốt:**
- Giai đoạn 1-3: **UNIFIED** → Đảm bảo test set giống nhau
- Giai đoạn 4: **Method-specific** → Tôn trọng đặc thù từng phương pháp

---

## 📋 Giao Thức Chi Tiết

### Giai Đoạn 1: Log Parsing

**Công cụ:** Drain (He et al., ICWS 2017)

**Cấu hình thống nhất:**
- `depth = 4`
- `similarity_threshold = 0.5`
- Regex patterns theo từng dataset (remove IPs, numbers, block IDs)

**Output:** `{dataset}.log_structured.csv` với các cột:
- `LineId`, `EventId`, `EventTemplate`, `ParameterList`, `Content`

### Giai Đoạn 2: Session Grouping

#### HDFS: Block-based

```python
# Nhóm theo BlockId (extract từ ParameterList)
sessions = df.groupby('BlockId')
# Mỗi block = 1 session
```

**Output:** ~575,061 sessions (blocks)

#### BGL: Time-window

```python
# Sliding window: 20s size, 10s step
window_size = 20  # seconds
step_size = 10    # seconds (50% overlap)
```

**Output:** ~86,000-90,000 windows

### Giai Đoạn 3: Data Splitting

#### HDFS: 80/10/10 Stratified Random

```python
train_test_split(
    sessions,
    test_size=0.2,
    stratify=labels,  # ✅ Preserve anomaly ratio
    random_state=42   # ✅ Reproducible
)
```

**Expected output:**
- Train: 460,049 blocks (80%) — 2.93% anomaly
- Val: 57,506 blocks (10%) — 2.93% anomaly
- Test: 57,506 blocks (10%) — 2.93% anomaly

#### BGL: 70/15/15 Chronological

```python
# NO shuffle (temporal validity)
n_train = int(0.7 * n_total)
n_val = int(0.15 * n_total)

train = windows[:n_train]
val = windows[n_train:n_train+n_val]
test = windows[n_train+n_val:]
```

**Expected output:**
- Train: ~60,000 windows (70%) — ~8-9% anomaly
- Val: ~13,000 windows (15%) — ~6-7% anomaly
- Test: ~13,000 windows (15%) — ~5-6% anomaly

### Giai Đoạn 4: Vectorization (Riêng Biệt)

#### LightAD: Event Count Vector

```python
# Build vocab from train set
vocabulary = unique_events_in_train

# Vectorize: count occurrences
vector[event_idx] = count(event)
```

**Output:** Sparse integer vector (dimension = vocab_size ~300-500)

#### LogFormer: DistilBERT Embeddings

```python
from sentence_transformers import SentenceTransformer
model = SentenceTransformer('distilbert-base-nli-mean-tokens')

# Encode each event template
embeddings = model.encode(event_templates)
```

**Output:** Dense float matrix (seq_len × 768)

#### LogRAG: BERT + DeepSVDD

```python
from transformers import BertTokenizer, BertModel
tokenizer = BertTokenizer.from_pretrained('bert-base-uncased')
model = BertModel.from_pretrained('bert-base-uncased')

# Encode full sequence, use [CLS] token
embedding = model(inputs).last_hidden_state[:, 0, :]
```

**Output:** Dense float vector (768-dim per sequence)

---

## 📦 Unified Output Format

### File Structure

```
data/splits/
├── hdfs_split.npz          # 82 MB
└── bgl_split.npz           # 259 MB
```

### NPZ Contents

```python
# hdfs_split.npz
{
    'train_sessions': [...],  # List of dicts
    'val_sessions': [...],
    'test_sessions': [...],
    'metadata': {
        'dataset': 'hdfs',
        'split_method': 'stratified_random',
        'random_seed': 42,
        'vocabulary': [...],
        'train_anomaly_rate': 0.0293,
        'val_anomaly_rate': 0.0293,
        'test_anomaly_rate': 0.0293,
        ...
    }
}

# Each session dict:
{
    'SessionId': 'blk_xxx',
    'EventSequence': ['template1', 'template2', ...],
    'EventIds': ['E1', 'E5', ...],
    'Label': 0 or 1,  # 0=Normal, 1=Anomaly
    'NumEvents': 25
}
```

---

## 🔧 Sử Dụng Trong Notebooks

### Notebook 01: LightAD

```python
# Load unified split
data = np.load('hdfs_split.npz', allow_pickle=True)

train_sessions = data['train_sessions']
val_sessions = data['val_sessions']
test_sessions = data['test_sessions']
vocabulary = data['metadata'].item()['vocabulary']

# Vectorize with event counts
X_train, y_train = vectorize_count(train_sessions, vocabulary)
X_val, y_val = vectorize_count(val_sessions, vocabulary)
X_test, y_test = vectorize_count(test_sessions, vocabulary)

# Train model
model = KNN(n_neighbors=1)
model.fit(X_train, y_train)

# Tune threshold on validation set
best_threshold = tune_threshold(model, X_val, y_val)

# Evaluate on test set
y_pred = model.predict(X_test, threshold=best_threshold)
print(classification_report(y_test, y_pred))
```

### Notebook 02: LogFormer

```python
# Load unified split
data = np.load('hdfs_split.npz', allow_pickle=True)

train_sessions = data['train_sessions']
val_sessions = data['val_sessions']
test_sessions = data['test_sessions']

# Vectorize with DistilBERT
model = SentenceTransformer('distilbert-base-nli-mean-tokens')
X_train, y_train = vectorize_bert(train_sessions, model)
X_val, y_val = vectorize_bert(val_sessions, model)
X_test, y_test = vectorize_bert(test_sessions, model)

# Train with early stopping on validation set
transformer = LogFormerModel(...)
best_model = train_with_early_stopping(
    transformer, 
    train_data=(X_train, y_train),
    val_data=(X_val, y_val),
    patience=5
)

# Evaluate on test set
metrics = evaluate(best_model, X_test, y_test)
print(metrics)
```

### Notebook 03: LogRAG

```python
# Load unified split
data = np.load('bgl_split.npz', allow_pickle=True)

train_sessions = data['train_sessions']
val_sessions = data['val_sessions']
test_sessions = data['test_sessions']

# Filter only normal samples for DeepSVDD
train_normal = [s for s in train_sessions if s['Label'] == 0]

# Vectorize with BERT
X_train = vectorize_bert_cls(train_normal, bert_model)
X_val = vectorize_bert_cls(val_sessions, bert_model)
X_test = vectorize_bert_cls(test_sessions, bert_model)

# Train DeepSVDD on normal samples
deepsvdd = DeepSVDD(...)
deepsvdd.train(X_train)

# Tune threshold on validation set
scores_val = deepsvdd.predict_scores(X_val)
best_threshold = find_best_threshold(scores_val, val_labels)

# Predict on test set
scores_test = deepsvdd.predict_scores(X_test)
candidate_anomalies = test_sessions[scores_test > best_threshold]

# RAG post-processing
verified = rag_verify(candidate_anomalies, llm_model)

# Evaluate
metrics = evaluate_lograg(test_sessions, verified)
print(metrics)
```

---

## 📚 Tài Liệu Tham Khảo

### Files trong repo

| File | Nội dung |
|------|----------|
| `UNIFIED_DATA_PREPROCESSING.md` | Chi tiết từng giai đoạn preprocessing |
| `PREPROCESSING_COMPARISON.md` | So sánh 3 papers gốc |
| `unified_preprocessing_template.py` | Script Python template |
| `UNIFIED_METHODOLOGY.md` | Toàn bộ giao thức thực nghiệm |

### Papers

1. **He, P. et al. (2017).** Drain: An Online Log Parsing Approach with Fixed Depth Tree. ICWS.
2. **Yu, B. et al. (2024).** LightAD: Deep Learning or Classical Machine Learning? ICSE.
3. **Guo, H. et al. (2024).** LogFormer: Pre-train and Tuning Pipeline. AAAI.
4. **Jiang, C. et al. (2024).** LogRAG: RAG-Enhanced LLM for Anomaly Detection. ISSRE.

### Đề cương luận văn

- **File:** `S01.QuiTrinh.Mẫu 2_De cuong LVThS.md`
- **Mục 4:** Phương pháp thực hiện → Giao thức chia dữ liệu train/validation/test
- **Yêu cầu:**
  - HDFS: 80/10/10 stratified random (seed=42)
  - BGL: 70/15/15 chronological
  - Validation set độc lập cho tuning
  - Test set đồng nhất cho cả 3 methods

---

## ✅ Checklist Verification

### Trước khi chạy experiments:

- [ ] Drain parsing hoàn tất với depth=4, st=0.5
- [ ] HDFS sessions grouped by BlockId (verify ~575K blocks)
- [ ] BGL windows created with 20s/10s sliding (verify ~86K windows)
- [ ] HDFS split 80/10/10 với tỷ lệ anomaly đều ~2.93%
- [ ] BGL split 70/15/15 theo chronological order
- [ ] Không có data leakage (verify no overlap BlockIds/Windows)
- [ ] Random seed = 42 ở mọi nơi
- [ ] Unified splits saved to NPZ (~341 MB total)

### Sau khi chạy experiments:

- [ ] LightAD: F1 > 0.90 trên HDFS test set
- [ ] LogFormer: F1 > 0.85 trên HDFS test set
- [ ] LogRAG: F1 > 0.60 trên BGL test set
- [ ] Kết quả stable across 5 runs (std < 0.02)
- [ ] Không có data leakage (test performance hợp lý)

---

## 🚀 Quick Start

### 1. Cài đặt dependencies

```bash
pip install numpy pandas scikit-learn tqdm
pip install sentence-transformers transformers torch
```

### 2. Chạy Drain parsing

```bash
# HDFS
python Drain.py --dataset hdfs --depth 4 --st 0.5

# BGL
python Drain.py --dataset bgl --depth 4 --st 0.5
```

### 3. Tạo unified splits

```bash
python scripts/unified_preprocessing_template.py
```

**Output:**
- `data/splits/hdfs_split.npz` (82 MB)
- `data/splits/bgl_split.npz` (259 MB)

### 4. Upload to Kaggle

```bash
kaggle datasets create -p data/splits/
```

### 5. Chạy notebooks

```bash
# Notebook 01: LightAD
kaggle kernels push notebooks/01_lightad_benchmark.ipynb

# Notebook 02: LogFormer
kaggle kernels push notebooks/02_logformer_benchmark.ipynb

# Notebook 03: LogRAG
kaggle kernels push notebooks/03_lograg_benchmark.ipynb
```

---

## 📊 Expected Results

| Method | Dataset | Precision | Recall | F1 | Training Time | Inference Latency |
|--------|---------|-----------|--------|----|--------------|--------------------|
| LightAD (KNN) | HDFS | ~0.95 | ~0.90 | ~0.92 | <1 min | <0.1 ms/sample |
| LogFormer | HDFS | ~0.88 | ~0.85 | ~0.86 | ~30 min | ~5 ms/sample |
| LogRAG | BGL | ~0.70 | ~0.55 | ~0.62 | ~2 hours | ~50 ms/sample |

**Lưu ý:**
- Kết quả có thể khác 1-2% so với papers gốc do data splits khác
- Điều quan trọng là **so sánh trên cùng test set** để fair comparison
- LightAD nhanh nhất nhưng không có semantic understanding
- LogRAG chậm nhất nhưng có khả năng giải thích (LLM reasoning)

---

## 📞 Support

**Câu hỏi?** Đọc tài liệu chi tiết:

1. **Methodology:** `methodology/UNIFIED_DATA_PREPROCESSING.md`
2. **Comparison:** `methodology/PREPROCESSING_COMPARISON.md`
3. **Implementation:** `scripts/unified_preprocessing_template.py`

**Issues?** Check `progress.log` or create GitHub issue.

---

**Version:** 1.0  
**Last updated:** 2026-12-01  
**Status:** ✅ Ready for implementation
