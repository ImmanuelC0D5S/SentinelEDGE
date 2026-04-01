import pandas as pd
import numpy as np
import io

def process_file(filename, label_id):
    print(f"🔄 Processing {filename}...")
    
    # 1. Clean the messy formatting
    clean_lines = []
    try:
        with open(filename, 'r') as f:
            for line in f:
                # Remove quotes and whitespace
                line = line.replace('"', '').strip()
                if line:
                    clean_lines.append(line)
    except FileNotFoundError:
        print(f"⚠️ Warning: {filename} not found. Skipping...")
        return None

    # 2. Load into DataFrame
    df = pd.read_csv(io.StringIO('\n'.join(clean_lines)), header=None)
    
    # --- FIX: FORCE NUMERIC CONVERSION ---
    # This turns any text (headers) into NaN and then removes them
    for col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    
    # Drop rows that have NaN (this removes the header rows automatically)
    df = df.dropna()

    if df.empty:
        print(f"⚠️ Warning: No valid data found in {filename}")
        return None

    # Identify columns: [0] is timestamp, [1-64] are pixels
    timestamps = df.iloc[:, 0]
    pixels = df.iloc[:, 1:65]

    # 3. Sanitize (Clip impossible AMG8833 values: 0 to 80°C)
    pixels = pixels.clip(lower=0, upper=80)

    # 4. Feature Engineering
    features = pd.DataFrame()
    features['max_t'] = pixels.max(axis=1)
    features['mean_t'] = pixels.mean(axis=1)
    features['std_dev'] = pixels.std(axis=1)
    features['hotspot'] = features['max_t'] - features['mean_t']
    
    # Slope calculation (dT/dt)
    dt = timestamps.diff().replace(0, 1.0) / 1000.0 # Convert ms to seconds
    features['slope'] = (features['max_t'].diff() / dt).fillna(0)
    
    # Amps placeholder
    features['amps'] = 0.0
    
    # Add the Label
    features['label'] = label_id
    
    return features

# --- RUN THE PIPELINE ---
try:
    # Process each file - Ensure these names match your saved files exactly!
    normal_df = process_file('normal.csv', 0)
    overload_df = process_file('overload.csv', 1)
    fault_df = process_file('wiring_fault.csv', 2)

    # Filter out any None values (in case a file was missing)
    dfs_to_combine = [df for df in [normal_df, overload_df, fault_df] if df is not None]

    if dfs_to_combine:
        master_df = pd.concat(dfs_to_combine, ignore_index=True)
        # Save for training
        master_df.to_csv('master_training_data.csv', index=False)
        print("\n✅ SUCCESS!")
        print(f"Master file saved as 'master_training_data.csv' with {len(master_df)} rows.")
    else:
        print("❌ ERROR: No data was processed. Check your file names.")

except Exception as e:
    print(f"❌ Critical Error: {e}")