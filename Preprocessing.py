import pandas as pd
import numpy as np

def process_raw_to_features(input_csv, output_csv):
    # 1. Load the raw data (64 pixels + timestamp)
    df = pd.read_csv(input_csv)
    
    # Identify the pixel columns (p0 to p63)
    pixel_cols = [col for col in df.columns if col.startswith('p')]
    pixels = df[pixel_cols]
    
    # 2. Derive Features
    features = pd.DataFrame()
    features['timestamp'] = df['timestamp']
    
    # Basic Stats
    features['max_t'] = pixels.max(axis=1)
    features['mean_t'] = pixels.mean(axis=1)
    features['std_dev'] = pixels.std(axis=1)
    features['hotspot'] = features['max_t'] - features['mean_t']
    
    # Calculate dT/dt (Slope)
    # diff() finds the change between current and previous row
    temp_diff = features['max_t'].diff()
    time_diff = features['timestamp'].diff() / 1000.0 # convert ms to seconds
    features['slope'] = (temp_diff / time_diff).fillna(0) # handle first row
    
    # Add a dummy Amps column if you aren't using the clamp
    features['amps'] = 0.0 

    # 3. Save the "Smart" Features CSV
    features.to_csv(output_csv, index=False)
    print(f"Success! Features extracted to {output_csv}")

# Example usage:
# process_raw_to_features('RAW_NORMAL_DATA.csv', 'NORMAL_train.csv')