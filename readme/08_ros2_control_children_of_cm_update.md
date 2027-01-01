# $\color{#00c853}{\text{ROS 2 Control Children of controller\_manager — 100 Hz Update}}$

ဒီစာတမ်းက `stm32f4_system_interface_gpio` package ရဲ့ controller_manager နှင့် GPIO controller parameters များကို **100 Hz** နှင့် current GPIO group setup သို့ update လုပ်ထားသည့် အခြေအနေကို မှတ်တမ်းတင်ထားပါတယ်။

---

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

    gpio_controller:
      type: stm32f4_system_interface_gpio/GPIOController
```

```yaml
diffbot_base_controller:
  ros__parameters:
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

### After

```yaml
controller_manager:
  ros__parameters:
    update_rate: 100  # Hz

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
    cmd_vel_timeout: 0.5
    use_stamped_vel: false
```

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

Changes —

- `update_rate: 200` → **`update_rate: 100`** (firmware Version 4 100 Hz telemetry နှင့် 1:1 coverage)
- `slow_status_publish_rate_hz` → `io_status_publish_rate_hz` (10 topics) + `power_status_publish_rate_hz` (3 topics)
- `yaw_status_publish_rate_hz` → `imu_status_publish_rate_hz`
- `safety_status_publish_rate_hz` ကို 10 Hz အဖြစ် ဆက်ထား
- Total GPIO status = $10 \times 1 + 3 \times 1 + 5 \times 10 + 2 \times 100 = \mathbf{263\ \text{msg/s}}$

---

## $\color{red}{\text{controllers/gpio\_controller.hpp / .cpp}}$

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

- `on_configure()` က parameter လေးခုလုံးကို `load_positive_rate_parameter()` ဖြင့် စစ်ပြီး `io/power/safety/imu_last_publish_seconds_ = -1.0` ကို reset လုပ်သည်။
- `on_activate()` တွင်လည်း last-publish timestamps များကို reset လုပ်သည်။
- Group blocks — IO (indices 0–9), safety (10–12, 16–17), power (13–15), IMU (18–19) — ကို သက်ဆိုင်ရာ parameter ဖြင့် သီးခြား publish လုပ်သည်။
- `gpio_controller` တွင် သီးခြား update rate မရှိပါ; `update()` သည် CM 100 Hz အတိုင်း run သည်။

---

## $\color{red}{\text{description/ros2\_control/diffbot.ros2\_control.xacro}}$

### Current hardware parameters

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

- `loop_rate` နှင့် `pid_*` parameter များကို ဖယ်ထားသည်။
- Data timeout `timeout_ms: 3` နှင့် handshake timeout `handshake_timeout_ms: 1000` ကို ခွဲထားသည်။
- 20 GPIO interfaces — IO/power/safety/IMU mapping အတိုင်း — ကို ဆက်ထားသည်။

---

## $\color{red}{\text{hardware/include/stm32f4\_system\_interface\_gpio/stm32\_comms.hpp}}$

Current implementation —

```cpp
    case 460800: return LibSerial::BaudRate::BAUD_460800;
    case 921600: return LibSerial::BaudRate::BAUD_921600;
    default:
      std::cout << "Error! Baud rate " << baud_rate << " not supported! Default to 115200" << std::endl;
      return LibSerial::BaudRate::BAUD_115200;
```

- `connect(device, baud_rate, data_timeout_ms, handshake_timeout_ms)` ဖြင့် timeout နှစ်မျိုးကို သီးခြားသိမ်းသည်။
- `kMcuFrameSize = sizeof(MCU_DATA) = 72`၊ `kMaxRxBufferSize = 72 × 4 = 288`။
- `read_values()` က byte တစ်ခုချင်း `ReadByte(raw_byte, timeout_ms_)` ဖြင့်ဖတ်ပြီး 72-byte frame + checksum ကို ရှာသည်။

---

## $\color{red}{\text{hardware/diffbot\_system.cpp}}$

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

- `on_activate()` က handshake ကို အများဆုံး 10 ကြိမ်ကြိုးစားသည်။
- `read()`/`write()` တွင် CM 100 Hz cycle အတိုင်း `MCU_DATA` 72 B ဖတ်ပြီး `PC_DATA` 32 B ရေးသည်။
- Log throttle များသည် 5000 ms ဖြစ်သည်။

---

## $\color{red}{\text{doc \& README}}$

- `doc/userdoc.rst` — teleop example ကို `--rate 50` ဖြစ်စေသည်။
- `README.md` — diagram ကို **Controller Manager (100 Hz)**, `publish_rate 50 Hz`, GPIO **IO 1 Hz / power 1 Hz / safety 10 Hz / IMU 100 Hz** ဖြစ်စေပြီး Read/Write Cycle ကို **100 Hz / Every 10 ms** ဖြစ်စေသည်။
- `hardware/include/stm32f4_system_interface_gpio/README.md` — loop ကို **100 Hz** ဖြစ်စေသည်။
- `readme/cpp_sample/stm32f4_system_interface_gpio/README.md` — current GPIO group labels နှင့် 100 Hz timing ဖြစ်စေသည်။

---

## $\color{red}{\text{scripts/mcu\_to\_cm\_freq.py \& docs}}$

Script default နှင့် recommendations များကို current design နှင့် ကိုက်ညီအောင် update လုပ်ထားသည် —

| Item | Before | After |
| --- | --- | --- |
| `DEFAULT_MCU_HZ` | 200.0 | **100.0** |
| GPIO IO parameter | `slow_status_publish_rate_hz` (13 topics) | **`io_status_publish_rate_hz`** (10 topics) |
| GPIO power parameter | `slow_status_publish_rate_hz` (same 13 topics) | **`power_status_publish_rate_hz`** (3 topics) |
| GPIO safety parameter | `safety_status_publish_rate_hz` (5 topics) | `safety_status_publish_rate_hz` (5 topics) |
| GPIO IMU parameter | `yaw_status_publish_rate_hz` (2 topics) | **`imu_status_publish_rate_hz`** (2 topics) |
| Timeout recommendation | data 3–5 ms, handshake 1000 ms | data 3–5 ms (current config 3 ms), handshake 1000 ms |

Default 100 Hz output —

| အချက် | တန်ဖိုး |
| --- | ---: |
| Minimum budget baud | **148,571.4 bps** |
| Lowest standard baud | **230400 bps** |
| Auto CM rate | **100 Hz** |
| Coverage | **100%** |
| Budget usage | **55.1%** (5.514 / 10 ms) |
| Current configured baud | **460800 bps** (usage 32.57%, slack 6.743 ms) |

`mcu_to_cm_freq.py` နှင့် GUI (`bw_frequency_app`) တို့၏ ROS 2 child recommendations များသည် CM rate ထက် မကျော်အောင် cap လုပ်ထားပြီး `joint_state_broadcaster` 50 Hz၊ `diffbot_base_controller.publish_rate` 50 Hz၊ `cmd_vel` 50 Hz၊ GPIO IO 1 Hz / power 1 Hz / safety 10 Hz / IMU 100 Hz ဖြစ်သည်။

### $\color{cyan}{\text{USB CDC ဖြစ်လျှင် သတိထားရန်}}$

`/dev/ROBOTCOM` ကဲ့သို့ native USB CDC device ဖြစ်လျှင် host ဘက်က baud သည် virtual line coding သာဖြစ်နိုင်ပြီး အမှန်တကယ် throughput/latency ကို USB polling နှင့် firmware response time က ဆုံးဖြတ်မည်ဖြစ်သည်။ ထိုအခြေအနေတွင် script ရဲ့ UART 8N1 model ကို ခန့်မှန်းချက်အဖြစ်သာ သုံးပြီး USB latency ကို လက်တွေ့တိုင်းတာစစ်ဆေးရမည်။

---

## $\color{red}{\text{Verification Checklist}}$

1. `controller_manager.update_rate: 100` — firmware 100 Hz stream နှင့် 1:1 coverage; missed update/overrun warning မရှိခြင်း။
2. `baud_rate: 460800`, `timeout_ms: 3`, `handshake_timeout_ms: 1000` — xacro နှင့် `stm32_comms.hpp` mapping ကိုက်ညီခြင်း။
3. `/joint_states` နှင့် `/diffbot_base_controller/odom` — 50 Hz; `/tf` odom→base_footprint — 50 Hz။
4. GPIO topics — IO/power 1 Hz, safety 10 Hz, IMU 100 Hz; total 263 msg/s။
5. `scripts/.venv/bin/python scripts/mcu_to_cm_freq.py` — default 100 Hz / 230400 bps auto output; `--baud 460800` — 100% coverage / 32.57% usage။
6. GPIO parameter sessions — `ros2 param get /gpio_controller io_status_publish_rate_hz` စသည်ဖြင့် new names များသာ ရှိခြင်း။
7. `ros2 topic hz /gpio_controller/yaw_velocity/status` — 100 Hz; `safety` 10 Hz; `io/power` 1 Hz။
