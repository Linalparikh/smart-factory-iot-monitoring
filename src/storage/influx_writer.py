from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS

from src.utils.config_loader import load_config


class InfluxWriter:
    def __init__(self):
        config = load_config()
        influx_config = config["influxdb"]

        self.url = influx_config["url"]
        self.token = influx_config["token"]
        self.org = influx_config["org"]
        self.bucket = influx_config["bucket"]

        self.client = InfluxDBClient(
            url=self.url,
            token=self.token,
            org=self.org
        )
        self.write_api = self.client.write_api(write_options=SYNCHRONOUS)

    def write_machine_data(self, data: dict):
        try:
            point = (
                Point("machine_metrics")
                .tag("machine_id", str(data["machine_id"]))
                .tag("machine_type", str(data.get("machine_type", "unknown")))
                .tag("zone", str(data.get("zone", "unknown")))
                .tag("machine_state", str(data.get("machine_state", "unknown")))
                .field("temperature", float(data["temperature"]))
                .field("vibration", float(data["vibration"]))
                .field("power_usage", float(data["power_usage"]))
                .field("status_code", 2.0 if data.get("status") == "CRITICAL" else 1.0 if data.get("status") == "WARNING" else 0.0)
                .field("fault_type_text", str(data.get("fault_type", "none")))
                .field("alert_text", str(data.get("alert") or "none"))
                .time(data["timestamp"], WritePrecision.NS)
            )

            self.write_api.write(bucket=self.bucket, org=self.org, record=point)
            print("💾 Data written to InfluxDB")

        except Exception as e:
            print(f"❌ Failed to write to InfluxDB: {e}")