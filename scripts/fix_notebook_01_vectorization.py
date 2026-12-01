#!/usr/bin/env python3
"""
Fix Notebook 01: Add vectorization step after load_unified_split().
"""

import json

def fix_notebook_01():
    nb_path = 'notebooks/01_lightad_benchmark.ipynb'
    
    with open(nb_path, 'r') as f:
        nb = json.load(f)
    
    print(f"=== Fixing {nb_path} ===\n")
    
    # Find the cell after data loading
    for i, cell in enumerate(nb['cells']):
        if cell['cell_type'] == 'code':
            source = ''.join(cell['source'])
            
            # Find data loading cell
            if 'load_unified_split(HDFS_SPLIT)' in source and 'train_sequences' in source:
                print(f"Found data loading at cell {i}")
                
                # Insert vectorization cell after this one
                vectorization_cell = {
                    'cell_type': 'code',
                    'execution_count': None,
                    'metadata': {},
                    'outputs': [],
                    'source': [
                        "# ── 4.5. Vectorization (LightAD: Count Vector) ────────────────────────────\n",
                        "print('\\nVectorizing sequences to count vectors...')\n",
                        "\n",
                        "from sklearn.feature_extraction.text import CountVectorizer\n",
                        "\n",
                        "# Convert sequences to strings (space-separated event IDs)\n",
                        "def sequences_to_strings(sequences):\n",
                        "    return [' '.join(map(str, seq)) for seq in sequences]\n",
                        "\n",
                        "train_strings = sequences_to_strings(train_sequences)\n",
                        "val_strings = sequences_to_strings(val_sequences)\n",
                        "test_strings = sequences_to_strings(test_sequences)\n",
                        "\n",
                        "# Fit CountVectorizer on training data\n",
                        "vectorizer = CountVectorizer(token_pattern=r'\\S+')  # Match any non-whitespace\n",
                        "X_train = vectorizer.fit_transform(train_strings).toarray()\n",
                        "X_val = vectorizer.transform(val_strings).toarray()\n",
                        "X_test = vectorizer.transform(test_strings).toarray()\n",
                        "\n",
                        "# Labels\n",
                        "y_train = train_labels\n",
                        "y_val = val_labels\n",
                        "y_test = test_labels\n",
                        "\n",
                        "print(f'\\nVectorization complete:')\n",
                        "print(f'  Train: {X_train.shape} (samples × features)')\n",
                        "print(f'  Val:   {X_val.shape}')\n",
                        "print(f'  Test:  {X_test.shape}')\n",
                        "print(f'  Vocabulary size: {len(vectorizer.vocabulary_)}')\n",
                        "print(f'  Sparsity: {(X_train == 0).sum() / X_train.size:.2%}')\n"
                    ]
                }
                
                # Insert after data loading cell
                nb['cells'].insert(i + 1, vectorization_cell)
                print(f"  → Inserted vectorization cell at position {i + 1}")
                
                break
    
    # Save updated notebook
    with open(nb_path, 'w') as f:
        json.dump(nb, f, indent=1)
    
    print(f"\n✓ Fixed {nb_path}")

def main():
    print("="*60)
    print("Fixing Notebook 01: Add Vectorization Step")
    print("="*60 + "\n")
    
    fix_notebook_01()
    
    print("\n" + "="*60)
    print("✅ Fix complete!")
    print("="*60)
    print("\nChanges made:")
    print("1. Added vectorization cell after data loading")
    print("2. Convert sequences to count vectors (LightAD approach)")
    print("3. Create X_train, X_val, X_test, y_train, y_val, y_test")
    print("\nNext: Re-upload notebook to Kaggle and run again")

if __name__ == '__main__':
    main()
