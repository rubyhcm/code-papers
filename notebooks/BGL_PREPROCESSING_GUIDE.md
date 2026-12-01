# BGL Preprocessing for LogFormer - Implementation Guide

**Date:** 2026-12-01  
**Status:** Alternative to skipping BGL

## Why BGL Preprocessing is Needed

LogFormer requires **embedding sequences** (768-dim vectors), not raw text.

**Pipeline:**
```
Raw logs → Drain parsing → Templates → SentenceTransformer → Embeddings (768-dim)
```

## Two Options

### Option 1: Skip BGL (Current) ⚡ FAST
- **Time:** Ready now
- **Effort:** None
- **Result:** HDFS only
- **For thesis:** Explain in limitations

### Option 2: Add BGL Preprocessing 🔧 COMPLETE
- **Time:** ~30-60 min (on Kaggle GPU)
- **Effort:** Add 1 preprocessing cell
- **Result:** HDFS + BGL ✅
- **For thesis:** Full comparison

## Implementation: Add BGL Preprocessing Cell

### Step 1: Install Dependencies

Add cell **before** conversion cell:

```python
# Install SentenceTransformer
!pip install sentence-transformers -q
```

### Step 2: Add Preprocessing Cell

Insert new cell with code from `scripts/bgl_preprocessing_cell.py`:

**What it does:**
1. ✅ Parse `BGL.log` with Drain (extract templates)
2. ✅ Embed templates with SentenceTransformer (768-dim)
3. ✅ Map sessions → embedding sequences
4. ✅ Save as `BGL_training.npz`, `BGL_testing.npz`

**Expected output:**
```
Step 1: Parsing BGL logs with Drain...
  Found: data/raw/bgl/BGL.log (708.8 MB)
  ✓ Drain parsing complete
  Templates: 377 unique patterns

Step 2: Embedding templates...
  Device: cuda
  Encoding templates... 100%
  Embedding shape: (377, 768)

Step 3: Mapping logs to embeddings...
  100% 4,747,963 logs

Step 4: Converting sessions...
  Train: 60,493 sessions
  Val:   12,963 sessions  
  Test:  12,963 sessions

Step 5: Saving preprocessed data...
  ✓ Saved: BGL_training.npz
  ✓ Saved: BGL_testing.npz
```

### Step 3: Update Training Cells

**Current (HDFS only):**
```python
# Skip BGL pre-training
print('BGL pre-training skipped...')
```

**Updated (HDFS + BGL):**
```python
# Train on BGL
!python train_transformer.py \
    --log_name BGL \
    --window_size {WINDOW_SIZE} \
    --mode classifier \
    ...
```

### Step 4: Update Results & Plots

Restore original results structure:

```python
results = {
    'metadata': {...},
    'bgl': {
        'pretrain': parse_logformer_log('pretrain_bgl.log'),
        'tuned':    parse_logformer_log('tune_bgl.log'),
    },
    'hdfs': {
        'pretrain': parse_logformer_log('pretrain_hdfs.log'),
        'tuned':    parse_logformer_log('tune_hdfs.log'),
    },
}
```

## Time Estimates (on Kaggle GPU)

| Step | Time |
|------|------|
| Drain parsing | ~5-10 min |
| Template embedding | ~2-3 min |
| Log mapping | ~10-15 min |
| Session conversion | ~5-10 min |
| BGL training | ~20-30 min |
| **Total** | **~45-70 min** |

## Recommendation

**For thesis quality:** ✅ **Add BGL preprocessing** (Option 2)

**Reasons:**
1. Paper gốc dùng BGL → chúng ta cũng nên test
2. Fair comparison: LogFormer on HDFS + BGL
3. Only 1 hour extra work
4. More complete evaluation

**When to skip:**
- Deadline tight (< 1 day)
- Kaggle quota low
- HDFS results sufficient for comparison

## Files Provided

- `scripts/bgl_preprocessing_cell.py` - Full preprocessing code
- This document - Implementation guide

## Next Steps

1. **Decision:** Skip BGL (current) or add preprocessing?
2. **If add:** Copy code from `bgl_preprocessing_cell.py` to notebook
3. **Update:** Remove "skip BGL" cells, restore training cells
4. **Test:** Run on Kaggle (~1 hour)
5. **Result:** Full LogFormer evaluation on HDFS + BGL ✅

---

**Current Status:** BGL skipped (HDFS only)  
**Recommended:** Add BGL preprocessing for complete evaluation
