"""AirSense — the air, everywhere.

Two things, done properly: a live globe you can click anywhere on, and a
chemistry lab that shows what the numbers are made of.

Run with:  streamlit run app.py
"""

from __future__ import annotations

import json
import math
import sys
import textwrap
import html as html_lib
from pathlib import Path

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

# Streamlit Community Cloud mounts the repository under a directory literally
# named "src" (/mount/src/airsense-ai). If the host puts that mount root on
# sys.path, `import src.aqi` can resolve to the mount root instead of the
# app's own package. Put the app directory first so ./src always wins.
APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

# Drop a previously imported "src" that points somewhere other than this
# repository (for example the /mount/src parent directory).
_loaded_src = sys.modules.get("src")
if _loaded_src is not None:
    _loaded_file = getattr(_loaded_src, "__file__", None)
    _in_app = bool(_loaded_file) and (APP_DIR / "src") in Path(_loaded_file).resolve().parents
    if not _in_app:
        for _name in [n for n in list(sys.modules) if n == "src" or n.startswith("src.")]:
            del sys.modules[_name]

try:
    from src.aqi import (
        ACTIVITIES,
        aqi_band,
        aqi_trend,
        best_windows,
        daily_heatmap,
        daily_summary,
        dominant_pollutant,
        exposure_stats,
        forecast_frame,
        format_time,
        format_window,
        is_missing,
        pollutant_contributions,
        us_aqi_from_pm25,
        who_comparisons,
    )
    from src.charts import aqi_chart, chart_legend, comparison_chart, day_outlook_html
    # Streamlit Community Cloud can keep an imported submodule in memory across
    # a hot reload. If the cached copy predates this file, re-read it from disk
    # before importing names that the new version defines.
    import importlib
    import sys

    import src.air_quality as _air_quality_module

    if not hasattr(_air_quality_module, "google_configured"):
        sys.modules.pop("src.air_quality", None)
        importlib.import_module("src.air_quality")
    from src.air_quality import fetch_air_quality, search_locations

    import src.chat as _chat_module

    if not hasattr(_chat_module, "FREE_MODEL_FALLBACKS"):
        sys.modules.pop("src.chat", None)
        importlib.import_module("src.chat")
    from src.chat import (
        FREE_MODEL_FALLBACKS,
        answer_simple_question,
        ask_local_ollama,
        list_local_models,
        list_openrouter_free_models,
        openrouter_api_key,
        stream_openrouter,
    )
    from src.compare import compare_readings, option_label, rural_options
    from src.demo import demo_payload

    import src.design as _design_module

    if ".st-key-chat_dash" not in getattr(_design_module, "SITE_CSS", ""):
        sys.modules.pop("src.design", None)
        importlib.import_module("src.design")
    from src.design import SITE_CSS
except Exception as exc:
    # Uncaught import errors are redacted on Streamlit Community Cloud. Show
    # the real cause so a deployment issue can be diagnosed from the page.
    st.error(
        "AirSense could not load its analysis modules. "
        f"{type(exc).__name__}: {exc} "
        f"(app directory: {APP_DIR})"
    )
    st.stop()

# ---------------------------------------------------------------------------
# Page
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="AirSense — the air, everywhere",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="collapsed",
)

PLACES = {
    "Bengaluru": ("India", 12.9716, 77.5946, "Asia/Kolkata"),
    "Delhi": ("India", 28.6139, 77.2090, "Asia/Kolkata"),
    "Mumbai": ("India", 19.0760, 72.8777, "Asia/Kolkata"),
    "London": ("United Kingdom", 51.5072, -0.1276, "Europe/London"),
    "New York": ("United States", 40.7128, -74.0060, "America/New_York"),
    "São Paulo": ("Brazil", -23.5505, -46.6333, "America/Sao_Paulo"),
}
COUNTRY_CODES = {
    "India": "IN",
    "United Kingdom": "GB",
    "United States": "US",
    "Brazil": "BR",
}

POLLUTANTS = [
    ("pm2_5", "PM₂.₅", "Fine particles"),
    ("pm10", "PM₁₀", "Coarse dust"),
    ("nitrogen_dioxide", "NO₂", "Traffic marker"),
    ("ozone", "O₃", "Photochemical"),
    ("sulphur_dioxide", "SO₂", "Fuel sulphur"),
    ("carbon_monoxide", "CO", "Incomplete burn"),
]
READING_KEYS = [key for key, _, _ in POLLUTANTS]
UNITS = {key: "µg/m³" for key in READING_KEYS}


def place(name: str) -> dict:
    country, lat, lon, tz = PLACES[name]
    return {
        "name": name,
        "country": country,
        "country_code": COUNTRY_CODES.get(country, ""),
        "latitude": lat,
        "longitude": lon,
        "timezone": tz,
    }


if "place" not in st.session_state:
    st.session_state.place = place("Bengaluru")
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "chat_open" not in st.session_state:
    st.session_state.chat_open = False
if "chat_pending" not in st.session_state:
    st.session_state.chat_pending = None
if "chat_model" not in st.session_state:
    st.session_state.chat_model = "rules"
if "openrouter_key" not in st.session_state:
    st.session_state.openrouter_key = ""
if "chat_error" not in st.session_state:
    st.session_state.chat_error = None
if "theme" not in st.session_state:
    st.session_state.theme = "light"

theme = st.session_state.theme
dark_mode = theme == "dark"


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------


@st.cache_data(ttl=3600, show_spinner="Loading live air…")
def load_air(
    latitude: float,
    longitude: float,
    country_code: str = "",
    timezone_name: str = "",
    include_history: bool = True,
):
    return fetch_air_quality(
        latitude,
        longitude,
        country_code=country_code,
        timezone_name=timezone_name,
        include_history=include_history,
    )


@st.cache_data(ttl=86_400, show_spinner=False)
def find_places(query: str):
    return search_locations(query)


def run_search(term: str) -> None:
    term = (term or "").strip()
    if len(term) < 2:
        return
    try:
        matches = find_places(term)
    except Exception:
        matches = []
    if not matches:
        st.session_state["search_error"] = f"Nothing found for “{term}”. Try a city name."
        return
    best = matches[0]
    st.session_state["search_error"] = None
    st.session_state["place"] = {
        "name": best.get("name") or term.title(),
        "country": best.get("country") or "",
        "country_code": best.get("country_code") or "",
        "latitude": float(best.get("latitude") or 0.0),
        "longitude": float(best.get("longitude") or 0.0),
        "timezone": best.get("timezone") or "local time",
    }
    st.rerun()


current_place = st.session_state.place
city = current_place["name"]
country = current_place["country"]
latitude = float(current_place["latitude"])
longitude = float(current_place["longitude"])
timezone_name = current_place.get("timezone") or "local time"

demo_mode = False
data_error = ""
try:
    payload = load_air(
        latitude,
        longitude,
        current_place.get("country_code", ""),
        timezone_name,
        True,
    )
except Exception as exc:  # offline or provider hiccup — keep the page usable
    payload = demo_payload(city, country)
    demo_mode = True
    data_error = f"{type(exc).__name__}: {exc}"

_hourly = payload.get("hourly")
hourly = _hourly.copy() if isinstance(_hourly, pd.DataFrame) else pd.DataFrame()
current = payload.get("current") or {}
if hourly.empty or "time" not in hourly.columns:
    st.error("No observations came back for this place. Try another search.")
    st.stop()

hourly["time"] = pd.to_datetime(hourly["time"], errors="coerce")
for key in READING_KEYS + ["us_aqi"]:
    if key in hourly.columns:
        hourly[key] = pd.to_numeric(hourly[key], errors="coerce")


def html_block(markup: str) -> None:
    """Render raw HTML without st.html's SVG sanitising."""
    st.markdown(textwrap.dedent(markup).strip(), unsafe_allow_html=True)


def number(value):
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def resolve(key: str):
    value = current.get(key)
    if not is_missing(value):
        return number(value)
    if key in hourly.columns:
        reference = pd.to_datetime(current.get("time"), errors="coerce")
        if pd.isna(reference):
            reference = hourly["time"].max()
        recent = hourly[hourly["time"] <= reference][key].dropna()
        if not recent.empty:
            return number(recent.iloc[-1])
    return None


readings = {key: resolve(key) for key in READING_KEYS}
aqi = resolve("us_aqi")
derived = False
if aqi is None and readings.get("pm2_5") is not None:
    aqi = us_aqi_from_pm25(readings["pm2_5"])
    derived = True

band = aqi_band(aqi)
updated = format_time(current.get("time") or hourly["time"].max())
provider_source = payload.get("source") or "Open-Meteo · CAMS model"
source = provider_source
if demo_mode:
    source = "Sample data · provider unreachable"
elif derived:
    provider_short = {
        "google": "Google",
        "cpcb": "CPCB",
    }.get(payload.get("provider"), "CAMS")
    source = f"Indicative US AQI · derived from PM₂.₅ · {provider_short}"

ratios = {row["key"]: row["ratio"] for row in who_comparisons(readings)}
dominant = dominant_pollutant(readings)
contributions = pollutant_contributions(readings)
contribution_by_key = {row["key"]: row for row in contributions}
leading_key = contributions[0]["key"] if contributions else None

reference_time = pd.to_datetime(current.get("time"), errors="coerce")
if pd.isna(reference_time):
    reference_time = hourly["time"].max()
reference_time = pd.to_datetime(reference_time)

future = forecast_frame(hourly, reference_time, 120)
upcoming = future[future["time"] > reference_time.floor("h")] if not future.empty else future
next24 = upcoming[upcoming["time"] < reference_time.floor("h") + pd.Timedelta(hours=24)] if not upcoming.empty else upcoming
next12 = upcoming[upcoming["time"] < reference_time.floor("h") + pd.Timedelta(hours=12)] if not upcoming.empty else upcoming
tomorrow_start = (reference_time + pd.Timedelta(days=1)).normalize()
tomorrow = future[future["time"].dt.normalize() == tomorrow_start] if not future.empty else future
past24 = hourly[
    (hourly["time"] > reference_time - pd.Timedelta(hours=24))
    & (hourly["time"] <= reference_time)
]
clean_windows = (
    best_windows(next12["time"], next12["us_aqi"], window=3, count=1, horizon=12)
    if not next12.empty
    else []
)
best_window = clean_windows[0] if clean_windows else None
peak_row = next24.loc[next24["us_aqi"].idxmax()] if not next24.empty else None
trend = aqi_trend(hourly, reference_time)


def period_change(days: int) -> float | None:
    """Percentage change between the last N days and the N before them."""
    frame = hourly.dropna(subset=["us_aqi"])
    frame = frame[frame["time"] <= reference_time]
    if frame.empty:
        return None
    recent = frame[frame["time"] > reference_time - pd.Timedelta(days=days)]["us_aqi"]
    prior = frame[
        (frame["time"] <= reference_time - pd.Timedelta(days=days))
        & (frame["time"] > reference_time - pd.Timedelta(days=days * 2))
    ]["us_aqi"]
    expected = days * 24
    if len(recent) < expected * 0.7 or len(prior) < expected * 0.7:
        return None
    if recent.empty or prior.empty or not prior.mean():
        return None
    return (recent.mean() - prior.mean()) / prior.mean() * 100.0


def aqi_label(value) -> str:
    return "—" if value is None else f"{float(value):.0f}"


def time_label(value) -> str:
    try:
        return pd.to_datetime(value).strftime("%H:%M")
    except (TypeError, ValueError):
        return "—"


# ---------------------------------------------------------------------------
# Context handed to the assistant
# ---------------------------------------------------------------------------

chat_context = {
    "location": city,
    "country": country,
    "latitude": latitude,
    "longitude": longitude,
    "timezone": timezone_name,
    "current_aqi": aqi,
    "aqi_scale": "US EPA AQI",
    "current_category": band.get("name"),
    "current_readings": readings,
    "units": "µg/m³",
    "who_ratios": ratios,
    "dominant_pollutant": dominant if isinstance(dominant, str) else (dominant or {}).get("label"),
    "updated": updated,
    "data_source": source,
    "data_provider": payload.get("provider"),
    "provider_detail": payload.get("source_detail"),
    "local_aqi": payload.get("local_aqi"),
    "is_sample_data": demo_mode,
}

chat_context.update(
    {
        "pollutant_subindices": {
            row["label"]: row["index"] for row in contributions
        },
        "forecast": {
            "next_24h_peak_aqi": None if peak_row is None else round(float(peak_row["us_aqi"])),
            "next_24h_peak_time": None if peak_row is None else str(pd.to_datetime(peak_row["time"]).strftime("%H:%M")),
            "cleanest_window_next_12h": None if best_window is None else format_window(best_window),
            "cleanest_window_aqi": None if best_window is None else round(float(best_window["mean"])),
            "tomorrow_peak_aqi": None if tomorrow.empty else round(float(tomorrow["us_aqi"].max())),
            "trend_24h": trend.get("text"),
        },
        "history": {
            "last_24h_mean": None if past24.empty else round(float(past24["us_aqi"].mean())),
            "change_24h_percent": trend.get("delta"),
            "change_7d_percent": period_change(7),
            "change_30d_percent": period_change(30),
        },
    }
)

# ---------------------------------------------------------------------------
# Style
# ---------------------------------------------------------------------------

st.html(f"<style>{SITE_CSS}</style>")
if dark_mode:
    st.html('<div class="airsense-dark" aria-hidden="true"></div>')

with st.container(key="theme_toggle"):
    if st.button(
        "☀" if dark_mode else "☾",
        key="theme_button",
        help="Switch to daylight" if dark_mode else "Switch to the dark sky",
    ):
        st.session_state.theme = "light" if dark_mode else "dark"
        st.rerun()

# ---------------------------------------------------------------------------
# Top bar
# ---------------------------------------------------------------------------

st.html(
    f"""
    <div class="topbar">
      <div class="brand">
        <svg width="26" height="26" viewBox="0 0 24 24" fill="none" aria-hidden="true">
          <path d="M12 21c0-6 0-10 0-16" stroke="#1F7A4F" stroke-width="1.4" stroke-linecap="round"/>
          <path d="M12 13c-4 0-6-2.4-6-6 4 0 6 2.4 6 6Z" fill="#1F7A4F" opacity=".18" stroke="#1F7A4F" stroke-width="1.2" stroke-linejoin="round"/>
          <path d="M12 10c0-3.6 2.2-6 6-6 0 3.6-2.2 6-6 6Z" fill="#1F7A4F" opacity=".32" stroke="#1F7A4F" stroke-width="1.2" stroke-linejoin="round"/>
        </svg>
        <span class="brand-name">Air<em>Sense</em></span>
      </div>
      <div class="topbar-meta">
        <span class="topbar-place"><b>{city}</b>, {country or "—"} · {updated}</span>
        <span class="status-pill{' demo' if demo_mode else ''}">{'Sample data' if demo_mode else 'Live'}</span>
      </div>
    </div>
    """,
)

# ---------------------------------------------------------------------------
# Hero + search
# ---------------------------------------------------------------------------

hero_left, hero_right = st.columns([1.45, .8], gap="large")
with hero_left:
    st.html(
        f"""
        <div class="hero-copy">
          <div class="eyebrow">Atmospheric intelligence · {country or "global"}</div>
          <h1>The air,<br><em>everywhere.</em></h1>
          <p class="hero-lede">
            One live map of the air you are breathing, and a small laboratory for
            what is actually in it. Tap any point on the planet to read its
            <b>AQI and pollutants</b>; ask the assistant anything in plain language.
          </p>
        </div>
        """,
    )

with hero_right:
    with st.container(key="search_box"):
        with st.form("search_form", border=False):
            st.markdown('<div class="search-label">Your observation point</div>', unsafe_allow_html=True)
            query = st.text_input(
                "Search a city",
                value="",
                placeholder="Search any city — Delhi, Lagos, Osaka…",
                label_visibility="collapsed",
                key="search_input",
            )
            submitted = st.form_submit_button("Search this place", type="primary", width="stretch")
        if submitted:
            run_search(query)
        if st.session_state.get("search_error"):
            st.caption(st.session_state["search_error"])
        picked = st.pills(
            "Quick jump",
            list(PLACES.keys()),
            key="quick_pick",
            label_visibility="collapsed",
        )
        st.markdown(
            f'<div class="search-hint">{city} · {latitude:.2f}, {longitude:.2f}<br>{timezone_name}</div>',
            unsafe_allow_html=True,
        )

if picked and picked != st.session_state.get("last_pick"):
    st.session_state["last_pick"] = picked
    st.session_state.place = place(picked)
    st.rerun()

# ---------------------------------------------------------------------------
# Current reading
# ---------------------------------------------------------------------------

bars = []
for key, label, note in POLLUTANTS:
    value = readings.get(key)
    contribution = contribution_by_key.get(key)
    index = contribution["index"] if contribution else None
    if index is None:
        color, width = "#cbd9d1", 0
        chip = "no reading"
    else:
        color = contribution["band"]["color"]
        width = min(index / 300, 1) * 100
        chip = f"sub-index {index}"
    shown = "—" if value is None else (f"{value:.0f}" if value >= 100 else f"{value:.1f}")
    ratio = ratios.get(key)
    who = "" if ratio is None else f"{ratio:.1f}× WHO"
    lead = key == leading_key
    bars.append(
        f"""
        <div class="pol{' lead' if lead else ''}" title="{note}">
          <div class="pol-top"><span class="pol-name">{label}{'<em class="pol-lead">drives today</em>' if lead else ''}</span><span class="pol-val">{shown}<span>µg/m³</span></span></div>
          <div class="pol-track"><i style="width:{width:.0f}%;background:{color}"></i></div>
          <div class="pol-sub"><span style="color:{color}">{chip}</span><span>{who}</span></div>
        </div>
        """
    )

st.html(
    f"""
    <div class="now-wrap">
      <div class="now-card" style="--band:{band.get('color', '#1f7a4f')}">
        <div class="now-aqi">
          <div class="now-kicker">Now in {city}</div>
          <div class="now-value">{'—' if aqi is None else f'{aqi:.0f}'}<small>US AQI</small></div>
          <div class="now-band"><b>{band.get('name', 'Unavailable')}</b></div>
          <div class="now-source">{source} · updated {updated}</div>
        </div>
        <div class="pol-grid">{''.join(bars)}<div class="pol-note">Pollutant sub-indices are indicative conversions; the headline AQI is the provider value or a labelled derivation.</div></div>
      </div>
    </div>
    """,
)

if demo_mode:
    st.caption(f"Live data was unavailable ({data_error.split(':')[0]}), so this page is showing a realistic sample. Search another city or refresh to retry.")
elif payload.get("provider_error"):
    reason = str(payload.get("provider_error", "")).split(":")[0]
    extra = ""
    if payload.get("cpcb_error"):
        cpcb_reason = str(payload.get("cpcb_error", "")).split(":")[0]
        extra = f" CPCB station data was also unavailable ({cpcb_reason})."
    st.caption(
        f"Google Air Quality was unavailable ({reason}), so this page is showing "
        "Open-Meteo CAMS model estimates. Check GOOGLE_AQI_API_KEY, billing and "
        f"that the Air Quality API is enabled to use Google.{extra}"
    )
elif payload.get("provider") == "cpcb":
    station = payload.get("station") or "the nearest CPCB station"
    distance = payload.get("station_distance_km")
    count = payload.get("station_count") or 1
    where = f" ({distance:.0f} km away)" if isinstance(distance, (int, float)) else ""
    if count > 1:
        lead = (
            f"Headline: distance-weighted mean of {count} CPCB stations within "
            f"25 km (nearest: {station}{where})."
        )
    else:
        lead = f"Headline: {station}{where}."
    official = payload.get("cpcb_aqi")
    official_text = (
        f" CPCB's own station AQI, distance-weighted across the same stations, is {official:.0f}."
        if isinstance(official, (int, float))
        else ""
    )
    st.caption(
        f"{lead} AirSense converts CPCB's pollutant sub-indices back to "
        f"concentrations and derives the US EPA AQI from PM₂.₅.{official_text} "
        "The two scales differ, so the numbers are not directly comparable. "
        "Hourly trend and forecast are Open-Meteo CAMS model estimates."
    )
elif payload.get("cpcb_error"):
    reason = str(payload.get("cpcb_error", "")).split(":")[0]
    st.caption(
        f"CPCB station data was unavailable ({reason}), so the headline is "
        "Open-Meteo CAMS model data."
    )

# ---------------------------------------------------------------------------
# Globe
# ---------------------------------------------------------------------------

st.html(
    """
    <div class="section">
      <div class="section-head">
        <div>
          <div class="section-kicker">Live AQI field</div>
          <h2 class="section-title">Every place is a reading.</h2>
        </div>
        <p class="section-note">Drag to turn the planet, scroll to zoom, then click or tap anywhere — ocean included — for that point’s air.</p>
      </div>
      <div class="section-body"></div>
    </div>
    """
)

globe_path = Path(__file__).parent / "globe.html"
if globe_path.exists():
    globe_state = {
        "theme": theme,
        "selected": {
            "name": city,
            "country": country,
            "latitude": latitude,
            "longitude": longitude,
            "aqi": number(aqi),
            "pm25": number(readings.get("pm2_5")),
            "category": band.get("name", "Unavailable"),
            "color": band.get("color", "#8BA295"),
            "updated": updated,
            "is_demo": demo_mode,
        }
    }
    globe_json = json.dumps(globe_state, ensure_ascii=False).replace("</", "<\\/")
    components.html(
        globe_path.read_text(encoding="utf-8")
        .replace("__AIRSENSE_THEME_CLASS__", theme)
        .replace("__AIRSENSE_GLOBE_STATE__", globe_json),
        height=640,
        scrolling=False,
    )
else:
    st.info("The globe could not be loaded.")

# ---------------------------------------------------------------------------
# Forecast
# ---------------------------------------------------------------------------

forecast_view = future.head(48)
if not forecast_view.empty:
    forecast_peak = forecast_view.loc[forecast_view["us_aqi"].idxmax()]
    chart_peak_value = aqi_label(forecast_peak["us_aqi"])
    chart_peak_time = pd.to_datetime(forecast_peak["time"]).strftime("%a %H:%M")
    forecast_spans = [(best_window["start"], best_window["end"])] if best_window else []
    forecast_svg = aqi_chart(
        forecast_view["time"],
        forecast_view["us_aqi"],
        now_index=0,
        spans=forecast_spans,
        chart_id="forecast",
        height=250,
        aria="Forecast US AQI for the next 48 hours",
    )

    outlook = []
    local_future = future[future["time"] >= reference_time.floor("h")].copy()
    if not local_future.empty:
        local_future["date"] = local_future["time"].dt.normalize()
        grouped = (
            local_future.groupby("date", as_index=False)
            .agg(mean=("us_aqi", "mean"), low=("us_aqi", "min"), high=("us_aqi", "max"))
            .head(5)
        )
        for _, day in grouped.iterrows():
            if day["date"] == reference_time.normalize():
                label = "Today"
            elif day["date"] == tomorrow_start:
                label = "Tomorrow"
            else:
                label = day["date"].strftime("%a")
            outlook.append(
                {
                    "label": label,
                    "mean": float(day["mean"]),
                    "low": float(day["low"]),
                    "high": float(day["high"]),
                    "band": aqi_band(day["mean"]),
                }
            )

    peak_value = aqi_label(peak_row["us_aqi"]) if peak_row is not None else "—"
    peak_time = time_label(peak_row["time"]) if peak_row is not None else "—"
    window_text = format_window(best_window) if best_window else "—"
    window_aqi = aqi_label(best_window["mean"] if best_window else None)
    tomorrow_peak = aqi_label(tomorrow["us_aqi"].max()) if not tomorrow.empty else "—"
    tomorrow_band = aqi_band(tomorrow["us_aqi"].max())["short"] if not tomorrow.empty else "no data"

    html_block(
        f"""
        <div class="section">
          <div class="section-head">
            <div>
              <div class="section-kicker">Forecast</div>
              <h2 class="section-title">What the next days hold.</h2>
            </div>
            <p class="section-note">Hourly model guidance for planning, not a promise. The shaded stretch is the cleanest three-hour window in the next twelve hours.</p>
          </div>
          <div class="section-body">
            <div class="panel">
              <div class="panel-head">
                <span class="panel-label">Next 48 hours · hourly US AQI</span>
                <span class="panel-badge">48h peak {chart_peak_value} · {chart_peak_time}</span>
              </div>
              {forecast_svg}
              {chart_legend()}
              <div class="stat-row">
                <div><span>Next 24h peak</span><b>{peak_value}</b><small>{peak_time} local</small></div>
                <div><span>Cleanest window</span><b>{window_text}</b><small>about AQI {window_aqi}</small></div>
                <div><span>Tomorrow</span><b>{tomorrow_peak}</b><small>{tomorrow_band}</small></div>
                <div><span>Trend</span><b>{trend.get('text', '—').replace(' vs previous 24h', '')}</b><small>against the previous day</small></div>
              </div>
            </div>
            <div class="subhead">Five-day outlook</div>
            {day_outlook_html(outlook)}
          </div>
        </div>
        """
    )
else:
    st.html(
        """
        <div class="section">
          <div class="section-head">
            <div><div class="section-kicker">Forecast</div><h2 class="section-title">What the next days hold.</h2></div>
            <p class="section-note">The forecast feed is unavailable for this place right now.</p>
          </div>
        </div>
        """
    )

# ---------------------------------------------------------------------------
# History
# ---------------------------------------------------------------------------

st.html(
    """
    <div class="section history-head">
      <div class="section-head">
        <div>
          <div class="section-kicker">History</div>
          <h2 class="section-title">How the air got here.</h2>
        </div>
        <p class="section-note">Model reanalysis for this point. Hours are local; the daily view shows the mean with its minimum–maximum range.</p>
      </div>
    </div>
    """
)

history_range = st.pills(
    "History range",
    ["24 hours", "7 days", "30 days"],
    default="7 days",
    key="history_range",
    label_visibility="collapsed",
)

history_svg = ""
history_stats: list[tuple[str, str, str]] = []
history_label = ""
history_heat = ""
history_change = None

if history_range == "24 hours":
    hist = past24.dropna(subset=["us_aqi"])
    if not hist.empty:
        history_svg = aqi_chart(
            hist["time"],
            hist["us_aqi"],
            chart_id="history24",
            height=230,
            aria="US AQI over the past 24 hours",
        )
        clean_hours = int((hist["us_aqi"] <= 50).sum())
        history_stats = [
            ("Average", f"{hist['us_aqi'].mean():.0f}", "US AQI"),
            ("Peak", f"{hist['us_aqi'].max():.0f}", time_label(hist.loc[hist['us_aqi'].idxmax(), 'time'])),
            ("Good hours", f"{clean_hours} / {len(hist)}", "at or below AQI 50"),
            ("Change", f"{history_change:+.0f}%" if (history_change := trend.get('delta')) is not None else "—", "vs previous 24h"),
        ]
    history_label = "Past 24 hours · hourly US AQI"
else:
    days = 7 if history_range == "7 days" else 30
    heat = daily_heatmap(hourly, reference_time, days)
    summary = daily_summary(hourly, reference_time, days)
    if not summary.empty:
        history_svg = aqi_chart(
            summary["date"],
            summary["mean_aqi"],
            lows=summary["min_aqi"],
            highs=summary["peak_aqi"],
            chart_id=f"history{days}",
            height=240,
            aria=f"Daily mean US AQI over the past {days} days",
        )
        change = period_change(days)
        clean_share = float((heat["us_aqi"] <= 50).mean() * 100) if not heat.empty else 0.0
        over_share = float((heat["us_aqi"] > 100).mean() * 100) if not heat.empty else 0.0
        history_stats = [
            ("Average", f"{heat['us_aqi'].mean():.0f}", "US AQI"),
            ("Peak", f"{heat['us_aqi'].max():.0f}", "worst hour"),
            ("Good hours", f"{clean_share:.0f}%", "at or below AQI 50"),
            ("Change", f"{change:+.0f}%" if change is not None else "—", f"vs previous {days} days" if change is not None else "needs a longer record"),
        ]
        if days == 7:
            lookup = {(row["date"], row["hour"]): row for _, row in heat.iterrows()}
            dates = sorted(heat["date"].unique())
            cells = []
            for date in dates:
                cells.append(f'<span class="heat-date">{pd.Timestamp(date).strftime("%a %d")}</span>')
                for hour in range(24):
                    row = lookup.get((date, hour))
                    if row is None:
                        cells.append('<span class="heat-cell empty"></span>')
                    else:
                        cells.append(
                            f'<span class="heat-cell" style="background:{row["color"]}" '
                            f'title="{pd.Timestamp(date).strftime("%a %d")} · {hour:02d}:00 · AQI {row["us_aqi"]:.0f}"></span>'
                        )
            history_heat = (
                '<div class="heat"><div class="heat-head"><span>Last 7 days · hour by hour</span>'
                '<span class="heat-axis">00h → 23h</span></div>'
                f'<div class="heat-grid">{"".join(cells)}</div></div>'
            )
    history_label = f"Past {days} days · daily mean with min–max range"

if history_svg:
    stat_html = "".join(
        f"<div><span>{label}</span><b>{value}</b><small>{note}</small></div>"
        for label, value, note in history_stats
    )
    html_block(
        f"""
        <div class="section-body history-body">
          <div class="panel">
            <div class="panel-head">
              <span class="panel-label">{history_label}</span>
              <span class="panel-badge">{source}</span>
            </div>
            {history_svg}
            {chart_legend()}
            <div class="stat-row">{stat_html}</div>
          </div>
          {history_heat}
        </div>
        """
    )
else:
    st.caption("Historical reanalysis is unavailable for this window.")

# ---------------------------------------------------------------------------
# Personal health advisory
# ---------------------------------------------------------------------------

GROUPS = {
    "General public": 1.0,
    "Children": 1.3,
    "Older adults": 1.25,
    "Asthma or heart": 1.5,
}
ACTIVITY_CHOICES = {
    "Walking": ("Light activity · walking", 1.0),
    "Cycling": ("Moderate exercise · cycling", 1.15),
    "Running": ("Vigorous exercise · running", 1.35),
}
VERDICTS = [
    ("Go ahead", "This is clean air for the activity you chose. Ordinary plans need no adjustment."),
    ("Fine for most", "Reasonable for most people. If you are unusually sensitive, keep the effort gentle and stop if your chest tightens."),
    ("Keep it gentle", "Shorten the hard parts and take breaks. Sensitive groups should keep this session easy."),
    ("Shorten it", "Cut the duration and intensity, and prefer a route away from traffic. Sensitive groups should move this indoors."),
    ("Move it indoors", "Outdoor effort is not worth it at this level. Train inside with filtered air, or postpone."),
    ("Stay in", "Treat this as an indoor day: windows closed, filtration on, outdoor time kept brief."),
]

st.html(
    """
    <div class="section">
      <div class="section-head">
        <div>
          <div class="section-kicker">Personal advisory</div>
          <h2 class="section-title">Should you go outside?</h2>
        </div>
        <p class="section-note">A dose-aware answer for your body and your plan, using the live reading and the next twelve hours of forecast.</p>
      </div>
    </div>
    """
)

health_group = st.pills(
    "Who is going outside?",
    list(GROUPS.keys()),
    default="General public",
    key="health_group",
)
health_activity = st.pills(
    "What are you doing?",
    list(ACTIVITY_CHOICES.keys()),
    default="Walking",
    key="health_activity",
)

health_group = health_group or "General public"
health_activity = health_activity or "Walking"
group_factor = GROUPS[health_group]
activity_key, activity_factor = ACTIVITY_CHOICES[health_activity]
risk_aqi = (aqi or 0) * group_factor * activity_factor
risk_band = aqi_band(risk_aqi)
verdict, verdict_body = VERDICTS[min(int(risk_band["severity"]), len(VERDICTS) - 1)]

dose = exposure_stats(readings.get("pm2_5"), 45, ACTIVITIES[activity_key]["ventilation"])
dose_ratio = dose.get("ratio") or 0.0
avoid_row = next12.loc[next12["us_aqi"].idxmax()] if not next12.empty else None
window_text = format_window(best_window) if best_window else "—"
window_aqi_text = aqi_label(best_window["mean"] if best_window else None)
avoid_text = time_label(avoid_row["time"]) if avoid_row is not None else "—"
avoid_aqi_text = aqi_label(avoid_row["us_aqi"]) if avoid_row is not None else "—"

group_note = {
    "General public": "At this level the main lever is duration: the longer and harder the session, the larger the dose.",
    "Children": "Children take in more air per kilogram of body weight, so the same hour outdoors lands as a larger dose.",
    "Older adults": "Cardiovascular strain rises with pollution exposure, so a gentler and shorter session is the safer default.",
    "Asthma or heart": risk_band["sensitive"],
}[health_group]

html_block(
    f"""
    <div class="section-body health-body">
      <div class="advisory" style="--band:{risk_band['color']}">
        <div class="advisory-top">
          <div>
            <div class="advisory-kicker">{health_group} · {health_activity.lower()}</div>
            <div class="advisory-verdict">{verdict}</div>
          </div>
          <div class="advisory-aqi"><b>{aqi_label(aqi)}</b><span>US AQI now</span></div>
        </div>
        <p class="advisory-body">{verdict_body} {group_note}</p>
        <div class="advisory-grid">
          <div><span>Best window</span><b>{window_text}</b><small>about AQI {window_aqi_text}</small></div>
          <div><span>Hardest hour</span><b>{avoid_text}</b><small>forecast AQI {avoid_aqi_text}</small></div>
          <div><span>45-minute dose</span><b>{dose_ratio:.1f}×</b><small>vs guideline-clean air</small></div>
        </div>
        <div class="advisory-foot">Estimate for {health_activity.lower()} at {ACTIVITIES[activity_key]['ventilation']:.0f} L/min ventilation. Educational guidance, not medical advice.</div>
      </div>
    </div>
    """
)

chat_context["health_advisory"] = {
    "group": health_group,
    "activity": health_activity,
    "verdict": verdict,
    "risk_weighted_aqi": round(risk_aqi),
    "best_window": window_text,
    "dose_multiple": round(dose_ratio, 2),
}

# ---------------------------------------------------------------------------
# City versus rural
# ---------------------------------------------------------------------------

# The rural side is a model grid point outside the urban core, chosen so the
# reader can see the size of the urban increment without pretending it is a
# regulatory monitor. Named references are used for the preset cities; any
# other search gets four compass points 45 km out.

st.html(
    f"""
    <div class="section">
      <div class="section-head">
        <div>
          <div class="section-kicker">City vs rural</div>
          <h2 class="section-title">How much of this is the city?</h2>
        </div>
        <p class="section-note">The same hour of model data at {city} and at a low-density reference point outside it. The gap is the urban increment — and it is not always positive.</p>
      </div>
    </div>
    """
)

rural_choices = rural_options(city, latitude, longitude)
rural_labels = [option_label(option) for option in rural_choices]
chosen_label = st.pills(
    "Rural reference",
    rural_labels,
    default=rural_labels[0],
    key=f"rural_ref_{city}_{latitude:.2f}_{longitude:.2f}",
    label_visibility="collapsed",
)
if not chosen_label:
    chosen_label = rural_labels[0]
rural_site = rural_choices[rural_labels.index(chosen_label)]

rural_payload = None
rural_error = ""
try:
    if demo_mode:
        rural_payload = demo_payload(rural_site["name"], country)
    else:
        rural_payload = load_air(
            rural_site["latitude"],
            rural_site["longitude"],
            current_place.get("country_code", ""),
            timezone_name,
            False,
        )
except Exception as exc:
    rural_error = f"{type(exc).__name__}"


def payload_reading(source: dict, key: str):
    """Read a current value from any provider-shaped payload."""
    if not source:
        return None
    current_row = source.get("current") or {}
    value = current_row.get(key)
    if not is_missing(value):
        return number(value)
    frame = source.get("hourly")
    if isinstance(frame, pd.DataFrame) and key in frame.columns:
        reference = pd.to_datetime(current_row.get("time"), errors="coerce")
        if pd.isna(reference):
            reference = frame["time"].max()
        recent = frame[frame["time"] <= reference][key].dropna()
        if not recent.empty:
            return number(recent.iloc[-1])
    return None


rural_readings = {key: payload_reading(rural_payload, key) for key in READING_KEYS}
rural_aqi = payload_reading(rural_payload, "us_aqi")
if rural_aqi is None and rural_readings.get("pm2_5") is not None:
    rural_aqi = us_aqi_from_pm25(rural_readings["pm2_5"])

comparison = compare_readings(readings, aqi, rural_readings, rural_aqi)
rural_band = aqi_band(rural_aqi)
delta = comparison["delta"]
ratio = comparison["ratio"]

if delta is None:
    delta_label, delta_text, delta_class = "No paired reading", "—", "flat"
elif abs(delta) < 3:
    delta_label, delta_text, delta_class = "Near parity", f"{delta:+.0f}", "flat"
elif delta > 0:
    delta_label, delta_text, delta_class = "Urban increment", f"+{delta:.0f}", "up"
else:
    delta_label, delta_text, delta_class = "Rural higher", f"{delta:.0f}", "down"

ratio_text = f"{ratio:.1f}× the rural value" if ratio else "ratio unavailable"

chat_context["comparison"] = {
    "city": city,
    "city_aqi": None if aqi is None else round(float(aqi)),
    "rural_name": rural_site["name"],
    "rural_distance_km": round(float(rural_site["distance"])),
    "rural_direction": rural_site["direction"],
    "rural_aqi": None if rural_aqi is None else round(float(rural_aqi)),
    "delta": None if delta is None else round(float(delta)),
    "ratio": None if ratio is None else round(float(ratio), 2),
    "top_gaps": [
        {
            "label": row["label"],
            "city": round(row["city"], 1),
            "rural": round(row["rural"], 1),
            "ratio": round(row["ratio"], 2),
        }
        for row in comparison["gaps"][:3]
    ],
    "insights": comparison["insights"],
    "is_sample_data": demo_mode,
}

if rural_payload is None:
    st.caption(
        "The rural reference could not be loaded right now"
        + (f" ({rural_error})." if rural_error else ".")
        + " The rest of the page is unaffected."
    )
else:
    city_colour = band.get("color", "#1f7a4f")
    rural_colour = rural_band.get("color", "#b07a2a")

    gap_rows = "".join(
        f'<div class="gap-row">'
        f'<span class="gap-label">{row["label"]}<small>{row["note"]}</small></span>'
        f'<span class="gap-values">{row["city"]:.1f} <i>/</i> {row["rural"]:.1f}</span>'
        f'<span class="gap-track"><i style="width:{row["bar"]:.0f}%;background:'
        f'{"var(--chart-line)" if row["ratio"] >= 1 else "var(--chart-rural)"}"></i></span>'
        f'<span class="gap-ratio">{row["ratio"]:.1f}×</span>'
        f"</div>"
        for row in comparison["gaps"]
    )
    if not gap_rows:
        gap_rows = '<div class="gap-empty">No paired pollutant values came back for this hour.</div>'

    insight_rows = "".join(f"<li>{text}</li>" for text in comparison["insights"])
    if demo_mode:
        compare_note = "Sample data — the provider is unreachable, so this is a layout preview."
    elif payload.get("provider") == "cpcb":
        compare_note = (
            "City headline uses the CPCB station network; the rural point and "
            "forecast use the CAMS model."
        )
    else:
        compare_note = "Both sides use the same provider and hour."
    chart_block = ""
    if not future.empty and isinstance(rural_payload.get("hourly"), pd.DataFrame):
        rural_hourly = rural_payload["hourly"]
        if "time" in rural_hourly.columns and "us_aqi" in rural_hourly.columns:
            city_series = future[future["time"] >= reference_time.floor("h")][["time", "us_aqi"]]
            rural_series = rural_hourly[rural_hourly["time"] >= reference_time.floor("h")][["time", "us_aqi"]]
            paired = city_series.merge(rural_series, on="time", suffixes=("_city", "_rural")).head(48)
            paired = paired.dropna(subset=["us_aqi_city", "us_aqi_rural"])
            if not paired.empty:
                chart_svg = comparison_chart(
                    paired["time"],
                    paired["us_aqi_city"],
                    paired["us_aqi_rural"],
                    height=250,
                    chart_id="compare",
                    aria=f"US AQI at {city} and {rural_site['name']} over the next 48 hours",
                )
                chart_block = f"""
                <div class="panel compare-chart">
                  <div class="panel-head">
                    <span class="panel-label">Next 48 hours · hourly US AQI</span>
                    <span class="panel-badge">model forecast</span>
                  </div>
                  <div class="compare-legend">
                    <span><i style="background:var(--chart-line)"></i>{city}</span>
                    <span><i style="background:var(--chart-rural)"></i>{rural_site["name"]}</span>
                  </div>
                  {chart_svg}
                  {chart_legend()}
                </div>
                """
                chart_block = textwrap.indent(textwrap.dedent(chart_block), "        ")

    html_block(
        f"""
        <div class="section-body compare-body">
          <div class="compare-top">
            <div class="compare-card">
              <span class="compare-tag">City · {city}</span>
              <b style="color:{city_colour}">{aqi_label(aqi)}</b>
              <small>{band.get("name", "—")}</small>
              <span class="compare-where">{latitude:.2f}, {longitude:.2f}</span>
            </div>
            <div class="compare-delta {delta_class}">
              <span>{delta_label}</span>
              <b>{delta_text}</b>
              <small>{ratio_text}</small>
            </div>
            <div class="compare-card">
              <span class="compare-tag">Rural · {rural_site["name"]}</span>
              <b style="color:{rural_colour}">{aqi_label(rural_aqi)}</b>
              <small>{rural_band.get("name", "—")}</small>
              <span class="compare-where">{rural_site["distance"]:.0f} km {rural_site["direction"]}</span>
            </div>
          </div>
          {chart_block}
          <div class="compare-bottom">
            <div class="panel compare-gaps">
              <div class="panel-head">
                <span class="panel-label">Pollutant gap · city / rural</span>
                <span class="panel-badge">µg/m³</span>
              </div>
              <div class="gap-list">{gap_rows}</div>
              <div class="panel-foot">Bars show the city-to-rural ratio; green means the city is higher, amber means the rural point is. A ratio near 1.0× is parity.</div>
            </div>
            <div class="panel compare-notes">
              <div class="panel-head">
                <span class="panel-label">What the gap says</span>
                <span class="panel-badge">reading</span>
              </div>
              <ul class="compare-insights">{insight_rows}</ul>
              <div class="panel-foot">The rural side is a model grid point outside the urban core, not a monitor. {compare_note}</div>
            </div>
          </div>
        </div>
        """
    )

# ---------------------------------------------------------------------------
# Chemistry lab
# ---------------------------------------------------------------------------

st.html(
    """
    <div class="section">
      <div class="section-head">
        <div>
          <div class="section-kicker">Chemistry lab</div>
          <h2 class="section-title">What the numbers are made of.</h2>
        </div>
        <p class="section-note">Pick a pollutant, spin its structure, and see where it comes from and what actually reduces it.</p>
      </div>
      <div class="section-body"></div>
    </div>
    """
)

lab_path = Path(__file__).parent / "chemistry_lab.html"
if lab_path.exists():
    lab_state = {"theme": theme, "readings": {key: number(readings.get(key)) for key in READING_KEYS}}
    lab_json = json.dumps(lab_state, ensure_ascii=False).replace("</", "<\\/")
    components.html(
        lab_path.read_text(encoding="utf-8")
        .replace("__AIRSENSE_THEME_CLASS__", theme)
        .replace("__AIRSENSE_CHEMISTRY_STATE__", lab_json),
        height=640,
        scrolling=False,
    )
else:
    st.info("The chemistry lab could not be loaded.")

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------

st.html(
    f"""
    <div class="site-footer">
      <div><b>AirSense</b> — live air, honestly read.<br>AQI values follow the US EPA scale; WHO 2021 guidelines are shown for comparison.</div>
      <div>Data from <b>{html_lib.escape(provider_source)}</b>.<br>Educational tool — not medical advice.</div>
    </div>
    """
)

# ---------------------------------------------------------------------------
# Floating assistant dashboard
# ---------------------------------------------------------------------------

SUGGESTIONS = [
    ("What does my AQI mean right now?", "Explain today’s reading in plain language."),
    ("When is the cleanest time to go outside?", "Find the best window in the next twelve hours."),
    ("How does this city compare with the countryside?", "Show the urban increment and the pollutant gaps."),
    ("Is it safe to run outside today?", "Check the dose and the air before a hard effort."),
]


def push_message(role: str, content: str) -> None:
    st.session_state.chat_history.append({"role": role, "content": content})
    st.session_state.chat_history = st.session_state.chat_history[-24:]


def queue_prompt(prompt: str) -> None:
    st.session_state.chat_pending = prompt


def reset_chat() -> None:
    st.session_state.chat_history = []
    st.session_state.chat_pending = None
    st.session_state.chat_error = None


def close_chat() -> None:
    st.session_state.chat_open = False
    st.session_state.chat_pending = None
    st.session_state.chat_error = None


@st.cache_data(ttl=1800, show_spinner=False)
def free_model_catalogue() -> list:
    models = list_openrouter_free_models()
    return models or FREE_MODEL_FALLBACKS


@st.cache_data(ttl=120, show_spinner=False)
def local_ollama_models() -> list:
    return list_local_models()


def model_choices(api_key: str) -> dict:
    choices = {"rules": "AirSense rules · offline, no key"}
    if api_key:
        for item in free_model_catalogue():
            choices[f"openrouter:{item['id']}"] = f"{item['name']} · free"
    choices["ollama"] = "Ollama · on this Mac"
    return choices


def answer_for(prompt: str):
    """Return (answer, already_rendered). Hosted answers stream into the page."""
    st.session_state.chat_error = None
    model = st.session_state.get("chat_model", "rules")
    history = list(st.session_state.chat_history)
    if history and history[-1].get("role") == "user" and history[-1].get("content") == prompt:
        history = history[:-1]

    if model.startswith("openrouter:"):
        model_id = model.split(":", 1)[1]
        key = openrouter_api_key(st.session_state.get("openrouter_key"))
        if not key:
            st.session_state.chat_error = "Connect a free OpenRouter key to use a hosted model."
            return answer_simple_question(prompt, chat_context), False
        try:
            stream = stream_openrouter(
                prompt,
                chat_context,
                history,
                model=model_id,
                api_key=key,
            )
            text = st.write_stream(stream)
            if text and text.strip():
                return text, True
            st.session_state.chat_error = "The free model returned an empty answer."
        except Exception as exc:
            st.session_state.chat_error = str(exc) or "The free model could not answer."
        return answer_simple_question(prompt, chat_context), False

    if model == "ollama":
        installed = local_ollama_models()
        if not installed:
            st.session_state.chat_error = "Ollama is not reachable on this machine."
            return answer_simple_question(prompt, chat_context), False
        try:
            return ask_local_ollama(prompt, chat_context, history, model=installed[0]), False
        except Exception as exc:
            st.session_state.chat_error = str(exc)
            return answer_simple_question(prompt, chat_context), False

    return answer_simple_question(prompt, chat_context), False


GLOW_BRIDGE = """
<script>
(function () {
  const parent = window.parent;
  let doc;
  try { doc = parent.document; } catch (error) { return; }
  const root = doc.documentElement;
  const opened = __OPEN__;
  root.classList.toggle('airsense-chat-open', opened);
  const reduce = parent.matchMedia && parent.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const state = parent.__airsenseGlow || (parent.__airsenseGlow = {
    x: parent.innerWidth * 0.5,
    y: parent.innerHeight * 0.32,
    tx: parent.innerWidth * 0.5,
    ty: parent.innerHeight * 0.32,
    raf: 0,
    handler: null
  });
  const apply = function () {
    root.style.setProperty('--glow-x', state.x.toFixed(1) + 'px');
    root.style.setProperty('--glow-y', state.y.toFixed(1) + 'px');
  };
  if (state.raf) parent.cancelAnimationFrame(state.raf);
  if (state.handler) parent.removeEventListener('pointermove', state.handler);
  state.handler = function (event) {
    state.tx = event.clientX;
    state.ty = event.clientY;
    if (reduce) {
      state.x = state.tx;
      state.y = state.ty;
      apply();
    }
  };
  parent.addEventListener('pointermove', state.handler, { passive: true });
  const frame = function () {
    if (reduce) {
      state.x = state.tx;
      state.y = state.ty;
    } else {
      state.x += (state.tx - state.x) * 0.11;
      state.y += (state.ty - state.y) * 0.11;
    }
    apply();
    state.raf = parent.requestAnimationFrame(frame);
  };
  apply();
  state.raf = parent.requestAnimationFrame(frame);
  const scrollThread = function () {
    if (!opened) return;
    const thread = doc.querySelector('.st-key-chat_thread');
    if (!thread) return;
    thread.scrollTop = thread.scrollHeight;
    const blocks = thread.querySelectorAll('[data-testid="stVerticalBlock"]');
    if (blocks.length) {
      const last = blocks[blocks.length - 1];
      last.scrollTop = last.scrollHeight;
    }
  };
  setTimeout(scrollThread, 90);
  setTimeout(scrollThread, 380);
  setTimeout(scrollThread, 1000);
  const watchThread = function () {
    if (!opened) return;
    const thread = doc.querySelector('.st-key-chat_thread');
    if (!thread) return;
    const observer = new parent.MutationObserver(function () { scrollThread(); });
    observer.observe(thread, { childList: true, subtree: true, characterData: true });
    setTimeout(function () { observer.disconnect(); }, 15000);
  };
  setTimeout(watchThread, 250);
  /* __COUNT__ */
})();
</script>
"""


if not st.session_state.chat_open:
    with st.container(key="chat_fab"):
        if st.button("💬", key="chat_toggle", help="Open the AirSense assistant"):
            st.session_state.chat_open = True
            st.session_state.chat_error = None

api_key = openrouter_api_key(st.session_state.get("openrouter_key"))
choices = model_choices(api_key) if st.session_state.chat_open else {}
if st.session_state.chat_open:
    if st.session_state.get("chat_model") not in choices:
        st.session_state.chat_model = "rules"

    prompt = st.session_state.get("chat_pending")
    if prompt:
        st.session_state.chat_pending = None
        push_message("user", prompt)

    with st.container(key="chat_dash"):
        with st.container(key="chat_shell"):
            with st.container(key="chat_close"):
                if st.button("✕", key="chat_close_btn", help="Close the assistant"):
                    close_chat()
                    st.rerun()

            safe_city = html_lib.escape(str(city))
            safe_country = html_lib.escape(str(country))
            safe_category = html_lib.escape(str(band.get("name", "no reading")))
            st.markdown(
                '<div class="chat-dash-head">'
                '<div class="chat-dash-brand">'
                '<div class="chat-dash-mark">🌿</div>'
                '<div>'
                '<div class="chat-dash-title">Ask Air<span>Sense</span></div>'
                f'<div class="chat-dash-sub">Live air, honestly answered · {safe_city}, {safe_country}</div>'
                '</div>'
                '</div>'
                f'<div class="chat-dash-live"><i></i>US AQI {aqi_label(aqi)} · {safe_category}</div>'
                '</div>',
                unsafe_allow_html=True,
            )

            with st.container(key="chat_controls"):
                model_col, action_col = st.columns([5, 1.15], vertical_alignment="bottom")
                with model_col:
                    selected_model = st.selectbox(
                        "Model",
                        list(choices.keys()),
                        format_func=lambda key: choices[key],
                        key="chat_model",
                    )
                with action_col:
                    st.button(
                        "New chat",
                        key="chat_new",
                        on_click=reset_chat,
                        use_container_width=True,
                    )

            with st.expander(
                "Use a free hosted model",
                expanded=False,
            ):
                st.markdown(
                    "Free models from **OpenRouter** need a key, but the key is free and this "
                    "session keeps it in memory only — it is never written to the repository. "
                    "Without a key, AirSense answers from its offline air-quality knowledge base."
                )
                if api_key:
                    st.caption(
                        "A key is connected. Pick any free model in the menu above."
                        if not st.session_state.get("openrouter_key")
                        else "Your free OpenRouter key is connected for this browser session."
                    )
                with st.form("openrouter_key_form", clear_on_submit=True, border=False):
                    key_input = st.text_input(
                        "OpenRouter API key",
                        type="password",
                        placeholder="sk-or-v1-…",
                        label_visibility="collapsed",
                    )
                    connected = st.form_submit_button("Connect free model", type="primary")
                link_col, note_col = st.columns([1, 2.2], vertical_alignment="center")
                with link_col:
                    st.link_button("Get a free key ↗", "https://openrouter.ai/keys", use_container_width=True)
                with note_col:
                    st.caption("Free models may be rate-limited at busy times. Offline rules always work.")
                if connected and key_input.strip():
                    st.session_state.openrouter_key = key_input.strip()
                    st.rerun()
                if st.session_state.get("openrouter_key"):
                    if st.button("Disconnect this key", key="disconnect_key"):
                        st.session_state.openrouter_key = ""
                        st.session_state.chat_model = "rules"
                        st.rerun()

            with st.container(key="chat_thread", border=False):
                if not st.session_state.chat_history:
                    st.markdown(
                        '<div class="chat-empty">'
                        f'<div class="chat-empty-kicker">Ground truth · {safe_city}</div>'
                        '<h2>Ask the air.</h2>'
                        '<p>Today’s reading, the next 48 hours, the pollutants behind the number, '
                        'and how the city compares with the countryside — answered from the live '
                        'context on this page.</p>'
                        '<div class="chat-empty-sig">Pick a question, or type your own below</div>'
                        '</div>',
                        unsafe_allow_html=True,
                    )
                    suggestion_cols = st.columns(2)
                    for index, (label, _hint) in enumerate(SUGGESTIONS):
                        with suggestion_cols[index % 2]:
                            st.button(
                                label,
                                key=f"chat_suggestion_{index}",
                                on_click=queue_prompt,
                                args=(label,),
                                use_container_width=True,
                            )

                for message in st.session_state.chat_history:
                    avatar = "🌿" if message["role"] == "assistant" else "🧑"
                    with st.chat_message(message["role"], avatar=avatar):
                        st.markdown(message["content"])

                if prompt:
                    with st.chat_message("assistant", avatar="🌿"):
                        answer, rendered = answer_for(prompt)
                        if not rendered:
                            st.markdown(answer)
                        if st.session_state.chat_error:
                            st.caption(
                                f"{st.session_state.chat_error} Answered from the offline knowledge base."
                            )
                    push_message("assistant", answer)

            with st.container(key="chat_composer"):
                with st.form("chat_form", clear_on_submit=True, border=False):
                    text_col, send_col = st.columns([7, 1], vertical_alignment="center")
                    with text_col:
                        typed = st.text_input(
                            "Message",
                            placeholder="Ask about the air…",
                            label_visibility="collapsed",
                            key="chat_text",
                        )
                    with send_col:
                        sent = st.form_submit_button("↑", type="primary")
                if sent and typed.strip():
                    st.session_state.chat_pending = typed.strip()
                    st.rerun()

            active_label = choices.get(st.session_state.get("chat_model"), "AirSense rules")
            st.markdown(
                '<div class="chat-dash-foot">'
                f'<span>Grounded in <b>{html_lib.escape(provider_source)}</b> · {safe_city}</span>'
                f'<span>{html_lib.escape(active_label)} · educational, not medical advice</span>'
                '</div>',
                unsafe_allow_html=True,
            )

with st.container(key="glow_bridge"):
    components.html(
        GLOW_BRIDGE.replace("__OPEN__", "true" if st.session_state.chat_open else "false").replace(
            "__COUNT__", f"messages: {len(st.session_state.chat_history)}"
        ),
        height=0,
        scrolling=False,
    )
