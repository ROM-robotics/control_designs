# $\color{#00c853}{\text{ROS 2 Control Children of controller\_manager — Parameter Update}}$

## $\color{red}{\text{bringup/config/diffbot\_controllers.yaml}}$

### Before

```yaml
controller_manager:
  ros__parameters:
    update_rate: 200  # Hz

    joint_state_broadcaster:
      type: joint_state_broadcaster/JointStateBroadcaster

    diffbot_base_controller:
      type: diff_drive_controller/DiffDriveController

    # ROM ADD
    gpio_controller:
      type: stm32f4_system_interface_gpio/GPIOController
    # ROM END  
```

```yaml
diffbot_base_controller:
  ros__parameters:
    publish_rate: 50.0
```

```yaml
    cmd_vel_timeout: 0.5
```

```yaml
gpio_controller:
  ros__parameters:
    inputs:
     - led1/digital_status
     - led2/digital_status
     - led3/digital_status
     - led4/digital_status
     - gpio1/digital_status
     - gpio2/digital_status
     - gpio3/digital_status
     - gpio4/digital_status
     - adc1/digital_status
     - adc2/digital_status
     - estop/digital_status
     - shutdown/digital_status
     - bump/digital_status
     - temperature/digital_status
     - volt/digital_status
     - ampere/digital_status
     - cliff/digital_status
     - ir/digital_status
     - yaw_velocity/digital_status
     - yaw_heading/digital_status
    outputs:
     - led1/digital_command
     - led2/digital_command
     - led3/digital_command
     - led4/digital_command
     - gpio1/digital_command
     - gpio2/digital_command
     - gpio3/digital_command
     - gpio4/digital_command
     - adc1/digital_command
     - adc2/digital_command
     - estop/digital_command
     - shutdown/digital_command
```

### After

```yaml
controller_manager:
  ros__parameters:
    update_rate: 200  # Hz

    joint_state_broadcaster:
      type: joint_state_broadcaster/JointStateBroadcaster

    diffbot_base_controller:
      type: diff_drive_controller/DiffDriveController

    # ROM ADD
    gpio_controller:
      type: stm32f4_system_interface_gpio/GPIOController
    # ROM END  

joint_state_broadcaster:
  ros__parameters:
    use_local_topics: true
```

```yaml
diffbot_base_controller:
  ros__parameters:
    publish_rate: 50.0  # Hz
```

```yaml
    cmd_vel_timeout: 0.5  # s
```

```yaml
gpio_controller:
  ros__parameters:
    slow_status_publish_rate_hz: 1.0
    safety_status_publish_rate_hz: 10.0
    yaw_status_publish_rate_hz: 100.0
    inputs:
     - led1/digital_status
     - led2/digital_status
     - led3/digital_status
     - led4/digital_status
     - gpio1/digital_status
     - gpio2/digital_status
     - gpio3/digital_status
     - gpio4/digital_status
     - adc1/digital_status
     - adc2/digital_status
     - estop/digital_status
     - shutdown/digital_status
     - bump/digital_status
     - temperature/digital_status
     - volt/digital_status
     - ampere/digital_status
     - cliff/digital_status
     - ir/digital_status
     - yaw_velocity/digital_status
     - yaw_heading/digital_status
    outputs:
     - led1/digital_command
     - led2/digital_command
     - led3/digital_command
     - led4/digital_command
     - gpio1/digital_command
     - gpio2/digital_command
     - gpio3/digital_command
     - gpio4/digital_command
     - adc1/digital_command
     - adc2/digital_command
     - estop/digital_command
     - shutdown/digital_command
```

---

## $\color{red}{\text{bringup/launch/popo.launch.py}}$

### Before

```python
    diffbot_base_controller_spawner = Node(
        package="controller_manager",
        executable="spawner",
        output='both',
        arguments=["diffbot_base_controller", "--controller-manager", "/controller_manager"],
    )
```

```python
    nodes = [
        control_node,
        robot_state_pub_node,
        joint_state_broadcaster_spawner,
        #delay_rviz_after_joint_state_broadcaster_spawner,
        delay_diffbot_base_controller_spawner_after_joint_state_broadcaster_spawner,
        #delay_gpio_after_diffbot_base_controller_spawner,
    ]
```

### After

```python
    diffbot_base_controller_spawner = Node(
        package="controller_manager",
        executable="spawner",
        output='both',
        arguments=["diffbot_base_controller", "--controller-manager", "/controller_manager"],
    )

    joint_state_throttle_node = Node(
        package="topic_tools",
        executable="throttle",
        name="joint_state_throttle",
        arguments=[
            "messages",
            "/joint_state_broadcaster/joint_states",
            "50.0",
            "/joint_states",
        ],
        output="log",
    )
```

```python
    nodes = [
        control_node,
        robot_state_pub_node,
        joint_state_broadcaster_spawner,
        joint_state_throttle_node,
        #delay_rviz_after_joint_state_broadcaster_spawner,
        delay_diffbot_base_controller_spawner_after_joint_state_broadcaster_spawner,
        #delay_gpio_after_diffbot_base_controller_spawner,
    ]
```

---

## $\color{red}{\text{bringup/launch/gpio\_popo.launch.py}}$

### Before

```python
    gpio_controller_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["gpio_controller", "-c", "/controller_manager"],
    )
```

```python
    nodes = [
        control_node,
        robot_state_pub_node,
        joint_state_broadcaster_spawner,
        #delay_rviz_after_joint_state_broadcaster_spawner,
        delay_diffbot_base_controller_spawner_after_joint_state_broadcaster_spawner,
        delay_gpio_after_diffbot_base_controller_spawner,
    ]
```

### After

```python
    gpio_controller_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["gpio_controller", "-c", "/controller_manager"],
    )

    joint_state_throttle_node = Node(
        package="topic_tools",
        executable="throttle",
        name="joint_state_throttle",
        arguments=[
            "messages",
            "/joint_state_broadcaster/joint_states",
            "50.0",
            "/joint_states",
        ],
        output="log",
    )
```

```python
    nodes = [
        control_node,
        robot_state_pub_node,
        joint_state_broadcaster_spawner,
        joint_state_throttle_node,
        #delay_rviz_after_joint_state_broadcaster_spawner,
        delay_diffbot_base_controller_spawner_after_joint_state_broadcaster_spawner,
        delay_gpio_after_diffbot_base_controller_spawner,
    ]
```

---

## $\color{red}{\text{controllers/include/stm32f4\_system\_interface\_gpio/gpio\_controller.hpp}}$

### Before

```cpp
private:
  std::vector<std::string> inputs_;
  std::vector<std::string> outputs_;
```

### After

```cpp
private:
  std::vector<std::string> inputs_;
  std::vector<std::string> outputs_;
  double slow_status_publish_rate_hz_ = 1.0;
  double safety_status_publish_rate_hz_ = 10.0;
  double yaw_status_publish_rate_hz_ = 100.0;
  double slow_status_last_publish_seconds_ = -1.0;
  double safety_status_last_publish_seconds_ = -1.0;
  double yaw_status_last_publish_seconds_ = -1.0;
```

---

## $\color{red}{\text{controllers/gpio\_controller.cpp}}$

### Before

```cpp
#include "stm32f4_system_interface_gpio/gpio_controller.hpp"

#include <string>

namespace stm32f4_system_interface_gpio
{
```

```cpp
    auto_declare<std::vector<std::string>>("inputs", std::vector<std::string>()); // ?
    auto_declare<std::vector<std::string>>("outputs", std::vector<std::string>());
```

```cpp
controller_interface::return_type GPIOController::update(
  const rclcpp::Time & /*time*/, const rclcpp::Duration & /*period*/)
{ 
  RCLCPP_DEBUG(get_node()->get_logger(), "%s: (%f)", state_interfaces_[0].get_name().c_str(), state_interfaces_[0].get_value());
  

  gpio_msg0_.data = static_cast<float>(state_interfaces_[0].get_value());
  gpio_publisher0_->publish(gpio_msg0_);
```

```cpp
  gpio_msg19_.data = static_cast<float>(state_interfaces_[19].get_value());
  gpio_publisher19_->publish(gpio_msg19_);
```

```cpp
    inputs_ = get_node()->get_parameter("inputs").as_string_array();
    outputs_ = get_node()->get_parameter("outputs").as_string_array();

    initMsgs();
```

```cpp
controller_interface::CallbackReturn GPIOController::on_activate(
  const rclcpp_lifecycle::State & /*previous_state*/)
{ // Edited
  return LifecycleNodeInterface::CallbackReturn::SUCCESS;
}
```

### After

```cpp
#include "stm32f4_system_interface_gpio/gpio_controller.hpp"

#include <string>

#include "rclcpp_lifecycle/lifecycle_node.hpp"

namespace stm32f4_system_interface_gpio
{
namespace
{
bool is_periodic_publish_due(
  double now_seconds, double rate_hz, double & last_publish_seconds)
{
  if (rate_hz <= 0.0) {
    return false;
  }
  const double period_seconds = 1.0 / rate_hz;
  if (
    last_publish_seconds < 0.0 || now_seconds < last_publish_seconds ||
    now_seconds - last_publish_seconds >= period_seconds - 1e-9)
  {
    last_publish_seconds = now_seconds;
    return true;
  }
  return false;
}

bool load_positive_rate_parameter(
  rclcpp_lifecycle::LifecycleNode & node,
  const std::string & parameter_name,
  double & destination)
{
  destination = node.get_parameter(parameter_name).as_double();
  if (destination > 0.0) {
    return true;
  }
  RCLCPP_ERROR(
    node.get_logger(),
    "Parameter '%s' must be greater than zero; got %.3f",
    parameter_name.c_str(), destination);
  return false;
}
}  // namespace
```

```cpp
    auto_declare<std::vector<std::string>>("inputs", std::vector<std::string>()); // ?
    auto_declare<std::vector<std::string>>("outputs", std::vector<std::string>());
    auto_declare<double>("slow_status_publish_rate_hz", 1.0);
    auto_declare<double>("safety_status_publish_rate_hz", 10.0);
    auto_declare<double>("yaw_status_publish_rate_hz", 100.0);
```

```cpp
controller_interface::return_type GPIOController::update(
  const rclcpp::Time & time, const rclcpp::Duration & /*period*/)
{ 
  const double now_seconds = time.seconds();
  const bool publish_slow_status = is_periodic_publish_due(
    now_seconds, slow_status_publish_rate_hz_, slow_status_last_publish_seconds_);
  const bool publish_safety_status = is_periodic_publish_due(
    now_seconds, safety_status_publish_rate_hz_, safety_status_last_publish_seconds_);
  const bool publish_yaw_status = is_periodic_publish_due(
    now_seconds, yaw_status_publish_rate_hz_, yaw_status_last_publish_seconds_);

  RCLCPP_DEBUG(get_node()->get_logger(), "%s: (%f)", state_interfaces_[0].get_name().c_str(), state_interfaces_[0].get_value());
  

  if (publish_slow_status) {
    gpio_msg0_.data = static_cast<float>(state_interfaces_[0].get_value());
    gpio_publisher0_->publish(gpio_msg0_);
```

```cpp
  if (publish_safety_status) {
    gpio_msg10_.data = static_cast<float>(state_interfaces_[10].get_value());
    gpio_publisher10_->publish(gpio_msg10_);

    gpio_msg11_.data = static_cast<float>(state_interfaces_[11].get_value());
    gpio_publisher11_->publish(gpio_msg11_);


    gpio_msg12_.data = static_cast<float>(state_interfaces_[12].get_value());
    gpio_publisher12_->publish(gpio_msg12_);

    gpio_msg16_.data = static_cast<float>(state_interfaces_[16].get_value());
    gpio_publisher16_->publish(gpio_msg16_);

    gpio_msg17_.data = static_cast<float>(state_interfaces_[17].get_value());
    gpio_publisher17_->publish(gpio_msg17_);
  }

  if (publish_slow_status) {
    gpio_msg13_.data = static_cast<float>(state_interfaces_[13].get_value());
    gpio_publisher13_->publish(gpio_msg13_);

    gpio_msg14_.data = static_cast<float>(state_interfaces_[14].get_value());
    gpio_publisher14_->publish(gpio_msg14_);

    gpio_msg15_.data = static_cast<float>(state_interfaces_[15].get_value());
    gpio_publisher15_->publish(gpio_msg15_);
  }

  if (publish_yaw_status) {
    gpio_msg18_.data = static_cast<float>(state_interfaces_[18].get_value());
    gpio_publisher18_->publish(gpio_msg18_);

    gpio_msg19_.data = static_cast<float>(state_interfaces_[19].get_value());
    gpio_publisher19_->publish(gpio_msg19_);
  }
```

```cpp
    inputs_ = get_node()->get_parameter("inputs").as_string_array();
    outputs_ = get_node()->get_parameter("outputs").as_string_array();
    if (
      !load_positive_rate_parameter(
        *get_node(), "slow_status_publish_rate_hz", slow_status_publish_rate_hz_) ||
      !load_positive_rate_parameter(
        *get_node(), "safety_status_publish_rate_hz", safety_status_publish_rate_hz_) ||
      !load_positive_rate_parameter(
        *get_node(), "yaw_status_publish_rate_hz", yaw_status_publish_rate_hz_))
    {
      return LifecycleNodeInterface::CallbackReturn::ERROR;
    }
    slow_status_last_publish_seconds_ = -1.0;
    safety_status_last_publish_seconds_ = -1.0;
    yaw_status_last_publish_seconds_ = -1.0;

    initMsgs();
```

```cpp
controller_interface::CallbackReturn GPIOController::on_activate(
  const rclcpp_lifecycle::State & /*previous_state*/)
{ // Edited
  slow_status_last_publish_seconds_ = -1.0;
  safety_status_last_publish_seconds_ = -1.0;
  yaw_status_last_publish_seconds_ = -1.0;
  return LifecycleNodeInterface::CallbackReturn::SUCCESS;
}
```

---

## $\color{red}{\text{description/ros2\_control/diffbot.ros2\_control.xacro}}$

### Before

```xml
        <param name="left_wheel_name">left_wheel_joint</param>
        <param name="right_wheel_name">right_wheel_joint</param>
        <param name="device">/dev/ROBOTCOM</param>
        <param name="baud_rate">460800</param>
        <param name="timeout_ms">3</param>
        <param name="enc_counts_per_rev">4096</param>
```

### After

```xml
        <param name="left_wheel_name">left_wheel_joint</param>
        <param name="right_wheel_name">right_wheel_joint</param>
        <param name="device">/dev/ROBOTCOM</param>
        <param name="baud_rate">460800</param>
        <param name="timeout_ms">3</param>
        <param name="handshake_timeout_ms">1000</param>
        <param name="enc_counts_per_rev">4096</param>
```

---

## $\color{red}{\text{description/ros2\_control/diffbot.ros2\_control.xacro.bk}}$

### Before

```xml
        <param name="left_wheel_name">left_wheel_joint</param>
        <param name="right_wheel_name">right_wheel_joint</param>
        <param name="loop_rate">10</param>
        <param name="device">/dev/ROBOTCOM</param>
        <!-- <param name="device">/dev/ttyUSB0</param> -->
        <!-- <param name="device">/dev/ttyACM0</param> -->
        <param name="baud_rate">115200</param>
        <param name="timeout_ms">1000</param>
        <param name="enc_counts_per_rev">4096</param>
        <param name="pid_p">20</param>
        <param name="pid_d">12</param>
        <param name="pid_i">0</param>
        <param name="pid_o">50</param>
```

### After

```xml
        <param name="left_wheel_name">left_wheel_joint</param>
        <param name="right_wheel_name">right_wheel_joint</param>
        <param name="device">/dev/ROBOTCOM</param>
        <param name="baud_rate">460800</param>
        <param name="timeout_ms">3</param>
        <param name="handshake_timeout_ms">1000</param>
        <param name="enc_counts_per_rev">4096</param>
```

---

## $\color{red}{\text{hardware/include/stm32f4\_system\_interface\_gpio/diffbot\_system.hpp}}$

### Before

```cpp
struct Config
{
  std::string left_wheel_name = "";
  std::string right_wheel_name = "";
  std::string device = "";
  int baud_rate = 0;
  int timeout_ms = 0;
  int enc_counts_per_rev = 0;
};
```

### After

```cpp
struct Config
{
  std::string left_wheel_name = "";
  std::string right_wheel_name = "";
  std::string device = "";
  int baud_rate = 0;
  int timeout_ms = 0;
  int handshake_timeout_ms = 0;
  int enc_counts_per_rev = 0;
};
```

---

## $\color{red}{\text{hardware/diffbot\_system.cpp}}$

### Before

```cpp
  cfg_.device = info_.hardware_parameters["device"];
  cfg_.baud_rate = std::stoi(info_.hardware_parameters["baud_rate"]);
  cfg_.timeout_ms = std::stoi(info_.hardware_parameters["timeout_ms"]);
  cfg_.enc_counts_per_rev = std::stoi(info_.hardware_parameters["enc_counts_per_rev"]);
```

```cpp
    comms_.connect(cfg_.device, cfg_.baud_rate, cfg_.timeout_ms);
```

### After

```cpp
  cfg_.device = info_.hardware_parameters["device"];
  cfg_.baud_rate = std::stoi(info_.hardware_parameters["baud_rate"]);
  cfg_.timeout_ms = std::stoi(info_.hardware_parameters["timeout_ms"]);
  cfg_.handshake_timeout_ms = std::stoi(info_.hardware_parameters["handshake_timeout_ms"]);
  cfg_.enc_counts_per_rev = std::stoi(info_.hardware_parameters["enc_counts_per_rev"]);
```

```cpp
    comms_.connect(
      cfg_.device, cfg_.baud_rate, cfg_.timeout_ms, cfg_.handshake_timeout_ms);
```

---

## $\color{red}{\text{hardware/include/stm32f4\_system\_interface\_gpio/stm32\_comms.hpp}}$

### Before

```cpp
  void connect(const std::string &serial_device, int32_t baud_rate, int32_t timeout_ms)
  {  
    timeout_ms_ = timeout_ms;
    serial_conn_.Open(serial_device);
    serial_conn_.SetBaudRate(convert_baud_rate(baud_rate));
  }
```

```cpp
      // Responses end with \r\n so we will read up to (and including) the \n.
      serial_conn_.ReadLine(response, '\n', timeout_ms_);
```

```cpp
    LibSerial::SerialPort serial_conn_;
    std::vector<uint8_t> rx_buffer_;
    int32_t timeout_ms_ = 0;
};
```

### After

```cpp
  void connect(
    const std::string &serial_device,
    int32_t baud_rate,
    int32_t data_timeout_ms,
    int32_t handshake_timeout_ms)
  {  
    timeout_ms_ = data_timeout_ms;
    handshake_timeout_ms_ = handshake_timeout_ms;
    serial_conn_.Open(serial_device);
    serial_conn_.SetBaudRate(convert_baud_rate(baud_rate));
  }
```

```cpp
      // Responses end with \r\n so we will read up to (and including) the \n.
      serial_conn_.ReadLine(response, '\n', handshake_timeout_ms_);
```

```cpp
    LibSerial::SerialPort serial_conn_;
    std::vector<uint8_t> rx_buffer_;
    int32_t timeout_ms_ = 0;
    int32_t handshake_timeout_ms_ = 0;
};
```

---

## $\color{red}{\text{package.xml}}$

### Before

```xml
  <exec_depend>joint_state_broadcaster</exec_depend>
  <exec_depend>diff_drive_controller</exec_depend>
```

### After

```xml
  <exec_depend>joint_state_broadcaster</exec_depend>
  <exec_depend>topic_tools</exec_depend>
  <exec_depend>diff_drive_controller</exec_depend>
```

---

## $\color{red}{\text{doc/userdoc.rst}}$

### Before

```rst
    ros2 topic pub --rate 30 /diffbot_base_controller/cmd_vel_unstamped geometry_msgs/msg/Twist "linear:
```

### After

```rst
    ros2 topic pub --rate 50 /diffbot_base_controller/cmd_vel_unstamped geometry_msgs/msg/Twist "linear:
```

---

## $\color{red}{\text{README.md}}$

### Before

```markdown
    subgraph "Controller Manager (200 Hz)"
        JSB["joint_state_broadcaster"]
        DDC["diffbot_base_controller\n(DiffDriveController)"]
        GC["gpio_controller\n(GPIOController)"]
    end
```

```markdown
    MCU["STM32F4 MCU\n/dev/ROBOTCOM @ 460800"]
```

```markdown
    subgraph "Published Topics"
        JS["/joint_states\nJointState"]
        ODOM["/diffbot_base_controller/odom\nOdometry"]
        TF["/tf\nTFMessage"]
        LS["/gpio_controller/led*/status\nFloat32 ×4"]
        GS["/gpio_controller/gpio*/status\nFloat32 ×4"]
        AS["/gpio_controller/adc*/status\nFloat32 ×2"]
        SS["/gpio_controller/estop,shutdown/status\nFloat32 ×2"]
        SNS["/gpio_controller/bump,temp,volt,\namp,cliff,ir/status\nFloat32 ×6"]
        IS["/gpio_controller/yaw_vel,yaw_hdg/status\nFloat32 ×2"]
    end
```

```markdown
        CM->>DDC: update()
        DDC-->>DDC: Publish /odom, /tf

        CM->>GC: update()
        GC-->>GC: Publish 20× status topics
```

```markdown
    DDC -- "/odom" --> NAV
    DDC -- "/odom" --> TUI
    DDC -- "/tf" --> NAV
    JSB -- "/joint_states" --> TUI
    GC -- "20× status" --> TUI
    APP -- "/cmd_vel" --> DDC
```

### After

```markdown
    subgraph "Controller Manager (200 Hz)"
        JSB["joint_state_broadcaster\n→ topic_tools throttle 50 Hz"]
        DDC["diffbot_base_controller\npublish_rate 50 Hz"]
        GC["gpio_controller\nslow 1 Hz / safety 10 Hz / yaw 100 Hz"]
    end
```

```markdown
    MCU["STM32F4 MCU\n/dev/ROBOTCOM @ 460800"]
```

```markdown
    subgraph "Published Topics"
        JS["/joint_states\nJointState · 50 Hz"]
        ODOM["/diffbot_base_controller/odom\nOdometry · 50 Hz"]
        TF["/tf\nTFMessage · 50 Hz"]
        LS["/gpio_controller/led*/status\nFloat32 ×4 · 1 Hz"]
        GS["/gpio_controller/gpio*/status\nFloat32 ×4 · 1 Hz"]
        AS["/gpio_controller/adc*/status\nFloat32 ×2 · 1 Hz"]
        SS["/gpio_controller/estop,shutdown/status\nFloat32 ×2 · 10 Hz"]
        SNS["temperature, volt, ampere\nFloat32 ×3 · 1 Hz"]
        SAF["bump, cliff, ir\nFloat32 ×3 · 10 Hz"]
        IS["/gpio_controller/yaw_vel,yaw_hdg/status\nFloat32 ×2 · 100 Hz"]
    end
```

```markdown
        CM->>DDC: update()
        DDC-->>DDC: Publish /odom, /tf @ 50 Hz

        CM->>GC: update()
        GC-->>GC: Publish slow 13 @ 1 Hz, safety 5 @ 10 Hz, yaw 2 @ 100 Hz
```

```markdown
    DDC -- "/odom · 50 Hz" --> NAV
    DDC -- "/odom · 50 Hz" --> TUI
    DDC -- "/tf · 50 Hz" --> NAV
    JSB -- "/joint_states · 50 Hz" --> TUI
    GC -- "slow 1 Hz / safety 10 Hz / yaw 100 Hz" --> TUI
    APP -- "/cmd_vel · 50 Hz" --> DDC
```

---

## $\color{red}{\text{hardware/include/stm32f4\_system\_interface\_gpio/README.md}}$

### Before

```markdown
    Note over PC,STM32: Normal Operation
    loop 100Hz
        STM32->>PC: 25-token data
        PC->>STM32: 15-token command
    end
```

```markdown
### Timeout (STM32 Side)
```

### After

```markdown
    Note over PC,STM32: Normal Operation
    loop 200Hz
        STM32->>PC: 25-token data
        PC->>STM32: 15-token command
    end
```

```markdown
### Timeout (PC & STM32 Side)

| Timeout | Value | Purpose |
|---------|-------|---------|
| Data `timeout_ms` | 3–5 ms (current: 3 ms) | `read_values()` / data reads |
| Handshake `handshake_timeout_ms` | 1000 ms | `ROM_HANDSHAKE` → `ROM_ACK` wait |
| ROS `cmd_vel_timeout` | 0.5 s | zero velocity when `/cmd_vel` stops |
| STM32 PC-data timeout | 2 s | auto-disable streaming/RPM |
```

---

## $\color{red}{\text{scripts/mcu\_to\_cm\_freq.py}}$

### Before

```python
DEFAULT_MCU_HZ = 200.0
DEFAULT_OVERHEAD_MS = 1.0
DEFAULT_RESERVE_RATIO = 0.20
CURRENT_CPP_MAX_BAUD = 230400
STANDARD_BAUDS = (115200, 230400, 460800, 921600)
MIN_TIMEOUT_MS = 2.0
```

```python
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
```

```python
    lines.append(f"  Status                         : {selected.status}")

    warnings = build_warnings(selected, tx_hz, mcu_hz)
```

```python
    lines.append(f"  Status                         : {selected.status}")
    warnings = build_fixed_warnings(selected, mcu_hz, tx_hz, cm_hz)
```

```python
        "selected": asdict(selected),
        "candidates": [asdict(result) for result in results],
        "warnings": build_warnings(selected, tx_hz, mcu_hz),
```

```python
            "selected": asdict(selected),
            "candidates": [asdict(result) for result in results],
            "warnings": build_fixed_warnings(
```

### After

```python
DEFAULT_MCU_HZ = 200.0
DEFAULT_OVERHEAD_MS = 1.0
DEFAULT_RESERVE_RATIO = 0.20
CURRENT_CPP_MAX_BAUD = 921600
STANDARD_BAUDS = (115200, 230400, 460800, 921600)
MIN_TIMEOUT_MS = 2.0
DEFAULT_JOINT_STATE_BROADCASTER_HZ = 50.0
DEFAULT_DIFFBOT_PUBLISH_RATE_HZ = 50.0
DEFAULT_CMD_VEL_HZ = 50.0
DEFAULT_CMD_VEL_TIMEOUT_S = 0.5
DEFAULT_GPIO_SLOW_STATUS_HZ = 1.0
DEFAULT_GPIO_SAFETY_STATUS_HZ = 10.0
DEFAULT_GPIO_YAW_STATUS_HZ = 100.0
DATA_TIMEOUT_MIN_MS = 3.0
DATA_TIMEOUT_MAX_MS = 5.0
HANDSHAKE_ACK_TIMEOUT_MS = 1000.0
```

```python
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
```

```python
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
            "gpio_controller slow status",
            "led1-4, gpio1-4, adc1-2, temperature, volt, ampere (13 topics)",
            DEFAULT_GPIO_SLOW_STATUS_HZ,
        ),
        (
            "gpio_controller safety status",
            "bump, cliff, ir, estop, shutdown (5 topics)",
            DEFAULT_GPIO_SAFETY_STATUS_HZ,
        ),
        (
            "gpio_controller yaw status",
            "yaw_velocity, yaw_heading (2 topics)",
            DEFAULT_GPIO_YAW_STATUS_HZ,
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
```

```python
    lines.append(f"  Status                         : {selected.status}")
    lines.append("")
    lines.extend(format_child_frequency_recommendations(selected.recommended_cm_hz))
    lines.extend(format_timeout_recommendations(selected.suggested_timeout_ms))

    warnings = build_warnings(selected, tx_hz, mcu_hz)
```

```python
    lines.append(f"  Status                         : {selected.status}")
    lines.append("")
    lines.extend(format_child_frequency_recommendations(cm_hz))
    lines.extend(format_timeout_recommendations(selected.suggested_timeout_ms))
    warnings = build_fixed_warnings(selected, mcu_hz, tx_hz, cm_hz)
```

```python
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
```

```python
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
```

---

## $\color{red}{\text{scripts/readme/04\_mcu\_to\_cm\_freq.md}}$

### Before

```markdown
> **အရေးကြီး —** 460800 bps သည် လက်ရှိ `stm32_comms.hpp` ရဲ့ `convert_baud_rate()` တွင် မပါပါ။ 230400 အထိသာ ရှိသဖြင့် 460800 ကို အသုံးပြုရန် C++ baud mapping ကို ထပ်ထည့်ရမည်။ မထည့်ဘဲ xacro ထဲတွင် 460800 ရိုက်ထည့်လျှင် code က `BAUD_115200` သို့ fallback ဖြစ်သွားမည်။
```

```markdown
Script က output ထဲမှာ — timing table၊ လိုအပ်သော minimum baud၊ ရွေးထားသော design၊ coverage၊ budget usage၊ slack၊ timeout suggestion နှင့် warnings များကို ပြပါတယ်။
```

```markdown
| `stm32f4_system_interface_gpio/stm32_comms.hpp` | `convert_baud_rate()` ထဲ 460800 mapping ထည့်ရန် | 230400 အထက်ကို လက်ရှိ support မလုပ်ပါ |
| `diffbot_controllers.yaml` | `controller_manager.update_rate: 200` | Firmware/link အသင့်ဖြစ်ပြီးမှသာ |
| `diffbot.ros2_control.xacro` | `loop_rate: 200`, `baud_rate: 460800`, data `timeout_ms: 3–5` | `loop_rate` ကို C++ မသုံးပါ; handshake timeout ကို သီးခြားထားရန် |
| `cmd_vel_timeout` | 0.5 s ထားနိုင်သည် | 200 Hz တွင် cycle 100 ခု; wall-clock timeout ဖြစ်သည် |
| `diffbot_base_controller.publish_rate` | 20–50 Hz သို့မဟုတ် လိုအပ်လျှင် 200 Hz | Controller update 200 Hz နှင့် publish rate သီးခြား |
| `gpio_controller` | Status 20 topics ကို 10–50 Hz သို့ decimate စဉ်းစားပါ | 20 × 200 Hz = 4,000 msg/s ဖြစ်သည် |
```

```markdown
| GPIO status 20 topics | 4,000 msg/s | 2,000 msg/s |
```

```markdown
4. **CPU/DDS load** — script သည် serial timing ကိုသာ တွက်သည်။ GPIO 20 topics × 200 Hz နှင့် TUI/RViz load များကို သီးခြားတိုင်းတာရမည်။
```

### After

```markdown
> **အရေးကြီး —** `stm32_comms.hpp` ရဲ့ `convert_baud_rate()` တွင် 460800 နှင့် 921600 mapping များ ပါပြီး xacro က `baud_rate: 460800` ကို အသုံးပြုထားသည်။
```

```markdown
Script က output ထဲမှာ — timing table၊ လိုအပ်သော minimum baud၊ ရွေးထားသော design၊ coverage၊ budget usage၊ slack၊ timeout suggestion၊ child controller/topic frequency recommendations နှင့် warnings များကို ပြပါတယ်။ Child recommendation များသည် CM rate ထက် မကျော်အောင် cap လုပ်ထားသည် — `joint_state_broadcaster` 50 Hz၊ `diffbot_base_controller.publish_rate` 50 Hz၊ `cmd_vel` 50 Hz၊ `gpio_controller` slow 1 Hz / safety 10 Hz / yaw 100 Hz နှင့် data `timeout_ms` 3–5 ms / handshake `ROM_ACK` 1000 ms ဖြစ်သည်။
```

```markdown
| `stm32f4_system_interface_gpio/stm32_comms.hpp` | `convert_baud_rate()` ထဲ 460800/921600 mapping ပါပြီ; data/handshake timeout ခွဲထားပြီး | `timeout_ms` = 3 ms, `handshake_timeout_ms` = 1000 ms |
| `diffbot_controllers.yaml` | `controller_manager.update_rate: 200` | Firmware/link အသင့်ဖြစ်ပြီးမှသာ |
| `diffbot_controllers.yaml` | `joint_state_broadcaster` → `use_local_topics: true`; launch throttle 50 Hz | `/joint_states` 50 Hz |
| `diffbot_controllers.yaml` | `diffbot_base_controller.publish_rate: 50.0`, `cmd_vel_timeout: 0.5` | `/cmd_vel` 50 Hz (publisher side) |
| `diffbot_controllers.yaml` | `gpio_controller`: slow 1 Hz, safety 10 Hz, yaw 100 Hz | 13 + 5 + 2 topics; ≤ CM rate |
| `diffbot.ros2_control.xacro` | `baud_rate: 460800`, `timeout_ms: 3`, `handshake_timeout_ms: 1000` | Unused params ဖယ်ထားသည် |
```

```markdown
| GPIO status (configured decimation) | 263 msg/s (13×1 + 5×10 + 2×100) | 263 msg/s (yaw 100 Hz ≤ CM 100 Hz) |
```

```markdown
4. **CPU/DDS load** — script သည် serial timing ကိုသာ တွက်သည်။ GPIO decimation load (13×1 + 5×10 + 2×100 = 263 msg/s) နှင့် TUI/RViz load များကို သီးခြားတိုင်းတာရမည်။
```
