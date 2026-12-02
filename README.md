# Welcome to your new dbt project!

### Using the starter project

Try running the following commands:
- dbt run
- dbt test

### Resources

- Check out [the dbt documentation](https://docs.getdbt.com/docs/introduction)
- Read the [dbt Discourse](https://discourse.getdbt.com/)
- Join the [dbt Community](https://community.getdbt.com/)

### Getting started

1. Install dbt.
2. Set up your profile.
3. Run your models using `dbt run`.
4. Test your models using `dbt test`.


# 🥑 AtmoSync – Micro-Climate Arbitrage Analytics

## Project Overview
AtmoSync is a micro-climate monitoring and analytics project designed to monitor avocado transportation conditions and analyze market price variations across different cities.

## Problem Statement
Environmental conditions such as temperature, humidity, and vibration can affect avocado quality during transportation. AtmoSync monitors these conditions and combines sensor data with market pricing information for analytics.

## Technologies Used
- Python
- Apache Kafka
- Snowflake
- SQL
- dbt
- Power BI
- Git & GitHub

## System Architecture
Python Sensor Simulator → Apache Kafka → Kafka Consumer → Snowflake → dbt → Power BI

## Key Features
- Simulated IoT sensor data generation.
- Real-time data streaming using Kafka.
- Sensor data storage in Snowflake.
- Data transformation using dbt.
- Avocado pricing data integration.
- Data quality testing.
- Interactive Power BI dashboard.

## Power BI Dashboard
- Average Avocado Price by Market
- Avocado Price Trend by Date
- Market-wise Price Comparison
- Average Price KPI
- Maximum Price KPI
- Total Containers KPI

## Data Quality Testing
- Staging Model: 6 tests passed.
- Intermediate Model: 3 tests passed.
- Total: 9 tests passed.

## Pricing Data Note
Pricing values are simulated sample data for project demonstration and are not verified live market prices.

## Future Enhancements
- Real IoT sensor integration.
- Live market price API integration.
- Predictive analytics for transportation risk.
- Advanced dashboard features.

## Week 3 — Marts, spoilage arbitrage, and the decision board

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

## Project Status
Week 3 Development Completed.

## Team
Developed as a team project.