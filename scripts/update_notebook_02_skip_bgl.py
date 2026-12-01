#!/usr/bin/env python3
"""
Update Notebook 02 to skip BGL processing (HDFS only).

Reason: LogFormer requires embeddings. HDFS has event count vectors,
but BGL needs Drain + SentenceTransformer preprocessing pipeline.
"""

import json
import sys
from pathlib import Path

NOTEBOOK_PATH = Path(__file__).parent.parent / 'notebooks' / '02_logformer_benchmark.ipynb'


def main():
    print(f"📝 Updating {NOTEBOOK_PATH.name} to skip BGL...")
    
    if not NOTEBOOK_PATH.exists():
        print(f"❌ Error: {NOTEBOOK_PATH} not found")
        return 1
    
    # Load notebook
    with open(NOTEBOOK_PATH) as f:
        nb = json.load(f)
    
    cells = nb.get('cells', [])
    changes = 0
    
    # Find and update cells
    for i, cell in enumerate(cells):
        if cell.get('cell_type') != 'code':
            continue
        
        source = ''.join(cell.get('source', []))
        
        # Skip BGL pre-training cell
        if '7a. Pre-train on BGL' in source and 'train_transformer.py' in source:
            cell['source'] = [
                "# ── 7a. Pre-train on BGL ──────────────────────────────────────────────────────\n",
                "# SKIPPED: BGL requires Drain + SentenceTransformer preprocessing\n",
                "# See conversion cell above for explanation.\n",
                "\n",
                "print('BGL pre-training skipped (needs embedding preprocessing).')\n",
                "print('Continuing with HDFS only...')"
            ]
            print(f"  ✓ Updated cell {i}: Skip BGL pre-training")
            changes += 1
        
        # Skip BGL adapter tuning cell
        elif '8b. Tune adapter: BGL' in source and 'tune_transformer.py' in source:
            cell['source'] = [
                "# ── 8b. Tune adapter: BGL ─────────────────────────────────────────────────────\n",
                "# SKIPPED: BGL preprocessing not completed\n",
                "\n",
                "print('BGL adapter tuning skipped.')"
            ]
            print(f"  ✓ Updated cell {i}: Skip BGL tuning")
            changes += 1
        
        # Update checkpoint finding cell
        elif 'BGL checkpoints:' in source and 'HDFS checkpoints:' in source:
            cell['source'] = [
                "# ── 8a. Find best pre-trained checkpoint ──────────────────────────────────────\n",
                "import glob\n",
                "\n",
                "ckpt_dir = os.path.join(LOGFORMER_DIR, 'checkpoints')\n",
                "hdfs_ckpts = sorted(glob.glob(f'{ckpt_dir}/train_HDFS*best.pt'))\n",
                "\n",
                "print('HDFS checkpoints:', hdfs_ckpts)\n",
                "\n",
                "HDFS_CKPT = hdfs_ckpts[-1] if hdfs_ckpts else None\n",
                "print(f'Using HDFS ckpt: {HDFS_CKPT}')"
            ]
            print(f"  ✓ Updated cell {i}: Checkpoint finding (HDFS only)")
            changes += 1
    
    if changes == 0:
        print("⚠️  No changes made - cells not found or already updated")
        return 1
    
    # Save notebook
    with open(NOTEBOOK_PATH, 'w') as f:
        json.dump(nb, f, indent=1, ensure_ascii=False)
    
    print(f"\n✅ Updated {changes} cells in {NOTEBOOK_PATH.name}")
    print("\nChanges:")
    print("  • BGL pre-training cell → skipped")
    print("  • BGL adapter tuning cell → skipped")
    print("  • Checkpoint finding → HDFS only")
    print("\nResult: LogFormer will only test on HDFS dataset")
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
