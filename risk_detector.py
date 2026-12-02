
import json
import os
from datetime import datetime

from kafka import KafkaConsumer
import snowflake.connector

# =====================================
# 1. SAFE JSON FUNCTION
# =====================================

def safe_json(data):

    try:
        return json.loads(data.decode("utf-8"))

    except (json.JSONDecodeError, UnicodeDecodeError):
        print("Invalid Kafka message:", data)
        return None


# =====================================
# 2. SNOWFLAKE CONNECTION
# =====================================

password = os.getenv("SNOWFLAKE_PASSWORD")

if not password:
    raise ValueError("Snowflake password is not set!")

conn = snowflake.connector.connect(
    account="oudmvgc-fl26841",
    user="HARIKARNATI",
    password=password,
    warehouse="COMPUTE_WH",
    database="ATMOSYNC_DB",
    schema="ATMOSYNC_DB_RAW"
)

cur = conn.cursor()

print("Snowflake Connected Successfully!")


# =====================================
# 3. KAFKA CONSUMER
# =====================================

consumer = KafkaConsumer(
    "atmosync-sensors",
    bootstrap_servers="localhost:9092",
    auto_offset_reset="latest",
    value_deserializer=safe_json,
    group_id="atmosync-risk-detector",
    enable_auto_commit=False
)

print("AtmoSync Risk Detector Started!")
print("Waiting for Sensor Data...")


# =====================================
# 4. SNOWFLAKE INSERT QUERY
# =====================================

insert_query = """
INSERT INTO ATMOSYNC_DB.ATMOSYNC_DB_RAW.AVOCADO_SENSOR_DATA
(
    CONTAINER_ID,
    COMMODITY,
    TEMPERATURE,
    HUMIDITY,
    VIBRATION,
    STATUS,
    RECORDED_AT,
    ORIGIN,
    DESTINATION,
    TRANSPORT_STATUS
)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""


# =====================================
# 5. RECEIVE SENSOR DATA
# =====================================

try:

    for message in consumer:

        data = message.value

        # Skip invalid JSON
        if not isinstance(data, dict):
            print("Invalid message skipped!")
            consumer.commit()
            continue

        # =================================
        # 6. EXTRACT SENSOR VALUES
        # =================================

        required_fields = [
            "container_id",
            "temperature",
            "humidity",
            "vibration",
            "origin",
            "destination",
            "transport_status"
        ]

        missing_fields = [
            field for field in required_fields
            if data.get(field) is None
        ]

        if missing_fields:
            print("Missing fields:", missing_fields)
            raise ValueError("Incomplete sensor message")

        container_id = data["container_id"]

        commodity = data.get("commodity", "Avocado")

        temp = float(data["temperature"])
        humidity = float(data["humidity"])
        vibration = float(data["vibration"])

        origin = data["origin"]
        destination = data["destination"]

        transport_status = data["transport_status"]

        # =================================
        # 7. CONVERT TIMESTAMP
        # =================================

        recorded_at = data.get("recorded_at")

        if recorded_at:
            recorded_at = datetime.fromisoformat(
                recorded_at.replace("Z", "+00:00")
            ).replace(tzinfo=None)
        else:
            recorded_at = datetime.now()

        # =================================
        # 8. RISK DETECTION
        # =================================

        scenario = data.get("scenario", "normal")
        reasons = []

        if temp < 4 or temp > 7:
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
            status = "RISK"
        else:
            status = "SAFE"

        # =================================
        # 9. DISPLAY SENSOR RESULTS
        # =================================

        print("\n================================")
        print("ATMOSYNC SENSOR MONITORING")
        print("================================")

        print("Container:", container_id)
        print("Commodity:", commodity)

        print("Temperature:", temp)
        print("Humidity:", humidity)
        print("Vibration:", vibration)

        print("Sensor Status:", status)
        print("Scenario:", scenario)

        if status == "RISK":
            print("Pipeline Alert: At-Risk container", container_id)

        print("Recorded At:", recorded_at)

        print("Origin:", origin)
        print("Destination:", destination)

        print("Transport Status:", transport_status)

        if reasons:
            print("Risk Reasons:", ", ".join(reasons))
        else:
            print("No Sensor Risks Detected")

        # =================================
        # 10. PREPARE SNOWFLAKE VALUES
        # =================================

        sensor_values = (
            container_id,
            commodity,
            temp,
            humidity,
            vibration,
            status,
            recorded_at,
            origin,
            destination,
            transport_status
        )

        # =================================
        # 11. INSERT INTO SNOWFLAKE
        # =================================

        try:

            cur.execute(insert_query, sensor_values)

            conn.commit()

            # Commit Kafka offset only after
            # successful Snowflake insertion

            consumer.commit()

            print("\nSnowflake: Record Inserted Successfully!")

        except Exception as e:

            conn.rollback()

            print("Snowflake Insert Error:", e)

            # Stop processing so failed message
            # can be retried after restart

            raise

        print("================================\n")


except KeyboardInterrupt:

    print("\nAtmoSync Risk Detector Stopped!")


except Exception as e:

    print("\nAtmoSync Error:", e)


finally:

    consumer.close()
    cur.close()
    conn.close()

    print("\nKafka Consumer Closed!")
    print("Snowflake Connection Closed!")
