# $\color{#00c853}{\text{ROS 2 Control — Q\&A (100 Hz, diffbot\_base\_controller, Protocol 2, Timeout, Script)}}$

ဒီစာတမ်းက [`readme/03_ros2_control.md`](03_ros2_control.md) နဲ့ [`scripts/mcu_to_cm_freq.py`](../scripts/mcu_to_cm_freq.py) ကို အခြေခံပြီး current **100 Hz** design အတွက် မေးခွန်းများကို ဖြေထားပါတယ်။

| Q | အကြောင်းအရာ | အတိုချုပ် |
| --- | --- | --- |
| Q1 | 100 Hz link ကို ဘယ်လို configure ထားသလဲ | Controller_manager **100 Hz**၊ host UART **460800 bps**၊ `timeout_ms = 3`၊ `handshake_timeout_ms = 1000` |
| Q2 | `diffbot_base_controller` 100 Hz update နှင့် 50 Hz publish | Controller update သည် CM rate 100 Hz; `publish_rate: 50.0` က odom/TF သာ; CM ထက်မမြန်နိုင်ပါ |
| Q3 | Protocol 2 မှာ `\r\n` ထည့်ရမလား | မလို။ Raw binary struct 32 B / 72 B + checksum; `\r\n` သည် handshake text အတွက်သာ |
| Q4 | `cmd_vel_timeout` နှင့် STM32 PC-data timeout | ROS 0.5 s (50 cycles @ 100 Hz); STM32 2 s (200 ticks @ 100 Hz) |
| Q5 | `mcu_to_cm_freq.py` current design | Default 100 Hz → min 148,571.4 bps → standard **230400 bps**; configured system က margin အတွက် **460800 bps** သုံးသည် |

---

## $\color{red}{\text{Q1. 100 Hz link ကို ဘယ်လို configure ထားသလဲ?}}$

**ဖြေ —** `stm32f4_system_interface_gpio` package ရဲ့ current config မှာ —

| File | Setting |
| --- | --- |
| `diffbot_controllers.yaml` | `controller_manager.update_rate: 100` |
| `diffbot_controllers.yaml` | `diffbot_base_controller.publish_rate: 50.0` |
| `diffbot_controllers.yaml` | `cmd_vel_timeout: 0.5`, `use_stamped_vel: false` |
| `diffbot_controllers.yaml` | `io_status_publish_rate_hz: 1.0`, `power_status_publish_rate_hz: 1.0`, `safety_status_publish_rate_hz: 10.0`, `imu_status_publish_rate_hz: 100.0` |
| `diffbot.ros2_control.xacro` | `device: /dev/ROBOTCOM`, `baud_rate: 460800` |
| `diffbot.ros2_control.xacro` | `timeout_ms: 3`, `handshake_timeout_ms: 1000` |
| `diffbot.ros2_control.xacro` | `enc_counts_per_rev: 4096` |
| `stm32_comms.hpp` | `convert_baud_rate()` supports 460800 / 921600; fallback 115200 |
| Firmware Version 4 | TIM9 100 Hz scheduler, IMU 100 Hz @ 400 kHz, telemetry 100 Hz |

### $\color{cyan}{\text{Timing budget @ 100 Hz / 460800}}$

Protocol 2 packet အရွယ်အစား — `PC_DATA` 32 B, `MCU_DATA` 72 B, sequential 104 B။

| Baud | `PC_DATA` 32 B | `MCU_DATA` 72 B | Sequential 104 B | 10 ms period usage | မှတ်ချက် |
| --- | ---: | ---: | ---: | ---: | --- |
| 115200 | 2.778 ms | 6.250 ms | 9.028 ms | 90.3% (wire only) | +1 ms overhead = 10.028 ms → **budget over** |
| 230400 | 1.389 ms | 3.125 ms | 4.514 ms | 45.1% (wire) | +1 ms overhead = 5.514 ms → feasible (lowest standard baud) |
| **460800** | **0.694 ms** | **1.562 ms** | **2.257 ms** | **22.6% (wire)** | +1 ms overhead = **3.257 ms (32.6%)** → **configured** |
| 921600 | 0.347 ms | 0.781 ms | 1.128 ms | 11.3% (wire) | +1 ms overhead = 2.128 ms → ပိုလုံခြုံသော်လည်း 460800 လုံလောက်သည် |

Budget minimum baud (overhead 1 ms, reserve 20%) —

$$
T_{usable} = (1 - 0.20)(10\,\text{ms}) - 1\,\text{ms} = 7\,\text{ms}
$$

$$
B_{min} = \frac{104 \times 10 \times 1000}{7} = 148{,}571.4\,\text{bps}
$$

Directional limits — $72 \times 10 \times 100 = 72{,}000$ bps နှင့် $32 \times 10 \times 100 = 32{,}000$ bps ဖြစ်သဖြင့် budget limit က ပိုကြီးသည်။ Standard baud စာရင်းထဲက အနိမ့်ဆုံးမှာ **230400 bps** ဖြစ်ပြီး လက်ရှိ config က margin ပိုရှိစေရန် **460800 bps** ကို သုံးထားသည်။

### $\color{cyan}{\text{Timeout နှစ်မျိုး}}$

- `timeout_ms = 3 ms` — `read_values()` ရဲ့ byte တစ်ခုချင်း `ReadByte()` အတွက် data read timeout။
- `handshake_timeout_ms = 1000 ms` — `on_activate()` ရဲ့ `ROM_HANDSHAKE` → `ROM_ACK` `ReadLine()` အတွက် timeout။ Attempt အများဆုံး 10 ခုဖြစ်သဖြင့် worst case 10 s ခန့် block ဖြစ်နိုင်သည်။

> **သတိထားရန် —** `timeout_ms = 3 ms` သည် 460800 baud ရဲ့ `MCU_DATA` wire time 1.562 ms ထက် ကြီးသည်။ သို့သော် per-byte timeout ဖြစ်သဖြင့် partial bytes များ ရနေလျှင် စုစုပေါင်း frame ဖတ်ချိန် 3 ms ကျော်နိုင်သည်။ Frame မလာလျှင် `read()` က 3 ms block ဖြစ်ပြီး 10 ms CM cycle ရဲ့ 30% ကို ယူနိုင်သည်။

### $\color{cyan}{\text{စစ်ဆေးပုံ}}$

- `scripts/.venv/bin/python scripts/mcu_to_cm_freq.py --mcu-hz 100 --cm-hz 100 --baud 460800` ဖြင့် timing table ကို စစ်ပါ။
- `ros2 topic hz /joint_states` နှင့် `/diffbot_base_controller/odom` ကို တိုင်းပါ။ `/joint_states` နှင့် odom/TF က 50 Hz ဖြစ်ရမည်။
- Controller update 100 Hz ကို `controller_manager` missed update/overrun warning မရှိခြင်းနှင့် ROS controller update log ဖြင့် စစ်ပါ။
- `ros2 topic hz /gpio_controller/yaw_velocity/status` က 100 Hz ဖြစ်ပြီး safety group 10 Hz, IO/power 1 Hz ဖြစ်ရမည်။
- Serial frame interval ကို 10 ms နှင့် jitter ကို logic analyzer / serial timestamp log ဖြင့် တိုင်းပါ။

---

## $\color{red}{\text{Q2. diffbot\_base\_controller 100 Hz update ဆိုတော့ publish rate 50 Hz လုံလောက်လား? ဘာကို publish လုပ်တာလဲ?}}$

### $\color{cyan}{\text{1. Controller manager ထက် မမြန်နိုင်ခြင်း}}$

**မမြန်နိုင်ပါ။** `diffbot_base_controller` သည် `diff_drive_controller/DiffDriveController` type ဖြစ်ပြီး controller အားလုံးလိုပဲ `controller_manager` ရဲ့ control cycle တစ်ခုစီအတွင်း `update(time, period)` ကို တစ်ကြိမ်သာ ခေါ်ခံရသည်။

```
controller_manager (update_rate = 100 Hz, Ts = 10 ms)
  └─ read()  [hardware]
  └─ update() [joint_state_broadcaster, diffbot_base_controller, gpio_controller]
  └─ write() [hardware]
```

- `diffbot_base_controller.update()` ရဲ့ အမှန်တကယ် run rate = **`controller_manager.update_rate` 100 Hz**။
- `publish_rate: 50.0` သည် odom/TF ကို ဘယ်လောက်ကြာတစ်ခါ publish လုပ်မလဲ ဆိုတာသာ။ Publish လုပ်တာက `update()` ထဲမှာပဲဖြစ်သဖြင့် `publish_rate` ကို CM rate ထက် မြင့်အောင် ထားလျှင်လည်း CM rate ထက် မမြန်နိုင်ပါ။
- 50 Hz သည် 100 Hz CM ရဲ့ တစ်ဝက်ဖြစ်ပြီး mobile robot outer loop/odom အတွက် လုံလောက်သည်။

### $\color{cyan}{\text{2. ဘာကို publish/subscribe လုပ်တာလဲ}}$

| အမျိုးအစား | Topic / Interface | အသေးစိတ် |
| --- | --- | --- |
| Publish | `nav_msgs/msg/Odometry` — `/diffbot_base_controller/odom` | Wheel encoder state မှ တွက်ထားသော robot pose/twist; rate ကို `publish_rate: 50.0` က သတ်မှတ်သည် |
| Publish | TF — `odom` → `base_footprint` | `enable_odom_tf: true`; `publish_rate` အတိုင်း 50 Hz |
| Subscribe | `/cmd_vel` (`geometry_msgs/msg/Twist`) | Callback event-driven; hardware ဆီကို နောက် `update()` (≤10 ms) တွင် ရေး |
| Command interface | Left/right wheel velocity | `cmd_vel` ကို differential drive kinematics ဖြင့် wheel rad/s သို့ပြောင်း; `write()` က RPM အဖြစ် `PC_DATA` ထဲ ထည့်သည် |
| State interface | Wheel position/velocity | Hardware `read()` က `MCU_DATA` မှ encoder/RPM ကို ဖတ်သည် |

ဆက်စပ်သည့် အခြား publish များ — `joint_state_broadcaster` က local `/joint_state_broadcaster/joint_states` ကို 100 Hz ထုတ်ပြီး launch ရဲ့ `topic_tools throttle` က `/joint_states` ကို 50 Hz ဖြန့်သည်။ `gpio_controller` က status topic 20 ခုကို group decimation ဖြင့် စုစုပေါင်း **263 msg/s** ထုတ်သည်။

### $\color{cyan}{\text{3. Mobile robot အတွက် 50 Hz လုံလောက်လား?}}$

**လုံလောက်ပါသည်။** Guideline $f_s \ge (10 \sim 20) f_{BW}$ အရ 50 Hz သည် outer motion/odometry bandwidth **2.5–5 Hz** ကို ထိန်းနိုင်သည်။ Wheeled mobile robot ရဲ့ outer motion/odometry bandwidth သည် 0.5–2 Hz ခန့်ဖြစ်သဖြင့် 50 Hz က လုံလောက်သည်။

| အချက် | 50 Hz publish | မှတ်ချက် |
| --- | --- | --- |
| Publish period | 20 ms | 100 Hz CM ရဲ့ 2 cycle တစ်ခါ |
| Outer bandwidth guideline | 2.5–5 Hz | Mobile robot outer loop အတွက် သင့်တော် |
| Odometry/TF smoothness | ချောမွေ့ | Nav2/localization အတွက် 20–50 Hz က ပိုကောင်း |
| ROS 2 / DDS load | အလယ်အလတ် | GPIO status 263 msg/s နှင့် ပေါင်းလျှင် စီမံနိုင်သည် |
| Inner motor velocity loop | Firmware 100 Hz | ROS 50 Hz ဖြင့် motor PID မလုပ်ရ — MCU inner loop ကို ဆက်ထား |

---

## $\color{red}{\text{Q3. C++ မှာ Protocol 2 ကို လက်ရှိသုံးထားပုံအရ နောက်ထပ် \r\n 2 Bytes ထပ်ပေါင်းဖို့ လိုမလား?}}$

**ဖြေ — မလိုပါ။** လက်ရှိ C++ code က Protocol 2 data ကို **raw binary struct** အဖြစ် တိုက်ရိုက်ပို့/ဖတ်ပြီး **checksum** ဖြင့်သာ frame boundary ကို ရှာသည်။ `\r\n` သည် handshake/control text (`ROM_HANDSHAKE\r\n`, `ROM_ACK\r\n`, `ROM_STOP\r\n`) အတွက်သာ ဖြစ်သည်။

### $\color{cyan}{\text{လက်ရှိ usage}}$

| လုပ်ဆောင်ချက် | Code | အသေးစိတ် |
| --- | --- | --- |
| PC → MCU | `set_parameter()` — `serial_conn_.Write(binary_payload)` | `sizeof(PC_DATA)` ဖြစ်သော raw binary **32 bytes** ကို တိုက်ရိုက်ရေး; delimiter မပါ |
| MCU → PC | `read_values()` → `try_parse_frame_from_buffer()` | Byte တစ်ခုချင်း `rx_buffer_` ထဲထည့်ပြီး 72 bytes ပြည့်တိုင်း `calculateChecksumForMcuData()` နှင့် စစ်သည်; မကိုက်လျှင် 1 byte ရွှေ့ပြီး ပြန်ရှာ (checksum-based resync) |
| Frame delimiter | — | Protocol 2 data frame တွင် **မရှိပါ** |
| `\r\n` | `send_msg()` / `send_msgs()` — handshake, ACK, STOP | Text command များအတွက်သာ |

### $\color{cyan}{\text{`\r\n` ထပ်ထည့်လျှင် ဘာဖြစ်မလဲ}}$

1. `sizeof(PC_DATA)` / `sizeof(MCU_DATA)` ပေါ်အခြေခံထားသော parser နှင့် မကိုက်တော့ပါ — packet အရွယ်အစားက 32 → **34 B**, 72 → **74 B** ဖြစ်သွားမည်။
2. Firmware transmitter/receiver နှစ်ဖက်လုံး delimiter ထည့်/ဖယ်ရှားရမည်; script ထဲက `PC_DATA_BYTES = 32`, `MCU_DATA_BYTES = 72` ကိုပါ ပြောင်းရမည်။
3. Binary payload ထဲ `0x0D 0x0A` bytes များ မတော်တဆပါနိုင်သဖြင့် delimiter တစ်ခုတည်းဖြင့် frame ခွဲခြင်းက မလုံခြုံပါ။ Checksum + fixed length က ပိုကောင်းသည်။

**နိဂုံး —** Protocol 2 ကို raw binary + checksum အဖြစ် ဆက်သုံးပါ; `\r\n` ထပ်မထည့်ပါနှင့်။

---

## $\color{red}{\text{Q4. cmd vel timeout နဲ့ STM32 PC data timeout က ဘာတွေလဲ? ဘယ်လိုအလုပ်လုပ်သလဲ?}}$

### $\color{cyan}{\text{1. ROS 2 `cmd_vel_timeout` — 0.5 s}}$

`diffbot_controllers.yaml` ထဲက `diffbot_base_controller.cmd_vel_timeout: 0.5` s သည် **ROS controller-level command timeout** ဖြစ်သည်။

- `/cmd_vel` message ရောက်တိုင်း callback က နောက်ဆုံးရောက်ချိန်ကို update လုပ်သည် (event-driven)။
- `diffbot_base_controller.update()` တစ်ကြိမ်စီတွင် နောက်ဆုံး `/cmd_vel` ရောက်ခဲ့သည်မှာ `cmd_vel_timeout` (0.5 s) ကျော်သွားပြီလား စစ်သည်။
- **ကျော်သွားလျှင်** wheel command ကို **သုည velocity** သို့ ပြောင်းပြီး robot ကို ရပ်စေသည်။
- `update()` က CM rate ဖြင့်သာ run သဖြင့် အမှန်တကယ်ရပ်သည့်အချိန်သည် `0.5 s + တစ် cycle` ခန့်ဖြစ်သည် — 100 Hz တွင် 0.5–0.51 s (cycle 50 ခု)။
- Timeout ဖြစ်သော်လည်း ROS က `PC_DATA` (RPM=0) ကို 100 Hz အတိုင်း ဆက်ပို့နေဆဲဖြစ်သည်။ ထို့ကြောင့် STM32 PC-data timeout ကို ဤအချက်က မတွန်းလှန်ပါ။

### $\color{cyan}{\text{2. STM32 PC-data timeout — 2 s}}$

Firmware Version 4 သည် PC ဆီက data **2 s** မရရှိလျှင် auto-disable လုပ်သည်။

- Normal streaming အတွင်း PC data (`PC_DATA` 32 B) ရောက်တိုင်း timeout counter ကို reset လုပ်သည်။
- 2 s ကြာအောင် data တစ်ခုမှမရလျှင် STM32 က streaming ကို ရပ်ပြီး RPM = 0 ဖြစ်စေသည်။
- Firmware TIM9 100 Hz tick ဖြင့်တွက်လျှင် 2 s = **200 ticks** ဖြစ်သည်။
- Timeout ဖြစ်ပြီးနောက် STM32 က `MCU_DATA` ပို့ခြင်းရပ်သွားသဖြင့် PC ဘက် `read_values()` က response မရဘဲ timeout/ERROR ဖြစ်နိုင်သည်။ ပြန်စရန် `ROM_HANDSHAKE\r\n` → `ROM_ACK` handshake လိုသည်။
- `on_deactivate()` တွင် PC က `ROM_STOP\r\n` ပို့ပြီး STM32 က ချက်ချင်း streaming ရပ်ကာ RPM=0 လုပ်သည် — 2 s timeout စောင့်ရန် မလို။

### $\color{cyan}{\text{3. နှစ်ခုပေါင်း အလုပ်လုပ်ပုံ}}$

| အခြေအနေ | `cmd_vel_timeout` (0.5 s) | STM32 PC-data timeout (2 s) | ရလဒ် |
| --- | --- | --- | --- |
| Teleop/nav ရပ်သွားသည်၊ ROS loop ဆက်လုပ် | 0.5 s နောက် wheel command = 0; `PC_DATA` zero ကို ဆက်ပို့ | Data ရနေသေးသဖြင့် မတွန်းပါ | Robot က 0.5 s နောက် ရပ်; STM32 streaming ဆက် |
| ROS node/loop သေသွားသည်၊ PC က data မပို့တော့ | Timeout စစ်မည့် `update()` မရှိတော့ | 2 s နောက် STM32 က streaming ရပ် + RPM=0 | Robot က 2 s အောက်ဆုံး runaway မဖြစ်; ပြန်စရန် handshake လို |
| USB cable ဖြုတ်သည် | Controller loop ဆက်လုပ်နိုင်သော်လည်း hardware ERROR/disconnect | PC data မရလျှင် 2 s နောက် STM32 ရပ် | C++ `safe_disconnect()` + STM32 timeout နှစ်လွှာ fail-safe |
| `on_deactivate()` / graceful stop | — | `ROM_STOP\r\n` | ချက်ချင်း streaming ရပ် + RPM=0 |

---

## $\color{red}{\text{Q5. `mcu_to_cm_freq.py` မှာ current 100 Hz design ကို ဘယ်လိုတွက်ထားသလဲ?}}$

**ဖြေ —** Script ရဲ့ default က `--mcu-hz 100` ဖြစ်ပြီး auto mode က CM rate နှင့် baud ကို အလိုအလျောက်ရွေးသည်။

```bash
cd /home/mr_robot/Desktop/control_designs

# Auto: current default 100 Hz
python3 scripts/mcu_to_cm_freq.py

# Current configured design (460800 bps) ကို တိုက်ရိုက်စစ်
python3 scripts/mcu_to_cm_freq.py --mcu-hz 100 --cm-hz 100 --baud 460800

# Lowest standard baud (230400) နှင့် 100 Hz coverage စစ်
python3 scripts/mcu_to_cm_freq.py --mcu-hz 100 --cm-hz 100 --baud 230400
```

### $\color{cyan}{\text{Auto mode output (default overhead 1 ms, reserve 20%)}}$

| အချက် | ရလဒ် |
| --- | --- |
| STM32 firmware/TX rate | **100 Hz** ($T_s = 10$ ms) |
| Protocol 2 packet | `PC_DATA` 32 B, `MCU_DATA` 72 B, sequential 104 B |
| Minimum baud (budget) | **148,571.4 bps** |
| Next standard baud | **230400 bps** |
| Selected baud | **230400 bps** |
| `controller_manager.update_rate` | **100 Hz** |
| Coverage | **100%** |
| MCU wire per CM cycle | 3.125 ms |
| PC wire per CM cycle | 1.389 ms |
| Total used (wire + overhead 1 ms) | **5.514 ms** (55.1% of 10 ms) |
| Usable budget after 20% reserve | 8.000 ms |
| Reserve remaining | **2.486 ms** |
| Suggested data read timeout | ≤ 6.25 ms (script clamps recommendation to 3–5 ms; current config uses 3 ms) |
| Status | **FULL_COVERAGE** |

Configured design (`--baud 460800`) —

| အချက် | ရလဒ် |
| --- | --- |
| Selected baud | **460800 bps** |
| MCU wire per CM cycle | 1.562 ms |
| PC wire per CM cycle | 0.694 ms |
| Total used (wire + overhead 1 ms) | **3.257 ms** (32.6% of 10 ms) |
| Remaining slack | **6.743 ms** (67.4%) |
| Status | **FULL_COVERAGE** |

### $\color{cyan}{\text{Formula}}$

$$
T_b = \frac{10}{B},\qquad
T_{pc} = 32T_b,\qquad
T_{mcu} = 72T_b,\qquad
T_{seq} = 104T_b
$$

100 Hz CM ($T_{cm}=10$ ms) နှင့် 1:1 coverage အတွက် —

$$
T_{wire,usable} = (1-r)T_{cm} - C_o = 0.8 \times 10 - 1 = 7\,\text{ms}
$$

$$
B_{min} = \max\left(
\frac{104 \times 10 \times 1000}{7},\;
72 \times 10 \times 100,\;
32 \times 10 \times 100
\right)
= \mathbf{148{,}571.4\,\text{bps}}
$$

### $\color{cyan}{\text{Child frequency recommendations}}$

Script က CM rate ထက် မကျော်အောင် cap လုပ်ပြီး အောက်ပါတို့ကို အကြံပြုသည် —

| Child | Requested | Recommended @ CM 100 Hz |
| --- | ---: | ---: |
| `joint_state_broadcaster` (`/joint_states` throttled) | 50 Hz | 50 Hz |
| `diffbot_base_controller.publish_rate` (`/odom`, `/tf`) | 50 Hz | 50 Hz |
| `cmd_vel` input | 50 Hz | 50 Hz |
| `gpio_controller` IO (`io_status_publish_rate_hz`) — 10 topics | 1 Hz | 1 Hz |
| `gpio_controller` power (`power_status_publish_rate_hz`) — 3 topics | 1 Hz | 1 Hz |
| `gpio_controller` safety (`safety_status_publish_rate_hz`) — 5 topics | 10 Hz | 10 Hz |
| `gpio_controller` IMU (`imu_status_publish_rate_hz`) — 2 topics | 100 Hz | 100 Hz |

### $\color{cyan}{\text{သတိထားရမည့်အချက်များ}}$

- Script ရဲ့ `--overhead-ms` (default 1 ms) နှင့် `--reserve` (default 0.20) သည် **assumption** များဖြစ်သည်။ Target PC ပေါ်တွင် controller/DDS overhead ကို တိုင်းပြီး `--overhead-ms` ပြန်ထည့်သင့်သည်။
- Script က timing/bandwidth ကိုသာ တွက်သည်; firmware TIM9 100 Hz scheduler, timeout ticks (200), IMU 100 Hz @ 400 kHz, buffer/jitter နှင့် USB latency တို့ကို သီးခြားစစ်ရမည်။
- Current configured baud သည် 460800 ဖြစ်သော်လည်း auto mode က lowest feasible standard baud 230400 ကို ရွေးသည်။ နှစ်ခုလုံး 100% coverage ဖြစ်ပြီး 460800 သည် margin ပိုရှိသည်။

---

References:

- [ROS 2 Control Frequency နှင့် Time Extraction](03_ros2_control.md)
- [Communication Frequency နှင့် UART/Protocol 2](02_with_communication_frequency.md)
- [STM32 → Controller Manager Frequency Design](../scripts/readme/04_mcu_to_cm_freq.md)
- [`scripts/mcu_to_cm_freq.py`](../scripts/mcu_to_cm_freq.py)
- [`rom_communication.h`](cpp_sample/rom_communication.h)
- [`stm32_comms.hpp`](cpp_sample/stm32f4_system_interface_gpio/hardware/include/stm32f4_system_interface_gpio/stm32_comms.hpp)
- [`diffbot_system.cpp`](cpp_sample/stm32f4_system_interface_gpio/hardware/diffbot_system.cpp)
- [`diffbot_controllers.yaml`](cpp_sample/stm32f4_system_interface_gpio/bringup/config/diffbot_controllers.yaml)
- [STM32 Firmware Package README](cpp_sample/stm32f4_system_interface_gpio/hardware/include/stm32f4_system_interface_gpio/README.md)
