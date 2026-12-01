#!/usr/bin/env python3
"""
Add unified split paths to notebooks 02 & 03.
"""

import json

def add_paths_to_notebook_02():
    """Add unified split paths to Notebook 02."""
    nb_path = 'notebooks/02_logformer_benchmark.ipynb'
    
    with open(nb_path, 'r') as f:
        nb = json.load(f)
    
    # Find config cell (Cell 3)
    for i, cell in enumerate(nb['cells']):
        if cell['cell_type'] == 'code':
            source = ''.join(cell['source'])
            
            if 'LOGFORMER_DIR' in source and 'BGL_LOG' in source:
                print(f"Found config cell at {i}")
                
                # Add unified split paths after raw log paths
                lines = cell['source']
                
                # Find where to insert (after BGL_LOG line)
                insert_idx = None
                for j, line in enumerate(lines):
                    if 'BGL_LOG' in line and '=' in line:
                        insert_idx = j + 1
                        break
                
                if insert_idx:
                    # Insert unified split paths
                    new_lines = [
                        "\n",
                        "# Unified splits\n",
                        "HDFS_SPLIT = '/kaggle/input/datasets/jameshcm/benchmark-protocol-v1/splits/hdfs_split_unified.npz'\n",
                        "BGL_SPLIT  = '/kaggle/input/datasets/jameshcm/benchmark-protocol-v1/splits/bgl_split_unified.npz'\n"
                    ]
                    
                    lines[insert_idx:insert_idx] = new_lines
                    cell['source'] = lines
                    
                    print(f"  Added unified split paths after line {insert_idx}")
                break
    
    with open(nb_path, 'w') as f:
        json.dump(nb, f, indent=1)
    
    print(f"✓ Updated {nb_path}")

def add_paths_to_notebook_03():
    """Add unified split paths to Notebook 03."""
    nb_path = 'notebooks/03_lograg_benchmark.ipynb'
    
    with open(nb_path, 'r') as f:
        nb = json.load(f)
    
    # Find config cell (Cell 2)
    for i, cell in enumerate(nb['cells']):
        if cell['cell_type'] == 'code':
            source = ''.join(cell['source'])
            
            if 'LOGRAG_DIR' in source and 'BGL_LOG' in source:
                print(f"Found config cell at {i}")
                
                lines = cell['source']
                
                # Find where to insert (after BGL_LOG line)
                insert_idx = None
                for j, line in enumerate(lines):
                    if 'BGL_LOG' in line and '=' in line:
                        insert_idx = j + 1
                        break
                
                if insert_idx:
                    new_lines = [
                        "\n",
                        "# Unified splits\n",
                        "HDFS_SPLIT = '/kaggle/input/datasets/jameshcm/benchmark-protocol-v1/splits/hdfs_split_unified.npz'\n",
                        "BGL_SPLIT  = '/kaggle/input/datasets/jameshcm/benchmark-protocol-v1/splits/bgl_split_unified.npz'\n"
                    ]
                    
                    lines[insert_idx:insert_idx] = new_lines
                    cell['source'] = lines
                    
                    print(f"  Added unified split paths after line {insert_idx}")
                break
    
    with open(nb_path, 'w') as f:
        json.dump(nb, f, indent=1)
    
    print(f"✓ Updated {nb_path}")

def main():
    print("="*60)
    print("Adding unified split paths to notebooks 02 & 03")
    print("="*60)
    
    add_paths_to_notebook_02()
    print()
    add_paths_to_notebook_03()
    
    print("\n" + "="*60)
    print("✅ Done!")
    print("="*60)

if __name__ == '__main__':
    main()
