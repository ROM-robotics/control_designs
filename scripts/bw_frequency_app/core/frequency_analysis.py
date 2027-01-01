"""High-level tab table analyses combining math and readable text."""

from __future__ import annotations

import math
from typing import Dict, Tuple

from bw_frequency_app.core.frequency_formatting import (
    format_data_rate_kbps,
    format_frequency_hz,
    format_frequency_range_hz,
    format_period_ms,
)
from bw_frequency_app.core.frequency_math import (
    calculate_debug_log_frequency_targets_hz,
    calculate_motor_bandwidth_hz_from_tau_ms,
    calculate_period_ms_from_frequency_hz,
    calculate_sampling_frequency_range_hz,
)
from bw_frequency_app.core.ros2_control_frequency_math import (
    build_ros2_control_design,
)
from bw_frequency_app.core.uart_link_math import build_uart_link_design

TableRow = Dict[str, str]
TableRows = Tuple[TableRow, ...]


def make_table_row(
    label: str,
    value: str,
    note: str,
    tone: str = "normal",
) -> TableRow:
    return {"label": label, "value": value, "note": note, "tone": tone}


def format_required_baud_text(minimum_required_baud: float) -> str:
    if not math.isfinite(minimum_required_baud):
        return "Not feasible"
    return format_data_rate_kbps(minimum_required_baud)


def build_mcu_table_from_tau_ms(tau_ms: float) -> TableRows:
    """Build the MCU sampling-frequency recommendation table from tau."""
    bandwidth_hz = calculate_motor_bandwidth_hz_from_tau_ms(tau_ms)
    sampling_min_hz, sampling_max_hz = calculate_sampling_frequency_range_hz(
        bandwidth_hz
    )
    _, _, debug_high_res_hz = calculate_debug_log_frequency_targets_hz(
        bandwidth_hz
    )
    minimum_period_ms = calculate_period_ms_from_frequency_hz(sampling_max_hz)
    maximum_period_ms = calculate_period_ms_from_frequency_hz(sampling_min_hz)
    period_range_text = (
        f"{minimum_period_ms:.2f}–{maximum_period_ms:.2f} ms"
    )
    return (
        make_table_row(
            "Motor bandwidth f_BW",
            format_frequency_hz(bandwidth_hz),
            f"τ = {tau_ms:g} ms · f_BW = 1 / (2πτ)",
        ),
        make_table_row(
            "Usable sample frequency",
            format_frequency_range_hz(sampling_min_hz, sampling_max_hz),
            "Choose inside 10×–20× f_BW range",
        ),
        make_table_row(
            "Max sample frequency",
            format_frequency_hz(sampling_max_hz),
            f"20× f_BW · Ts = {format_period_ms(minimum_period_ms)}",
            tone="highlight",
        ),
        make_table_row(
            "Sample period range",
            period_range_text,
            "Ts = 1 / f_s across usable range",
        ),
        make_table_row(
            "Debug log frequency",
            format_frequency_hz(sampling_max_hz),
            f"Recommended 20× · high-res 50× = {format_frequency_hz(debug_high_res_hz)}",
        ),
    )


def build_uart_sample_frequency_row(design) -> TableRow:
    return make_table_row(
        "Sample frequency f_s",
        format_frequency_hz(design.sample_frequency_hz),
        f"Cycle period {format_period_ms(design.cycle_period_ms)} · user input",
    )


def build_uart_required_baud_row(design) -> TableRow:
    if not math.isfinite(design.minimum_required_baud):
        return make_table_row(
            "Required minimum baud",
            "Not feasible",
            "1 ms overhead + 20% reserve exceeds cycle period",
            tone="warning",
        )
    return make_table_row(
        "Required minimum baud",
        format_required_baud_text(design.minimum_required_baud),
        "Protocol 2 32+72 B · 8N1 · 20% reserve + 1 ms",
    )


def build_uart_baud_row(design) -> TableRow:
    if design.full_coverage and design.selected_baud_rate is not None:
        return make_table_row(
            "Recommended baud rate",
            f"{design.recommended_baud_rate} bps",
            (
                f"Lowest standard baud for "
                f"{format_frequency_hz(design.sample_frequency_hz)} · 1:1 coverage"
            ),
            tone="highlight",
        )
    if math.isfinite(design.minimum_required_baud):
        required_text = format_required_baud_text(design.minimum_required_baud)
        note = (
            f"Needs ≥ {required_text} · max standard "
            f"{design.recommended_baud_rate} bps"
        )
    else:
        note = "No standard baud fits · lower sample frequency"
    return make_table_row(
        "Recommended baud rate",
        "— bps",
        note,
        tone="warning",
    )


def build_uart_recommended_control_row(design) -> TableRow:
    if design.full_coverage:
        return make_table_row(
            "Recommended control rate",
            format_frequency_hz(design.sample_frequency_hz),
            "Input fits · full 1:1 coverage",
            tone="highlight",
        )
    return make_table_row(
        "Recommended control rate",
        f"≤ {format_frequency_hz(design.max_supported_frequency_hz)}",
        (
            f"Input {format_frequency_hz(design.sample_frequency_hz)} "
            "exceeds link capacity"
        ),
        tone="warning",
    )


def build_uart_supported_frequency_row(design) -> TableRow:
    max_text = format_frequency_hz(design.max_supported_frequency_hz)
    if design.full_coverage:
        return make_table_row(
            "Max supported frequency",
            max_text,
            f"At {design.recommended_baud_rate} bps · full 1:1 coverage",
        )
    return make_table_row(
        "Max supported frequency",
        max_text,
        f"At {design.recommended_baud_rate} bps · max standard baud",
        tone="warning",
    )


def build_uart_budget_row(design) -> TableRow:
    usage_percent = design.budget_usage_ratio * 100.0
    value_text = f"{usage_percent:.1f}%"
    timing_text = (
        f"{design.wire_budget_ms:.3f} / {design.cycle_period_ms:.3f} ms"
    )
    if design.remaining_ms < 0.0:
        note = f"{timing_text} · over by {-design.remaining_ms:.3f} ms"
        tone = "warning"
    elif not design.full_coverage:
        note = f"{timing_text} · above 80% budget · lower f_s"
        tone = "warning"
    else:
        note = f"{timing_text} · slack {design.remaining_ms:.3f} ms"
        tone = "normal"
    return make_table_row(
        "Cycle budget usage",
        value_text,
        note,
        tone=tone,
    )


def build_uart_timeout_row() -> TableRow:
    return make_table_row(
        "Data timeout / handshake",
        "3–5 ms data",
        "Handshake 1000 ms · read timeout inside cycle",
    )


def build_uart_table_from_sample_frequency_hz(
    sample_frequency_hz: float,
) -> TableRows:
    """Build the Protocol 2 UART/USB recommendation table from f_s."""
    design = build_uart_link_design(sample_frequency_hz)
    return (
        build_uart_sample_frequency_row(design),
        build_uart_required_baud_row(design),
        build_uart_baud_row(design),
        build_uart_recommended_control_row(design),
        build_uart_supported_frequency_row(design),
        build_uart_budget_row(design),
        build_uart_timeout_row(),
    )


def format_child_rate_cap(rate_hz: float) -> str:
    return f"≤ {format_frequency_hz(rate_hz)}"


def build_ros2_controller_row(design, sample_frequency_hz: float) -> TableRow:
    if design.link_limited:
        return make_table_row(
            "Controller update rate",
            f"≤ {format_frequency_hz(design.recommended_cm_hz)}",
            (
                f"Link-limited · input {format_frequency_hz(sample_frequency_hz)} "
                "exceeds capacity"
            ),
            tone="warning",
        )
    return make_table_row(
        "Controller update rate",
        format_frequency_hz(design.recommended_cm_hz),
        (
            "controller_manager.update_rate · cycle "
            f"{format_period_ms(design.cycle_period_ms)}"
        ),
        tone="highlight",
    )


def build_ros2_baud_row(design) -> TableRow:
    if design.link_limited or design.selected_baud_rate is None:
        note = (
            f"Max {format_frequency_hz(design.max_supported_frequency_hz)} at "
            f"{design.recommended_baud_rate} bps · lower f_s"
        )
        return make_table_row(
            "Recommended baud rate",
            "— bps",
            note,
            tone="warning",
        )
    return make_table_row(
        "Recommended baud rate",
        f"{design.recommended_baud_rate} bps",
        (
            f"Supports {format_frequency_hz(design.input_sample_hz)} "
            "· full 1:1 coverage"
        ),
        tone="highlight",
    )


def build_ros2_child_rate_rows(design) -> TableRows:
    return (
        make_table_row(
            "Max child publish rate",
            format_child_rate_cap(design.maximum_child_publish_hz),
            "Highest active child cap · stays ≤ CM rate",
        ),
        make_table_row(
            "JSB / odom / cmd_vel",
            format_child_rate_cap(design.child_joint_state_odom_cmd_hz),
            "joint_state_broadcaster · odometry · cmd_vel",
        ),
        make_table_row(
            "GPIO IO status",
            format_child_rate_cap(design.child_gpio_io_hz),
            "10 topics · io_status_publish_rate_hz · default 1 Hz",
        ),
        make_table_row(
            "GPIO power status",
            format_child_rate_cap(design.child_gpio_power_hz),
            "3 topics · power_status_publish_rate_hz · default 1 Hz",
        ),
        make_table_row(
            "GPIO safety status",
            format_child_rate_cap(design.child_gpio_safety_hz),
            "5 topics · safety_status_publish_rate_hz · default 10 Hz",
        ),
        make_table_row(
            "GPIO IMU status",
            format_child_rate_cap(design.child_gpio_imu_hz),
            "2 topics · imu_status_publish_rate_hz · default 100 Hz",
        ),
    )


def build_ros2_control_table_from_sample_frequency_hz(
    sample_frequency_hz: float,
) -> TableRows:
    """Build the ROS 2 controller and child frequency table from f_s."""
    uart_design = build_uart_link_design(sample_frequency_hz)
    design = build_ros2_control_design(sample_frequency_hz, uart_design)
    return (
        build_ros2_controller_row(design, sample_frequency_hz),
        build_ros2_baud_row(design),
        *build_ros2_child_rate_rows(design),
    )


def build_navigation_table() -> TableRows:
    """Return the fixed outer navigation/path-planning table."""
    return (
        make_table_row(
            "Navigation frequency range",
            format_frequency_range_hz(5.0, 20.0),
            "Fixed outer path-planning / localization guideline",
        ),
        make_table_row(
            "Recommended path rate",
            format_frequency_hz(10.0),
            "Recommended mobile robot navigation rate",
            tone="highlight",
        ),
        make_table_row(
            "Max navigation rate",
            format_frequency_hz(20.0),
            "Practical upper bound for DDS / command smoothing",
        ),
        make_table_row(
            "Controller coupling",
            "≤ CM rate",
            "Child navigation topics stay at or below CM rate",
        ),
    )
