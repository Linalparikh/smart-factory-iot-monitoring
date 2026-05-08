import os
import yaml
from dotenv import load_dotenv

load_dotenv()


def load_config():
    config_path = os.path.join("config", "settings.yaml")

    with open(config_path, "r") as file:
        config = yaml.safe_load(file)

    config["influxdb"] = {
        "url": os.getenv("INFLUXDB_URL"),
        "token": os.getenv("INFLUXDB_TOKEN"),
        "org": os.getenv("INFLUXDB_ORG"),
        "bucket": os.getenv("INFLUXDB_BUCKET"),
    }

    return config