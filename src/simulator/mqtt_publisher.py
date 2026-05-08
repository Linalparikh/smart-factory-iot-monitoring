import json
import uuid

try:
    import paho.mqtt.client as mqtt
except ImportError:
    mqtt = None

from src.utils.config_loader import load_config


class MQTTPublisher:
    def __init__(self):
        config = load_config()
        mqtt_config = config["mqtt"]

        self.broker_host = mqtt_config["broker_host"]
        self.broker_port = mqtt_config["broker_port"]
        self.topic = mqtt_config["topic"]
        client_id_prefix = mqtt_config["client_id_prefix"]

        self.client = mqtt.Client(client_id=f"{client_id_prefix}_{uuid.uuid4().hex[:8]}")
        self.client.connect(self.broker_host, self.broker_port, 60)

    def publish(self, payload: dict):
        message = json.dumps(payload)
        result = self.client.publish(self.topic, message)

        if result.rc == 0:
            print(f"✅ Published to MQTT topic '{self.topic}'")
        else:
            print(f"❌ Failed to publish to MQTT topic '{self.topic}'")