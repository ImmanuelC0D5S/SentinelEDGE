import streamlit as st
import serial
import joblib
import numpy as np
import pandas as pd
import time
import plotly.express as px
import warnings

warnings.filterwarnings("ignore")

# --- PAGE CONFIG ---
st.set_page_config(page_title="SentinelEdge Dashboard", layout="wide")
st.title("🛡️ SentinelEdge: AI Thermal Protection")

# --- LOAD BRAIN ---
@st.cache_resource
def load_model():
    return joblib.load('sentinel_model.pkl')

model = load_model()
feature_names = ['max_t', 'mean_t', 'std_dev', 'hotspot', 'slope', 'amps']

# --- SIDEBAR SETTINGS ---
st.sidebar.header("Connection Settings")
port = st.sidebar.text_input("COM Port", value="COM6")
start_btn = st.sidebar.button("Start Monitoring")

# --- UI PLACEHOLDERS ---
col1, col2 = st.columns([1, 2])
with col1:
    status_box = st.empty()
    metric_max = st.empty()
    metric_delta = st.empty()
    metric_slope = st.empty()

with col2:
    st.subheader("Live Thermal Heatmap")
    chart_placeholder = st.empty()

# --- LIVE LOOP ---
if start_btn:
    try:
        ser = serial.Serial(port, 115200, timeout=0.05)
        st.sidebar.success(f"Connected to {port}")
        
        last_max_t = 25.0
        last_time = time.time()

        while True:
            # Clear buffer if it gets too full
            if ser.in_waiting > 500:
                ser.reset_input_buffer()

            line = ser.readline().decode('utf-8', errors='ignore').strip()
            parts = line.split(',')

            if len(parts) >= 65:
                try:
                    # 1. Data Processing
                    pixels = np.array([float(x) for x in parts[1:65]])
                    pixels = np.clip(pixels, 0, 80)
                    grid = pixels.reshape(8, 8)
                    
                    curr_max = np.max(pixels)
                    curr_mean = np.mean(pixels)
                    curr_delta = curr_max - curr_mean
                    now = time.time()
                    dt = now - last_time
                    curr_slope = (curr_max - last_max_t) / dt if dt > 0 else 0
                    
                    # 2. Prediction
                    features = [curr_max, curr_mean, np.std(pixels), curr_delta, curr_slope, 0.0]
                    feat_df = pd.DataFrame([features], columns=feature_names)
                    prediction = int(model.predict(feat_df)[0])
                    
                    if curr_max < 38.0: prediction = 0 # Physics Guard
                    
                    # Send to hardware
                    ser.write(str(prediction).encode())

                    # 3. Update Streamlit UI
                    status_labels = ["✅ SYSTEM HEALTHY", "⚠️ WARNING: OVERLOAD", "🔥 CRITICAL: WIRING FAULT"]
                    status_colors = ["green", "orange", "red"]
                    
                    status_box.markdown(f"### <span style='color:{status_colors[prediction]}'>{status_labels[prediction]}</span>", unsafe_allow_html=True)
                    
                    metric_max.metric("Max Temperature", f"{curr_max:.1f} °C")
                    metric_delta.metric("Thermal Gradient", f"{curr_delta:.1f} °C")
                    metric_slope.metric("Thermal Velocity", f"{curr_slope:.2f} °C/s")

                    # 4. Plot Heatmap using Plotly
                    fig = px.imshow(grid, color_continuous_scale="Magma", zmin=20, zmax=60, aspect="auto")
                    fig.update_layout(width=500, height=500, margin=dict(l=10, r=10, b=10, t=10))
                    chart_placeholder.plotly_chart(fig, use_container_width=True)

                    last_max_t = curr_max
                    last_time = now
                    
                except Exception as e:
                    continue
            
    except Exception as e:
        st.error(f"Error: {e}")