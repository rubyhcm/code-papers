# Upload Unified Splits to Kaggle Dataset

**Date:** 2026-11-30  
**Purpose:** Make preprocessed splits available for all notebooks

---

## 📦 What to Upload

Upload these 2 files from your local machine:

```
data/splits/
├── hdfs_split.npz    (82 MB)
└── bgl_split.npz     (259 MB)
```

**Total size:** ~341 MB

---

## 🚀 Upload Steps

### Method 1: Kaggle Web UI (Recommended)

1. **Go to Kaggle Datasets**
   - Visit: https://www.kaggle.com/datasets
   - Click **"New Dataset"** button

2. **Upload Files**
   - Drag & drop both `.npz` files:
     - `data/splits/hdfs_split.npz`
     - `data/splits/bgl_split.npz`
   - Or click "Select Files from Computer"

3. **Configure Dataset**
   ```
   Title: Unified Splits for Log Anomaly Detection
   Slug:  unified-splits
   
   Description:
   Preprocessed train/val/test splits for HDFS and BGL datasets.
   
   - HDFS: 80/10/10 split (460K/57K/57K blocks), stratified, seed=42
   - BGL:  70/15/15 split (60K/13K/13K windows), chronological
   
   Created for fair comparison across LightAD, LogFormer, and LogRAG methods.
   See: https://github.com/rubyhcm/code-papers
   
   Tags: log-anomaly-detection, preprocessing, benchmark
   License: CC BY 4.0
   ```

4. **Publish**
   - Click "Create"
   - Wait for processing (~2-3 minutes)
   - Dataset will be at: `yourusername/unified-splits`

---

### Method 2: Kaggle API (Alternative)

If you have Kaggle API installed:

```bash
# 1. Create metadata
cat > data/splits/dataset-metadata.json << 'EOF'
{
  "title": "Unified Splits for Log Anomaly Detection",
  "id": "yourusername/unified-splits",
  "licenses": [{"name": "CC-BY-4.0"}],
  "keywords": ["log-anomaly-detection", "preprocessing", "benchmark"],
  "resources": [
    {
      "path": "hdfs_split.npz",
      "description": "HDFS 80/10/10 split (460K train, 57K val, 57K test)"
    },
    {
      "path": "bgl_split.npz",
      "description": "BGL 70/15/15 split (60K train, 13K val, 13K test)"
    }
  ]
}
EOF

# 2. Create dataset (first time)
cd data/splits
kaggle datasets create -p . -u

# 3. Update dataset (if already exists)
kaggle datasets version -p . -m "Updated splits with seed 42"
```

---

## ✅ Verify Upload

After upload completes:

1. **Check dataset page:** `https://www.kaggle.com/datasets/yourusername/unified-splits`
2. **Verify files:**
   - `hdfs_split.npz` (82 MB)
   - `bgl_split.npz` (259 MB)
3. **Test loading:**
   ```python
   import numpy as np
   data = np.load('/kaggle/input/unified-splits/hdfs_split.npz', allow_pickle=True)
   print(list(data.keys()))
   ```

---

## 🔗 Use in Notebooks

Once uploaded, add dataset to notebooks:

**In Kaggle Notebook Editor:**
1. Click **"Add Data"** (right sidebar)
2. Search: `unified-splits`
3. Click **"Add"**
4. Dataset mounted at: `/kaggle/input/unified-splits/`

**Paths in notebook:**
```python
HDFS_SPLIT = '/kaggle/input/unified-splits/hdfs_split.npz'
BGL_SPLIT  = '/kaggle/input/unified-splits/bgl_split.npz'
```

---

## 📊 Dataset Contents

### hdfs_split.npz
```python
Keys:
- X_train: (460050, 30) float64
- y_train: (460050,) int64
- block_ids_train: (460050,) object
- X_val: (57506, 30) float64
- y_val: (57506,) int64
- block_ids_val: (57506,) object
- X_test: (57505, 30) float64
- y_test: (57505,) int64
- block_ids_test: (57505,) object
- feature_type: 'event_count'
- random_seed: 42
- n_features: 30
- total_blocks: 575061
- split_date: '2026-11-27'
```

### bgl_split.npz
```python
Keys:
- sessions_train: (60493,) object (list of event sequences)
- y_train: (60493,) int64
- timestamps_train: (60493,) datetime64
- sessions_val: (12963,) object
- y_val: (12963,) int64
- timestamps_val: (12963,) datetime64
- sessions_test: (12963,) object
- y_test: (12963,) int64
- timestamps_test: (12963,) datetime64
- window_size: 20
- step_size: 10
- total_windows: 86419
- split_date: '2026-11-27'
```

---

## 🎯 Next: Update Notebooks

After dataset is live:

1. ✅ **Notebook 01** - Updated, ready to test
2. ⏳ **Notebook 02** - Update to use unified splits
3. ⏳ **Notebook 03** - Update to use unified splits

---

## ⚠️ Troubleshooting

**Issue:** "File too large"
- Solution: Both files are <300MB each, should work fine

**Issue:** "Dataset already exists"
- Solution: Use `kaggle datasets version` to update, or delete old one first

**Issue:** "Can't load .npz file"
- Solution: Add `allow_pickle=True` parameter to `np.load()`

---

**Ready to upload?** Follow Method 1 above, then test Notebook 01 on Kaggle!
