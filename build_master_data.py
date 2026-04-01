import pandas as pd
import numpy as np
import io
import os

def process_file(filename, label_id, label_name):
    if not os.path.exists(filename):
        print(f"ERROR: File {filename} not found! Skipping...")
        return None
    
    print(f"Processing {label_name} ({filename})...")
    
    # Load data without assuming headers
    df = pd.read_csv(filename, header=None)
    
    # 1. Force everything to numeric. 
    # This turns any text headers like 'timestamp' or 'p0' into NaN.
    for col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    
    # 2. Drop the rows that became NaN (the old headers)
    df = df.dropna().reset_index(drop=True)

    # 3. Identify columns by POSITION
    # Column 0 = Timestamp
    # Column 1 to 64 = Pixels (total 65 columns)
    if df.shape[1] < 65:
        print(f"Warning: {filename} only has {df.shape[1]} columns. Need 65.")
        return None

    timestamps = df.iloc[:, 0]
    pixels = df.iloc[:, 1:65] # Takes the 64 pixel columns
    
    # 4. Sanitize AMG8833 range (0 to 80 degrees)
    pixels = pixels.clip(lower=0, upper=80)

    # 5. Feature Engineering
    features = pd.DataFrame()
    features['max_t'] = pixels.max(axis=1)
    features['mean_t'] = pixels.mean(axis=1)
    features['std_dev'] = pixels.std(axis=1)
    features['hotspot'] = features['max_t'] - features['mean_t']
    
    # Calculate Slope (dT/dt)
    # Using the first column for time
    dt = timestamps.diff().replace(0, 1000) / 1000.0
    features['slope'] = (features['max_t'].diff() / dt).fillna(0)
    
    # Amps placeholder
    features['amps'] = 0.0
    
    # Assign the Label
    features['label'] = label_id
    
    print(f"Successfully processed {len(features)} rows.")
    return features

# --- RUN THE PIPELINE ---
try:
    # Ensure these filenames match your folder exactly
    data_0 = process_file('normal_data_v2.csv', 0, "NORMAL")
    data_1 = process_file('overload.csv', 1, "OVERLOAD")
    data_2 = process_file('wiring_fault.csv', 2, "WIRING FAULT")

    valid_dfs = [d for d in [data_0, data_1, data_2] if d is not None]

    if len(valid_dfs) > 0:
        master_df = pd.concat(valid_dfs, ignore_index=True)
        master_df.to_csv('master_training_data.csv', index=False)
        print("\n[SUCCESS] 'master_training_data.csv' generated!")
        print(f"Total rows: {len(master_df)}")
    else:
        print("\n[ERROR] No data was processed. Check filenames and column counts.")

except Exception as e:
    print("\nAn error occurred: " + str(e))