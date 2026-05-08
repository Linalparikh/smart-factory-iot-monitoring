import time
import random
import uuid
from datetime import datetime

from src.utils.config_loader import load_config
from src.simulator.mqtt_publisher import MQTTPublisher


def generate_machine_data(machine):
    base_temp = machine["base_temp"]
    base_vibration = machine["base_vibration"]
    base_power = machine["base_power"]

    temperature = base_temp + random.uniform(-5, 5)
    vibration = base_vibration + random.uniform(-0.05, 0.05)
    power = base_power + random.uniform(-1, 1)

    state = random.choice(["ON", "ON", "ON", "IDLE", "OFF"])

    fault_type = random.choice(["none", "spike", "drop", "null", "out_of_range"])

    if fault_type == "spike":
        temperature += random.uniform(20, 40)
        vibration += random.uniform(0.5, 1.0)
    elif fault_type == "drop":
        power = 0
    elif fault_type == "null":
        temperature = None
    elif fault_type == "out_of_range":
        vibration = random.uniform(5, 10)

    data = {
        "message_id": str(uuid.uuid4()),
        "timestamp": datetime.utcnow().isoformat(),
        "machine_id": machine["id"],
        "machine_type": machine["type"],
        "zone": machine["zone"],
        "temperature": temperature,
        "vibration": vibration,
        "power_usage": power,
        "machine_state": state,
        "fault_type": fault_type
    }

    return data


def run_simulator():
    config = load_config()
    interval = config["simulation"]["interval_seconds"]
    machines = config["machines"]

    publisher = MQTTPublisher()

    print("🚀 Simulator Started...\n")

    while True:
        for machine in machines:
            data = generate_machine_data(machine)

            print("📡 Generated Data:")
            print(data)

            publisher.publish(data)
            print("-" * 50)

        time.sleep(interval)


if __name__ == "__main__":
    run_simulator()