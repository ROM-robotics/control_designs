# $\color{#00c853}{\text{stm32f4\_system\_interface\_gpio — ROS 2 Control Frequency နှင့် Time Extraction}}$

> **Backup —** This file is synced with the current 100 Hz documentation in [03_ros2_control.md](03_ros2_control.md). Use 03_ros2_control.md as the primary reference.

`readme/cpp_sample/stm32f4_system_interface_gpio` package က ROS 2 Humble ၏ `ros2_control` (`SystemInterface` + `GPIOController`) နှင့် Protocol 2 binary serial data ကို အသုံးပြုထားပါတယ်။ ဒီစာတမ်းမှာ package တစ်ခုလုံးထဲက **frequency အားလုံး**၊ **time/duration အားလုံး** နဲ့ **UART/Protocol 2 timing** များကို စုစည်းပြီး [readme 01](01_bw_frequency_to_sampling_frequency.md) ရဲ့ Control Bandwidth/Sampling Frequency နှင့် [readme 02](02_with_communication_frequency.md) ရဲ့ UART/Protocol 2 ဆက်စပ်မှုတို့ကို ချိတ်ဆက်ထားပါတယ်။

> Package root — `readme/cpp_sample/stm32f4_system_interface_gpio/`
> Package ထဲက `hardware/include/stm32f4_system_interface_gpio/rom_communication.h` နှင့် `readme/cpp_sample/rom_communication.h` သည် တူညီသော Protocol 2 definition ဖြစ်ပါတယ်။

---

## $\color{red}{\text{အဓိကကိန်းဂဏန်းများ (Quick Summary)}}$

| အမျိုးအစား | တန်ဖိုး | Period / ဆက်စပ်ချိန် |
| --- | --- | --- |
| ROS 2 Controller Manager `update_rate` | **100 Hz** | $T_s = 10\,\text{ms}$ |
| STM32 firmware control / telemetry rate | **100 Hz** | $T_s = 10\,\text{ms}$ |
| `diffbot_base_controller` `publish_rate` | **50 Hz** | $T_s = 20\,\text{ms}$ |
| UART | **460800 baud, 8N1** | 1 byte = 21.701 µs |
| Protocol 2 `PC_DATA` | **32 bytes** | Wire time **0.694 ms** |
| Protocol 2 `MCU_DATA` | **72 bytes** | Wire time **1.562 ms** |
| Serial data timeout | **3 ms** | `timeout_ms = 3` |
| Handshake ACK timeout | **1000 ms** | `handshake_timeout_ms = 1000` |
| Handshake attempts | **10 attempts** | Worst case **10 s** |
| `cmd_vel_timeout` | **0.5 s** | 500 ms = 100 Hz loop ရဲ့ 50 cycle |
| STM32 PC-data timeout | **2 s** | 2000 ms = 100 Hz loop ရဲ့ 200 cycle |
| GPIO status total | **263 msg/s** | IO 10×1 + power 3×1 + safety 5×10 + IMU 2×100 |
| Log throttle interval | **5000 ms** | 5 s (log သာ) |
| TUI render / spin poll | **10 Hz / 5 ms** | 100 ms / ~200 Hz (UI thread သာ) |

---

## $\color{red}{\text{Package ထဲက Frequency များ}}$

| Frequency / Rate | တန်ဖိုး | Period | ရင်းမြစ် | အဓိပ္ပာယ် |
| --- | --- | --- | --- | --- |
| `controller_manager` `update_rate` | **100 Hz** | 10 ms | `bringup/config/diffbot_controllers.yaml` | ros2_control ၏ `read()`၊ controller `update()`၊ `write()` လည်ပတ်သည့် အဓိက loop |
| `diffbot_base_controller` `publish_rate` | **50.0 Hz** | 20 ms | `bringup/config/diffbot_controllers.yaml` | Odometry/TF publish rate |
| `joint_state_broadcaster` / `gpio_controller` update | **100 Hz** (inherited) | 10 ms | `bringup/config/diffbot_controllers.yaml` | သီးခြား update rate မရှိ။ controller_manager update rate အတိုင်း run သည် |
| STM32 firmware control / streaming loop | **100 Hz** | 10 ms | `hardware/include/.../README.md`, firmware Version 4 | TIM9 100 Hz tick; IMU 100 Hz @ 400 kHz; Protocol 2 telemetry 100 Hz |
| TUI display ROS spin thread | **~200 Hz** (sleep 5 ms) | 5 ms | `hardware/display.cpp` | `rclcpp::spin_some()` polling သာ။ Control loop မဟုတ်ပါ |
| TUI display render loop | **~10 Hz** (sleep 100 ms) | 100 ms | `hardware/display.cpp` | ncurses screen refresh rate |
| Documentation teleop example | **50 Hz** | 20 ms | `doc/userdoc.rst` | `ros2 topic pub --rate 50` ဥပမာ |
| UART baud rate (configured) | **460800** | 1 byte = 21.701 µs | `diffbot.ros2_control.xacro` | 8N1 ဖြင့် 46,080 bytes/s |
| Protocol 2 `PC_DATA` theoretical max rate | **1,440 packets/s** | 0.694 ms | Derived (32 B @ 460800 8N1) | One-way capacity |
| Protocol 2 `MCU_DATA` theoretical max rate | **640 packets/s** | 1.562 ms | Derived (72 B @ 460800 8N1) | One-way capacity |
| Sequential PC+MCU exchange max rate | **443.08 exchanges/s** | 2.257 ms | Derived (104 B @ 460800 8N1) | Read → write တစ်ဆက်တည်း |

- `hardware/include/stm32f4_system_interface_gpio/stm32_comms.hpp` ရဲ့ `convert_baud_rate()` သည် 460800 နှင့် 921600 အထိ support လုပ်ထားသည်။ မသိသော baud ဖြစ်လျှင် 115200 သို့ fallback ဖြစ်သည်။
- `diffbot.ros2_control.xacro` တွင် `loop_rate` နှင့် `pid_*` parameter များ မပါတော့ပါ။ Loop rate ကို `controller_manager.update_rate` တစ်ခုတည်းက သတ်မှတ်သည်။

---

## $\color{red}{\text{Package ထဲက Time / Duration များ}}$

| Time / Timeout | တန်ဖိုး | ရင်းမြစ် | အသေးစိတ် |
| --- | --- | --- | --- |
| Control loop period $T_s$ | **10 ms** | `diffbot_controllers.yaml` | 100 Hz controller_manager loop |
| Serial data timeout `timeout_ms` | **3 ms** | `diffbot.ros2_control.xacro` → `diffbot_system.cpp` → `stm32_comms.hpp` | `read_values()` ၏ byte တစ်ခုချင်း `ReadByte()` အတွက် timeout |
| Handshake timeout `handshake_timeout_ms` | **1000 ms** (1 s) | `diffbot.ros2_control.xacro` → `stm32_comms.hpp` | `send_msg()` ၏ `ReadLine()` က `ROM_ACK` အတွက် စောင့်သည့် timeout |
| Handshake attempts | **10 attempts** | `diffbot_system.cpp` | `ROM_HANDSHAKE\r\n` ကို 10 ကြိမ်အထိ ပို့သည် |
| Handshake worst-case duration | **≈10 s** | Derived (10 × 1000 ms) | Attempt 10 ခုလုံး timeout ဖြစ်လျှင် `on_activate()` က 10 s ခန့် block ဖြစ်နိုင်သည် |
| `cmd_vel_timeout` | **0.5 s** (500 ms) | `diffbot_controllers.yaml` | `/cmd_vel` မလာလျှင် command ကို zero လုပ်သည်။ 100 Hz loop မှာ cycle 50 ခု |
| STM32 PC-data timeout | **2 s** | firmware Version 4 | PC ဆီက data 2 s မရရှိလျှင် streaming/RPM ကို auto-disable လုပ်သည်။ 100 Hz tick 200 ခု |
| Log throttle interval | **5000 ms** (5 s) | `diffbot_system.cpp` | `RCLCPP_*_THROTTLE` အတွက်သာ |
| TUI spin poll sleep | **5 ms** | `hardware/display.cpp` | ~200 Hz polling (UI thread) |
| TUI render sleep | **100 ms** | `hardware/display.cpp` | ~10 Hz refresh |
| Teleop example publish period | **20 ms** | `doc/userdoc.rst` | 50 Hz example command |
| `on_deactivate()` ROM_STOP | **no wait / no timeout** | `diffbot_system.cpp` | `ROM_STOP\r\n` ကို flush + write သာ လုပ်ပြီး response မစောင့်ပါ |
| UART 1 byte time (8N1) | **21.701 µs** | Derived: $10/460800$ | Start 1 + Data 8 + Stop 1 = 10 bits |
| UART theoretical throughput | **46,080 bytes/s** | Derived: $460800/10$ | 8N1 payload capacity |

> **Timeout သတိပေးချက် —** `timeout_ms = 3 ms` သည် 460800 baud မှာ `MCU_DATA` frame တစ်ခု၏ wire time (1.562 ms) ထက် ကြီးသော်လည်း 10 ms CM cycle ရဲ့ တစ်စိတ်တစ်ပိုင်းသာ ဖြစ်သည်။ သို့သော် `read_values()` သည် byte တစ်ခုစီအတွက် timeout ကို ပြန်စတွက်သဖြင့် partial byte များ ရနေလျှင် စုစုပေါင်း frame ဖတ်ချိန် 3 ms ကျော်နိုင်သည်။ Frame မလာလျှင် `read()` က 3 ms block ဖြစ်နိုင်ပြီး 10 ms cycle ရဲ့ 30% ကို ယူမည်။

---

## $\color{red}{\text{Protocol 2 Packet Size နှင့် UART Timing}}$

### $\color{cyan}{\text{Data Structure အရွယ်အစား}}$

| Struct | Field ဖွဲ့စည်းပုံ | Bytes |
| --- | --- | --- |
| `PC_DATA` (PC→MCU, 15 tokens) | `int16_t` 14 ခု = 28 B + `int32_t checksum` = 4 B | **32 bytes** |
| `MCU_DATA` (MCU→PC, 25 tokens) | `int16_t` 15 ခု = 30 B + `int32_t` 2 ခု = 8 B + `float` 7 ခု = 28 B + `int32_t checksum` = 4 B + alignment padding 2 B | **72 bytes** |

- `PC_DATA` တွင် padding မရှိပါ။
- `MCU_DATA` တွင် 2 bytes padding ပါသဖြင့် **72 B** ဖြစ်သည်။
- `stm32_comms.hpp` အရ `kMcuFrameSize = sizeof(MCU_DATA) = 72 B`၊ `kMaxRxBufferSize = 72 × 4 = 288 B` ဖြစ်သည်။
- `set_parameter()` က raw binary 32 bytes ကို တိုက်ရိုက်ရေးပြီး `read_values()` က raw byte stream ထဲမှ 72-byte frame ကို checksum စစ်ပြီး ရှာသည်။ Protocol 2 data တွင် `\r\n` delimiter မပါပါ။ `\r\n` သည် `ROM_HANDSHAKE\r\n`, `ROM_STOP\r\n` စသည့် text command အတွက်သာ ဖြစ်သည်။

### $\color{cyan}{\text{Wire Time တွက်ချက်မှု (460800 baud, 8N1)}}$

8N1 မှာ byte တစ်ခုလျှင် 10 bits ဖြစ်သဖြင့် —

$$
T_{\text{bytes}} = \frac{\text{bytes} \times 10}{460800}
$$

| Packet | Bytes | Bits (8N1) | Wire time | Max one-way rate | 100 Hz မှာ Line utilization |
| --- | --- | --- | --- | --- | --- |
| `PC_DATA` | 32 | 320 | **0.694 ms** | **1,440 Hz** | **6.94%** |
| `MCU_DATA` | 72 | 720 | **1.562 ms** | **640 Hz** | **15.62%** |
| နှစ်ခုပေါင်း (sequential) | 104 | 1040 | **2.257 ms** | **443.08 Hz** | **22.57%** |
| Sequential + 1 ms overhead | — | — | **3.257 ms** | — | **32.57%** |

> UART သည် full-duplex ဖြစ်သောကြောင့် direction တစ်ခုစီကို 460800 bps သီးခြားရသည်။ Software က `read()` ပြီးမှ `write()` လုပ်သည့် sequential budget အနေဖြင့် 2.257 ms ဖြစ်ပြီး 10 ms period ရဲ့ 22.57% သာ သုံးသည်။ အနည်းဆုံး budget baud (overhead 1 ms, reserve 20%) မှာ 148,571.4 bps ဖြစ်သဖြင့် 230400 bps ဖြင့်လည်း ရနိုင်သည်။ လက်ရှိ config သည် margin ပိုရှိစေရန် **460800 bps** ကို အသုံးပြုထားသည်။

### $\color{cyan}{\text{Period များနှင့် နှိုင်းယှဉ်ခြင်း}}$

| Loop / Period | `PC_DATA` 0.694 ms | `MCU_DATA` 1.562 ms | Sequential 2.257 ms |
| --- | --- | --- | --- |
| ROS 100 Hz ($T_s = 10$ ms) | 6.94% | 15.62% | 22.57% |
| STM32 firmware 100 Hz ($T_s = 10$ ms) | 6.94% | 15.62% | 22.57% |
| 200 Hz (design check, $T_s = 5$ ms) | 13.89% | 31.25% | 45.14% |

- 460800 baud မှာ 100 Hz Protocol 2 (32 B + 72 B) သည် sequential အနေဖြင့်ပါ slack **7.743 ms** ကျန်သဖြင့် အလွန်လုံခြုံသည်။

---

## $\color{red}{\text{ROS 2 Control Loop နှင့် Serial Timing ဖွဲ့စည်းပုံ}}$

```mermaid
flowchart LR
    subgraph ROS["ROS 2 / PC — 100 Hz (Ts = 10 ms)"]
        CM["controller_manager\nupdate_rate = 100 Hz"]:::ctrl
        HW["ROMDynamicsStm32Hardware\nread() → write()"]:::hw
        DDC["diffbot_base_controller\npublish_rate = 50 Hz\ncmd_vel_timeout = 0.5 s"]:::ctrl
        GC["gpio_controller\n100 Hz update\n263 status msg/s"]:::ctrl
        TUI["display TUI\nrender 10 Hz\nspin poll 5 ms"]:::ui
    end

    subgraph LINK["UART 460800 8N1 — Protocol 2"]
        PC["PC_DATA 32 B\n0.694 ms"]:::pc
        MCU["MCU_DATA 72 B\n1.562 ms"]:::mcu
    end

    subgraph STM["STM32F4 — Version 4 100 Hz (Ts = 10 ms)"]
        FW["TIM9 10 ms scheduler\nIMU 100 Hz · telemetry 100 Hz\nPC timeout 2 s"]:::fw
    end

    CM --> HW
    DDC --> HW
    GC --> HW
    HW --> PC --> FW
    FW --> MCU --> HW
    DDC -. "cmd_vel timeout 500 ms" .-> DDC
    TUI -. "subscribe topics" .-> DDC
    TUI -. "subscribe 20 status topics" .-> GC

    classDef ctrl fill:#C2C3FF,stroke:#2B2579,color:#2B2579,stroke-width:2px
    classDef hw fill:#E8E9F4,stroke:#3B3A8C,color:#242220,stroke-width:2px
    classDef pc fill:#FFD9C7,stroke:#FC532B,color:#242220,stroke-width:2px
    classDef mcu fill:#D6ECF7,stroke:#1565C0,color:#242220,stroke-width:2px
    classDef fw fill:#DDF3D5,stroke:#2E7D32,color:#242220,stroke-width:2px
    classDef ui fill:#FEFEFE,stroke:#94A3B8,color:#242220,stroke-width:2px
```

အဓိကလည်ပတ်ပုံ —

1. `controller_manager` က 10 ms တစ်ချိန်စီ `hardware read()` → controllers `update()` → `hardware write()` ကို ခေါ်သည်။
2. `read()` က 72-byte `MCU_DATA` ကို checksum စစ်ပြီး wheel position/velocity နှင့် `hw_gpio_states[0..19]` ကို update လုပ်သည်။
3. `joint_state_broadcaster` က local `/joint_state_broadcaster/joint_states` ကို 100 Hz ထုတ်ပြီး `topic_tools throttle` က `/joint_states` ကို **50 Hz** ဖြစ်စေသည်။
4. `diffbot_base_controller` က wheel command/timeout ကို 100 Hz တွက်ပြီး `/odom` နှင့် `/tf` ကို `publish_rate: 50.0` အတိုင်း **50 Hz** ထုတ်သည်။
5. `gpio_controller` က update တစ်ကြိမ်လျှင် group decimation timer များအတိုင်း status topic များ publish လုပ်ပြီး command subscription 12 ခုမှ command ကို command interface ထဲ ရေးသည်။
6. `write()` က wheel command (rad/s) ကို RPM သို့ပြောင်း (`× 9.54929658551`, $60/2\pi$) ပြီး GPIO command များနှင့်အတူ 32-byte `PC_DATA` ကို ပို့သည်။
7. STM32 firmware Version 4 သည် TIM9 100 Hz tick ဖြင့် main-loop scheduler ကို run ပြီး IMU ကို 100 Hz @ I2C1 400 kHz ဖတ်ကာ telemetry ကို 100 Hz ပို့သည်။ PC stream 2 s မရလျှင် streaming/RPM ကို auto-disable လုပ်သည်။

---

## $\color{red}{\text{GPIO Controller Status Groups}}$

`gpio_controller` သည် status topic 20 ခုကို `/gpio_controller/<name>/status` အောက်တွင် publish လုပ်ပြီး `/gpio_controller/<name>/command` (`std_msgs/Float32`) 12 ခုကို subscribe လုပ်သည်။

> **အရေးကြီး —** `gpio_controller` တွင် သီးခြား update rate မရှိပါ။ `update()` သည် `controller_manager.update_rate` **100 Hz** အတိုင်း run ပြီး status topic များကို `is_periodic_publish_due()` ဖြင့် group အလိုက် decimate လုပ်သည်။ ထို့ကြောင့် parameter rate သည် CM rate ထက် မမြန်နိုင်ပါ။

| Parameter | Rate | Topics | Count | စုစုပေါင်း msg/s |
| --- | ---: | --- | ---: | ---: |
| `io_status_publish_rate_hz` | **1 Hz** | `led1`–`led4`, `gpio1`–`gpio4`, `adc1`–`adc2` | 10 | 10 |
| `power_status_publish_rate_hz` | **1 Hz** | `temperature`, `volt`, `ampere` | 3 | 3 |
| `safety_status_publish_rate_hz` | **10 Hz** | `estop`, `shutdown`, `bump`, `cliff`, `ir` | 5 | 50 |
| `imu_status_publish_rate_hz` | **100 Hz** | `yaw_velocity`, `yaw_heading` | 2 | 200 |
| **Total** | | | **20** | **263 msg/s** |

- Command subscriptions 12 ခု — `led1`–`led4`, `gpio1`–`gpio4`, `adc1`–`adc2`, `estop`, `shutdown`။ Callback ရောက်တိုင်း shared pointer ကို update လုပ်ပြီး နောက် `update()` (≤10 ms) တွင် `command_interfaces_` ထဲ ရေးသည်။
- `estop` state ကို publish မလုပ်မီ `receive_data.estop_status ^ 1` ဖြင့် invert လုပ်သည်။ `shutdown` state က `receive_data.emergency_shutdown` ဖြစ်သည်။
- Parameter အမည်ဟောင်း `slow_status_publish_rate_hz` ကို IO (10 topics) နှင့် power (3 topics) ဟူ၍ ခွဲထုတ်ပြီး `yaw_status_publish_rate_hz` ကို `imu_status_publish_rate_hz` အဖြစ် ပြောင်းထားသည်။

---

## $\color{red}{\text{Readme 01 — Control Bandwidth / Sampling Frequency နှင့် ဆက်စပ်ခြင်း}}$

Readme 01 ရဲ့ guideline များမှာ —

- First-order plant $G(s)=\dfrac{K}{\tau s+1}$ အတွက် $f_{BW} \approx \dfrac{1}{2\pi\tau}$
- Sampling guideline $T_s \leq \tau/10$ (သို့) $f_s \geq 10 \sim 20 \times f_{BW}$

| Loop | $f_s$ | $T_s$ | Guideline အရ ရနိုင်သော $f_{BW}$ | မှတ်ချက် |
| --- | --- | --- | --- | --- |
| STM32 firmware control loop | **100 Hz** | **10 ms** | **5–10 Hz** | Current firmware sampling / inner loop rate |
| ROS `controller_manager` (read/update/write) | **100 Hz** | **10 ms** | **5–10 Hz** | Firmware rate နှင့် 1:1 coverage |
| `diffbot_base_controller` publish | **50 Hz** | **20 ms** | 2.5–5 Hz (publish rate guideline) | Odometry/TF အတွက် သင့်တော် |
| `/joint_states` throttled | **50 Hz** | **20 ms** | — | Raw local topic က 100 Hz |
| `gpio_controller` safety group | **10 Hz** | **100 ms** | — | Monitoring/secondary reaction |
| `gpio_controller` IMU group | **100 Hz** | **10 ms** | — | CM rate နှင့် တူညီ (cap) |

`diffbot.ros2_control.xacro` တွင် `loop_rate` မပါတော့သလို `diffbot_system.cpp` ကလည်း မဖတ်ပါ။ PID parameter များလည်း မပါပါ။ Motor velocity inner loop သည် firmware ဘက်ရဲ့ 100 Hz scheduler တွင် run သည်ဟု firmware Version 4 documentation က ဖော်ပြထားသည်။

---

## $\color{red}{\text{Readme 02 — UART / Protocol 2 နှင့် ဆက်စပ်ခြင်း}}$

| အချက် | Readme 02 concept | ဒီ Package တွင် အမှန်တကယ် |
| --- | --- | --- |
| `PC_DATA` | Protocol 2 binary | **32 B** → **0.694 ms** @ 460800 |
| `MCU_DATA` | Protocol 2 binary | **72 B** → **1.562 ms** @ 460800 |
| Data framing | raw binary + checksum | `set_parameter()` raw 32 B ရေး; `read_values()` 72 B checksum frame ရှာ |
| Control loop | 100 Hz current design | ROS **100 Hz (10 ms)**၊ STM32 **100 Hz (10 ms)** |
| Baud | 460800 8N1 | **460800 8N1** (`diffbot.ros2_control.xacro`) |
| Serial timeout | data read timeout < cycle | `timeout_ms = 3 ms`; handshake `1000 ms` |

UART utilization at 100 Hz / 460800 —

- **PC→MCU (`PC_DATA`)** — 32 B × 100 = 3,200 B/s → **6.94%** of 46,080 B/s
- **MCU→PC (`MCU_DATA`)** — 72 B × 100 = 7,200 B/s → **15.62%** of 46,080 B/s
- **Sequential (read + write)** — 104 B × 100 = 10,400 B/s → **22.57%**; period 10 ms ထဲ 2.257 ms

---

## $\color{red}{\text{ကွာဟမှုများနှင့် သတိထားရမည့်အချက်များ}}$

1. **Controller update rate ကို YAML ကသာ သတ်မှတ်သည်**
   - `diffbot_controllers.yaml` ရဲ့ `controller_manager.update_rate: 100` က `read()` / controller `update()` / `write()` အားလုံးကို 100 Hz ဖြစ်စေသည်။
   - `gpio_controller`, `joint_state_broadcaster`, `diffbot_base_controller` တို့သည် သီးခြား timer မရှိဘဲ ထို cycle တစ်ခုတည်းကို မျှသုံးသည်။

2. **`timeout_ms = 3` သည် per-byte timeout ဖြစ်သည်**
   - `ReadByte()` တစ်ချက်စီအတွက် 3 ms timeout ဖြစ်သဖြင့် partial byte များ အချိန်မှန် ရနေလျှင် frame တစ်ခုလုံး၏ စုစုပေါင်းဖတ်ချိန် 3 ms ကျော်နိုင်သည်။
   - 460800 baud တွင် frame တစ်ခုလုံး wire time 1.562 ms သာဖြစ်သော်လည်း frame မလာလျှင် `read()` က 3 ms (10 ms cycle ရဲ့ 30%) block ဖြစ်နိုင်သည်။
   - Handshake ACK အတွက် timeout ကို `handshake_timeout_ms = 1000` ဖြင့် သီးခြားခွဲထားပြီးဖြစ်သည်။

3. **Handshake worst-case block**
   - `on_activate()` ကို 10 ကြိမ်အထိ ကြိုးစားနိုင်ပြီး attempt တစ်ခုလျှင် 1000 ms timeout ဖြစ်သဖြင့် ACK မရလျှင် 10 s ခန့် block ဖြစ်နိုင်သည်။

4. **`cmd_vel_timeout` နှင့် STM32 PC-data timeout**
   - ROS `cmd_vel_timeout = 0.5 s` သည် 100 Hz loop cycle **50 ခု** နှင့် ညီသည်။ Wall-clock timeout ဖြစ်သဖြင့် loop rate ပြောင်းလျှင် စက္ကန့်တန်ဖိုး မပြောင်းရပါ။
   - STM32 PC-data timeout 2 s သည် 100 Hz tick **200 ခု** ဖြစ်သည်။ ROS timeout ထက် ကြီးသဖြင့် normal command ပျောက်ခြင်းကို ROS က အရင်ဖမ်းပြီး system/cable failure ကို STM32 က ဖမ်းသည်။

5. **TUI နှင့် teleop example သည် Control Loop မဟုတ်ခြင်း**
   - `display.cpp` ရဲ့ 5 ms spin poll နှင့် 100 ms render သည် monitor UI အတွက်သာ ဖြစ်သည်။
   - 50 Hz teleop example သည် `/cmd_vel` publish example သာဖြစ်ပြီး CM 100 Hz loop ကို မပြောင်းလဲစေပါ။

6. **UART / USB မှတ်ချက်**
   - Firmware UART3 PC mode init က 115200 bps ဖြစ်ပြီး USB CDC (`/dev/ROBOTCOM`) ကို အသုံးပြုလျှင် host-side baud (460800) သည် virtual line coding ဖြစ်နိုင်သည်။ သို့ဆိုရာ USB polling/latency ကို လက်တွေ့တိုင်းတာရမည်။
   - UART3 ကို တိုက်ရိုက်သုံးလျှင် firmware UART3 baud ကို host 460800 နှင့် ကိုက်အောင် စစ်ဆေးရမည်။

---

## $\color{red}{\text{သက်ဆိုင်ရာ File နှင့် တန်ဖိုးများ}}$

| File | ထဲတွင်ပါသော Frequency / Time |
| --- | --- |
| `bringup/config/diffbot_controllers.yaml` | `update_rate: 100`, `publish_rate: 50.0`, `cmd_vel_timeout: 0.5`; GPIO rates `1 / 1 / 10 / 100 Hz` |
| `description/ros2_control/diffbot.ros2_control.xacro` | `device=/dev/ROBOTCOM`, `baud_rate=460800`, `timeout_ms=3`, `handshake_timeout_ms=1000`, `enc_counts_per_rev=4096` |
| `hardware/diffbot_system.cpp` | 100 Hz `read()`/`write()` (CM မှ ခေါ်သည်), max handshake 10, `RCLCPP_*_THROTTLE(..., 5000, ...)` |
| `hardware/include/stm32f4_system_interface_gpio/stm32_comms.hpp` | baud list 1200–921600 (460800/921600 ပါဝင်), data `timeout_ms_`, `handshake_timeout_ms_`, `kMcuFrameSize=72`, `kMaxRxBufferSize=288` |
| `hardware/include/stm32f4_system_interface_gpio/rom_communication.h` | `PROTOCOL_2`; `PC_DATA` 32 B, `MCU_DATA` 72 B |
| `hardware/include/stm32f4_system_interface_gpio/README.md` | normal loop 100 Hz, handshake max 10 attempts, STM32 timeout 2 s |
| `hardware/display.cpp` | ROS spin sleep 5 ms (~200 Hz), render sleep 100 ms (~10 Hz) |
| `controllers/gpio_controller.cpp` | no independent update rate — 100 Hz CM update တွင် group decimation ဖြင့် status 20 topics |
| `bringup/launch/popo.launch.py`, `gpio_popo.launch.py` | spawner ordering သာ; rate မသတ်မှတ်ထား |
| `doc/userdoc.rst` | example `ros2 topic pub --rate 50` (20 ms) |

---

## $\color{red}{\text{Q1. Controller Manager ရဲ့ update rate 100 Hz ဆိုတာ ဘာလဲ၊ node/controller တွေရဲ့ frequency ဘယ်လိုဖြစ်မလဲ?}}$

**ဖြေ —** `controller_manager.update_rate: 100` ဆိုတာ ros2_control control loop ရဲ့ target frequency ဖြစ်ပါတယ်။

$$
T_{update} = \frac{1}{100\,\text{Hz}} = 10\,\text{ms}
$$

Cycle တစ်ခုစီမှာ —

1. Hardware interface ရဲ့ `read()` — `MCU_DATA` 72 B ဖတ်၊ state interface update
2. Active controller အားလုံး၏ `update(time, period)` — `joint_state_broadcaster`, `diffbot_base_controller`, `gpio_controller`
3. Hardware interface ရဲ့ `write()` — command interface များကို `PC_DATA` 32 B အဖြစ် MCU ဆီပို့

ဒါကြောင့် `update_rate: 100` က **controller update rate နှင့် hardware read/write rate** နှစ်ခုလုံးကို သတ်မှတ်သည်။ Controller တစ်ခုချင်းစီအတွက် သီးခြား timer မရှိဘဲ 100 Hz cycle ကို မျှသုံးသည်။

| Component | Frequency / Timing | အသေးစိတ် |
| --- | --- | --- |
| `controller_manager` control loop | **100 Hz target** (`10 ms`) | `read()` → controllers `update()` → `write()` |
| `controller_manager` node executor spin | Event-driven | Service/topic/parameter callback များကို ချက်ချင်း လုပ် |
| `joint_state_broadcaster` `update()` | **100 Hz** | Local topic 100 Hz; launch throttle က `/joint_states` ကို 50 Hz |
| `diffbot_base_controller` `update()` | **100 Hz** | Wheel command နှင့် timeout စစ်ဆေးမှု |
| `diffbot_base_controller` odom/TF publish | **50 Hz** | `publish_rate: 50.0` |
| `/cmd_vel` subscription callback | Event-driven (example 50 Hz) | နောက်ဆုံး message ကို နောက် 100 Hz `update()` တွင် သုံးသည် |
| `gpio_controller` `update()` | **100 Hz** | Group decimation ဖြင့် status 20 topics publish; command 12 subscriptions ကို command interface သို့ ရေး |
| `gpio_controller` publish rates | **1 / 1 / 10 / 100 Hz** | IO / power / safety / IMU; CM rate ဖြင့် cap |
| Hardware `read()` / `write()` | **100 Hz** | MCU 100 Hz stream နှင့် 1:1 coverage |
| `display` TUI node | spin poll 5 ms, render 100 ms | CM နှင့် မသက်ဆိုင်ဘဲ သီးခြား run |
| `robot_state_publisher` / `rviz2` / spawner | သီးခြား node များ | CM control loop နှင့် မသက်ဆိုင်ပါ |

### $\color{cyan}{\text{နားလည်ရမည့် အချက်များ}}$

- **Controller များသည် သီးခြား timer များ မဟုတ်ပါ** — controller အားလုံးကို CM cycle တစ်ခုတည်းထဲမှာ အစဉ်လိုက် `update()` ခေါ်သည်။ `read()` + controller update များ + `write()` စုစုပေါင်းသည် 10 ms budget ထဲ ဆံ့ရမည်။
- **100 Hz သည် target rate သာဖြစ်သည်** — `read()` က `timeout_ms = 3 ms` အထိ block ဖြစ်နိုင်သည် သို့မဟုတ် controller update များ စုစုပေါင်း 10 ms ကျော်လျှင် အမှန်တကယ် update frequency က 100 Hz အောက် ကျဆင်းနိုင်သည်။ controller_manager က overrun/missed update warning ထုတ်နိုင်သည်။
- **Topic frequency နှင့် controller update frequency မတူနိုင်ပါ** — `/cmd_vel` ကို 50 Hz ပို့နိုင်သော်လည်း hardware ဆီရောက်သည့် update rate က 100 Hz ဖြစ်သည်။ `/joint_states` နှင့် odom/TF ကို consumer အတွက် 50 Hz သာ ထုတ်သည်။
- **`gpio_controller` status rate သည် CM rate ထက် မမြန်နိုင်ပါ** — လက်ရှိ IMU group 100 Hz သည် CM 100 Hz နှင့် တူညီပြီး အခြား group များ ပိုနည်းသည်။

---

## $\color{red}{\text{Q2. ဘာကြောင့် firmware 100 Hz နှင့် controller\_manager 100 Hz ကို တူညီထားတာလဲ၊ 200 Hz မလိုဘူးလား?}}$

**ဖြေ —** Current firmware Version 4 သည် TIM9 scheduler နှင့် telemetry ကို **100 Hz (10 ms)** ဖြင့် run သည်။ ထို့ကြောင့် `controller_manager.update_rate` ကို **100 Hz** ထားခြင်းဖြင့် —

- MCU frame တစ်ခုစီကို CM cycle တစ်ခုစီက 1:1 (**100% coverage**) ဖတ်နိုင်သည်။
- 460800 baud တွင် sequential wire time 2.257 ms သာ သုံးသဖြင့် 10 ms period ရဲ့ 22.57% ဖြစ်ပြီး margin များစွာ ကျန်သည်။
- ROS/DDS load နှင့် GPIO status load (263 msg/s) ကို လျှော့ထားနိုင်သည်။

200 Hz သည် လိုအပ်ချက်မရှိဘဲ ROS loop load နှင့် serial wire time ကို နှစ်ဆတိုးစေမည်။ လိုအပ်လာပါက firmware scheduler/telemetry နှင့် link ကို အရင်စစ်ပြီး `scripts/mcu_to_cm_freq.py --mcu-hz 200 --cm-hz 200 --baud 460800` ဖြင့် feasibility စစ်နိုင်သည်။ လက်ရှိ 100 Hz design အတွက် default script output မှာ **CM 100 Hz, lowest standard baud 230400, coverage 100%** ဖြစ်ပြီး configured design က margin အတွက် **460800** ကို သုံးထားသည်။

---

## $\color{red}{\text{Q3. GPIO publish rate များကို ဘယ်လိုရွေးထားသလဲ?}}$

| Group | Parameter | Rate | အကြောင်းပြချက် |
| --- | --- | ---: | --- |
| IO | `io_status_publish_rate_hz` | **1 Hz** | LED/GPIO/ADC state သည် နှေးပြီး display/log အတွက်သာ |
| Power | `power_status_publish_rate_hz` | **1 Hz** | Temperature/volt/ampere သည် နှေးသော thermal/power monitor |
| Safety | `safety_status_publish_rate_hz` | **10 Hz** | Monitoring/secondary reaction အတွက် 100 ms latency |
| IMU | `imu_status_publish_rate_hz` | **100 Hz** | yaw ကို ROS-side consumer အတွက် CM rate အထိ ပေးနိုင် |

Hard real-time safety protection (estop/shutdown/bump/cliff/ir) ကို STM32 firmware ရဲ့ 100 Hz loop နှင့် unified safety cutoff က လုပ်ဆောင်သည်။ ROS topic များသည် monitoring နှင့် secondary reaction အတွက်သာ ဖြစ်သည်။ အသေးစိတ်ကို [07_ros2_control_children_of_cm.md](07_ros2_control_children_of_cm.md) တွင် ကြည့်ပါ။
