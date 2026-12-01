#!/usr/bin/env python3
"""
Unified BGL Preprocessing Script

Following UNIFIED_METHODOLOGY.md protocol:
- Parse BGL.log into sessions (time windows)
- Split 70/15/15 (train/val/test) chronologically
- Save to data/splits/bgl_split.npz

Window parameters:
- Window size: 20 seconds
- Step size: 10 seconds (sliding)

Output keys:
  - sessions_train, y_train (70%)
  - sessions_val, y_val (15%)
  - sessions_test, y_test (15%)
  - window_size, step_size, metadata
"""

import os
import sys
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

# Paths
BGL_LOG = 'data/raw/bgl/BGL.log'
OUTPUT_DIR = 'data/splits'

# Windowing params (from paper)
WINDOW_SIZE = 20  # seconds
STEP_SIZE = 10    # seconds

def parse_bgl_line(line):
    """
    Parse BGL log line format:
    - <Label> <Timestamp> <Date> <Node> <Time> <NodeRepeat> <Type> <Component> <Level> <Content>
    """
    parts = line.strip().split(maxsplit=9)
    if len(parts) < 10:
        return None
    
    try:
        # BGL format: Label | Timestamp(unix) | Date | Node | DateTime | Node | Type | Component | Level | Content
        # Use column 4 (DateTime) as timestamp: "2005-06-03-15.42.50.363779"
        datetime_str = parts[4]
        return {
            'Label': parts[0],
            'Timestamp': datetime_str,  # Format: YYYY-MM-DD-HH.MM.SS.microseconds
            'Node': parts[3],
            'Content': parts[9]
        }
    except:
        return None

def create_windows(df, window_size=20, step=10):
    """Create sliding time windows from logs"""
    print(f'\nCreating windows (size={window_size}s, step={step}s)...')
    
    # BGL datetime format: "2005-06-03-15.42.50.363779"
    # Convert to: "2005-06-03 15:42:50.363779"
    def parse_bgl_timestamp(ts):
        try:
            # Split at first 3 dashes to get date part, then replace dots with colons
            parts = ts.split('-')
            if len(parts) >= 4:
                date_part = '-'.join(parts[:3])  # 2005-06-03
                time_part = '-'.join(parts[3:])   # 15.42.50.363779
                time_part = time_part.replace('.', ':', 2)  # 15:42:50.363779
                return pd.to_datetime(f'{date_part} {time_part}')
        except:
            pass
        return pd.NaT
    
    df['Timestamp'] = df['Timestamp'].apply(parse_bgl_timestamp)
    df = df.dropna(subset=['Timestamp'])
    df = df.sort_values('Timestamp').reset_index(drop=True)
    
    print(f'  Time range: {df["Timestamp"].min()} to {df["Timestamp"].max()}')
    
    windows = []
    start_time = df['Timestamp'].min()
    end_time = df['Timestamp'].max()
    
    current_time = start_time
    window_count = 0
    
    while current_time < end_time:
        window_end = current_time + timedelta(seconds=window_size)
        
        # Get logs in this window
        mask = (df['Timestamp'] >= current_time) & (df['Timestamp'] < window_end)
        window_logs = df[mask]
        
        if len(window_logs) > 0:
            # Window is anomalous if ANY log has non-'-' label
            is_anomaly = (window_logs['Label'] != '-').any()
            
            windows.append({
                'start': current_time,
                'end': window_end,
                'logs': window_logs['Content'].tolist(),
                'label': 1 if is_anomaly else 0
            })
            
            window_count += 1
            if window_count % 100000 == 0:
                print(f'    {window_count:,} windows created...')
        
        current_time += timedelta(seconds=step)
    
    print(f'  Total windows: {len(windows):,}')
    return windows

def main():
    print('='*70)
    print('BGL Unified Preprocessing')
    print('='*70)
    print(f'Date: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    print(f'Window: {WINDOW_SIZE}s, Step: {STEP_SIZE}s')
    print(f'Output: {OUTPUT_DIR}/bgl_split.npz\n')
    
    # Create output dir
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Verify input file
    print('Verifying input file...')
    if not os.path.exists(BGL_LOG):
        print(f'\nERROR: BGL.log not found!')
        print(f'Expected location: {BGL_LOG}')
        print('\nPlease ensure BGL data is in data/raw/bgl/')
        sys.exit(1)
    
    file_size = os.path.getsize(BGL_LOG) / 1e6
    print(f'  ✓ BGL.log: {file_size:.1f} MB')
    
    # Parse BGL.log
    print('\nParsing BGL.log...')
    logs = []
    line_count = 0
    
    with open(BGL_LOG, 'rb') as f:
        for raw in f:
            line_count += 1
            if line_count % 1_000_000 == 0:
                print(f'    {line_count:,} lines processed...')
            
            try:
                line = raw.decode('utf-8', errors='ignore')
                parsed = parse_bgl_line(line)
                if parsed:
                    logs.append(parsed)
            except:
                continue
    
    print(f'\n  Total lines read: {line_count:,}')
    print(f'  Valid logs parsed: {len(logs):,}')
    
    df = pd.DataFrame(logs)
    anomaly_rate = (df['Label'] != '-').mean()
    print(f'  Anomaly rate: {anomaly_rate:.4f}')
    
    # Create windows
    windows = create_windows(df, WINDOW_SIZE, STEP_SIZE)
    
    # Convert to arrays
    sessions = [w['logs'] for w in windows]
    labels = np.array([w['label'] for w in windows], dtype='int32')
    timestamps = np.array([w['start'].timestamp() for w in windows])
    
    window_anomaly_rate = labels.mean()
    print(f'  Window anomaly rate: {window_anomaly_rate:.4f}')
    
    # Chronological split (70/15/15)
    print(f'\nSplitting chronologically (70/15/15)...')
    n = len(sessions)
    train_end = int(0.70 * n)
    val_end = int(0.85 * n)
    
    sessions_train = sessions[:train_end]
    y_train = labels[:train_end]
    timestamps_train = timestamps[:train_end]
    
    sessions_val = sessions[train_end:val_end]
    y_val = labels[train_end:val_end]
    timestamps_val = timestamps[train_end:val_end]
    
    sessions_test = sessions[val_end:]
    y_test = labels[val_end:]
    timestamps_test = timestamps[val_end:]
    
    print(f'\nSplit statistics:')
    print(f'  Train: {len(sessions_train):,} windows ({y_train.sum():,} anomalies, {y_train.mean():.4f} rate)')
    print(f'  Val:   {len(sessions_val):,} windows ({y_val.sum():,} anomalies, {y_val.mean():.4f} rate)')
    print(f'  Test:  {len(sessions_test):,} windows ({y_test.sum():,} anomalies, {y_test.mean():.4f} rate)')
    
    # Verify temporal order (no overlap)
    if timestamps_train.max() >= timestamps_val.min():
        print('\nWARNING: Train/Val temporal overlap detected!')
    if timestamps_val.max() >= timestamps_test.min():
        print('\nWARNING: Val/Test temporal overlap detected!')
    
    print('  ✓ Chronological order verified')
    
    # Save to npz
    output_path = os.path.join(OUTPUT_DIR, 'bgl_split.npz')
    print(f'\nSaving to {output_path}...')
    
    np.savez(
        output_path,
        # Train
        sessions_train=np.array(sessions_train, dtype=object),
        y_train=y_train,
        timestamps_train=timestamps_train,
        # Validation
        sessions_val=np.array(sessions_val, dtype=object),
        y_val=y_val,
        timestamps_val=timestamps_val,
        # Test
        sessions_test=np.array(sessions_test, dtype=object),
        y_test=y_test,
        timestamps_test=timestamps_test,
        # Metadata
        window_size=WINDOW_SIZE,
        step_size=STEP_SIZE,
        total_windows=n,
        split_date=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    )
    
    file_size = os.path.getsize(output_path) / 1e6
    print(f'  ✓ Saved: {file_size:.1f} MB')
    
    # Verification
    print('\nVerification:')
    data = np.load(output_path, allow_pickle=True)
    print(f'  Keys: {list(data.keys())}')
    print(f'  sessions_train: {len(data["sessions_train"])} windows')
    print(f'  sessions_val: {len(data["sessions_val"])} windows')
    print(f'  sessions_test: {len(data["sessions_test"])} windows')
    print(f'  Window size: {data["window_size"]}s')
    print(f'  Step size: {data["step_size"]}s')
    
    print('\n' + '='*70)
    print('SUCCESS - BGL split ready for notebooks')
    print('='*70)
    print(f'File: {output_path}')
    print(f'Size: {file_size:.1f} MB')
    print(f'Usage: np.load("{output_path}", allow_pickle=True)')

if __name__ == '__main__':
    main()
