import serial
import csv
import time
import sys

# --- CONFIGURATION ---
PORT = 'COM6'  # <--6- DOUBLE CHECK THIS in Device Manager!
BAUD = 115200
FILENAME = "wiring_fault_v2.csv"

try:
    # Set encoding to avoid any Windows text errors
    ser = serial.Serial(PORT, BAUD, timeout=1)
    time.sleep(2)
    print(f"Connected to {PORT}. Logging to {FILENAME}...")
    print("Press Ctrl+C to stop recording.")
    
    with open(FILENAME, 'w', newline='') as f:
        writer = csv.writer(f)
        
        # Write Header
        header = ['timestamp'] + [f'p{i}' for i in range(64)]
        writer.writerow(header)

        while True:
            if ser.in_waiting > 0:
                # Use 'ignore' to skip any weird characters coming from Serial
                line = ser.readline().decode('utf-8', errors='ignore').strip()
                data = line.split(',')
                
                # Check if the line has 65 values (timestamp + 64 pixels)
                if len(data) == 65:
                    try:
                        # Convert data to float for verification
                        float_data = [float(x) for x in data[1:]]
                        writer.writerow(data)
                        f.flush() # Force save to disk
                        print(f"Logged Row - Time: {data[0]} | Max Temp: {max(float_data)}")
                    except ValueError:
                        print("Error: Could not convert data to numbers. Skipping...")
                else:
                    # Don't print this every time or it will slow down the script
                    # print(f"Wait: Got {len(data)} columns...")
                    pass

except KeyboardInterrupt:
    print("\nRecording stopped by user. File saved.")
    ser.close()
except Exception as e:
    # Use str(e) to avoid printing special error objects
    print("An error occurred: " + str(e))
    if 'ser' in locals(): ser.close()