"""Fresh-data tools kept separate from static RAG knowledge."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from .models import WeatherSnapshot


def fetch_open_meteo_weather(location: str, latitude: float, longitude: float) -> WeatherSnapshot:
    """Fetch a compact weather snapshot from Open-Meteo's public forecast API.

    This tool deliberately has no fallback values: stale or invented weather is worse
    than clearly reporting that a live tool did not respond.
    """

    try:
        import requests
    except ImportError as error:
        raise RuntimeError("Install requests to enable live weather.") from error

    try:
        response = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
                "daily": "precipitation_probability_max",
                "forecast_days": 1,
                "timezone": "auto",
            },
            timeout=8,
        )
        response.raise_for_status()
        payload: dict[str, Any] = response.json()
        current = payload.get("current", {})
        daily = payload.get("daily", {})
        probabilities = daily.get("precipitation_probability_max", [])
    except Exception as error:
        raise RuntimeError(f"Live weather request failed: {type(error).__name__}") from error

    return WeatherSnapshot(
        location=location,
        temperature_c=current.get("temperature_2m"),
        humidity_pct=current.get("relative_humidity_2m"),
        precipitation_mm=current.get("precipitation"),
        rain_probability_pct=probabilities[0] if probabilities else None,
        wind_kph=current.get("wind_speed_10m"),
        source="Open-Meteo",
        observed_at=current.get("time") or datetime.now(timezone.utc).isoformat(),
    )
