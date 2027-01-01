"""Pure ROS 2 controller_manager and child publish frequency math."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from bw_frequency_app.core.uart_link_math import UartLinkDesign

DEFAULT_JOINT_STATE_BROADCASTER_HZ = 50.0
DEFAULT_DIFFBOT_PUBLISH_RATE_HZ = 50.0
DEFAULT_CMD_VEL_HZ = 50.0
DEFAULT_GPIO_IO_STATUS_HZ = 1.0
DEFAULT_GPIO_POWER_STATUS_HZ = 1.0
DEFAULT_GPIO_SAFETY_STATUS_HZ = 10.0
DEFAULT_GPIO_IMU_STATUS_HZ = 100.0


@dataclass(frozen=True)
class Ros2ControlDesign:
    input_sample_hz: float
    recommended_cm_hz: float
    link_limited: bool
    selected_baud_rate: Optional[int]
    recommended_baud_rate: int
    max_supported_frequency_hz: float
    cycle_period_ms: float
    child_joint_state_odom_cmd_hz: float
    child_gpio_io_hz: float
    child_gpio_power_hz: float
    child_gpio_safety_hz: float
    child_gpio_imu_hz: float
    maximum_child_publish_hz: float


def clamp_rate_to_controller_manager(
    requested_hz: float,
    controller_manager_hz: float,
) -> float:
    """Cap a child publish rate so it cannot exceed the CM update rate."""
    if controller_manager_hz <= 0.0:
        return 0.0
    return min(requested_hz, controller_manager_hz)


def calculate_recommended_cm_rate_hz(
    sample_frequency_hz: float,
    uart_design: UartLinkDesign,
) -> tuple[float, bool]:
    """Return CM rate plus whether the serial link limited the rate."""
    if uart_design.full_coverage:
        return sample_frequency_hz, False
    limited_rate = min(sample_frequency_hz, uart_design.max_supported_frequency_hz)
    return max(0.0, limited_rate), limited_rate + 1e-9 < sample_frequency_hz


def build_ros2_control_design(
    sample_frequency_hz: float,
    uart_design: UartLinkDesign,
) -> Ros2ControlDesign:
    """Build CM update rate and capped child publish-rate recommendations."""
    recommended_cm_hz, link_limited = calculate_recommended_cm_rate_hz(
        sample_frequency_hz,
        uart_design,
    )
    cycle_period_ms = (
        1000.0 / recommended_cm_hz if recommended_cm_hz > 0.0 else 0.0
    )
    child_joint_state_odom_cmd_hz = min(
        DEFAULT_JOINT_STATE_BROADCASTER_HZ,
        DEFAULT_DIFFBOT_PUBLISH_RATE_HZ,
        DEFAULT_CMD_VEL_HZ,
        recommended_cm_hz,
    )
    child_gpio_io_hz = clamp_rate_to_controller_manager(
        DEFAULT_GPIO_IO_STATUS_HZ,
        recommended_cm_hz,
    )
    child_gpio_power_hz = clamp_rate_to_controller_manager(
        DEFAULT_GPIO_POWER_STATUS_HZ,
        recommended_cm_hz,
    )
    child_gpio_safety_hz = clamp_rate_to_controller_manager(
        DEFAULT_GPIO_SAFETY_STATUS_HZ,
        recommended_cm_hz,
    )
    child_gpio_imu_hz = clamp_rate_to_controller_manager(
        DEFAULT_GPIO_IMU_STATUS_HZ,
        recommended_cm_hz,
    )
    maximum_child_publish_hz = max(
        child_joint_state_odom_cmd_hz,
        child_gpio_io_hz,
        child_gpio_power_hz,
        child_gpio_safety_hz,
        child_gpio_imu_hz,
    )
    return Ros2ControlDesign(
        input_sample_hz=float(sample_frequency_hz),
        recommended_cm_hz=recommended_cm_hz,
        link_limited=link_limited,
        selected_baud_rate=uart_design.selected_baud_rate,
        recommended_baud_rate=uart_design.recommended_baud_rate,
        max_supported_frequency_hz=uart_design.max_supported_frequency_hz,
        cycle_period_ms=cycle_period_ms,
        child_joint_state_odom_cmd_hz=child_joint_state_odom_cmd_hz,
        child_gpio_io_hz=child_gpio_io_hz,
        child_gpio_power_hz=child_gpio_power_hz,
        child_gpio_safety_hz=child_gpio_safety_hz,
        child_gpio_imu_hz=child_gpio_imu_hz,
        maximum_child_publish_hz=maximum_child_publish_hz,
    )
