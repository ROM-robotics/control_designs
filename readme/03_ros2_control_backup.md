# $\color{#00c853}{\text{stm32f4\_system\_interface\_gpio — ROS 2 Control Frequency နှင့် Time Extraction}}$

`readme/cpp_sample/stm32f4_system_interface_gpio` package က ROS 2 Humble ၏ `ros2_control` (`SystemInterface` + `GPIOController`) နှင့် Protocol 2 serial data ကို အသုံးပြုထားပါတယ်။ ဒီစာတမ်းမှာ package တစ်ခုလုံးထဲက **frequency အားလုံး**၊ **time/duration အားလုံး** နဲ့ **UART/Protocol 2 timing** များကို စုစည်းပြီး [readme 01](01_bw_frequency_to_sampling_frequency.md) ရဲ့ Control Bandwidth/Sampling Frequency နှင့် [readme 02](02_with_communication_frequency.md) ရဲ့ UART/Protocol 2 ဆက်စပ်မှုတို့ကို ချိတ်ဆက်ထားပါတယ်။

> Package root — `readme/cpp_sample/stm32f4_system_interface_gpio/`
> Package ထဲက `hardware/include/stm32f4_system_interface_gpio/rom_communication.h` နှင့် `readme/cpp_sample/rom_communication.h` သည် တူညီသော Protocol 2 definition ဖြစ်ပါတယ်။

---

## $\color{red}{\text{အဓိကကိန်းဂဏန်းများ (Quick Summary)}}$

| အမျိုးအစား | တန်ဖိုး | Period / ဆက်စပ်ချိန် |
| --- | --- | --- |
| ROS 2 Controller Manager update rate | **10 Hz** | $T_s = 100\,\text{ms}$ |
| STM32 firmware (package README အရ) | **100 Hz** | $T_s = 10\,\text{ms}$ |
| `diffbot_base_controller` publish rate | **10 Hz** | $T_s = 100\,\text{ms}$ |
| UART | **115200 baud, 8N1** | 1 byte = 86.806 µs |
| Protocol 2 `PC_DATA` | **32 bytes** | Wire time **2.778 ms** |
| Protocol 2 `MCU_DATA` | **72 bytes** | Wire time **6.250 ms** |
| Serial per-call timeout | **1000 ms** | `timeout_ms = 1000` |
| Handshake attempts | **10 attempts** | Worst case **10 s** (တစ်ကြိမ်လျှင် 1 s timeout) |
| `cmd_vel_timeout` | **0.5 s** | 500 ms = ROS loop 10 Hz ရဲ့ 5 cycle |
| STM32 PC-data timeout (doc) | **2 s** | 2000 ms = ROS loop 10 Hz ရဲ့ 20 cycle |
| Log throttle interval | **5000 ms** | 5 s (log သာ) |
| TUI render / spin poll | **10 Hz / 5 ms** | 100 ms / ~200 Hz |

---

## $\color{red}{\text{Package ထဲက Frequency များ}}$

| Frequency / Rate | တန်ဖိုး | Period | ရင်းမြစ် | အဓိပ္ပာယ် |
| --- | --- | --- | --- | --- |
| `controller_manager` `update_rate` | **10 Hz** | 100 ms | `bringup/config/diffbot_controllers.yaml:3` | ros2_control ၏ `read()`၊ controller `update()`၊ `write()` လည်ပတ်သည့် အဓိက loop |
| Hardware `loop_rate` parameter | **10 Hz** | 100 ms | `description/ros2_control/diffbot.ros2_control.xacro:11` | `cfg_.loop_rate` ထဲ parse လုပ်သည်။ သို့သော် C++ hardware code ထဲတွင် နောက်ထပ် အသုံးမပြုပါ |
| `diffbot_base_controller` `publish_rate` | **10.0 Hz** | 100 ms | `bringup/config/diffbot_controllers.yaml:29` | Odometry/TF publish rate |
| `joint_state_broadcaster` / `gpio_controller` update | **10 Hz** (inherited) | 100 ms | `bringup/config/diffbot_controllers.yaml:3` | သီးခြား rate မသတ်မှတ်ထား။ controller_manager update rate အတိုင်း run သည်။ `gpio_controller` က update တစ်ကြိမ်လျှင် status topic 20 ခု publish လုပ်သည် |
| STM32 firmware streaming loop | **100 Hz** | 10 ms | `hardware/include/stm32f4_system_interface_gpio/README.md:31` | 25-token data (MCU→PC) နှင့် 15-token command (PC→MCU)။ Firmware source `main.c` package ထဲ မပါပါ |
| TUI display ROS spin thread | **~200 Hz** (sleep 5 ms) | 5 ms | `hardware/display.cpp:392` | `rclcpp::spin_some()` ကို 5 ms တစ်ခါ poll လုပ်သည်။ Control loop မဟုတ်ပါ |
| TUI display render loop | **~10 Hz** (sleep 100 ms) | 100 ms | `hardware/display.cpp:421,449` | ncurses screen refresh rate |
| Documentation teleop example | **30 Hz** | 33.33 ms | `doc/userdoc.rst:85` | `ros2 topic pub --rate 30` ဥပမာသာ။ Controller configuration မဟုတ်ပါ |
| UART baud rate (configured) | **115200** | 1 byte = 86.806 µs | `diffbot.ros2_control.xacro:15` | 8N1 ဖြင့် 11520 bytes/s |
| Protocol 2 `PC_DATA` theoretical max rate | **360 packets/s** | 2.778 ms | Derived (32 B @ 115200 8N1) | One-way capacity |
| Protocol 2 `MCU_DATA` theoretical max rate | **160 packets/s** | 6.25 ms | Derived (72 B @ 115200 8N1) | One-way capacity |
| Sequential PC+MCU exchange max rate | **110.77 exchanges/s** | 9.028 ms | Derived (104 B @ 115200 8N1) | Read → write တစ်ဆက်တည်း ရေတွက်လျှင် |

`hardware/include/stm32f4_system_interface_gpio/README.md:102` တွင် TIM9 ISR အကြောင်း ဖော်ပြထားသော်လည်း TIM9 frequency ကို package ထဲ မဖော်ပြထားပါ။ `diffbot.ros2_control.xacro.bk` ထဲတွင်လည်း `loop_rate=10`၊ `baud_rate=115200`၊ `timeout_ms=1000` တူညီစွာ ပါရှိပါတယ်။

---

## $\color{red}{\text{Package ထဲက Time / Duration များ}}$

| Time / Timeout | တန်ဖိုး | ရင်းမြစ် | အသေးစိတ် |
| --- | --- | --- | --- |
| Control loop period $T_s$ | **100 ms** | `diffbot_controllers.yaml:3` | 10 Hz controller_manager loop |
| Serial timeout `timeout_ms` | **1000 ms** (1 s) | `diffbot.ros2_control.xacro:16` → `diffbot_system.cpp:48,156` → `stm32_comms.hpp:46` | `ReadLine()` (handshake/ACK) နှင့် `ReadByte()` (frame byte တစ်ခုချင်း) အတွက် timeout |
| Handshake attempts | **10 attempts** | `diffbot_system.cpp:275` | `ROM_HANDSHAKE\r\n` ကို 10 ကြိမ်အထိ ပို့သည်။ Attempt တစ်ခုလျှင် ACK မလာလျှင် 1000 ms စောင့်သည် |
| Handshake worst-case duration | **≈10 s** | Derived (10 × 1000 ms) | Attempt 10 ခုလုံး timeout ဖြစ်လျှင် `on_activate()` က 10 s ခန့် block ဖြစ်နိုင်သည် (write time အပေါ် အနည်းငယ် ထပ်တိုးနိုင်) |
| `cmd_vel_timeout` | **0.5 s** (500 ms) | `diffbot_controllers.yaml:38` | `/cmd_vel` မလာလျှင် 0.5 s နောက် command ကို zero လုပ်သည်။ 10 Hz loop မှာ cycle 5 ခု |
| STM32 PC-data timeout | **2 s** | `hardware/include/.../README.md:43,50` | PC ဆီက data 2 s မရရှိလျှင် STM32 က streaming/RPM ကို auto-disable လုပ်သည် (firmware doc) |
| Log throttle interval | **5000 ms** (5 s) | `diffbot_system.cpp:350,356,374,536` | `RCLCPP_WARN_THROTTLE` / `RCLCPP_ERROR_THROTTLE` အတွက် သာ။ Loop timing မဟုတ်ပါ |
| TUI spin poll sleep | **5 ms** | `hardware/display.cpp:392` | ~200 Hz polling |
| TUI render sleep | **100 ms** | `hardware/display.cpp:449` | ~10 Hz refresh |
| Teleop example publish period | **33.33 ms** | `doc/userdoc.rst:85` | 30 Hz example command |
| `on_deactivate()` ROM_STOP | **no wait / no timeout** | `diffbot_system.cpp:321` | `send_msgs("ROM_STOP\r\n")` သည် flush + write သာ လုပ်ပြီး response မစောင့်ပါ |
| `on_configure()` serial open | **explicit timeout မသတ်မှတ်ထား** | `diffbot_system.cpp:156` | `Open()` နှင့် `SetBaudRate()` သာ ခေါ်သည်။ `timeout_ms` ကို နောက်ပိုင်း read/write အတွက် သိမ်းထားသည် |
| `read_values()` per-byte timeout | **1000 ms / byte call** | `stm32_comms.hpp:117` | Timeout သည် byte တစ်ခုအတွက်သာ။ Partial byte များ အချိန်မှန် ရနေလျှင် စုစုပေါင်း frame ဖတ်ချိန် 1 s ကျော်နိုင်သည် |
| UART 1 byte time (8N1) | **86.806 µs** | Derived: $10/115200$ | Start 1 + Data 8 + Stop 1 = 10 bits |
| UART theoretical throughput | **11520 bytes/s** | Derived: $115200/10$ | 8N1 payload capacity |

---

## $\color{red}{\text{Protocol 2 Packet Size နှင့် UART Timing}}$

### $\color{cyan}{\text{Data Structure အရွယ်အစား}}$

`rom_communication.h` ထဲက `PROTOCOL_2` struct များကို C++ alignment နှင့် တွက်ချက်လျှင် —

| Struct | Field ဖွဲ့စည်းပုံ | Bytes |
| --- | --- | --- |
| `PC_DATA` (PC→MCU, 15 tokens) | `int16_t` 14 ခု = 28 B + `int32_t checksum` = 4 B | **32 bytes** |
| `MCU_DATA` (MCU→PC, 25 tokens) | `int16_t` 15 ခု = 30 B + `int32_t` 2 ခု = 8 B + `float` 7 ခု = 28 B + `int32_t checksum` = 4 B + alignment padding 2 B | **72 bytes** |

- `PC_DATA` တွင် padding မရှိပါ။
- `MCU_DATA` တွင် `bump1` (offset 36–37) နောက် `float temperature` (alignment 4) မတိုင်မီ 2 bytes padding ပါသဖြင့် 70 B မဟုတ်ဘဲ **72 B** ဖြစ်သည်။
- `stm32_comms.hpp:215-216` အရ `kMcuFrameSize = sizeof(MCU_DATA) = 72 B`၊ `kMaxRxBufferSize = 72 × 4 = 288 B` (frame 4 ခု) ဖြစ်သည်။
- `set_parameter()` က `sizeof(PC_DATA)` ဖြစ်သော raw binary 32 bytes ကို တိုက်ရိုက်ရေးပြီး `read_values()` က raw byte stream ထဲမှ 72-byte frame ကို checksum စစ်ပြီး ရှာသည်။ Protocol 2 data တွင် `\r\n` delimiter မပါပါ။ `\r\n` သည် handshake text (`ROM_HANDSHAKE\r\n`, `ROM_STOP\r\n`) အတွက်သာ ဖြစ်သည်။

### $\color{cyan}{\text{Wire Time တွက်ချက်မှု (115200 baud, 8N1)}}$

8N1 မှာ byte တစ်ခုလျှင် 10 bits ဖြစ်သဖြင့် —

$$
T_{\text{bytes}} = \frac{\text{bytes} \times 10}{115200}
$$

| Packet | Bytes | Bits (8N1) | Wire time | Max one-way rate | 100 Hz မှာ Line utilization |
| --- | --- | --- | --- | --- | --- |
| `PC_DATA` | 32 | 320 | **2.778 ms** | **360 Hz** | **27.78%** |
| `MCU_DATA` | 72 | 720 | **6.250 ms** | **160 Hz** | **62.50%** |
| နှစ်ခုပေါင်း (sequential) | 104 | 1040 | **9.028 ms** | **110.77 Hz** | **90.28%** |

> UART သည် full-duplex (TX/RX သီးခြား) ဖြစ်သောကြောင့် direction တစ်ခုစီကို 115200 bps သီးခြားရသည်။ ထို့ကြောင့် 100 Hz တွင် MCU→PC line က 62.5%၊ PC→MCU line က 27.78% ဖြစ်သည်။ သို့သော် software က `read()` ပြီးမှ `write()` လုပ်သည့် sequential အနေနဲ့တွက်လျှင် 9.028 ms ဖြစ်ပြီး 10 Hz/100 Hz period နှင့် နှိုင်းယှဉ်ရမည်။

### $\color{cyan}{\text{Period များနှင့် နှိုင်းယှဉ်ခြင်း}}$

| Loop / Period | `PC_DATA` 2.778 ms | `MCU_DATA` 6.250 ms | Sequential 9.028 ms |
| --- | --- | --- | --- |
| ROS 10 Hz ($T_s = 100$ ms) | 2.78% of period | 6.25% | 9.03% |
| STM32 doc 100 Hz ($T_s = 10$ ms) | 27.78% | 62.50% | 90.28% (slack 0.972 ms) |
| Readme 01/02 example 200 Hz ($T_s = 5$ ms) | 55.56% (fits 1 packet) | **125% (6.250 ms > 5 ms)** | **180.56% (does not fit)** |

- 115200 baud ဖြင့် 100 Hz 25-token/15-token streaming သည် direction တစ်ခုချင်းစီ အရ ဆံ့သော်လည်း sequential အနေနဲ့ slack **0.972 ms** သာ ကျန်သည်။
- 200 Hz မှာ `MCU_DATA` (72 B) တစ်ခုတည်းက 6.25 ms ကြာသဖြင့် 5 ms period ထဲ မဆံ့ပါ။ 200 Hz လိုချင်လျှင် MCU→PC direction အတွက် အနည်းဆုံး $72 \times 10 \times 200 = 144000$ bps လိုအပ်သည်။
- `stm32_comms.hpp:16-34` က 230400 baud ကို support လုပ်ထားသည်။ 230400 မှာ `PC_DATA` 1.389 ms၊ `MCU_DATA` 3.125 ms၊ sequential 4.514 ms ဖြစ်သည်။
- Note — fallback code က `BAUD_115200` ပြန်ပေးသော်လည်း error message တွင် "Default to 57600" ဟု ရေးထားသည့် မကိုက်ညီမှုရှိသည်။

---

## $\color{red}{\text{ROS 2 Control Loop နှင့် Serial Timing ဖွဲ့စည်းပုံ}}$

```mermaid
flowchart LR
    subgraph ROS["ROS 2 / PC — 10 Hz (Ts = 100 ms)"]
        CM["controller_manager\nupdate_rate = 10 Hz"]:::ctrl
        HW["ROMDynamicsStm32Hardware\nread() → write()"]:::hw
        DDC["diffbot_base_controller\npublish_rate = 10 Hz\ncmd_vel_timeout = 0.5 s"]:::ctrl
        GC["gpio_controller\n10 Hz · 20 status topics"]:::ctrl
        TUI["display TUI\nrender 10 Hz\nspin poll 5 ms"]:::ui
    end

    subgraph LINK["UART 115200 8N1 — Protocol 2"]
        PC["PC_DATA 32 B\n2.778 ms"]:::pc
        MCU["MCU_DATA 72 B\n6.250 ms"]:::mcu
    end

    subgraph STM["STM32F4 — docs 100 Hz (Ts = 10 ms)"]
        FW["Firmware streaming / TIM9\ndata 25 tokens / cmd 15 tokens\ntimeout 2 s"]:::fw
    end

    CM --> HW
    DDC --> HW
    GC --> HW
    HW --> PC --> FW
    FW --> MCU --> HW
    DDC -. "cmd_vel timeout 500 ms" .-> DDC
    TUI -. "subscribe topics ~10 Hz" .-> DDC
    TUI -. "subscribe 20 status topics" .-> GC

    classDef ctrl fill:#C2C3FF,stroke:#2B2579,color:#2B2579,stroke-width:2px
    classDef hw fill:#E8E9F4,stroke:#3B3A8C,color:#242220,stroke-width:2px
    classDef pc fill:#FFD9C7,stroke:#FC532B,color:#242220,stroke-width:2px
    classDef mcu fill:#D6ECF7,stroke:#1565C0,color:#242220,stroke-width:2px
    classDef fw fill:#DDF3D5,stroke:#2E7D32,color:#242220,stroke-width:2px
    classDef ui fill:#FEFEFE,stroke:#94A3B8,color:#242220,stroke-width:2px
```

- ROS ဘက်က `read()` → controllers `update()` → `write()` ကို 100 ms တစ်ချိန်စီ run လုပ်သည်။
- `write()` က wheel command (rad/s) ကို RPM သို့ပြောင်း (`× 9.54929658551`, $60/2\pi$) ပြီး `PC_DATA` 32 B ပို့သည်။
- `read()` က `MCU_DATA` 72 B ကို ဖတ်ပြီး wheel position/velocity နှင့် GPIO/sensor state များကို update လုပ်သည်။
- `gpio_controller` က 10 Hz update တစ်ကြိမ်စီတွင် status topic 20 ခု (Float32) publish လုပ်ပြီး command subscription များမှ command ကို command interface သို့ ရေးသည်။
- STM32 firmware ၏ 100 Hz streaming နှင့် 2 s timeout တို့သည် package ထဲက README documentation မှသာဖြစ်ပြီး firmware source `main.c` package ထဲ မပါရှိပါ။

---

## $\color{red}{\text{Readme 01 — Control Bandwidth / Sampling Frequency နှင့် ဆက်စပ်ခြင်း}}$

Readme 01 ရဲ့ guideline များမှာ —

- First-order plant $G(s)=\dfrac{K}{\tau s+1}$ အတွက် $f_{BW} \approx \dfrac{1}{2\pi\tau}$
- Sampling guideline $T_s \leq \tau/10$ (သို့) $f_s \geq 10 \sim 20 \times f_{BW}$
- Readme 02 Q1 အရ 100 Hz ($T_s=10$ ms) သည် လက်တွေ့ bandwidth ခန့်မှန်း **5–10 Hz** ကို ထိန်းနိုင်သည်
- Readme 02 Q4 အရ Mobile Robot ရဲ့ သာမန် wheel velocity bandwidth သည် 1–10 Hz ခန့်ဖြစ်ပြီး 200 Hz ($T_s=5$ ms) က 10–20 Hz အတွက် သင့်တော်သည်

### $\color{cyan}{\text{Package ရဲ့ Loop များနှင့် Guideline နှိုင်းယှဉ်ခြင်း}}$

| Loop | $f_s$ | $T_s$ | $10 \sim 20 \times f_{BW}$ အရ ရနိုင်သော $f_{BW}$ | Readme 01/02 နှင့် ဆက်စပ်ချက် |
| --- | --- | --- | --- | --- |
| ROS `controller_manager` (read/update/write) | **10 Hz** | **100 ms** | **0.5–1 Hz** | 100 Hz loop ထက် 10 ဆ နှေးသည်။ ROS ဘက်က inner velocity loop ကို 10 Hz နဲ့ close လုပ်လျှင် bandwidth အလွန်နည်းပြီး phase lag/deadline ပြဿနာ ဖြစ်နိုင်သည် |
| STM32 firmware (doc) | **100 Hz** | **10 ms** | **5–10 Hz** | Readme 01 Q1 ရဲ့ 100 Hz main loop နမူနာနှင့် ကိုက်ညီသည်။ Mobile robot wheel velocity အတွက် အခြေခံလုံလောက်နိုင်သော်လည်း 10 Hz bandwidth အတွက် margin နည်းသည် |
| Readme 01/02 reference example | **200 Hz** | **5 ms** | **10–20 Hz** | Package မှာ configure မထားပါ။ Protocol 2 `MCU_DATA` 72 B က 6.25 ms ကြာသဖြင့် 115200 baud နဲ့ 200 Hz မရနိုင်ပါ |
| Teleop example (`--rate 30`) | 30 Hz | 33.33 ms | — | Setpoint publish rate သာ။ Control loop rate မဟုတ်ပါ |

### $\color{cyan}{\text{တိကျသော Motor }\tau\text{ မရှိခြင်း}}$

Package ထဲတွင် motor time constant $\tau$ သို့မဟုတ် motor plant bandwidth ကို မဖော်ပြထားပါ။ ထို့ကြောင့် $f_{BW}=1/(2\pi\tau)$ ကို package data ကနေ တိုက်ရိုက်တွက်မရနိုင်ပါ။ Readme 01 ရဲ့ ဥပမာ $\tau = 0.05\,\text{s}$ ကိုသာ နှိုင်းယှဉ်ပြရလျှင် —

- Open-loop bandwidth $f_{BW} \approx 1/(2\pi \times 0.05) \approx 3.2\,\text{Hz}$
- Guideline $T_s \leq \tau/10 = 5\,\text{ms}$ ($f_s \geq 200\,\text{Hz}$)
- Package ရဲ့ ROS 10 Hz ($T_s=100$ ms) သည် ထို guideline ထက် **20 ဆ နှေး**သည်
- Package README ရဲ့ STM32 100 Hz ($T_s=10$ ms) သည် guideline ထက် **2 ဆ နှေး**သည်

### $\color{cyan}{\text{PID Parameter နှင့် Frequency}}$

`diffbot.ros2_control.xacro:18-21` တွင် `pid_p=20`, `pid_d=12`, `pid_i=0`, `pid_o=50` ပါရှိသည်။ သို့သော် `diffbot_system.cpp:43-49` က hardware parameter 7 ခု (`left_wheel_name`, `right_wheel_name`, `loop_rate`, `device`, `baud_rate`, `timeout_ms`, `enc_counts_per_rev`) ကိုသာ ဖတ်ပြီး `pid_*` များကို မဖတ်ပါ၊ အသုံးမပြုပါ။ ထို့ကြောင့် PID loop ရဲ့ update frequency သည် package ထဲတွင် မရှိပါ။ Firmware ဘက်က PID ကို run လုပ်မည်ဆိုလျှင် ထို frequency ကို `main.c` firmware မှသာ အတည်ပြုနိုင်မည်။

---

## $\color{red}{\text{Readme 02 — UART / Protocol 2 နှင့် ဆက်စပ်ခြင်း}}$

Readme 02 က Protocol 2 အတွက် —

- `PC_DATA` = **32 bytes** → 115200 8N1 ဖြင့် **2.778 ms**
- `MCU_DATA` = **72 bytes** → **6.25 ms**
- 20-byte packet (1.736 ms) သည် Q1 ရဲ့ ရိုးရှင်းသော ဥပမာသာဖြစ်ပြီး Package ရဲ့ အမှန်တကယ် Protocol 2 packet မဟုတ်ပါ
- Q3 အရ 115200 baud နဲ့ 200 Hz တွင် `PC_DATA` တစ်ခုဆံ့သော်လည်း 2 packet မဆံ့ပါ

ဒီ package က ရှေ့ဆောင်းပါးရဲ့ တွက်ချက်မှုများကို အတည်ပြုပေးသည့်အပြင် အပိုအချက်များ ထည့်ပေးသည် —

| အချက် | Readme 02 | ဒီ Package တွင် အမှန်တကယ် |
| --- | --- | --- |
| `PC_DATA` | 32 B → 2.778 ms | **32 B** (C++ `sizeof(PC_DATA)`) → **2.778 ms** |
| `MCU_DATA` | 72 B → 6.25 ms | **72 B** (C++ `sizeof(MCU_DATA)`) → **6.25 ms** |
| Data framing | `PC_DATA`/`MCU_DATA` raw struct | `set_parameter()` က raw 32 B ရေး၊ `read_values()` က 72 B checksum frame ရှာ |
| Control loop | ဥပမာ 200 Hz (5 ms) | ROS **10 Hz (100 ms)**၊ STM32 doc **100 Hz (10 ms)** |
| Baud | 115200 8N1 | 115200 8N1 (`diffbot.ros2_control.xacro:15`) |
| Max `PC_DATA` rate | ~360 packets/s (Q3) | ~360 packets/s (Derived) |
| MCU→PC capacity | 6.25 ms/packet | 72 B → 6.25 ms/packet, max **160 Hz** |
| 200 Hz တွင် `MCU_DATA` | မဆံ့ဟု Q2 မှတ်ချက် | 6.25 ms > 5 ms — **မဆံ့ပါ** |

### $\color{cyan}{\text{UART Utilization အမှန်တကယ်}}$

- **ROS 10 Hz + PC_DATA** — Packet 1 ခု / 100 ms → 32 B × 10 = 320 B/s → 3200 bps / 115200 = **2.78%**
- **ROS 10 Hz + MCU_DATA** — Packet 1 ခု / 100 ms → 72 B × 10 = 720 B/s → 7200 bps / 115200 = **6.25%**
- **STM32 doc 100 Hz streaming** — MCU_DATA 72 B × 100 = 7200 B/s → **62.5%** of 115200 8N1 payload (11520 B/s)
- **STM32 doc 100 Hz တွင် PC ကလည်း 100 Hz ပို့လျှင်** — PC_DATA 32 B × 100 = 3200 B/s → **27.78%**; sequential အနေနဲ့ **90.28%**, slack **0.972 ms**

---

## $\color{red}{\text{ကွာဟမှုများနှင့် သတိထားရမည့်အချက်များ}}$

1. **ROS 10 Hz နှင့် STM32 doc 100 Hz ကွာဟချက်**
   - `controller_manager` က 10 Hz (100 ms) ဖြင့် `read()`/`write()` ကို ခေါ်သည်။
   - သို့သော် STM32 documentation က 100 Hz (10 ms) streaming ဟု ဆိုထားသည်။ ထို 100 Hz အတိုင်း MCU က frame ပို့နေလျှင် 100 ms ROS cycle တစ်ခုအတွင်း frame 10 ခု ထွက်လာမည်။
   - C++ `read()` က frame တစ်ခုကိုသာ ပြန်ပေးသဖြင့် ကျန် frame များကို kernel serial buffer / `rx_buffer_` (အများဆုံး 288 B = frame 4 ခု) ထဲ စုပုံနိုင်ပြီး stale data၊ latency သို့မဟုတ် frame drop/resync ဖြစ်နိုင်သည်။
   - ထို့ကြောင့် ROS `update_rate` နှင့် firmware streaming rate ကို ကိုက်ညီအောင် စစ်ဆေးခြင်း၊ သို့မဟုတ် latest frame ကိုသာ flush/consume လုပ်ခြင်း လိုအပ်နိုင်သည်။ ၎င်းသည် Readme 01/02 ရဲ့ timing jitter၊ deadline နှင့် stale data သတိပေးချက်များနှင့် တိုက်ရိုက်ဆက်စပ်သည်။

2. **`loop_rate` parameter ကို C++ က အသုံးမပြုခြင်း**
   - `loop_rate=10` ကို xacro မှ `cfg_.loop_rate` ထဲ parse လုပ်သော်လည်း `diffbot_system.cpp` ထဲတွင် နောက်ထပ် မည်သည့်နေရာမှ မသုံးပါ။
   - အမှန်တကယ် loop rate ကို `diffbot_controllers.yaml` ရဲ့ `controller_manager.update_rate: 10` က သတ်မှတ်သည်။ `loop_rate` ကိုသာ ပြောင်းလျှင် ROS loop rate မပြောင်းပါ။

3. **1000 ms timeout သည် Loop Period ထက် 10 ဆ ကြီးခြင်း**
   - ROS loop period က 100 ms ဖြစ်သော်လည်း serial `ReadByte()` timeout က 1000 ms ဖြစ်သည်။
   - Sensor/MCU မဖြေလျှင် `read()` တစ်ကြိမ်က 1 s အထိ block ဖြစ်နိုင်ပြီး ROS loop cycle 10 ခု လွတ်သွားနိုင်သည်။
   - `read_values()` သည် byte တစ်ခုချင်းစီအတွက် timeout ကို ပြန်စတွက်သဖြင့် partial bytes များ ရနေလျှင် စုစုပေါင်း 1 s ကျော်နိုင်သေးသည်။
   - Handshake တွင် attempt 10 ခု × 1000 ms = 10 s အထိ `on_activate()` block ဖြစ်နိုင်သည်။

4. **`cmd_vel_timeout` နှင့် STM32 timeout**
   - ROS `cmd_vel_timeout = 0.5 s` (500 ms) သည် 10 Hz loop cycle 5 ခုနှင့် ညီသည်။ Teleop example 30 Hz မှာ message 15 ခုခန့် ဖြစ်သည်။
   - STM32 ၏ 2 s timeout သည် ROS 10 Hz cycle 20 ခုနှင့် STM32 100 Hz period 200 ခုနှင့် ညီသည်။

5. **Firmware source မပါခြင်း**
   - 100 Hz streaming loop၊ TIM9 ISR နှင့် 2 s PC-data timeout တို့ကို `README.md` documentation မှသာ တွေ့ရသည်။ `main.c` firmware source package ထဲ မပါသဖြင့် timer frequency နှင့် timeout counter တို့ကို source code အဆင့် အတည်ပြုမရနိုင်ပါ။

6. **UART capacity သတိပြုရန်**
   - 115200 baud သည် 100 Hz Protocol 2 (25/15 tokens) အတွက် direction တစ်ခုချင်း ဆံ့သော်လည်း sequential slack 0.972 ms သာရှိသည်။
   - 200 Hz လိုချင်လျှင် 115200 မလုံလောက်ပါ။ Package က support လုပ်သော 230400 baud သို့မဟုတ် ထိုထက်မြင့်သော baud လိုအပ်မည်။

7. **TUI နှင့် 30 Hz example သည် Control Loop မဟုတ်ခြင်း**
   - `display.cpp` ရဲ့ 100 ms render နှင့် 5 ms spin poll သည် monitor UI အတွက်သာ ဖြစ်သည်။
   - `doc/userdoc.rst` ရဲ့ 30 Hz publish သည် testing example သာဖြစ်ပြီး controller_manager 10 Hz loop ကို မပြောင်းလဲစေပါ။

---

## $\color{red}{\text{သက်ဆိုင်ရာ File နှင့် တန်ဖိုးများ}}$

| File | ထဲတွင်ပါသော Frequency / Time |
| --- | --- |
| `bringup/config/diffbot_controllers.yaml` | `update_rate: 10` Hz, `publish_rate: 10.0` Hz, `cmd_vel_timeout: 0.5` s |
| `description/ros2_control/diffbot.ros2_control.xacro` | `loop_rate=10`, `baud_rate=115200`, `timeout_ms=1000`, `enc_counts_per_rev=4096`, `pid_p/d/i/o` |
| `description/ros2_control/diffbot.ros2_control.xacro.bk` | backup တွင် `loop_rate=10`, `baud_rate=115200`, `timeout_ms=1000` တူညီသည် |
| `hardware/diffbot_system.cpp` | `loop_rate`/`baud_rate`/`timeout_ms` parse, max handshake 10, `RCLCPP_*_THROTTLE(..., 5000, ...)`, `read()`/`write()` |
| `hardware/include/stm32f4_system_interface_gpio/stm32_comms.hpp` | baud list (1200–230400), `timeout_ms_` for `ReadLine`/`ReadByte`, `kMcuFrameSize=72`, `kMaxRxBufferSize=288` |
| `hardware/include/stm32f4_system_interface_gpio/rom_communication.h` | `PROTOCOL_2`; `PC_DATA` 32 B, `MCU_DATA` 72 B |
| `hardware/include/stm32f4_system_interface_gpio/README.md` | doc: handshake max 10 attempts, normal loop 100 Hz, STM32 timeout 2 s, TIM9 ISR |
| `hardware/display.cpp` | ROS spin sleep 5 ms (~200 Hz), render sleep 100 ms (~10 Hz) |
| `controllers/gpio_controller.cpp` | separate rate မရှိ — controller_manager 10 Hz update တွင် status 20 ခု publish |
| `bringup/launch/popo.launch.py`, `gpio_popo.launch.py` | timer/rate မသတ်မှတ်ထား — spawner ordering (`OnProcessExit`) သာ |
| `doc/userdoc.rst` | example `ros2 topic pub --rate 30` (33.33 ms) |

---

## $\color{red}{\text{Q1. Controller Manager ရဲ့ update rate 10 Hz ဆိုတာ ဘာလဲ၊ သူ့ရဲ့ node တွေရဲ့ frequency ဘယ်လိုဖြစ်မလဲ?}}$

**ဖြေ —** `controller_manager` ရဲ့ `update_rate: 10` Hz ဆိုတာ **ros2_control control loop ရဲ့ target frequency** ဖြစ်ပါတယ်။ ဆိုလိုတာက controller_manager က —

$$
T_{update} = \frac{1}{10\,\text{Hz}} = 100\,\text{ms}
$$

period ဖြင့် control cycle တစ်ခုစီကို လည်ပတ်ပြီး cycle တစ်ခုစီမှာ —

1. Hardware interface ရဲ့ `read()` ကို ခေါ်သည် — MCU/sensor state များကို state interface ထဲ ထည့်သည်
2. Active controller အားလုံးရဲ့ `update(time, period)` ကို အစဉ်လိုက် ခေါ်သည် — `joint_state_broadcaster`၊ `diffbot_base_controller`၊ `gpio_controller`
3. Hardware interface ရဲ့ `write()` ကို ခေါ်သည် — command interface ထဲက command များကို MCU ဆီ ပို့သည်

ဒါကြောင့် `update_rate: 10` Hz က **controller update rate နှင့် hardware read/write rate နှစ်ခုလုံးကို သတ်မှတ်သည်**။ ၎င်းသည် ROS 2 executor ရဲ့ spin frequency မဟုတ်ပါ၊ node တစ်ခုချင်းစီရဲ့ သီးခြား timer frequency လည်း မဟုတ်ပါ။

### $\color{cyan}{\text{Controller / Node Frequency များ}}$

| Component | Frequency / Timing | အသေးစိတ် |
| --- | --- | --- |
| `controller_manager` control loop | **10 Hz target** (`100 ms`) | `read()` → controllers `update()` → `write()` cycle ကို သတ်မှတ်သည် |
| `controller_manager` node executor spin | **Event-driven** (fixed rate မရှိ) | Service/topic/parameter callback များ ရောက်လာသည့်အခါ ချက်ချင်း လုပ်သည်။ 10 Hz နဲ့ ကန့်သတ်မထားပါ |
| `joint_state_broadcaster` `update()` | **10 Hz** | controller_manager cycle တစ်ခုလျှင် တစ်ကြိမ် `update()` ခေါ်သည်။ `/joint_states` ကို ထို rate ဖြင့် publish လုပ်သည် |
| `diffbot_base_controller` `update()` | **10 Hz** | wheel command တွက်ချက်မှုနှင့် command timeout စစ်ဆေးမှုကို cycle တစ်ခုလျှင် တစ်ကြိမ် လုပ်သည် |
| `diffbot_base_controller` odom/TF publish | **10 Hz** | `publish_rate: 10.0` အရ publish လုပ်သည် |
| `/cmd_vel` subscription callback | **Event-driven** (ဥပမာ 30 Hz teleop) | Message ရောက်တိုင်း callback run သည်။ သို့သော် wheel command ကို 10 Hz `update()` မှသာ hardware ဆီ ရောက်စေသည်။ 30 Hz ပို့လျှင် 10 Hz update အတွင်း နောက်ဆုံး message ကိုသာ သုံးသည် |
| `gpio_controller` `update()` | **10 Hz** | update တစ်ကြိမ်လျှင် status topic 20 ခု publish လုပ်ပြီး command subscription များမှ ရရှိထားသည့် command ကို command interface သို့ ရေးသည် |
| `gpio_controller` command subscription callbacks | **Event-driven** | Command message ရောက်သည့်အခါ shared pointer ကို update လုပ်သည်။ Hardware write က နောက် 10 Hz cycle တွင် ဖြစ်သည် |
| Hardware `read()` / `write()` | **10 Hz** | MCU က 100 Hz stream ပို့နေသော်လည်း ROS ဘက်က `read()` ကို 100 ms တစ်ကြိမ်သာ ခေါ်သဖြင့် state interface update သည် 10 Hz ဖြစ်သည် |
| `display` TUI node | သီးခြား — spin poll **5 ms** (~200 Hz)၊ render **100 ms** (10 Hz) | controller_manager ရဲ့ `update_rate` နဲ့ မသက်ဆိုင်ပါ။ Topic များကို subscribe လုပ်ပြီး ကိုယ်ပိုင် thread ဖြင့် run သည် |
| `robot_state_publisher` / `rviz2` / spawner | သီးခြား node များ | controller_manager control loop နဲ့ မသက်ဆိုင်ပါ။ `robot_state_publisher` သည် `/joint_states` ရောက်သည့်အခါ (ခန့်မှန်း 10 Hz) TF ထုတ်သည်။ RViz က ကိုယ်ပိုင် render timing ရှိသည် |

### $\color{cyan}{\text{နားလည်ရမည့် အချက်များ}}$

- **Controller များသည် သီးခြား 10 Hz timer များ မဟုတ်ပါ** — controller အားလုံးကို controller_manager ရဲ့ cycle တစ်ခုတည်းထဲမှာ အစဉ်လိုက် `update()` ခေါ်သည်။ ထို့ကြောင့် controller တစ်ခုချင်းစီအတွက် သီးခြား frequency မရှိဘဲ **အားလုံး 10 Hz update rate ကို မျှဝေသုံးစွဲသည်**။ controller တစ်ခုက `update()` ကြာလျှင် ကျန် controller များနှင့် hardware `write()` အားလုံး နောက်ကျမည်ဖြစ်ပြီး 100 ms cycle budget ထဲမှာ `read()` + controller အားလုံး၏ `update()` + `write()` စုစုပေါင်း ဆံ့ရမည်။
- **10 Hz သည် target rate သာဖြစ်သည်** — `read()` က `timeout_ms = 1000 ms` အထိ block ဖြစ်နိုင်သည် သို့မဟုတ် `update()` များ စုစုပေါင်း 100 ms ကျော်လျှင် အမှန်တကယ် update frequency က 10 Hz အောက် ကျဆင်းနိုင်သည်။ controller_manager က overrun/missed update rate သတိပေးချက် ထုတ်နိုင်သည်။
- **Topic frequency နှင့် Controller update frequency မတူညီနိုင်ပါ** — `/cmd_vel` ကို 30 Hz နဲ့ ပို့နိုင်သော်လည်း `diffbot_base_controller.update()` နှင့် hardware `write()` က 10 Hz ဖြစ်နေမည်။ အလားတူ `/gpio_controller/.../command` ကို မည်သည့် rate နဲ့မဆို ပို့နိုင်သော်လည်း hardware ဆီရောက်သည့် update rate က 10 Hz ဖြစ်သည်။
- **Publisher များ၏ rate** — `/joint_states` နှင့် `/gpio_controller/.../status` တို့သည် controller update အတိုင်း 10 Hz ဖြစ်ပြီး odom/TF က `publish_rate: 10.0` အတိုင်း ဖြစ်သည်။ `robot_state_publisher` နှင့် TUI ကဲ့သို့ node များက မိမိတို့ timing အတိုင်း သီးခြား run သည်။
- **Frequency ပြောင်းလိုလျှင်** — `diffbot_controllers.yaml` ထဲက `controller_manager.update_rate` ကို ပြောင်းရမည်။ xacro ထဲက `loop_rate` parameter ကို ပြောင်းရုံဖြင့် မရပါ၊ ၎င်းကို C++ က အသုံးမပြုပါ။ ဥပမာ 100 Hz လိုချင်လျှင် `update_rate: 100` ဖြစ်ရမည်ဖြစ်ပြီး 100 Hz period 10 ms ထဲမှာ `read()` + controller `update()` + `write()` အားလုံး ဆံ့ရမည်။ ထိုအခါ Protocol 2 `PC_DATA` 2.778 ms + `MCU_DATA` 6.25 ms က sequential 9.028 ms ဖြစ်သဖြင့် serial timing ကိုပါ ပြန်စစ်ရမည်။
- **MCU ၏ 100 Hz နှင့် ROS ၏ 10 Hz** — firmware documentation အရ MCU က 100 Hz stream ပို့နေသော်လည်း ROS control loop က 10 Hz ဖြစ်နေလျှင် ROS ဘက်က state ကို 100 ms တစ်ကြိမ်သာ ဖတ်မည်ဖြစ်ပြီး MCU frame 10 ခုအနက် 1 ခုသာ consume ဖြစ်မည်။ ထို့ကြောင့် actual control/sensor update frequency ကို 10 Hz ဟု သတ်မှတ်ရမည်ဖြစ်ပြီး MCU stream 100 Hz ကို ROS loop frequency မဟုတ်ဘဲ communication stream rate အဖြစ်သာ ရှုရမည်။

---

## $\color{red}{\text{Q2. STM32 firmware ကို 200 Hz ပြောင်းလျှင် controller\_manager update\_rate ကိုပါ 200 Hz ပြောင်းသင့်သလဲ၊ PC နဲ့ ROS 2 စနစ်က လိုက်နိုင်မလား?}}$

**အဓိကအဖြေ —** လက်ရှိ package ထဲတွင် firmware source `main.c` မပါသဖြင့် STM32 firmware ကို တိုက်ရိုက်ပြောင်း၍ မရပါ။ 200 Hz ရည်ရွယ်လျှင် **MCU control loop + TIM9 transmit + UART/USB link + timeout tick** အားလုံးကို ပြောင်းရမည်ဖြစ်ပြီး package README ထဲက 100 Hz စာသားကိုသာ ပြောင်းရုံဖြင့် firmware အမှန်တကယ် 200 Hz မဖြစ်ပါ။

`controller_manager` ကို 200 Hz ပြောင်းသင့်သလဲဆိုတာက **link နှင့် firmware အရင် 200 Hz ကို အမှန်တကယ် ထောက်ပံ့နိုင်မှသာ** ပြောင်းသင့်ပါသည်။ လက်ရှိ `baud_rate = 115200` ဖြင့် 200 Hz မဖြစ်နိုင်ပါ။ `update_rate: 200` ကို တစ်ခုတည်း ပြောင်းလိုက်လျှင် 5 ms cycle ထဲမှာ frame တစ်ခုလုံး မဝင်နိုင်ဘဲ serial buffer စုပုံခြင်း၊ stale data ဖတ်ခြင်း၊ controller loop overrun ဖြစ်ခြင်းနှင့် read timeout ကြောင့် 5 ms cycle များ ဆက်တိုက် လွတ်သွားခြင်းတို့ ဖြစ်နိုင်ပါသည်။

### $\color{cyan}{\text{200 Hz အတွက် UART Capacity ပြန်တွက်ချက်ခြင်း}}$

200 Hz ၏ period မှာ —

$$
T_s = \frac{1}{200\,\text{Hz}} = 5\,\text{ms}
$$

Protocol 2 packet များသည် 8N1 ဖြင့် byte တစ်ခုလျှင် 10 bits ဖြစ်သဖြင့် —

| Baud Rate | `PC_DATA` 32 B | `MCU_DATA` 72 B | Sequential (104 B) | 5 ms ထဲ slack | 200 Hz အဖြေ |
| --- | --- | --- | --- | --- | --- |
| **115200** (လက်ရှိ) | 2.778 ms | **6.250 ms** | **9.028 ms** | **−4.028 ms** | **မဖြစ်နိုင်ပါ** — `MCU_DATA` တစ်ခုတည်းက 5 ms ထက်ကြာသည် |
| **230400** (C++ support ရှိသည့် အမြင့်ဆုံး) | 1.389 ms | 3.125 ms | **4.514 ms** | **0.486 ms** | Theoretical အရ ဆံ့သော်လည်း **အလွန်တင်းကျပ်သည်** — controller update + OS/USB jitter အတွက် 0.486 ms သာ ကျန်သည် |
| **460800** | 0.694 ms | 1.563 ms | 2.257 ms | **2.743 ms** | **လက်တွေ့အသုံးပြုနိုင်သော အနိမ့်ဆုံးအဆင့်** (C++ baud mapping ထပ်ထည့်ရမည်) |
| **921600** | 0.347 ms | 0.781 ms | 1.129 ms | **3.871 ms** | **ပိုလုံခြုံသည်** — USB/USB-CDC နှင့် scheduler jitter ကို ခံနိုင်ရည်ပိုရှိသည် |

- 200 Hz တွင် `MCU_DATA` အတွက် လိုအပ်သော အနိမ့်ဆုံး baud မှာ $72 \times 10 \times 200 = 144000$ bps ဖြစ်သဖြင့် 115200 မလုံလောက်ပါ။ နောက် standard baud က 230400 ဖြစ်သည်။
- သို့သော် 230400 တွင် ROS loop က `read()` ပြီးမှ `write()` လုပ်သည့် sequential အခြေအနေအရ **wire time တစ်ခုတည်းက 4.514 ms** ယူသဖြင့် 5 ms ထဲမှာ controller များ၊ DDS/ROS overhead နှင့် scheduling အတွက် **0.486 ms** သာ ကျန်သည်။ လက်တွေ့တွင် ဤ budget သည် မလုံလောက်နိုင်ပါ။
- `stm32_comms.hpp:16-34` ရဲ့ `convert_baud_rate()` သည် **230400 အထိသာ** ရှိပါသည်။ 460800 သို့မဟုတ် 921600 ကို xacro ထဲမှာ ရိုက်ထည့်လျှင် switch ထဲ မတွေ့ဘဲ error message ထုတ်ပြီး `BAUD_115200` သို့ fallback ဖြစ်သွားမည်ဖြစ်သဖြင့် C++ mapping ကိုပါ ထပ်ထည့်ရမည်။
- Device က native USB CDC (`/dev/ROMVCP` ကဲ့သို့) ဖြစ်လျှင် host ဘက်က baud သည် virtual line coding သာဖြစ်နိုင်ပြီး အမှန်တကယ် throughput/latency ကို USB polling နှင့် firmware response time က ဆုံးဖြတ်မည်ဖြစ်သဖြင့် 200 Hz ကို လက်တွေ့တိုင်းတာစစ်ဆေးရမည်။

### $\color{cyan}{\text{Firmware ဘက် ပြောင်းရမည့်အချက်များ}}$

`main.c` မရှိသဖြင့် code patch မပေးနိုင်သော်လည်း 200 Hz အတွက် အောက်ပါအချက်များ လိုအပ်မည် —

1. **Control loop / PID / encoder sampling** — Motor velocity loop ကို 200 Hz ($T_s=5$ ms) ဖြင့် run ရမည်။ Communication transmit ကိုသာ 200 Hz ပြောင်းပြီး control loop က 100 Hz ထဲမှာ ကျန်နေလျှင် ROS က 200 Hz ဖြင့် state ဖတ်နေသော်လည်း **အမှန်တကယ် control update က 100 Hz ဖြစ်နေမည်**။
2. **TIM9 ISR / transmit cadence** — 100 Hz (10 ms) မှ 200 Hz (5 ms) သို့ ပြောင်းရမည်။
3. **PC-data timeout counter** — 2 s timeout ကို 200 Hz tick ဖြင့် တွက်လျှင် **400 ticks** ဖြစ်ရမည် (100 Hz က 200 ticks ဖြစ်ခဲ့သည်)။ 200 ticks ထားခဲ့လျှင် timeout က 1 s သို့ လျော့သွားမည်။
4. **UART/USB link** — Firmware နှင့် host နှစ်ဖက်လုံး baud ကို ကိုက်အောင် ပြောင်းရမည်။ 200 Hz အတွက် 115200 မလုံလောက်ပါ။ 460800/921600 ကို အသုံးပြုမည်ဆိုလျှင် firmware UART clock/prescaler နှင့် PC C++ mapping နှစ်ခုလုံး ပံ့ပိုးရမည်။
5. **Buffer / DMA** — 200 Hz frame များကို မလွတ်အောင် transmit/receive buffer နှင့် parsing အချိန်ကို စစ်ဆေးရမည်။
6. **Verification** — Logic analyzer/serial log ဖြင့် frame အကြား interval သည် 5 ms နှင့် jitter ဘယ်လောက်ရှိသည်၊ frame drop ရှိမရှိ တိုင်းတာရမည်။

### $\color{cyan}{\text{Controller Manager ကို 200 Hz ပြောင်းခြင်း}}$

Firmware နှင့် link က 200 Hz အသင့်ဖြစ်ပြီးမှသာ `diffbot_controllers.yaml` ထဲက `controller_manager.update_rate` ကို 200 Hz သို့ ပြောင်းသင့်ပါသည်။ ထိုအခါ —

| Parameter | လက်ရှိ | 200 Hz အတွက် အကြံပြုချက် | မှတ်ချက် |
| --- | --- | --- | --- |
| `controller_manager.update_rate` | 10 Hz | **200 Hz** | Firmware/link 200 Hz ဖြစ်ပြီးမှသာ ပြောင်းပါ |
| `loop_rate` (xacro) | 10 | 200 (consistency အတွက်) | C++ က အသုံးမပြုပါ — ဒီတန်ဖိုးတစ်ခုတည်း ပြောင်းလျှင် မထိရောက်ပါ |
| `baud_rate` (xacro) | 115200 | **460800 သို့မဟုတ် 921600** | C++ `convert_baud_rate()` mapping ထပ်ထည့်ရမည်; 230400 က theoretical သာ ဖြစ်သည် |
| `timeout_ms` (xacro) | 1000 ms | **5–20 ms** (data read အတွက်) | 1000 ms သည် 200 Hz တွင် cycle **200 ခု** လွတ်နိုင်သည်။ Handshake အတွက် timeout သီးခြား ထားလျှင် ပိုကောင်းသည် |
| `cmd_vel_timeout` | 0.5 s | 0.5 s ထားနိုင်သည် | 200 Hz တွင် cycle 100 ခုနှင့် ညီသည်; wall-clock timeout ဖြစ်သဖြင့် အလိုအလျောက် မပြောင်းလဲပါ |
| `diffbot_base_controller.publish_rate` | 10.0 Hz | 20–50 Hz သို့မဟုတ် လိုအပ်လျှင် 200 Hz | Controller update 200 Hz ဖြစ်သော်လည်း odom/TF publish ကို သီးခြား ရွေးနိုင်သည်။ 200 Hz လုပ်လျှင် DDS/TF load တိုးမည် |
| `gpio_controller` publish | 200 Hz (inherited) | Load များလျှင် decimate လုပ်ပါ | Topic 20 ခု × 200 Hz = **4000 messages/s**; LED/sensor status များအတွက် 10–50 Hz လုံလောက်နိုင်သည် |
| `stm32_comms.hpp` frame handling | frame 1 ခု/read, rx buffer 4 frames | Latest frame ကိုသာ ယူပြီး stale frame ဖယ်ရှားပါ | 200 Hz တွင် 4 frames = 20 ms stale data ဖြစ်နိုင်သည် |

**အရေးကြီး —** `controller_manager.update_rate: 200` လုပ်လျှင် `joint_state_broadcaster`၊ `diffbot_base_controller` နှင့် `gpio_controller` အားလုံး 200 Hz update ဖြစ်မည်။ ထို 5 ms period ထဲမှာ `hardware read()` + controller အားလုံး၏ `update()` + `hardware write()` အားလုံး ဆံ့ရမည်။ ထို့ကြောင့် 460800/921600 link မရှိဘဲ 200 Hz သို့ မတင်သင့်ပါ။

### $\color{cyan}{\text{PC နှင့် ROS 2 စနစ် လိုက်နိုင်မလား?}}$

**အဖြေ —** ခေတ်မီ PC တစ်လုံးအတွက် controller တွက်ချက်မှုများသည် သေးငယ်သဖြင့် CPU အရ **လိုက်နိုင်နိုင်ပါသည်**။ သို့သော် 200 Hz သည် 5 ms deadline ဖြစ်သဖြင့် **လက်တွေ့ timing guarantee မရှိပါ**။ အဓိက စိန်ခေါ်မှုများမှာ —

- **Serial wire budget** — 230400 တွင် sequential 4.514 ms ဖြစ်ပြီး controller/DDS/OS အတွက် 0.486 ms သာကျန်သဖြင့် လက်တွေ့မဖြစ်နိုင်သလောက် တင်းကျပ်သည်။ 460800+ လိုအပ်သည်။
- **USB-CDC / driver latency** — USB polling နှင့် serial driver latency/jitter သည် 5 ms budget ထဲမှာ သိသာစွာ ဝင်လာနိုင်သည်။
- **Linux non-real-time scheduling** — သာမန် Linux scheduler သည် 5 ms period ကို ပျမ်းမျှအားဖြင့် လုပ်နိုင်သော်လည်း background process၊ TUI/RViz၊ USB interrupt စသည်တို့ကြောင့် occasional overrun ဖြစ်နိုင်သည်။ လိုအပ်လျှင် PREEMPT_RT kernel၊ CPU affinity/isolated core နှင့် real-time priority စသည့် tuning လိုအပ်နိုင်သည်။
- **DDS / topic load** — 200 Hz တွင် `/joint_states` 200 msg/s၊ GPIO status 4000 msg/s၊ odom/TF ကို 200 Hz လုပ်လျှင် နောက်ထပ် 400 msg/s ခန့် ထပ်တိုးမည်။ TUI က 20 status topics + odom + joint states ကို subscribe လုပ်ထားသဖြင့် callback queue မစုပုံအောင် စစ်ဆေးရမည်။
- **Timeout** — `timeout_ms = 1000` ဖြင့် frame တစ်ခု မလာလျှင် 1 s (cycle 200 ခု) block ဖြစ်နိုင်သဖြင့် 200 Hz အတွက် မသင့်တော်ပါ။ 5–20 ms သို့ လျှော့ရမည်။
- **Stale frame** — MCU က 200 Hz ပို့ပြီး ROS က 10 Hz ဖတ်နေဆဲ သို့မဟုတ် ROS က 200 Hz ဖြစ်သော်လည်း cycle slip ဖြစ်လျှင် buffer ထဲမှာ frame စုပုံမည်။ `rx_buffer_` အများဆုံး 4 frames (288 B) ဖြစ်သဖြင့် 200 Hz တွင် 20 ms အထိ stale ဖြစ်နိုင်သည်။ Latest frame ကိုသာ ယူသည့် logic လိုအပ်သည်။

### $\color{cyan}{\text{အကြံပြုသော လုပ်ဆောင်မှုအစီအစဉ်}}$

1. **Firmware ကို 200 Hz အရင်ပြောင်းပါ** — control loop/PID၊ TIM9 transmit နှင့် timeout counter (400 ticks) အားလုံး 200 Hz ဖြစ်ကြောင်း အတည်ပြုပါ။ Firmware source မရှိလျှင် firmware engineer နှင့် တွဲလုပ်ရမည်။
2. **Link ကို မြှင့်ပါ** — 200 Hz အတွက် အနည်းဆုံး 460800 baud (ဖြစ်နိုင်လျှင် 921600) ကို အကြံပြုသည်။ `stm32_comms.hpp` တွင် baud mapping ထပ်ထည့်ပြီး xacro ရဲ့ `baud_rate` နှင့် firmware ကို တူညီအောင် ပြောင်းပါ။ USB CDC ဖြစ်လျှင် baud သာမက actual latency ကိုပါ တိုင်းတာပါ။
3. **ROS config ကို ပြောင်းပါ** — `update_rate: 200`၊ `loop_rate: 200`၊ `timeout_ms: 5–20`၊ `publish_rate` ကို လိုအပ်သည့်အတိုင်း (20–50 Hz သို့မဟုတ် 200 Hz) သတ်မှတ်ပါ။ `cmd_vel_timeout: 0.5` ကို ဆက်ထားနိုင်သည်။
4. **GPIO load ကို လျှော့ပါ** — `gpio_controller` က status 20 ခုကို 200 Hz နှင့် publish မလုပ်ဘဲ 10–50 Hz သို့ decimate လုပ်ခြင်းဖြင့် DDS load ကို သိသိသာသာ လျှော့နိုင်သည်။
5. **Stale frame ကို ဖယ်ရှားပါ** — `read_values()` တွင် latest complete frame ကိုသာ ယူပြီး ကျန် frames ကို drop/flush လုပ်ပါ။
6. **တိုင်းတာစစ်ဆေးပါ** — `ros2 topic hz` ဖြင့် `/joint_states` နှင့် status topics အမှန်တကယ် 200 Hz ရသလား၊ controller_manager overrun/missed update warning ရှိသလား၊ CPU load နှင့် serial frame drop/jitter ဘယ်လောက်ရှိသလဲ စစ်ဆေးပါ။ လိုအပ်လျှင် RT scheduling/CPU isolation သုံးပါ။

> **အခြားရွေးချယ်စရာ (များသောအားဖြင့် ပိုကောင်းသော ဗိသုကာ)** — Motor velocity inner loop ကို STM32 ပေါ်တွင် 200 Hz–1 kHz ဖြင့် run ပြီး ROS 2 `controller_manager` ကို 50–100 Hz (သို့မဟုတ် 200 Hz လိုအပ်မှသာ) ထားနိုင်သည်။ Readme 01 ရဲ့ Multi-rate Control Architecture အရ Navigation 5–20 Hz၊ Motion 20–100 Hz၊ Motor 100–1000 Hz ဖြစ်သဖြင့် ROS ကို 200 Hz မဖြစ်မနေ မလိုအပ်ပါ။ သို့သော် 200 Hz ကို ရွေးလျှင် firmware + link + ROS loop အားလုံး တစ်ပြိုင်နက် 200 Hz ဖြစ်ရမည်ဖြစ်ပြီး 460800+ link နှင့် timing tuning လိုအပ်မည်။

---

## $\color{red}{\text{နိဂုံး}}$

- **ROS 2/ros2_control control loop** — 10 Hz ($T_s=100$ ms); `loop_rate=10` xacro ထဲတွင်ရှိသော်လည်း C++ က အသုံးမပြုဘဲ `controller_manager.update_rate` က ထိန်းချုပ်သည်။
- **STM32 firmware (doc)** — 100 Hz ($T_s=10$ ms), 25-token data / 15-token command; 2 s PC-data timeout; firmware source မပါ။
- **UART/Protocol 2** — 115200 8N1; `PC_DATA` 32 B = 2.778 ms; `MCU_DATA` 72 B = 6.250 ms; 100 Hz တွင် direction အလိုက် 27.78% / 62.5%, sequential 90.28%; 200 Hz မှာ MCU_DATA မဆံ့ပါ။
- **Timeouts** — serial 1000 ms, handshake 10 attempts (worst 10 s), `cmd_vel_timeout` 500 ms, STM32 doc timeout 2000 ms, log throttle 5000 ms။
- **Readme 01/02 ချိတ်ဆက်မှု** — Package ရဲ့ ROS 10 Hz loop သည် guideline 10–20× အရ control bandwidth 0.5–1 Hz သာ ပေးနိုင်ပြီး STM32 doc 100 Hz က 5–10 Hz ပေးနိုင်သည်။ Motor $\tau$ မရှိသဖြင့် plant bandwidth တိုက်ရိုက်တွက်မရပါ။ Protocol 2 packet timing သည် Readme 02 တွက်ချက်မှုများနှင့် ကိုက်ညီပြီး 200 Hz reference example အတွက် 115200 baud မလုံလောက်ကြောင်း အတည်ပြုသည်။
- **200 Hz ရွေးချယ်လျှင်** — Firmware (control loop + transmit) နှင့် link (115200 → အနည်းဆုံး 460800 အကြံပြု; 230400 သည် theoretical သာ) ကို အရင်ပြောင်းပြီးမှ `controller_manager.update_rate: 200` သို့ တင်ပါ။ 5 ms period အတွင်း `read()` + controllers + `write()` ဆံ့မှသာ PC/ROS 2 က လိုက်နိုင်မည်ဖြစ်ပြီး GPIO status 4000 msg/s နှင့် timeout 1000 ms တို့ကို ပြန်ပြင်ရမည်။

References:

- [Control Loop Design — အခြေခံ အကျဉ်းချုပ်](01_bw_frequency_to_sampling_frequency.md)
- [Communication Frequency နှင့် UART/Protocol 2](02_with_communication_frequency.md)
- [Package README](../cpp_sample/stm32f4_system_interface_gpio/README.md)
- [Handshake & Graceful Disconnect README](../cpp_sample/stm32f4_system_interface_gpio/hardware/include/stm32f4_system_interface_gpio/README.md)
- [Protocol 2 definition](../cpp_sample/stm32f4_system_interface_gpio/hardware/include/stm32f4_system_interface_gpio/rom_communication.h)
