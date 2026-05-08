import json
import paho.mqtt.client as mqtt

from src.utils.config_loader import load_config


def on_connect(client, userdata, flags, rc):
    config = load_config()
    topic = config["mqtt"]["topic"]

    if rc == 0:
        print("✅ Connected to MQTT broker")
        client.subscribe(topic)
        print(f"📥 Subscribed to topic: {topic}")
    else:
        print(f"❌ Connection failed with code {rc}")


from src.processing.processor import process_message

def on_message(client, userdata, msg):
    try:
        payload = msg.payload.decode()

        print("\n📩 Raw Message:")
        print(payload)

        processed = process_message(payload)

        print("-" * 60)

    except Exception as e:
        print(f"❌ Error reading message: {e}")

def run_subscriber():
    config = load_config()
    mqtt_config = config["mqtt"]

    client = mqtt.Client()
    client.on_connect = on_connect
    client.on_message = on_message

    client.connect(mqtt_config["broker_host"], mqtt_config["broker_port"], 60)
    client.loop_forever()


if __name__ == "__main__":
    run_subscriber()