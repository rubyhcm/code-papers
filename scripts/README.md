# Scripts - Unified Methodology Implementation

**Purpose:** Automation scripts for data preprocessing and notebook updates

---

## 📂 Directory Structure

```
scripts/
├── preprocess_hdfs_unified.py    # HDFS 80/10/10 split generator
├── preprocess_bgl_unified.py     # BGL 70/15/15 split generator
├── update_notebook_01.py         # Notebook 01 auto-updater
├── update_notebook_02.py         # Notebook 02 auto-updater
└── update_notebook_03.py         # Notebook 03 auto-updater
```

**Total:** 5 active scripts

---

## 🚀 Usage

### 1. Preprocessing Scripts

**Generate HDFS splits:**
```bash
python3 scripts/preprocess_hdfs_unified.py
```
- Input: `data/raw/hdfs_v1/preprocessed/Event_occurrence_matrix.csv`, `anomaly_label.csv`
- Output: `data/splits/hdfs_split.npz` (82 MB)
- Split: 80/10/10 stratified random, seed=42

**Generate BGL splits:**
```bash
python3 scripts/preprocess_bgl_unified.py
```
- Input: `data/raw/bgl/BGL.log`
- Output: `data/splits/bgl_split.npz` (259 MB)
- Split: 70/15/15 chronological

---

### 2. Notebook Update Scripts

**Update Notebook 01 (LightAD):**
```bash
python3 scripts/update_notebook_01.py
```
- Replaces 5-shuffle logic with unified split loader
- Adds validation threshold tuning
- Updates to same test set across runs

**Update Notebook 02 (LogFormer):**
```bash
python3 scripts/update_notebook_02.py
```
- Removes Drain parsing and preprocessing cells
- Adds unified split loader
- Adds format conversion cells

**Update Notebook 03 (LogRAG):**
```bash
python3 scripts/update_notebook_03.py
```
- Removes BGL parsing and windowing cells
- Adds unified BGL split loader
- Updates DeepSVDD to use validation

---

## 📝 Notes

- All scripts are **idempotent** (safe to run multiple times)
- Scripts modify notebooks in-place (backup recommended)
- Preprocessing scripts verify input files before processing
- Update scripts output detailed logs of changes made

---

## ✅ Status

All scripts tested and working as of 2026-11-30.
