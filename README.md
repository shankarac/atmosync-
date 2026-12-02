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

## Project Status
Week 2 Development Completed.

## Team
Developed as a team project.