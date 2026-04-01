import serial
import joblib
import numpy as np
import time
import os

# --- CONFIG ---
PORT = 'COM6'  # <--- UPDATE THIS!
BAUD = 115200
model = joblib.load('sentinel_model.pkl')

# Feature tracking
last_max_t = 25.0
last_time = time.time()

def clear(): os.system('cls' if os.name == 'nt' else 'clear')

try:
    ser = serial.Serial(PORT, BAUD, timeout=1)
    print("Connecting to SentinelEdge Hardware...")
    time.sleep(2)

    while True:
        if ser.in_waiting > 0:
            line = ser.readline().decode('utf-8', errors='ignore').strip()
            parts = line.split(',')
            
            if len(parts) == 65: # 1 timestamp + 64 pixels
                try:
                    pixels = np.array([float(x) for x in parts[1:]])
                    pixels = np.clip(pixels, 0, 80)
                    
                    # 1. Feature Extraction (Matching the training math)
                    curr_max = np.max(pixels)
                    curr_mean = np.mean(pixels)
                    curr_std = np.std(pixels)
                    curr_delta = curr_max - curr_mean
                    
                    now = time.time()
                    dt = now - last_time
                    curr_slope = (curr_max - last_max_t) / dt if dt > 0 else 0
                    
                    # 2. AI Prediction
                    features = [curr_max, curr_mean, curr_std, curr_delta, curr_slope, 0.0]
                    prediction = int(model.predict([features])[0])
                    
                    # --- PHYSICS GUARD (Prevents false alarms at room temp) ---
                    if curr_max < 38.0:
                        prediction = 0
                    
                    # 3. Send to ESP32
                    ser.write(str(prediction).encode())

                    # 4. BIG DASHBOARD UI
                    clear()
                    print("==========================================")
                    print("       SENTINEL-EDGE MISSION CONTROL      ")
                    print("==========================================")
                    
                    status_text = ["HEALTHY", "OVERLOAD", "WIRING FAULT"]
                    print(f"CURRENT STATUS: {status_text[prediction]}")
                    print("------------------------------------------")
                    print(f"Max Temp:  {curr_max:>6.1f}°C")
                    print(f"Hotspot:   {curr_delta:>6.1f}°C")
                    print(f"Velocity:  {curr_slope:>6.2f}°C/s")
                    print("==========================================")

                    last_max_t = curr_max
                    last_time = now

                except: continue
except KeyboardInterrupt:
    ser.close()