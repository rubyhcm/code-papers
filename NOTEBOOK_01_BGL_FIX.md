# Notebook 01 BGL Loading Fix

**Date:** 2026-12-01 15:10 ICT  
**Issue:** `NameError: name 'BGL_LOG' is not defined`  
**Status:** ✅ **FIXED**

---

## Problem

User encountered error when running Notebook 01 on Kaggle:

```python
NameError: name 'BGL_LOG' is not defined
```

**Root cause:**
- User was running **old version** of notebook on Kaggle
- Old version tried to parse BGL.log directly (manual parsing)
- New version (local) uses unified split (`load_unified_split(BGL_SPLIT)`)
- Kaggle notebook not updated after unified preprocessing changes

---

## Investigation

### Local Notebook Check

```bash
✅ No BGL_LOG references found in notebook
✅ BGL_SPLIT properly defined in Cell 3
✅ load_unified_split(BGL_SPLIT) used in Cell 14
```

**Conclusion:** Local notebook is correct, Kaggle version is outdated.

### Additional Issue Found

**Line breaks missing:**
- 95 lines missing `\n` endings
- Caused by previous fix script using `.split('\n')` without preserving newlines
- Fixed automatically

---

## Fixes Applied

### 1. Line Breaks (Already Applied)

**Before:**
```python
['line1', 'line2', 'line3']  # Missing \n
```

**After:**
```python
['line1\n', 'line2\n', 'line3']  # Correct
```

**Impact:** Fixed 95 lines

### 2. BGL Loading (Already Correct)

**Old approach (removed):**
```python
# BAD: Parse BGL.log directly
with open(BGL_LOG, 'rb') as f:
    for i, raw in enumerate(f):
        line = raw.decode('utf-8').strip()
        # ... manual parsing
```

**New approach (current):**
```python
# GOOD: Use unified split
bgl_train_seqs, bgl_train_labels, bgl_val_seqs, bgl_val_labels, \
bgl_test_seqs, bgl_test_labels, bgl_metadata = load_unified_split(BGL_SPLIT)
```

**Benefits:**
- ✅ Uses unified preprocessing (consistent with HDFS)
- ✅ No need for BGL_LOG variable
- ✅ Faster (no parsing overhead)
- ✅ Consistent test set across all methods

---

## Action Required

### ⚠️ **MUST Re-upload Notebook 01 to Kaggle**

**Steps:**

1. **Verify local notebook is correct:**
   ```bash
   cd /Users/ruby/dev/code-papers/notebooks
   cat 01_lightad_benchmark.ipynb | grep -c "BGL_LOG"
   # Should output: 0
   
   cat 01_lightad_benchmark.ipynb | grep -c "BGL_SPLIT"
   # Should output: 2 or more
   ```

2. **Go to Kaggle:**
   - https://www.kaggle.com/code/jameshcm/01-lightad-benchmark
   - Click "Edit"

3. **Replace notebook:**
   - File → Import Notebook
   - Upload: `/Users/ruby/dev/code-papers/notebooks/01_lightad_benchmark.ipynb`
   - Or copy-paste all cells

4. **Verify cells:**
   - Cell 3: Should have `BGL_SPLIT = '/kaggle/input/...'`
   - Cell 14: Should have `load_unified_split(BGL_SPLIT)`
   - No cells should have `BGL_LOG`

5. **Run from scratch:**
   - Runtime → Restart and run all
   - Should complete without errors

---

## Expected Behavior After Fix

### Cell 3 Output:
```
      11.0 MB  /kaggle/input/.../hdfs_split_unified.npz
      21.0 MB  /kaggle/input/.../bgl_split_unified.npz
```

### Cell 14 Output:
```
Loading BGL from unified split...
BGL metadata: {'dataset': 'BGL', ...}
  Train: 43,292 windows
  Val:   9,276 windows
  Test:  9,278 windows
  Vocab: 267,886 event templates
  Anomaly rates: train=0.1023, val=0.0778, test=0.0470

Converted to LightAD format (- = normal, ANOMALY = anomaly)
  Train: 43,292 | Val: 9,276 | Test: 9,278
```

### No Errors Expected ✅

---

## Verification Checklist

Before running on Kaggle, verify:

- [ ] ✅ Local notebook has no `BGL_LOG` references
- [ ] ✅ Local notebook has `BGL_SPLIT` definition
- [ ] ✅ Line breaks fixed (95 lines)
- [ ] ✅ `load_unified_split()` function exists (Cell 4-5)
- [ ] ✅ Kaggle dataset added: `benchmark-protocol-v1`
- [ ] ⏳ **Re-upload notebook to Kaggle** (USER ACTION REQUIRED)
- [ ] ⏳ Run on Kaggle and verify (USER ACTION REQUIRED)

---

## Related Issues

### Issue 1: Why did this happen?

**Timeline:**
1. Original notebook used manual BGL.log parsing
2. We created unified preprocessing (Nov 30)
3. We updated notebooks to use unified splits (Dec 1 morning)
4. User uploaded notebooks to Kaggle **before** unified split update
5. We fixed notebooks **after** Kaggle upload
6. User ran old Kaggle version → error

**Prevention:** Always re-upload notebooks after local fixes.

### Issue 2: Line breaks

**Cause:** Previous fix script used:
```python
nb['cells'][i]['source'] = new_source.split('\n')
```

This removes `\n` from each line. Should use:
```python
lines = new_source.split('\n')
nb['cells'][i]['source'] = [line + '\n' for line in lines[:-1]] + [lines[-1]]
```

**Fixed:** Automatically corrected in this session.

---

## Status Summary

| Component | Status | Notes |
|-----------|--------|-------|
| Local notebook | ✅ Fixed | No BGL_LOG, uses BGL_SPLIT |
| Line breaks | ✅ Fixed | 95 lines corrected |
| Kaggle notebook | ⏳ **Outdated** | User must re-upload |
| Test run | ⏳ Pending | After re-upload |

---

## Next Steps

1. **User:** Re-upload notebook 01 to Kaggle
2. **User:** Run notebook on Kaggle with GPU
3. **User:** Verify HDFS results (should be F1=1.0)
4. **User:** Check BGL results (semantic matching, 10-30 min)
5. **Then:** Proceed to notebook 02 (LogFormer)

---

## Files Modified

- ✅ `notebooks/01_lightad_benchmark.ipynb` - Line breaks fixed
- ✅ `NOTEBOOK_01_BGL_FIX.md` - This documentation

---

**Last updated:** 2026-12-01 15:12 ICT  
**Action required:** Re-upload to Kaggle! 📤
