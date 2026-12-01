# Log Anomaly Detection Thesis - Code Papers

**Student:** Ruby Nguyen  
**Advisor:** Dr. [Name]  
**Institution:** UIT-VNUHCM  
**Status:** ✅ Implementation Complete, ⏳ Testing Pending

---

## 🎯 Project Goal

Compare 3 log anomaly detection methods fairly:
- **LightAD** (ICSE 2024) - Classical ML baseline
- **LogFormer** (AAAI 2024) - Transformer-based
- **LogRAG** (ISSRE 2024) - RAG + LLM

**Problem:** Original papers use different data splits → Can't compare results fairly  
**Solution:** Unified preprocessing → Same test set for all → Valid comparison ✅

---

## 📂 Project Structure

```
code-papers/
├── data/
│   ├── raw/              # Original HDFS & BGL logs
│   └── splits/           # ✅ Unified splits (80/10/10, 70/15/15)
│       ├── hdfs_split.npz (82 MB)
│       └── bgl_split.npz (259 MB)
├── notebooks/
│   ├── 01_lightad_benchmark.ipynb    # ✅ Updated
│   ├── 02_logformer_benchmark.ipynb  # ✅ Updated
│   └── 03_lograg_benchmark.ipynb     # ✅ Updated
├── scripts/
│   ├── preprocess_hdfs_unified.py    # ✅ Generate HDFS splits
│   ├── preprocess_bgl_unified.py     # ✅ Generate BGL splits
│   ├── unified_preprocessing_template.py  # 📝 Template class
│   ├── update_notebook_01.py         # ✅ Auto-update NB01
│   ├── update_notebook_02.py         # ✅ Auto-update NB02
│   └── update_notebook_03.py         # ✅ Auto-update NB03
├── methodology/
│   ├── UNIFIED_METHODOLOGY.md           # 📖 Main protocol (20K)
│   ├── UNIFIED_DATA_PREPROCESSING.md    # 📖 Preprocessing details (13K)
│   ├── PREPROCESSING_COMPARISON.md      # 📖 Compare 3 papers (25K)
│   ├── PREPROCESSING_README.md          # 📖 Quick start guide (10K)
│   └── PREPROCESSING_SUMMARY_VI.md      # 📖 Tóm tắt tiếng Việt (20K)
├── LightAD/              # Paper implementation
├── LogFormer/            # Paper implementation
└── LogRAG/               # Paper implementation
```

---

## 🔧 Unified Preprocessing Pipeline

### Why Unified Preprocessing?

**Problem:** Each paper uses different preprocessing:
- LightAD: Manual regex, 80/20 split (no validation, no seed)
- LogFormer: Drain parser, unclear split ratio
- LogRAG: Aggressive text cleaning, minimal validation

➡️ **Can't compare fairly** because test sets are different!

**Solution:** 4-stage unified pipeline:

```
Raw Logs → [1] Parsing → [2] Grouping → [3] Splitting → [4] Vectorization
           (Drain)       (Session)      (Train/Val/Test)  (Method-specific)
```

**Key principle:**
- Stages 1-3: **UNIFIED** for all methods → Same test set
- Stage 4: **Method-specific** → Respect each method's approach

### Pipeline Details

| Stage | HDFS | BGL | Common |
|-------|------|-----|--------|
| **1. Parsing** | Drain (depth=4, st=0.5) | Drain (depth=4, st=0.5) | ✅ Same |
| **2. Grouping** | BlockId grouping | 20s sliding window (10s step) | ✅ Same strategy |
| **3. Splitting** | 80/10/10 stratified (seed=42) | 70/15/15 chronological | ✅ Same seed |
| **4. Vectorization** | Count / DistilBERT / BERT | Method-specific | ❌ Different |

### Documentation

| File | Purpose |
|------|---------|
| `PREPROCESSING_README.md` | Quick start guide |
| `UNIFIED_DATA_PREPROCESSING.md` | Full pipeline implementation |
| `PREPROCESSING_COMPARISON.md` | Compare 3 papers' original methods |
| `PREPROCESSING_SUMMARY_VI.md` | Tóm tắt cho đề cương (tiếng Việt) |
| `unified_preprocessing_template.py` | Python implementation |

---

## 🚀 Quick Start

### 1. Generate Unified Splits (Done ✅)

```bash
# HDFS: 80/10/10 split (460K/57K/57K blocks)
python3 scripts/preprocess_hdfs_unified.py

# BGL: 70/15/15 split (60K/13K/13K windows)
python3 scripts/preprocess_bgl_unified.py
```

**Output:** `data/splits/{hdfs,bgl}_split.npz`

---

### 2. Upload to Kaggle

Follow: `notebooks/KAGGLE_UPLOAD_INSTRUCTIONS.md`

1. Create Kaggle dataset: `unified-splits`
2. Upload both `.npz` files
3. Add to notebooks

---

### 3. Run Notebooks on Kaggle

All 3 notebooks updated to use unified splits:

**Notebook 01 (LightAD):**
- Load `hdfs_split.npz`
- Train KNN, DT, SLFN on train set
- Tune threshold on val set
- Evaluate on test set
- 5 runs with same test set

**Notebook 02 (LogFormer):**
- Load `hdfs_split.npz` + `bgl_split.npz`
- Convert to LogFormer format
- Train transformer with early stopping
- Evaluate on test set

**Notebook 03 (LogRAG):**
- Load `bgl_split.npz`
- Train DeepSVDD
- RAG + LLM verification
- Evaluate on test set

---

## 📊 Data Splits

### HDFS (575,061 blocks)
- **Train:** 460,050 blocks (80%) - 13,471 anomalies (2.93%)
- **Val:** 57,506 blocks (10%) - 1,684 anomalies (2.93%)
- **Test:** 57,505 blocks (10%) - 1,683 anomalies (2.93%)
- **Split:** Stratified random, seed=42
- **No overlap:** Block IDs verified

### BGL (86,419 windows)
- **Train:** 60,493 windows (70%) - 5,355 anomalies (8.85%)
- **Val:** 12,963 windows (15%) - 788 anomalies (6.08%)
- **Test:** 12,963 windows (15%) - 662 anomalies (5.11%)
- **Split:** Chronological order
- **Window:** 20s size, 10s step

---

## 📖 Documentation

### Essential (Start Here)
```
README.md                                    # This file - project overview
WORKING_RULES.md                             # ⭐ Working rules for Kiro CLI
progress.log                                 # ⭐ Project progress tracking
methodology/UNIFIED_METHODOLOGY.md           # Complete protocol (20K, 500+ lines)
notebooks/KAGGLE_UPLOAD_INSTRUCTIONS.md      # Step-by-step upload guide
S01.QuiTrinh.Mẫu 2_De cuong LVThS.md        # Thesis proposal (Vietnamese)
```

### Planning & Notes (Vietnamese)
```
de_cuong_chi_tiet_tong_hop.md               # Detailed thesis outline
ke_hoach_agent_executable.md                # Executable agent plan (109K)
ke_hoach_thuc_hien.md                       # Implementation plan
notes.md                                    # Working notes
```

### Reference
```
notebooks/README.md                          # Notebook overview
data/README.md                              # Dataset info
AGENTS.md                                   # GitNexus code intelligence
CLAUDE.md                                   # Claude AI assistance guide
```

### Analysis & Literature
```
literature/01_core_papers_summary.md        # 3 main papers analyzed
literature/02_literature_review_30plus.md   # 30+ papers review
reviews/{LightAD,LogFormer,LogRAG}_summary.md
experiments/01_lightad_reproduction_report.md
```

### Implementation Code
```
LightAD/README.md                           # LightAD implementation
LogFormer/README.md                         # LogFormer implementation  
LogRAG/README.md                            # LogRAG implementation
```

**Total docs:** 10 essential + 4 planning + 10 reference = **24 files** (cleaned from 50+)

---

## ✅ What's Done

- [x] Deep analysis of 3 papers
- [x] Designed unified methodology
- [x] Created preprocessing scripts
- [x] Generated unified splits (341 MB total)
- [x] Updated all 3 notebooks
- [x] Comprehensive documentation

---

## ⏳ Next Steps

1. **Upload unified-splits to Kaggle** (you)
2. **Test Notebook 01** on Kaggle with GPU
3. **Test Notebook 02** on Kaggle with GPU
4. **Test Notebook 03** on Kaggle with GPU
5. **Compare results** across all 3 methods
6. **Write thesis chapters** with findings

---

## 🎓 For Thesis

**Methodology Chapter:**
- Cite `methodology/UNIFIED_METHODOLOGY.md`
- Explain 80/10/10 and 70/15/15 split rationale
- Justify unified approach for fair comparison

**Results Chapter:**
- Compare all 3 methods on **same test set**
- Report mean ± std across runs
- Discuss differences from original papers

**Key Insight:**
> "By using unified data splits, we ensure fair comparison across methods. 
> Small performance differences (1-2% F1) from original papers are expected 
> due to different split strategies, but cross-method comparison remains valid."

---

## 📞 Support

**Questions about:**
- Methodology → Read `methodology/UNIFIED_METHODOLOGY.md`
- Kaggle upload → Read `notebooks/KAGGLE_UPLOAD_INSTRUCTIONS.md`
- Data splits → Check `data/splits/*.npz` files
- Code changes → Review `scripts/update_notebook_*.py`

---

## 🏆 Success Criteria

**Completed:**
✅ Unified methodology defined  
✅ Splits generated  
✅ Notebooks updated  

**Pending:**
⏳ Results on same test set  
⏳ Fair comparison achieved  
⏳ Thesis written  

---

**Last updated:** 2026-12-01  
**Status:** Notebook 02 fixed, ready for re-testing 🔧
