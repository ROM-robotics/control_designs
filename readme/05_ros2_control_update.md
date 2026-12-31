# $\color{#00c853}{\text{ROS 2 Control Parameter Update — 200 Hz / 460800 bps}}$

## $\color{red}{\text{bringup/config/diffbot\_controllers.yaml}}$

### Before

```yaml
controller_manager:
  ros__parameters:
    update_rate: 10  # Hz
```

```yaml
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

### After

```yaml
controller_manager:
  ros__parameters:
    update_rate: 200  # Hz
```

```yaml
    publish_rate: 50.0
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
        <!-- <param name="device">/dev/ttyUSB0</param> -->
        <!-- <param name="device">/dev/ttyACM0</param> -->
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
        <param name="enc_counts_per_rev">4096</param>
      </hardware>
```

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
    LibSerial::SerialPort serial_conn_;
    std::vector<uint8_t> rx_buffer_;
    int timeout_ms_;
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
    LibSerial::SerialPort serial_conn_;
    std::vector<uint8_t> rx_buffer_;
    int32_t timeout_ms_ = 0;
```

---

## $\color{red}{\text{hardware/include/stm32f4\_system\_interface\_gpio/diffbot\_system.hpp}}$

### Before

```cpp
struct Config
{
  std::string left_wheel_name = "";
  std::string right_wheel_name = "";
  float loop_rate = 0.0;
  std::string device = "";
  int baud_rate = 0;
  double timeout_ms = 0;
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
  int enc_counts_per_rev = 0;
};
```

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
  cfg_.enc_counts_per_rev = std::stoi(info_.hardware_parameters["enc_counts_per_rev"]);
```

---

## $\color{red}{\text{hardware/include/stm32f4\_system\_interface\_gpio/README.md}}$

### Before

```markdown
    loop 100Hz
```

### After

```markdown
    loop 200Hz
```

---

## $\color{red}{\text{README.md}}$

### Before

```markdown
    subgraph "Controller Manager (10 Hz)"
```

```markdown
    MCU["STM32F4 MCU\n/dev/ttyACM0 @ 115200"]
```

```markdown
## Read/Write Cycle (10 Hz)
```

```markdown
    loop Every 100ms
```

### After

```markdown
    subgraph "Controller Manager (200 Hz)"
```

```markdown
    MCU["STM32F4 MCU\n/dev/ROBOTCOM @ 460800"]
```

```markdown
## Read/Write Cycle (200 Hz)
```

```markdown
    loop Every 5ms
```
