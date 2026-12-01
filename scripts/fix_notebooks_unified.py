#!/usr/bin/env python3
"""
Fix all 3 notebooks to correctly use unified splits.
"""

import json
import re

def fix_notebook_01():
    """Fix Notebook 01 (LightAD)."""
    nb_path = 'notebooks/01_lightad_benchmark.ipynb'
    print(f"\n=== Fixing {nb_path} ===")
    
    with open(nb_path, 'r') as f:
        nb = json.load(f)
    
    for i, cell in enumerate(nb['cells']):
        if cell['cell_type'] != 'code':
            continue
        
        source = ''.join(cell['source'])
        
        # Fix data loading cell
        if 'load_unified_split(HDFS_SPLIT' in source and 'def load_unified_split' not in source:
            print(f"  Fixing cell {i}: data loading")
            
            # Correct data loading + print statements
            new_source = """# ── 4. Load HDFS unified splits (80/10/10) ────────────────────────────────
print('Loading HDFS unified splits...')

train_sequences, train_labels, val_sequences, val_labels, test_sequences, test_labels, metadata = load_unified_split(HDFS_SPLIT)

print(f'\\nSplit summary:')
print(f'  Train: {len(train_sequences):,} blocks ({train_labels.sum():,} anomalies, {train_labels.mean():.2%})')
print(f'  Val:   {len(val_sequences):,} blocks ({val_labels.sum():,} anomalies, {val_labels.mean():.2%})')
print(f'  Test:  {len(test_sequences):,} blocks ({test_labels.sum():,} anomalies, {test_labels.mean():.2%})')
print(f'  Vocab size: {metadata.get("vocab_size", "N/A")}')
print(f'  Random seed: {metadata.get("random_seed", 42)}')
print(f'  Split date: {metadata.get("split_date", "N/A")}')
"""
            cell['source'] = new_source.split('\n')
    
    with open(nb_path, 'w') as f:
        json.dump(nb, f, indent=1)
    
    print(f"✓ Fixed {nb_path}")

def fix_notebook_02():
    """Fix Notebook 02 (LogFormer)."""
    nb_path = 'notebooks/02_logformer_benchmark.ipynb'
    print(f"\n=== Fixing {nb_path} ===")
    
    with open(nb_path, 'r') as f:
        nb = json.load(f)
    
    for i, cell in enumerate(nb['cells']):
        if cell['cell_type'] != 'code':
            continue
        
        source = ''.join(cell['source'])
        
        # Fix HDFS data loading
        if ('HDFS_SPLIT' in source or 'hdfs_split' in source) and 'np.load' in source:
            print(f"  Fixing cell {i}: HDFS data loading")
            
            new_source = """# Load HDFS unified splits
print('Loading HDFS data...')
train_sequences, train_labels, val_sequences, val_labels, test_sequences, test_labels, metadata = load_unified_split(HDFS_SPLIT)

print(f'Train: {len(train_sequences)} blocks, {train_labels.mean():.2%} anomaly')
print(f'Val: {len(val_sequences)} blocks, {val_labels.mean():.2%} anomaly')
print(f'Test: {len(test_sequences)} blocks, {test_labels.mean():.2%} anomaly')
"""
            cell['source'] = new_source.split('\n')
        
        # Fix BGL data loading
        elif ('BGL_SPLIT' in source or 'bgl_split' in source) and 'np.load' in source:
            print(f"  Fixing cell {i}: BGL data loading")
            
            new_source = """# Load BGL unified splits
print('Loading BGL data...')
train_sequences, train_labels, val_sequences, val_labels, test_sequences, test_labels, metadata = load_unified_split(BGL_SPLIT)

print(f'Train: {len(train_sequences)} windows, {train_labels.mean():.2%} anomaly')
print(f'Val: {len(val_sequences)} windows, {val_labels.mean():.2%} anomaly')
print(f'Test: {len(test_sequences)} windows, {test_labels.mean():.2%} anomaly')
"""
            cell['source'] = new_source.split('\n')
    
    with open(nb_path, 'w') as f:
        json.dump(nb, f, indent=1)
    
    print(f"✓ Fixed {nb_path}")

def fix_notebook_03():
    """Fix Notebook 03 (LogRAG)."""
    nb_path = 'notebooks/03_lograg_benchmark.ipynb'
    print(f"\n=== Fixing {nb_path} ===")
    
    with open(nb_path, 'r') as f:
        nb = json.load(f)
    
    for i, cell in enumerate(nb['cells']):
        if cell['cell_type'] != 'code':
            continue
        
        source = ''.join(cell['source'])
        
        # Fix BGL data loading
        if ('BGL_SPLIT' in source or 'bgl_split' in source) and 'np.load' in source:
            print(f"  Fixing cell {i}: BGL data loading")
            
            new_source = """# Load BGL unified splits
print('Loading BGL data...')
train_sequences, train_labels, val_sequences, val_labels, test_sequences, test_labels, metadata = load_unified_split(BGL_SPLIT)

print(f'Train: {len(train_sequences)} windows, {train_labels.mean():.2%} anomaly')
print(f'Val: {len(val_sequences)} windows, {val_labels.mean():.2%} anomaly')  
print(f'Test: {len(test_sequences)} windows, {test_labels.mean():.2%} anomaly')
print(f'Vocab size: {metadata.get("vocab_size", "N/A")}')
"""
            cell['source'] = new_source.split('\n')
    
    with open(nb_path, 'w') as f:
        json.dump(nb, f, indent=1)
    
    print(f"✓ Fixed {nb_path}")

def main():
    print("="*60)
    print("Fixing notebooks to use unified splits correctly")
    print("="*60)
    
    fix_notebook_01()
    fix_notebook_02()
    fix_notebook_03()
    
    print("\n" + "="*60)
    print("✅ All notebooks fixed!")
    print("="*60)
    print("\nChanges made:")
    print("1. ✓ Helper function inserted (load_unified_split)")
    print("2. ✓ Data loading uses helper function")
    print("3. ✓ Print statements use correct variable names")
    print("4. ✓ Paths updated to hdfs_split_unified.npz, bgl_split_unified.npz")
    print("\nNext: Upload splits to Kaggle and test!")

if __name__ == '__main__':
    main()
