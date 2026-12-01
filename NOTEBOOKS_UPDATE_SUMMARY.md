# Notebook Update Summary - Unified Splits Integration

**Date:** 2026-12-01  
**Status:** ✅ **ALL NOTEBOOKS UPDATED AND READY**

---

## Overview

Updated all 3 benchmark notebooks to use **unified preprocessing splits** (`hdfs_split_unified.npz`, `bgl_split_unified.npz`) instead of method-specific preprocessing.

This enables **fair comparison** across all methods by ensuring they use:
- Same train/val/test splits
- Same test set across all experiments
- Same preprocessing pipeline (Stages 1-3)

---

## Changes Made

### 1. Data Format Change

**Old format (method-specific):**
```python
data = np.load('hdfs_split.npz', allow_pickle=True)
train_X = data['train_X']  # Pre-vectorized features
train_y = data['train_y']  # Labels
```

**New format (unified):**
```python
# Each session is a dict with:
# - 'SessionId': str
# - 'EventSequence': list of event templates
# - 'EventIds': list of event IDs
# - 'Label': int (0=normal, 1=anomaly)
# - 'NumEvents': int

data = np.load('hdfs_split_unified.npz', allow_pickle=True)
train_sessions = data['train_sessions']

# Extract sequences and labels
train_sequences = [sess['EventSequence'] for sess in train_sessions]
train_labels = np.array([sess['Label'] for sess in train_sessions])
```

### 2. Helper Function Added

All notebooks now include `load_unified_split()` helper function that:
- Loads unified split file
- Extracts event sequences from session dicts
- Extracts labels from session dicts
- Returns clean sequences + labels for train/val/test

**Function signature:**
```python
def load_unified_split(filepath):
    """
    Returns:
        train_sequences, train_labels, 
        val_sequences, val_labels, 
        test_sequences, test_labels, 
        metadata
    """
```

### 3. Path Updates

**Old paths:**
```python
HDFS_SPLIT = '/kaggle/input/.../hdfs_split.npz'
BGL_SPLIT  = '/kaggle/input/.../bgl_split.npz'
```

**New paths:**
```python
HDFS_SPLIT = '/kaggle/input/datasets/jameshcm/benchmark-protocol-v1/splits/hdfs_split_unified.npz'
BGL_SPLIT  = '/kaggle/input/datasets/jameshcm/benchmark-protocol-v1/splits/bgl_split_unified.npz'
```

---

## Verification Results

✅ **Notebook 01 (LightAD):**
- ✅ Helper function defined
- ✅ Path definitions updated
- ✅ Data loading uses helper function
- ✅ Unified paths used

✅ **Notebook 02 (LogFormer):**
- ✅ Helper function defined
- ✅ Path definitions updated
- ✅ Data loading uses helper function
- ✅ Unified paths used

✅ **Notebook 03 (LogRAG):**
- ✅ Helper function defined
- ✅ Path definitions updated
- ✅ Data loading uses helper function
- ✅ Unified paths used

---

## Modified Files

| Notebook | Location | Status |
|----------|----------|--------|
| **Notebook 01** | `notebooks/01_lightad_benchmark.ipynb` | ✅ Ready |
| **Notebook 02** | `notebooks/02_logformer_benchmark.ipynb` | ✅ Ready |
| **Notebook 03** | `notebooks/03_lograg_benchmark.ipynb` | ✅ Ready |

---

## Update Scripts Created

| Script | Purpose |
|--------|---------|
| `scripts/update_all_notebooks_unified.py` | Initial update script (deprecated) |
| `scripts/fix_notebooks_unified.py` | Fixed data loading cells |
| `scripts/add_unified_paths.py` | Added path definitions to NB02/03 |

---

## Unified Split Files

| File | Size | Dataset | Split | Anomaly Rate |
|------|------|---------|-------|--------------|
| `hdfs_split_unified.npz` | 11 MB | HDFS | 80/10/10 | 2.93% |
| `bgl_split_unified.npz` | 21 MB | BGL | 70/15/15 | 10.23%/7.78%/4.70% |

**Location:** `/Users/ruby/dev/code-papers/data/splits/`

---

## Next Steps

### 1. Upload to Kaggle ⏳

```bash
cd /Users/ruby/dev/code-papers/data/splits

# Option A: Create new dataset
kaggle datasets create -p . \
  --title "unified-log-ad-splits" \
  --description "Unified preprocessing splits for HDFS and BGL"

# Option B: Update existing dataset
kaggle datasets version -p . \
  -m "Add unified splits (hdfs_split_unified.npz + bgl_split_unified.npz)"
```

**Files to upload:**
- `hdfs_split_unified.npz` (11 MB)
- `bgl_split_unified.npz` (21 MB)

### 2. Update Kaggle Notebooks ⏳

1. Push updated notebooks to GitHub
2. Sync Kaggle notebooks from GitHub
3. Verify notebooks can access unified splits

### 3. Test on Kaggle ⏳

**Notebook 01 (LightAD):**
- Expected runtime: ~10 minutes (CPU)
- Expected F1: ~0.996 (HDFS)

**Notebook 02 (LogFormer):**
- Expected runtime: ~1 hour (GPU T4)
- Expected F1: ~0.98-0.99 (HDFS), ~0.75-0.80 (BGL)

**Notebook 03 (LogRAG):**
- Expected runtime: ~30 minutes (GPU T4)
- Expected F1: ~0.85-0.90 (BGL)

### 4. Compare Results ⏳

Compare all 3 methods on:
- Same test set
- Same preprocessing
- Same evaluation metrics (Precision, Recall, F1)

Expected outcome: **Fair comparison** that can be used in thesis.

---

## Key Benefits

1. **Fair Comparison:** All methods use same test set → Valid comparison
2. **Reproducibility:** Fixed seed (42) + same splits → Reproducible results
3. **Transparency:** Clear 4-stage pipeline documented in methodology
4. **Thesis-Ready:** Results can be directly compared in thesis

---

## Documentation

| Document | Purpose |
|----------|---------|
| `methodology/UNIFIED_DATA_PREPROCESSING.md` | Full preprocessing pipeline |
| `methodology/PREPROCESSING_COMPARISON.md` | Compare 3 papers' original methods |
| `methodology/PREPROCESSING_README.md` | Quick start guide |
| `methodology/PREPROCESSING_SUMMARY_VI.md` | Vietnamese thesis summary |
| `NOTEBOOKS_UPDATE_SUMMARY.md` | This file - notebook update summary |

---

## Troubleshooting

**Issue:** Notebook can't find unified split files  
**Solution:** Verify Kaggle dataset is attached to notebook

**Issue:** KeyError when loading data  
**Solution:** Verify using `load_unified_split()` helper function

**Issue:** Wrong variable names in print statements  
**Solution:** Use `train_sequences`, `train_labels` (not `train_X`, `train_y`)

---

## Success Criteria

✅ **Phase 1: Preprocessing** (COMPLETE)
- ✅ HDFS preprocessing script
- ✅ BGL preprocessing script
- ✅ Unified splits generated
- ✅ Documentation written

✅ **Phase 2: Notebook Updates** (COMPLETE)
- ✅ Notebook 01 updated
- ✅ Notebook 02 updated
- ✅ Notebook 03 updated
- ✅ All notebooks verified

⏳ **Phase 3: Kaggle Integration** (PENDING)
- ⏳ Upload unified splits to Kaggle
- ⏳ Test notebooks on Kaggle
- ⏳ Verify results

⏳ **Phase 4: Results & Thesis** (PENDING)
- ⏳ Compare all 3 methods
- ⏳ Write methodology chapter
- ⏳ Write results chapter

---

**Last updated:** 2026-12-01 13:30 ICT  
**Status:** Ready for Kaggle upload 🚀
