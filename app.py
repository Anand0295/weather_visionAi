"""Weather Vision AI - Dynamic Weather Dashboard (Open-Meteo + Nominatim)."""

from __future__ import annotations

import pandas as pd
import requests
import streamlit as st

st.set_page_config(page_title="Weather Vision AI", layout="wide")

WMO_MAP = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow fall",
    73: "Moderate snow fall",
    75: "Heavy snow fall",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
}


def get_weather(city: str) -> dict | None:
    geo_resp = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": city, "count": 1, "language": "en", "format": "json"},
        timeout=8,
    )
    if geo_resp.status_code != 200 or not geo_resp.json().get("results"):
        return None
    loc = geo_resp.json()["results"][0]
    w_resp = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": loc["latitude"],
            "longitude": loc["longitude"],
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,wind_speed_10m,weather_code",
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
            "timezone": "auto",
        },
        timeout=8,
    )
    if w_resp.status_code != 200:
        return None
    return {"location": loc, "weather": w_resp.json()}


with st.sidebar:
    st.header("Weather Vision AI")
    st.write("Live global weather forecasts powered by Open-Meteo (no API key required).")

st.title("Weather Vision AI")

with st.container(border=True):
    c1, c2 = st.columns([3, 1])
    city = c1.text_input("City Name", value="New Delhi")
    fetch_clicked = c2.button("Fetch Weather", type="primary", use_container_width=True)

if fetch_clicked or "weather_data" not in st.session_state:
    res = get_weather(city)
    if res:
        st.session_state.weather_data = res
    else:
        st.error(f"Could not find weather data for '{city}'.")

if "weather_data" in st.session_state:
    loc = st.session_state.weather_data["location"]
    w = st.session_state.weather_data["weather"]
    cur = w["current"]
    cond = WMO_MAP.get(cur["weather_code"], f"Code {cur['weather_code']}")

    st.subheader(f"{loc['name']}, {loc.get('country', '')}")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Condition", cond)
    m2.metric("Temperature", f"{cur['temperature_2m']} C", f"Feels like {cur['apparent_temperature']} C")
    m3.metric("Humidity", f"{cur['relative_humidity_2m']}%")
    m4.metric("Wind Speed", f"{cur['wind_speed_10m']} km/h")

    daily = pd.DataFrame({
        "Date": w["daily"]["time"],
        "Max Temp (C)": w["daily"]["temperature_2m_max"],
        "Min Temp (C)": w["daily"]["temperature_2m_min"],
        "Precipitation (mm)": w["daily"]["precipitation_sum"],
    })
    st.dataframe(daily, use_container_width=True, hide_index=True)
