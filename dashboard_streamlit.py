import streamlit as st
import paho.mqtt.client as mqtt
import json
from collections import deque
import pandas as pd
import plotly.express as px
import time
from datetime import datetime

# ---------------- CONFIG ---------------- #
BROKER = "broker.hivemq.com"
TOPIC = "home/simulated/sensors"
GAS_ALERT_THRESHOLD = 400
data_buffer = deque(maxlen=30)

# --------------- MQTT CALLBACKS --------------- #
def on_connect(client, userdata, flags, rc):
    print("Connected to MQTT broker with status code:", rc)
    client.subscribe(TOPIC)

def on_message(client, userdata, msg):
    try:
        data = json.loads(msg.payload.decode())
        data["timestamp"] = datetime.now()
        data_buffer.append(data)
        print("Received:", data)
    except Exception as e:
        print("Error:", e)


# --------------- STREAMLIT UI SETUP --------------- #
st.set_page_config(page_title="Virtual Smart Home Dashboard", layout="wide")

st.title("🏠 Virtual Smart Home Dashboard")
st.caption("Live monitoring of simulated IoT sensor data")

if "update_counter" not in st.session_state:
    st.session_state.update_counter = 0

status_box = st.empty()

col1, col2, col3, col4 = st.columns(4)
temp_box = col1.empty()
hum_box = col2.empty()
gas_box = col3.empty()
motion_box = col4.empty()

alert_box = st.empty()

st.subheader("📉 Live Sensor Trends (Last 30 Readings)")

# Chart containers
temp_chart = st.container()
humid_chart = st.container()
gas_chart = st.container()

# --------------- MQTT CLIENT --------------- #
client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message
client.connect(BROKER, 1883, 60)
client.loop_start()

status_box.success(f"✅ Subscribed to `{TOPIC}` from `{BROKER}`")

# --------------- LIVE UPDATE LOOP --------------- #
while True:
    if len(data_buffer) > 0:
        df = pd.DataFrame(list(data_buffer))
        latest = df.iloc[-1]

        # Update metrics
        temp_box.metric("🌡 Temperature (°C)", round(latest["temperature"], 2))
        hum_box.metric("💧 Humidity (%)", round(latest["humidity"], 2))
        gas_box.metric("🟩 Gas (ppm)", latest["gas_ppm"])
        motion_box.metric("🕴 Motion", latest["motion"])

        # Gas alert
        if latest["gas_ppm"] > GAS_ALERT_THRESHOLD:
            alert_box.error(f"🚨 High gas level detected: {latest['gas_ppm']} ppm (>400)")
        else:
            alert_box.empty()

        # Temperature Chart
        fig_t = px.line(df, x="timestamp", y="temperature", title="Temperature Trend", line_shape="spline")
        temp_chart.plotly_chart(fig_t, key=f"temp_plot_{st.session_state.update_counter}", use_container_width=True)

        # Humidity Chart
        fig_h = px.line(df, x="timestamp", y="humidity", title="Humidity Trend", line_shape="spline")
        humid_chart.plotly_chart(fig_h, key=f"humid_plot_{st.session_state.update_counter}", use_container_width=True)

        # Gas Chart
        fig_g = px.line(df, x="timestamp", y="gas_ppm", title="Gas PPM Trend", line_shape="spline")
        fig_g.add_hline(y=GAS_ALERT_THRESHOLD, line_dash="dash")
        gas_chart.plotly_chart(fig_g, key=f"gas_plot_{st.session_state.update_counter}", use_container_width=True)

        # Increment key
        st.session_state.update_counter += 1

    time.sleep(1)
