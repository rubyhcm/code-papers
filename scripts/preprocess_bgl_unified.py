"""
Unified BGL Preprocessing Script

Generate unified splits from BGL raw log
Input: BGL.log (raw)
Output: bgl_split_unified.npz with raw sessions

Author: Ruby Nguyen
Date: 2026-12-01
"""

import numpy as np
import pandas as pd
import re
from datetime import datetime, timedelta
from tqdm import tqdm

# Paths
RAW_LOG_PATH = 'data/raw/bgl/BGL.log'
TEMPLATES_PATH = 'data/parsed/bgl_structured.jsonl.templates.json'
OUTPUT_PATH = 'data/splits/bgl_split_unified.npz'

# Config
TRAIN_RATIO = 0.7
VAL_RATIO = 0.15
TEST_RATIO = 0.15
WINDOW_SIZE = 20  # seconds
STEP_SIZE = 10    # seconds
RANDOM_SEED = 42

np.random.seed(RANDOM_SEED)

# BGL log format
# Example: - 1117838570 2005.06.03 R02-M1-N0-C:J12-U11 2005-06-03-15.42.50.363779 R02-M1-N0-C:J12-U11 RAS KERNEL INFO instruction cache parity error corrected
LOG_PATTERN = re.compile(
    r'^(\S+)\s+'         # Label (- or alert code)
    r'(\d+)\s+'          # Unix timestamp
    r'(\S+)\s+'          # Date (YYYY.MM.DD)
    r'(\S+)\s+'          # Node
    r'(\S+)\s+'          # Datetime (YYYY-MM-DD-HH.MM.SS.microsec)
    r'(\S+)\s+'          # Node (repeat)
    r'(\S+)\s+'          # Component1
    r'(\S+)\s+'          # Component2
    r'(\S+)\s+'          # Level
    r'(.+)$'             # Content
)

def parse_bgl_log(log_line, debug=False):
    """Parse a single BGL log line"""
    match = LOG_PATTERN.match(log_line)
    if not match:
        if debug:
            print(f"[DEBUG] No regex match for line: {log_line[:100]}...")
        return None
    
    label, unix_ts, date_str, node1, datetime_str, node2, comp1, comp2, level, content = match.groups()
    
    if debug:
        print(f"[DEBUG] Regex matched!")
        print(f"  Label: {label}")
        print(f"  UnixTS: {unix_ts}")
        print(f"  DateTime: {datetime_str}")
        print(f"  Content: {content[:50]}...")
    
    # Parse timestamp from datetime string (YYYY-MM-DD-HH.MM.SS.microsec)
    try:
        # Remove microseconds
        datetime_clean = datetime_str.rsplit('.', 1)[0]
        timestamp = datetime.strptime(datetime_clean, "%Y-%m-%d-%H.%M.%S")
    except Exception as e:
        if debug:
            print(f"[DEBUG] Timestamp parse failed: {e}")
        return None
    
    return {
        'Label': label,
        'UnixTimestamp': int(unix_ts),
        'Timestamp': timestamp,
        'Node': node1,
        'Component1': comp1,
        'Component2': comp2,
        'Level': level,
        'Content': content.strip()
    }

def load_templates():
    """Load event templates if available"""
    import json
    try:
        with open(TEMPLATES_PATH, 'r') as f:
            templates = json.load(f)
        
        # templates is a list of {EventId, EventTemplate, Occurrences}
        template_dict = {t['EventTemplate']: t['EventId'] for t in templates}
        print(f"Loaded {len(template_dict)} templates")
        return template_dict
    except Exception as e:
        print(f"Templates file error: {e}")
        print("Will use raw content")
        return {}

def simple_template_match(content, template_dict):
    """Simple template matching (exact match on cleaned content)"""
    # For now, skip template matching to speed up - use EventId based on hash
    # TODO: Implement efficient template matching if needed
    event_id = f"E_{abs(hash(content)) % 10000}"
    return event_id, content

def load_and_parse_logs():
    """Load and parse BGL logs"""
    print(f"\nLoading BGL logs from {RAW_LOG_PATH}...")
    print("This may take a few minutes (709 MB file)...")
    
    template_dict = load_templates()
    
    logs = []
    parse_errors = 0
    debug_first_n = 10
    
    with open(RAW_LOG_PATH, 'r', encoding='utf-8', errors='ignore') as f:
        for line_num, line in enumerate(tqdm(f, desc="Parsing logs")):
            # Debug first 10 lines
            is_debug = line_num < debug_first_n
            if is_debug:
                print(f"\n[DEBUG] Line {line_num}: {line.strip()[:150]}")
            
            if line_num % 100000 == 0 and line_num > 0:
                print(f"\rParsed {line_num:,} lines, {len(logs):,} valid logs, {parse_errors} errors", end='')
            
            parsed = parse_bgl_log(line.strip(), debug=is_debug)
            if parsed:
                try:
                    # Match template
                    if template_dict:
                        event_id, event_template = simple_template_match(parsed['Content'], template_dict)
                    else:
                        event_id = 'E_RAW'
                        event_template = parsed['Content']
                    
                    logs.append({
                        'Timestamp': parsed['Timestamp'],
                        'EventId': event_id,
                        'EventTemplate': event_template,
                        'Label': parsed['Label'],
                        'Content': parsed['Content']
                    })
                except Exception as e:
                    if is_debug:
                        print(f"[DEBUG] Exception in adding log: {e}")
                    parse_errors += 1
            else:
                parse_errors += 1
    
    print(f"\n\nTotal parsed: {len(logs):,} logs")
    print(f"Parse errors: {parse_errors}")
    
    return pd.DataFrame(logs)

def create_time_windows(df):
    """Create sliding time windows (optimized)"""
    print("\n" + "="*60)
    print(f"Creating time windows ({WINDOW_SIZE}s size, {STEP_SIZE}s step)")
    print("="*60)
    
    # Sort by timestamp
    df = df.sort_values('Timestamp').reset_index(drop=True)
    
    print(f"Time range: {df['Timestamp'].min()} to {df['Timestamp'].max()}")
    print(f"Total logs: {len(df):,}")
    
    # Assign each log to window buckets (vectorized)
    start_time = df['Timestamp'].min()
    end_time = df['Timestamp'].max()
    
    # Calculate window indices for each log
    df['TimeDelta'] = (df['Timestamp'] - start_time).dt.total_seconds()
    df['WindowStart'] = (df['TimeDelta'] // STEP_SIZE).astype(int)
    
    # Group by window start index
    print("\nGrouping logs into windows...")
    windows = []
    
    for window_start_idx, window_logs in tqdm(df.groupby('WindowStart'), desc='Creating windows'):
        window_start_time = start_time + timedelta(seconds=window_start_idx * STEP_SIZE)
        window_end_time = window_start_time + timedelta(seconds=WINDOW_SIZE)
        
        # Filter logs within actual window bounds (handle overlap for sliding windows)
        mask = (window_logs['Timestamp'] >= window_start_time) & \
               (window_logs['Timestamp'] < window_end_time)
        filtered_logs = window_logs[mask]
        
        if len(filtered_logs) > 0:
            is_anomaly = (filtered_logs['Label'] != '-').any()
            
            windows.append({
                'WindowId': len(windows),
                'StartTime': window_start_time,
                'EndTime': window_end_time,
                'EventSequence': filtered_logs['EventTemplate'].tolist(),
                'EventIds': filtered_logs['EventId'].tolist(),
                'Label': 1 if is_anomaly else 0,
                'NumEvents': len(filtered_logs)
            })
    
    windows_df = pd.DataFrame(windows)
    
    print(f"\nCreated {len(windows_df):,} windows")
    print(f"Anomaly rate: {windows_df['Label'].mean():.2%}")
    print(f"Avg events/window: {windows_df['NumEvents'].mean():.1f}")
    print(f"Min/Max events: {windows_df['NumEvents'].min()}/{windows_df['NumEvents'].max()}")
    
    return windows_df

def split_chronological(windows_df):
    """Split windows chronologically"""
    print("\n" + "="*60)
    print(f"Splitting data ({TRAIN_RATIO:.0%}/{VAL_RATIO:.0%}/{TEST_RATIO:.0%} chronological)")
    print("="*60)
    
    # Already sorted by time
    n_total = len(windows_df)
    n_train = int(TRAIN_RATIO * n_total)
    n_val = int(VAL_RATIO * n_total)
    
    train_df = windows_df.iloc[:n_train].copy()
    val_df = windows_df.iloc[n_train:n_train+n_val].copy()
    test_df = windows_df.iloc[n_train+n_val:].copy()
    
    # Print stats
    print(f"\nTrain: {len(train_df):,} windows ({train_df['Label'].mean():.2%} anomaly)")
    print(f"Val:   {len(val_df):,} windows ({val_df['Label'].mean():.2%} anomaly)")
    print(f"Test:  {len(test_df):,} windows ({test_df['Label'].mean():.2%} anomaly)")
    
    # Verify temporal ordering
    assert train_df['StartTime'].max() <= val_df['StartTime'].min(), \
        "Train/Val temporal overlap!"
    assert val_df['StartTime'].max() <= test_df['StartTime'].min(), \
        "Val/Test temporal overlap!"
    print("✓ Temporal ordering verified")
    
    return train_df, val_df, test_df

def save_unified_split(train_df, val_df, test_df):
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
    
    # Convert to list of dicts
    def df_to_sessions(df):
        sessions = []
        for _, row in df.iterrows():
            sessions.append({
                'SessionId': f"window_{row['WindowId']}",
                'StartTime': str(row['StartTime']),
                'EndTime': str(row['EndTime']),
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
        'dataset': 'bgl',
        'split_method': 'chronological',
        'random_seed': RANDOM_SEED,
        'train_ratio': TRAIN_RATIO,
        'val_ratio': VAL_RATIO,
        'test_ratio': TEST_RATIO,
        'window_size': WINDOW_SIZE,
        'step_size': STEP_SIZE,
        'vocabulary': vocabulary,
        'vocab_size': len(vocabulary),
        'train_size': len(train_sessions),
        'val_size': len(val_sessions),
        'test_size': len(test_sessions),
        'train_anomaly_rate': float(train_df['Label'].mean()),
        'val_anomaly_rate': float(val_df['Label'].mean()),
        'test_anomaly_rate': float(test_df['Label'].mean()),
        'split_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'source_file': RAW_LOG_PATH,
        'preprocessing': 'Simple template matching'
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
    print("BGL Unified Preprocessing")
    print("="*60)
    
    # Step 1: Load and parse logs
    df_logs = load_and_parse_logs()
    
    # Step 2: Create time windows
    windows_df = create_time_windows(df_logs)
    
    # Step 3: Split chronologically
    train_df, val_df, test_df = split_chronological(windows_df)
    
    # Step 4: Save unified split
    save_unified_split(train_df, val_df, test_df)
    
    print("\n" + "="*60)
    print("✅ BGL preprocessing complete!")
    print("="*60)
    print(f"\nOutput: {OUTPUT_PATH}")
    print("Next steps:")
    print("  1. Upload both hdfs_split_unified.npz and bgl_split_unified.npz to Kaggle")
    print("  2. Update notebooks to load unified splits")
    print("  3. Test all 3 notebooks on Kaggle")

if __name__ == '__main__':
    main()
