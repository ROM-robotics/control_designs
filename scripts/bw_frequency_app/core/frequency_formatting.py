"""Human-readable formatting for frequency and period values."""

from __future__ import annotations


def format_frequency_hz(frequency_hz: float) -> str:
    if frequency_hz >= 1000.0:
        return f"{frequency_hz:,.1f} Hz"
    if frequency_hz >= 100.0:
        return f"{frequency_hz:.1f} Hz"
    if frequency_hz >= 10.0:
        return f"{frequency_hz:.2f} Hz"
    return f"{frequency_hz:.3f} Hz"


def format_period_ms(period_ms: float) -> str:
    if period_ms >= 100.0:
        return f"{period_ms:.1f} ms"
    if period_ms >= 1.0:
        return f"{period_ms:.2f} ms"
    return f"{period_ms:.3f} ms"
