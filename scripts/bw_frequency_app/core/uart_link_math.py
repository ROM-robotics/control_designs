"""Pure Protocol 2 UART/USB link timing and baud-rate design math."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional, Sequence, Tuple

BITS_PER_BYTE_8N1 = 10
PC_DATA_BYTES = 32
MCU_DATA_BYTES = 72
SEQUENTIAL_PROTOCOL2_BYTES = PC_DATA_BYTES + MCU_DATA_BYTES
STANDARD_BAUD_RATES: Tuple[int, ...] = (115200, 230400, 460800, 921600)
DEFAULT_LINK_OVERHEAD_MS = 1.0
DEFAULT_LINK_RESERVE_RATIO = 0.20


@dataclass(frozen=True)
class SerialLinkTiming:
    baud_rate: int
    byte_time_ms: float
    pc_packet_ms: float
    mcu_packet_ms: float
    sequential_packet_ms: float
    max_pc_direction_hz: float
    max_mcu_direction_hz: float


@dataclass(frozen=True)
class UartLinkDesign:
    sample_frequency_hz: float
    cycle_period_ms: float
    minimum_required_baud: float
    selected_baud_rate: Optional[int]
    recommended_baud_rate: int
    full_coverage: bool
    timing: SerialLinkTiming
    wire_budget_ms: float
    budget_usage_ratio: float
    remaining_ms: float
    max_supported_frequency_hz: float
    overhead_ms: float
    reserve_ratio: float


def calculate_serial_link_timing(baud_rate: int) -> SerialLinkTiming:
    """Return Protocol 2 wire times and one-way capacity for an 8N1 link."""
    if baud_rate <= 0:
        raise ValueError("Baud rate must be positive.")
    byte_time_ms = BITS_PER_BYTE_8N1 * 1000.0 / float(baud_rate)
    pc_packet_ms = PC_DATA_BYTES * byte_time_ms
    mcu_packet_ms = MCU_DATA_BYTES * byte_time_ms
    sequential_packet_ms = SEQUENTIAL_PROTOCOL2_BYTES * byte_time_ms
    return SerialLinkTiming(
        baud_rate=int(baud_rate),
        byte_time_ms=byte_time_ms,
        pc_packet_ms=pc_packet_ms,
        mcu_packet_ms=mcu_packet_ms,
        sequential_packet_ms=sequential_packet_ms,
        max_pc_direction_hz=1000.0 / pc_packet_ms,
        max_mcu_direction_hz=1000.0 / mcu_packet_ms,
    )


def calculate_link_budget_ms(
    baud_rate: int,
    overhead_ms: float = DEFAULT_LINK_OVERHEAD_MS,
) -> float:
    """Return sequential Protocol 2 wire time plus per-cycle overhead."""
    timing = calculate_serial_link_timing(baud_rate)
    return timing.sequential_packet_ms + max(0.0, overhead_ms)


def calculate_link_max_full_coverage_frequency_hz(
    baud_rate: int,
    overhead_ms: float = DEFAULT_LINK_OVERHEAD_MS,
    reserve_ratio: float = DEFAULT_LINK_RESERVE_RATIO,
) -> float:
    """Maximum equal MCU/CM rate with full 1:1 coverage and reserve."""
    if reserve_ratio >= 1.0 or reserve_ratio < 0.0:
        return 0.0
    budget_ms = calculate_link_budget_ms(baud_rate, overhead_ms)
    usable_ms = (1.0 - reserve_ratio) * 1000.0
    if budget_ms <= 0.0 or usable_ms <= 0.0:
        return 0.0
    return usable_ms / budget_ms


def calculate_minimum_required_baud_for_frequency_hz(
    control_hz: float,
    overhead_ms: float = DEFAULT_LINK_OVERHEAD_MS,
    reserve_ratio: float = DEFAULT_LINK_RESERVE_RATIO,
) -> float:
    """Minimum baud that carries a full-coverage control rate within budget."""
    if control_hz <= 0.0:
        return 0.0
    if reserve_ratio >= 1.0 or reserve_ratio < 0.0:
        return math.inf
    cycle_period_ms = 1000.0 / control_hz
    usable_wire_ms = (1.0 - reserve_ratio) * cycle_period_ms - overhead_ms
    if usable_wire_ms <= 0.0:
        return math.inf
    sequential_baud = (
        SEQUENTIAL_PROTOCOL2_BYTES * BITS_PER_BYTE_8N1 * 1000.0 / usable_wire_ms
    )
    mcu_direction_baud = MCU_DATA_BYTES * BITS_PER_BYTE_8N1 * control_hz
    pc_direction_baud = PC_DATA_BYTES * BITS_PER_BYTE_8N1 * control_hz
    return max(sequential_baud, mcu_direction_baud, pc_direction_baud)


def select_standard_baud_rate(
    minimum_baud: float,
    standard_baud_rates: Sequence[int] = STANDARD_BAUD_RATES,
) -> Optional[int]:
    """Pick the smallest standard baud that is at least the required baud."""
    for baud_rate in sorted(standard_baud_rates):
        if baud_rate >= minimum_baud:
            return int(baud_rate)
    return None


def build_uart_link_design(
    sample_frequency_hz: float,
    overhead_ms: float = DEFAULT_LINK_OVERHEAD_MS,
    reserve_ratio: float = DEFAULT_LINK_RESERVE_RATIO,
    standard_baud_rates: Sequence[int] = STANDARD_BAUD_RATES,
) -> UartLinkDesign:
    """Compute baud rate, wire timing and cycle budget from sample frequency."""
    if sample_frequency_hz <= 0.0 or not math.isfinite(sample_frequency_hz):
        raise ValueError("Sample frequency must be positive and finite.")
    cycle_period_ms = 1000.0 / sample_frequency_hz
    minimum_required_baud = calculate_minimum_required_baud_for_frequency_hz(
        sample_frequency_hz,
        overhead_ms,
        reserve_ratio,
    )
    selected_baud_rate = select_standard_baud_rate(
        minimum_required_baud,
        standard_baud_rates,
    )
    full_coverage = selected_baud_rate is not None
    recommended_baud_rate = (
        selected_baud_rate
        if selected_baud_rate is not None
        else max(standard_baud_rates)
    )
    timing = calculate_serial_link_timing(recommended_baud_rate)
    wire_budget_ms = timing.sequential_packet_ms + max(0.0, overhead_ms)
    budget_usage_ratio = wire_budget_ms / cycle_period_ms
    remaining_ms = cycle_period_ms - wire_budget_ms
    max_supported_frequency_hz = calculate_link_max_full_coverage_frequency_hz(
        recommended_baud_rate,
        overhead_ms,
        reserve_ratio,
    )
    return UartLinkDesign(
        sample_frequency_hz=float(sample_frequency_hz),
        cycle_period_ms=cycle_period_ms,
        minimum_required_baud=minimum_required_baud,
        selected_baud_rate=selected_baud_rate,
        recommended_baud_rate=int(recommended_baud_rate),
        full_coverage=full_coverage,
        timing=timing,
        wire_budget_ms=wire_budget_ms,
        budget_usage_ratio=budget_usage_ratio,
        remaining_ms=remaining_ms,
        max_supported_frequency_hz=max_supported_frequency_hz,
        overhead_ms=overhead_ms,
        reserve_ratio=reserve_ratio,
    )
