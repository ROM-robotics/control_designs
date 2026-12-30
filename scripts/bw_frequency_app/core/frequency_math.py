"""Pure frequency calculation math for first-order motor velocity plants."""

from __future__ import annotations

import math
from typing import Tuple


def calculate_motor_bandwidth_hz_from_tau_ms(tau_ms: float) -> float:
    tau_seconds = tau_ms / 1000.0
    return 1.0 / (2.0 * math.pi * tau_seconds)


def calculate_sampling_frequency_range_hz(bandwidth_hz: float) -> Tuple[float, float]:
    return 10.0 * bandwidth_hz, 20.0 * bandwidth_hz


def calculate_debug_log_frequency_targets_hz(
    bandwidth_hz: float,
) -> Tuple[float, float, float]:
    minimum_log_hz = 10.0 * bandwidth_hz
    recommended_log_hz = 20.0 * bandwidth_hz
    high_resolution_log_hz = 50.0 * bandwidth_hz
    return minimum_log_hz, recommended_log_hz, high_resolution_log_hz


def calculate_period_ms_from_frequency_hz(frequency_hz: float) -> float:
    return 1000.0 / frequency_hz
