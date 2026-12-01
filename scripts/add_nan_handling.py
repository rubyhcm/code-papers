#!/usr/bin/env python3
"""Add NaN handling cell to notebook 01"""

import json
import sys

NOTEBOOK_PATH = 'notebooks/01_lightad_benchmark.ipynb'

# NaN handling cell
nan_cell = {
    "cell_type": "code",
    "execution_count": None,
    "metadata": {},
    "outputs": [],
    "source": [
        "# ── NaN Handling ────────────────────────────────────────────────────────────────\n",
        "# Check and fill NaN values (can occur in event count features)\n",
        "print('\\nChecking for NaN values...')\n",
        "nan_train = np.isnan(X_train).sum()\n",
        "nan_val = np.isnan(X_val).sum()\n",
        "nan_test = np.isnan(X_test).sum()\n",
        "\n",
        "if nan_train + nan_val + nan_test > 0:\n",
        "    print(f'  Found NaN: Train={nan_train}, Val={nan_val}, Test={nan_test}')\n",
        "    print('  Filling NaN with 0 (missing events = 0 occurrences)')\n",
        "    X_train = np.nan_to_num(X_train, nan=0.0)\n",
        "    X_val = np.nan_to_num(X_val, nan=0.0)\n",
        "    X_test = np.nan_to_num(X_test, nan=0.0)\n",
        "    print('  ✓ NaN values filled')\n",
        "else:\n",
        "    print('  ✓ No NaN values found')"
    ]
}

def main():
    # Load notebook
    with open(NOTEBOOK_PATH, 'r', encoding='utf-8') as f:
        nb = json.load(f)
    
    # Find the cell after data loading (search for "Split date")
    insert_idx = None
    for i, cell in enumerate(nb['cells']):
        if cell['cell_type'] == 'code' and 'source' in cell:
            source_text = ''.join(cell['source'])
            if 'split_date' in source_text and 'X_train' in source_text:
                insert_idx = i + 1
                break
    
    if insert_idx is None:
        print('ERROR: Could not find insertion point')
        sys.exit(1)
    
    # Insert NaN handling cell
    nb['cells'].insert(insert_idx, nan_cell)
    
    # Save
    with open(NOTEBOOK_PATH, 'w', encoding='utf-8') as f:
        json.dump(nb, f, indent=1, ensure_ascii=False)
    
    print(f'✅ Added NaN handling cell at position {insert_idx}')
    print(f'   Updated: {NOTEBOOK_PATH}')

if __name__ == '__main__':
    main()
