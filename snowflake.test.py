
import os
import json
from datetime import datetime

from kafka import KafkaConsumer
import snowflake.connector

# ==========================================
# 1. SNOWFLAKE CONNECTION
# ==========================================

account_id = "oudmvgc-fl26841"

snowflake_password = os.getenv("SNOWFLAKE_PASSWORD")

if not snowflake_password:
    raise ValueError(
        "SNOWFLAKE_PASSWORD environment variable is missing"
    )

conn = snowflake.connector.connect(
    account=account_id,
    user="HARIKARNATI",
    password=snowflake_password,
    warehouse="COMPUTE_WH",
    database="ATMOSYNC_DB",
    schema="ATMOSYNC_DB_RAW"
)

cur = conn.cursor()

print("Snowflake Connected Successfully!")

# ==========================================
# 2. CONNECT TO KAFKA CONSUMER
# ==========================================

consumer = KafkaConsumer(
    "atmosync-sensors",
    bootstrap_servers="localhost:9092",
    value_deserializer=lambda x: json.loads(
        x.decode("utf-8")
    ),
    group_id="atmosync-snowflake-consumer",
    auto_offset_reset="latest",
    enable_auto_commit=False
)

print("Kafka Consumer Connected!")
print("Waiting for Sensor Data...")

# ==========================================
# 3. SNOWFLAKE INSERT QUERY
# ==========================================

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

# ==========================================
# 4. RECEIVE KAFKA MESSAGES
# ==========================================

try:

    for message in consumer:

        sensor_data = message.value

        print("\nReceived Kafka Data:")
        print(json.dumps(sensor_data, indent=4))

        # 5. Extract Sensor Values

        container_id = sensor_data["container_id"]
        commodity = sensor_data["commodity"]

        temperature = float(sensor_data["temperature"])
        humidity = float(sensor_data["humidity"])
        vibration = float(sensor_data["vibration"])

        status = sensor_data["status"]

        # 6. Extract Timestamp

        recorded_at = datetime.fromisoformat(
            sensor_data["recorded_at"]
        )

        # 7. Extract Transport Details

        origin = sensor_data["origin"]
        destination = sensor_data["destination"]

        transport_status = sensor_data["transport_status"]

        # 8. Prepare Snowflake Values

        sensor_values = (
            container_id,
            commodity,
            temperature,
            humidity,
            vibration,
            status,
            recorded_at,
            origin,
            destination,
            transport_status
        )

        # 9. Insert Data into Snowflake

        cur.execute(insert_query, sensor_values)

        conn.commit()

        # 10. Commit Kafka Offset After Successful Insert

        consumer.commit()

        print("\nSensor Data Inserted Successfully!")

        print("Container ID:", container_id)
        print("Temperature:", temperature)
        print("Humidity:", humidity)
        print("Vibration:", vibration)
        print("Status:", status)

        print("Origin:", origin)
        print("Destination:", destination)
        print("Transport Status:", transport_status)

except KeyboardInterrupt:

    print("\nConsumer Stopped by User")

except Exception as e:

    print("\nError:", e)

    # Do not commit the failed message.
    # Restarting the consumer can retry it.

finally:

    consumer.close()
    cur.close()
    conn.close()

    print("\nKafka Consumer Closed!")
    print("Snowflake Connection Closed!")
