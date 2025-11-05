import time
import random
import json
import paho.mqtt.client as mqtt

BROKER = "broker.hivemq.com"
PORT = 1883
TOPIC = "home/simulated/sensors"

client = mqtt.Client(client_id="VirtualSensorDevice01")  # ✅ remove callback_api_version
client.connect(BROKER, PORT, keepalive=60)

def generate_sensor_data():
    return {
        "temperature": round(random.uniform(20.0, 30.0), 2),
        "humidity": round(random.uniform(30.0, 60.0), 2),
        "gas_ppm": random.randint(200, 500),
        "motion": random.choice(["Detected", "None"])
    }

print(f"Publishing to MQTT broker at {BROKER} on topic {TOPIC}...")

while True:
    data = generate_sensor_data()
    client.publish(TOPIC, json.dumps(data))
    print("Published:", data)
    time.sleep(3)
