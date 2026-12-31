"""Estimate the typical change in signal after a stimulus, in microvolts."""

from collections.abc import Sequence
from math import isfinite
from statistics import median


def typical_voltage_uv(samples_uv: Sequence[float]) -> float:
    """A median limits the effect of isolated spikes. Never silently drop samples."""
    if not samples_uv or not all(map(isfinite, samples_uv)):
        raise ValueError("Each recording window needs finite samples")
    return median(samples_uv)


def response_uv(*, baseline: Sequence[float], stimulus: Sequence[float]) -> float:
    resting_voltage = typical_voltage_uv(baseline)
    evoked_voltage = typical_voltage_uv(stimulus)
    return evoked_voltage - resting_voltage
