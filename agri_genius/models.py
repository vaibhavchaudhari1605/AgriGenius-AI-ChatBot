"""Typed data structures shared by the Agri Genius chatbot."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class FarmContext:
    """Information voluntarily supplied by a farmer for a more relevant answer."""

    location: str = "Pune, Maharashtra"
    soil_type: str = "Unknown"
    season: str = "Current season"
    crop: str = "Not specified"
    latitude: float | None = None
    longitude: float | None = None


@dataclass(frozen=True)
class KnowledgeDocument:
    """A vetted, retrievable agricultural knowledge item."""

    id: str
    title: str
    source: str
    url: str
    region: str
    crop: str
    updated: str
    text: str
    tags: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class RetrievedDocument:
    """A knowledge document and its lexical relevance score."""

    document: KnowledgeDocument
    score: float


@dataclass(frozen=True)
class WeatherSnapshot:
    """The small, source-attributed weather payload exposed to the model."""

    location: str
    temperature_c: float | None
    humidity_pct: float | None
    precipitation_mm: float | None
    rain_probability_pct: float | None
    wind_kph: float | None
    source: str
    observed_at: str

    def as_prompt_block(self) -> str:
        def value(number: float | None, unit: str) -> str:
            return "not available" if number is None else f"{number:g}{unit}"

        return (
            f"Live weather for {self.location} ({self.source}, {self.observed_at}): "
            f"temperature {value(self.temperature_c, '°C')}; humidity "
            f"{value(self.humidity_pct, '%')}; precipitation {value(self.precipitation_mm, ' mm')}; "
            f"rain probability {value(self.rain_probability_pct, '%')}; wind "
            f"{value(self.wind_kph, ' km/h')}"
        )


@dataclass
class AdviceResponse:
    """The answer plus evidence needed by the Streamlit presentation layer."""

    answer: str
    sources: list[RetrievedDocument]
    engine: str
    weather: WeatherSnapshot | None = None
    notices: list[str] = field(default_factory=list)
    raw_error: str | None = None


def document_from_dict(payload: dict[str, Any]) -> KnowledgeDocument:
    """Build a document while keeping the JSON corpus pleasantly simple."""

    return KnowledgeDocument(
        id=payload["id"],
        title=payload["title"],
        source=payload["source"],
        url=payload.get("url", ""),
        region=payload.get("region", "India"),
        crop=payload.get("crop", "General"),
        updated=payload.get("updated", "Unknown"),
        text=payload["text"],
        tags=tuple(payload.get("tags", [])),
    )
