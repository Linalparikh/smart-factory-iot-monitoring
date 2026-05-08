from src.storage.queries import query_latest_machine_data

if __name__ == "__main__":
    results = query_latest_machine_data()

    print("📊 Latest InfluxDB Results:")
    for row in results:
        print(row)