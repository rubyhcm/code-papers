"""
BGL Preprocessing for LogFormer - Add to Notebook Cell

This cell implements the full LogFormer BGL preprocessing pipeline:
1. Parse logs with Drain to extract templates
2. Embed templates with SentenceTransformer (768-dim)
3. Map sessions to embedding sequences

Based on LogFormer paper code: preprocess/preprocess_bgl.py
"""

# Cell 1: Install dependencies
# !pip install sentence-transformers -q

# Cell 2: BGL Preprocessing
import sys
import os
sys.path.append(os.path.join(LOGFORMER_DIR))
from Drain import LogParser
from sentence_transformers import SentenceTransformer
import pandas as pd
from tqdm import tqdm

print("=" * 70)
print("BGL Preprocessing for LogFormer")
print("=" * 70)

# Step 1: Parse BGL logs with Drain
print("\nStep 1: Parsing BGL logs with Drain...")
print("Note: This extracts templates from raw log messages")

bgl_format = '<Label> <Timestamp> <Date> <Node> <Time> <NodeRepeat> <Type> <Component> <Level> <Content>'
bgl_regex = [
    r'core\.\d+',
    r'(?:\/[\*\w\.-]+)+',  # path
    r'(/|)([0-9]+\.){3}[0-9]+(:[0-9]+|)(:|)',  # IP
    r'0x[0-9a-f]+(?: [0-9a-f]{8})*',  # hex
    r'[0-9a-f]{8}(?: [0-9a-f]{8})*',
    r'(?<=[^A-Za-z0-9])(\-?\+?\d+)(?=[^A-Za-z0-9])|[0-9]+$',  # Numbers
]

# Create parse output dir
parse_output = os.path.join(LOGFORMER_DIR, 'parse_result')
os.makedirs(parse_output, exist_ok=True)

# Parse BGL.log (this may take a few minutes for large files)
parser = LogParser(
    log_format=bgl_format,
    indir=os.path.join(BASE_DIR, 'data/raw/bgl/'),
    outdir=parse_output,
    depth=4,
    st=0.5,
    rex=bgl_regex
)

# Check if BGL.log exists
bgl_log_path = os.path.join(BASE_DIR, 'data/raw/bgl/BGL.log')
if not os.path.exists(bgl_log_path):
    print(f"ERROR: BGL.log not found at {bgl_log_path}")
    print("Please ensure BGL data is in data/raw/bgl/")
else:
    print(f"Found: {bgl_log_path} ({os.path.getsize(bgl_log_path) / 1e6:.1f} MB)")
    parser.parse('BGL.log')
    print("✓ Drain parsing complete")
    print(f"  Templates: {parse_output}/BGL.log_templates.csv")
    print(f"  Structured: {parse_output}/BGL.log_structured.csv")

# Step 2: Embed templates with SentenceTransformer
print("\nStep 2: Embedding templates with SentenceTransformer...")
print("Model: distilbert-base-nli-mean-tokens (768-dim)")

device = 'cuda' if torch.cuda.is_available() else 'cpu'
print(f"Device: {device}")

model = SentenceTransformer('distilbert-base-nli-mean-tokens', device=device)

# Load templates
df_template = pd.read_csv(f"{parse_output}/BGL.log_templates.csv")
df_structured = pd.read_csv(f"{parse_output}/BGL.log_structured.csv")

print(f"  Total templates: {len(df_template)}")
print(f"  Total logs: {len(df_structured)}")

# Embed all templates
print("  Encoding templates...")
embeddings = model.encode(
    df_template['EventTemplate'].tolist(),
    show_progress_bar=True,
    batch_size=32
)
print(f"  Embedding shape: {embeddings.shape}")  # Should be (n_templates, 768)

df_template['Vector'] = list(embeddings)
template_dict = df_template.set_index('EventTemplate')['Vector'].to_dict()

# Step 3: Map each log to its template embedding
print("\nStep 3: Mapping logs to embeddings...")
vectors = []
for idx, template in enumerate(tqdm(df_structured['EventTemplate'])):
    try:
        vectors.append(template_dict[template])
    except KeyError:
        # New template not seen before - embed on the fly
        vectors.append(model.encode(template))

df_structured['Vector'] = vectors
print("✓ All logs mapped to embeddings")

# Step 4: Align with unified splits
print("\nStep 4: Aligning with unified splits...")

# Our unified splits are by timestamp windows
# LogFormer uses fixed 20-log windows - we need to adapt

# Option A: Use our time windows, convert to embeddings
print("Converting sessions to embedding sequences...")

def session_to_embeddings(session_dict, df_structured):
    """
    Convert a session (dict with 'logs' key) to embedding sequence.
    
    Args:
        session_dict: {'start': ..., 'end': ..., 'logs': [...], 'label': ...}
        df_structured: DataFrame with 'Content' and 'Vector' columns
    
    Returns:
        embeddings: (n_logs, 768) array
    """
    # Match logs to df_structured by content
    embeddings = []
    for log_text in session_dict['logs']:
        # Find matching row in df_structured
        matches = df_structured[df_structured['Content'] == log_text]
        if len(matches) > 0:
            embeddings.append(matches.iloc[0]['Vector'])
        else:
            # Fallback: encode directly
            embeddings.append(model.encode(log_text))
    
    return np.array(embeddings) if embeddings else np.zeros((0, 768))

# Convert train sessions
print("  Converting train sessions...")
X_bgl_train = []
for session in tqdm(bgl_data['sessions_train']):
    emb = session_to_embeddings(session, df_structured)
    X_bgl_train.append(emb)

# Convert val sessions
print("  Converting val sessions...")
X_bgl_val = []
for session in tqdm(bgl_data['sessions_val']):
    emb = session_to_embeddings(session, df_structured)
    X_bgl_val.append(emb)

# Convert test sessions
print("  Converting test sessions...")
X_bgl_test = []
for session in tqdm(bgl_data['sessions_test']):
    emb = session_to_embeddings(session, df_structured)
    X_bgl_test.append(emb)

print(f"\n✓ Conversion complete:")
print(f"  Train: {len(X_bgl_train)} sessions")
print(f"  Val:   {len(X_bgl_val)} sessions")
print(f"  Test:  {len(X_bgl_test)} sessions")

# Step 5: Save in LogFormer format
print("\nStep 5: Saving preprocessed data...")

# Merge train+val
X_bgl_train_full = np.array(X_bgl_train + X_bgl_val, dtype=object)
y_bgl_train_full = np.concatenate([bgl_data['y_train'], bgl_data['y_val']])

# Save
bgl_train_path = os.path.join(LOGFORMER_DIR, 'preprocessed_data', 'BGL_training.npz')
bgl_test_path = os.path.join(LOGFORMER_DIR, 'preprocessed_data', 'BGL_testing.npz')

np.savez(bgl_train_path,
         x=X_bgl_train_full,
         y=y_bgl_train_full)

np.savez(bgl_test_path,
         x=np.array(X_bgl_test, dtype=object),
         y=bgl_data['y_test'])

print(f"✓ Saved: {bgl_train_path}")
print(f"✓ Saved: {bgl_test_path}")
print("\n" + "=" * 70)
print("BGL preprocessing complete! Ready for LogFormer training.")
print("=" * 70)
