# Unified Methodology for Thesis Benchmarking

> **Purpose:** Phương pháp thống nhất để so sánh công bằng 3 methods (LightAD, LogFormer, LogRAG)  
> **Based on:**
> - LightAD paper (ICSE 2024)
> - LogFormer paper (AAAI 2024)
> - LogRAG paper (ISSRE 2024)
> - Thesis proposal (S01.QuiTrinh.Mẫu 2_De cuong LVThS.md)
> - ACM SIGSOFT Empirical Standards

**Date:** 2026-11-27  
**Status:** 🎯 DEFINITIVE - Use this as the single source of truth

---

## 🎯 Core Principles

### 1. Fair Comparison
- **Same datasets** (HDFS_v1, BGL)
- **Same preprocessing** (Drain parser, same config)
- **Same data splits** (80/10/10 with same seeds)
- **Same evaluation metrics** (P/R/F1/PR-AUC/FPR)
- **Same hardware** (Kaggle GPU P100 or T4)

### 2. Reproducibility First
- **Fixed random seeds** (42 for all experiments)
- **Documented hyperparameters** (all in config files)
- **Version-controlled code** (git commits tagged)
- **Public datasets** (LogHub with checksums)

### 3. Follow Original Papers
- **Hyperparameters:** Start from paper defaults
- **Architecture:** Use original implementations
- **Only tune on validation set** (NEVER on test set)

---

## 📊 Data Splits Protocol

### Critical Decision: Train/Val/Test Strategy

#### ❌ What Papers Did (Inconsistent):

| Paper | HDFS Split | BGL Split | Validation Set |
|-------|------------|-----------|----------------|
| **LightAD** | 5× random shuffle (80/20) | 80/20 chronological | ❌ None (fixed params) |
| **LogFormer** | 70/15/15 random | 70/15/15 chronological | ✅ Yes (for adapter tuning) |
| **LogRAG** | N/A (not tested) | 80/20 chronological | △ Minimal (50 labeled anomalies) |

#### ✅ What WE Will Do (Unified):

### Protocol 1: HDFS_v1 (Block-based)

```
Total: 575,061 blocks (2.93% anomaly rate)
  ↓
├─ Train:      460,049 blocks (80%) — stratified random
├─ Validation:  57,506 blocks (10%) — stratified random  
└─ Test:        57,506 blocks (10%) — stratified random

Random seed: 42
Stratification: By anomaly label (preserve 2.93% ratio in all splits)
Grouping: By BlockId (no log line from same block appears in multiple splits)
```

**Rationale:**
- **Random split OK for HDFS** because blocks are independent units
- **Stratification ensures** each split has ~2.93% anomaly rate
- **BlockId grouping prevents** data leakage (all logs from one block stay together)

**Implementation:**
```python
from sklearn.model_selection import train_test_split

# Step 1: Get unique BlockIds with labels
blocks = df.groupby('BlockId')['Label'].first()  # 575,061 blocks

# Step 2: Split 80/10/10 stratified
train_blocks, temp_blocks = train_test_split(
    blocks.index, 
    test_size=0.2, 
    stratify=blocks.values,
    random_state=42
)

val_blocks, test_blocks = train_test_split(
    temp_blocks,
    test_size=0.5,
    stratify=blocks[temp_blocks].values,
    random_state=42
)

# Step 3: Extract all logs belonging to each block set
train_logs = df[df['BlockId'].isin(train_blocks)]
val_logs = df[df['BlockId'].isin(val_blocks)]
test_logs = df[df['BlockId'].isin(test_blocks)]
```

---

### Protocol 2: BGL (Time-based)

```
Total: 4,747,963 log lines (0.37% anomaly rate)
Window size: 20 seconds (sliding, 10s overlap)
Total windows: ~2,160,000
  ↓
├─ Train:      First 70% chronologically
├─ Validation: Next 15% chronologically
└─ Test:       Last 15% chronologically

NO random shuffle (temporal validity)
Stratification: N/A (chronological split)
```

**Rationale:**
- **Chronological split** because logs have temporal dependencies
- **NO random shuffle** to ensure test set represents "future" data (temporal validity)
- **Validation set** for tuning window size and threshold
- **Sliding window** (20s with 10s overlap) following LogAnomaly convention

**Implementation:**
```python
import pandas as pd

# Step 1: Parse timestamps and create windows
df['Timestamp'] = pd.to_datetime(df['Timestamp'])
df = df.sort_values('Timestamp')

# Step 2: Create sliding windows
window_size = 20  # seconds
step = 10  # seconds
windows = []

start_time = df['Timestamp'].min()
end_time = df['Timestamp'].max()
current_time = start_time

while current_time < end_time:
    window_end = current_time + pd.Timedelta(seconds=window_size)
    window_logs = df[(df['Timestamp'] >= current_time) & 
                     (df['Timestamp'] < window_end)]
    
    if len(window_logs) > 0:
        # Window is anomalous if ANY log in it has Label != '-'
        is_anomaly = (window_logs['Label'] != '-').any()
        windows.append({
            'start': current_time,
            'end': window_end,
            'logs': window_logs['EventTemplate'].tolist(),
            'label': 'Anomaly' if is_anomaly else 'Normal'
        })
    
    current_time += pd.Timedelta(seconds=step)

# Step 3: Chronological split (70/15/15)
n_total = len(windows)
train_end = int(0.70 * n_total)
val_end = int(0.85 * n_total)

train_windows = windows[:train_end]
val_windows = windows[train_end:val_end]
test_windows = windows[val_end:]

print(f"Train: {len(train_windows):,} windows")
print(f"Val:   {len(val_windows):,} windows")
print(f"Test:  {len(test_windows):,} windows")
```

---

## 🔧 Preprocessing Pipeline (Unified)

### Step 1: Log Parsing (Drain)

**Configuration:**
```yaml
# Drain configuration (SAME for all methods)
parser: Drain
depth: 4          # Tree depth
st: 0.5          # Similarity threshold
maxChild: 100    # Max children per node
```

**Output format:**
```csv
LineId,Timestamp,Level,Component,Content,EventId,EventTemplate,ParameterList
1,081109 203518,INFO,dfs.DataNode$PacketResponder,Received block <*> of size <*> from <*>,E1,"Received block <*> of size <*> from <*>","['-1608999687919862906', '67108864', '/10.250.10.6']"
```

**Verification:**
- HDFS should extract **~29 event templates**
- BGL should extract **~377 event templates**
- If numbers differ significantly → debug parser config

### Step 2: Session Grouping

#### For HDFS:
```python
# Group by BlockId
sessions = []
for block_id, group in df.groupby('BlockId'):
    session = {
        'session_id': block_id,
        'events': group['EventId'].tolist(),
        'templates': group['EventTemplate'].tolist(),
        'label': group['Label'].iloc[0]  # Block-level label
    }
    sessions.append(session)
```

#### For BGL:
```python
# Already grouped in windows (see Protocol 2 above)
sessions = windows  # From windowing step
```

### Step 3: Feature Extraction

#### Method 1: Event Count Vector (for LightAD)
```python
from sklearn.feature_extraction.text import CountVectorizer

# Treat each session as a "document" of event IDs
corpus = [' '.join(session['events']) for session in sessions]

vectorizer = CountVectorizer(
    token_pattern=r'\S+',  # Match any non-whitespace as token
    min_df=1               # Keep all templates
)

X = vectorizer.fit_transform(corpus).toarray()
# Shape: (n_sessions, n_unique_templates)
```

#### Method 2: Semantic Embeddings (for LogFormer, LogRAG)
```python
from sentence_transformers import SentenceTransformer

# Use pre-trained sentence encoder
model = SentenceTransformer('all-MiniLM-L6-v2')

# Encode log templates (not parameters)
embeddings = []
for session in sessions:
    # Concatenate all templates in session
    text = ' [SEP] '.join(session['templates'])
    emb = model.encode(text, convert_to_tensor=False)
    embeddings.append(emb)

X = np.array(embeddings)
# Shape: (n_sessions, 384)  # all-MiniLM-L6-v2 produces 384-dim
```

---

## 🎓 Training Protocol

### Principle: Minimal Tuning

**Philosophy (from thesis proposal):**
> "Siêu tham số gốc từ bài báo làm điểm khởi đầu; ngưỡng quyết định 
> chỉ tối ưu trên tập validation (tuyệt đối không dùng tập test)"

### Protocol:

```
1. Use paper's default hyperparameters as baseline
   ↓
2. If paper doesn't specify a hyperparameter → use library default
   ↓
3. Only tune threshold on validation set (for final prediction)
   ↓
4. NEVER look at test set until final evaluation
   ↓
5. Run 5 times with seeds 42-46, report mean ± std
```

### Method-Specific Details:

#### LightAD (Supervised)
```python
# Training data: train split (labeled)
# Validation: val split (for threshold tuning)
# Test: test split (final evaluation)

# Paper hyperparameters (FIXED, no tuning):
params_knn = {'n_neighbors': 1}
params_dt = {}  # sklearn defaults
params_slfn = {
    'hidden_layer_sizes': (25,),
    'activation': 'relu',
    'solver': 'adam',
    'max_iter': 200
}

# Train
model.fit(X_train, y_train)

# Tune threshold on validation (optional for KNN/DT, useful for SLFN)
scores_val = model.predict_proba(X_val)[:, 1]
thresholds = np.linspace(0.1, 0.9, 50)
best_f1 = 0
best_thresh = 0.5
for thresh in thresholds:
    preds_val = (scores_val >= thresh).astype(int)
    f1 = f1_score(y_val, preds_val)
    if f1 > best_f1:
        best_f1 = f1
        best_thresh = thresh

# Test (use best_thresh from validation)
scores_test = model.predict_proba(X_test)[:, 1]
preds_test = (scores_test >= best_thresh).astype(int)
```

#### LogFormer (Pre-train + Fine-tune)
```python
# Step 1: Pre-training (optional, can use pre-trained from paper)
# - Corpus: Combined HDFS + BGL unlabeled logs
# - Task: Masked Language Modeling (MLM)
# - Config: 12 layers, 768 hidden, 12 heads (from paper)
# - Epochs: 10 (from paper)
# - Skip if using paper's pre-trained model

# Step 2: Adapter tuning on HDFS (example)
# Training data: train split
# Validation: val split (for early stopping)
# Test: test split

from transformers import AutoModelForSequenceClassification, TrainingArguments, Trainer

model = AutoModelForSequenceClassification.from_pretrained(
    'logformer-pretrained',  # From paper or HuggingFace
    num_labels=2
)

# Add adapter layers (paper config)
from peft import get_peft_model, LoraConfig, TaskType

peft_config = LoraConfig(
    task_type=TaskType.SEQ_CLS,
    r=8,              # Adapter rank (from paper)
    lora_alpha=32,
    lora_dropout=0.1
)
model = get_peft_model(model, peft_config)

# Training args (from paper)
training_args = TrainingArguments(
    output_dir='./logformer_adapter',
    num_train_epochs=20,           # Paper: 20 epochs for adapter
    per_device_train_batch_size=32,
    per_device_eval_batch_size=64,
    learning_rate=5e-4,            # Paper: 5e-4 for adapter
    weight_decay=0.01,
    evaluation_strategy='epoch',
    save_strategy='epoch',
    load_best_model_at_end=True,
    metric_for_best_model='f1',
    seed=42
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=val_dataset,     # Early stopping on validation
    compute_metrics=compute_metrics
)

trainer.train()
# Test
preds_test = trainer.predict(test_dataset)
```

#### LogRAG (Semi-supervised + LLM)
```python
# Step 1: DeepSVDD training (semi-supervised)
# Training data: train split (mostly normal, few anomalies)
# Validation: val split (for threshold tuning)
# Test: test split

# Paper hyperparameters (FIXED):
deepsvdd_config = {
    'hidden_dims': [128, 64, 32],
    'latent_dim': 32,
    'epochs': 50,
    'batch_size': 64,
    'lr': 1e-4,
    'weight_decay': 1e-6
}

# Train DeepSVDD
from models.deepsvdd import DeepSVDD
svdd = DeepSVDD(**deepsvdd_config)
svdd.fit(X_train)  # Mostly normal data

# Get anomaly scores
scores_val = svdd.predict_scores(X_val)

# Tune threshold on validation
# Select top-K% as anomaly candidates (K tuned on val)
percentiles = [90, 95, 97, 99]
best_f1 = 0
best_percentile = 95
for p in percentiles:
    thresh = np.percentile(scores_val, p)
    candidates_val = scores_val >= thresh
    # (Optional: Run LLM on val to verify threshold, but expensive)
    # For now, use DeepSVDD-only F1 to select threshold
    preds_val = candidates_val.astype(int)
    f1 = f1_score(y_val, preds_val)
    if f1 > best_f1:
        best_f1 = f1
        best_percentile = p

# Step 2: RAG + LLM (only on test anomaly candidates)
scores_test = svdd.predict_scores(X_test)
thresh_test = np.percentile(scores_test, best_percentile)
candidates_test = np.where(scores_test >= thresh_test)[0]

# RAG: Retrieve similar examples for each candidate
from faiss import IndexFlatIP
import openai

# Build FAISS index on training embeddings
index = IndexFlatIP(X_train.shape[1])
index.add(X_train.astype('float32'))

final_preds = np.zeros(len(X_test))
for idx in candidates_test:
    # Retrieve k=5 similar normal and k=5 similar anomaly examples
    query = X_test[idx]
    distances, indices = index.search(query.reshape(1, -1), k=10)
    
    # Build LLM prompt with examples
    prompt = build_rag_prompt(
        query_session=test_sessions[idx],
        similar_normals=[train_sessions[i] for i in indices[0][:5] if y_train[i] == 0],
        similar_anomalies=[train_sessions[i] for i in indices[0][:5] if y_train[i] == 1]
    )
    
    # Call LLM
    response = openai.ChatCompletion.create(
        model='gpt-3.5-turbo',
        messages=[{'role': 'user', 'content': prompt}],
        temperature=0  # Deterministic
    )
    
    # Parse LLM response
    prediction = parse_llm_response(response)
    final_preds[idx] = 1 if prediction == 'Anomaly' else 0
```

---

## 📏 Evaluation Metrics (Unified)

### Primary Metrics (RQ1):

```python
from sklearn.metrics import precision_score, recall_score, f1_score, roc_auc_score, average_precision_score

# Standard metrics
precision = precision_score(y_true, y_pred)
recall = recall_score(y_true, y_pred)
f1 = f1_score(y_true, y_pred)

# Area under curves
# Note: Some methods output binary predictions, some output scores
if has_scores:
    pr_auc = average_precision_score(y_true, y_scores)  # Precision-Recall AUC
    roc_auc = roc_auc_score(y_true, y_scores)           # ROC AUC
else:
    pr_auc = None
    roc_auc = None

# False Positive Rate
from sklearn.metrics import confusion_matrix
tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
fpr = fp / (fp + tn)
specificity = tn / (tn + fp)
balanced_accuracy = (recall + specificity) / 2

metrics = {
    'precision': precision,
    'recall': recall,
    'f1': f1,
    'pr_auc': pr_auc,
    'fpr': fpr,
    'specificity': specificity,
    'balanced_accuracy': balanced_accuracy
}
```

### Computational Metrics (RQ2):

```python
import time
import psutil
import torch

# 1. Training time
start = time.time()
model.fit(X_train, y_train)
train_time = time.time() - start

# 2. Inference latency (per sample)
start = time.time()
preds = model.predict(X_test)
total_time = time.time() - start
latency_per_sample = total_time / len(X_test) * 1000  # milliseconds

# 3. Throughput
throughput = len(X_test) / total_time  # samples per second

# 4. Memory usage
if torch.cuda.is_available():
    mem_used = torch.cuda.max_memory_allocated() / 1e9  # GB
else:
    process = psutil.Process()
    mem_used = process.memory_info().rss / 1e9  # GB

# 5. Model size
import os
model_path = 'model.pkl'  # or model.pt
model.save(model_path)
model_size = os.path.getsize(model_path) / 1e6  # MB

computational_metrics = {
    'train_time_seconds': train_time,
    'inference_latency_ms': latency_per_sample,
    'throughput_samples_per_sec': throughput,
    'memory_peak_gb': mem_used,
    'model_size_mb': model_size
}
```

### Cost Metrics (RQ2 for LogRAG):

```python
# For LogRAG LLM API calls
def calculate_llm_cost(n_calls, avg_tokens_per_call, model='gpt-3.5-turbo'):
    pricing = {
        'gpt-3.5-turbo': {
            'input': 0.0005 / 1000,   # $0.0005 per 1K tokens
            'output': 0.0015 / 1000   # $0.0015 per 1K tokens
        },
        'gpt-4': {
            'input': 0.03 / 1000,
            'output': 0.06 / 1000
        }
    }
    
    # Assume 50/50 input/output split
    total_tokens = n_calls * avg_tokens_per_call
    cost = (total_tokens / 2) * pricing[model]['input'] + \
           (total_tokens / 2) * pricing[model]['output']
    
    return cost

# Example
n_anomaly_candidates = 500
avg_tokens = 2000  # prompt + response
cost_usd = calculate_llm_cost(n_anomaly_candidates, avg_tokens, 'gpt-3.5-turbo')
print(f"LLM cost: ${cost_usd:.2f}")
```

---

## 🔬 Experimental Runs (Multiple Seeds)

### Protocol:
```python
seeds = [42, 43, 44, 45, 46]  # 5 runs
results = []

for seed in seeds:
    # Set all random seeds
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    
    # Re-split data with this seed (only for HDFS random split)
    # For BGL, split is deterministic (chronological)
    
    # Train and evaluate
    result = train_and_evaluate(model_name, seed)
    results.append(result)

# Aggregate
metrics_mean = {k: np.mean([r[k] for r in results]) for k in results[0].keys()}
metrics_std = {k: np.std([r[k] for r in results]) for k in results[0].keys()}

print(f"F1: {metrics_mean['f1']:.4f} ± {metrics_std['f1']:.4f}")
```

**Reporting format:**
```
Method: LightAD-KNN
Dataset: HDFS_v1

Precision: 0.9965 ± 0.0012
Recall:    0.9983 ± 0.0008
F1:        0.9974 ± 0.0007

Training time:   1.23 ± 0.05 seconds
Inference:       0.78 ± 0.02 ms/sample
Memory (peak):   150 ± 5 MB
```

---

## 🎯 Summary of Key Decisions

### Data Splits
| Aspect | HDFS | BGL |
|--------|------|-----|
| **Split ratio** | 80/10/10 | 70/15/15 |
| **Strategy** | Random stratified | Chronological |
| **Grouping** | By BlockId | By time window (20s, 10s step) |
| **Seed** | 42 | N/A (chronological) |

### Preprocessing
| Step | Method | Config |
|------|--------|--------|
| **Parsing** | Drain | depth=4, st=0.5 |
| **Features (LightAD)** | Event count vector | CountVectorizer |
| **Features (LogFormer/LogRAG)** | Semantic embeddings | SentenceTransformer all-MiniLM-L6-v2 |

### Training
| Method | Data | Tuning | Runs |
|--------|------|--------|------|
| **LightAD** | Supervised (full train) | Threshold on val | 5 seeds |
| **LogFormer** | Pre-trained + adapter | Early stop on val | 5 seeds |
| **LogRAG** | Semi-supervised SVDD + LLM | Percentile on val | 5 seeds |

### Evaluation
| Metric | Type | Use |
|--------|------|-----|
| **P/R/F1** | Effectiveness | Primary (RQ1) |
| **PR-AUC** | Effectiveness | Secondary (RQ1) |
| **Train time** | Computational | RQ2 |
| **Latency** | Computational | RQ2 |
| **Memory** | Computational | RQ2 |
| **Cost** | Computational | RQ2 (LogRAG only) |

---

## ✅ Validation Checklist

Before claiming "fair comparison":

- [ ] ✅ Same datasets (HDFS_v1, BGL from LogHub)
- [ ] ✅ Same parser (Drain with same config)
- [ ] ✅ Same data splits (80/10/10, same seeds)
- [ ] ✅ Same train/val/test protocol
- [ ] ✅ Hyperparameters from papers (documented)
- [ ] ✅ Tune only on validation set
- [ ] ✅ Same evaluation metrics (P/R/F1/PR-AUC/FPR)
- [ ] ✅ Same hardware (Kaggle GPU)
- [ ] ✅ Multiple runs (5 seeds, report mean ± std)
- [ ] ✅ Statistical tests (Wilcoxon signed-rank)
- [ ] ✅ Document all deviations from papers (in thesis)

---

## 🚨 Important Notes

### When to Deviate from Papers

**Acceptable deviations:**
1. **Data split:** Use our unified 80/10/10 instead of paper-specific splits
   - Reason: Fair comparison requires same test set
   - Document: "We unified the split to 80/10/10 for fair comparison"

2. **Hardware:** Use Kaggle GPU (P100/T4) instead of paper hardware
   - Reason: Reproducibility on accessible platform
   - Document: Report absolute times, not relative speedups

3. **Minor hyperparameter tweaks:** If paper param causes crash or divergence
   - Reason: Implementation compatibility
   - Document: "We adjusted X from Y to Z due to [reason]"

**Unacceptable deviations:**
1. ❌ Different preprocessing (e.g., different parser)
2. ❌ Different feature extraction
3. ❌ Tuning on test set
4. ❌ Cherry-picking best run out of many
5. ❌ Changing evaluation metrics

### When Papers Conflict

If papers use different protocols for same task:

1. **Choose the most restrictive** (e.g., chronological > random for temporal data)
2. **Document the choice** and rationale
3. **Apply consistently** to all methods

Example: BGL splitting
- LightAD: Random 80/20
- LogFormer: Chronological 70/15/15
- LogRAG: Chronological 80/20
- **Our choice:** Chronological 70/15/15 (most restrictive, has validation)

---

## 📚 References for This Document

1. **LightAD paper:** Section 4 (Experimental Setup)
2. **LogFormer paper:** Section 3 (Methodology) + Section 4 (Experiments)
3. **LogRAG paper:** Section 3 (Approach) + Section 4 (Evaluation)
4. **Thesis proposal:** Section 4 (Phương pháp thực hiện)
5. **ACM SIGSOFT Standards:** Quantitative Simulation and Benchmarking
6. **LogHub documentation:** https://github.com/logpai/loghub

---

**Document status:** ✅ COMPLETE - Ready to implement  
**Next step:** Create unified preprocessing scripts following this spec  
**Notebook 01 status:** ⚠️ Needs update to follow this unified protocol
