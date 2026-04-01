import serial
import joblib
import numpy as np

# Load the brain
model = joblib.load('sentinel_model.pkl')

# Connect to ESP32 (Check your COM port!)
ser = serial.Serial('COM3', 115200) 

while True:
    if ser.in_waiting > 0:
        line = ser.readline().decode('utf-8').strip()
        
        try:
            # Receive: "max,mean,std,delta,slope,amps"
            features = [float(x) for x in line.split(',')]
            
            # Make the prediction
            prediction = model.predict([features])[0]
            
            # Send result back to ESP32
            # 0=Normal, 1=Overload, 2=Wiring Fault
            ser.write(str(int(prediction)).encode())
            
            print(f"Detected State: {prediction} | Data: {line}")
        except:
            continue