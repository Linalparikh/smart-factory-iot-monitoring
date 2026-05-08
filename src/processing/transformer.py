def transform_data(data: dict):
    """Clean and transform data"""

    # Round values
    data["temperature"] = round(data["temperature"], 2)
    data["vibration"] = round(data["vibration"], 3)
    data["power_usage"] = round(data["power_usage"], 2)

    return data