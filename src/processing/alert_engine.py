def generate_alert(data: dict):
    """Apply business logic"""

    temp = data["temperature"]
    vibration = data["vibration"]

    status = "NORMAL"
    alert = None

    if temp > 100:
        status = "CRITICAL"
        alert = "Overheating detected"

    elif temp > 90:
        status = "WARNING"
        alert = "High temperature"

    if vibration > 1.5:
        status = "CRITICAL"
        alert = "High vibration anomaly"

    data["status"] = status
    data["alert"] = alert

    return data