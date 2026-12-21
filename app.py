"""Weather Vision AI - Glassmorphism Weather UI with Photorealistic Sky Backgrounds."""

from __future__ import annotations

import base64
from pathlib import Path

import pandas as pd
import plotly.express as px
import requests
import streamlit as st

st.set_page_config(page_title="Weather Vision AI", layout="wide")

ASSETS_DIR = Path(__file__).resolve().parent / "assets"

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


@st.cache_data
def load_bg_base64(theme_key: str) -> str:
    img_path = ASSETS_DIR / f"{theme_key}.jpg"
    if not img_path.exists():
        img_path = ASSETS_DIR / "cloudy.jpg"
    return base64.b64encode(img_path.read_bytes()).decode("ascii")


def apply_glass_theme(theme_key: str) -> None:
    b64 = load_bg_base64(theme_key)
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-image: linear-gradient(rgba(10, 15, 28, 0.32), rgba(10, 15, 28, 0.58)),
                              url("data:image/jpeg;base64,{b64}");
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
            color: #F8FAFC;
        }}
        [data-testid="stSidebar"] {{
            background: rgba(10, 15, 28, 0.65) !important;
            backdrop-filter: blur(18px);
            border-right: 1px solid rgba(255, 255, 255, 0.14);
        }}
        [data-testid="stVerticalBlockBorderWrapper"] {{
            background: rgba(15, 23, 42, 0.42) !important;
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            border: 1px solid rgba(255, 255, 255, 0.22) !important;
            border-radius: 18px !important;
            box-shadow: 0 12px 36px rgba(0, 0, 0, 0.28);
        }}
        .hero-card {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 8px 6px;
        }}
        .hero-city {{
            font-size: 1.85rem;
            font-weight: 700;
            color: #FFFFFF;
            letter-spacing: -0.01em;
        }}
        .hero-cond {{
            font-size: 1.05rem;
            color: rgba(241, 245, 249, 0.88);
            margin-top: 2px;
        }}
        .hero-temp {{
            font-size: 4.4rem;
            font-weight: 300;
            color: #FFFFFF;
            line-height: 1;
        }}
        .pill-box {{
            background: rgba(255, 255, 255, 0.10);
            border: 1px solid rgba(255, 255, 255, 0.18);
            border-radius: 14px;
            padding: 12px 14px;
            text-align: center;
        }}
        .pill-label {{
            font-size: 0.76rem;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: rgba(226, 232, 240, 0.78);
        }}
        .pill-val {{
            font-size: 1.35rem;
            font-weight: 600;
            color: #FFFFFF;
            margin-top: 4px;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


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
    st.write("Photorealistic weather-reactive glassmorphism dashboard powered by Open-Meteo.")
    preview_override = st.selectbox(
        "Background Mode",
        ["Live Weather (Auto)", "sunny", "cloudy", "rain", "snow", "storm", "fog"],
    )

with st.container(border=True):
    c1, c2 = st.columns([4, 1])
    city = c1.text_input("Search City", value="New Delhi", label_visibility="collapsed", placeholder="Enter city name (e.g., New Delhi, London, Tokyo)")
    fetch_clicked = c2.button("Search", type="primary", use_container_width=True)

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

    apply_glass_theme(active_theme)

    with st.container(border=True):
        st.markdown(
            f"""
            <div class="hero-card">
                <div>
                    <div class="hero-city">{loc['name']}, {loc.get('country', '')}</div>
                    <div class="hero-cond">{cond} &nbsp;|&nbsp; Scene: {active_theme.title()}</div>
                </div>
                <div class="hero-temp">{round(cur['temperature_2m'])}&deg;C</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        p1, p2, p3, p4 = st.columns(4)
        p1.markdown(f"<div class='pill-box'><div class='pill-label'>Feels Like</div><div class='pill-val'>{cur['apparent_temperature']} C</div></div>", unsafe_allow_html=True)
        p2.markdown(f"<div class='pill-box'><div class='pill-label'>Humidity</div><div class='pill-val'>{cur['relative_humidity_2m']}%</div></div>", unsafe_allow_html=True)
        p3.markdown(f"<div class='pill-box'><div class='pill-label'>Wind Speed</div><div class='pill-val'>{cur['wind_speed_10m']} km/h</div></div>", unsafe_allow_html=True)
        p4.markdown(f"<div class='pill-box'><div class='pill-label'>Today High / Low</div><div class='pill-val'>{round(w['daily']['temperature_2m_max'][0])} / {round(w['daily']['temperature_2m_min'][0])} C</div></div>", unsafe_allow_html=True)

    daily = pd.DataFrame({
        "Date": w["daily"]["time"],
        "Max Temp (C)": w["daily"]["temperature_2m_max"],
        "Min Temp (C)": w["daily"]["temperature_2m_min"],
        "Precipitation (mm)": w["daily"]["precipitation_sum"],
    })
    with st.container(border=True):
        st.subheader("7-Day Temperature Outlook")
        fig = px.line(daily, x="Date", y=["Max Temp (C)", "Min Temp (C)"], markers=True, color_discrete_sequence=["#FBBF24", "#38BDF8"])
        fig.update_layout(
            height=290,
            margin=dict(l=0, r=0, t=10, b=0),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#F8FAFC"),
            xaxis=dict(showgrid=False),
            yaxis=dict(gridcolor="rgba(255,255,255,0.12)"),
        )
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(daily, use_container_width=True, hide_index=True)
