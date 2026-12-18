"""Interpret room telemetry independently of Home Assistant."""

from dataclasses import dataclass
from datetime import datetime
from math import isfinite

SOURCE_OPTIONS = ("Radiatore", "Split", "Radiatore e split", "Nessuna", "Sconosciuta")


@dataclass(frozen=True)
class Sample:
    value: object
    reported_at: datetime
    max_age: int


@dataclass(frozen=True)
class Reading:
    value: float | bool | str | None
    quality: str


@dataclass(frozen=True)
class Observation:
    signals: dict[str, Reading]
    demand: Reading
    demand_kind: str | None
    source: str


def _number(value: object) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        return None
    try:
        number = float(value)
    except (ValueError, OverflowError):
        return None
    return number if isfinite(number) else None


def _tpi(value: object) -> float | None:
    if isinstance(value, str) and value.endswith("%"):
        percent = _number(value[:-1])
        number = percent / 100 if percent is not None else None
    else:
        number = _number(value)
    return number if number is not None and 0 <= number <= 1 else None


def _binary(value: object) -> bool | None:
    if isinstance(value, bool):
        return value
    if value == "on":
        return True
    if value == "off":
        return False
    return None


def _activity(value: object) -> str | None:
    if isinstance(value, str) and value in {
        "heating",
        "cooling",
        "drying",
        "fan",
        "idle",
        "off",
        "preheating",
        "defrosting",
    }:
        return value
    return None


SIGNALS = {
    "temperature": _number,
    "target": _number,
    "tpi": _tpi,
    "demand": _binary,
    "radiator_activity": _activity,
    "radiator_evidence": _binary,
    "split_activity": _activity,
    "split_evidence": _binary,
}


def observe(
    samples: dict[str, Sample], now: datetime, *, has_split: bool
) -> Observation:
    """Resolve signal freshness, regulator demand and observed heat sources."""
    readings = {}
    for name, parse in SIGNALS.items():
        if not has_split and name.startswith("split_"):
            continue
        sample = samples.get(name)
        value = parse(sample.value) if sample is not None else None
        if sample is None or value is None:
            readings[name] = Reading(None, "Mancante")
        elif (now - sample.reported_at).total_seconds() >= sample.max_age:
            readings[name] = Reading(None, "Scaduto")
        else:
            readings[name] = Reading(value, "Fresco")

    tpi = readings["tpi"]
    regulator = readings["demand"]
    if tpi.value is not None:
        demand, kind = tpi, "TPI"
    elif regulator.value is not None:
        demand, kind = regulator, "Regolatore"
    elif "Scaduto" in (tpi.quality, regulator.quality):
        demand, kind = Reading(None, "Scaduto"), None
    else:
        demand, kind = Reading(None, "Mancante"), None

    radiator = readings["radiator_evidence"].value
    split = readings["split_evidence"].value if has_split else False
    if radiator is True and split is True:
        source = "Radiatore e split"
    elif radiator is True:
        source = "Radiatore"
    elif split is True:
        source = "Split"
    elif radiator is False and split is False:
        source = "Nessuna"
    else:
        source = "Sconosciuta"
    return Observation(readings, demand, kind, source)
