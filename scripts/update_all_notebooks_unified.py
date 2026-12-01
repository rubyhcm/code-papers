#!/usr/bin/env python3
"""
Update all 3 notebooks to use unified splits with correct data loading.

Changes:
1. Update data loading to extract labels from session dicts
2. Update paths to use unified splits (hdfs_split_unified.npz, bgl_split_unified.npz)
3. Add helper function to parse unified format
"""

import json
import sys

def add_data_loading_cell():
    """Return data loading cell that works with unified format."""
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# Helper function to parse unified split format\n",
            "def load_unified_split(filepath):\n",
            "    \"\"\"\n",
            "    Load unified split file and extract sequences + labels.\n",
            "    \n",
            "    Format: Each session is a dict with keys:\n",
            "      - 'SessionId': str (BlockId for HDFS, WindowStart for BGL)\n",
            "      - 'EventSequence': list of event templates\n",
            "      - 'EventIds': list of event IDs (optional)\n",
            "      - 'Label': int (0=normal, 1=anomaly)\n",
            "      - 'NumEvents': int\n",
            "    \n",
            "    Returns:\n",
            "      train_sequences, train_labels, val_sequences, val_labels, test_sequences, test_labels, metadata\n",
            "    \"\"\"\n",
            "    data = np.load(filepath, allow_pickle=True)\n",
            "    \n",
            "    # Extract from train split\n",
            "    train_sessions = data['train_sessions']\n",
            "    train_sequences = [sess['EventSequence'] for sess in train_sessions]\n",
            "    train_labels = np.array([sess['Label'] for sess in train_sessions])\n",
            "    \n",
            "    # Extract from validation split\n",
            "    val_sessions = data['val_sessions']\n",
            "    val_sequences = [sess['EventSequence'] for sess in val_sessions]\n",
            "    val_labels = np.array([sess['Label'] for sess in val_sessions])\n",
            "    \n",
            "    # Extract from test split\n",
            "    test_sessions = data['test_sessions']\n",
            "    test_sequences = [sess['EventSequence'] for sess in test_sessions]\n",
            "    test_labels = np.array([sess['Label'] for sess in test_sessions])\n",
            "    \n",
            "    metadata = data['metadata'].item() if 'metadata' in data else {}\n",
            "    \n",
            "    return train_sequences, train_labels, val_sequences, val_labels, test_sequences, test_labels, metadata\n",
            "\n",
            "print('✓ Helper function defined')"
        ]
    }

def update_notebook_01(notebook_path):
    """Update Notebook 01 (LightAD) to use unified splits."""
    print(f"\n=== Updating {notebook_path} ===")
    
    with open(notebook_path, 'r') as f:
        nb = json.load(f)
    
    # Find the cell that loads data
    for i, cell in enumerate(nb['cells']):
        if cell['cell_type'] == 'code' and 'source' in cell:
            source = ''.join(cell['source'])
            
            # Update path references
            if 'hdfs_split.npz' in source or 'bgl_split.npz' in source:
                print(f"  Updating cell {i}: data path")
                source = source.replace('hdfs_split.npz', 'hdfs_split_unified.npz')
                source = source.replace('bgl_split.npz', 'bgl_split_unified.npz')
                cell['source'] = source.split('\n')
            
            # Replace old data loading with new helper
            if "np.load(" in source and "allow_pickle=True" in source and "train_X" not in source:
                # Check if this is the first data loading cell
                if i > 0 and 'load_unified_split' not in ''.join(nb['cells'][i-1].get('source', [])):
                    print(f"  Inserting helper function before cell {i}")
                    nb['cells'].insert(i, add_data_loading_cell())
                    
                print(f"  Updating cell {i+1}: use helper function")
                # Replace with helper function call
                new_source = source.replace(
                    "data = np.load(",
                    "train_sequences, train_labels, val_sequences, val_labels, test_sequences, test_labels, metadata = load_unified_split("
                )
                # Remove old extraction code
                lines = new_source.split('\n')
                filtered_lines = [
                    line for line in lines 
                    if not any(x in line for x in ['train_X =', 'train_y =', 'val_X =', 'val_y =', 'test_X =', 'test_y =', "data['"])
                ]
                cell['source'] = filtered_lines
    
    # Save updated notebook
    with open(notebook_path, 'w') as f:
        json.dump(nb, f, indent=1)
    
    print(f"✓ Updated {notebook_path}")

def update_notebook_02(notebook_path):
    """Update Notebook 02 (LogFormer) to use unified splits."""
    print(f"\n=== Updating {notebook_path} ===")
    
    with open(notebook_path, 'r') as f:
        nb = json.load(f)
    
    # Same logic as notebook 01
    for i, cell in enumerate(nb['cells']):
        if cell['cell_type'] == 'code' and 'source' in cell:
            source = ''.join(cell['source'])
            
            if 'hdfs_split.npz' in source or 'bgl_split.npz' in source:
                print(f"  Updating cell {i}: data path")
                source = source.replace('hdfs_split.npz', 'hdfs_split_unified.npz')
                source = source.replace('bgl_split.npz', 'bgl_split_unified.npz')
                cell['source'] = source.split('\n')
            
            if "np.load(" in source and "allow_pickle=True" in source:
                if i > 0 and 'load_unified_split' not in ''.join(nb['cells'][i-1].get('source', [])):
                    print(f"  Inserting helper function before cell {i}")
                    nb['cells'].insert(i, add_data_loading_cell())
    
    with open(notebook_path, 'w') as f:
        json.dump(nb, f, indent=1)
    
    print(f"✓ Updated {notebook_path}")

def update_notebook_03(notebook_path):
    """Update Notebook 03 (LogRAG) to use unified splits."""
    print(f"\n=== Updating {notebook_path} ===")
    
    with open(notebook_path, 'r') as f:
        nb = json.load(f)
    
    # Same logic
    for i, cell in enumerate(nb['cells']):
        if cell['cell_type'] == 'code' and 'source' in cell:
            source = ''.join(cell['source'])
            
            if 'hdfs_split.npz' in source or 'bgl_split.npz' in source:
                print(f"  Updating cell {i}: data path")
                source = source.replace('hdfs_split.npz', 'hdfs_split_unified.npz')
                source = source.replace('bgl_split.npz', 'bgl_split_unified.npz')
                cell['source'] = source.split('\n')
            
            if "np.load(" in source and "allow_pickle=True" in source:
                if i > 0 and 'load_unified_split' not in ''.join(nb['cells'][i-1].get('source', [])):
                    print(f"  Inserting helper function before cell {i}")
                    nb['cells'].insert(i, add_data_loading_cell())
    
    with open(notebook_path, 'w') as f:
        json.dump(nb, f, indent=1)
    
    print(f"✓ Updated {notebook_path}")

def main():
    notebooks = [
        'notebooks/01_lightad_benchmark.ipynb',
        'notebooks/02_logformer_benchmark.ipynb',
        'notebooks/03_lograg_benchmark.ipynb'
    ]
    
    for nb_path in notebooks:
        try:
            if '01_' in nb_path:
                update_notebook_01(nb_path)
            elif '02_' in nb_path:
                update_notebook_02(nb_path)
            elif '03_' in nb_path:
                update_notebook_03(nb_path)
        except FileNotFoundError:
            print(f"⚠️  Notebook not found: {nb_path}")
            continue
        except Exception as e:
            print(f"❌ Error updating {nb_path}: {e}")
            continue
    
    print("\n" + "="*60)
    print("✅ All notebooks updated!")
    print("="*60)
    print("\nNext steps:")
    print("1. Upload unified splits to Kaggle:")
    print("   - hdfs_split_unified.npz")
    print("   - bgl_split_unified.npz")
    print("2. Test notebooks on Kaggle")
    print("3. Verify results match expected ranges")

if __name__ == '__main__':
    main()
