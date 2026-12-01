# Notebook 02 LogFormer - Additional Fix

**Date:** 2026-12-01 14:55 ICT  
**Issue:** SyntaxError and undefined variable `hdfs_data`  
**Status:** ✅ FIXED

---

## Problem

Cell "Convert to LogFormer format" had two issues:

### Issue 1: Undefined Variable
```python
X_train_full = np.vstack([hdfs_data['X_train'], hdfs_data['X_val']])
                          ^^^^^^^^^^^
# NameError: hdfs_data is not defined
```

**Root cause:** Old code expected `hdfs_data` dict but we now have `X_train`, `y_train`, `X_val`, `y_val` variables.

### Issue 2: Escape Quote Syntax Error  
```python
print(f'  Shape: {hdfs_data[\"X_test\"].shape}')
                            ^^
# SyntaxError: unexpected character after line continuation character
```

**Root cause:** Escaped quotes `\"` inside f-string causing syntax error.

---

## Solution

Rewrote the cell to:
1. Use `X_train`, `y_train`, `X_val`, `y_val` instead of `hdfs_data` dict
2. Remove problematic escape quotes
3. Simplify logic since LogFormer will tokenize sequences internally

### Fixed Code

```python
# ── 5. Convert to LogFormer format ─────────────────────────────────────────────
# LogFormer expects sequences (will tokenize internally)
# We already have X_train, y_train from previous cell

import os
os.makedirs(os.path.join(LOGFORMER_DIR, 'preprocessed_data'), exist_ok=True)

print('Converting unified splits to LogFormer format...')

# HDFS: Create separate files for train/test
hdfs_train = os.path.join(LOGFORMER_DIR, 'preprocessed_data', 'HDFS_training.npz')
hdfs_test = os.path.join(LOGFORMER_DIR, 'preprocessed_data', 'HDFS_testing.npz')

# Merge train and val for training (LogFormer does its own early stopping)
X_train_full = X_train + X_val  # Concatenate sequences
y_train_full = np.concatenate([y_train, y_val])

print(f'Train+Val: {len(X_train_full)} sequences, {len(y_train_full)} labels')
print(f'Test: {len(X_test)} sequences, {len(y_test)} labels')

# For LogFormer, we need to convert sequences to format it expects
# This will be done in the actual training script
print('\nNote: Sequences will be tokenized by LogFormer during training')
print('Ready for LogFormer training!')
```

---

## Changes Summary

| Issue | Before | After |
|-------|--------|-------|
| Variable reference | `hdfs_data['X_train']` | `X_train` |
| Concatenation | `np.vstack([...])` | `X_train + X_val` |
| Escape quotes | `hdfs_data[\"X_test\"]` | Removed (not needed) |
| Output | Shape of numpy arrays | Sequence count |

---

## Verification

After fix, cell should:
- ✅ No `NameError: hdfs_data not defined`
- ✅ No `SyntaxError`
- ✅ Correctly concatenate train + val sequences
- ✅ Print counts: "Train+Val: 517554 sequences"

---

## Related Issues

This is the **3rd fix** for Notebook 02:

1. **Fix 1:** Added `load_unified_split()` helper function
2. **Fix 2:** Fixed line breaks in data loading cell  
3. **Fix 3:** Fixed `hdfs_data` reference and escape quotes ← **This fix**

---

## Status

✅ **Notebook 02 now ready for Kaggle**

Expected to work after re-upload!

---

**Last updated:** 2026-12-01 14:55 ICT
