# Notebook 03 LangChain Import Error Fix

**Date:** 2026-12-01 15:30 ICT  
**Error:** `ModuleNotFoundError: No module named 'langchain.prompts'`  
**Status:** ✅ **FIXED**

---

## Problem

User encountered error when running Notebook 03 (LogRAG) on Kaggle:

```python
Traceback (most recent call last):
  File "/kaggle/working/code-papers/LogRAG/main.py", line 9, in <module>
    from postprocess import RAG
  File "/kaggle/working/code-papers/LogRAG/postprocess/RAG.py", line 3, in <module>
    from langchain.prompts import PromptTemplate
ModuleNotFoundError: No module named 'langchain.prompts'
```

**Additional warnings (non-critical):**
```
SyntaxWarning: invalid escape sequence '\p'
SyntaxWarning: invalid escape sequence '\]'
```

---

## Root Cause

### Issue 1: LangChain Version Mismatch

**Problem:**
- Notebook 03 installed langchain **without version pinning**: `!pip install -q langchain`
- LogRAG code requires **specific versions**: `langchain==0.2.14`
- LangChain has breaking changes between versions
- Module structure changed in newer versions

**LogRAG requirements.txt specifies:**
```
langchain==0.2.14
langchain_community==0.2.12
langchain_openai==0.1.22
openai==1.42.0
```

**Result:** Generic install may get latest version (0.3.x) which has different module structure.

### Issue 2: Syntax Warnings (Non-Critical)

**Problem:**
- LogRAG code uses raw strings without `r` prefix
- Python 3.12+ warns about invalid escape sequences
- Examples: `'\p'` should be `r'\p'`, `'\]'` should be `r'\]'`

**Impact:** Warnings only, doesn't affect functionality.

---

## Fix Applied

### Updated Dependencies Cell

**Before:**
```python
# ── 2. Install dependencies ─────────────────────────────────────────────────────
!pip install -q sentence-transformers scikit-learn tqdm pyyaml
!pip install -q langchain langchain-community langchain-openai
!pip install -q faiss-cpu openai

print('Dependencies installed.')
```

**After:**
```python
# ── 2. Install dependencies ─────────────────────────────────────────────────────
# Install with specific versions from LogRAG requirements.txt for compatibility
!pip install -q sentence-transformers scikit-learn tqdm pyyaml

# LangChain stack with pinned versions (critical for compatibility)
!pip install -q langchain==0.2.14 langchain-community==0.2.12 langchain-openai==0.1.22

# Vector store and OpenAI
!pip install -q faiss-cpu openai==1.42.0

print('Dependencies installed with pinned versions.')
```

**Key changes:**
- ✅ Added version pins: `langchain==0.2.14`
- ✅ Added version for openai: `openai==1.42.0`
- ✅ Added comments explaining why pinned versions are critical

---

## Why Version Pinning Is Critical

### LangChain Breaking Changes

**Version 0.2.x → 0.3.x:**
```python
# 0.2.x (what LogRAG expects)
from langchain.prompts import PromptTemplate  ✅
from langchain.chains import LLMChain          ✅

# 0.3.x (may have moved modules)
from langchain_core.prompts import PromptTemplate  ⚠️
from langchain_core.chains import LLMChain        ⚠️
```

**Without pinning:** Kaggle may install 0.3.x → Import errors!

---

## Verification

### Expected Behavior After Fix

**Cell 2 Output:**
```
Dependencies installed with pinned versions.
```

**Cell 7 (Run LogRAG) Output:**
```
(Warnings about escape sequences - safe to ignore)

Loading BGL data...
Training DeepSVDD...
Running RAG pipeline...
...
✅ LogRAG run complete
```

**No ModuleNotFoundError!** ✅

---

## Syntax Warnings Explanation

### What Are They?

```python
SyntaxWarning: invalid escape sequence '\p'
SyntaxWarning: invalid escape sequence '\]'
```

**Location:**
- `/LogRAG/prelogad/DeepSVDD/src/deepSVDD.py:18, 55, 91`
- `/LogRAG/prelogad/DeepSVDD/src/datasets/bgl.py:60`

**Cause:**
```python
# BAD (causes warning)
s = re.sub('\]|\[|\)|\(|\=|\,|\;', ' ', s)

# GOOD (no warning)
s = re.sub(r'\]|\[|\)|\(|\=|\,|\;', ' ', s)
```

**Impact:**
- ⚠️ **Warnings only** - code still works
- Not blocking - Python interprets correctly
- Should be fixed in LogRAG repo (not our notebooks)

**Action:** Ignore these warnings for now. They don't affect functionality.

---

## Action Required

### ⚠️ User Must Re-upload Notebook 03 to Kaggle

**Steps:**

1. **Verify local notebook fixed:**
   ```bash
   cd /Users/ruby/dev/code-papers/notebooks
   grep "langchain==0.2.14" 03_lograg_benchmark.ipynb
   # Should match
   ```

2. **Go to Kaggle:**
   - https://www.kaggle.com/code/jameshcm/03-lograg-benchmark
   - Click "Edit"

3. **Replace notebook:**
   - File → Import Notebook
   - Upload: `notebooks/03_lograg_benchmark.ipynb`

4. **Run from scratch:**
   - Runtime → Restart and run all
   - Cell 2 should install pinned versions
   - Cell 7 should run without ModuleNotFoundError

5. **Verify output:**
   - Check "Dependencies installed with pinned versions."
   - Check no ModuleNotFoundError in Cell 7
   - Warnings OK (escape sequences - ignore)

---

## Related Issues

### Issue: Why didn't original LogRAG paper have this problem?

**Answer:** 
- Original LogRAG likely developed with langchain 0.2.x
- Published before langchain 0.3.x breaking changes
- Requirements.txt pins to 0.2.14 (what they tested)

**Lesson:** Always pin dependency versions in production notebooks!

### Issue: Should we fix the escape sequence warnings?

**Answer:** No, not in notebooks. 

**Rationale:**
- Warnings in LogRAG source code (not our code)
- Would require modifying LogRAG repo files
- Doesn't affect functionality
- Out of scope for thesis benchmarking

**If needed:** Create PR to LogRAG repo separately.

---

## LangChain Version Compatibility Matrix

| LangChain Version | LogRAG Compatible? | Notes |
|-------------------|---------------------|-------|
| **0.2.14** | ✅ YES | Required version |
| 0.2.12-0.2.16 | ✅ Likely | Minor versions |
| 0.3.x | ❌ NO | Breaking changes |
| Latest (unpinned) | ❌ RISKY | May be 0.3.x+ |

**Recommendation:** Always use pinned versions from requirements.txt!

---

## Other Dependencies Check

**All LogRAG dependencies now pinned:**
```python
langchain==0.2.14           ✅
langchain-community==0.2.12 ✅
langchain-openai==0.1.22    ✅
openai==1.42.0              ✅
faiss-cpu                   ⚠️ No version (FAISS usually stable)
sentence-transformers       ⚠️ No version (usually compatible)
```

**Risk assessment:**
- **High risk:** langchain (breaking changes) → **PINNED** ✅
- **Medium risk:** openai (API changes) → **PINNED** ✅
- **Low risk:** faiss-cpu, sentence-transformers → OK to leave unpinned

---

## Testing Checklist

After re-uploading to Kaggle:

- [ ] ⏳ Cell 1: Clone repo (should succeed)
- [ ] ⏳ Cell 2: Install dependencies (verify "pinned versions" message)
- [ ] ⏳ Cell 3-6: Config and data loading (should succeed)
- [ ] ⏳ Cell 7: Run LogRAG main.py
  - [ ] May see escape sequence warnings (OK, ignore)
  - [ ] Should NOT see ModuleNotFoundError
  - [ ] Should complete with results
- [ ] ⏳ Cell 8+: Evaluation and results (should succeed)

---

## Files Modified

- ✅ `notebooks/03_lograg_benchmark.ipynb` - Cell 2 (dependencies)
- ✅ `NOTEBOOK_03_LANGCHAIN_FIX.md` - This documentation

---

## Summary

| Issue | Status | Action |
|-------|--------|--------|
| ModuleNotFoundError: langchain.prompts | ✅ Fixed | Re-upload notebook |
| SyntaxWarning: escape sequences | ⚠️ Ignore | No action needed |
| Version compatibility | ✅ Pinned | langchain==0.2.14 |

**Local:** Fixed ✅  
**Kaggle:** Needs re-upload ⏳

---

**Last updated:** 2026-12-01 15:32 ICT  
**Status:** Local notebook fixed with pinned versions, awaiting Kaggle upload! 📦
