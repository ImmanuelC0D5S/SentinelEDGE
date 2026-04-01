import serial
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# --- CONFIGURATION ---
PORT = 'COM6'  # <--- CHANGE TO YOUR PORT
BAUD = 115200

try:
    ser = serial.Serial(PORT, BAUD, timeout=1)
    
    # Setup the figure
    plt.ion() # Turn on interactive mode
    fig, ax = plt.subplots(figsize=(8, 6))
    
    print("Opening Heat Map... Point the sensor at your hand!")

    while True:
        if ser.in_waiting > 0:
            line = ser.readline().decode('utf-8', errors='ignore').strip()
            parts = line.split(',')
            
            # We skip the first value (timestamp) and take the 64 pixels
            if len(parts) >= 65:
                try:
                    # Convert to float and ignore the timestamp
                    pixels = np.array([float(x) for x in parts[1:65]])
                    
                    # Reshape 64 pixels into an 8x8 grid
                    grid = pixels.reshape(8, 8)
                    
                    # Clear the previous drawing
                    ax.cla()
                    
                    # Draw the Heat Map
                    # cmap='magma' or 'inferno' looks very "thermal"
                    # interpolation='gaussian' makes it look smooth instead of blocky
                    sns.heatmap(grid, annot=False, cmap='magma', ax=ax, 
                                cbar=True, vmin=20, vmax=50, # Set range to 20°C - 50°C
                                interpolation='gaussian')
                    
                    plt.title(f"SentinelEdge Live Thermal Feed - Max: {np.max(pixels):.1f}°C")
                    plt.pause(0.01) # Small pause to update the window
                    
                except ValueError:
                    continue

except KeyboardInterrupt:
    print("Closing...")
    ser.close()