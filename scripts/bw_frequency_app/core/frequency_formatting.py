"""Human-readable formatting for frequency, period and data-rate values."""

from __future__ import annotations

import math


def format_frequency_hz(frequency_hz: float) -> str:
    if frequency_hz >= 1_000_000_000.0:
        return f"{frequency_hz / 1_000_000_000.0:.2f} GHz"
    if frequency_hz >= 1_000_000.0:
        return f"{frequency_hz / 1_000_000.0:.2f} MHz"
    if frequency_hz >= 1000.0:
        return f"{frequency_hz:,.1f} Hz"
    if frequency_hz >= 100.0:
        return f"{frequency_hz:.1f} Hz"
    if frequency_hz >= 10.0:
        return f"{frequency_hz:.2f} Hz"
    return f"{frequency_hz:.3f} Hz"


def format_frequency_range_hz(minimum_hz: float, maximum_hz: float) -> str:
    decimals = calculate_compact_frequency_decimals(maximum_hz)
    minimum_text = f"{minimum_hz:,.{decimals}f}"
    maximum_text = f"{maximum_hz:,.{decimals}f}"
    return f"{minimum_text}–{maximum_text} Hz"


def calculate_compact_frequency_decimals(maximum_hz: float) -> int:
    magnitude = abs(maximum_hz)
    if magnitude >= 1.0:
        return 1
    return 3


def format_period_ms(period_ms: float) -> str:
    if period_ms >= 100.0:
        return f"{period_ms:.1f} ms"
    if period_ms >= 1.0:
        return f"{period_ms:.2f} ms"
    return f"{period_ms:.3f} ms"


def format_data_rate_kbps(bits_per_second: float) -> str:
    if not math.isfinite(bits_per_second):
        return "—"
    if bits_per_second >= 1_000_000_000.0:
        return f"{bits_per_second / 1_000_000_000.0:.2f} Gbps"
    if bits_per_second >= 1_000_000.0:
        return f"{bits_per_second / 1_000_000.0:.2f} Mbps"
    return f"{bits_per_second / 1000.0:.1f} kbps"
