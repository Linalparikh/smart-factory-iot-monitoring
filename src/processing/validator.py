def validate_data(data: dict):
    """Validate incoming data"""

    required_fields = [
        "timestamp",
        "machine_id",
        "temperature",
        "vibration",
        "power_usage"
    ]

    for field in required_fields:
        if field not in data:
            return False, f"Missing field: {field}"

    # Check null values
    if data["temperature"] is None:
        return False, "Temperature is null"

    # Check types
    if not isinstance(data["temperature"], (int, float)):
        return False, "Invalid temperature type"

    if not isinstance(data["vibration"], (int, float)):
        return False, "Invalid vibration type"

    return True, "Valid"