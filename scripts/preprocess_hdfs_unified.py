"""
Unified HDFS Preprocessing Script

Generate unified splits from existing parsed data
Input: Event_traces.csv + HDFS.log_templates.csv
Output: hdfs_split.npz with raw sessions

Author: Ruby Nguyen
Date: 2026-12-01
"""

import numpy as np
import pandas as pd
import ast
from sklearn.model_selection import train_test_split
from datetime import datetime
from tqdm import tqdm

# Paths
PARSED_DIR = 'data/raw/hdfs_v1/preprocessed'
EVENT_TRACES_PATH = f'{PARSED_DIR}/Event_traces.csv'
TEMPLATES_PATH = f'{PARSED_DIR}/HDFS.log_templates.csv'
LABELS_PATH = f'{PARSED_DIR}/anomaly_label.csv'
OUTPUT_PATH = 'data/splits/hdfs_split_unified.npz'

# Config
TRAIN_RATIO = 0.8
VAL_RATIO = 0.1
TEST_RATIO = 0.1
RANDOM_SEED = 42

np.random.seed(RANDOM_SEED)

def load_templates():
    """Load event templates mapping"""
    print("Loading event templates...")
    df_templates = pd.read_csv(TEMPLATES_PATH)
    
    # Create mapping: EventId -> EventTemplate
    event_to_template = dict(zip(df_templates['EventId'], df_templates['EventTemplate']))
    
    print(f"Loaded {len(event_to_template)} templates")
    return event_to_template

def load_and_process_traces(event_to_template):
    """Load event traces and convert to sessions"""
    print(f"\nLoading event traces from {EVENT_TRACES_PATH}...")
    df_traces = pd.read_csv(EVENT_TRACES_PATH)
    
    print(f"Loaded {len(df_traces)} blocks")
    
    # Load labels
    print(f"Loading labels from {LABELS_PATH}...")
    df_labels = pd.read_csv(LABELS_PATH)
    label_dict = dict(zip(df_labels['BlockId'], df_labels['Label']))
    print(f"Loaded {len(label_dict)} labels ({df_labels['Label'].value_counts().to_dict()})")
    
    # Process each block into session
    sessions = []
    for idx, row in tqdm(df_traces.iterrows(), total=len(df_traces), desc="Processing blocks"):
        # Parse Features (event sequence)
        try:
            event_ids = ast.literal_eval(row['Features'])
        except:
            # Try alternative parsing
            event_ids = row['Features'].strip('[]').replace('"', '').split(',')
        
        # Convert EventIds to EventTemplates
        event_templates = []
        for eid in event_ids:
            eid = eid.strip()
            if eid in event_to_template:
                event_templates.append(event_to_template[eid])
            else:
                print(f"Warning: Unknown EventId {eid}")
                event_templates.append(f"UNKNOWN_{eid}")
        
        # Get label from label file (not from traces)
        block_id = row['BlockId']
        label = label_dict.get(block_id, 'Normal')
        
        # Create session dict
        session = {
            'SessionId': block_id,
            'EventSequence': event_templates,
            'EventIds': event_ids,
            'Label': 1 if label == 'Anomaly' else 0,
            'NumEvents': len(event_ids)
        }
        sessions.append(session)
    
    return pd.DataFrame(sessions)

def split_data(sessions_df):
    """Split sessions into train/val/test with stratification"""
    print("\n" + "="*60)
    print("Splitting data (80/10/10 stratified)")
    print("="*60)
    
    # First split: train vs (val + test)
    train_df, temp_df = train_test_split(
        sessions_df,
        test_size=1 - TRAIN_RATIO,
        stratify=sessions_df['Label'],
        random_state=RANDOM_SEED
    )
    
    # Second split: val vs test
    val_ratio_adjusted = VAL_RATIO / (VAL_RATIO + TEST_RATIO)
    val_df, test_df = train_test_split(
        temp_df,
        test_size=1 - val_ratio_adjusted,
        stratify=temp_df['Label'],
        random_state=RANDOM_SEED
    )
    
    # Print stats
    print(f"\nTrain: {len(train_df):,} blocks ({train_df['Label'].mean():.2%} anomaly)")
    print(f"Val:   {len(val_df):,} blocks ({val_df['Label'].mean():.2%} anomaly)")
    print(f"Test:  {len(test_df):,} blocks ({test_df['Label'].mean():.2%} anomaly)")
    
    # Verify no overlap
    train_ids = set(train_df['SessionId'])
    val_ids = set(val_df['SessionId'])
    test_ids = set(test_df['SessionId'])
    
    assert len(train_ids & val_ids) == 0, "Train/Val overlap detected!"
    assert len(train_ids & test_ids) == 0, "Train/Test overlap detected!"
    assert len(val_ids & test_ids) == 0, "Val/Test overlap detected!"
    print("✓ No data leakage between splits")
    
    # Verify stratification
    train_rate = train_df['Label'].mean()
    val_rate = val_df['Label'].mean()
    test_rate = test_df['Label'].mean()
    
    assert abs(train_rate - val_rate) < 0.005, f"Stratification failed: train={train_rate:.3f}, val={val_rate:.3f}"
    assert abs(train_rate - test_rate) < 0.005, f"Stratification failed: train={train_rate:.3f}, test={test_rate:.3f}"
    print("✓ Stratification verified (rates within 0.5%)")
    
    return train_df, val_df, test_df

def save_unified_split(train_df, val_df, test_df, event_to_template):
    """Save to unified NPZ format"""
    print("\n" + "="*60)
    print(f"Saving unified split to {OUTPUT_PATH}")
    print("="*60)
    
    # Build vocabulary from train set
    all_train_events = []
    for seq in train_df['EventSequence']:
        all_train_events.extend(seq)
    vocabulary = sorted(list(set(all_train_events)))
    
    print(f"Vocabulary size: {len(vocabulary)} unique templates")
    
    # Convert to list of dicts (serializable)
    def df_to_sessions(df):
        sessions = []
        for _, row in df.iterrows():
            sessions.append({
                'SessionId': row['SessionId'],
                'EventSequence': row['EventSequence'],
                'EventIds': row['EventIds'],
                'Label': int(row['Label']),
                'NumEvents': int(row['NumEvents'])
            })
        return sessions
    
    train_sessions = df_to_sessions(train_df)
    val_sessions = df_to_sessions(val_df)
    test_sessions = df_to_sessions(test_df)
    
    # Metadata
    metadata = {
        'dataset': 'hdfs',
        'split_method': 'stratified_random',
        'random_seed': RANDOM_SEED,
        'train_ratio': TRAIN_RATIO,
        'val_ratio': VAL_RATIO,
        'test_ratio': TEST_RATIO,
        'vocabulary': vocabulary,
        'vocab_size': len(vocabulary),
        'train_size': len(train_sessions),
        'val_size': len(val_sessions),
        'test_size': len(test_sessions),
        'train_anomaly_rate': float(train_df['Label'].mean()),
        'val_anomaly_rate': float(val_df['Label'].mean()),
        'test_anomaly_rate': float(test_df['Label'].mean()),
        'split_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'source_file': EVENT_TRACES_PATH,
        'preprocessing': 'Drain (from original repo)'
    }
    
    # Save
    np.savez_compressed(
        OUTPUT_PATH,
        train_sessions=train_sessions,
        val_sessions=val_sessions,
        test_sessions=test_sessions,
        metadata=metadata
    )
    
    # Print summary
    import os
    file_size_mb = os.path.getsize(OUTPUT_PATH) / (1024 ** 2)
    print(f"\n✓ Saved successfully ({file_size_mb:.1f} MB)")
    
    print("\nMetadata Summary:")
    for key, value in metadata.items():
        if key not in ['vocabulary']:
            if isinstance(value, float):
                if 'rate' in key:
                    print(f"  {key}: {value:.2%}")
                else:
                    print(f"  {key}: {value:.4f}")
            else:
                print(f"  {key}: {value}")

def main():
    print("="*60)
    print("HDFS Unified Preprocessing")
    print("="*60)
    
    # Step 1: Load templates
    event_to_template = load_templates()
    
    # Step 2: Load and process traces
    sessions_df = load_and_process_traces(event_to_template)
    
    # Step 3: Split data
    train_df, val_df, test_df = split_data(sessions_df)
    
    # Step 4: Save unified split
    save_unified_split(train_df, val_df, test_df, event_to_template)
    
    print("\n" + "="*60)
    print("✅ HDFS preprocessing complete!")
    print("="*60)
    print(f"\nOutput: {OUTPUT_PATH}")
    print("Next steps:")
    print("  1. Run: python scripts/preprocess_bgl_unified.py")
    print("  2. Upload both NPZ files to Kaggle")
    print("  3. Update notebooks to load unified splits")

if __name__ == '__main__':
    main()
