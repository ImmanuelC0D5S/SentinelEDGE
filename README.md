# SentinelEdge: Distributed AI Thermal Protection 🛡️⚡

**Developed for the Zenith Hackathon**  
*Problem Statement: Monitor the temperature of commonly used electrical devices and provide timely alerts or protective actions when unsafe heating occurs.*

## 🌟 Overview
SentinelEdge is a **Device-Aware** safety system that moves beyond reactive fuses to predictive protection. Standard circuit breakers are "blind" to loose connections and frayed wires, which generate fire-starting heat at low currents. 

**SentinelEdge** bridges this gap by using an 8x8 Infrared Thermal Array to "see" heat patterns and a Distributed Machine Learning architecture to classify them in real-time.

## 🏗️ System Architecture: The "Body-Brain" Model
We utilize a distributed inference pipeline to ensure high-resolution visualization without sacrificing safety:

1.  **The Node (ESP32-32X):** Functions as the nervous system. It captures a 64-pixel thermal matrix and streams it via UART at 5Hz. It also handles local actuation (Buzzer/Safety Cutoff).
2.  **The Brain (Laptop/Inference Engine):** A Python-based command center running a **300-tree Random Forest Classifier**. It performs real-time feature extraction and sends a 1-bit "Safe/Danger" command back to the hardware.
3.  **The Interface (Streamlit):** A web-based dashboard providing Gaussian-interpolated heatmaps and live diagnostic metrics.

## 🧠 Intelligence & Feature Engineering
Instead of raw image processing, we engineered a **6-Dimensional Feature Vector** to capture the physics of thermal runaway:

*   **Max Temp:** Peak thermal detection.
*   **Mean Temp:** Baseline environmental tracking.
*   **Std Deviation:** Measure of thermal complexity/chaos.
*   **Hotspot Delta ($T_{max} - T_{mean}$):** Isolates localized faults (loose wires) from general heating (toasters).
*   **Thermal Velocity ($dT/dt$):** Tracks the rate of rise to detect "runaway" conditions.
*   **Load Profile:** Correlation to simulated amperage.

### Model Performance
- **Algorithm:** Random Forest Classifier (300 Trees, Max Depth 6).
- **Accuracy:** 100% on Physics-Based Validation Set.
- **Recall:** 1.00 (Zero missed wiring anomalies).
- **Inference Latency:** < 1ms on the host machine.

## 🛠️ Hardware Stack
- **MCU:** ESP32-WROOM-32 (32X Base Model).
- **Sensor:** AMG8833 8x8 Infrared Thermopile Array (Grid-Eye).
- **HMI:** Active Buzzer (GPIO 18) for local acoustic alerts.
- **Protocol:** I2C (400kHz) for sensing; UART (115200) for telemetry.

## 💻 Software Stack
- **Firmware:** C++ / Arduino Framework.
- **Brain:** Python 3.14 + Scikit-Learn + Joblib.
- **Dashboard:** Streamlit + Plotly (Real-time Gaussian Interpolation).

## 🚀 Installation & Setup

1.  **Firmware:** Upload `Sentinel_Node.ino` to the ESP32 using the Arduino IDE. (Select **DOIT ESP32 DEVKIT V1**).
2.  **Data Processing:** Run `preprocess_data.py` to convert raw CSV captures into the smart feature vector.
3.  **Training:** Run `train_final_model.py` to generate the `sentinel_model.pkl`.
4.  **Dashboard:**
    ```bash
    python -m pip install streamlit plotly joblib scikit-learn pyserial
    python -m streamlit run app.py
    ```

## 🛡️ Safety Fail-Safes
- **Physics Guard:** A deterministic code override prevents alerts below 38°C (Human/Ambient baseline).
- **Noise Sanitization:** Hardware-level clipping to remove I2C signal outliers (-442/509 glitches).
- **Distributed Reliability:** The system uses ensemble majority voting to prevent "jumpy" false-positive trips.

## 👥 Team: Ground Zero
- **Hardware & Embedded:** Harshini Ashok & Dhanya P
- **Data Science & ML:** Immanuel A & Harshini Saughandhika P
