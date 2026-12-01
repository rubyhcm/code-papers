# Thesis Chapter Updates Summary

**Date:** 2026-12-01  
**Status:** ✅ **CHAPTER 3 UPDATED**

---

## Overview

Cập nhật Chapter 3 (Methodology) để phản ánh unified preprocessing pipeline đã implement. Thêm chi tiết về 4-stage pipeline, actual numbers từ preprocessing, và rationale cho design decisions.

---

## Changes Made

### 1. Section 3.X - Data Splitting (Unified Protocol)

**Location:** `thesis/chapters/03_methodology.tex` lines ~398-620

**Major updates:**

#### Added: Problem statement
```latex
\textbf{Vấn đề với các nghiên cứu trước:}
- LightAD: 5 random splits khác nhau, không có validation
- LogFormer: Không rõ split strategy
- LogRAG: Aggressive text cleaning
→ Không thể so sánh công bằng!
```

#### Added: 4-stage pipeline overview
```latex
Stage 1: Parsing (shared)
Stage 2: Grouping (shared)
Stage 3: Splitting (shared)
Stage 4: Vectorization (method-specific)

Key principle: Stages 1-3 shared → Same test set → Fair comparison
```

#### Updated: HDFS numbers (corrected from preprocessing)
```latex
OLD:
- Train: 460,050 blocks
- Val: 57,506 blocks
- Test: 57,505 blocks

NEW:
- Train: 460,048 blocks (corrected from actual preprocessing)
- Val: 57,506 blocks
- Test: 57,507 blocks
- Vocabulary: 29 unique event templates
```

#### Updated: BGL numbers (actual from preprocessing)
```latex
OLD:
- Total: 86,419 windows
- Train: 60,493 windows (8.85% anomaly)
- Val: 12,963 windows (6.08% anomaly)
- Test: 12,963 windows (5.11% anomaly)

NEW:
- Total: 61,846 windows (actual from preprocessing)
- Train: 43,292 windows (10.23% anomaly)
- Val: 9,276 windows (7.78% anomaly)
- Test: 9,278 windows (4.70% anomaly)
- Vocabulary: 267,886 unique templates (hash-based)
- Parse success: 99.3%
```

#### Added: Data format specification
```latex
HDFS session format:
{
    'SessionId': 'blk_-123456789',
    'EventSequence': ['E5', 'E22', ...],
    'EventTemplates': ['Receiving block...', ...],
    'Label': 0,
    'NumEvents': 19
}

BGL window format:
{
    'SessionId': '2005-06-03-15:42:30',
    'EventSequence': ['E001', 'E002', ...],
    'EventTemplates': ['instruction cache...', ...],
    'Label': 1,
    'NumEvents': 15,
    'WindowStart': 1117838550.0,
    'WindowEnd': 1117838570.0
}
```

#### Added: .npz file structure
```latex
{
    'train_sessions': array of session dicts,
    'val_sessions': array of session dicts,
    'test_sessions': array of session dicts,
    'metadata': {
        'dataset': 'HDFS' or 'BGL',
        'split_ratio': '80/10/10' or '70/15/15',
        'split_strategy': 'stratified' or 'chronological',
        'random_seed': 42,
        ...
    }
}
```

#### Added: Implementation details
```latex
Scripts:
- scripts/preprocess_hdfs_unified.py (351 lines)
- scripts/preprocess_bgl_unified.py (~400 lines)

Key optimizations:
- BGL window creation: Vectorized groupby (3000x faster)
- Hash-based EventId (10x faster than template matching)
- Memory-efficient chunked processing

Runtime:
- HDFS: ~20 seconds
- BGL: ~10 minutes
```

#### Added: Reusability benefits
```latex
1. Same test set: All 3 methods on identical samples
2. Reproducibility: Fixed seed = exact splits
3. Efficiency: No re-parsing per method
4. Transparency: Full metadata for auditing
```

### 2. NEW Section: Stage 4 - Vectorization

**Location:** `thesis/chapters/03_methodology.tex` after Step 3 splitting

**Content:**

#### LightAD vectorization
- Count vector (bag-of-words)
- 29-dim (HDFS), need vocab limit for BGL
- Loses sequential order

#### LogFormer vectorization
- Token sequences with positional encoding
- Max length 512
- Special tokens: [PAD], [CLS], [SEP]

#### LogRAG vectorization
- Sentence-BERT embeddings (384-dim)
- all-MiniLM-L6-v2 model
- For DeepSVDD + RAG retrieval

#### Comparison table
```latex
| Method    | Representation  | Dimension      | Order? |
|-----------|-----------------|----------------|--------|
| LightAD   | Count vector    | 29 / 5K        | No     |
| LogFormer | Token sequence  | 512 × d_model  | Yes    |
| LogRAG    | Dense embedding | 384            | Partial|
```

#### Fairness justification
```latex
Method-specific vectorization is fair because:
1. Each method designed for specific representation
2. Test set still same (same sessions, different vectors)
3. Comparison valid (end-to-end performance evaluation)
```

---

## New Assets Created

### 1. Figure: 4-stage pipeline diagram

**File:** `thesis/figures/unified_pipeline.tex`  
**Type:** TikZ standalone diagram  
**Content:**
- Visual representation of 4 stages
- Color coding: Green (shared), Orange (method-specific)
- Annotations showing key benefit
- Background boxes grouping stages

**Usage in thesis:**
```latex
\begin{figure}[htbp]
\centering
\input{figures/unified_pipeline.tex}
\caption{4-stage unified preprocessing pipeline}
\label{fig:unified-pipeline}
\end{figure}
```

### 2. Table: Preprocessing comparison

**File:** `thesis/tables/preprocessing_comparison.tex`  
**Type:** LaTeX table  
**Content:**
- Compare 4 approaches: LightAD, LogFormer, LogRAG, Our Unified
- 10 aspects: Parser, Grouping, Split ratio, Strategy, Seed, Validation, Test reuse, Vectorization, Reproducibility, Fairness
- Uses checkmarks (✓) and crosses (❌)

**Usage in thesis:**
```latex
\input{tables/preprocessing_comparison.tex}
```

---

## Files Modified

| File | Lines Changed | Type |
|------|---------------|------|
| `thesis/chapters/03_methodology.tex` | ~200 lines | Updates + additions |
| `thesis/figures/unified_pipeline.tex` | 90 lines | New TikZ diagram |
| `thesis/tables/preprocessing_comparison.tex` | 80 lines | New comparison table |

---

## Cross-references to Update

### In Chapter 2 (Background)

Update dataset descriptions to reference unified preprocessing:

```latex
% OLD
Chúng tôi sử dụng HDFS_v1 và BGL từ LogHub.

% NEW
Chúng tôi sử dụng HDFS_v1 và BGL từ LogHub, được tiền xử lý 
thông qua unified protocol (xem Section \ref{sec:data-splitting} 
trong Chapter 3 để biết chi tiết).
```

### In Chapter 4 (Results)

Reference unified preprocessing when presenting results:

```latex
% At the beginning of results chapter
Tất cả kết quả trong chương này được đánh giá trên test sets 
từ unified preprocessing protocol (Chapter 3, Section \ref{sec:data-splitting}). 
Điều này đảm bảo so sánh công bằng giữa 3 phương pháp vì:
\begin{enumerate}
    \item Cùng test samples (Stages 1-3 shared)
    \item Cùng evaluation metrics
    \item Cùng hardware environment
\end{enumerate}
```

---

## Consistency Checks

### Numbers to verify across thesis:

**HDFS:**
- ✅ Total blocks: 575,061
- ✅ Train: 460,048 (80%)
- ✅ Val: 57,506 (10%)
- ✅ Test: 57,507 (10%)
- ✅ Anomaly rate: 2.93% (all splits)
- ✅ Vocab: 29 templates

**BGL:**
- ✅ Total windows: 61,846
- ✅ Train: 43,292 (70%)
- ✅ Val: 9,276 (15%)
- ✅ Test: 9,278 (15%)
- ✅ Anomaly rates: 10.23% / 7.78% / 4.70%
- ✅ Vocab: 267,886 templates
- ✅ Parsed logs: 4,713,493 (99.3%)

### Seeds to verify:
- ✅ Random seed: 42 (everywhere)
- ✅ Stratified split (HDFS): seed=42
- ✅ Model initialization: seed=42

---

## Compilation Instructions

### Compile standalone figure:
```bash
cd thesis/figures
pdflatex unified_pipeline.tex
# Output: unified_pipeline.pdf
```

### Compile full thesis:
```bash
cd thesis
pdflatex thesis.tex
bibtex thesis
pdflatex thesis.tex
pdflatex thesis.tex
# Output: thesis.pdf
```

---

## Related Documentation

| Document | Purpose |
|----------|---------|
| `methodology/UNIFIED_DATA_PREPROCESSING.md` | Full technical specification |
| `methodology/PREPROCESSING_COMPARISON.md` | Detailed comparison of 3 papers |
| `methodology/PREPROCESSING_SUMMARY_VI.md` | Vietnamese summary for thesis |
| `NOTEBOOKS_UPDATE_SUMMARY.md` | Notebook updates for Kaggle |
| `THESIS_UPDATES.md` | This document |

---

## TODO for Chapter 3

- [ ] Add figure reference in text: `\ref{fig:unified-pipeline}`
- [ ] Add table reference in text: `\ref{tab:preprocessing-comparison}`
- [ ] Update Step 4 (Model Training) với method-specific vectorization details
- [ ] Add subsection về "Threats to Validity" discussing unified approach trade-offs
- [ ] Consider adding algorithm pseudocode boxes for clarity

---

## TODO for Other Chapters

### Chapter 1 (Introduction)
- [ ] Mention unified preprocessing as contribution
- [ ] Add "Fair comparison enabled by unified protocol" to contributions list

### Chapter 2 (Background)
- [ ] Cross-reference to Chapter 3 preprocessing
- [ ] Update dataset statistics to match preprocessing output

### Chapter 4 (Results)
- [ ] Reference unified splits in experimental setup
- [ ] Explain any differences from original papers due to preprocessing

### Chapter 5 (Discussion)
- [ ] Discuss unified preprocessing benefits
- [ ] Address potential threats to validity
- [ ] Compare with original paper results

### Chapter 6 (Conclusion)
- [ ] List unified preprocessing protocol as key contribution
- [ ] Mention reusability of splits for future research

---

## LaTeX Packages Required

Ensure these packages are loaded in `thesis.tex`:

```latex
\usepackage{tikz}
\usetikzlibrary{shapes,arrows,positioning,fit,backgrounds}
\usepackage{booktabs}  % For professional tables
\usepackage{multirow}  % For table cells spanning rows
\usepackage{array}     % For column formatting
```

---

## Citation Updates

Add these references if not already present:

```bibtex
@inproceedings{yu2024lightad,
  title={Deep Learning or Classical Machine Learning? An Empirical Study on Log-Based Anomaly Detection},
  author={Yu, Xiaoyun and others},
  booktitle={ICSE},
  year={2024}
}

@inproceedings{gu2024logformer,
  title={Logformer: A Pre-train and Tuning Pipeline for Log Anomaly Detection},
  author={Gu, Hongcheng and others},
  booktitle={AAAI},
  year={2024}
}

@inproceedings{jiang2024lograg,
  title={LogRAG: Log Anomaly Detection with Retrieval Augmented Generation},
  author={Jiang, Hongda and others},
  booktitle={ISSRE},
  year={2024}
}
```

---

## Success Metrics

**Completed:**
- ✅ Chapter 3 updated with unified preprocessing details
- ✅ 4-stage pipeline explained with rationale
- ✅ Actual numbers from preprocessing integrated
- ✅ Data format documented
- ✅ Implementation details added
- ✅ TikZ diagram created
- ✅ Comparison table created

**Pending:**
- ⏳ Compile and verify LaTeX compiles without errors
- ⏳ Cross-reference updates in other chapters
- ⏳ Advisor review and feedback incorporation

---

**Last updated:** 2026-12-01 13:45 ICT  
**Next review:** After full thesis compilation
