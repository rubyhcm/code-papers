#!/usr/bin/env python3
"""
Update Notebook 03 (LogRAG) to use unified methodology
"""
import json
import sys

NOTEBOOK_PATH = "notebooks/03_lograg_benchmark.ipynb"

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
                "# LogRAG — Log Anomaly Detection Benchmark\n",
                "\n",
                "**Paper:** Jiang et al. (ISSRE 2024) — *Leveraging RAG-Enhanced Large Language Model for Semi-Supervised Log Anomaly Detection*  \n",
                "**Architecture:** DeepSVDD (semi-supervised) + RAG post-processing with LLM  \n",
                "**Dataset:** BGL  \n",
                "\n",
                "---\n",
                "### Kaggle Setup (Unified Methodology)\n",
                "1. Add dataset: `unified-splits` (contains bgl_split.npz)\n",
                "2. **Enable GPU** (T4 or P100)\n",
                "3. **OpenAI API key** (optional):\n",
                "   - Notebook → Add-ons → Secrets → add `OPENAI_API_KEY`\n",
                "   - Or set `USE_LOCAL_LLM = True` for Mistral-7B\n",
                "   - Without key: RAG uses majority vote (no LLM)\n",
                "4. Run All\n",
                "\n",
                "**Pipeline:** Unified BGL splits → DeepSVDD train → anomaly candidates → RAG + LLM verify → metrics\n",
                "\n",
                "**Changes from original:**\n",
                "- Use pre-processed unified splits (70/15/15 chronological)\n",
                "- Skip Drain parsing and windowing (already done)\n",
                "- Use validation for threshold tuning\n",
                "- Same test set as LogFormer"
            ]
            break
    
    # Find and remove preprocessing cells
    cells_to_remove = []
    for i, cell in enumerate(cells):
        if cell['cell_type'] == 'code':
            source = ''.join(cell.get('source', []))
            if any(keyword in source for keyword in ['drain3', 'TemplateMiner', 'Parse BGL', 'window_size']):
                cells_to_remove.append(i)
                print(f"[INFO] Marking cell {i} for removal (preprocessing)")
        elif cell['cell_type'] == 'markdown':
            source = ''.join(cell.get('source', []))
            if 'Step 1: Prepare Structured Log' in source or 'Drain parse' in source:
                cells_to_remove.append(i)
                print(f"[INFO] Marking cell {i} for removal (preprocessing header)")
    
    # Remove in reverse
    for idx in sorted(cells_to_remove, reverse=True):
        cells.pop(idx)
        print(f"[INFO] Removed cell {idx}")
    
    # Find config cell and add unified split loading
    for i, cell in enumerate(cells):
        if cell['cell_type'] == 'code' and any('LOGRAG_DIR' in line for line in cell.get('source', [])):
            print(f"[INFO] Found config cell {i}, will insert unified loader after it")
            
            # Insert new loading cell
            new_cell = {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# ── 4. Load unified BGL splits ─────────────────────────────────────────────\n",
                    "import numpy as np\n",
                    "\n",
                    "BGL_SPLIT = '/kaggle/input/unified-splits/bgl_split.npz'\n",
                    "\n",
                    "print('Loading BGL unified splits...')\n",
                    "bgl_data = np.load(BGL_SPLIT, allow_pickle=True)\n",
                    "\n",
                    "sessions_train = bgl_data['sessions_train']\n",
                    "y_train = bgl_data['y_train']\n",
                    "sessions_val = bgl_data['sessions_val']\n",
                    "y_val = bgl_data['y_val']\n",
                    "sessions_test = bgl_data['sessions_test']\n",
                    "y_test = bgl_data['y_test']\n",
                    "\n",
                    "print(f'\\nBGL splits loaded:')\n",
                    "print(f'  Train: {len(sessions_train):,} windows ({y_train.sum():,} anomalies, {y_train.mean():.2%})')\n",
                    "print(f'  Val:   {len(sessions_val):,} windows ({y_val.sum():,} anomalies, {y_val.mean():.2%})')\n",
                    "print(f'  Test:  {len(sessions_test):,} windows ({y_test.sum():,} anomalies, {y_test.mean():.2%})')\n",
                    "print(f'  Window size: {bgl_data[\"window_size\"]}s')\n",
                    "print(f'  Step size: {bgl_data[\"step_size\"]}s')\n",
                    "\n",
                    "print('\\nNote: These are chronological 70/15/15 splits, same test set as LogFormer.')"
                ]
            }
            cells.insert(i + 1, new_cell)
            
            # Add note about DeepSVDD training
            note_cell = {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## Step 1: Train DeepSVDD on BGL\n",
                    "\n",
                    "DeepSVDD is a semi-supervised anomaly detector.  \n",
                    "We'll train on train set, tune threshold on validation set, evaluate on test set."
                ]
            }
            cells.insert(i + 2, note_cell)
            break
    
    # Save
    with open(NOTEBOOK_PATH, 'w') as f:
        json.dump(nb, f, indent=1)
    
    print(f"\n[SUCCESS] Notebook 03 updated: {NOTEBOOK_PATH}")
    print("Next: Update DeepSVDD training to use validation for threshold tuning")

if __name__ == '__main__':
    update_notebook()
