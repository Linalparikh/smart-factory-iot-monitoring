import json

from src.processing.validator import validate_data
from src.processing.transformer import transform_data
from src.processing.alert_engine import generate_alert
from src.storage.influx_writer import InfluxWriter

writer = InfluxWriter()


def process_message(raw_message: str):
    """Full processing pipeline"""

    try:
        data = json.loads(raw_message)

        is_valid, message = validate_data(data)
        if not is_valid:
            print(f"❌ Validation failed: {message}")
            return None

        data = transform_data(data)
        data = generate_alert(data)

        print("✅ Processed Data:")
        print(data)

        writer.write_machine_data(data)

        return data

    except Exception as e:
        print(f"❌ Processing error: {e}")
        return None