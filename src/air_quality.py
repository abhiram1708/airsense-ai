"""Air-quality data access for AirSense.

India primary provider: the official CPCB CAAQMS station feed. It needs no key
and publishes pollutant sub-indices from physical monitoring stations.
AirSense inverts them with CPCB's breakpoints, blends nearby stations and
derives a US EPA AQI from station PM2.5, which the interface labels as a
derivation.

Global provider: the Google Air Quality API (optional key). It supplies Google's
hyperlocal model estimates, a US EPA index, pollutant concentrations and an
hourly forecast/history. Google is not a physical monitoring station, so the
interface labels it as a model estimate rather than a sensor reading.

Fallback provider: Open-Meteo's CAMS-based air-quality API. It is used when no
CPCB station is nearby, no Google key is configured, or Google is unreachable,
and the UI labels that fallback explicitly.
"""

from __future__ import annotations

import math
import os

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


# ---------------------------------------------------------------------------
# CPCB station observations (India, keyless through the CPCB CAAQMS feed)
# ---------------------------------------------------------------------------

CPCB_RSS_URL = (
    "https://airquality.cpcb.gov.in/caaqms/iit_rss_feed_with_coordinates"
)
CPCB_MAX_DISTANCE_KM = 25.0
CPCB_HEADERS = {"User-Agent": "AirSense/1.2", "Accept": "application/json"}

CPCB_POLLUTANT_MAP = {
    "PM2.5": "pm2_5",
    "PM10": "pm10",
    "NO2": "nitrogen_dioxide",
    "SO2": "sulphur_dioxide",
    "OZONE": "ozone",
    "O3": "ozone",
    "CO": "carbon_monoxide",
}

# CPCB's National AQI sub-index breakpoints. The CAAQMS feed publishes the
# sub-index in each pollutant's `avg` field, so AirSense inverts these bands
# to recover the concentration before applying the US EPA scale. Bands are
# (concentration_low, concentration_high, index_low, index_high).
CPCB_BREAKPOINTS = {
    "pm2_5": [
        (0, 30, 0, 50),
        (31, 60, 51, 100),
        (61, 90, 101, 200),
        (91, 120, 201, 300),
        (121, 250, 301, 400),
        (251, 500, 401, 500),
    ],
    "pm10": [
        (0, 50, 0, 50),
        (51, 100, 51, 100),
        (101, 250, 101, 200),
        (251, 350, 201, 300),
        (351, 430, 301, 400),
        (431, 600, 401, 500),
    ],
    "nitrogen_dioxide": [
        (0, 40, 0, 50),
        (41, 80, 51, 100),
        (81, 180, 101, 200),
        (181, 280, 201, 300),
        (281, 400, 301, 400),
        (401, 600, 401, 500),
    ],
    "sulphur_dioxide": [
        (0, 40, 0, 50),
        (41, 80, 51, 100),
        (81, 380, 101, 200),
        (381, 800, 201, 300),
        (801, 1600, 301, 400),
        (1601, 2000, 401, 500),
    ],
    # CPCB reports CO in mg/m³; the caller converts to µg/m³.
    "carbon_monoxide": [
        (0, 1.0, 0, 50),
        (1.1, 2.0, 51, 100),
        (2.1, 10.0, 101, 200),
        (10.1, 17.0, 201, 300),
        (17.1, 34.0, 301, 400),
        (34.1, 50.0, 401, 500),
    ],
    "ozone": [
        (0, 50, 0, 50),
        (51, 100, 51, 100),
        (101, 168, 101, 200),
        (169, 208, 201, 300),
        (209, 748, 301, 400),
        (749, 1000, 401, 500),
    ],
}


def _cpcb_concentration(column: str, sub_index) -> float | None:
    """Invert a CPCB sub-index back to its breakpoint concentration.

    CPCB publishes a 0-500 sub-index per pollutant, not the raw concentration.
    This walks the official breakpoints in reverse. CO comes back in mg/m³.
    """
    index = _cpcb_number(sub_index)
    bands = CPCB_BREAKPOINTS.get(column)
    if index is None or not bands:
        return None
    index = max(0.0, min(500.0, index))
    for low_c, high_c, low_i, high_i in bands:
        if index <= high_i:
            if high_i == low_i:
                return low_c
            return low_c + (index - low_i) * (high_c - low_c) / (high_i - low_i)
    return bands[-1][1]


def _distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in kilometres."""
    radius = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)
    a = (
        math.sin(d_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    )
    return 2 * radius * math.asin(min(1.0, math.sqrt(a)))


def _cpcb_number(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def _cpcb_timestamp(value):
    for fmt in ("%d-%m-%Y %H:%M:%S", "%d-%m-%Y %H:%M"):
        stamp = pd.to_datetime(value, format=fmt, errors="coerce")
        if not pd.isna(stamp):
            return stamp
    return pd.to_datetime(value, errors="coerce")


def _cpcb_feed() -> list[dict]:
    """Fetch the official CPCB CAAQMS station feed. No key or signup."""
    response = requests.get(CPCB_RSS_URL, headers=CPCB_HEADERS, timeout=(4, 20))
    if response.status_code >= 400:
        raise RuntimeError(f"CPCB CAAQMS feed {response.status_code}: {response.reason}")
    payload = response.json()
    states = payload.get("country")
    if not isinstance(states, list) or not states:
        raise RuntimeError("CPCB CAAQMS feed returned no states.")
    return states


def _cpcb_snapshot(
    states: list[dict],
    latitude: float,
    longitude: float,
) -> dict | None:
    """Build a distance-weighted station snapshot around a point.

    A single station can sit on a kerbside hotspot, so nearby stations are
    blended by inverse distance. The nearest station is still reported for
    provenance in the interface.
    """
    nearby: list[dict] = []
    for state in states:
        if not isinstance(state, dict):
            continue
        for city in state.get("citiesInState") or []:
            if not isinstance(city, dict):
                continue
            for station in city.get("stationsInCity") or []:
                if not isinstance(station, dict):
                    continue
                try:
                    station_lat = float(station.get("latitude"))
                    station_lon = float(station.get("longitude"))
                except (TypeError, ValueError):
                    continue
                distance = _distance_km(latitude, longitude, station_lat, station_lon)
                if distance > CPCB_MAX_DISTANCE_KM:
                    continue
                values = {}
                for pollutant in station.get("pollutants") or []:
                    if not isinstance(pollutant, dict):
                        continue
                    column = CPCB_POLLUTANT_MAP.get(
                        str(pollutant.get("indexId") or "").strip().upper()
                    )
                    if not column:
                        continue
                    value = _cpcb_concentration(column, pollutant.get("avg"))
                    if value is None:
                        continue
                    # CPCB inversion returns CO in mg/m³; AirSense stores µg/m³.
                    if column == "carbon_monoxide":
                        value *= 1000.0
                    values[column] = value
                if "pm2_5" not in values:
                    continue
                nearby.append(
                    {
                        "station": str(station.get("stationName") or "").strip()
                        or "CPCB station",
                        "distance": distance,
                        "values": values,
                        "aqi": _cpcb_number(station.get("airQualityIndexValue")),
                        "updated": station.get("lastUpdate") or "",
                    }
                )

    if not nearby:
        return None

    nearby.sort(key=lambda item: item["distance"])
    weights = [1.0 / (item["distance"] + 1.0) for item in nearby]
    current = {}
    for column in POLLUTANT_COLUMNS:
        pairs = [
            (item["values"][column], weight)
            for item, weight in zip(nearby, weights)
            if column in item["values"]
        ]
        if not pairs:
            continue
        current[column] = sum(value * weight for value, weight in pairs) / sum(
            weight for _, weight in pairs
        )

    aqi_pairs = [
        (item["aqi"], weight)
        for item, weight in zip(nearby, weights)
        if item.get("aqi") is not None
    ]
    cpcb_aqi = (
        round(
            sum(value * weight for value, weight in aqi_pairs)
            / sum(weight for _, weight in aqi_pairs)
        )
        if aqi_pairs
        else None
    )

    timestamps = [
        _cpcb_timestamp(item["updated"])
        for item in nearby
        if item.get("updated")
    ]
    timestamps = [stamp for stamp in timestamps if not pd.isna(stamp)]
    current["time"] = max(timestamps) if timestamps else pd.Timestamp.now()
    current["interval"] = 3600

    nearest = nearby[0]
    return {
        "values": current,
        "station": nearest["station"],
        "nearby": nearby,
        "station_count": len(nearby),
        "distance": nearest["distance"],
        "cpcb_aqi": cpcb_aqi,
        "nearest_aqi": nearest.get("aqi"),
        "updated": nearest.get("updated"),
        "time": current["time"],
    }


def _fetch_cpcb(
    latitude: float,
    longitude: float,
    timezone_name: str = "",
) -> dict:
    """Use official CPCB stations as the headline for India.

    CPCB publishes 0-500 sub-indices, not raw concentrations. AirSense inverts
    the sub-indices with CPCB's official breakpoints, blends nearby stations,
    then derives the US EPA headline from the blended PM2.5. CPCB's own
    National AQI uses a 24-hour average and a different scale. The hourly
    trend and forecast still come from Open-Meteo CAMS and are labelled.
    """
    snapshot = _cpcb_snapshot(_cpcb_feed(), latitude, longitude)
    if not snapshot:
        raise RuntimeError(
            f"No CPCB station with PM2.5 within {CPCB_MAX_DISTANCE_KM:.0f} km."
        )

    from src.aqi import us_aqi_from_pm25

    current = dict(snapshot["values"])
    aqi = us_aqi_from_pm25(current.get("pm2_5"))
    if aqi is not None:
        current["us_aqi"] = aqi

    fallback = _fetch_open_meteo(latitude, longitude)
    hourly = fallback["hourly"]
    if not hourly.empty and "time" in hourly.columns:
        differences = (hourly["time"] - current["time"]).abs()
        closest = differences.idxmin()
        if differences.loc[closest] <= pd.Timedelta(hours=2):
            for column in POLLUTANT_COLUMNS:
                if column in current and not pd.isna(current[column]):
                    hourly.loc[closest, column] = current[column]
            if aqi is not None:
                hourly.loc[closest, "us_aqi"] = aqi

    distance = snapshot["distance"]
    count = snapshot["station_count"]
    cpcb_aqi = snapshot.get("cpcb_aqi")
    return {
        "current": current,
        "hourly": hourly,
        "timezone": fallback.get("timezone", timezone_name or "Asia/Kolkata"),
        "timezone_abbreviation": fallback.get("timezone_abbreviation", ""),
        "units": fallback.get("units", {key: "µg/m³" for key in POLLUTANT_COLUMNS}),
        "latitude": latitude,
        "longitude": longitude,
        "is_demo": False,
        "is_station": True,
        "provider": "cpcb",
        "source": "CPCB stations · US AQI derived",
        "source_detail": (
            f"Distance-weighted mean of {count} CPCB station(s) within "
            f"{CPCB_MAX_DISTANCE_KM:.0f} km (nearest {distance:.1f} km away). "
            "CPCB publishes sub-indices; AirSense inverts them to "
            "concentrations with CPCB's official breakpoints and derives the "
            "US EPA AQI from PM2.5. CPCB's own National AQI uses a 24-hour "
            "average and a different scale. Hourly trend and forecast are "
            "Open-Meteo CAMS model estimates."
        ),
        "aqi_scale": "US EPA AQI (derived from CPCB sub-indices)",
        "station": snapshot["station"],
        "station_distance_km": round(distance, 1),
        "station_count": count,
        "cpcb_aqi": cpcb_aqi,
        "cpcb_aqi_nearest": snapshot.get("nearest_aqi"),
        "station_updated": snapshot.get("updated"),
    }


def fetch_air_quality(
    latitude: float,
    longitude: float,
    country_code: str = "",
    timezone_name: str = "",
    include_history: bool = True,
) -> dict:
    """Fetch air quality, preferring official CPCB stations then Google.

    For India, nearby CPCB stations are blended into the headline and need no
    key. Google remains the keyed global provider; Open-Meteo/CAMS is the
    labelled fallback when neither station data nor Google is available.
    """
    country = str(country_code or "").strip().upper()
    cpcb_error = ""
    if country == "IN":
        try:
            return _fetch_cpcb(latitude, longitude, timezone_name=timezone_name)
        except Exception as exc:
            cpcb_error = _error_text(exc)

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
            if cpcb_error:
                payload["cpcb_error"] = cpcb_error
            return payload

    payload = _fetch_open_meteo(latitude, longitude)
    if cpcb_error:
        payload["cpcb_error"] = cpcb_error
    return payload
