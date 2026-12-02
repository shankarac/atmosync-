import random
import json
import time
from datetime import datetime
from kafka import KafkaProducer
from kafka.errors import KafkaError

# 1. Connect to Kafka
producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda v: json.dumps(v).encode("utf-8"),
    acks="all",
    retries=5
)

# 2. Container fleet
# AV0001 stays inside the safe band.
# AV0002 is a drifting reefer: temperature climbs until it is at risk.
# AV0003 keeps a normal climate, then hits a humidity spike.
commodity = "Avocado"

containers = [
    {
        "container_id": "AV0001",
        "origin": "Hyderabad",
        "destination": "Mumbai",
        "scenario": "normal",
    },
    {
        "container_id": "AV0002",
        "origin": "Hyderabad",
        "destination": "Delhi",
        "scenario": "temperature_drift",
        "temperature": 6.4,
    },
    {
        "container_id": "AV0003",
        "origin": "Bangalore",
        "destination": "Chennai",
        "scenario": "humidity_spike",
        "tick": 0,
    },
]


def classify(temperature, humidity, vibration, scenario):
    reasons = []

    if temperature < 4 or temperature > 7:
        if scenario == "temperature_drift":
            reasons.append("Temperature drift")
        else:
            reasons.append("Temperature abnormal")

    if humidity < 85 or humidity > 95:
        if scenario == "humidity_spike" and humidity > 95:
            reasons.append("Humidity spike")
        else:
            reasons.append("Humidity abnormal")

    if vibration > 4:
        reasons.append("High vibration")

    if reasons:
        return "RISK", reasons

    return "SAFE", []


def normal_reading():
    return (
        round(random.uniform(4.6, 6.4), 2),
        round(random.uniform(86, 92), 2),
        round(random.uniform(0.2, 2.8), 2),
    )


def drifting_reading(container):
    # Cold-chain drift: the reefer warms a little on every reading.
    container["temperature"] = round(
        min(container["temperature"] + random.uniform(0.35, 0.7), 10.5),
        2,
    )
    humidity = round(random.uniform(86, 92), 2)
    vibration = round(random.uniform(0.4, 2.4), 2)
    return container["temperature"], humidity, vibration


def humidity_spike_reading(container):
    container["tick"] += 1
    temperature = round(random.uniform(4.8, 6.2), 2)
    vibration = round(random.uniform(0.3, 2.2), 2)

    # A short spike, then the humidity returns to the safe band.
    if container["tick"] % 4 in (2, 3):
        humidity = round(random.uniform(96.5, 99.0), 2)
    else:
        humidity = round(random.uniform(86, 92), 2)

    return temperature, humidity, vibration


def reading_for(container):
    scenario = container["scenario"]

    if scenario == "temperature_drift":
        return drifting_reading(container)

    if scenario == "humidity_spike":
        return humidity_spike_reading(container)

    return normal_reading()


print("Kafka Producer Connected!")
print("Sending Sensor Data...")
print("Scenarios: normal, temperature drift, humidity spike")

try:
    while True:

        cycle_report = []

        for container in containers:

            temperature, humidity, vibration = reading_for(container)
            status, reasons = classify(
                temperature,
                humidity,
                vibration,
                container["scenario"],
            )

            recorded_at = datetime.now().isoformat(
                timespec="seconds"
            )

            sensor_data = {
                "container_id": container["container_id"],
                "commodity": commodity,
                "temperature": temperature,
                "humidity": humidity,
                "vibration": vibration,
                "status": status,
                "recorded_at": recorded_at,
                "origin": container["origin"],
                "destination": container["destination"],
                "transport_status": "IN_TRANSIT",
                "scenario": container["scenario"],
                "risk_reasons": reasons,
            }

            future = producer.send(
                "atmosync-sensors",
                key=container["container_id"].encode("utf-8"),
                value=sensor_data,
            )

            record_metadata = future.get(timeout=10)

            print("\nData Sent Successfully!")
            print("Topic:", record_metadata.topic)
            print("Partition:", record_metadata.partition)
            print("Offset:", record_metadata.offset)
            print("Sensor Data:", json.dumps(
                sensor_data, indent=4
            ))

            cycle_report.append(sensor_data)

        at_risk = [
            item for item in cycle_report
            if item["status"] == "RISK"
        ]
        safe = [
            item for item in cycle_report
            if item["status"] == "SAFE"
        ]

        print("\n================================")
        print("PIPELINE MONITOR")
        print("================================")
        print("Containers in this cycle:", len(cycle_report))
        print("At-Risk containers:", len(at_risk))

        if at_risk:
            for item in at_risk:
                print(
                    f"  AT-RISK {item['container_id']} "
                    f"({item['scenario']}): "
                    f"{', '.join(item['risk_reasons'])}"
                )
        else:
            print("  None")

        print(
            "Safe containers:",
            ", ".join(item["container_id"] for item in safe) or "None",
        )
        print("================================\n")

        time.sleep(5)

except KeyboardInterrupt:
    print("\nProducer Stopped by User")

except KafkaError as e:
    print("Kafka Error:", e)

except Exception as e:
    print("Unexpected Error:", e)

finally:
    producer.close()
    print("Kafka Producer Closed")
