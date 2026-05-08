# FactoryPulse - Smart Factory Machine Health Monitoring System

FactoryPulse is a real-time IoT monitoring system for smart factory machines.  
It monitors machine temperature, vibration, power usage, and machine state.

The system detects abnormal conditions such as overheating, high vibration, and power issues, then shows alerts on a live dashboard.

## Project Objective

The main goal of this project is to monitor factory machine health in real time and detect problems early before machine failure happens.

## Technologies Used

- Python
- MQTT
- Eclipse Mosquitto
- InfluxDB
- Streamlit
- Pandas
- Plotly

## System Architecture

The system flow is:

```text
Simulator → MQTT Broker → Python Subscriber → InfluxDB → Streamlit Dashboard