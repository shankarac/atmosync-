import os
import snowflake.connector
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Connect to Snowflake
conn = snowflake.connector.connect(
    account=os.getenv("SNOWFLAKE_ACCOUNT"),
    user=os.getenv("SNOWFLAKE_USER"),
    password=os.getenv("SNOWFLAKE_PASSWORD"),
    warehouse="COMPUTE_WH",
    database="ATMOSYNC_DB",
    schema="ATMOSYNC_DB_RAW"
)

print("Snowflake Connected Successfully!")

conn.close()
print("Connection Closed Successfully!")