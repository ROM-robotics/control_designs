"""High-level analysis combining math, formatting and result labels."""

from __future__ import annotations

from dataclasses import dataclass

from bw_frequency_app.core.frequency_formatting import (
    format_frequency_hz,
    format_period_ms,
)
from bw_frequency_app.core.frequency_math import (
    calculate_debug_log_frequency_targets_hz,
    calculate_motor_bandwidth_hz_from_tau_ms,
    calculate_period_ms_from_frequency_hz,
    calculate_sampling_frequency_range_hz,
)


@dataclass(frozen=True)
class MotorFrequencyAnalysis:
    tau_ms: float
    bandwidth_hz: float
    sampling_min_hz: float
    sampling_max_hz: float
    debug_min_hz: float
    debug_recommended_hz: float
    debug_high_res_hz: float
    recommended_period_ms: float
    result_values: tuple[str, str, str]
    result_details: tuple[str, str, str]


def analyze_motor_frequency_from_tau_ms(tau_ms: float) -> MotorFrequencyAnalysis:
    bandwidth_hz = calculate_motor_bandwidth_hz_from_tau_ms(tau_ms)
    sampling_min_hz, sampling_max_hz = calculate_sampling_frequency_range_hz(
        bandwidth_hz
    )
    debug_min_hz, debug_recommended_hz, debug_high_res_hz = (
        calculate_debug_log_frequency_targets_hz(bandwidth_hz)
    )
    recommended_period_ms = calculate_period_ms_from_frequency_hz(sampling_max_hz)

    result_values = (
        format_frequency_hz(bandwidth_hz),
        format_frequency_hz(sampling_max_hz),
        format_frequency_hz(debug_recommended_hz),
    )
    result_details = (
        f"τ = {tau_ms:g} ms · Open-loop velocity plant",
        (
            f"Recommended 20× · Ts = {format_period_ms(recommended_period_ms)}\n"
            f"Range 10×–20×: {format_frequency_hz(sampling_min_hz)}–"
            f"{format_frequency_hz(sampling_max_hz)}"
        ),
        (
            f"Recommended 20× · Min 10×: {format_frequency_hz(debug_min_hz)}\n"
            f"High-res 50×: {format_frequency_hz(debug_high_res_hz)}"
        ),
    )
    return MotorFrequencyAnalysis(
        tau_ms=tau_ms,
        bandwidth_hz=bandwidth_hz,
        sampling_min_hz=sampling_min_hz,
        sampling_max_hz=sampling_max_hz,
        debug_min_hz=debug_min_hz,
        debug_recommended_hz=debug_recommended_hz,
        debug_high_res_hz=debug_high_res_hz,
        recommended_period_ms=recommended_period_ms,
        result_values=result_values,
        result_details=result_details,
    )
