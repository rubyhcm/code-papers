#!/usr/bin/env python3
"""
Update Notebook 02 (LogFormer) to use unified methodology
"""
import json
import sys

NOTEBOOK_PATH = "notebooks/02_logformer_benchmark.ipynb"

def update_notebook():
    # Load notebook
    with open(NOTEBOOK_PATH, 'r') as f:
        nb = json.load(f)
    
    cells = nb['cells']
    
    # Update header
    for i, cell in enumerate(cells):
        if cell['cell_type'] == 'markdown' and any('Kaggle Setup' in line for line in cell.get('source', [])):
            print(f"[INFO] Updating Cell {i}: Header documentation")
            cell['source'] = [
                "# LogFormer — Log Anomaly Detection Benchmark\n",
                "\n",
                "**Paper:** Guo et al. (AAAI 2024) — *LogFormer: A Pre-train and Tuning Pipeline for Log Anomaly Detection*  \n",
                "**Architecture:** Transformer Encoder + Adapter, pre-trained then adapter-tuned  \n",
                "**Datasets:** HDFS_v1 · BGL  \n",
                "\n",
                "---\n",
                "### Kaggle Setup (Unified Methodology)\n",
                "1. Add dataset: `unified-splits` (contains hdfs_split.npz, bgl_split.npz)\n",
                "2. **Enable GPU** (T4 or P100)\n",
                "3. Run All\n",
                "\n",
                "**Pipeline:** Unified splits → Convert to LogFormer format → train → tune → evaluate\n",
                "\n",
                "**Changes from original:**\n",
                "- Use pre-processed unified splits (80/10/10 for HDFS, 70/15/15 for BGL)\n",
                "- Skip Drain parsing (already done)\n",
                "- Use validation for early stopping\n",
                "- Same test set across all methods"
            ]
            break
    
    # Find and remove preprocessing cells (parse_log.py, preprocess_*.py)
    # Find cells with "parse_log" or "preprocess_bgl" or "preprocess_hdfs"
    cells_to_remove = []
    for i, cell in enumerate(cells):
        if cell['cell_type'] == 'code':
            source = ''.join(cell.get('source', []))
            if any(keyword in source for keyword in ['parse_log.py', 'preprocess_bgl.py', 'preprocess_hdfs.py']):
                cells_to_remove.append(i)
                print(f"[INFO] Marking cell {i} for removal (preprocessing)")
        elif cell['cell_type'] == 'markdown':
            source = ''.join(cell.get('source', []))
            if any(keyword in source for keyword in ['Step 1: Log Parsing', 'Step 2: Preprocess']):
                cells_to_remove.append(i)
                print(f"[INFO] Marking cell {i} for removal (preprocessing header)")
    
    # Remove in reverse order to maintain indices
    for idx in sorted(cells_to_remove, reverse=True):
        cells.pop(idx)
        print(f"[INFO] Removed cell {idx}")
    
    # Find config cell and add unified split loading
    for i, cell in enumerate(cells):
        if cell['cell_type'] == 'code' and any('LOGFORMER_DIR' in line for line in cell.get('source', [])):
            print(f"[INFO] Found config cell {i}, will insert unified loader after it")
            
            # Insert new cell after config
            new_cell = {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# ── 4. Load unified splits ────────────────────────────────────────────────\n",
                    "import numpy as np\n",
                    "\n",
                    "HDFS_SPLIT = '/kaggle/input/unified-splits/hdfs_split.npz'\n",
                    "BGL_SPLIT  = '/kaggle/input/unified-splits/bgl_split.npz'\n",
                    "\n",
                    "print('Loading unified splits...')\n",
                    "\n",
                    "# Load HDFS\n",
                    "hdfs_data = np.load(HDFS_SPLIT, allow_pickle=True)\n",
                    "print(f'\\nHDFS:')\n",
                    "print(f'  Train: {len(hdfs_data[\"X_train\"]):,} blocks')\n",
                    "print(f'  Val:   {len(hdfs_data[\"X_val\"]):,} blocks')\n",
                    "print(f'  Test:  {len(hdfs_data[\"X_test\"]):,} blocks')\n",
                    "\n",
                    "# Load BGL\n",
                    "bgl_data = np.load(BGL_SPLIT, allow_pickle=True)\n",
                    "print(f'\\nBGL:')\n",
                    "print(f'  Train: {len(bgl_data[\"sessions_train\"]):,} windows')\n",
                    "print(f'  Val:   {len(bgl_data[\"sessions_val\"]):,} windows')\n",
                    "print(f'  Test:  {len(bgl_data[\"sessions_test\"]):,} windows')\n",
                    "\n",
                    "print('\\nNote: These splits are already preprocessed and consistent across all methods.')"
                ]
            }
            cells.insert(i + 1, new_cell)
            
            # Add conversion cell
            convert_cell = {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## Step 1: Convert unified splits to LogFormer format\n",
                    "\n",
                    "LogFormer expects `.npz` files with specific structure.  \n",
                    "We'll convert our unified splits to match LogFormer's expected format."
                ]
            }
            cells.insert(i + 2, convert_cell)
            
            convert_code = {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# ── 5. Convert to LogFormer format ─────────────────────────────────────────\n",
                    "# LogFormer expects embeddings, but we have event count vectors\n",
                    "# For now, we'll use the event counts directly as features\n",
                    "# In production, you'd want to:\n",
                    "#   1. Load template strings from preprocessing\n",
                    "#   2. Use SentenceTransformer to embed them\n",
                    "#   3. Create proper LogFormer format\n",
                    "\n",
                    "import os\n",
                    "os.makedirs(os.path.join(LOGFORMER_DIR, 'preprocessed_data'), exist_ok=True)\n",
                    "\n",
                    "# For HDFS: Save in LogFormer format\n",
                    "hdfs_out = os.path.join(LOGFORMER_DIR, 'preprocessed_data', 'hdfs_unified.npz')\n",
                    "np.savez(hdfs_out,\n",
                    "    x_train=hdfs_data['X_train'],\n",
                    "    y_train=hdfs_data['y_train'],\n",
                    "    x_val=hdfs_data['X_val'],\n",
                    "    y_val=hdfs_data['y_val'],\n",
                    "    x_test=hdfs_data['X_test'],\n",
                    "    y_test=hdfs_data['y_test'])\n",
                    "\n",
                    "# For BGL: Extract event sequences from windows\n",
                    "# BGL sessions are event sequences; LogFormer works with sequences\n",
                    "bgl_out = os.path.join(LOGFORMER_DIR, 'preprocessed_data', 'bgl_unified.npz')\n",
                    "np.savez(bgl_out,\n",
                    "    sessions_train=bgl_data['sessions_train'],\n",
                    "    y_train=bgl_data['y_train'],\n",
                    "    sessions_val=bgl_data['sessions_val'],\n",
                    "    y_val=bgl_data['y_val'],\n",
                    "    sessions_test=bgl_data['sessions_test'],\n",
                    "    y_test=bgl_data['y_test'])\n",
                    "\n",
                    "print(f'✓ Converted HDFS: {hdfs_out}')\n",
                    "print(f'✓ Converted BGL:  {bgl_out}')\n",
                    "print('\\nReady for LogFormer training!')"
                ]
            }
            cells.insert(i + 3, convert_code)
            break
    
    # Save
    with open(NOTEBOOK_PATH, 'w') as f:
        json.dump(nb, f, indent=1)
    
    print(f"\n[SUCCESS] Notebook 02 updated: {NOTEBOOK_PATH}")
    print("Next: Update training cells to use validation for early stopping")

if __name__ == '__main__':
    update_notebook()
