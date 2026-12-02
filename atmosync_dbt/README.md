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

## 11. Week 3 — Marts, spoilage arbitrage, and the decision board

Week 3 turned the cleaned sensor stream into the tables the business reads. dbt builds a container-status mart, one latest row per container, and an incremental route-history mart, one row per reading. The route history only merges readings at or after the latest timestamp, so the hourly load does not rebuild the whole table.

The spoilage-arbitrage models were finished on top of those marts.

- A container starts with 36 saleable hours. Time inside the safe band burns one hour of shelf per hour on the road. Heat, a humidity spike, and hard vibration burn it faster.
- Road distance comes from the market-distance seed, in both directions, plus a zero-kilometre row for staying put.
- A market is reachable only when a truck at 45 km/h arrives before the shelf runs out.
- Margin is the candidate price minus the origin price, minus freight of 0.02 INR per kg per km.
- The recommendation is the reachable market with the best margin. A safe or warning container stays on MONITOR. An at-risk container is KEEP when the booked market is already the best price, and REROUTE otherwise.

The safe band is 4–7°C, 85–95% humidity, and vibration at or under 4. Humidity above 95% and at or under 98% is a warning: the shelf clock speeds up, but the load is not rerouted. Temperature outside 4–7°C, humidity under 85% or above 98%, and vibration above 4 are an immediate risk.

Checked against the three fleet scenarios:

| Container | Scenario | Result |
|---|---|---|
| AV0001 | Humidity 97.4%. Mumbai is still reachable. | WARNING. Stay on the booked market. |
| AV0002 | 7.6°C. Delhi is 34.9 hours away and 33.5 hours of shelf remain. | RISK. Reroute to Bangalore. Gain 40.0 INR/kg. |
| AV0003 | Humidity 98.2%. Chennai is reachable but loses money. | RISK. Reroute to Bangalore. Gain 41.9 INR/kg. |

Superset reads these marts. The operations dashboard shows container status, route history, and prices. The spoilage-arbitrage dashboard shows booked containers, at-risk containers, reroutes, and margin recovered (81.9 INR/kg if both reroutes are taken), then the opportunity table. Both dashboards are public. No login was created.

## 12. Project Status

**Week 3 Development Completed**

Container status, incremental route history, and the spoilage-arbitrage decision are built and tested. Superset shows the operations board and the reroute board.

## 13. Team

Developed as a team project.
