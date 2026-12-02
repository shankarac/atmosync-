
import streamlit as st
import pandas as pd
import snowflake.connector
import os

from dotenv import load_dotenv
from streamlit_autorefresh import st_autorefresh

# =====================================
# 1. LOAD ENVIRONMENT VARIABLES
# =====================================

load_dotenv()

# =====================================
# 2. DASHBOARD SETTINGS
# =====================================

st.set_page_config(
    page_title="AtmoSync",
    page_icon="🥑",
    layout="wide"
)

st.title("🥑 AtmoSync - Micro-Climate Monitoring")

st.caption(
    "Real-Time Avocado Transportation Monitoring"
)

# Auto Refresh - Every 10 Seconds
st_autorefresh(
    interval=10000,
    key="refresh"
)

# =====================================
# 3. SNOWFLAKE CONNECTION
# =====================================

def get_connection():

    account = os.getenv("SNOWFLAKE_ACCOUNT")
    user = os.getenv("SNOWFLAKE_USER")
    password = os.getenv("SNOWFLAKE_PASSWORD")

    if not account or not user or not password:
        raise ValueError(
            "Snowflake credentials missing. Check .env file."
        )

    return snowflake.connector.connect(
        account=account,
        user=user,
        password=password,
        warehouse="COMPUTE_WH",
        database="ATMOSYNC_DB",
        schema="ATMOSYNC_DB_RAW"
    )


# =====================================
# 4. FETCH SENSOR DATA
# =====================================

@st.cache_data(ttl=10, show_spinner=False)
def load_data():

    conn = get_connection()

    try:

        query = """
        SELECT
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

        FROM ATMOSYNC_DB.ATMOSYNC_DB_RAW.AVOCADO_SENSOR_DATA

        ORDER BY RECORDED_AT DESC
        """

        df = pd.read_sql(query, conn)

        return df

    finally:
        conn.close()


# =====================================
# 5. HELPER FUNCTION
# GET LATEST NON-EMPTY VALUE
# =====================================

def get_latest_value(df, column, container_id):

    container_data = df[
        df["CONTAINER_ID"] == container_id
    ]

    values = container_data[column].dropna()

    for value in values:

        value = str(value).strip()

        if value and value.upper() not in [
            "NONE", "NULL", "NAN"
        ]:
            return value

    return "Not Available"


# =====================================
# 6. DISPLAY DASHBOARD
# =====================================

try:

    df = load_data()

    if df.empty:

        st.warning(
            "No sensor data available in Snowflake."
        )

        st.stop()

    # Clean Data
    df["RECORDED_AT"] = pd.to_datetime(
        df["RECORDED_AT"],
        errors="coerce"
    )

    df = df.sort_values(
        "RECORDED_AT",
        ascending=False
    ).reset_index(drop=True)

    # Latest Sensor Record
    latest = df.iloc[0]

    container_id = latest["CONTAINER_ID"]

    # Clean Status
    df["STATUS"] = (
        df["STATUS"]
        .fillna("UNKNOWN")
        .astype(str)
        .str.strip()
        .str.upper()
    )

    latest_status = str(
        latest["STATUS"]
    ).strip().upper()

    # =================================
    # 7. LATEST SENSOR READINGS
    # =================================

    st.subheader("📊 Latest Sensor Readings")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Temperature",
        f"{latest['TEMPERATURE']} °C"
    )

    c2.metric(
        "Humidity",
        f"{latest['HUMIDITY']} %"
    )

    c3.metric(
        "Vibration",
        latest["VIBRATION"]
    )

    c4.metric(
        "Sensor Status",
        latest_status
    )

    # =================================
    # 8. RISK ALERT
    # =================================

    st.subheader("🚨 Sensor Risk Monitoring")

    if latest_status == "RISK":

        st.error(
            "Risk Detected! Check Avocado Transportation Conditions."
        )

    elif latest_status == "WARNING":

        st.warning(
            "Warning! Check Sensor Conditions."
        )

    elif latest_status == "SAFE":

        st.success(
            "All Sensor Conditions are SAFE."
        )

    else:

        st.info(
            "Sensor Status is currently unavailable."
        )

    # =================================
    # 9. CONTAINER INFORMATION
    # =================================

    st.subheader("🚚 Container Information")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Container ID",
        str(container_id)
    )

    c2.metric(
        "Commodity",
        str(latest["COMMODITY"])
    )

    transport_status = get_latest_value(
        df,
        "TRANSPORT_STATUS",
        container_id
    )

    c3.metric(
        "Transport Status",
        transport_status
    )

    # =================================
    # 10. TRANSPORTATION DETAILS
    # =================================

    st.subheader("📍 Transportation Details")

    origin = get_latest_value(
        df,
        "ORIGIN",
        container_id
    )

    destination = get_latest_value(
        df,
        "DESTINATION",
        container_id
    )

    c1, c2 = st.columns(2)

    c1.info(f"📍 Origin: {origin}")

    c2.info(f"🏁 Destination: {destination}")

    # =================================
    # 11. RISK ANALYSIS
    # =================================

    st.subheader("📈 Risk Analysis")

    safe_count = (
        df["STATUS"] == "SAFE"
    ).sum()

    risk_count = (
        df["STATUS"] == "RISK"
    ).sum()

    warning_count = (
        df["STATUS"] == "WARNING"
    ).sum()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Records",
        len(df)
    )

    c2.metric(
        "SAFE Records",
        int(safe_count)
    )

    c3.metric(
        "RISK Records",
        int(risk_count)
    )

    c4.metric(
        "WARNING Records",
        int(warning_count)
    )

    # =================================
    # 12. SENSOR HISTORY
    # =================================

    st.subheader("📉 Sensor History")

    history = df.sort_values(
        "RECORDED_AT"
    ).copy()

    history = history.dropna(
        subset=["RECORDED_AT"]
    )

    sensor_columns = [
        "TEMPERATURE",
        "HUMIDITY",
        "VIBRATION"
    ]

    for column in sensor_columns:

        history[column] = pd.to_numeric(
            history[column],
            errors="coerce"
        )

    history = history.dropna(
        subset=sensor_columns,
        how="all"
    )

    if not history.empty:

        st.write("🌡️ Temperature Trend")

        st.line_chart(
            history.set_index(
                "RECORDED_AT"
            )["TEMPERATURE"]
        )

        st.write("💧 Humidity Trend")

        st.line_chart(
            history.set_index(
                "RECORDED_AT"
            )["HUMIDITY"]
        )

        st.write("📳 Vibration Trend")

        st.line_chart(
            history.set_index(
                "RECORDED_AT"
            )["VIBRATION"]
        )

    else:

        st.info("Sensor history is unavailable.")

    # =================================
    # 13. RECENT SENSOR DATA
    # =================================

    st.subheader("📋 Recent Sensor Data")

    st.dataframe(
        df.head(20),
        use_container_width=True,
        hide_index=True
    )

    # =================================
    # 14. DATA REFRESH INFORMATION
    # =================================

    st.divider()

    st.caption(
        f"Last Sensor Update: {latest['RECORDED_AT']}"
    )

    st.caption(
        "Dashboard automatically refreshes every 10 seconds."
    )

except Exception as e:

    st.error(
        "Unable to load sensor data from Snowflake."
    )

    st.caption(
        f"Error Details: {type(e).__name__}: {e}"
    )
