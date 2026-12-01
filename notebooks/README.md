# Kaggle Notebooks — LogAD Benchmark

Ba notebooks để train/test trên Kaggle GPU, following original paper methodologies.  
Tất cả đều **clone code từ** `https://github.com/rubyhcm/code-papers`.

---

## 📓 Notebook 01 — LightAD (ICSE 2024)

**Status:** ✅ Ready to run | **Updated:** 2026-11-27

### Quick Info
- **Models:** KNN, Decision Tree, SLFN (MLP)
- **Data split:** 5 random shuffled splits (80/20 train/test)
- **Validation set:** ❌ None (paper uses fixed hyperparameters)
- **Hyperparameters:** Fixed (KNN k=1, DT default, SLFN h=25)
- **Can compare with paper:** ✅ Yes (auto-comparison included)
- **GPU:** Optional (faster for SLFN)
- **Runtime:** ~15-20 minutes

### Expected Results (from Paper Table 2)
| Model | F1 |
|-------|-----|
| KNN | 0.9967 |
| DT | 0.9964 |
| SLFN | 0.9960 |

### Documentation
- 📖 **[01_REPRODUCTION_NOTES.md](01_REPRODUCTION_NOTES.md)** — READ THIS FIRST
- 🔍 **[QUICK_REFERENCE.md](QUICK_REFERENCE.md)** — Quick lookup table
- 📋 **[NOTEBOOK_UPDATE_SUMMARY.md](NOTEBOOK_UPDATE_SUMMARY.md)** — Change details
- ✅ **[UPDATE_COMPLETE.md](UPDATE_COMPLETE.md)** — Summary of work done

### Validation Criteria
- ✅ Perfect: |F1 diff| ≤ 0.005 (0.5%)
- ⚠️ Good: |F1 diff| ≤ 0.01 (1%)
- ❌ Issue: |F1 diff| > 0.01

### Workflow
```
git clone https://github.com/rubyhcm/code-papers → LightAD/
↓
Load Event_occurrence_matrix.csv (preprocessed)
↓
Create 5 shuffled splits (80/20, stratified)
↓
Train KNN / DT / SLFN with fixed params
↓
Compare with Paper Table 2
↓
lightad_results.json + visualization
```

---

## 📓 Notebook 02 — LogFormer (AAAI 2024)

**Status:** 🚧 To be created  

### Planned Workflow
```
git clone → LogFormer/
↓
parse_log.py (Drain)
↓
preprocess (SentenceTransformer)
↓
train_transformer.py --log_name BGL/HDFS
↓
tune_transformer.py --tune_mode adapter
↓
logformer_results.json
```

- **GPU required** (T4 or P100)
- ~2-4 hours (pre-train + fine-tune)

---

## 📓 Notebook 03 — LogRAG (ISSRE 2024)

**Status:** 🚧 To be created

### Planned Workflow
```
git clone → LogRAG/
↓
Drain parse → structured CSV
↓
SentenceTransformer encoder
↓
DeepSVDD train (normal logs only)
↓
RAG post-process (FAISS + LLM verify)
↓
lograg_results.json
```

- **GPU required**
- OpenAI API key (optional) → Kaggle Secrets `OPENAI_API_KEY`
- Local LLM option available (~14GB VRAM)

---

## Kaggle Dataset Setup

### Option 1: Separate datasets (Recommended for Notebook 01)
```
hdfs-raw/               # From LogHub preprocessing
├── Event_occurrence_matrix.csv
├── anomaly_label.csv
├── Event_traces.csv
└── HDFS.log_templates.csv

bgl-raw/                # From LogHub
└── BGL.log
```

### Option 2: Combined dataset (For all notebooks)
```
logad-data/
├── hdfs/
│   ├── HDFS.log           (~2.7 GB)
│   └── anomaly_label.csv  (~12 MB)
└── bgl/
    └── BGL.log            (~1.8 GB)
```

Download: https://zenodo.org/record/8196385

---

## Output Files

Download từ `/kaggle/working/`:

```
lightad_results/
├── lightad_results.json
├── lightad_results.png       # 3-panel comparison with paper
└── lightad_runtime.png

logformer_results/
├── logformer_results.json
├── logformer_results.png
└── logformer_curves.png

lograg_results/
├── lograg_results.json
└── lograg_results.png
```

Copy vào `results/` của repo để tích hợp vào Chapter 4.

---

## 🚀 Getting Started (Notebook 01)

### 1. Read documentation:
```bash
notebooks/01_REPRODUCTION_NOTES.md  # Start here
notebooks/QUICK_REFERENCE.md        # Quick lookup
```

### 2. On Kaggle:
- Add datasets: `hdfs-raw`, `bgl-raw`
- Open `01_lightad_benchmark.ipynb`
- Select GPU runtime (optional, faster for SLFN)
- Run all cells

### 3. Check results:
- Compare with paper Table 2
- Verify F1 diff ≤ ±0.5%
- Save outputs for thesis

---

## 📚 Documentation Structure

```
notebooks/
├── 01_lightad_benchmark.ipynb        # Main notebook (READY ✅)
├── 01_REPRODUCTION_NOTES.md          # Detailed methodology guide
├── QUICK_REFERENCE.md                # Quick lookup table
├── NOTEBOOK_UPDATE_SUMMARY.md        # Change details & Q&A
├── UPDATE_COMPLETE.md                # Summary of work done
└── README.md                         # This file
```

---

## ✅ Checklist (Notebook 01)

**Before running:**
- [ ] Read `01_REPRODUCTION_NOTES.md`
- [ ] Add Kaggle datasets (hdfs-raw, bgl-raw)
- [ ] Understand expected results (F1 ~0.996)
- [ ] Know validation criteria (±0.5% perfect)

**After running:**
- [ ] F1 matches paper (±1%)
- [ ] Outputs saved (`lightad_results.json`)
- [ ] Visualizations generated
- [ ] Results documented for thesis
- [ ] Ready for Notebook 02

---

## 🎯 Workflow Overview

```
1. Run Notebook 01 (LightAD) ✅
   ↓
   Establish baseline results
   ↓
2. Run Notebook 02 (LogFormer) 🚧
   ↓
   Compare with baseline
   ↓
3. Run Notebook 03 (LogRAG) 🚧
   ↓
   Full comparison across all methods
   ↓
4. Write Thesis Chapter 4-5
   ↓
   Defense 🎓
```

---

## 🎓 For Thesis

Each notebook produces results for:
- **Chapter 4:** Experimental Results (RQ1-RQ3)
- **Chapter 5:** Discussion & Analysis (RQ4)

Combined analysis across all 3 methods forms the core contribution.

---

## 📞 Support

Questions about Notebook 01? Check:
1. `01_REPRODUCTION_NOTES.md` for detailed methodology
2. `QUICK_REFERENCE.md` for FAQ
3. `NOTEBOOK_UPDATE_SUMMARY.md` for implementation details
4. LightAD paper (ICSE 2024) Section 4
