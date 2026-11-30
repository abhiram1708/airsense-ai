"""City-versus-rural comparison for AirSense.

The rural side is deliberately modest: a model grid point outside the urban
core, not a regulatory monitor. For the six preset cities we use named
low-density references; for any other search we sample four points 45 km out
and let the reader choose the direction that leaves the city.
"""

from __future__ import annotations

import math

POLLUTANT_LABELS = [
    ("pm2_5", "PM₂.₅", "fine particles"),
    ("pm10", "PM₁₀", "coarse dust"),
    ("nitrogen_dioxide", "NO₂", "traffic"),
    ("ozone", "O₃", "photochemical"),
    ("sulphur_dioxide", "SO₂", "fuel sulphur"),
    ("carbon_monoxide", "CO", "incomplete burn"),
]

# Approximate low-density / background points. These are comparison proxies,
# not station locations, and the interface says so.
RURAL_SITES = {
    "Bengaluru": [
        {"name": "Nandi Hills", "latitude": 13.3702, "longitude": 77.6835},
        {"name": "Bannerghatta", "latitude": 12.8000, "longitude": 77.5770},
        {"name": "Chikkaballapur", "latitude": 13.4355, "longitude": 77.7315},
    ],
    "Delhi": [
        {"name": "Karnal countryside", "latitude": 29.6857, "longitude": 76.9905},
        {"name": "Aravalli foothills", "latitude": 28.4500, "longitude": 77.1000},
        {"name": "Sonipat farmland", "latitude": 28.9931, "longitude": 77.0151},
    ],
    "Mumbai": [
        {"name": "Alibaug", "latitude": 18.6414, "longitude": 72.8722},
        {"name": "Matheran", "latitude": 18.9894, "longitude": 73.1175},
        {"name": "Vasai hinterland", "latitude": 19.4700, "longitude": 72.8000},
    ],
    "London": [
        {"name": "Chiltern Hills", "latitude": 51.7000, "longitude": -0.6000},
        {"name": "Epping Forest", "latitude": 51.6500, "longitude": 0.0500},
        {"name": "North Downs", "latitude": 51.3000, "longitude": -0.4000},
    ],
    "New York": [
        {"name": "Harriman State Park", "latitude": 41.3000, "longitude": -74.1000},
        {"name": "Pine Barrens", "latitude": 39.8000, "longitude": -74.5000},
        {"name": "Catskill foothills", "latitude": 42.0000, "longitude": -74.4000},
    ],
    "São Paulo": [
        {"name": "Serra da Cantareira", "latitude": -23.4000, "longitude": -46.6000},
        {"name": "Atibaia", "latitude": -23.1200, "longitude": -46.5500},
        {"name": "Ilhabela", "latitude": -23.8000, "longitude": -45.3500},
    ],
}

EXPLAIN_CITY = {
    "pm2_5": "combustion, traffic and secondary aerosol — the fraction that reaches deep into the lungs.",
    "pm10": "coarse dust from roads, construction and open ground.",
    "nitrogen_dioxide": "the clearest traffic fingerprint: diesel and combustion sources.",
    "ozone": "photochemistry, which can build downwind as fresh NO disperses.",
    "sulphur_dioxide": "sulphur in fuel, industry and shipping.",
    "carbon_monoxide": "incomplete combustion from traffic and biomass burning.",
}

EXPLAIN_RURAL = {
    "pm2_5": "regional smoke or secondary aerosol can lift the rural background.",
    "pm10": "dust events and open ground can raise the rural coarse fraction.",
    "nitrogen_dioxide": "a rural point near a highway or industrial corridor can still carry NO₂.",
    "ozone": "ozone often peaks downwind once urban NOx titration weakens.",
    "sulphur_dioxide": "industry or fuel burning can travel well beyond the city edge.",
    "carbon_monoxide": "biomass burning and distant traffic can reach the reference point.",
}


def _num(value):
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def _offset(latitude: float, longitude: float, distance_km: float, bearing_deg: float) -> tuple[float, float]:
    radius = 6371.0
    angular = distance_km / radius
    bearing = math.radians(bearing_deg)
    lat1 = math.radians(latitude)
    lon1 = math.radians(longitude)
    lat2 = math.asin(
        math.sin(lat1) * math.cos(angular)
        + math.cos(lat1) * math.sin(angular) * math.cos(bearing)
    )
    lon2 = lon1 + math.atan2(
        math.sin(bearing) * math.sin(angular) * math.cos(lat1),
        math.cos(angular) - math.sin(lat1) * math.sin(lat2),
    )
    return math.degrees(lat2), (math.degrees(lon2) + 540) % 360 - 180


def _distance(latitude: float, longitude: float, other_lat: float, other_lon: float) -> float:
    lat1, lat2 = math.radians(latitude), math.radians(other_lat)
    dlat = lat2 - lat1
    dlon = math.radians(other_lon - longitude)
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * 6371.0 * math.asin(min(1.0, math.sqrt(a)))


def _direction(latitude: float, longitude: float, other_lat: float, other_lon: float) -> str:
    lat1, lat2 = math.radians(latitude), math.radians(other_lat)
    dlon = math.radians(other_lon - longitude)
    y = math.sin(dlon) * math.cos(lat2)
    x = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(dlon)
    bearing = (math.degrees(math.atan2(y, x)) + 360) % 360
    names = ["north", "north-east", "east", "south-east", "south", "south-west", "west", "north-west"]
    return names[int((bearing + 22.5) // 45) % 8]


def rural_options(city: str, latitude: float, longitude: float) -> list[dict]:
    """Return named or compass-point rural references for the selected city."""
    options = []
    for site in RURAL_SITES.get(city, []):
        distance = _distance(latitude, longitude, site["latitude"], site["longitude"])
        options.append(
            {
                **site,
                "distance": distance,
                "direction": _direction(latitude, longitude, site["latitude"], site["longitude"]),
            }
        )
    if options:
        return options

    for bearing, label in ((0, "north"), (90, "east"), (180, "south"), (270, "west")):
        lat, lon = _offset(latitude, longitude, 45.0, bearing)
        options.append(
            {
                "name": f"{label.title()} point",
                "latitude": lat,
                "longitude": lon,
                "distance": 45.0,
                "direction": label,
            }
        )
    return options


def option_label(option: dict) -> str:
    return f"{option['name']} · {option['distance']:.0f} km {option['direction']}"


def compare_readings(
    city_readings: dict,
    city_aqi: float | None,
    rural_readings: dict,
    rural_aqi: float | None,
) -> dict:
    """Structured comparison plus a short, honest reading of the gap."""
    gaps = []
    for key, label, note in POLLUTANT_LABELS:
        city_value = _num(city_readings.get(key))
        rural_value = _num(rural_readings.get(key))
        if city_value is None or rural_value is None or rural_value <= 0:
            continue
        gaps.append(
            {
                "key": key,
                "label": label,
                "note": note,
                "city": city_value,
                "rural": rural_value,
                "delta": city_value - rural_value,
                "ratio": city_value / rural_value,
            }
        )

    gaps.sort(key=lambda row: row["ratio"], reverse=True)
    peak_ratio = max([row["ratio"] for row in gaps] + [1.0])
    for row in gaps:
        row["bar"] = max(4.0, min(100.0, row["ratio"] / peak_ratio * 100.0))

    delta = None
    ratio = None
    if city_aqi is not None and rural_aqi is not None:
        delta = float(city_aqi) - float(rural_aqi)
        ratio = float(city_aqi) / float(rural_aqi) if rural_aqi else None

    insights = []
    if delta is not None:
        if abs(delta) < 3:
            insights.append(
                "The city and its rural reference are reading almost the same right now — "
                "the urban increment is within the model's own hour-to-hour noise."
            )
        elif delta > 0:
            ratio_text = f" ({ratio:.1f}× the rural value)" if ratio else ""
            insights.append(
                f"The city is {delta:.0f} AQI points above its rural reference{ratio_text}. "
                "That gap is the urban increment, not a different scale."
            )
        else:
            insights.append(
                f"The rural reference is {abs(delta):.0f} AQI points higher than the city. "
                "Regional smoke, dust or ozone can erase the usual urban penalty."
            )

    for row in gaps[:2]:
        if row["ratio"] >= 1.25:
            insights.append(
                f"{row['label']} is {row['ratio']:.1f}× higher in the city — {EXPLAIN_CITY[row['key']]}"
            )
        elif row["ratio"] <= 0.80:
            insights.append(
                f"{row['label']} is {1 / row['ratio']:.1f}× higher at the rural reference — {EXPLAIN_RURAL[row['key']]}"
            )

    ozone = next((row for row in gaps if row["key"] == "ozone"), None)
    if ozone and ozone["ratio"] <= 0.95 and len(insights) < 4:
        insights.append(
            "Ozone is not behaving like the traffic pollutants: it is higher outside the city, "
            "which is the expected downwind pattern when fresh NO is no longer titrating it."
        )

    if not insights:
        insights.append(
            "The two points are close on every pollutant in this hour. A single snapshot is not a trend; "
            "watch the 48-hour lines for the direction of travel."
        )

    return {
        "delta": delta,
        "ratio": ratio,
        "gaps": gaps,
        "insights": insights,
    }
