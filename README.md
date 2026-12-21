# Weather Vision AI - Dynamic Glassmorphism Forecast Dashboard

## About Project

Weather Vision AI connects to the live **Open-Meteo** geocoding and forecast APIs (requiring no API key) to retrieve real-time meteorological conditions and 7-day temperature/precipitation outlooks for any city worldwide.

The Streamlit interface dynamically adapts its full-viewport photorealistic sky background (`sunny`, `cloudy`, `rain`, `snow`, `storm`, `fog`) to match the live WMO weather code, paired with frosted-glass metric cards and interactive Plotly visualizations.

## Key Features

- **temperature_2m:** Current ambient air temperature in degrees Celsius.
- **apparent_temperature:** Feels-like temperature accounting for wind and humidity.
- **relative_humidity_2m:** Current relative humidity percentage.
- **wind_speed_10m:** Wind speed measured at 10 meters above ground (km/h).
- **weather_code:** Standardized WMO meteorological condition code driving the dynamic background scene.

## Potential Applications

- Real-time global city weather monitoring with zero external API key configuration.
- 7-day temperature min/max trend analysis and precipitation planning.
- Dynamic UI theming driven by live environmental telemetry.

## Learning Objectives

- Integrate RESTful geocoding and meteorological forecast APIs in Python.
- Design responsive glassmorphism UI components with dynamic asset switching in Streamlit.
- Visualize multi-day temperature series cleanly using Plotly.

## Project Characteristics

- **Data Source:** Live Open-Meteo Geocoding & Forecast REST API
- **Forecast Horizon:** 7-day daily max/min temperature and precipitation
- **Format:** JSON API responses rendered as interactive DataFrames and Plotly charts
- **Domain:** Meteorology, Real-Time Dashboards, and Data Visualization

This project is structured for reproducible exploration and clean deployment on Streamlit Community Cloud.

## Live App

[https://anand0295-weather-visionai-app-hlyvg4.streamlit.app/](https://anand0295-weather-visionai-app-hlyvg4.streamlit.app/)
