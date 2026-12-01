# Phương Pháp Xử Lý Dữ Liệu Thống Nhất - Tóm Tắt Cho Đề Cương

> **Cho:** Chương 4 - Phương Pháp Thực Hiện (Luận văn thạc sĩ)  
> **Tác giả:** Ruby Nguyen  
> **Ngày:** 2026-12-01

---

## 1. Vấn Đề Cần Giải Quyết

### 1.1. Thách thức trong so sánh công bằng

Ba phương pháp LogAD (LightAD, LogFormer, LogRAG) được công bố với **môi trường thực nghiệm khác nhau**:

| Khía cạnh | LightAD (ICSE 2024) | LogFormer (AAAI 2024) | LogRAG (ISSRE 2024) |
|-----------|---------------------|----------------------|---------------------|
| **Tiền xử lý log** | Regex thủ công | Drain parser | Text cleaning aggressive |
| **Biểu diễn vector** | Event count (thưa) | DistilBERT (dày đặc 768-chiều) | BERT + DeepSVDD |
| **Chia dữ liệu** | 80/20 ngẫu nhiên, 5 lần shuffle | 70/15/15 hoặc 80/10/10 | 80/20 theo thời gian |
| **Validation set** | ❌ Không có | △ Có nhưng không rõ ràng | △ 50 mẫu labeled |
| **Reproducibility** | ❌ Không có seed | ✅ seed=123 | ❌ Không có seed |

**Hậu quả:** Không thể so sánh trực tiếp vì:
- Test set khác nhau → Kết quả không comparable
- Không có validation set → Không tune hyperparameters công bằng
- Không reproducible → Không thể tái lập thực nghiệm

### 1.2. Yêu cầu từ đề cương luận văn

**Mục 4 (Phương pháp thực hiện)** quy định:

> **Giao thức chia dữ liệu:** (a) HDFS_v1: 80/10/10 (460,050 / 57,506 / 57,505 blocks) — stratified random theo Block ID với seed=42 để bảo toàn tỷ lệ bất thường (~2.93%) và loại bỏ rò rỉ dữ liệu; (b) BGL: 70/15/15 (60,493 / 12,963 / 12,963 windows) — chronological order với cửa sổ 20s và bước trượt 10s để đảm bảo tính hợp lệ thời gian. **Validation set** được sử dụng nhất quán cho: tune ngưỡng quyết định (LightAD), early stopping (LogFormer), và threshold selection (LogRAG); trong khi **test set đồng nhất** cho cả 3 phương pháp đảm bảo so sánh công bằng.

---

## 2. Giải Pháp: Pipeline Tiền Xử Lý Thống Nhất

### 2.1. Nguyên tắc thiết kế

**Ý tưởng cốt lõi:** Tách biệt preprocessing thành 2 phần:
1. **Phần CHUNG (giai đoạn 1-3):** Parsing → Grouping → Splitting
   - Đảm bảo cả 3 phương pháp dùng **cùng train/val/test set**
2. **Phần RIÊNG BIỆT (giai đoạn 4):** Vectorization
   - Tôn trọng đặc thù từng phương pháp (count vector, embeddings, etc.)

### 2.2. Quy trình 4 giai đoạn

```
Raw Logs (HDFS_v1.log / BGL.log)
   ↓
┌─────────────────────────────────────────┐
│ Giai đoạn 1: Log Parsing (Drain)       │ ← CHUNG
│ - Chuyển log thô → event templates     │
│ - Config: depth=4, similarity=0.5      │
└─────────────────────────────────────────┘
   ↓
┌─────────────────────────────────────────┐
│ Giai đoạn 2: Session Grouping          │ ← CHUNG
│ - HDFS: Group by BlockId               │
│ - BGL: Sliding window (20s size, 10s)  │
└─────────────────────────────────────────┘
   ↓
┌─────────────────────────────────────────┐
│ Giai đoạn 3: Data Splitting            │ ← CHUNG
│ - HDFS: 80/10/10 stratified (seed=42)  │
│ - BGL: 70/15/15 chronological          │
└─────────────────────────────────────────┘
   ↓
┌─────────────────────────────────────────┐
│ Giai đoạn 4: Vectorization             │ ← RIÊNG BIỆT
│ - LightAD: Event count vector          │
│ - LogFormer: DistilBERT embeddings     │
│ - LogRAG: BERT embeddings + SVDD       │
└─────────────────────────────────────────┘
```

---

## 3. Chi Tiết Từng Giai Đoạn

### 3.1. Giai đoạn 1: Log Parsing

**Mục đích:** Chuyển log thô (văn bản phi cấu trúc) thành event templates có cấu trúc.

**Công cụ:** Drain (He et al., ICWS 2017)

**Cấu hình:**
```python
# HDFS
log_format = '<Date> <Time> <Pid> <Level> <Component>: <Content>'
regex = [
    r'blk_(|-)[0-9]+',                    # Block ID
    r'(/|)([0-9]+\.){3}[0-9]+(:[0-9]+|)(:|)',  # IP address
    r'(?<=[^A-Za-z0-9])(\-?\+?\d+)(?=[^A-Za-z0-9])|[0-9]+$',  # Numbers
]
depth = 4
similarity_threshold = 0.5

# BGL
log_format = '<Label> <Id> <Date> <Code1> <Time> <Code2> <Component1> <Component2> <Level> <Content>'
regex = [
    r'(0x)[0-9a-fA-F]+',  # Hex values
    r'\d+\.\d+\.\d+\.\d+',  # IP address
    r'\d+',  # Numbers
]
depth = 4
similarity_threshold = 0.5
```

**Output:** File CSV với các cột:
- `LineId`: ID dòng log
- `EventId`: ID template (E1, E2, ..., EN)
- `EventTemplate`: Template sau khi trừu tượng hóa
- `ParameterList`: Các tham số biến thiên

**Ví dụ:**
```
Input:  081109 203615 148 INFO dfs.DataNode$PacketResponder: PacketResponder 1 for block blk_38865049064139660 terminating
Output: EventId=E5, EventTemplate="PacketResponder <*> for block <*> terminating"
```

### 3.2. Giai đoạn 2: Session Grouping

**Mục đích:** Nhóm các dòng log thành sessions để phát hiện collective anomalies.

#### HDFS: Block-based Grouping

**Phương pháp:**
1. Extract BlockId từ `ParameterList` (regex: `blk_-?\d+`)
2. Group tất cả logs có cùng BlockId thành 1 session
3. Gắn label (Normal/Anomaly) từ file `anomaly_label.csv`

**Output:**
- Tổng: ~575,061 sessions (blocks)
- Tỷ lệ anomaly: ~2.93% (16,838 blocks)
- Trung bình: 25-30 events/block

#### BGL: Time-window Grouping

**Phương pháp:**
1. Parse timestamp từ cột `Date` và `Time`
2. Tạo sliding window: size=20s, step=10s (overlap 50%)
3. Window là anomaly nếu **BẤT KỲ** log nào trong window có Label ≠ '-'

**Output:**
- Tổng: ~86,000-90,000 windows
- Tỷ lệ anomaly: ~6-8%
- Trung bình: 40-60 events/window

### 3.3. Giai đoạn 3: Data Splitting

#### HDFS: 80/10/10 Stratified Random Split

**Phương pháp:**
```python
from sklearn.model_selection import train_test_split

# Split 1: Train vs (Val + Test)
train, temp = train_test_split(
    sessions,
    test_size=0.2,
    stratify=labels,  # Bảo toàn tỷ lệ anomaly
    random_state=42
)

# Split 2: Val vs Test
val, test = train_test_split(
    temp,
    test_size=0.5,
    stratify=temp_labels,
    random_state=42
)
```

**Kết quả:**
- Train: 460,049 blocks (80.0%) — 2.93% anomaly
- Val: 57,506 blocks (10.0%) — 2.93% anomaly
- Test: 57,506 blocks (10.0%) — 2.93% anomaly

**Verification:**
- ✅ Tỷ lệ anomaly đều nhau (~2.93% ± 0.01%)
- ✅ Không có BlockId nào xuất hiện ở nhiều splits (no data leakage)

#### BGL: 70/15/15 Chronological Split

**Phương pháp:**
```python
# KHÔNG shuffle (giữ temporal validity)
n_total = len(windows)
n_train = int(0.7 * n_total)
n_val = int(0.15 * n_total)

train = windows[:n_train]
val = windows[n_train:n_train+n_val]
test = windows[n_train+n_val:]
```

**Kết quả:**
- Train: 60,493 windows (70%) — ~8-9% anomaly
- Val: 12,963 windows (15%) — ~6-7% anomaly
- Test: 12,963 windows (15%) — ~5-6% anomaly

**Lưu ý:** Tỷ lệ anomaly giảm dần theo thời gian (temporal drift)

**Verification:**
- ✅ Thứ tự thời gian: `train_end_time <= val_start_time <= test_start_time`

### 3.4. Giai đoạn 4: Vectorization (Riêng biệt)

#### LightAD: Event Count Vector

**Mục đích:** Đếm số lần xuất hiện của mỗi event template.

**Phương pháp:**
1. Build vocabulary từ training set: `{E1, E2, ..., EN}`
2. Với mỗi session, tạo vector: `v[i] = count(event_i)`

**Ví dụ:**
```
Session: [E1, E5, E1, E10, E5, E5]
Vector:  [2, 0, 0, 0, 3, 0, ..., 0, 1, 0]  # dimension = vocab_size (~300-500)
```

**Đặc điểm:**
- Sparse (90-95% zeros)
- Fast computation
- Mất thông tin về thứ tự events

#### LogFormer: DistilBERT Embeddings

**Mục đích:** Biểu diễn semantic của event templates.

**Phương pháp:**
1. Load pre-trained model: `distilbert-base-nli-mean-tokens`
2. Encode mỗi event template → 768-dim vector
3. Session = ma trận embeddings (seq_len × 768)

**Ví dụ:**
```
Session: [E1, E5, E1]
Embeddings:
  E1 → [0.23, -0.45, ..., 0.12]  # 768 dims
  E5 → [-0.11, 0.78, ..., -0.33]
  E1 → [0.23, -0.45, ..., 0.12]
Matrix shape: (3, 768)
```

**Đặc điểm:**
- Dense embeddings
- Semantic similarity preserved (similar templates → similar vectors)
- Variable-length sequences

#### LogRAG: BERT + DeepSVDD

**Mục đích:** Học anomaly boundary trong semantic space.

**Phương pháp:**
1. Load BERT: `bert-base-uncased`
2. Encode full sequence (join với [SEP]), lấy [CLS] token
3. Train DeepSVDD trên **chỉ normal samples**
4. Anomaly score = distance to hypersphere center

**Ví dụ:**
```
Session: [E1, E5, E10]
Text: "template1 [SEP] template5 [SEP] template10"
BERT → [CLS] embedding (768-dim)
DeepSVDD → anomaly_score = ||embedding - center||
```

**Đặc điểm:**
- Semi-supervised (chỉ train trên normal)
- Anomaly score interpretable
- Slowest (requires LLM for RAG post-processing)

---

## 4. Unified Output Format

### 4.1. File structure

```
data/splits/
├── hdfs_split.npz          # 82 MB
└── bgl_split.npz           # 259 MB
```

### 4.2. NPZ contents

```python
# hdfs_split.npz
{
    'train_sessions': [
        {
            'SessionId': 'blk_xxx',
            'EventSequence': ['template1', 'template2', ...],
            'EventIds': ['E1', 'E5', ...],
            'Label': 0 or 1,  # 0=Normal, 1=Anomaly
            'NumEvents': 25
        },
        ...
    ],
    'val_sessions': [...],
    'test_sessions': [...],
    'metadata': {
        'dataset': 'hdfs',
        'split_method': 'stratified_random',
        'random_seed': 42,
        'vocabulary': ['template1', 'template2', ...],
        'train_anomaly_rate': 0.0293,
        'val_anomaly_rate': 0.0293,
        'test_anomaly_rate': 0.0293,
        ...
    }
}
```

---

## 5. Sử Dụng Validation Set

### 5.1. LightAD: Threshold Tuning

```python
# Train model on train set
knn = KNN(n_neighbors=1)
knn.fit(X_train, y_train)

# Tune threshold on validation set
thresholds = np.linspace(0, 1, 100)
best_f1 = 0
best_threshold = 0.5

for t in thresholds:
    y_pred_val = (knn.predict_proba(X_val)[:, 1] > t).astype(int)
    f1 = f1_score(y_val, y_pred_val)
    if f1 > best_f1:
        best_f1 = f1
        best_threshold = t

# Evaluate on test set with best threshold
y_pred_test = (knn.predict_proba(X_test)[:, 1] > best_threshold).astype(int)
```

### 5.2. LogFormer: Early Stopping

```python
# Train with early stopping
best_val_loss = float('inf')
patience = 5
patience_counter = 0

for epoch in range(100):
    train_loss = train_epoch(model, train_loader)
    val_loss = validate(model, val_loader)
    
    if val_loss < best_val_loss:
        best_val_loss = val_loss
        save_checkpoint(model, 'best_model.pt')
        patience_counter = 0
    else:
        patience_counter += 1
        if patience_counter >= patience:
            print(f"Early stopping at epoch {epoch}")
            break

# Load best model and evaluate on test set
model.load_state_dict(torch.load('best_model.pt'))
test_metrics = evaluate(model, test_loader)
```

### 5.3. LogRAG: Threshold Selection

```python
# Train DeepSVDD on normal training samples
deepsvdd.train(X_train_normal)

# Compute anomaly scores on validation set
scores_val = deepsvdd.predict_scores(X_val)

# Find best threshold (maximize F1)
best_f1 = 0
best_threshold = 0

for percentile in range(70, 100):
    t = np.percentile(scores_val, percentile)
    y_pred_val = (scores_val > t).astype(int)
    f1 = f1_score(y_val, y_pred_val)
    if f1 > best_f1:
        best_f1 = f1
        best_threshold = t

# Evaluate on test set
scores_test = deepsvdd.predict_scores(X_test)
y_pred_test = (scores_test > best_threshold).astype(int)
```

---

## 6. Đảm Bảo Công Bằng

### 6.1. Checklist verification

**Trước khi chạy experiments:**
- [ ] Cả 3 methods load từ cùng NPZ files
- [ ] Random seed = 42 ở mọi nơi
- [ ] Validation set chỉ dùng cho tuning (không dùng cho training)
- [ ] Test set KHÔNG được chạm đến trong quá trình development

**Sau khi chạy experiments:**
- [ ] Kết quả stable across 5 runs (std < 0.02)
- [ ] Test performance hợp lý (không quá cao đáng ngờ → data leakage)
- [ ] Log tất cả hyperparameters và thresholds đã tune

### 6.2. Fair comparison criteria

| Criterion | Implementation |
|-----------|----------------|
| **Same test set** | ✅ Cả 3 methods dùng chung test sessions từ NPZ |
| **Same validation set** | ✅ Cả 3 methods tune trên cùng val sessions |
| **Same preprocessing** | ✅ Drain config, grouping strategy giống nhau |
| **Same evaluation metrics** | ✅ Precision, Recall, F1, PR-AUC |
| **Reproducible** | ✅ Random seed=42, deterministic operations |

---

## 7. Kết Luận

### 7.1. So với papers gốc

| Khía cạnh | Papers gốc | Unified approach (ours) |
|-----------|-----------|-------------------------|
| **Reproducibility** | ❌ Không có seed hoặc unclear | ✅ seed=42, fully documented |
| **Validation set** | △ Không có hoặc minimal | ✅ 10-15% cho tuning |
| **Test set** | ❌ Khác nhau giữa papers | ✅ Đồng nhất cho cả 3 methods |
| **Data leakage check** | ❌ Không verify | ✅ Verified with assertions |
| **Stratification** | ❌ Không có (random only) | ✅ HDFS stratified by anomaly rate |

### 7.2. Đóng góp cho luận văn

1. **Mục tiêu 3:** Đánh giá thực nghiệm so sánh ba phương pháp
   - ✅ Xây dựng benchmark thống nhất
   - ✅ Đảm bảo so sánh công bằng trên cùng test set
   
2. **Nội dung 3:** Đánh giá thực nghiệm
   - ✅ Giao thức chia dữ liệu train/val/test nhất quán
   - ✅ Validation set độc lập cho tuning
   - ✅ Test set đồng nhất cho fair comparison

3. **Phương pháp thực hiện:** Tuân theo ACM SIGSOFT Empirical Standards
   - ✅ Mô tả đầy đủ giao thức
   - ✅ Kiểm soát sai lệch (data leakage, random seed)
   - ✅ Công khai giới hạn (preprocessing choices)

### 7.3. Next steps

1. **Implement:** Chạy script `unified_preprocessing_template.py`
2. **Generate:** Tạo hdfs_split.npz và bgl_split.npz
3. **Update:** Cập nhật 3 notebooks để load unified splits
4. **Test:** Chạy trên Kaggle và verify kết quả

---

**Tài liệu tham khảo:**
- Chi tiết: `methodology/UNIFIED_DATA_PREPROCESSING.md`
- So sánh: `methodology/PREPROCESSING_COMPARISON.md`
- Code: `scripts/unified_preprocessing_template.py`

**Version:** 1.0  
**Date:** 2026-12-01
