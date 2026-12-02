
import json
import os
from datetime import datetime

from kafka import KafkaConsumer
import snowflake.connector
from dotenv import load_dotenv

load_dotenv()


# 1. JSON Deserializer
def deserialize_json(data):
    if not data:
        return None

    try:
        return json.loads(data.decode("utf-8"))

    except (json.JSONDecodeError, UnicodeDecodeError):
        print("Invalid JSON message skipped")
        return None


# 2. Connect to Kafka
consumer = KafkaConsumer(
    "atmosync-sensors",
    bootstrap_servers="localhost:9092",
    auto_offset_reset="latest",
    group_id="atmosync-snowflake",
    enable_auto_commit=False,
    value_deserializer=deserialize_json
)

conn = None
cursor = None

try:

    # 3. Connect to Snowflake
    conn = snowflake.connector.connect(
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        warehouse="COMPUTE_WH",
        database="ATMOSYNC_DB",
        schema="ATMOSYNC_DB_RAW"
    )

    cursor = conn.cursor()

    print("Kafka Connected Successfully!")
    print("Snowflake Connected Successfully!")
    print("Waiting for sensor data...")


    # 4. Read Kafka Messages
    for message in consumer:

        data = message.value

        if not isinstance(data, dict):
            print("Invalid message skipped")
            consumer.commit()
            continue

        try:

            # 5. Extract Sensor Details
            container = data["container_id"]
            commodity = data.get("commodity", "Avocado")

            temp = float(data["temperature"])
            humidity = float(data["humidity"])
            vibration = float(data["vibration"])

            origin = data.get("origin")
            destination = data.get("destination")
            transport_status = data.get(
                "transport_status", "IN_TRANSIT"
            )

            recorded_at = data.get("recorded_at")

            if recorded_at:
                recorded_at = datetime.fromisoformat(
                    recorded_at.replace("Z", "+00:00")
                ).replace(tzinfo=None)
            else:
                recorded_at = datetime.now()


            # 6. Calculate Risk Status
            if (
                temp < 4 or temp > 7
                or humidity < 85 or humidity > 95
                or vibration > 4
            ):
                status = "RISK"
            else:
                status = "SAFE"


            # 7. Insert Data into Snowflake
            cursor.execute("""
                INSERT INTO AVOCADO_SENSOR_DATA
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
                VALUES (%s, %s, %s, %s, %s,
                        %s, %s, %s, %s, %s)
            """, (
                container,
                commodity,
                temp,
                humidity,
                vibration,
                status,
                recorded_at,
                origin,
                destination,
                transport_status
            ))

            # 8. Commit Snowflake First
            conn.commit()

            # 9. Commit Kafka Offset
            consumer.commit()

            scenario = data.get("scenario", "normal")
            alert = "AT-RISK" if status == "RISK" else "SAFE"

            print(
                f"Inserted: {container} | "
                f"{alert} | {scenario} | {origin} -> {destination}"
            )

        except (KeyError, ValueError, TypeError) as e:

            print("Invalid sensor data:", e)

        except snowflake.connector.Error as e:

            conn.rollback()
            print("Snowflake Insert Error:", e)


except KeyboardInterrupt:

    print("\nStopping Consumer...")


except snowflake.connector.Error as e:

    print("Snowflake Connection Error:", e)


finally:

    if cursor:
        cursor.close()

    if conn:
        conn.close()

    consumer.close()

    print("Connections Closed.")
