"""Weather Vision AI - Dynamic Weather-Reactive Theme & 7-Day Forecast."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import requests
import streamlit as st

st.set_page_config(page_title="Weather Vision AI", layout="wide")

WMO_MAP = {
    0: ("Clear sky", "sunny"),
    1: ("Mainly clear", "sunny"),
    2: ("Partly cloudy", "cloudy"),
    3: ("Overcast", "cloudy"),
    45: ("Fog", "fog"),
    48: ("Depositing rime fog", "fog"),
    51: ("Light drizzle", "rain"),
    53: ("Moderate drizzle", "rain"),
    55: ("Dense drizzle", "rain"),
    61: ("Slight rain", "rain"),
    63: ("Moderate rain", "rain"),
    65: ("Heavy rain", "rain"),
    71: ("Slight snow fall", "snow"),
    73: ("Moderate snow fall", "snow"),
    75: ("Heavy snow fall", "snow"),
    80: ("Slight rain showers", "rain"),
    81: ("Moderate rain showers", "rain"),
    82: ("Violent rain showers", "rain"),
    95: ("Thunderstorm", "storm"),
}

THEMES = {
    "sunny": ("#1E293B", "#F59E0B"),
    "cloudy": ("#1E293B", "#94A3B8"),
    "fog": ("#1F2937", "#CBD5E1"),
    "rain": ("#0F172A", "#38BDF8"),
    "snow": ("#1E293B", "#E0F2FE"),
    "storm": ("#090D16", "#A855F7"),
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
    st.write("Live global weather forecasts with weather-reactive UI accents (powered by Open-Meteo).")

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
    cond, theme_key = WMO_MAP.get(cur["weather_code"], (f"Code {cur['weather_code']}", "cloudy"))
    bg, accent = THEMES[theme_key]

    st.markdown(
        f"<div style='background:{bg};border-left:5px solid {accent};padding:14px 18px;border-radius:8px;margin-bottom:14px;'>"
        f"<b style='font-size:1.2rem;color:#F8FAFC'>{loc['name']}, {loc.get('country', '')}</b>"
        f"<div style='color:{accent};font-size:0.95rem'>Condition: {cond}</div></div>",
        unsafe_allow_html=True,
    )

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
    fig = px.line(daily, x="Date", y=["Max Temp (C)", "Min Temp (C)"], markers=True)
    fig.update_layout(height=300, margin=dict(l=0, r=0, t=10, b=0))
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(daily, use_container_width=True, hide_index=True)
