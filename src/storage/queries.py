from influxdb_client import InfluxDBClient
import pandas as pd

from src.utils.config_loader import load_config


def get_client():
    config = load_config()
    influx_config = config["influxdb"]

    client = InfluxDBClient(
        url=influx_config["url"],
        token=influx_config["token"],
        org=influx_config["org"]
    )

    return client, influx_config


def query_latest_machine_data():
    client, influx_config = get_client()
    query_api = client.query_api()

    flux_query = f'''
    from(bucket: "{influx_config["bucket"]}")
      |> range(start: -15m)
      |> filter(fn: (r) => r["_measurement"] == "machine_metrics")
      |> filter(fn: (r) => r["_field"] == "temperature" or r["_field"] == "vibration" or r["_field"] == "power_usage" or r["_field"] == "status_code" or r["_field"] == "alert_text")
      |> pivot(rowKey: ["_time", "machine_id", "machine_type", "zone", "machine_state"], columnKey: ["_field"], valueColumn: "_value")
      |> group(columns: ["machine_id"])
      |> sort(columns: ["_time"], desc: true)
      |> limit(n: 1)
      |> sort(columns: ["machine_id"], desc: false)
    '''

    tables = query_api.query_data_frame(flux_query)

    if isinstance(tables, list):
        df = pd.concat(tables, ignore_index=True) if tables else pd.DataFrame()
    else:
        df = tables

    if df is None or df.empty:
        return pd.DataFrame()

    keep_cols = [
        "_time", "machine_id", "machine_type", "zone", "machine_state",
        "temperature", "vibration", "power_usage", "status_code", "alert_text"
    ]
    existing_cols = [col for col in keep_cols if col in df.columns]
    df = df[existing_cols].copy()

    df.rename(columns={"_time": "time"}, inplace=True)

    def map_status(code):
        try:
            code = float(code)
            if code == 2.0:
                return "CRITICAL"
            if code == 1.0:
                return "WARNING"
            return "NORMAL"
        except Exception:
            return "NORMAL"

    if "status_code" in df.columns:
        df["status"] = df["status_code"].apply(map_status)
    else:
        df["status"] = "NORMAL"

    if "alert_text" not in df.columns:
        df["alert_text"] = "none"

    return df


def query_recent_timeseries():
    client, influx_config = get_client()
    query_api = client.query_api()

    flux_query = f'''
    from(bucket: "{influx_config["bucket"]}")
      |> range(start: -30m)
      |> filter(fn: (r) => r["_measurement"] == "machine_metrics")
      |> filter(fn: (r) => r["_field"] == "temperature" or r["_field"] == "vibration" or r["_field"] == "power_usage")
      |> keep(columns: ["_time", "_field", "_value", "machine_id"])
      |> sort(columns: ["_time"], desc: false)
    '''

    tables = query_api.query_data_frame(flux_query)

    if isinstance(tables, list):
        df = pd.concat(tables, ignore_index=True) if tables else pd.DataFrame()
    else:
        df = tables

    if df is None or df.empty:
        return pd.DataFrame()

    keep_cols = ["_time", "_field", "_value", "machine_id"]
    existing_cols = [col for col in keep_cols if col in df.columns]
    df = df[existing_cols].copy()

    df.rename(columns={"_time": "time", "_field": "metric", "_value": "value"}, inplace=True)
    return df


def query_recent_alerts():
    client, influx_config = get_client()
    query_api = client.query_api()

    flux_query = f'''
    from(bucket: "{influx_config["bucket"]}")
      |> range(start: -30m)
      |> filter(fn: (r) => r["_measurement"] == "machine_metrics")
      |> filter(fn: (r) => r["_field"] == "alert_text")
      |> filter(fn: (r) => r["_value"] != "none")
      |> keep(columns: ["_time", "_value", "machine_id", "machine_type", "zone", "machine_state"])
      |> sort(columns: ["_time"], desc: true)
      |> limit(n: 20)
    '''

    tables = query_api.query_data_frame(flux_query)

    if isinstance(tables, list):
        df = pd.concat(tables, ignore_index=True) if tables else pd.DataFrame()
    else:
        df = tables

    if df is None or df.empty:
        return pd.DataFrame()

    keep_cols = ["_time", "_value", "machine_id", "machine_type", "zone", "machine_state"]
    existing_cols = [col for col in keep_cols if col in df.columns]
    df = df[existing_cols].copy()

    df.rename(columns={"_time": "time", "_value": "alert"}, inplace=True)
    return df