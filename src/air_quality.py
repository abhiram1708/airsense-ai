"""Air-quality data access for AirSense.

Primary provider: the Google Air Quality API. It supplies Google's
hyperlocal model estimates, a US EPA index, pollutant concentrations and an
hourly forecast/history. Google is not a physical monitoring station, so the
interface labels it as a model estimate rather than a sensor reading.

Fallback provider: Open-Meteo's CAMS-based air-quality API. It is used when no
Google key is configured or when Google is unreachable, and the UI labels that
fallback explicitly.
"""

from __future__ import annotations

import os
import re

import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()

AIR_QUALITY_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
GOOGLE_AIR_QUALITY_URL = "https://airquality.googleapis.com/v1"


def _setting(name: str) -> str:
    """Read a secret from Streamlit secrets first, then the environment."""
    try:
        import streamlit as st

        value = st.secrets.get(name)
        if value:
            return str(value).strip()
    except Exception:
        pass
    return (os.getenv(name) or "").strip()


def google_api_key() -> str:
    """Return the configured Google Air Quality API key, if any."""
    for name in (
        "GOOGLE_AQI_API_KEY",
        "GOOGLE_AIR_QUALITY_API_KEY",
        "GOOGLE_MAPS_API_KEY",
        "GOOGLE_API_KEY",
    ):
        value = _setting(name)
        if value:
            return value
    return ""


def google_configured() -> bool:
    return bool(google_api_key())


def search_locations(name: str, count: int = 8) -> list[dict]:
    """Resolve a place name to candidate locations and coordinates."""
    query = (name or "").strip()
    if len(query) < 2:
        raise ValueError("Enter at least two characters to search for a location.")
    response = requests.get(
        GEOCODING_URL,
        params={"name": query, "count": count, "language": "en", "format": "json"},
        timeout=(4, 8),
    )
    response.raise_for_status()
    payload = response.json()
    results = payload.get("results") or []
    if not results:
        raise ValueError(f"No matching locations found for '{query}'. Try adding the state or country.")
    return results


POLLUTANT_COLUMNS = [
    "pm2_5",
    "pm10",
    "nitrogen_dioxide",
    "sulphur_dioxide",
    "ozone",
    "carbon_monoxide",
]

# Google pollutant codes → AirSense column names.
GOOGLE_POLLUTANT_MAP = {
    "p25": "pm2_5",
    "pm25": "pm2_5",
    "pm10": "pm10",
    "no2": "nitrogen_dioxide",
    "so2": "sulphur_dioxide",
    "o3": "ozone",
    "co": "carbon_monoxide",
}

# Google reports gases in ppb. AirSense stores everything in µg/m³ at 25 °C.
GOOGLE_PPB_TO_UGM3 = {
    "no2": 46.0055 / 24.45,
    "so2": 64.066 / 24.45,
    "o3": 48.00 / 24.45,
    "co": 28.010 / 24.45,
}


def _iso_z(value) -> str:
    stamp = pd.Timestamp(value)
    if stamp.tzinfo is None:
        stamp = stamp.tz_localize("UTC")
    else:
        stamp = stamp.tz_convert("UTC")
    return stamp.strftime("%Y-%m-%dT%H:%M:%SZ")


def _local_timestamp(value, timezone_name: str):
    """Convert a provider UTC timestamp to a naive local timestamp."""
    stamp = pd.to_datetime(value, utc=True, errors="coerce")
    if pd.isna(stamp):
        return None
    if timezone_name:
        try:
            stamp = stamp.tz_convert(timezone_name)
        except Exception:
            pass
    try:
        stamp = stamp.tz_localize(None)
    except (TypeError, AttributeError):
        pass
    return stamp


def _error_text(exc: Exception) -> str:
    text = str(exc).strip() or exc.__class__.__name__
    return text[:280]


def _fetch_open_meteo(latitude: float, longitude: float) -> dict:
    """Fetch current and hourly CAMS-based air quality from Open-Meteo."""
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "us_aqi,european_aqi,pm2_5,pm10,carbon_monoxide,"
            "nitrogen_dioxide,sulphur_dioxide,ozone"
        ),
        "hourly": (
            "us_aqi,european_aqi,pm2_5,pm10,nitrogen_dioxide,"
            "sulphur_dioxide,ozone,carbon_monoxide"
        ),
        "past_days": 30,
        "forecast_days": 5,
        "timezone": "auto",
    }
    # Short connect/read budget: the page falls back to labelled sample data
    # rather than leaving someone staring at a blank screen.
    response = requests.get(AIR_QUALITY_URL, params=params, timeout=(4, 8))
    response.raise_for_status()
    data = response.json()

    if "current" not in data or "hourly" not in data:
        raise ValueError("The air-quality provider did not return current and hourly data.")

    hourly = pd.DataFrame(data["hourly"])
    if "time" not in hourly.columns:
        raise ValueError("The provider response did not include hourly timestamps.")
    hourly["time"] = pd.to_datetime(hourly["time"], errors="coerce")
    for column in hourly.columns:
        if column != "time":
            hourly[column] = pd.to_numeric(hourly[column], errors="coerce")
    hourly = hourly.dropna(subset=["time"]).sort_values("time").reset_index(drop=True)

    return {
        "current": data["current"],
        "hourly": hourly,
        "timezone": data.get("timezone", "auto"),
        "timezone_abbreviation": data.get("timezone_abbreviation", ""),
        "units": data.get("hourly_units", {}),
        "latitude": data.get("latitude"),
        "longitude": data.get("longitude"),
        "elevation": data.get("elevation"),
        "is_demo": False,
        "is_station": False,
        "provider": "open-meteo",
        "source": "Open-Meteo · CAMS model",
        "source_detail": "Open-Meteo CAMS model estimates, not a nearby monitor.",
        "aqi_scale": "US EPA AQI",
    }


def _google_post(method: str, key: str, body: dict) -> dict:
    """POST to one of the Google Air Quality lookup methods."""
    url = f"{GOOGLE_AIR_QUALITY_URL}/{method}:lookup"
    response = requests.post(
        url,
        json=body,
        headers={
            "X-Goog-Api-Key": key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        timeout=(4, 12),
    )
    if response.status_code >= 400:
        message = ""
        try:
            message = ((response.json() or {}).get("error") or {}).get("message") or ""
        except (ValueError, TypeError):
            message = response.text[:200]
        raise RuntimeError(
            f"Google Air Quality API {response.status_code}: {message or response.reason}"
        )
    return response.json()


def _google_body(
    latitude: float,
    longitude: float,
    country_code: str = "",
    extra: dict | None = None,
) -> dict:
    body = {
        "location": {"latitude": float(latitude), "longitude": float(longitude)},
        "extraComputations": ["LOCAL_AQI", "POLLUTANT_CONCENTRATION"],
        "universalAqi": True,
        "languageCode": "en",
    }
    region = (country_code or "").strip().upper()
    if region:
        # Ask for the US EPA scale everywhere so the headline stays
        # comparable with AirSense's bands and health guidance.
        body["customLocalAqis"] = [{"regionCode": region, "aqi": "usa_epa"}]
    if extra:
        body.update(extra)
    return body


def _google_pollutant_value(code: str, concentration: dict | None):
    key = GOOGLE_POLLUTANT_MAP.get(str(code or "").lower())
    if not key or not isinstance(concentration, dict):
        return key, None
    try:
        value = float(concentration.get("value"))
    except (TypeError, ValueError):
        return key, None
    units = str(concentration.get("units") or "").strip().lower().replace("μ", "µ")
    if code.lower() in GOOGLE_PPB_TO_UGM3:
        if units == "ppb":
            value *= GOOGLE_PPB_TO_UGM3[code.lower()]
        elif units == "ppm":
            value *= 1000.0 * GOOGLE_PPB_TO_UGM3[code.lower()]
    return key, value


def _google_indexes(items) -> tuple[dict | None, dict | None, dict | None]:
    by_code = {}
    for item in items or []:
        if not isinstance(item, dict):
            continue
        code = str(item.get("code") or "").lower()
        if code:
            by_code[code] = item
    us = by_code.get("usa_epa") or by_code.get("usa_epa_nowcast")
    local = None
    for code, item in by_code.items():
        if code not in {"uaqi", "usa_epa", "usa_epa_nowcast"}:
            local = item
            break
    return us, local, by_code.get("uaqi")


def _index_summary(item: dict | None) -> dict | None:
    if not item:
        return None
    return {
        "code": item.get("code"),
        "display_name": item.get("displayName"),
        "aqi": item.get("aqi"),
        "category": item.get("category"),
        "dominant_pollutant": item.get("dominantPollutant"),
    }


def _google_hour(item: dict, timezone_name: str) -> dict:
    record = {"time": _local_timestamp(item.get("dateTime"), timezone_name)}
    for pollutant in item.get("pollutants") or []:
        if not isinstance(pollutant, dict):
            continue
        key, value = _google_pollutant_value(
            pollutant.get("code"), pollutant.get("concentration")
        )
        if key and value is not None:
            record[key] = value
    us, _, _ = _google_indexes(item.get("indexes"))
    if us and us.get("aqi") is not None:
        try:
            record["us_aqi"] = int(round(float(us["aqi"])))
        except (TypeError, ValueError):
            pass
    return record


def _fetch_google(
    latitude: float,
    longitude: float,
    country_code: str = "",
    timezone_name: str = "",
    include_history: bool = True,
) -> dict:
    """Fetch current, forecast and optional history from Google."""
    key = google_api_key()
    if not key:
        raise RuntimeError("No Google Air Quality API key is configured.")

    current_payload = _google_post(
        "currentConditions",
        key,
        _google_body(latitude, longitude, country_code),
    )

    now = pd.Timestamp.now(tz="UTC").floor("h")
    forecast_payload = _google_post(
        "forecast",
        key,
        _google_body(
            latitude,
            longitude,
            country_code,
            {
                "period": {
                    "startTime": _iso_z(now),
                    "endTime": _iso_z(now + pd.Timedelta(hours=96)),
                },
                "pageSize": 96,
            },
        ),
    )

    history_rows = []
    if include_history:
        body = _google_body(
            latitude,
            longitude,
            country_code,
            {"hours": 720, "pageSize": 168},
        )
        page_token = None
        for _ in range(8):
            if page_token:
                body["pageToken"] = page_token
            page = _google_post("history", key, body)
            history_rows.extend(page.get("hoursInfo") or [])
            page_token = page.get("nextPageToken")
            if not page_token:
                break

    current_record = _google_hour(current_payload, timezone_name)
    if current_record.get("time") is None:
        current_record["time"] = _local_timestamp(now, timezone_name)
    current_record["interval"] = 3600

    forecast_rows = [
        _google_hour(item, timezone_name)
        for item in forecast_payload.get("hourlyForecasts") or []
        if isinstance(item, dict)
    ]
    history_records = [
        _google_hour(item, timezone_name)
        for item in history_rows
        if isinstance(item, dict)
    ]

    frames = []
    if history_records:
        frames.append(pd.DataFrame(history_records))
    frames.append(pd.DataFrame([current_record]))
    if forecast_rows:
        frames.append(pd.DataFrame(forecast_rows))
    hourly = pd.concat(frames, ignore_index=True, sort=False)
    hourly["time"] = pd.to_datetime(hourly["time"], errors="coerce")
    hourly = hourly.dropna(subset=["time"]).drop_duplicates("time", keep="last")
    for column in POLLUTANT_COLUMNS + ["us_aqi"]:
        if column not in hourly.columns:
            hourly[column] = pd.NA
        hourly[column] = pd.to_numeric(hourly[column], errors="coerce")
    hourly = hourly.sort_values("time").reset_index(drop=True)

    us_current, local_current, uaqi_current = _google_indexes(
        current_payload.get("indexes")
    )
    current = dict(current_record)
    if us_current and us_current.get("aqi") is not None:
        current["us_aqi"] = us_current.get("aqi")
    if local_current:
        current["local_aqi"] = _index_summary(local_current)

    region = str(current_payload.get("regionCode") or country_code or "").upper()
    source = "Google Air Quality · US EPA AQI"
    return {
        "current": current,
        "hourly": hourly,
        "timezone": timezone_name or "UTC",
        "timezone_abbreviation": "",
        "units": {key: "µg/m³" for key in POLLUTANT_COLUMNS},
        "latitude": latitude,
        "longitude": longitude,
        "is_demo": False,
        "is_station": False,
        "provider": "google",
        "source": source,
        "source_detail": (
            "Google's hyperlocal model estimate, configured to the US EPA index; "
            "not a physical monitoring station."
        ),
        "aqi_scale": "US EPA AQI",
        "region_code": region,
        "local_aqi": _index_summary(local_current),
        "universal_aqi": _index_summary(uaqi_current),
    }


def fetch_air_quality(
    latitude: float,
    longitude: float,
    country_code: str = "",
    timezone_name: str = "",
    include_history: bool = True,
) -> dict:
    """Fetch air quality, preferring Google and falling back to Open-Meteo.

    Google requests use the location's country code to force the US EPA index
    for a consistent headline. If the key is missing or Google fails, the
    Open-Meteo/CAMS payload is returned with a clear fallback label and the
    provider error attached for diagnostics.
    """
    if google_configured():
        try:
            return _fetch_google(
                latitude,
                longitude,
                country_code=country_code,
                timezone_name=timezone_name,
                include_history=include_history,
            )
        except Exception as exc:
            payload = _fetch_open_meteo(latitude, longitude)
            payload["source"] = "Open-Meteo fallback · CAMS model"
            payload["source_detail"] = (
                "Google Air Quality was unavailable; showing Open-Meteo CAMS "
                "model estimates instead."
            )
            payload["provider"] = "open-meteo-fallback"
            payload["requested_provider"] = "Google Air Quality API"
            payload["provider_error"] = _error_text(exc)
            return payload
    return _fetch_open_meteo(latitude, longitude)


# Public mirror of CPCB/data.gov.in station pollutant observations.
# This feed does NOT provide an official CPCB AQI value; never derive one here.
CPCB_INDEX_URL = "https://snapdata.dev/api/v1/aqi/in/index.json"
CPCB_CITY_URL = "https://snapdata.dev/api/v1/aqi/in/city/{}.json"


def _city_slug(value):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", str(value or "").strip().lower())).strip("-")


def _records(payload):
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for key in ("records", "readings", "stations", "data", "results", "cities"):
            if isinstance(payload.get(key), list):
                return payload[key]
    return []


def fetch_cpcb_city_readings(city_name):
    """Return CPCB-origin station pollutant observations through a public mirror."""
    slug = _city_slug(city_name)
    if not slug:
        return {"records": [], "message": "Choose an Indian city first."}
    headers = {"User-Agent": "AirSense/1.1", "Accept": "application/json"}
    try:
        index_response = requests.get(CPCB_INDEX_URL, headers=headers, timeout=20)
        index_response.raise_for_status()
        index = index_response.json()
        selected_slug = slug
        for city_item in _records(index):
            if not isinstance(city_item, dict):
                continue
            name = city_item.get("city") or city_item.get("name") or city_item.get("label") or ""
            candidate = city_item.get("slug") or city_item.get("id")
            if candidate and (_city_slug(name) == slug or str(candidate).lower() == slug):
                selected_slug = str(candidate)
                break
        response = requests.get(CPCB_CITY_URL.format(selected_slug), headers=headers, timeout=25)
        response.raise_for_status()
        payload = response.json()
        rows = []
        for row in _records(payload):
            if not isinstance(row, dict):
                continue
            pollutant = row.get("pollutant") or row.get("pollutant_id") or row.get("parameter") or "—"
            rows.append({
                "Station": row.get("station") or row.get("station_name") or "—",
                "Pollutant": pollutant,
                "Average": row.get("avg", row.get("avg_value", row.get("average"))),
                "Minimum": row.get("min", row.get("min_value", row.get("minimum"))),
                "Maximum": row.get("max", row.get("max_value", row.get("maximum"))),
                "Unit": row.get("unit") or ("mg/m³" if str(pollutant).upper() == "CO" else "µg/m³"),
                "Updated": row.get("updated_at") or row.get("last_update") or "—",
            })
        return {"records": rows, "message": "CPCB/data.gov.in station observations via a third-party public mirror; not an official CPCB AQI feed."}
    except requests.RequestException as exc:
        return {"records": [], "message": f"Station observations could not be loaded from the public mirror: {exc}"}
    except (ValueError, TypeError) as exc:
        return {"records": [], "message": f"Station data response could not be interpreted: {exc}"}
