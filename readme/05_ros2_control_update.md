# $\color{#00c853}{\text{ROS 2 Control Parameter Update — 100 Hz / 460800 bps}}$

ဒီစာတမ်းက current `stm32f4_system_interface_gpio` package ရဲ့ updated configuration ကို old baseline နှင့် နှိုင်းယှဉ်ပြထားပါတယ်။

---

## $\color{red}{\text{bringup/config/diffbot\_controllers.yaml}}$

### Before — controller manager / base controller

```yaml
controller_manager:
  ros__parameters:
    update_rate: 10  # Hz
```

```yaml
diffbot_base_controller:
  ros__parameters:
    publish_rate: 10.0
```

```yaml
gpio_controller:
  ros__parameters:
    inputs:
     - led1/digital_status
     - led2/digital_status
     - led3/digital_status
     - led4/digital_status
     - estop1/digital_status
    outputs:
     - led1/digital_command
     - led2/digital_command
     - led3/digital_command
     - led4/digital_command
     - estop1/digital_command
```

### After — controller manager / base controller

```yaml
controller_manager:
  ros__parameters:
    update_rate: 100  # Hz
```

```yaml
    publish_rate: 50.0  # Hz
```

```yaml
    cmd_vel_timeout: 0.5  # s
    use_stamped_vel: false
```

### After — GPIO controller

```yaml
gpio_controller:
  ros__parameters:
    # Publication rates are capped by controller_manager.update_rate (100 Hz here).
    io_status_publish_rate_hz: 1.0       # led1-4, gpio1-4, adc1-2 (10 topics)
    power_status_publish_rate_hz: 1.0    # temperature, volt, ampere (3 topics)
    safety_status_publish_rate_hz: 10.0  # estop, shutdown, bump, cliff, ir (5 topics)
    imu_status_publish_rate_hz: 100.0    # yaw_velocity, yaw_heading (2 topics)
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

GPIO parameter changes —

| Old | New | Topics | Rate |
| --- | --- | --- | ---: |
| `slow_status_publish_rate_hz: 1.0` | `io_status_publish_rate_hz: 1.0` | `led1`–`led4`, `gpio1`–`gpio4`, `adc1`–`adc2` (10) | 1 Hz |
| `slow_status_publish_rate_hz: 1.0` | `power_status_publish_rate_hz: 1.0` | `temperature`, `volt`, `ampere` (3) | 1 Hz |
| `safety_status_publish_rate_hz: 10.0` | `safety_status_publish_rate_hz: 10.0` | `estop`, `shutdown`, `bump`, `cliff`, `ir` (5) | 10 Hz |
| `yaw_status_publish_rate_hz: 100.0` | `imu_status_publish_rate_hz: 100.0` | `yaw_velocity`, `yaw_heading` (2) | 100 Hz |

Total status publish rate = $10 \times 1 + 3 \times 1 + 5 \times 10 + 2 \times 100 = \mathbf{263\ \text{msg/s}}$ (CM 100 Hz limit အောက်)။

---

## $\color{red}{\text{description/ros2\_control/diffbot.ros2\_control.xacro}}$

### Before — hardware parameters

```xml
      <hardware>
        <plugin>stm32f4_system_interface_gpio/ROMDynamicsStm32Hardware</plugin>
        <param name="left_wheel_name">left_wheel_joint</param>
        <param name="right_wheel_name">right_wheel_joint</param>
        <param name="loop_rate">10</param>
        <param name="device">/dev/ROBOTCOM</param>
        <param name="baud_rate">115200</param>
        <param name="timeout_ms">1000</param>
        <param name="enc_counts_per_rev">4096</param>
        <param name="pid_p">20</param>
        <param name="pid_d">12</param>
        <param name="pid_i">0</param>
        <param name="pid_o">50</param>
        <param name="led_max_volt">5</param>
        <param name="led_min_volt">0</param>
      </hardware>
```

### After — hardware parameters

```xml
      <hardware>
        <plugin>stm32f4_system_interface_gpio/ROMDynamicsStm32Hardware</plugin>
        <param name="left_wheel_name">left_wheel_joint</param>
        <param name="right_wheel_name">right_wheel_joint</param>
        <param name="device">/dev/ROBOTCOM</param>
        <param name="baud_rate">460800</param>
        <param name="timeout_ms">3</param>
        <param name="handshake_timeout_ms">1000</param>
        <param name="enc_counts_per_rev">4096</param>
      </hardware>
```

- `loop_rate` ကို ဖယ်ထားပြီး loop rate ကို `controller_manager.update_rate: 100` ကသာ သတ်မှတ်သည်။
- `pid_*`, `led_*` parameter များကို ဖယ်ထားသည်။
- Data read timeout (`timeout_ms: 3`) နှင့် handshake timeout (`handshake_timeout_ms: 1000`) ကို ခွဲထားသည်။

### Before — GPIO interfaces

```xml
      <gpio name="led1">
        <command_interface name="digital_command"/>
        <state_interface   name="digital_status"/>
      </gpio>
      <gpio name="led2">
        <command_interface name="digital_command"/>
        <state_interface   name="digital_status"/>
      </gpio>
      <gpio name="led3">
        <command_interface name="digital_command"/>
        <state_interface   name="digital_status"/>
      </gpio>
      <gpio name="led4">
        <command_interface name="digital_command"/>
        <state_interface   name="digital_status"/>
      </gpio>
      <gpio name="estop1">
        <command_interface name="digital_command"/>
        <state_interface   name="digital_status"/>
      </gpio>
```

### After — GPIO interfaces

```xml
      <gpio name="led1">
        <command_interface name="digital_command"/>
        <state_interface   name="digital_status"/>
      </gpio>
      <gpio name="led2">
        <command_interface name="digital_command"/>
        <state_interface   name="digital_status"/>
      </gpio>
      <gpio name="led3">
        <command_interface name="digital_command"/>
        <state_interface   name="digital_status"/>
      </gpio>
      <gpio name="led4">
        <command_interface name="digital_command"/>
        <state_interface   name="digital_status"/>
      </gpio>
      <gpio name="gpio1">
        <command_interface name="digital_command"/>
        <state_interface   name="digital_status"/>
      </gpio>
      <gpio name="gpio2">
        <command_interface name="digital_command"/>
        <state_interface   name="digital_status"/>
      </gpio>
      <gpio name="gpio3">
        <command_interface name="digital_command"/>
        <state_interface   name="digital_status"/>
      </gpio>
      <gpio name="gpio4">
        <command_interface name="digital_command"/>
        <state_interface   name="digital_status"/>
      </gpio>
      <gpio name="adc1">
        <command_interface name="digital_command"/>
        <state_interface   name="digital_status"/>
      </gpio>
      <gpio name="adc2">
        <command_interface name="digital_command"/>
        <state_interface   name="digital_status"/>
      </gpio>
      <gpio name="estop">
        <command_interface name="digital_command"/>
        <state_interface   name="digital_status"/>
      </gpio>
      <gpio name="shutdown">
        <command_interface name="digital_command"/>
        <state_interface   name="digital_status"/>
      </gpio>
      <gpio name="bump">
        <state_interface name="digital_status"/>
      </gpio>
      <gpio name="temperature">
        <state_interface name="digital_status"/>
      </gpio>
      <gpio name="volt">
        <state_interface name="digital_status"/>
      </gpio>
      <gpio name="ampere">
        <state_interface name="digital_status"/>
      </gpio>
      <gpio name="cliff">
        <state_interface name="digital_status"/>
      </gpio>
      <gpio name="ir">
        <state_interface name="digital_status"/>
      </gpio>
      <gpio name="yaw_velocity">
        <state_interface name="digital_status"/>
      </gpio>
      <gpio name="yaw_heading">
        <state_interface name="digital_status"/>
      </gpio>
```

---

## $\color{red}{\text{hardware/include/stm32f4\_system\_interface\_gpio/stm32\_comms.hpp}}$

### Before

```cpp
    case 230400: return LibSerial::BaudRate::BAUD_230400;
    default:
      std::cout << "Error! Baud rate " << baud_rate << " not supported! Default to 57600" << std::endl;
      return LibSerial::BaudRate::BAUD_115200;
```

```cpp
  void connect(const std::string &serial_device, int32_t baud_rate, int32_t timeout_ms)
  {
    timeout_ms_ = timeout_ms;
    serial_conn_.Open(serial_device);
    serial_conn_.SetBaudRate(convert_baud_rate(baud_rate));
  }
```

### After

```cpp
    case 230400: return LibSerial::BaudRate::BAUD_230400;
    case 460800: return LibSerial::BaudRate::BAUD_460800;
    case 921600: return LibSerial::BaudRate::BAUD_921600;
    default:
      std::cout << "Error! Baud rate " << baud_rate << " not supported! Default to 115200" << std::endl;
      return LibSerial::BaudRate::BAUD_115200;
```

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

- Handshake `ReadLine()` သည် `handshake_timeout_ms_` ကို သုံးပြီး data `ReadByte()` သည် `timeout_ms_` ကို သုံးသည်။
- `kMcuFrameSize = sizeof(MCU_DATA) = 72`၊ `kMaxRxBufferSize = 72 × 4 = 288`။

---

## $\color{red}{\text{hardware/diffbot\_system.cpp}}$

### Before

```cpp
  cfg_.left_wheel_name = info_.hardware_parameters["left_wheel_name"];
  cfg_.right_wheel_name = info_.hardware_parameters["right_wheel_name"];
  cfg_.loop_rate = std::stof(info_.hardware_parameters["loop_rate"]);
  cfg_.device = info_.hardware_parameters["device"];
  cfg_.baud_rate = std::stoi(info_.hardware_parameters["baud_rate"]);
  cfg_.timeout_ms = std::stof(info_.hardware_parameters["timeout_ms"]);
  cfg_.enc_counts_per_rev = std::stoi(info_.hardware_parameters["enc_counts_per_rev"]);
```

### After

```cpp
  cfg_.left_wheel_name = info_.hardware_parameters["left_wheel_name"];
  cfg_.right_wheel_name = info_.hardware_parameters["right_wheel_name"];
  cfg_.device = info_.hardware_parameters["device"];
  cfg_.baud_rate = std::stoi(info_.hardware_parameters["baud_rate"]);
  cfg_.timeout_ms = std::stoi(info_.hardware_parameters["timeout_ms"]);
  cfg_.handshake_timeout_ms = std::stoi(info_.hardware_parameters["handshake_timeout_ms"]);
  cfg_.enc_counts_per_rev = std::stoi(info_.hardware_parameters["enc_counts_per_rev"]);
```

---

## $\color{red}{\text{controllers/gpio\_controller.cpp \& hpp}}$

### Before

```cpp
    auto_declare<double>("slow_status_publish_rate_hz", 1.0);
    auto_declare<double>("safety_status_publish_rate_hz", 10.0);
    auto_declare<double>("yaw_status_publish_rate_hz", 100.0);
```

```cpp
  const bool publish_slow_status = is_periodic_publish_due(
    now_seconds, slow_status_publish_rate_hz_, slow_status_last_publish_seconds_);
  const bool publish_safety_status = is_periodic_publish_due(
    now_seconds, safety_status_publish_rate_hz_, safety_status_last_publish_seconds_);
  const bool publish_yaw_status = is_periodic_publish_due(
    now_seconds, yaw_status_publish_rate_hz_, yaw_status_last_publish_seconds_);
```

### After

```cpp
    auto_declare<double>("io_status_publish_rate_hz", 1.0);
    auto_declare<double>("power_status_publish_rate_hz", 1.0);
    auto_declare<double>("safety_status_publish_rate_hz", 10.0);
    auto_declare<double>("imu_status_publish_rate_hz", 100.0);
```

```cpp
  const bool publish_io_status = is_periodic_publish_due(
    now_seconds, io_status_publish_rate_hz_, io_status_last_publish_seconds_);
  const bool publish_power_status = is_periodic_publish_due(
    now_seconds, power_status_publish_rate_hz_, power_status_last_publish_seconds_);
  const bool publish_safety_status = is_periodic_publish_due(
    now_seconds, safety_status_publish_rate_hz_, safety_status_last_publish_seconds_);
  const bool publish_imu_status = is_periodic_publish_due(
    now_seconds, imu_status_publish_rate_hz_, imu_status_last_publish_seconds_);
```

- IO block (10 topics) နှင့် power block (3 topics) ကို သီးခြား parameter များဖြင့် ခွဲထုတ်ထားသည်။
- IMU block (2 topics) ကို `imu_status_publish_rate_hz` ဖြင့် ထိန်းချုပ်သည်။

---

## $\color{red}{\text{README / documentation}}$

- Controller Manager diagram ကို **100 Hz** ဖြစ်စေပြီး Read/Write cycle ကို **Every 10 ms (100 Hz)** ဖြစ်စေသည်။
- GPIO status diagram ကို **IO 1 Hz / power 1 Hz / safety 10 Hz / IMU 100 Hz** ဖြစ်စေသည်။
- `doc/userdoc.rst` teleop example ကို `--rate 50` ဖြစ်စေသည်။
- `hardware/include/stm32f4_system_interface_gpio/README.md` loop ကို **100 Hz** ဖြစ်စေသည်။
- `readme/cpp_sample/stm32f4_system_interface_gpio/README.md` နှင့် related docs များကို current 100 Hz / 460800 / GPIO parameter names နှင့် ကိုက်ညီအောင် update လုပ်ထားသည်။
