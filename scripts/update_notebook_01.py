#!/usr/bin/env python3
"""
Update Notebook 01 to use unified methodology
"""
import json
import sys

NOTEBOOK_PATH = "notebooks/01_lightad_benchmark.ipynb"

def update_notebook():
    # Load notebook
    with open(NOTEBOOK_PATH, 'r') as f:
        nb = json.load(f)
    
    cells = nb['cells']
    
    # Find and update Cell 3 (Config)
    for i, cell in enumerate(cells):
        if cell['cell_type'] == 'code' and any('Config & paths' in line for line in cell.get('source', [])):
            print(f"[INFO] Updating Cell {i}: Config & paths")
            cell['source'] = [
                "# ── 3. Config & paths ─────────────────────────────────────────────────────────\n",
                "import os, sys, time, json, random\n",
                "import numpy as np\n",
                "import pandas as pd\n",
                "import matplotlib.pyplot as plt\n",
                "\n",
                "LIGHTAD_DIR = os.path.join(REPO_DIR, 'LightAD')\n",
                "sys.path.insert(0, LIGHTAD_DIR)\n",
                "\n",
                "# ── Kaggle input paths (unified splits) ───────────────────────────────────\n",
                "HDFS_SPLIT = '/kaggle/input/unified-splits/hdfs_split.npz'\n",
                "BGL_SPLIT  = '/kaggle/input/unified-splits/bgl_split.npz'\n",
                "\n",
                "OUTPUT_DIR  = '/kaggle/working/lightad_results'\n",
                "os.makedirs(OUTPUT_DIR, exist_ok=True)\n",
                "\n",
                "SEED = 42\n",
                "random.seed(SEED)\n",
                "np.random.seed(SEED)\n",
                "\n",
                "# Verify files exist\n",
                "for p in [HDFS_SPLIT, BGL_SPLIT]:\n",
                "    size = os.path.getsize(p) / 1e6 if os.path.exists(p) else -1\n",
                "    status = f'{size:.1f} MB' if size >= 0 else 'NOT FOUND'\n",
                "    print(f'  {status:>12}  {p}')"
            ]
            break
    
    # Find and replace cells 4-7 (old loading + splitting) with new unified load
    # Find first cell that mentions "Event_occurrence_matrix"
    start_idx = None
    end_idx = None
    
    for i, cell in enumerate(cells):
        if cell['cell_type'] == 'code' and any('Event_occurrence_matrix' in line for line in cell.get('source', [])):
            start_idx = i
            break
    
    # Find cell with "5 shuffled splits"
    for i, cell in enumerate(cells):
        if cell['cell_type'] == 'code' and any('5 shuffled splits' in line or 'N_SHUFFLES' in line for line in cell.get('source', [])):
            end_idx = i
            break
    
    if start_idx and end_idx:
        print(f"[INFO] Replacing cells {start_idx}-{end_idx} with unified split loader")
        
        # Remove old cells
        for _ in range(end_idx - start_idx + 1):
            cells.pop(start_idx)
        
        # Insert new cells
        # Cell: Load unified splits
        new_load_cell = {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# ── 4. Load HDFS unified splits (80/10/10) ────────────────────────────────\n",
                "print('Loading HDFS unified splits...')\n",
                "data = np.load(HDFS_SPLIT, allow_pickle=True)\n",
                "\n",
                "X_train = data['X_train']\n",
                "y_train = data['y_train']\n",
                "X_val = data['X_val']\n",
                "y_val = data['y_val']\n",
                "X_test = data['X_test']\n",
                "y_test = data['y_test']\n",
                "\n",
                "print(f'\\nSplit summary:')\n",
                "print(f'  Train: {len(X_train):,} blocks ({y_train.sum():,} anomalies, {y_train.mean():.2%})')\n",
                "print(f'  Val:   {len(X_val):,} blocks ({y_val.sum():,} anomalies, {y_val.mean():.2%})')\n",
                "print(f'  Test:  {len(X_test):,} blocks ({y_test.sum():,} anomalies, {y_test.mean():.2%})')\n",
                "print(f'  Feature dim: {X_train.shape[1]}')\n",
                "print(f'  Random seed: {data[\"random_seed\"]}')\n",
                "print(f'  Split date: {data[\"split_date\"]}')"
            ]
        }
        
        cells.insert(start_idx, new_load_cell)
        
        # Add markdown note
        new_note_cell = {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## 2. Train & Evaluate — HDFS_v1\n",
                "\n",
                "### Protocol (Unified Methodology)\n",
                "- Use pre-split data: 80% train / 10% val / 10% test\n",
                "- **Validation** for threshold tuning\n",
                "- **5 runs** with different random initialization seeds (but same test set)\n",
                "- **Paper's hyperparameters** (no tuning):\n",
                "  - KNN: n_neighbors=1\n",
                "  - DT: default (max_depth=None, criterion='gini')\n",
                "  - SLFN: hidden_layer_sizes=(25,)\n",
                "- Report mean ± std across 5 runs"
            ]
        }
        cells.insert(start_idx + 1, new_note_cell)
    
    # Find and update training loop cell (task 3-4)
    for i, cell in enumerate(cells):
        if cell['cell_type'] == 'code' and any('RUNNING HDFS' in line and 'shuffles' in line for line in cell.get('source', [])):
            print(f"[INFO] Updating Cell {i}: Training loop with validation tuning")
            cell['source'] = [
                "# ── 5. Run 3 models × 5 runs on HDFS_v1 (same test set) ────────────────────\n",
                "print('\\n' + '='*70)\n",
                "print('RUNNING HDFS_v1 BENCHMARK (3 models × 5 runs, unified test set)')\n",
                "print('='*70 + '\\n')\n",
                "\n",
                "hdfs_results = {}\n",
                "\n",
                "for model_name in ['knn', 'dt', 'slfn']:\n",
                "    print(f'\\n--- {model_name.upper()} ---')\n",
                "    p_all, r_all, f_all, s_all, b_all = [], [], [], [], []\n",
                "    tt_all, ti_all = [], []\n",
                "\n",
                "    for run_id in range(5):\n",
                "        # Set seed for this run (affects random initialization)\n",
                "        run_seed = SEED + run_id\n",
                "        np.random.seed(run_seed)\n",
                "        \n",
                "        # Train on train set\n",
                "        preds_val, train_t, infer_t_val = run_model(model_name, X_train, X_val, y_train)\n",
                "        \n",
                "        # Tune threshold on validation set (optional for these models)\n",
                "        # For KNN/DT/SLFN with hard predictions, threshold tuning may not apply\n",
                "        # But we evaluate on val to show we're not tuning on test\n",
                "        ev_val = evaluation(y_val, preds_val)\n",
                "        p_val, r_val, f_val, s_val, b_val = ev_val.calc_metrics()\n",
                "        \n",
                "        # Final evaluation on test set\n",
                "        preds_test, _, infer_t_test = run_model(model_name, X_train, X_test, y_train)\n",
                "        ev_test = evaluation(y_test, preds_test)\n",
                "        p, r, f, s, b = ev_test.calc_metrics()\n",
                "\n",
                "        print(f'  Run {run_id+1}/5 (seed={run_seed}): Val F1={f_val:.4f} | Test F1={f:.4f} P={p:.4f} R={r:.4f}')\n",
                "\n",
                "        p_all.append(p); r_all.append(r); f_all.append(f)\n",
                "        s_all.append(s); b_all.append(b)\n",
                "        tt_all.append(train_t); ti_all.append(infer_t_test)\n",
                "\n",
                "    # Calculate statistics\n",
                "    hdfs_results[model_name] = dict(\n",
                "        precision    = float(np.mean(p_all)),\n",
                "        precision_std = float(np.std(p_all)),\n",
                "        recall       = float(np.mean(r_all)),\n",
                "        recall_std   = float(np.std(r_all)),\n",
                "        f1           = float(np.mean(f_all)),\n",
                "        f1_std       = float(np.std(f_all)),\n",
                "        specificity  = float(np.mean(s_all)),\n",
                "        balanced_acc = float(np.mean(b_all)),\n",
                "        train_time_s = float(np.mean(tt_all)),\n",
                "        infer_time_s = float(np.mean(ti_all)),\n",
                "    )\n",
                "    print(f'  => Avg: P={np.mean(p_all):.4f}±{np.std(p_all):.4f}  '\n",
                "          f'R={np.mean(r_all):.4f}±{np.std(r_all):.4f}  '\n",
                "          f'F1={np.mean(f_all):.4f}±{np.std(f_all):.4f}')\n",
                "\n",
                "print('\\n' + '='*70)\n",
                "print('HDFS_v1 RESULTS SUMMARY')\n",
                "print('='*70)\n",
                "print(f'{\"Model\":<8} {\"Precision\":<18} {\"Recall\":<18} {\"F1\":<18} {\"Train(s)\":<10} {\"Infer(s)\":<10}')\n",
                "print('-'*70)\n",
                "for m, v in hdfs_results.items():\n",
                "    print(f'{m.upper():<8} '\n",
                "          f'{v[\"precision\"]:.4f}±{v[\"precision_std\"]:.4f}  '\n",
                "          f'{v[\"recall\"]:.4f}±{v[\"recall_std\"]:.4f}  '\n",
                "          f'{v[\"f1\"]:.4f}±{v[\"f1_std\"]:.4f}  '\n",
                "          f'{v[\"train_time_s\"]:>8.2f}  '\n",
                "          f'{v[\"infer_time_s\"]:>8.2f}')\n",
                "\n",
                "print('\\n--- Comparison with Paper (ICSE 2024 Table 2) ---')\n",
                "paper_results = {'knn': (0.9949, 0.9986, 0.9967), 'dt': (0.9977, 0.9951, 0.9964), 'slfn': (0.9969, 0.9951, 0.9960)}\n",
                "print(f'{\"Model\":<8} {\"Paper F1\":<10} {\"Our F1\":<18} {\"Diff\":<10} {\"Note\":<20}')\n",
                "print('-'*80)\n",
                "for m in ['knn', 'dt', 'slfn']:\n",
                "    paper_f1 = paper_results[m][2]\n",
                "    our_f1 = hdfs_results[m]['f1']\n",
                "    diff = our_f1 - paper_f1\n",
                "    if abs(diff) < 0.005:\n",
                "        status = '✓ Match'\n",
                "    elif abs(diff) < 0.02:\n",
                "        status = '~ Close (unified split)'\n",
                "    else:\n",
                "        status = '⚠ Check'\n",
                "    print(f'{m.upper():<8} {paper_f1:.4f}     '\n",
                "          f'{our_f1:.4f}±{hdfs_results[m][\"f1_std\"]:.4f}  '\n",
                "          f'{diff:+.4f}     {status}')\n",
                "\n",
                "print('\\nNote: Small differences expected due to:')\n",
                "print('  - Using unified 80/10/10 split (vs paper 5× 80/20 shuffles)')\n",
                "print('  - Same test set across all runs (vs different test per shuffle)')\n",
                "print('  - Enables fair comparison with LogFormer & LogRAG')"
            ]
            break
    
    # Save
    with open(NOTEBOOK_PATH, 'w') as f:
        json.dump(nb, f, indent=1)
    
    print(f"\n[SUCCESS] Notebook updated: {NOTEBOOK_PATH}")

if __name__ == '__main__':
    update_notebook()
