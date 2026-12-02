# 🥑 AtmoSync – Micro-Climate Arbitrage Analytics

## 1. Project Overview

AtmoSync is a real-time micro-climate monitoring and analytics project designed to monitor environmental conditions during avocado transportation.

The project collects temperature, humidity, and vibration data, processes it through a streaming pipeline, stores it in Snowflake, and provides analytical insights using Power BI.

## 2. Problem Statement

Environmental changes during the transportation of perishable commodities like avocados can affect product quality.

AtmoSync combines transportation sensor data with avocado market pricing data to support better monitoring and market analysis.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Sensor data simulation |
| Apache Kafka | Real-time data streaming |
| Snowflake | Cloud data storage |
| dbt | Data transformation and testing |
| SQL | Data querying |
| Power BI | Dashboard and visualization |
| Git & GitHub | Version control |

## 4. System Architecture

```text
Python Sensor Simulator
        ↓
Apache Kafka
        ↓
Kafka Consumer
        ↓
Snowflake Database
        ↓
dbt Transformations
        ↓
Staging Model
        ↓
Intermediate Model
        ↓
Power BI Dashboard
```

## 5. Key Features

- Simulates avocado transportation sensor readings.
- Monitors temperature, humidity, and vibration.
- Streams sensor data using Apache Kafka.
- Stores IoT data in Snowflake.
- Transforms data using dbt.
- Integrates sample avocado market pricing data.
- Performs data quality testing.
- Visualizes analytics through Power BI.

## 6. Data Pipeline

1. Python generates simulated sensor data.
2. Kafka streams the generated messages.
3. Kafka Consumer receives the messages.
4. Snowflake stores the sensor records.
5. dbt creates staging and intermediate models.
6. Pricing data is loaded using a CSV seed.
7. Power BI displays the analytical results.

## 7. Data Quality Testing

dbt tests implemented:

- Not-null validation for important sensor columns.
- Container ID validation.
- Temperature, humidity and vibration validation.
- Price per kg validation.

**Test Results: 9/9 PASS**

## 8. Power BI Dashboard

Dashboard visuals include:

- Average Avocado Price by Market
- Avocado Price Trend by Date
- Market-wise Price Comparison
- Average Avocado Price KPI
- Maximum Avocado Price KPI
- Total Containers KPI

## 9. Pricing Data

The current pricing dataset uses simulated sample values for demonstration. These values do not represent verified live market prices.

## 10. Future Enhancements

- Integrate real IoT sensors.
- Connect live market pricing APIs.
- Add automated anomaly detection.
- Develop predictive analytics.
- Implement real-time alerts.

## 11. Project Status

**Week 2 Development Completed**

Core Kafka-to-Snowflake ingestion, dbt transformations, pricing integration, data quality testing, and Power BI dashboard have been implemented.

## 12. Team

Developed as a team project.
