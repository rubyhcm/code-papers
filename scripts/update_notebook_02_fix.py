#!/usr/bin/env python3
"""
Fix Notebook 02 to generate separate training/testing files for LogFormer.

Changes:
- Replace unified.npz output with separate HDFS_training.npz, HDFS_testing.npz, etc.
- Merge train+val splits for training (LogFormer does early stopping internally)
- Use correct keys: 'x' and 'y' (not 'x_train', 'sessions_train', etc.)
"""

import json
import sys
from pathlib import Path

NOTEBOOK_PATH = Path(__file__).parent.parent / 'notebooks' / '02_logformer_benchmark.ipynb'

# New conversion code cell
NEW_CONVERSION_CODE = r"""# ── 5. Convert to LogFormer format ─────────────────────────────────────────────
# LogFormer expects separate files for training/validation/testing
# We need to create: BGL_training.npz, BGL_testing.npz, HDFS_training.npz, HDFS_testing.npz

import os
os.makedirs(os.path.join(LOGFORMER_DIR, 'preprocessed_data'), exist_ok=True)

# HDFS: Create separate files for train/val/test
# Note: LogFormer uses validation set during training, so we merge train+val for training.npz
hdfs_train = os.path.join(LOGFORMER_DIR, 'preprocessed_data', 'HDFS_training.npz')
hdfs_test = os.path.join(LOGFORMER_DIR, 'preprocessed_data', 'HDFS_testing.npz')

# Merge train and val for training (LogFormer does its own early stopping)
X_train_full = np.vstack([hdfs_data['X_train'], hdfs_data['X_val']])
y_train_full = np.concatenate([hdfs_data['y_train'], hdfs_data['y_val']])

np.savez(hdfs_train,
    x=X_train_full,
    y=y_train_full)

np.savez(hdfs_test,
    x=hdfs_data['X_test'],
    y=hdfs_data['y_test'])

# BGL: Create separate files
bgl_train = os.path.join(LOGFORMER_DIR, 'preprocessed_data', 'BGL_training.npz')
bgl_test = os.path.join(LOGFORMER_DIR, 'preprocessed_data', 'BGL_testing.npz')

# Merge train and val
# Note: BGL sessions are object arrays (variable length), use concatenate not vstack
sessions_train_full = np.concatenate([bgl_data['sessions_train'], bgl_data['sessions_val']])
y_train_bgl_full = np.concatenate([bgl_data['y_train'], bgl_data['y_val']])

np.savez(bgl_train,
    x=sessions_train_full,
    y=y_train_bgl_full)

np.savez(bgl_test,
    x=bgl_data['sessions_test'],
    y=bgl_data['y_test'])

print(f'✓ Converted HDFS training: {hdfs_train}')
print(f'✓ Converted HDFS testing:  {hdfs_test}')
print(f'✓ Converted BGL training:  {bgl_train}')
print(f'✓ Converted BGL testing:   {bgl_test}')
print('\nReady for LogFormer training!')"""


def find_conversion_cell(cells):
    """Find the cell that converts to LogFormer format."""
    for i, cell in enumerate(cells):
        if cell.get('cell_type') == 'code':
            source = ''.join(cell.get('source', []))
            if 'Convert to LogFormer format' in source and 'np.savez' in source:
                return i
    return None


def main():
    print(f"📝 Updating {NOTEBOOK_PATH.name}...")
    
    if not NOTEBOOK_PATH.exists():
        print(f"❌ Error: {NOTEBOOK_PATH} not found")
        return 1
    
    # Load notebook
    with open(NOTEBOOK_PATH) as f:
        nb = json.load(f)
    
    cells = nb.get('cells', [])
    
    # Find and replace conversion cell
    idx = find_conversion_cell(cells)
    if idx is None:
        print("❌ Error: Could not find conversion cell")
        return 1
    
    print(f"✓ Found conversion cell at index {idx}")
    
    # Replace with new code
    cells[idx]['source'] = NEW_CONVERSION_CODE.split('\n')
    # Ensure each line ends with \n except the last
    cells[idx]['source'] = [line + '\n' if i < len(cells[idx]['source']) - 1 else line 
                            for i, line in enumerate(cells[idx]['source'])]
    
    # Save notebook
    with open(NOTEBOOK_PATH, 'w') as f:
        json.dump(nb, f, indent=1, ensure_ascii=False)
    
    print(f"✅ Updated {NOTEBOOK_PATH.name}")
    print("\nChanges:")
    print("  • Creates HDFS_training.npz, HDFS_testing.npz")
    print("  • Creates BGL_training.npz, BGL_testing.npz")
    print("  • Merges train+val for training files")
    print("  • Uses correct keys: 'x' and 'y'")
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
