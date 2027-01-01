"""Design controller_manager update rate from STM32 frequency and Protocol 2 timing.

The script evaluates Protocol 2 UART coverage for a requested STM32 firmware
frequency and recommends a controller_manager update rate plus serial baud rate.
Only Python standard-library modules are used.
"""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import asdict, dataclass
from typing import Iterable


BITS_PER_BYTE_8N1 = 10
PC_DATA_BYTES = 32
MCU_DATA_BYTES = 72
SEQUENTIAL_BYTES = PC_DATA_BYTES + MCU_DATA_BYTES
DEFAULT_MCU_HZ = 100.0
DEFAULT_OVERHEAD_MS = 1.0
DEFAULT_RESERVE_RATIO = 0.20
CURRENT_CPP_MAX_BAUD = 921600
STANDARD_BAUDS = (115200, 230400, 460800, 921600)
MIN_TIMEOUT_MS = 2.0
DEFAULT_JOINT_STATE_BROADCASTER_HZ = 50.0
DEFAULT_DIFFBOT_PUBLISH_RATE_HZ = 50.0
DEFAULT_CMD_VEL_HZ = 50.0
DEFAULT_CMD_VEL_TIMEOUT_S = 0.5
DEFAULT_GPIO_IO_STATUS_HZ = 1.0
DEFAULT_GPIO_POWER_STATUS_HZ = 1.0
DEFAULT_GPIO_SAFETY_STATUS_HZ = 10.0
DEFAULT_GPIO_IMU_STATUS_HZ = 100.0
DATA_TIMEOUT_MIN_MS = 3.0
DATA_TIMEOUT_MAX_MS = 5.0
HANDSHAKE_ACK_TIMEOUT_MS = 1000.0


@dataclass(frozen=True)
class WireTiming:
    baud_rate: int
    byte_time_ms: float
    pc_packet_ms: float
    mcu_packet_ms: float
    sequential_packet_ms: float
    max_pc_direction_hz: float
    max_mcu_direction_hz: float


@dataclass(frozen=True)
class DesignResult:
    baud_rate: int
    byte_time_ms: float
    pc_packet_ms: float
    mcu_packet_ms: float
    sequential_packet_ms: float
    max_mcu_direction_hz: float
    max_pc_direction_hz: float
    max_cm_hz: float
    recommended_cm_hz: float
    coverage_ratio: float
    cycle_period_ms: float
    total_used_ms: float
    period_usage_ratio: float
    remaining_ms: float
    full_coverage: bool
    one_way_ok: bool
    suggested_timeout_ms: float
    cpp_mapping_available: bool
    status: str


@dataclass(frozen=True)
class FixedRateResult:
    baud_rate: int
    cycle_period_ms: float
    frames_per_cm_cycle: float
    coverage_ratio: float
    pc_packet_ms: float
    mcu_packet_ms: float
    mcu_wire_per_cycle_ms: float
    total_wire_ms: float
    total_used_ms: float
    period_usage_ratio: float
    remaining_ms: float
    reserve_budget_ms: float
    reserve_remaining_ms: float
    budget_ok: bool
    one_way_ok: bool
    full_coverage: bool
    suggested_timeout_ms: float
    cpp_mapping_available: bool
    status: str


@dataclass(frozen=True)
class ChildFrequencyRecommendation:
    target: str
    topics_or_scope: str
    requested_hz: float
    recommended_hz: float
    controller_manager_max_hz: float
    capped_by_controller_manager: bool


@dataclass(frozen=True)
class TimeoutRecommendation:
    data_timeout_min_ms: float
    data_timeout_max_ms: float
    suggested_data_timeout_ms: float
    handshake_timeout_ms: float
    cmd_vel_timeout_s: float


def calculate_wire_timing(baud_rate: int) -> WireTiming:
    """Return Protocol 2 wire times and one-way capacity for 8N1 UART."""
    byte_time_ms = BITS_PER_BYTE_8N1 * 1000.0 / baud_rate
    pc_packet_ms = PC_DATA_BYTES * byte_time_ms
    mcu_packet_ms = MCU_DATA_BYTES * byte_time_ms
    sequential_ms = SEQUENTIAL_BYTES * byte_time_ms
    return WireTiming(
        baud_rate=baud_rate,
        byte_time_ms=byte_time_ms,
        pc_packet_ms=pc_packet_ms,
        mcu_packet_ms=mcu_packet_ms,
        sequential_packet_ms=sequential_ms,
        max_pc_direction_hz=1000.0 / pc_packet_ms,
        max_mcu_direction_hz=1000.0 / mcu_packet_ms,
    )


def calculate_directional_min_baud(mcu_hz: float, cm_hz: float) -> float:
    """Minimum baud when only one-way packet capacities are considered."""
    mcu_to_pc_baud = MCU_DATA_BYTES * BITS_PER_BYTE_8N1 * mcu_hz
    pc_to_mcu_baud = PC_DATA_BYTES * BITS_PER_BYTE_8N1 * cm_hz
    return max(mcu_to_pc_baud, pc_to_mcu_baud)


def calculate_budget_min_baud(
    mcu_hz: float,
    overhead_ms: float,
    reserve_ratio: float,
) -> float:
    """Minimum baud for full 1:1 coverage including ROS/controller budget."""
    cycle_period_ms = 1000.0 / mcu_hz
    usable_wire_ms = (1.0 - reserve_ratio) * cycle_period_ms - overhead_ms
    if usable_wire_ms <= 0.0:
        return math.inf
    sequential_baud = (
        SEQUENTIAL_BYTES * BITS_PER_BYTE_8N1 * 1000.0 / usable_wire_ms
    )
    directional_baud = calculate_directional_min_baud(mcu_hz, mcu_hz)
    return max(sequential_baud, directional_baud)


def select_standard_baud(min_baud: float, standard_bauds: Iterable[int]) -> int | None:
    """Pick the smallest standard baud that is at least min_baud."""
    for baud_rate in sorted(standard_bauds):
        if baud_rate >= min_baud:
            return baud_rate
    return None


def calculate_budget_min_baud_for_fixed_rates(
    mcu_hz: float,
    cm_hz: float,
    overhead_ms: float,
    reserve_ratio: float,
) -> float:
    """Minimum baud for fixed mcu_hz and cm_hz including link budget."""
    cycle_period_ms = 1000.0 / cm_hz
    usable_wire_ms = (1.0 - reserve_ratio) * cycle_period_ms - overhead_ms
    if usable_wire_ms <= 0.0:
        return math.inf
    frames_per_cm_cycle = mcu_hz / cm_hz
    bytes_per_cm_cycle = frames_per_cm_cycle * MCU_DATA_BYTES + PC_DATA_BYTES
    sequential_baud = (
        bytes_per_cm_cycle * BITS_PER_BYTE_8N1 * 1000.0 / usable_wire_ms
    )
    directional_baud = calculate_directional_min_baud(mcu_hz, cm_hz)
    return max(sequential_baud, directional_baud)


def choose_controller_rate(
    mcu_hz: float,
    max_cm_hz: float,
) -> tuple[float, float, int]:
    """Choose a CM rate that covers MCU frames 1:1 or by an integer divisor."""
    if max_cm_hz <= 0.0:
        return 0.0, 0.0, 1
    if mcu_hz <= max_cm_hz:
        return mcu_hz, 1.0, 1
    divisor = math.ceil(mcu_hz / max_cm_hz)
    return mcu_hz / divisor, 1.0 / divisor, divisor


def calculate_suggested_timeout_ms(mcu_packet_ms: float, cycle_period_ms: float) -> float:
    """Suggest a per-read timeout that cannot consume a full control cycle."""
    timeout_ms = max(MIN_TIMEOUT_MS, 2.0 * mcu_packet_ms)
    return min(timeout_ms, cycle_period_ms)


def evaluate_baud_design(
    baud_rate: int,
    mcu_hz: float,
    overhead_ms: float,
    reserve_ratio: float,
) -> DesignResult:
    """Evaluate one baud rate and produce the recommended CM rate for it."""
    wire = calculate_wire_timing(baud_rate)
    usable_ratio = 1.0 - reserve_ratio
    mcu_line_fraction = mcu_hz * wire.mcu_packet_ms / 1000.0
    remaining_fraction = usable_ratio - mcu_line_fraction
    pc_budget_ms = wire.pc_packet_ms + overhead_ms
    if remaining_fraction <= 0.0 or pc_budget_ms <= 0.0:
        max_cm_hz = 0.0
    else:
        max_cm_hz = remaining_fraction * 1000.0 / pc_budget_ms
    recommended_cm_hz, coverage_ratio, _ = choose_controller_rate(mcu_hz, max_cm_hz)
    one_way_ok = mcu_hz <= wire.max_mcu_direction_hz + 1e-9

    if recommended_cm_hz <= 0.0:
        cycle_period_ms = 0.0
        total_used_ms = 0.0
        usage_ratio = 1.0
        remaining_ms = 0.0
        suggested_timeout_ms = 0.0
        full_coverage = False
        status = "IMPOSSIBLE_ONE_WAY"
    else:
        cycle_period_ms = 1000.0 / recommended_cm_hz
        frames_per_cm_cycle = mcu_hz / recommended_cm_hz
        mcu_wire_per_cycle_ms = frames_per_cm_cycle * wire.mcu_packet_ms
        total_used_ms = mcu_wire_per_cycle_ms + wire.pc_packet_ms + overhead_ms
        usage_ratio = total_used_ms / cycle_period_ms
        remaining_ms = cycle_period_ms - total_used_ms
        suggested_timeout_ms = calculate_suggested_timeout_ms(
            wire.mcu_packet_ms,
            cycle_period_ms,
        )
        full_coverage = coverage_ratio >= 1.0 - 1e-9
        if not one_way_ok:
            status = "IMPOSSIBLE_ONE_WAY"
        elif full_coverage:
            status = "FULL_COVERAGE"
        else:
            status = "PARTIAL_COVERAGE"

    return DesignResult(
        baud_rate=baud_rate,
        byte_time_ms=wire.byte_time_ms,
        pc_packet_ms=wire.pc_packet_ms,
        mcu_packet_ms=wire.mcu_packet_ms,
        sequential_packet_ms=wire.sequential_packet_ms,
        max_mcu_direction_hz=wire.max_mcu_direction_hz,
        max_pc_direction_hz=wire.max_pc_direction_hz,
        max_cm_hz=max_cm_hz,
        recommended_cm_hz=recommended_cm_hz,
        coverage_ratio=coverage_ratio,
        cycle_period_ms=cycle_period_ms,
        total_used_ms=total_used_ms,
        period_usage_ratio=usage_ratio,
        remaining_ms=remaining_ms,
        full_coverage=full_coverage,
        one_way_ok=one_way_ok,
        suggested_timeout_ms=suggested_timeout_ms,
        cpp_mapping_available=baud_rate <= CURRENT_CPP_MAX_BAUD,
        status=status,
    )


def evaluate_fixed_cm_baud(
    baud_rate: int,
    mcu_hz: float,
    cm_hz: float,
    overhead_ms: float,
    reserve_ratio: float,
) -> FixedRateResult:
    """Evaluate a fixed controller_manager rate against one baud rate."""
    wire = calculate_wire_timing(baud_rate)
    cycle_period_ms = 1000.0 / cm_hz
    frames_per_cm_cycle = mcu_hz / cm_hz
    coverage_ratio = min(1.0, cm_hz / mcu_hz)
    mcu_wire_per_cycle_ms = frames_per_cm_cycle * wire.mcu_packet_ms
    total_wire_ms = mcu_wire_per_cycle_ms + wire.pc_packet_ms
    total_used_ms = total_wire_ms + overhead_ms
    usage_ratio = total_used_ms / cycle_period_ms
    remaining_ms = cycle_period_ms - total_used_ms
    reserve_budget_ms = (1.0 - reserve_ratio) * cycle_period_ms
    reserve_remaining_ms = reserve_budget_ms - total_used_ms
    budget_ok = reserve_remaining_ms >= -1e-9
    one_way_ok = (
        mcu_hz <= wire.max_mcu_direction_hz + 1e-9
        and cm_hz <= wire.max_pc_direction_hz + 1e-9
    )
    full_coverage = abs(cm_hz - mcu_hz) <= 1e-9

    if not one_way_ok:
        status = "IMPOSSIBLE_ONE_WAY"
    elif cm_hz > mcu_hz + 1e-9:
        status = "CM_FASTER_THAN_MCU"
    elif not budget_ok:
        status = "OVER_BUDGET"
    elif full_coverage:
        status = "FULL_COVERAGE"
    else:
        status = "PARTIAL_FEASIBLE"

    return FixedRateResult(
        baud_rate=baud_rate,
        cycle_period_ms=cycle_period_ms,
        frames_per_cm_cycle=frames_per_cm_cycle,
        coverage_ratio=coverage_ratio,
        pc_packet_ms=wire.pc_packet_ms,
        mcu_packet_ms=wire.mcu_packet_ms,
        mcu_wire_per_cycle_ms=mcu_wire_per_cycle_ms,
        total_wire_ms=total_wire_ms,
        total_used_ms=total_used_ms,
        period_usage_ratio=usage_ratio,
        remaining_ms=remaining_ms,
        reserve_budget_ms=reserve_budget_ms,
        reserve_remaining_ms=reserve_remaining_ms,
        budget_ok=budget_ok,
        one_way_ok=one_way_ok,
        full_coverage=full_coverage,
        suggested_timeout_ms=calculate_suggested_timeout_ms(
            wire.mcu_packet_ms,
            cycle_period_ms,
        ),
        cpp_mapping_available=baud_rate <= CURRENT_CPP_MAX_BAUD,
        status=status,
    )


def evaluate_fixed_cm_bauds(
    baud_rates: Iterable[int],
    mcu_hz: float,
    cm_hz: float,
    overhead_ms: float,
    reserve_ratio: float,
) -> list[FixedRateResult]:
    """Evaluate all candidate baud rates for a fixed CM rate."""
    return [
        evaluate_fixed_cm_baud(baud_rate, mcu_hz, cm_hz, overhead_ms, reserve_ratio)
        for baud_rate in sorted(set(baud_rates))
    ]


def choose_fixed_cm_design(
    results: list[FixedRateResult],
    min_baud: float,
) -> FixedRateResult | None:
    """Choose the lowest baud with enough wire and one-way capacity."""
    for result in results:
        if (
            result.baud_rate >= min_baud
            and result.budget_ok
            and result.one_way_ok
            and result.status != "CM_FASTER_THAN_MCU"
        ):
            return result
    return None


def evaluate_all_bauds(
    baud_rates: Iterable[int],
    mcu_hz: float,
    overhead_ms: float,
    reserve_ratio: float,
) -> list[DesignResult]:
    """Evaluate all candidate baud rates in ascending order."""
    return [
        evaluate_baud_design(baud_rate, mcu_hz, overhead_ms, reserve_ratio)
        for baud_rate in sorted(set(baud_rates))
    ]


def choose_recommended_design(
    results: list[DesignResult],
    min_baud: float,
) -> DesignResult | None:
    """Choose the lowest evaluated baud that gives full coverage."""
    for result in results:
        if result.baud_rate >= min_baud and result.full_coverage:
            return result
    return None


def clamp_frequency_to_controller_manager(
    requested_hz: float,
    controller_manager_hz: float,
) -> tuple[float, bool]:
    """Cap a child publish rate so it cannot exceed the controller_manager rate."""
    if controller_manager_hz <= 0.0:
        return 0.0, requested_hz > 0.0
    recommended_hz = min(requested_hz, controller_manager_hz)
    capped_by_controller_manager = requested_hz > controller_manager_hz + 1e-9
    return recommended_hz, capped_by_controller_manager


def build_child_frequency_recommendations(
    controller_manager_hz: float,
) -> list[ChildFrequencyRecommendation]:
    """Build child controller/topic frequency recommendations bounded by CM rate."""
    specs = (
        (
            "joint_state_broadcaster",
            "/joint_states (after topic_tools throttle)",
            DEFAULT_JOINT_STATE_BROADCASTER_HZ,
        ),
        (
            "diffbot_base_controller.publish_rate",
            "/diffbot_base_controller/odom, /tf",
            DEFAULT_DIFFBOT_PUBLISH_RATE_HZ,
        ),
        (
            "cmd_vel input",
            "/cmd_vel (or /diffbot_base_controller/cmd_vel_unstamped)",
            DEFAULT_CMD_VEL_HZ,
        ),
        (
            "gpio_controller IO status",
            "led1-4, gpio1-4, adc1-2 (10 topics)",
            DEFAULT_GPIO_IO_STATUS_HZ,
        ),
        (
            "gpio_controller power status",
            "temperature, volt, ampere (3 topics)",
            DEFAULT_GPIO_POWER_STATUS_HZ,
        ),
        (
            "gpio_controller safety status",
            "estop, shutdown, bump, cliff, ir (5 topics)",
            DEFAULT_GPIO_SAFETY_STATUS_HZ,
        ),
        (
            "gpio_controller IMU status",
            "yaw_velocity, yaw_heading (2 topics)",
            DEFAULT_GPIO_IMU_STATUS_HZ,
        ),
    )
    recommendations: list[ChildFrequencyRecommendation] = []
    for target, scope, requested_hz in specs:
        recommended_hz, capped = clamp_frequency_to_controller_manager(
            requested_hz,
            controller_manager_hz,
        )
        recommendations.append(
            ChildFrequencyRecommendation(
                target=target,
                topics_or_scope=scope,
                requested_hz=requested_hz,
                recommended_hz=recommended_hz,
                controller_manager_max_hz=controller_manager_hz,
                capped_by_controller_manager=capped,
            )
        )
    return recommendations


def build_timeout_recommendations(
    suggested_data_timeout_ms: float,
) -> TimeoutRecommendation:
    """Separate data-read timeout from handshake ACK timeout."""
    suggested_data_timeout_ms = min(
        DATA_TIMEOUT_MAX_MS,
        max(0.0, suggested_data_timeout_ms),
    )
    return TimeoutRecommendation(
        data_timeout_min_ms=DATA_TIMEOUT_MIN_MS,
        data_timeout_max_ms=DATA_TIMEOUT_MAX_MS,
        suggested_data_timeout_ms=suggested_data_timeout_ms,
        handshake_timeout_ms=HANDSHAKE_ACK_TIMEOUT_MS,
        cmd_vel_timeout_s=DEFAULT_CMD_VEL_TIMEOUT_S,
    )


def format_child_frequency_recommendations(
    controller_manager_hz: float,
) -> list[str]:
    """Format child node/topic frequency recommendations."""
    lines: list[str] = []
    lines.append("Controller Child / Topic Frequency Recommendations")
    lines.append("-" * 78)
    for recommendation in build_child_frequency_recommendations(controller_manager_hz):
        cap_note = ""
        if recommendation.capped_by_controller_manager:
            cap_note = " [capped to CM]"
        lines.append(
            f"  {recommendation.target:<38s} "
            f"requested {recommendation.requested_hz:g} Hz -> "
            f"recommended {recommendation.recommended_hz:g} Hz"
            f"{cap_note}"
        )
        lines.append(f"    {recommendation.topics_or_scope}")
    return lines


def format_timeout_recommendations(suggested_data_timeout_ms: float) -> list[str]:
    """Format data/handshake timeout recommendations."""
    timeout = build_timeout_recommendations(suggested_data_timeout_ms)
    lines: list[str] = []
    lines.append("")
    lines.append("Timeout Recommendations")
    lines.append("-" * 78)
    lines.append(
        f"  Data timeout_ms                 : "
        f"{timeout.data_timeout_min_ms:g}-{timeout.data_timeout_max_ms:g} ms "
        f"(suggested <= {format_number(timeout.suggested_data_timeout_ms, 3)} ms)"
    )
    lines.append(
        f"  Handshake ROM_ACK timeout       : "
        f"{timeout.handshake_timeout_ms:.0f} ms"
    )
    lines.append(f"  cmd_vel_timeout                 : {timeout.cmd_vel_timeout_s:g} s")
    return lines


def format_number(value: float, digits: int = 2) -> str:
    return f"{value:,.{digits}f}"


def format_result_row(result: DesignResult) -> str:
    status = {
        "FULL_COVERAGE": "FULL",
        "PARTIAL_COVERAGE": "PARTIAL",
        "IMPOSSIBLE_ONE_WAY": "IMPOSSIBLE",
    }[result.status]
    coverage = result.coverage_ratio * 100.0
    return (
        f"{result.baud_rate:>8d} "
        f"{result.pc_packet_ms:>8.3f} "
        f"{result.mcu_packet_ms:>8.3f} "
        f"{result.sequential_packet_ms:>9.3f} "
        f"{result.max_cm_hz:>9.1f} "
        f"{result.recommended_cm_hz:>9.2f} "
        f"{coverage:>7.1f}% "
        f"{status:>10s}"
    )


def format_report(
    mcu_hz: float,
    tx_hz: float,
    overhead_ms: float,
    reserve_ratio: float,
    results: list[DesignResult],
    selected: DesignResult,
    min_baud: float,
    recommended_standard: int | None,
) -> str:
    lines: list[str] = []
    lines.append("STM32 -> ROS 2 controller_manager Frequency Design")
    lines.append("=" * 78)
    lines.append("Inputs")
    lines.append(f"  STM32 firmware/control rate    : {format_number(mcu_hz)} Hz")
    lines.append(f"  STM32 Protocol 2 TX rate       : {format_number(tx_hz)} Hz")
    lines.append(f"  Protocol 2 frame period        : {format_number(1000.0 / tx_hz, 3)} ms")
    lines.append(f"  Protocol 2 PC_DATA             : {PC_DATA_BYTES} bytes")
    lines.append(f"  Protocol 2 MCU_DATA            : {MCU_DATA_BYTES} bytes")
    lines.append(f"  Controller/ROS overhead/cycle  : {format_number(overhead_ms, 3)} ms")
    lines.append(f"  Reserved cycle fraction        : {reserve_ratio * 100.0:.1f}%")
    lines.append(f"  Current C++ supported max baud : {CURRENT_CPP_MAX_BAUD} bps")
    lines.append("")
    lines.append("Protocol 2 Timing and Coverage Table")
    lines.append("-" * 78)
    header = (
        f"{'Baud':>8s} {'PC(ms)':>8s} {'MCU(ms)':>8s} "
        f"{'Seq(ms)':>9s} {'MaxCM':>9s} {'RecCM':>9s} "
        f"{'Cover':>8s} {'Status':>10s}"
    )
    lines.append(header)
    lines.append("-" * 78)
    for result in results:
        marker = "*" if result.baud_rate == selected.baud_rate else " "
        lines.append(f"{marker}{format_result_row(result)[1:]}")
    lines.append("  * = selected design")
    lines.append("")
    lines.append("Baud requirement for 1:1 coverage")
    if math.isinf(min_baud):
        lines.append("  Budget impossible: overhead alone exceeds usable cycle time.")
    else:
        lines.append(f"  Minimum baud from budget       : {format_number(min_baud, 1)} bps")
        std_text = f"{recommended_standard} bps" if recommended_standard else "none in standard list"
        lines.append(f"  Next standard baud             : {std_text}")
    lines.append("")
    lines.append("Selected Design")
    lines.append("-" * 78)
    lines.append(f"  Baud rate                      : {selected.baud_rate} bps")
    if selected.recommended_cm_hz <= 0.0:
        lines.append("  controller_manager update rate : N/A (link cannot carry MCU stream)")
    else:
        lines.append(
            f"  controller_manager update rate : {format_number(selected.recommended_cm_hz)} Hz"
        )
        lines.append(f"  CM cycle period                : {format_number(selected.cycle_period_ms, 3)} ms")
    lines.append(
        f"  Protocol 2 coverage            : {selected.coverage_ratio * 100.0:.1f}% "
        f"(1 MCU frame per CM cycle at 100%)"
    )
    lines.append(
        f"  Sequential wire time           : {format_number(selected.sequential_packet_ms, 3)} ms "
        f"(MCU {format_number(selected.mcu_packet_ms, 3)} + PC {format_number(selected.pc_packet_ms, 3)})"
    )
    lines.append(
        f"  Total budget used              : {format_number(selected.total_used_ms, 3)} ms "
        f"({selected.period_usage_ratio * 100.0:.1f}% of period)"
    )
    lines.append(
        f"  Remaining slack                : {format_number(selected.remaining_ms, 3)} ms "
        f"({(1.0 - selected.period_usage_ratio) * 100.0:.1f}%)"
    )
    lines.append(
        f"  MCU -> PC one-way capacity     : {format_number(selected.max_mcu_direction_hz, 1)} Hz max, "
        f"load {tx_hz / selected.max_mcu_direction_hz * 100.0:.1f}%"
    )
    lines.append(
        f"  PC -> MCU one-way capacity     : {format_number(selected.max_pc_direction_hz, 1)} Hz max, "
        f"load {selected.recommended_cm_hz / selected.max_pc_direction_hz * 100.0:.1f}%"
    )
    if selected.cycle_period_ms > 0.0:
        lines.append(
            f"  Suggested data read timeout    : <= {format_number(selected.suggested_timeout_ms, 3)} ms "
            f"(1000 ms is {1000.0 / selected.cycle_period_ms:.0f} cycles)"
        )
    else:
        lines.append("  Suggested data read timeout    : N/A (no valid CM rate)")
    lines.append(f"  Status                         : {selected.status}")
    lines.append("")
    lines.extend(format_child_frequency_recommendations(selected.recommended_cm_hz))
    lines.extend(format_timeout_recommendations(selected.suggested_timeout_ms))

    warnings = build_warnings(selected, tx_hz, mcu_hz)
    if warnings:
        lines.append("")
        lines.append("Warnings / Required Changes")
        for warning in warnings:
            lines.append(f"  - {warning}")
    return "\n".join(lines)


def build_warnings(
    selected: DesignResult,
    tx_hz: float,
    control_hz: float,
) -> list[str]:
    warnings: list[str] = []
    if not selected.full_coverage:
        if selected.recommended_cm_hz > 0.0:
            warnings.append(
                f"Selected baud gives only {selected.coverage_ratio * 100.0:.1f}% coverage; "
                f"fallback CM rate is {selected.recommended_cm_hz:.2f} Hz, "
                f"not {tx_hz:.2f} Hz."
            )
        else:
            warnings.append(
                "Selected baud cannot carry the MCU stream at all; "
                "no valid controller_manager rate is available."
            )
    if not selected.one_way_ok:
        warnings.append(
            "MCU_DATA cannot fit in one CM period at this baud; increase baud rate."
        )
    if not selected.cpp_mapping_available:
        warnings.append(
            f"Add {selected.baud_rate} bps mapping to convert_baud_rate() in "
            "hardware/include/stm32f4_system_interface_gpio/stm32_comms.hpp; "
            f"current code supports up to {CURRENT_CPP_MAX_BAUD} bps."
        )
    if selected.recommended_cm_hz <= 0.0:
        warnings.append("No valid controller_manager rate can be recommended.")
    if 0.0 < selected.suggested_timeout_ms < selected.mcu_packet_ms:
        warnings.append("Suggested timeout is shorter than one MCU frame; verify timing.")
    warnings.append(
        f"Confirm STM32 control loop/PID runs at {control_hz:g} Hz, Protocol 2 "
        f"transmit runs at {tx_hz:g} Hz, and 2 s timeout ticks use the control "
        f"rate (2 s * {control_hz:g} Hz)."
    )
    return warnings


def format_fixed_result_row(result: FixedRateResult) -> str:
    status = {
        "FULL_COVERAGE": "FULL",
        "PARTIAL_FEASIBLE": "PARTIAL",
        "OVER_BUDGET": "OVER_BUDGET",
        "IMPOSSIBLE_ONE_WAY": "IMPOSSIBLE",
        "CM_FASTER_THAN_MCU": "CM_TOO_FAST",
    }[result.status]
    return (
        f"{result.baud_rate:>8d} "
        f"{result.frames_per_cm_cycle:>7.2f} "
        f"{result.mcu_wire_per_cycle_ms:>7.3f} "
        f"{result.total_used_ms:>8.3f} "
        f"{result.period_usage_ratio * 100.0:>7.1f}% "
        f"{result.remaining_ms:>8.3f} "
        f"{result.coverage_ratio * 100.0:>6.1f}% "
        f"{status:>11s}"
    )


def build_fixed_warnings(
    selected: FixedRateResult,
    mcu_hz: float,
    tx_hz: float,
    cm_hz: float,
) -> list[str]:
    warnings: list[str] = []
    if selected.status == "IMPOSSIBLE_ONE_WAY":
        warnings.append("One-way UART capacity cannot carry the requested packet rates.")
    if selected.status == "OVER_BUDGET":
        warnings.append(
            f"Usable cycle budget exceeded by {abs(selected.reserve_remaining_ms):.3f} ms: "
            f"{selected.total_used_ms:.3f} ms used vs "
            f"{selected.reserve_budget_ms:.3f} ms usable "
            f"(after reserve); raise baud rate, lower overhead, or lower MCU rate."
        )
    if selected.status == "CM_FASTER_THAN_MCU":
        warnings.append(
            "CM rate is faster than MCU rate; the same MCU frame may be read repeatedly."
        )
    if selected.coverage_ratio < 1.0 - 1e-9:
        warnings.append(
            f"Protocol 2 frame coverage is {selected.coverage_ratio * 100.0:.1f}%; "
            f"{selected.frames_per_cm_cycle:.2f} MCU frames arrive per CM cycle and "
            "only one is consumed by each read() call."
        )
        warnings.append(
            "Use latest-frame-only parsing (drop older frames) to prevent backlog/stale data."
        )
    if not selected.cpp_mapping_available:
        warnings.append(
            f"Add {selected.baud_rate} bps mapping to convert_baud_rate() in "
            "hardware/include/stm32f4_system_interface_gpio/stm32_comms.hpp; "
            f"current code supports up to {CURRENT_CPP_MAX_BAUD} bps."
        )
    warnings.append(
        f"Confirm STM32 control loop/PID runs at {mcu_hz:g} Hz, Protocol 2 "
        f"transmit runs at {tx_hz:g} Hz, and 2 s timeout ticks use the control "
        f"rate (2 s * {mcu_hz:g} Hz)."
    )
    return warnings


def format_fixed_report(
    mcu_hz: float,
    tx_hz: float,
    cm_hz: float,
    overhead_ms: float,
    reserve_ratio: float,
    results: list[FixedRateResult],
    selected: FixedRateResult,
    min_baud: float,
    recommended_standard: int | None,
) -> str:
    lines: list[str] = []
    lines.append("STM32 -> ROS 2 controller_manager Fixed-Rate Feasibility")
    lines.append("=" * 78)
    lines.append("Inputs")
    lines.append(f"  STM32 firmware/control rate    : {format_number(mcu_hz)} Hz")
    lines.append(f"  STM32 Protocol 2 TX rate       : {format_number(tx_hz)} Hz")
    lines.append(f"  Requested CM update rate       : {format_number(cm_hz)} Hz")
    lines.append(f"  CM cycle period                : {format_number(1000.0 / cm_hz, 3)} ms")
    lines.append(f"  MCU frames per CM cycle        : {tx_hz / cm_hz:.3f}")
    lines.append(f"  Controller/ROS overhead/cycle  : {format_number(overhead_ms, 3)} ms")
    lines.append(f"  Reserved cycle fraction        : {reserve_ratio * 100.0:.1f}%")
    lines.append("")
    lines.append("Fixed-Rate Timing and Coverage Table")
    lines.append("-" * 78)
    lines.append(
        f"{'Baud':>8s} {'MCU/CM':>7s} {'MCU(ms)':>7s} "
        f"{'Total(ms)':>8s} {'Usage':>8s} {'Slack(ms)':>8s} "
        f"{'Cover':>7s} {'Status':>11s}"
    )
    lines.append("-" * 78)
    for result in results:
        marker = "*" if result.baud_rate == selected.baud_rate else " "
        lines.append(f"{marker}{format_fixed_result_row(result)[1:]}")
    lines.append("  * = selected baud")
    lines.append("")
    lines.append("Baud requirement for requested fixed rate")
    if math.isinf(min_baud):
        lines.append("  Budget impossible: overhead alone exceeds usable cycle time.")
    else:
        lines.append(f"  Minimum baud from budget       : {format_number(min_baud, 1)} bps")
        std_text = (
            f"{recommended_standard} bps"
            if recommended_standard
            else "none in standard list"
        )
        lines.append(f"  Next standard baud             : {std_text}")
    lines.append("")
    lines.append("Selected Design")
    lines.append("-" * 78)
    lines.append(f"  Baud rate                      : {selected.baud_rate} bps")
    lines.append(f"  controller_manager rate        : {format_number(cm_hz)} Hz")
    lines.append(
        f"  Protocol 2 coverage            : {selected.coverage_ratio * 100.0:.1f}% "
        f"({selected.frames_per_cm_cycle:.2f} MCU frames per CM cycle)"
    )
    lines.append(
        f"  MCU wire per CM cycle          : {format_number(selected.mcu_wire_per_cycle_ms, 3)} ms "
        f"({selected.frames_per_cm_cycle:.2f} x {format_number(selected.mcu_packet_ms, 3)})"
    )
    lines.append(f"  PC wire per CM cycle           : {format_number(selected.pc_packet_ms, 3)} ms")
    lines.append(
        f"  Total budget used              : {format_number(selected.total_used_ms, 3)} ms "
        f"({selected.period_usage_ratio * 100.0:.1f}% of period)"
    )
    lines.append(
        f"  Remaining time (wire+overhead) : {format_number(selected.remaining_ms, 3)} ms "
        f"({(1.0 - selected.period_usage_ratio) * 100.0:.1f}%)"
    )
    lines.append(
        f"  Usable budget after reserve    : {format_number(selected.reserve_budget_ms, 3)} ms"
    )
    lines.append(
        f"  Reserve budget remaining       : {format_number(selected.reserve_remaining_ms, 3)} ms"
    )
    lines.append(
        f"  Suggested data read timeout    : <= {format_number(selected.suggested_timeout_ms, 3)} ms"
    )
    lines.append(f"  Status                         : {selected.status}")
    lines.append("")
    lines.extend(format_child_frequency_recommendations(cm_hz))
    lines.extend(format_timeout_recommendations(selected.suggested_timeout_ms))
    warnings = build_fixed_warnings(selected, mcu_hz, tx_hz, cm_hz)
    if warnings:
        lines.append("")
        lines.append("Warnings / Required Changes")
        for warning in warnings:
            lines.append(f"  - {warning}")
    return "\n".join(lines)


def validate_arguments(args: argparse.Namespace) -> None:
    if args.mcu_hz <= 0.0:
        raise ValueError("--mcu-hz must be greater than zero")
    if args.overhead_ms < 0.0:
        raise ValueError("--overhead-ms must not be negative")
    if not 0.0 <= args.reserve < 1.0:
        raise ValueError("--reserve must be in [0, 1)")
    if args.baud is not None and args.baud <= 0:
        raise ValueError("--baud must be greater than zero")
    if args.cm_hz is not None and args.cm_hz <= 0.0:
        raise ValueError("--cm-hz must be greater than zero")
    if args.tx_hz is not None and args.tx_hz <= 0.0:
        raise ValueError("--tx-hz must be greater than zero")


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Design controller_manager update rate for Protocol 2 MCU streaming."
    )
    parser.add_argument(
        "--mcu-hz",
        type=float,
        default=DEFAULT_MCU_HZ,
        help=f"STM32 firmware/streaming frequency in Hz (default: {DEFAULT_MCU_HZ:g})",
    )
    parser.add_argument(
        "--tx-hz",
        type=float,
        default=None,
        help=(
            "STM32 Protocol 2 telemetry TX frequency in Hz (default: same as "
            "--mcu-hz). Set lower than --mcu-hz to model TX decimation so "
            "dropped frames are not sent over UART."
        ),
    )
    parser.add_argument(
        "--baud",
        type=int,
        default=None,
        help="Evaluate a specific baud rate; otherwise choose the lowest feasible standard baud.",
    )
    parser.add_argument(
        "--cm-hz",
        type=float,
        default=None,
        help="Evaluate a fixed controller_manager update rate instead of auto-recommending one.",
    )
    parser.add_argument(
        "--overhead-ms",
        type=float,
        default=DEFAULT_OVERHEAD_MS,
        help=f"Assumed controller/ROS/DDS overhead per cycle in ms (default: {DEFAULT_OVERHEAD_MS:g})",
    )
    parser.add_argument(
        "--reserve",
        type=float,
        default=DEFAULT_RESERVE_RATIO,
        help=f"Reserved fraction of CM period for jitter (default: {DEFAULT_RESERVE_RATIO:g})",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print machine-readable JSON instead of the text report.",
    )
    return parser.parse_args()


def build_json_output(
    mcu_hz: float,
    tx_hz: float,
    overhead_ms: float,
    reserve_ratio: float,
    min_baud: float,
    recommended_standard: int | None,
    results: list[DesignResult],
    selected: DesignResult,
) -> str:
    payload = {
        "inputs": {
            "mcu_hz": mcu_hz,
            "tx_hz": tx_hz,
            "overhead_ms": overhead_ms,
            "reserve_ratio": reserve_ratio,
            "pc_data_bytes": PC_DATA_BYTES,
            "mcu_data_bytes": MCU_DATA_BYTES,
            "current_cpp_max_baud": CURRENT_CPP_MAX_BAUD,
        },
        "minimum_baud_for_full_coverage": None if math.isinf(min_baud) else min_baud,
        "recommended_standard_baud": recommended_standard,
        "selected": asdict(selected),
        "candidates": [asdict(result) for result in results],
        "child_frequency_recommendations": [
            asdict(recommendation)
            for recommendation in build_child_frequency_recommendations(
                selected.recommended_cm_hz
            )
        ],
        "timeout_recommendations": asdict(
            build_timeout_recommendations(selected.suggested_timeout_ms)
        ),
        "warnings": build_warnings(selected, tx_hz, mcu_hz),
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def run_fixed_cm_mode(
    args: argparse.Namespace,
    candidates: set[int],
    tx_hz: float,
) -> int:
    results = evaluate_fixed_cm_bauds(
        candidates,
        tx_hz,
        args.cm_hz,
        args.overhead_ms,
        args.reserve,
    )
    min_baud = calculate_budget_min_baud_for_fixed_rates(
        tx_hz,
        args.cm_hz,
        args.overhead_ms,
        args.reserve,
    )
    recommended_standard = select_standard_baud(min_baud, STANDARD_BAUDS)
    recommended = choose_fixed_cm_design(results, min_baud)
    if args.baud is not None:
        selected = next(result for result in results if result.baud_rate == args.baud)
    elif recommended is not None:
        selected = recommended
    else:
        selected = results[-1]

    if args.json:
        payload = {
            "inputs": {
                "mcu_hz": args.mcu_hz,
                "tx_hz": tx_hz,
                "cm_hz": args.cm_hz,
                "overhead_ms": args.overhead_ms,
                "reserve_ratio": args.reserve,
                "pc_data_bytes": PC_DATA_BYTES,
                "mcu_data_bytes": MCU_DATA_BYTES,
                "current_cpp_max_baud": CURRENT_CPP_MAX_BAUD,
            },
            "minimum_baud_for_fixed_rate": (
                None if math.isinf(min_baud) else min_baud
            ),
            "recommended_standard_baud": recommended_standard,
            "selected": asdict(selected),
            "candidates": [asdict(result) for result in results],
            "child_frequency_recommendations": [
                asdict(recommendation)
                for recommendation in build_child_frequency_recommendations(args.cm_hz)
            ],
            "timeout_recommendations": asdict(
                build_timeout_recommendations(selected.suggested_timeout_ms)
            ),
            "warnings": build_fixed_warnings(
                selected,
                args.mcu_hz,
                tx_hz,
                args.cm_hz,
            ),
        }
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print(
            format_fixed_report(
                args.mcu_hz,
                tx_hz,
                args.cm_hz,
                args.overhead_ms,
                args.reserve,
                results,
                selected,
                min_baud,
                recommended_standard,
            )
        )
    return 0


def main() -> int:
    args = parse_arguments()
    try:
        validate_arguments(args)
    except ValueError as error:
        print(f"Error: {error}")
        return 2

    candidates = set(STANDARD_BAUDS)
    if args.baud is not None:
        candidates.add(args.baud)
    tx_hz = args.tx_hz if args.tx_hz is not None else args.mcu_hz
    if args.cm_hz is not None:
        return run_fixed_cm_mode(args, candidates, tx_hz)
    results = evaluate_all_bauds(
        candidates,
        tx_hz,
        args.overhead_ms,
        args.reserve,
    )
    min_baud = calculate_budget_min_baud(
        tx_hz,
        args.overhead_ms,
        args.reserve,
    )
    recommended_standard = select_standard_baud(min_baud, STANDARD_BAUDS)
    recommended = choose_recommended_design(results, min_baud)
    if args.baud is not None:
        selected = next(result for result in results if result.baud_rate == args.baud)
    elif recommended is not None:
        selected = recommended
    else:
        selected = results[-1]

    if args.json:
        print(
            build_json_output(
                args.mcu_hz,
                tx_hz,
                args.overhead_ms,
                args.reserve,
                min_baud,
                recommended_standard,
                results,
                selected,
            )
        )
    else:
        print(
            format_report(
                args.mcu_hz,
                tx_hz,
                args.overhead_ms,
                args.reserve,
                results,
                selected,
                min_baud,
                recommended_standard,
            )
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
