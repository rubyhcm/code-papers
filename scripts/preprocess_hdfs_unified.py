#!/usr/bin/env python3
"""
Unified HDFS Preprocessing Script

Following UNIFIED_METHODOLOGY.md protocol:
- Load Event_occurrence_matrix.csv + anomaly_label.csv
- Split 80/10/10 (train/val/test) stratified by label
- Save to data/splits/hdfs_split.npz with fixed seed 42

Output keys:
  - X_train, y_train, block_ids_train (460,049 blocks)
  - X_val, y_val, block_ids_val (57,506 blocks)
  - X_test, y_test, block_ids_test (57,506 blocks)
  - feature_type, random_seed, metadata
"""

import os
import sys
import numpy as np
import pandas as pd
from datetime import datetime

# Paths
DATA_DIR = 'data/raw/hdfs_v1/preprocessed'
HDFS_MATRIX = os.path.join(DATA_DIR, 'Event_occurrence_matrix.csv')
HDFS_LABEL = os.path.join(DATA_DIR, 'anomaly_label.csv')
OUTPUT_DIR = 'data/splits'
SEED = 42

def stratified_split(X, y, ids, test_size=0.2, random_state=42):
    """Stratified split by UNIQUE Block IDs (not rows)"""
    np.random.seed(random_state)
    
    # Group by Block ID and get labels
    unique_ids = np.unique(ids)
    
    # Get label for each unique block (take majority vote if block appears multiple times)
    id_labels = {}
    for block_id in unique_ids:
        block_mask = (ids == block_id)
        # Take majority label for this block
        block_label = int(y[block_mask].mean() > 0.5)
        id_labels[block_id] = block_label
    
    # Separate normal and anomaly block IDs
    normal_ids = [bid for bid, label in id_labels.items() if label == 0]
    anomaly_ids = [bid for bid, label in id_labels.items() if label == 1]
    
    normal_ids = np.array(normal_ids)
    anomaly_ids = np.array(anomaly_ids)
    
    # Shuffle each class
    np.random.shuffle(normal_ids)
    np.random.shuffle(anomaly_ids)
    
    # Split each class
    n_test_normal = int(len(normal_ids) * test_size)
    n_test_anomaly = int(len(anomaly_ids) * test_size)
    
    test_block_ids = set(list(normal_ids[:n_test_normal]) + list(anomaly_ids[:n_test_anomaly]))
    train_block_ids = set(list(normal_ids[n_test_normal:]) + list(anomaly_ids[n_test_anomaly:]))
    
    # Create train/test masks based on block IDs
    train_mask = np.array([bid in train_block_ids for bid in ids])
    test_mask = np.array([bid in test_block_ids for bid in ids])
    
    # Extract rows
    X_train = X[train_mask]
    X_test = X[test_mask]
    y_train = y[train_mask]
    y_test = y[test_mask]
    ids_train = ids[train_mask]
    ids_test = ids[test_mask]
    
    return (X_train, X_test, y_train, y_test, ids_train, ids_test)

def verify_file(path):
    """Check if file exists and print size"""
    if not os.path.exists(path):
        print(f'ERROR: File not found: {path}')
        return False
    size_mb = os.path.getsize(path) / 1e6
    print(f'  ✓ {os.path.basename(path)}: {size_mb:.1f} MB')
    return True

def main():
    print('='*70)
    print('HDFS Unified Preprocessing')
    print('='*70)
    print(f'Date: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    print(f'Seed: {SEED}')
    print(f'Output: {OUTPUT_DIR}/hdfs_split.npz\n')
    
    # Create output dir
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Verify input files
    print('Verifying input files...')
    if not verify_file(HDFS_MATRIX):
        print('\nERROR: Event_occurrence_matrix.csv not found!')
        print('Expected location:', HDFS_MATRIX)
        print('\nPlease ensure HDFS data is in data/raw/hdfs_v1/preprocessed/')
        sys.exit(1)
    
    if not verify_file(HDFS_LABEL):
        print('\nERROR: anomaly_label.csv not found!')
        print('Expected location:', HDFS_LABEL)
        sys.exit(1)
    
    # Load data
    print('\nLoading HDFS data...')
    df_matrix = pd.read_csv(HDFS_MATRIX)
    df_label = pd.read_csv(HDFS_LABEL)
    
    print(f'  Matrix shape: {df_matrix.shape}')
    print(f'  Label shape:  {df_label.shape}')
    
    # Merge matrix and labels
    print('\nMerging matrix with labels...')
    if 'BlockId' in df_matrix.columns:
        # Rename Label column in matrix to avoid conflict
        if 'Label' in df_matrix.columns:
            df_matrix = df_matrix.rename(columns={'Label': 'Label_old'})
        
        df = df_matrix.merge(df_label, on='BlockId', how='inner')
        feature_cols = [c for c in df_matrix.columns if c not in ['BlockId', 'Label_old']]
        block_ids = df['BlockId'].values
    else:
        # Assume row correspondence
        df = df_matrix.copy()
        df['Label'] = df_label['Label'].values[:len(df)]
        feature_cols = [c for c in df_matrix.columns if c != 'Label']
        block_ids = np.arange(len(df))
    
    print(f'  Merged shape: {df.shape}')
    print(f'  Features: {len(feature_cols)}')
    
    # Extract features and labels
    X = df[feature_cols].values
    y_raw = df['Label'].values
    
    # Convert labels: Normal → 0, Anomaly → 1
    y = np.array([0 if str(v).strip().lower() == 'normal' else 1 for v in y_raw])
    
    print(f'\nData summary:')
    print(f'  Total blocks: {len(X):,}')
    print(f'  Feature dim:  {X.shape[1]}')
    print(f'  Normal:       {(y == 0).sum():,} ({(y == 0).mean():.2%})')
    print(f'  Anomaly:      {(y == 1).sum():,} ({(y == 1).mean():.2%})')
    
    # Split 80/10/10 stratified
    print(f'\nSplitting data (80/10/10, seed={SEED})...')
    
    # Step 1: Split 80% train, 20% temp
    X_train, X_temp, y_train, y_temp, ids_train, ids_temp = stratified_split(
        X, y, block_ids, test_size=0.2, random_state=SEED
    )
    
    # Step 2: Split temp into 50% val, 50% test (= 10% each of total)
    X_val, X_test, y_val, y_test, ids_val, ids_test = stratified_split(
        X_temp, y_temp, ids_temp, test_size=0.5, random_state=SEED
    )
    
    # Print split statistics
    print(f'\nSplit statistics:')
    print(f'  Train: {len(X_train):,} blocks ({y_train.sum():,} anomalies, {y_train.mean():.4f} rate)')
    print(f'  Val:   {len(X_val):,} blocks ({y_val.sum():,} anomalies, {y_val.mean():.4f} rate)')
    print(f'  Test:  {len(X_test):,} blocks ({y_test.sum():,} anomalies, {y_test.mean():.4f} rate)')
    
    # Verify no overlap
    train_ids_set = set(ids_train)
    val_ids_set = set(ids_val)
    test_ids_set = set(ids_test)
    
    overlap_train_val = train_ids_set & val_ids_set
    overlap_train_test = train_ids_set & test_ids_set
    overlap_val_test = val_ids_set & test_ids_set
    
    if overlap_train_val or overlap_train_test or overlap_val_test:
        print('\nERROR: Block ID overlap detected!')
        print(f'  Train-Val overlap: {len(overlap_train_val)}')
        print(f'  Train-Test overlap: {len(overlap_train_test)}')
        print(f'  Val-Test overlap: {len(overlap_val_test)}')
        sys.exit(1)
    
    print('  ✓ No block ID overlap detected')
    
    # Save to npz
    output_path = os.path.join(OUTPUT_DIR, 'hdfs_split.npz')
    print(f'\nSaving to {output_path}...')
    
    np.savez(
        output_path,
        # Train
        X_train=X_train.astype('float32'),
        y_train=y_train.astype('int32'),
        block_ids_train=ids_train,
        # Validation
        X_val=X_val.astype('float32'),
        y_val=y_val.astype('int32'),
        block_ids_val=ids_val,
        # Test
        X_test=X_test.astype('float32'),
        y_test=y_test.astype('int32'),
        block_ids_test=ids_test,
        # Metadata
        feature_type='event_count',
        random_seed=SEED,
        n_features=X.shape[1],
        total_blocks=len(X),
        split_date=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    )
    
    file_size = os.path.getsize(output_path) / 1e6
    print(f'  ✓ Saved: {file_size:.1f} MB')
    
    # Verification
    print('\nVerification:')
    data = np.load(output_path, allow_pickle=True)
    print(f'  Keys: {list(data.keys())}')
    print(f'  X_train shape: {data["X_train"].shape}')
    print(f'  X_val shape: {data["X_val"].shape}')
    print(f'  X_test shape: {data["X_test"].shape}')
    print(f'  Feature type: {data["feature_type"]}')
    print(f'  Random seed: {data["random_seed"]}')
    
    print('\n' + '='*70)
    print('SUCCESS - HDFS split ready for notebooks')
    print('='*70)
    print(f'File: {output_path}')
    print(f'Size: {file_size:.1f} MB')
    print(f'Usage: np.load("{output_path}", allow_pickle=True)')

if __name__ == '__main__':
    main()
