"""Weather Vision AI - Dynamic Animated Weather Background & 7-Day Forecast."""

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
    96: ("Thunderstorm with hail", "storm"),
    99: ("Severe thunderstorm", "storm"),
}


def weather_background_css(theme_key: str) -> str:
    gradients = {
        "sunny": "linear-gradient(160deg, #0ea5e9 0%, #38bdf8 45%, #f59e0b 100%)",
        "cloudy": "linear-gradient(160deg, #334155 0%, #475569 55%, #1e293b 100%)",
        "fog": "linear-gradient(160deg, #475569 0%, #64748b 50%, #334155 100%)",
        "rain": "linear-gradient(160deg, #0f172a 0%, #1e3a5f 55%, #0284c7 100%)",
        "snow": "linear-gradient(160deg, #1e293b 0%, #475569 50%, #94a3b8 100%)",
        "storm": "linear-gradient(160deg, #030712 0%, #1e1b4b 55%, #312e81 100%)",
    }
    bg = gradients.get(theme_key, gradients["cloudy"])

    effects = {
        "sunny": """
        .wx-overlay::before {
            content: ""; position: fixed; top: -120px; right: -120px; width: 420px; height: 420px;
            border-radius: 50%; background: radial-gradient(circle, rgba(253,224,71,0.55) 0%, rgba(253,224,71,0) 70%);
            animation: pulseSun 6s ease-in-out infinite; pointer-events: none; z-index: 0;
        }
        @keyframes pulseSun { 0%, 100% { transform: scale(1); opacity: 0.75; } 50% { transform: scale(1.18); opacity: 1; } }
        """,
        "rain": """
        .wx-overlay {
            position: fixed; inset: 0; pointer-events: none; z-index: 0;
            background-image: repeating-linear-gradient(105deg, rgba(186,230,253,0.16) 0px, rgba(186,230,253,0.16) 2px, transparent 2px, transparent 24px);
            background-size: 200% 200%; animation: rainFall 0.7s linear infinite;
        }
        @keyframes rainFall { from { background-position: 0 0; } to { background-position: -30px 60px; } }
        """,
        "snow": """
        .wx-overlay {
            position: fixed; inset: 0; pointer-events: none; z-index: 0;
            background-image: radial-gradient(rgba(255,255,255,0.55) 2px, transparent 3px), radial-gradient(rgba(255,255,255,0.35) 1.5px, transparent 2.5px);
            background-size: 60px 60px, 40px 40px; animation: snowDrift 5s linear infinite;
        }
        @keyframes snowDrift { from { background-position: 0 0, 10px 0; } to { background-position: 40px 120px, -20px 120px; } }
        """,
        "storm": """
        .wx-overlay {
            position: fixed; inset: 0; pointer-events: none; z-index: 0;
            background-image: repeating-linear-gradient(108deg, rgba(199,210,254,0.14) 0px, rgba(199,210,254,0.14) 2px, transparent 2px, transparent 22px);
            animation: stormFlash 4.5s infinite;
        }
        @keyframes stormFlash { 0%, 92%, 96%, 100% { opacity: 0.35; } 94% { opacity: 0.95; background-color: rgba(255,255,255,0.18); } }
        """,
        "cloudy": """
        .wx-overlay {
            position: fixed; inset: 0; pointer-events: none; z-index: 0;
            background: radial-gradient(ellipse at 20% 20%, rgba(255,255,255,0.12), transparent 55%),
                        radial-gradient(ellipse at 80% 30%, rgba(255,255,255,0.10), transparent 50%);
            animation: cloudDrift 12s ease-in-out infinite alternate;
        }
        @keyframes cloudDrift { from { transform: translateX(-20px); } to { transform: translateX(20px); } }
        """,
        "fog": """
        .wx-overlay {
            position: fixed; inset: 0; pointer-events: none; z-index: 0;
            background: linear-gradient(180deg, rgba(226,232,240,0.22) 0%, rgba(148,163,184,0.12) 100%);
            animation: fogWave 8s ease-in-out infinite alternate;
        }
        @keyframes fogWave { from { opacity: 0.55; } to { opacity: 0.9; } }
        """,
    }

    return f"""
    <style>
    .stApp {{
        background: {bg} !important;
        color: #F8FAFC !important;
    }}
    [data-testid="stVerticalBlockBorderWrapper"] {{
        background: rgba(15, 23, 42, 0.62) !important;
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.18) !important;
        border-radius: 14px !important;
    }}
    {effects.get(theme_key, "")}
    </style>
    <div class="wx-overlay"></div>
    """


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
    st.write("Full-screen dynamic weather background adapting to live WMO conditions via Open-Meteo.")
    preview_override = st.selectbox(
        "Background Mode",
        ["Live Weather (Auto)", "sunny", "cloudy", "rain", "snow", "storm", "fog"],
    )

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
    cond, detected_theme = WMO_MAP.get(cur["weather_code"], (f"Code {cur['weather_code']}", "cloudy"))
    active_theme = detected_theme if preview_override == "Live Weather (Auto)" else preview_override

    st.markdown(weather_background_css(active_theme), unsafe_allow_html=True)

    with st.container(border=True):
        st.subheader(f"{loc['name']}, {loc.get('country', '')} - {cond}")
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
    with st.container(border=True):
        fig = px.line(daily, x="Date", y=["Max Temp (C)", "Min Temp (C)"], markers=True)
        fig.update_layout(height=300, margin=dict(l=0, r=0, t=10, b=0), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#F8FAFC"))
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(daily, use_container_width=True, hide_index=True)
