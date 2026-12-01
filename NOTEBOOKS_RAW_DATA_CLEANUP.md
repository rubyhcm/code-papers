# Notebooks Raw Data References Cleanup

**Date:** 2026-12-01 15:12-15:20 ICT  
**Issue:** Notebooks 02 & 03 have unused raw data file references  
**Status:** ✅ **FIXED**

---

## Problem

After implementing unified preprocessing, notebooks still had leftover references to raw data files:

- `HDFS_LOG` → `/kaggle/input/logad-data/hdfs/HDFS.log`
- `HDFS_LABEL` → `/kaggle/input/logad-data/hdfs/anomaly_label.csv`
- `BGL_LOG` → `/kaggle/input/logad-data/bgl/BGL.log`

These were **defined but not used** for training (unified splits used instead), causing potential confusion and errors.

---

## Investigation

### Notebook 01 (LightAD)

```
✅ No BGL_LOG references
✅ Uses load_unified_split(BGL_SPLIT)
✅ Uses load_unified_split(HDFS_SPLIT)
```

**Status:** Already clean (fixed in previous session)

### Notebook 02 (LogFormer)

```
❌ Has HDFS_LOG, HDFS_LABEL, BGL_LOG definitions (Cell 3)
❌ Uses them in symlink cell (Cell 9)
✅ But actually uses load_unified_split(HDFS_SPLIT) for training (Cell 5)
❌ BGL pre-training skipped (not implemented)
```

**Problem:** Raw file references unused, symlink cell unnecessary.

**Symlink Cell (Cell 9) - REMOVED:**
```python
# ── 4. Symlink raw logs into LogFormer's expected log_data/ dir ───────────────
log_data_dir = os.path.join(LOGFORMER_DIR, 'log_data')

for src, name in [
    (HDFS_LOG,   'HDFS.log'),         # ❌ Unused - removed
    (HDFS_LABEL, 'anomaly_label.csv'), # ❌ Unused - removed
    (BGL_LOG,    'BGL.log'),           # ❌ Unused - removed
]:
    dst = os.path.join(log_data_dir, name)
    if not os.path.exists(dst):
        os.symlink(src, dst)
        print(f'Linked: {name}')
print('log_data dir:', os.listdir(log_data_dir))
```

**Rationale for removal:**
1. LogFormer uses unified splits (HDFS_SPLIT, BGL_SPLIT)
2. No raw log parsing happens in notebook
3. BGL pre-training skipped (not implemented)
4. Symlinks would fail if raw datasets not added to Kaggle

### Notebook 03 (LogRAG)

```
❌ Has BGL_LOG definition (Cell 3)
✅ But actually uses load_unified_split(BGL_SPLIT) (Cell 5)
✅ No actual usage of BGL_LOG
```

**Problem:** BGL_LOG defined but never used.

---

## Fixes Applied

### Notebook 01
- ✅ Already clean (no changes)

### Notebook 02
**Cell 3: Removed raw data definitions**
```diff
  HDFS_SPLIT = '/kaggle/input/benchmark-protocol-v1/splits/hdfs_split_unified.npz'
- HDFS_LOG    = '/kaggle/input/logad-data/hdfs/HDFS.log'
- HDFS_LABEL  = '/kaggle/input/logad-data/hdfs/anomaly_label.csv'
- BGL_LOG     = '/kaggle/input/logad-data/bgl/BGL.log'
  BGL_SPLIT  = '/kaggle/input/benchmark-protocol-v1/splits/bgl_split_unified.npz'
```

**Cell 9: Removed symlink creation**
```diff
- for src, name in [
-     (HDFS_LOG,   'HDFS.log'),
-     (HDFS_LABEL, 'anomaly_label.csv'),
-     (BGL_LOG,    'BGL.log'),
- ]:
-     dst = os.path.join(log_data_dir, name)
-     if not os.path.exists(dst):
-         os.symlink(src, dst)
```

**Result:** Cell 9 now empty or greatly reduced.

### Notebook 03
**Cell 3: Removed BGL_LOG definition**
```diff
  BGL_SPLIT  = '/kaggle/input/benchmark-protocol-v1/splits/bgl_split_unified.npz'
- BGL_LOG    = '/kaggle/input/logad-data/bgl/BGL.log'
```

---

## Why These Files Are Not Needed

### For Unified Preprocessing Approach:

**Before (Original papers):**
```
Raw logs (HDFS.log, BGL.log)
  → Parse with Drain
  → Group into sessions
  → Split train/test
  → Vectorize
  → Train models
```

**After (Unified approach):**
```
Unified splits (hdfs_split_unified.npz, bgl_split_unified.npz)
  → Already parsed ✅
  → Already grouped ✅
  → Already split ✅
  → Vectorize (method-specific)
  → Train models
```

**Benefit:** Skip steps 1-3, go directly to vectorization!

### Why Symlinks Failed:

The symlink cell would fail on Kaggle unless user adds these datasets:
- `hdfs-raw`
- `bgl-raw`

But these are **not needed** for unified preprocessing! Only `benchmark-protocol-v1` is needed.

---

## Verification

### Commands Run:

```bash
# Check for raw data references
grep -r "HDFS_LOG" notebooks/*.ipynb    # Should be 0 matches
grep -r "HDFS_LABEL" notebooks/*.ipynb  # Should be 0 matches
grep -r "BGL_LOG" notebooks/*.ipynb     # Should be 0 matches

# Check for unified split usage
grep -r "HDFS_SPLIT" notebooks/*.ipynb  # Should have matches
grep -r "BGL_SPLIT" notebooks/*.ipynb   # Should have matches
grep -r "load_unified_split" notebooks/*.ipynb  # Should have matches
```

### Results:

```
✅ Notebook 01: No raw data references, uses unified splits
✅ Notebook 02: No raw data references, uses unified splits
✅ Notebook 03: No raw data references, uses unified splits
```

---

## Impact on Kaggle Datasets

### Before (Would Need 3 Datasets):

1. `benchmark-protocol-v1` - Unified splits
2. `hdfs-raw` - Raw HDFS logs (for symlink)
3. `bgl-raw` - Raw BGL logs (for symlink)

### After (Only Need 1 Dataset):

1. `benchmark-protocol-v1` - Unified splits ✅

**Benefit:** Simpler setup, faster runs, no redundant data!

---

## Expected Behavior After Fix

### Notebook 01 (LightAD)

**Data Loading:**
```python
# HDFS
hdfs_train_seqs, hdfs_train_labels, ... = load_unified_split(HDFS_SPLIT)

# BGL
bgl_train_seqs, bgl_train_labels, ... = load_unified_split(BGL_SPLIT)
```

**No errors:** ✅

### Notebook 02 (LogFormer)

**Data Loading:**
```python
# HDFS
train_sequences, train_labels, ... = load_unified_split(HDFS_SPLIT)
```

**No symlink cell:** ✅  
**No errors:** ✅

### Notebook 03 (LogRAG)

**Data Loading:**
```python
# BGL
train_sequences, train_labels, ... = load_unified_split(BGL_SPLIT)
```

**No errors:** ✅

---

## Action Required

### ⚠️ **User Must Re-upload Notebooks 02 & 03 to Kaggle**

**Notebooks to re-upload:**
1. ✅ Notebook 01 - Already needs re-upload (from previous fix)
2. ✅ Notebook 02 - Needs re-upload (raw data refs removed)
3. ✅ Notebook 03 - Needs re-upload (BGL_LOG removed)

**Steps:**

1. **Verify local notebooks:**
   ```bash
   cd /Users/ruby/dev/code-papers/notebooks
   
   # Should return 0 (no matches)
   grep -c "HDFS_LOG" *.ipynb
   grep -c "BGL_LOG" *.ipynb
   grep -c "HDFS_LABEL" *.ipynb
   ```

2. **Go to Kaggle and update each notebook:**
   - Notebook 01: https://www.kaggle.com/code/jameshcm/01-lightad-benchmark
   - Notebook 02: https://www.kaggle.com/code/jameshcm/02-logformer-benchmark
   - Notebook 03: https://www.kaggle.com/code/jameshcm/03-lograg-benchmark

3. **For each:**
   - Edit → Import Notebook
   - Upload local `.ipynb` file
   - Verify cells look correct
   - Run from scratch

4. **Verify Kaggle dataset requirements:**
   - Only needs: `benchmark-protocol-v1`
   - Remove: `hdfs-raw`, `bgl-raw` (if previously added)

---

## Checklist

**Local notebooks:**
- [x] ✅ Notebook 01: No raw data refs
- [x] ✅ Notebook 02: No raw data refs (HDFS_LOG, HDFS_LABEL, BGL_LOG removed)
- [x] ✅ Notebook 03: No raw data refs (BGL_LOG removed)
- [x] ✅ All use `load_unified_split()`
- [x] ✅ Line breaks verified

**Kaggle notebooks:**
- [ ] ⏳ Re-upload Notebook 01 (USER)
- [ ] ⏳ Re-upload Notebook 02 (USER)
- [ ] ⏳ Re-upload Notebook 03 (USER)
- [ ] ⏳ Run and verify all 3 (USER)

**Kaggle datasets:**
- [ ] ⏳ Verify only `benchmark-protocol-v1` needed
- [ ] ⏳ Remove `hdfs-raw`, `bgl-raw` if added

---

## Related Issues

### Issue 1: Why did Cell 9 (symlinks) exist?

**Original LogFormer workflow:**
1. Clone LogFormer repo
2. Symlink raw logs into `LogFormer/log_data/`
3. Run LogFormer's preprocessing scripts
4. Train on preprocessed data

**Unified workflow:**
1. Clone LogFormer repo
2. Load unified splits directly (skip steps 2-3)
3. Train on unified data

**Result:** Symlink cell no longer needed!

### Issue 2: What if someone wants to run original LogFormer preprocessing?

**Answer:** Use the original LogFormer repo separately. These notebooks are for **benchmarking with unified splits**, not reproducing original preprocessing.

If needed, can create separate "original preprocessing" notebooks later.

---

## Files Modified

1. ✅ `notebooks/02_logformer_benchmark.ipynb`
   - Cell 3: Removed HDFS_LOG, HDFS_LABEL, BGL_LOG definitions
   - Cell 9: Removed symlink creation code

2. ✅ `notebooks/03_lograg_benchmark.ipynb`
   - Cell 3: Removed BGL_LOG definition

3. ✅ `NOTEBOOKS_RAW_DATA_CLEANUP.md` - This documentation

---

## Summary

| Notebook | Before | After | Status |
|----------|--------|-------|--------|
| **01** | ✅ Clean | ✅ Clean | No changes |
| **02** | ❌ HDFS_LOG, HDFS_LABEL, BGL_LOG | ✅ Only *_SPLIT | Fixed |
| **03** | ❌ BGL_LOG | ✅ Only BGL_SPLIT | Fixed |

**Result:** All 3 notebooks now **only use unified splits**, no raw data references!

**Next:** User must re-upload all 3 notebooks to Kaggle.

---

**Last updated:** 2026-12-01 15:20 ICT  
**Status:** Local fixes complete, awaiting Kaggle re-upload 📤
