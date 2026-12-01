"""
Unified Preprocessing Pipeline Template

Mục đích: Tạo unified splits cho cả 3 phương pháp (LightAD, LogFormer, LogRAG)
Input: Parsed logs từ Drain (CSV format)
Output: Unified NPZ files với train/val/test splits

Author: Ruby Nguyen
Date: 2026-12-01
"""

import numpy as np
import pandas as pd
import ast
import re
from datetime import datetime, timedelta
from sklearn.model_selection import train_test_split
from typing import List, Dict, Tuple
from tqdm import tqdm


class UnifiedPreprocessor:
    """
    Unified preprocessing pipeline for HDFS and BGL datasets.
    Supports 3 methods: LightAD, LogFormer, LogRAG
    """
    
    def __init__(self, dataset_name: str, random_seed: int = 42):
        """
        Args:
            dataset_name: 'hdfs' or 'bgl'
            random_seed: Random seed for reproducibility
        """
        self.dataset_name = dataset_name.lower()
        self.random_seed = random_seed
        
        assert self.dataset_name in ['hdfs', 'bgl'], \
            "Dataset must be 'hdfs' or 'bgl'"
        
        np.random.seed(random_seed)
        
    def load_parsed_logs(self, 
                         parsed_csv_path: str,
                         label_csv_path: str = None) -> pd.DataFrame:
        """
        Load parsed logs from Drain output
        
        Args:
            parsed_csv_path: Path to *_structured.csv from Drain
            label_csv_path: Path to labels (for HDFS only)
            
        Returns:
            DataFrame with columns: LineId, EventTemplate, EventId, Label, ...
        """
        print(f"Loading parsed logs from {parsed_csv_path}...")
        df = pd.read_csv(parsed_csv_path)
        
        if self.dataset_name == 'hdfs':
            # HDFS needs external label file
            assert label_csv_path is not None, \
                "HDFS requires label_csv_path (anomaly_label.csv)"
            
            labels_df = pd.read_csv(label_csv_path)
            # Labels format: BlockId, Label (Normal/Anomaly)
            
        elif self.dataset_name == 'bgl':
            # BGL has Label in first column
            df['Label'] = df['Label'].apply(lambda x: 'Anomaly' if x != '-' else 'Normal')
        
        print(f"Loaded {len(df)} log lines")
        return df
    
    def group_into_sessions(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Group logs into sessions/windows
        
        HDFS: Group by BlockId
        BGL: Sliding time window (20s size, 10s step)
        
        Args:
            df: DataFrame from load_parsed_logs()
            
        Returns:
            DataFrame with sessions, one row per session:
            - SessionId: Unique ID
            - EventSequence: List of event templates
            - EventIds: List of event IDs
            - Label: 'Normal' or 'Anomaly'
            - NumEvents: Number of events in session
        """
        if self.dataset_name == 'hdfs':
            return self._group_hdfs_by_block(df)
        else:
            return self._group_bgl_by_time_window(df)
    
    def _extract_block_id(self, param_list_str: str) -> str:
        """
        Extract BlockId from ParameterList string
        
        Args:
            param_list_str: String representation of parameter list
            
        Returns:
            BlockId string (e.g., 'blk_-1608999687919862906')
        """
        try:
            params = ast.literal_eval(param_list_str)
        except:
            return None
        
        # Pattern 1: starts with 'blk_'
        r1 = re.compile(r'^blk_-?\d+')
        # Pattern 2: contains 'blk_' somewhere
        r2 = re.compile(r'.*blk_-?\d+')
        
        blk_id = list(filter(r1.match, params))
        
        if len(blk_id) == 0:
            # Fallback: search in full string
            matched = list(filter(r2.match, params))
            if matched:
                blk_id = matched[0].split(' ')[-1]
                # Remove trailing punctuation
                blk_id = re.match(r'blk_-?\d+', blk_id).group()
            else:
                return None
        else:
            # Take first match and remove trailing chars
            blk_id = blk_id[0].split(' ')[0]
        
        return blk_id
    
    def _group_hdfs_by_block(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Group HDFS logs by BlockId
        
        Args:
            df: Parsed HDFS logs
            
        Returns:
            DataFrame with sessions (one row per block)
        """
        print("Grouping HDFS logs by BlockId...")
        
        # Extract BlockId from ParameterList
        df['BlockId'] = df['ParameterList'].apply(self._extract_block_id)
        df = df.dropna(subset=['BlockId'])
        
        # Load labels (assumed to be merged already)
        # If not, merge here with label file
        
        # Group by BlockId
        sessions = []
        for block_id, group in tqdm(df.groupby('BlockId'), desc='Grouping blocks'):
            sessions.append({
                'SessionId': block_id,
                'EventSequence': group['EventTemplate'].tolist(),
                'EventIds': group['EventId'].tolist(),
                'Label': group['Label'].iloc[0],  # All logs in block have same label
                'NumEvents': len(group)
            })
        
        sessions_df = pd.DataFrame(sessions)
        
        print(f"Created {len(sessions_df)} sessions")
        print(f"Anomaly rate: {(sessions_df['Label']=='Anomaly').mean():.2%}")
        
        return sessions_df
    
    def _group_bgl_by_time_window(self, 
                                   df: pd.DataFrame,
                                   window_size: int = 20,
                                   step_size: int = 10) -> pd.DataFrame:
        """
        Group BGL logs by sliding time window
        
        Args:
            df: Parsed BGL logs
            window_size: Window size in seconds
            step_size: Step size in seconds
            
        Returns:
            DataFrame with sessions (one row per window)
        """
        print(f"Grouping BGL logs by time window ({window_size}s size, {step_size}s step)...")
        
        # Parse timestamp
        df['Timestamp'] = pd.to_datetime(
            df['Date'] + ' ' + df['Time'],
            format='%Y-%m-%d %H:%M:%S'
        )
        df = df.sort_values('Timestamp').reset_index(drop=True)
        
        # Create sliding windows
        windows = []
        start_time = df['Timestamp'].min()
        end_time = df['Timestamp'].max()
        current_time = start_time
        
        window_id = 0
        pbar = tqdm(desc='Creating windows')
        
        while current_time < end_time:
            window_end = current_time + timedelta(seconds=window_size)
            
            # Get logs in this window
            mask = (df['Timestamp'] >= current_time) & (df['Timestamp'] < window_end)
            window_logs = df[mask]
            
            if len(window_logs) > 0:
                # Window is anomalous if ANY log is anomalous
                is_anomaly = (window_logs['Label'] == 'Anomaly').any()
                
                windows.append({
                    'SessionId': f'window_{window_id}',
                    'StartTime': current_time,
                    'EndTime': window_end,
                    'EventSequence': window_logs['EventTemplate'].tolist(),
                    'EventIds': window_logs['EventId'].tolist(),
                    'Label': 'Anomaly' if is_anomaly else 'Normal',
                    'NumEvents': len(window_logs)
                })
                
                window_id += 1
            
            current_time += timedelta(seconds=step_size)
            pbar.update(1)
        
        pbar.close()
        
        windows_df = pd.DataFrame(windows)
        
        print(f"Created {len(windows_df)} windows")
        print(f"Anomaly rate: {(windows_df['Label']=='Anomaly').mean():.2%}")
        
        return windows_df
    
    def split_data(self, 
                   sessions_df: pd.DataFrame,
                   train_ratio: float = 0.8,
                   val_ratio: float = 0.1,
                   test_ratio: float = 0.1) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """
        Split sessions into train/val/test
        
        HDFS: Stratified random split
        BGL: Chronological split
        
        Args:
            sessions_df: DataFrame from group_into_sessions()
            train_ratio: Training set ratio
            val_ratio: Validation set ratio
            test_ratio: Test set ratio
            
        Returns:
            train_df, val_df, test_df
        """
        assert abs(train_ratio + val_ratio + test_ratio - 1.0) < 1e-6, \
            "Ratios must sum to 1.0"
        
        if self.dataset_name == 'hdfs':
            return self._split_hdfs_stratified(sessions_df, train_ratio, val_ratio)
        else:
            return self._split_bgl_chronological(sessions_df, train_ratio, val_ratio)
    
    def _split_hdfs_stratified(self,
                               sessions_df: pd.DataFrame,
                               train_ratio: float,
                               val_ratio: float) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """
        Stratified random split for HDFS (preserve anomaly ratio)
        
        Args:
            sessions_df: HDFS sessions
            train_ratio: Training ratio
            val_ratio: Validation ratio
            
        Returns:
            train_df, val_df, test_df
        """
        print(f"Splitting HDFS with stratified random ({train_ratio:.0%}/{val_ratio:.0%}/{1-train_ratio-val_ratio:.0%})...")
        
        # First split: train vs (val + test)
        train_df, temp_df = train_test_split(
            sessions_df,
            test_size=1 - train_ratio,
            stratify=sessions_df['Label'],
            random_state=self.random_seed
        )
        
        # Second split: val vs test
        val_ratio_adjusted = val_ratio / (val_ratio + (1 - train_ratio - val_ratio))
        val_df, test_df = train_test_split(
            temp_df,
            test_size=1 - val_ratio_adjusted,
            stratify=temp_df['Label'],
            random_state=self.random_seed
        )
        
        # Print stats
        print(f"\nTrain: {len(train_df)} sessions ({(train_df['Label']=='Anomaly').mean():.2%} anomaly)")
        print(f"Val:   {len(val_df)} sessions ({(val_df['Label']=='Anomaly').mean():.2%} anomaly)")
        print(f"Test:  {len(test_df)} sessions ({(test_df['Label']=='Anomaly').mean():.2%} anomaly)")
        
        # Verify no overlap
        train_ids = set(train_df['SessionId'])
        val_ids = set(val_df['SessionId'])
        test_ids = set(test_df['SessionId'])
        
        assert len(train_ids & val_ids) == 0, "Train/Val overlap detected!"
        assert len(train_ids & test_ids) == 0, "Train/Test overlap detected!"
        assert len(val_ids & test_ids) == 0, "Val/Test overlap detected!"
        print("✓ No data leakage between splits")
        
        return train_df, val_df, test_df
    
    def _split_bgl_chronological(self,
                                 sessions_df: pd.DataFrame,
                                 train_ratio: float,
                                 val_ratio: float) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """
        Chronological split for BGL (temporal validity)
        
        Args:
            sessions_df: BGL sessions
            train_ratio: Training ratio
            val_ratio: Validation ratio
            
        Returns:
            train_df, val_df, test_df
        """
        print(f"Splitting BGL chronologically ({train_ratio:.0%}/{val_ratio:.0%}/{1-train_ratio-val_ratio:.0%})...")
        
        # Sort by time (should already be sorted)
        sessions_df = sessions_df.sort_values('StartTime').reset_index(drop=True)
        
        # Split by index
        n_total = len(sessions_df)
        n_train = int(train_ratio * n_total)
        n_val = int(val_ratio * n_total)
        
        train_df = sessions_df.iloc[:n_train]
        val_df = sessions_df.iloc[n_train:n_train+n_val]
        test_df = sessions_df.iloc[n_train+n_val:]
        
        # Print stats
        print(f"\nTrain: {len(train_df)} windows ({(train_df['Label']=='Anomaly').mean():.2%} anomaly)")
        print(f"Val:   {len(val_df)} windows ({(val_df['Label']=='Anomaly').mean():.2%} anomaly)")
        print(f"Test:  {len(test_df)} windows ({(test_df['Label']=='Anomaly').mean():.2%} anomaly)")
        
        # Verify temporal ordering
        assert train_df['StartTime'].max() <= val_df['StartTime'].min(), \
            "Train/Val temporal overlap!"
        assert val_df['StartTime'].max() <= test_df['StartTime'].min(), \
            "Val/Test temporal overlap!"
        print("✓ Temporal ordering verified")
        
        return train_df, val_df, test_df
    
    def save_unified_split(self,
                          train_df: pd.DataFrame,
                          val_df: pd.DataFrame,
                          test_df: pd.DataFrame,
                          output_path: str):
        """
        Save unified split to NPZ file
        
        Args:
            train_df, val_df, test_df: Split dataframes
            output_path: Output NPZ file path
        """
        print(f"\nSaving unified split to {output_path}...")
        
        # Build vocabulary (unique events from train set)
        all_train_events = []
        for seq in train_df['EventSequence']:
            all_train_events.extend(seq)
        vocabulary = sorted(list(set(all_train_events)))
        
        # Prepare metadata
        metadata = {
            'dataset': self.dataset_name,
            'random_seed': self.random_seed,
            'split_date': datetime.now().strftime('%Y-%m-%d'),
            'vocabulary': vocabulary,
            'vocab_size': len(vocabulary),
            'train_size': len(train_df),
            'val_size': len(val_df),
            'test_size': len(test_df),
            'train_anomaly_rate': (train_df['Label']=='Anomaly').mean(),
            'val_anomaly_rate': (val_df['Label']=='Anomaly').mean(),
            'test_anomaly_rate': (test_df['Label']=='Anomaly').mean(),
        }
        
        if self.dataset_name == 'hdfs':
            metadata['split_method'] = 'stratified_random'
        else:
            metadata['split_method'] = 'chronological'
            metadata['window_size'] = 20
            metadata['step_size'] = 10
        
        # Convert sessions to serializable format
        def serialize_sessions(df):
            return [{
                'SessionId': row['SessionId'],
                'EventSequence': row['EventSequence'],
                'EventIds': row['EventIds'],
                'Label': 1 if row['Label'] == 'Anomaly' else 0,
                'NumEvents': row['NumEvents']
            } for _, row in df.iterrows()]
        
        train_sessions = serialize_sessions(train_df)
        val_sessions = serialize_sessions(val_df)
        test_sessions = serialize_sessions(test_df)
        
        # Save to NPZ
        np.savez_compressed(
            output_path,
            train_sessions=train_sessions,
            val_sessions=val_sessions,
            test_sessions=test_sessions,
            metadata=metadata
        )
        
        # Print summary
        file_size_mb = np.os.path.getsize(output_path) / (1024 ** 2)
        print(f"✓ Saved successfully ({file_size_mb:.1f} MB)")
        print("\nSummary:")
        for key, value in metadata.items():
            if key not in ['vocabulary']:
                print(f"  {key}: {value}")


def main():
    """
    Example usage
    """
    # HDFS preprocessing
    print("=" * 60)
    print("HDFS Preprocessing")
    print("=" * 60)
    
    hdfs_processor = UnifiedPreprocessor('hdfs', random_seed=42)
    
    # Load parsed logs (assuming Drain output is ready)
    hdfs_df = hdfs_processor.load_parsed_logs(
        parsed_csv_path='data/parsed/HDFS.log_structured.csv',
        label_csv_path='data/raw/anomaly_label.csv'
    )
    
    # Group into sessions
    hdfs_sessions = hdfs_processor.group_into_sessions(hdfs_df)
    
    # Split data (80/10/10)
    train_df, val_df, test_df = hdfs_processor.split_data(
        hdfs_sessions,
        train_ratio=0.8,
        val_ratio=0.1,
        test_ratio=0.1
    )
    
    # Save unified split
    hdfs_processor.save_unified_split(
        train_df, val_df, test_df,
        output_path='data/splits/hdfs_split.npz'
    )
    
    print("\n" + "=" * 60)
    print("BGL Preprocessing")
    print("=" * 60)
    
    # BGL preprocessing
    bgl_processor = UnifiedPreprocessor('bgl', random_seed=42)
    
    bgl_df = bgl_processor.load_parsed_logs(
        parsed_csv_path='data/parsed/BGL.log_structured.csv'
    )
    
    bgl_sessions = bgl_processor.group_into_sessions(bgl_df)
    
    # Split data (70/15/15)
    train_df, val_df, test_df = bgl_processor.split_data(
        bgl_sessions,
        train_ratio=0.7,
        val_ratio=0.15,
        test_ratio=0.15
    )
    
    bgl_processor.save_unified_split(
        train_df, val_df, test_df,
        output_path='data/splits/bgl_split.npz'
    )
    
    print("\n✅ All preprocessing complete!")


if __name__ == '__main__':
    main()
