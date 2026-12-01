#!/usr/bin/env python3
"""
Fix Notebook 02: Add vectorization for LogFormer (token sequences).
"""

import json

def fix_notebook_02():
    nb_path = 'notebooks/02_logformer_benchmark.ipynb'
    
    with open(nb_path, 'r') as f:
        nb = json.load(f)
    
    print(f"=== Fixing {nb_path} ===\n")
    
    # Find the cell after data loading
    for i, cell in enumerate(nb['cells']):
        if cell['cell_type'] == 'code':
            source = ''.join(cell['source'])
            
            # Find HDFS data loading cell
            if 'load_unified_split(HDFS_SPLIT)' in source and 'train_sequences' in source:
                print(f"Found HDFS data loading at cell {i}")
                
                # LogFormer uses sequences directly (tokens), not count vectors
                # But still need to assign to expected variable names
                vectorization_cell = {
                    'cell_type': 'code',
                    'execution_count': None,
                    'metadata': {},
                    'outputs': [],
                    'source': [
                        "# ── Prepare data for LogFormer ───────────────────────────────────────\n",
                        "# LogFormer uses sequences directly (will tokenize in model)\n",
                        "# Just assign to expected variable names\n",
                        "\n",
                        "X_train = train_sequences\n",
                        "y_train = train_labels\n",
                        "X_val = val_sequences\n",
                        "y_val = val_labels\n",
                        "X_test = test_sequences\n",
                        "y_test = test_labels\n",
                        "\n",
                        "print(f'\\nData prepared for LogFormer:')\n",
                        "print(f'  Train: {len(X_train)} sequences')\n",
                        "print(f'  Val:   {len(X_val)} sequences')\n",
                        "print(f'  Test:  {len(X_test)} sequences')\n",
                        "print(f'  Avg sequence length: {sum(len(s) for s in X_train) / len(X_train):.1f}')\n"
                    ]
                }
                
                nb['cells'].insert(i + 1, vectorization_cell)
                print(f"  → Inserted data prep cell at position {i + 1}")
                
                break
    
    with open(nb_path, 'w') as f:
        json.dump(nb, f, indent=1)
    
    print(f"\n✓ Fixed {nb_path}")

def main():
    print("="*60)
    print("Fixing Notebook 02: Prepare Data for LogFormer")
    print("="*60 + "\n")
    
    fix_notebook_02()
    
    print("\n" + "="*60)
    print("✅ Fix complete!")
    print("="*60)
    print("\nChanges made:")
    print("1. Added data preparation cell after loading")
    print("2. Assign sequences to X_train, X_val, X_test")
    print("3. LogFormer will tokenize sequences internally")
    print("\nNext: Re-upload notebook to Kaggle")

if __name__ == '__main__':
    main()
