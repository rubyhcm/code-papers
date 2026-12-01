# Thesis - Log Anomaly Detection Comparison

**Student:** Ruby Nguyen  
**Advisor:** Dr. [Name]  
**Institution:** UIT-VNUHCM  
**Degree:** Master of Science in Computer Science  
**Status:** 📝 Writing (Chapter 3 updated)

---

## Structure

```
thesis/
├── thesis.tex              # Main thesis file
├── chapters/
│   ├── 01_introduction.tex       # Chapter 1: Giới thiệu
│   ├── 02_background.tex         # Chapter 2: Cơ sở lý thuyết (Part 1)
│   ├── 02_background_part2.tex   # Chapter 2: Cơ sở lý thuyết (Part 2)
│   └── 03_methodology.tex        # Chapter 3: Phương pháp nghiên cứu ✅ UPDATED
├── figures/
│   └── unified_pipeline.tex      # 4-stage pipeline diagram (TikZ)
├── tables/
│   └── preprocessing_comparison.tex  # Preprocessing comparison table
└── appendices/
```

---

## Recent Updates (2026-12-01)

### Chapter 3 - Methodology

**Status:** ✅ **MAJOR UPDATE COMPLETE**

**Changes:**
1. ✅ Added 4-stage unified preprocessing pipeline explanation
2. ✅ Updated HDFS numbers (actual from preprocessing: 460,048/57,506/57,507)
3. ✅ Updated BGL numbers (actual from preprocessing: 43,292/9,276/9,278)
4. ✅ Added data format specifications (session dicts)
5. ✅ Added .npz file structure documentation
6. ✅ Added implementation details (scripts, optimizations, runtime)
7. ✅ NEW: Section on Stage 4 - Vectorization (method-specific)
8. ✅ Created TikZ diagram for 4-stage pipeline
9. ✅ Created comparison table for preprocessing strategies

**Key sections updated:**
- Section 3.X: Data Splitting (Unified Protocol)
- NEW: Section 3.X.5: Vectorization (Method-Specific)

---

## Compilation

### Quick compile:
```bash
cd /Users/ruby/dev/code-papers/thesis
pdflatex thesis.tex
```

### Full compile with bibliography:
```bash
cd /Users/ruby/dev/code-papers/thesis
pdflatex thesis.tex
bibtex thesis
pdflatex thesis.tex
pdflatex thesis.tex
```

### Compile standalone figure:
```bash
cd /Users/ruby/dev/code-papers/thesis/figures
pdflatex unified_pipeline.tex
# Output: unified_pipeline.pdf
```

---

## Chapter Status

| Chapter | Status | Progress | Notes |
|---------|--------|----------|-------|
| **Ch 1: Introduction** | 📝 Draft | 80% | Needs update: add unified preprocessing contribution |
| **Ch 2: Background** | 📝 Draft | 85% | Needs update: cross-reference Ch3 preprocessing |
| **Ch 3: Methodology** | ✅ Updated | 90% | JUST UPDATED with unified preprocessing |
| **Ch 4: Results** | ⏳ Pending | 0% | Waiting for Kaggle experiments |
| **Ch 5: Discussion** | ⏳ Pending | 0% | Waiting for results |
| **Ch 6: Conclusion** | ⏳ Pending | 0% | Waiting for results |

---

## Key Numbers (Verified)

### HDFS_v1
- **Total blocks:** 575,061
- **Train:** 460,048 (80%) - 2.93% anomaly
- **Val:** 57,506 (10%) - 2.93% anomaly
- **Test:** 57,507 (10%) - 2.93% anomaly
- **Vocabulary:** 29 event templates
- **Seed:** 42

### BGL
- **Total windows:** 61,846 (20s window, 10s step)
- **Train:** 43,292 (70%) - 10.23% anomaly
- **Val:** 9,276 (15%) - 7.78% anomaly
- **Test:** 9,278 (15%) - 4.70% anomaly
- **Vocabulary:** 267,886 event templates (hash-based)
- **Parsed logs:** 4,713,493 (99.3% success)

---

## Citations Needed

Add these to `references.bib`:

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

@inproceedings{he2017drain,
  title={Drain: An Online Log Parsing Approach with Fixed Depth Tree},
  author={He, Pinjia and others},
  booktitle={ICWS},
  year={2017}
}

@misc{he2020loghub,
  title={LogHub: A Large Collection of System Log Datasets for AI-driven Log Analytics},
  author={He, Shilin and others},
  year={2020},
  url={https://github.com/logpai/loghub}
}
```

---

## TODO

### Immediate (Before next advisor meeting)
- [ ] Compile thesis and check for LaTeX errors
- [ ] Add figure references in text (`\ref{fig:unified-pipeline}`)
- [ ] Add table references in text (`\ref{tab:preprocessing-comparison}`)
- [ ] Verify all numbers consistent across chapters

### Short-term (Next 2 weeks)
- [ ] Update Chapter 1: Add unified preprocessing to contributions
- [ ] Update Chapter 2: Cross-reference Chapter 3 preprocessing
- [ ] Run experiments on Kaggle
- [ ] Start writing Chapter 4: Results

### Long-term (Next month)
- [ ] Complete all 6 chapters
- [ ] Get advisor feedback on full draft
- [ ] Revise based on feedback
- [ ] Prepare defense slides

---

## Related Documentation

| Document | Purpose |
|----------|---------|
| `methodology/UNIFIED_DATA_PREPROCESSING.md` | Full technical specification |
| `methodology/PREPROCESSING_SUMMARY_VI.md` | Vietnamese summary (use for thesis) |
| `THESIS_UPDATES.md` | Detailed update log |
| `NOTEBOOKS_UPDATE_SUMMARY.md` | Notebook updates for experiments |
| `README.md` | Main project README |

---

## LaTeX Tips

### Include TikZ figure:
```latex
\begin{figure}[htbp]
\centering
\resizebox{0.9\textwidth}{!}{\input{figures/unified_pipeline.tex}}
\caption{4-stage unified preprocessing pipeline}
\label{fig:unified-pipeline}
\end{figure}
```

### Include table:
```latex
\input{tables/preprocessing_comparison.tex}
```

### Cross-reference:
```latex
% In text
Như trình bày trong Section \ref{sec:data-splitting}, chúng tôi...

% To figure
Hình \ref{fig:unified-pipeline} minh họa...

% To table
Bảng \ref{tab:preprocessing-comparison} so sánh...
```

---

## Writing Guidelines

### Language
- **Main text:** Vietnamese (formal academic style)
- **Technical terms:** English (in italics) with Vietnamese explanation
- **Code/commands:** English (in monospace)
- **Citations:** Author-year format

### Structure
- Use `\section`, `\subsection`, `\subsubsection` hierarchy
- Each section starts with overview
- Include examples and figures for clarity
- End with summary/transition to next section

### Formatting
- Numbers: Use commas for thousands (575,061)
- Percentages: Format as 2.93% (not 0.0293)
- Equations: Centered with labels
- Code: Use `\texttt{}` or `\lstlisting` environment

---

## Review Checklist

Before submitting to advisor:
- [ ] All figures have captions and labels
- [ ] All tables have captions and labels
- [ ] All citations are correct
- [ ] No LaTeX errors or warnings
- [ ] Numbers consistent across chapters
- [ ] Cross-references work correctly
- [ ] PDF compiles successfully
- [ ] Spelling and grammar checked

---

**Last updated:** 2026-12-01 13:50 ICT  
**Next milestone:** Kaggle experiments → Chapter 4 results
