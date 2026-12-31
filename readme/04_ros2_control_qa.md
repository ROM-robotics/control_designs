# $\color{#00c853}{\text{ROS 2 Control — Q\&A (Link 200 Hz, diffbot\_base\_controller, Protocol 2, Timeout, Script)}}$

ဒီစာတမ်းက [`readme/03_ros2_control.md`](03_ros2_control.md) နဲ့ [`scripts/mcu_to_cm_freq.py`](../scripts/mcu_to_cm_freq.py) ကို အခြေခံပြီး မေးထားတဲ့ မေးခွန်း ၅ ခုကို ဖြေထားပါတယ်။

| Q | အကြောင်းအရာ | အတိုချုပ် |
| --- | --- | --- |
| Q1 | Link ကို 200 Hz ရအောင်လုပ်ခြင်း | `115200` မရ။ အနည်းဆုံး budget baud **346,666.7 bps** → standard **460800 bps** (သို့) **921600 bps**; C++ mapping + xacro + firmware အားလုံးပြောင်းရမည် |
| Q2 | `diffbot_base_controller` 10 Hz နှင့် 50 Hz | Controller update သည် `controller_manager.update_rate` အတိုင်း; `publish_rate` က odom/TF သာ; CM ထက်မမြန်နိုင်ပါ။ 50 Hz သည် mobile robot outer loop/odom အတွက် လုံလောက်ပြီး မမြင့်လွန်းပါ |
| Q3 | Protocol 2 မှာ `\r\n` 2 bytes ထပ်ထည့်ရမလား | မလိုပါ။ Protocol 2 data သည် raw binary struct + checksum framing ဖြစ်သည်; `\r\n` သည် handshake text အတွက်သာ |
| Q4 | `cmd_vel_timeout` နှင့် STM32 PC-data timeout | ROS က 0.5 s နောက် command ကို zero; STM32 က 2 s PC data မရလျှင် streaming/RPM auto-disable |
| Q5 | `mcu_to_cm_freq.py` က 200 Hz → CM 200 Hz တွက်နိုင်လား | ရပါသည်။ `--mcu-hz 200 --cm-hz 200` → min **346,666.7 bps**, standard **460800 bps**, CM **200 Hz**, coverage **100%** |

---

## $\color{red}{\text{Q1. မင်းပြောတဲ့ link ကို 200 Hz ရအောင် ဘယ်လိုလုပ်မလဲ?}}$

**ဖြေ —** လက်ရှိ link က UART **115200 baud, 8N1** ဖြစ်ပြီး 200 Hz ($T_s = 5\,\text{ms}$) အတွက် လုံးဝမလုံလောက်ပါ။ 200 Hz ရအောင် link ကို **460800 bps** (သို့မဟုတ် ပိုလုံခြုံသော **921600 bps**) မြှင့်ရပါမယ်။

### $\color{cyan}{\text{1. ဘာကြောင့် 115200 မရသလဲ}}$

Protocol 2 packet အရွယ်အစားများ — `PC_DATA` 32 B, `MCU_DATA` 72 B, sequential 104 B။

| Baud | `PC_DATA` 32 B | `MCU_DATA` 72 B | Sequential 104 B | 5 ms period ထဲ | အဖြေ |
| --- | --- | --- | --- | --- | --- |
| **115200** (လက်ရှိ) | 2.778 ms | **6.250 ms** | 9.028 ms | −4.028 ms | **မဖြစ်နိုင်ပါ** — `MCU_DATA` တစ်ခုတည်းက 5 ms ထက်ကြာသည် |
| **230400** (C++ support အမြင့်ဆုံး) | 1.389 ms | 3.125 ms | 4.514 ms | 5.514 ms total (overhead 1 ms ပါ) > 5 ms | **budget မဆံ့ပါ** (`OVER_BUDGET`, slack −0.514 ms) |
| **460800** | 0.694 ms | 1.562 ms | 2.257 ms | total 3.257 ms | **အကြံပြု — FULL_COVERAGE** (65.1% usage, slack 1.743 ms) |
| **921600** | 0.347 ms | 0.781 ms | 1.128 ms | total 2.128 ms | FULL_COVERAGE — margin ပိုများ |

Budget အရ လိုအပ်သော အနိမ့်ဆုံး baud —

$$
T_{wire,usable} = (1 - 0.20)(5\,\text{ms}) - 1\,\text{ms} = 3\,\text{ms}
$$

$$
B_{min} = \frac{104 \times 10 \times 1000}{3} = 346{,}666.7\,\text{bps}
$$

Directional limit (`MCU_DATA` only) က $72 \times 10 \times 200 = 144{,}000$ bps ဖြစ်သဖြင့် budget limit က ပိုကြီးသည်။ ထို့ကြောင့် standard baud စာရင်းထဲက နောက် baud ဖြစ်တဲ့ **460800 bps** ကို ရွေးရပါမည်။

### $\color{cyan}{\text{2. လုပ်ရမည့်အဆင့်များ}}$

| အဆင့် | နေရာ | ပြောင်းရမည့်အချက် |
| --- | --- | --- |
| 1 | **STM32 firmware** | Control loop/PID ကို 200 Hz; TIM9 transmit ကို 200 Hz; 2 s timeout counter ကို 200 Hz tick ဖြင့် **400 ticks**; UART/USB baud ကို 460800 (သို့ 921600) ပြောင်းရန်; TX/RX buffer/DMA စစ်ရန် |
| 2 | **`stm32_comms.hpp`** | `convert_baud_rate()` ထဲ `460800` (နှင့် `921600`) case ထည့်ရန် — လက်ရှိ code က 230400 အထိသာ support လုပ်သည် |
| 3 | **`diffbot.ros2_control.xacro`** | `baud_rate=460800`၊ `loop_rate=200`၊ data read `timeout_ms` ကို 3–5 ms ခန့်သို့ လျှော့ရန် (အောက်က သတိပေးချက်ကြည့်ပါ) |
| 4 | **`diffbot_controllers.yaml`** | `controller_manager.update_rate: 200`; `diffbot_base_controller.publish_rate` ကို 20–50 Hz သို့ 200 Hz လိုအပ်သလို ရွေးရန် |
| 5 | **Cable / driver** | `/dev/ROMVCP` ကဲ့သို့ native USB CDC ဖြစ်လျှင် baud သည် virtual line coding သာဖြစ်နိုင်သဖြင့် USB polling/latency ကို လက်တွေ့တိုင်းရန် |

`stm32_comms.hpp` ထဲ ထည့်ရမည့် mapping ဥပမာ —

```cpp
case 460800: return LibSerial::BaudRate::BAUD_460800;
case 921600: return LibSerial::BaudRate::BAUD_921600;
```

> **သတိထားရန် — `timeout_ms` ကို handshake နှင့် data read နှစ်ခုလုံးသုံးထားသည်။**
> `on_activate()` က `ROM_HANDSHAKE\r\n` ကို `send_msg()` နှင့်ပို့ပြီး `ReadLine(..., timeout_ms_)` ဖြင့် `ROM_ACK` စောင့်သည်။ `timeout_ms` ကို 3–5 ms လျှော့လိုက်လျှင် handshake ACK မရောက်မီ timeout ဖြစ်ပြီး activation fail ဖြစ်နိုင်သည်။ ထို့ကြောင့် **handshake timeout (ဥပမာ 1000 ms) နှင့် data read timeout (3–5 ms) ကို သီးခြား parameter ခွဲရန်** အကြံပြုသည်။
>
> ထို့ပြင် C++ mapping မထည့်ဘဲ xacro ထဲ 460800 ရိုက်ထည့်လျှင် `convert_baud_rate()` က `default:` ထဲဝင်ပြီး **115200 သို့ fallback** ဖြစ်သွားမည်။

### $\color{cyan}{\text{3. စစ်ဆေးပုံ}}$

- `python3 scripts/mcu_to_cm_freq.py --mcu-hz 200 --cm-hz 200` ဖြင့် timing table ကို ပြန်စစ်ပါ။
- `ros2 topic hz /joint_states` နှင့် `/diffbot_base_controller/odom` ကို တိုင်းပါ။
- `controller_manager` ရဲ့ missed update/overrun warning ရှိမရှိ စစ်ပါ။
- Serial frame ကြား interval ကို 5 ms နှင့် jitter ကို logic analyzer/serial log ဖြင့် တိုင်းပါ။

---

## $\color{red}{\text{Q2. diffbot\_base\_controller 10 Hz ဆိုတော့ controller manager ထက်ပိုမမြန်နိုင်တော့ဘူးလား? 50 Hz လောက်ဆိုလုံလောက်လား? မမြန်လွန်းဘူးလား? ဘာကို publish လုပ်တာလဲ?}}$

### $\color{cyan}{\text{1. Controller manager ထက် မမြန်နိုင်ခြင်း}}$

**မမြန်နိုင်ပါ။** `diffbot_base_controller` သည် `diff_drive_controller/DiffDriveController` type ဖြစ်ပြီး ros2_control controller အားလုံးလိုပဲ `controller_manager` ရဲ့ control cycle တစ်ခုစီအတွင်း `update(time, period)` ကို တစ်ကြိမ်သာ ခေါ်ခံရသည်။

```
controller_manager (update_rate = 10 Hz, Ts = 100 ms)
  └─ read()  [hardware]
  └─ update() [joint_state_broadcaster, diffbot_base_controller, gpio_controller]
  └─ write() [hardware]
```

- `diffbot_base_controller.update()` ရဲ့ အမှန်တကယ် run rate = **`controller_manager.update_rate`** (လက်ရှိ **10 Hz**)။
- `publish_rate: 10.0` သည် odom/TF ကို ဘယ်လောက်ကြာတစ်ခါ publish လုပ်မလဲ ဆိုတာသာ။ Publish လုပ်တာက `update()` ထဲမှာပဲဖြစ်သဖြင့် **`publish_rate` ကို CM update rate ထက်မြင့်အောင် ထားလျှင်လည်း CM rate ထက် မမြန်နိုင်ပါ**။
- ထို့ကြောင့် 10 Hz ⇒ controller update, odom/TF publish, hardware read/write အားလုံး 10 Hz ဖြစ်သည်။ 50 Hz လိုချင်လျှင် `controller_manager.update_rate: 50` ကို ပြောင်းရမည်; xacro ထဲက `loop_rate` ကို C++ က အသုံးမပြုသဖြင့် ၎င်းတစ်ခုတည်းပြောင်းလျှင် မထိရောက်ပါ။

### $\color{cyan}{\text{2. ဘာကို publish/subscribe လုပ်တာလဲ}}$

| အမျိုးအစား | Topic / Interface | အသေးစိတ် |
| --- | --- | --- |
| Publish | `nav_msgs/msg/Odometry` — `/diffbot_base_controller/odom` (controller namespace) | Wheel encoder state များမှ တွက်ထားသော robot pose/twist; rate ကို `publish_rate` က သတ်မှတ်သည် |
| Publish | TF — `odom` → `base_footprint` | `enable_odom_tf: true` ဖြစ်သဖြင့် odom transform ကို TF ဖြင့်လည်း ထုတ်သည် |
| Subscribe | `/cmd_vel` (`geometry_msgs/msg/Twist`) | Teleop/navigation မှ velocity command; callback event-driven ဖြစ်ပြီး hardware ဆီကို နောက် `update()` တွင် ရေး |
| Command interface | Left/right wheel velocity | `cmd_vel` ကို differential drive kinematics ဖြင့် wheel rad/s သို့ပြောင်းပြီး hardware command interface ထဲရေး; hardware `write()` က `PC_DATA` (RPM) အဖြစ် STM32 ဆီပို့သည် |
| State interface | Wheel position/velocity | Hardware `read()` က `MCU_DATA` မှ ဖတ်ထားသော encoder/RPM ကို ဖတ်သည် |

ဆက်စပ်သည့် အခြား publish များ — `joint_state_broadcaster` က `/joint_states`; `gpio_controller` က status topic 20 ခု (LED/GPIO/ADC/estop) ကို update cycle တစ်ခုလျှင် publish သည်။

### $\color{cyan}{\text{3. Mobile robot အတွက် 50 Hz လုံလောက်လား? မမြန်လွန်းဘူးလား?}}$

**သာမန် mobile robot အတွက် 50 Hz သည် လုံလောက်ပြီး မမြန်လွန်းပါ။** Guideline $f_s \ge (10 \sim 20) f_{BW}$ အရ 50 Hz သည် control bandwidth ကို **2.5–5 Hz** ထိ ထိန်းနိုင်သည်။ Wheeled mobile robot ရဲ့ outer motion/odometry bandwidth သည် များသောအားဖြင့် 0.5–2 Hz ခန့်ဖြစ်သဖြင့် 50 Hz က လုံလောက်သည်။

| အချက် | 10 Hz (လက်ရှိ) | 50 Hz | မှတ်ချက် |
| --- | --- | --- | --- |
| CM cycle period | 100 ms | 20 ms | 50 Hz → $T_s = 20$ ms |
| Outer motion/odometry bandwidth guideline | 0.5–1 Hz | **2.5–5 Hz** | Mobile robot outer loop အတွက် သင့်တော် |
| Odometry/TF smoothness | ကြမ်း၊ 100 ms gap | ချောမွေ့ | Nav2/localization အတွက် 20–50 Hz က ပိုကောင်း |
| ROS 2 / DDS load | နည်း | အလယ်အလတ် | GPIO 20 topics × 50 Hz = 1,000 msg/s — စီမံနိုင်သည် |
| Inner motor velocity loop | STM32 ပေါ်တွင် 100–1000 Hz | STM32 ပေါ်တွင် ဆက်ထား | ROS 50 Hz ဖြင့် motor PID မလုပ်ရ — MCU inner loop ကို မပြောင်းလဲ |

**အရေးကြီးချက် —** 50 Hz သည် outer/motion layer အတွက်သာ။ Wheel motor ရဲ့ inner velocity/PID loop ကို STM32 ပေါ်တွင် 100–500 Hz (သို့ 1 kHz) ဖြင့် ဆက်လုပ်သင့်သည်။ 50 Hz ကို "မမြန်လွန်း" ဟု ပြောနိုင်သော်လည်း **serial link** ကို စစ်ရပါမည် —

- MCU control 200 Hz + Protocol 2 TX 200 Hz + CM 50 Hz ⇒ CM cycle တစ်ခုလျှင် MCU frame **4 ခု** ဝင်လာပြီး `read()` က 1 ခုသာ ယူသဖြင့် **coverage 25%** ဖြစ်သည်။ Wire က 200 Hz stream အားလုံးကို သယ်နိုင်ရမည် (default budget အရ **460800 bps**); frame အဟောင်းများ မစုပုံအောင် **latest-frame-only** logic ထည့်ရမည်။
- MCU 200 Hz ဆက်ထားပြီး Protocol 2 TX ကို 50 Hz သို့ decimate လုပ်လျှင် CM 50 Hz + TX 50 Hz ⇒ coverage 100%; default budget အရ အနိမ့်ဆုံး baud **69,333 bps** ဖြစ်သဖြင့် **115200 bps နဲ့ပင် ဆံ့သည်** (wire 9.028 ms၊ overhead 1 ms ပါ total 10.028 ms / 20 ms = 50.1%; 20% reserve budget 16 ms ထဲ ဆံ့သည်)။
- လက်ရှိ 115200 baud တွင် MCU 200 Hz TX ကို မပြောင်းဘဲ CM 50 Hz လျှော့ရုံဖြင့် **မရပါ** — TX က wire ကို 125% overload ဖြစ်နေမည်။

Reproduce —

```bash
# MCU 200 Hz, CM 50 Hz (TX 200 Hz) → partial 25%, 460800 needed
python3 scripts/mcu_to_cm_freq.py --mcu-hz 200 --cm-hz 50

# MCU 200 Hz, TX 50 Hz, CM 50 Hz → full coverage 100%, 115200 ok
python3 scripts/mcu_to_cm_freq.py --mcu-hz 200 --tx-hz 50 --cm-hz 50
```

---

## $\color{red}{\text{Q3. C++ မှာ Protocol 2 ကို လက်ရှိသုံးထားပုံအရ နောက်ထပ် r, n တွေ 2 Bytes ထပ်ပေါင်းဖို့ လိုမလား?}}$

**ဖြေ — မလိုပါ။** လက်ရှိ C++ code က Protocol 2 data ကို **raw binary struct** အဖြစ် တိုက်ရိုက်ပို့/ဖတ်ပြီး **checksum** ဖြင့်သာ frame boundary ကို ရှာသည်။ `\r\n` သည် handshake/control text (`ROM_HANDSHAKE\r\n`, `ROM_ACK\r\n`, `ROM_STOP\r\n`) အတွက်သာ ဖြစ်သည်။

### $\color{cyan}{\text{လက်ရှိ usage}}$

| လုပ်ဆောင်ချက် | Code | အသေးစိတ် |
| --- | --- | --- |
| PC → MCU | `set_parameter()` — `serial_conn_.Write(binary_payload)` | `memcpy(..., sizeof(PC_DATA))` ဖြင့် **32 bytes** အတိအကျ ရေး; delimiter မပါ |
| MCU → PC | `read_values()` → `try_parse_frame_from_buffer()` | Byte တစ်ခုချင်း `rx_buffer_` ထဲထည့်ပြီး 72 bytes ပြည့်တိုင်း `calculateChecksumForMcuData()` နှင့် စစ်သည်; မကိုက်လျှင် 1 byte ရွှေ့ပြီး ပြန်ရှာ (checksum-based resync) |
| Frame delimiter | — | Protocol 2 data frame တွင် **မရှိပါ** |
| `\r\n` | `send_msg()` / `send_msgs()` — handshake, ACK, STOP | Text command များအတွက်သာ |

### $\color{cyan}{\text{r,n ထပ်ထည့်လျှင် ဘာဖြစ်မလဲ}}$

1. `sizeof(PC_DATA)` / `sizeof(MCU_DATA)` ပေါ်အခြေခံထားသော လက်ရှိ parser နှင့် မကိုက်တော့ပါ — packet အရွယ်အစားက `PC_DATA` 32 → **34 B**, `MCU_DATA` 72 → **74 B** ဖြစ်သွားမည်။
2. Firmware transmitter/receiver နှစ်ဖက်လုံး delimiter ထည့်/ဖယ်ရှားရမည်; script ထဲက `PC_DATA_BYTES = 32`, `MCU_DATA_BYTES = 72` ကိုပါ ပြောင်းရမည်။
3. Protocol 2 data သည် binary ဖြစ်သဖြင့် `0x0D 0x0A` bytes များ payload ထဲ မတော်တဆပါနိုင်သည် — delimiter တစ်ခုတည်းဖြင့် frame ခွဲခြင်းက မလုံခြုံပါ။ Checksum + fixed length က ပိုကောင်းပြီး လက်ရှိ code က ထိုနည်းကို သုံးထားသည်။
4. Wire time အနည်းငယ်တိုးပြီး (ဥပမာ 200 Hz/460800 တွင် direction တစ်ခုလျှင် ~0.043 ms) slack လျော့မည်။

**နိဂုံး —** Protocol 2 ကို raw binary + checksum အဖြစ် ဆက်သုံးပါ; `\r\n` ထပ်မထည့်ပါနှင့်။ `\r\n` လိုအပ်သည်မှာ handshake (`ROM_HANDSHAKE`, `ROM_ACK`, `ROM_STOP`) ကဲ့သို့ text command များအတွက်သာဖြစ်သည်။

---

## $\color{red}{\text{Q4. cmd vel timeout နဲ့ STM32 PC data timeout က ဘာတွေလဲ? ဘယ်လိုအလုပ်လုပ်သလဲ?}}$

### $\color{cyan}{\text{1. ROS 2 `cmd vel timeout` — 0.5 s}}$

`diffbot_controllers.yaml` ထဲက `diffbot_base_controller.cmd_vel_timeout: 0.5` s သည် **ROS controller-level command timeout** ဖြစ်သည်။

- `/cmd_vel` message ရောက်တိုင်း callback က နောက်ဆုံးရောက်ချိန် (last command time) ကို update လုပ်သည် (event-driven)။
- `diffbot_base_controller.update()` တစ်ကြိမ်စီတွင် နောက်ဆုံး `/cmd_vel` ရောက်ခဲ့သည်မှာ `cmd_vel_timeout` (0.5 s) ကျော်သွားပြီလား စစ်သည်။
- **ကျော်သွားလျှင်** wheel command ကို **သုည velocity** သို့ ပြောင်းပြီး robot ကို ရပ်စေသည်။
- `update()` က CM rate ဖြင့်သာ run သဖြင့် အမှန်တကယ်ရပ်သည့်အချိန်သည် `0.5 s + တစ် cycle` ခန့်ဖြစ်သည် — 10 Hz တွင် 0.5–0.6 s (cycle 5 ခု)၊ 50 Hz တွင် 0.5–0.52 s။
- Timeout ဖြစ်သော်လည်း **ROS က `PC_DATA` (RPM=0) ကို CM rate အတိုင်း ဆက်ပို့နေဆဲ** ဖြစ်သည်။ ဆိုလိုသည်မှာ STM32 ဘက် PC-data timeout ကို ဤအချက်က မတွန်းလှန်ပါ (zero command သည် data message တစ်ခုအဖြစ် ရောက်နေသည်)။
- `cmd_vel_timeout` သည် ROS clock အခြေခံ wall-clock timeout ဖြစ်သဖြင့် CM rate ပြောင်းလျှင် 0.5 s တန်ဖိုးကို ပြောင်းရန် မလိုပါ; သို့သော် cycle အရေအတွက်က 10 Hz တွင် 5 cycle, 50 Hz တွင် 25 cycle, 200 Hz တွင် 100 cycle ဖြစ်သွားမည်။

### $\color{cyan}{\text{2. STM32 PC-data timeout — 2 s}}$

`hardware/include/stm32f4_system_interface_gpio/README.md` အရ STM32 firmware သည် PC ဆီက data **2 s** မရရှိလျှင် auto-disable လုပ်သည် (firmware source `main.c` package ထဲမပါသဖြင့် documentation အဆင့်သာ)။

- Normal streaming အတွင်း PC data (`PC_DATA` 32 B) ရောက်တိုင်း timeout timer/counter ကို reset လုပ်သည်။
- 2 s ကြာအောင် data တစ်ခုမှမရလျှင် STM32 က **`streaming_enabled = false`** လုပ်၍ **RPM = 0** ဖြစ်စေပြီး streaming ကို ရပ်သည် (IDLE သို့ပြန်)။
- Counter ကို firmware control loop tick ဖြင့်တွက်လျှင် — 100 Hz တွင် **200 ticks**, 200 Hz တွင် **400 ticks** ဖြစ်ရမည်။ 200 Hz ပြောင်းပြီး 200 ticks ထားခဲ့လျှင် timeout က 1 s သို့ လျော့သွားမည်။
- Timeout ဖြစ်ပြီးနောက် STM32 က `MCU_DATA` ပို့ခြင်းရပ်သွားသဖြင့် PC ဘက် `read_values()` က response မရဘဲ timeout/ERROR ဖြစ်နိုင်သည်။ ပြန်စရန် `ROM_HANDSHAKE\r\n` → `ROM_ACK` handshake လိုသည် (သို့မဟုတ် connection ပြန်ချိတ်).
- `on_deactivate()` တွင် PC က `ROM_STOP\r\n` ပို့ပြီး STM32 က ချက်ချင်း streaming ရပ်ကာ RPM=0 လုပ်သည် — 2 s timeout စောင့်ရန် မလို။

### $\color{cyan}{\text{3. နှစ်ခုပေါင်း အလုပ်လုပ်ပုံ}}$

| အခြေအနေ | `cmd_vel_timeout` (0.5 s) | STM32 PC-data timeout (2 s) | ရလဒ် |
| --- | --- | --- | --- |
| Teleop/nav ရပ်သွားသည်၊ ROS loop ဆက်လုပ် | 0.5 s နောက် wheel command = 0; `PC_DATA` zero ကို ဆက်ပို့ | Data ရနေသေးသဖြင့် မတွန်းပါ | Robot က 0.5 s နောက် ရပ်; STM32 streaming ဆက် |
| ROS node/loop သေသွားသည်၊ PC က data မပို့တော့ | Timeout စစ်မည့် `update()` မရှိတော့ | 2 s နောက် STM32 က streaming ရပ် + RPM=0 | Robot က 2 s အောက်ဆုံး runaway မဖြစ်; ပြန်စရန် handshake လို |
| USB cable ဖြုတ်သည် | Controller loop ဆက်လုပ်နိုင်သော်လည်း hardware ERROR/disconnect | PC data မရလျှင် 2 s နောက် STM32 ရပ် | C++ `safe_disconnect()` + STM32 timeout နှစ်လွှာ fail-safe |
| `on_deactivate()` / graceful stop | — | `ROM_STOP\r\n` | ချက်ချင်း streaming ရပ် + RPM=0 |

> **အကျဉ်း —** `cmd_vel_timeout` သည် **ROS controller ဘက်**က "command အသစ်မလာတော့လျှင် သုည command ပို့" စေသော timeout ဖြစ်ပြီး 0.5 s ဖြစ်သည်။ STM32 PC-data timeout သည် **firmware ဘက်**က "PC နှင့် ဆက်သွယ်မှု လုံးဝပြတ်တောက်လျှင် ရပ်" စေသော timeout ဖြစ်ပြီး 2 s ဖြစ်သည်။ 0.5 s < 2 s ဖြစ်သဖြင့် normal command ပျောက်ခြင်းကို ROS က အရင်ဖမ်းသည်; ဖမ်းမရသော system/cable failure ကို STM32 က 2 s နောက် ဖမ်းသည်။

---

## $\color{red}{\text{Q5. `mcu to cm freq.py` မှာ MCU 200 Hz ထည့်လိုက်ရင် CM 200 Hz ရအောင် ထားရမည့် baud rate နဲ့ Hz ကို တွက်ချက်ပေးနိုင်လား? Protocol 2 အရပေါ့။}}$

**ဖြေ — ရပါသည်။** Script တွင် ထို mode ကို ထည့်ထားပြီးသားဖြစ်သည်။ `--mcu-hz 200` (auto mode) သို့မဟုတ် `--mcu-hz 200 --cm-hz 200` (fixed-rate feasibility mode) ဖြင့် တွက်နိုင်သည်။

### $\color{cyan}{\text{1. Reproduce command}}$

```bash
cd /home/mr_robot/Desktop/control_designs

# Auto: MCU 200 Hz → CM rate နှင့် baud ကို အလိုအလျောက်ရွေး
python3 scripts/mcu_to_cm_freq.py --mcu-hz 200

# Fixed: MCU 200 Hz နှင့် CM 200 Hz ကို တိုက်ရိုက်စစ်
python3 scripts/mcu_to_cm_freq.py --mcu-hz 200 --cm-hz 200
```

### $\color{cyan}{\text{2. script ရဲ့ output default overhead 1 ms, reserve 20 percent}}$

| အချက် | ရလဒ် |
| --- | --- |
| STM32 firmware/TX rate | **200 Hz** ($T_s = 5$ ms) |
| Protocol 2 packet | `PC_DATA` 32 B, `MCU_DATA` 72 B, sequential 104 B |
| Minimum baud (budget) | **346,666.7 bps** |
| Next standard baud | **460800 bps** |
| Selected baud | **460800 bps** |
| `controller_manager.update_rate` | **200 Hz** (200 Hz requested / auto) |
| Coverage | **100%** (1 MCU frame per CM cycle) |
| MCU wire per CM cycle | 1.562 ms |
| PC wire per CM cycle | 0.694 ms |
| Total used (wire + overhead 1 ms) | **3.257 ms** (65.1% of 5 ms period) |
| Usable budget after 20% reserve | 4.000 ms |
| Reserve remaining | **0.743 ms** |
| Suggested data read timeout | **≤ 3.12 ms** (1000 ms သည် cycle 200 ခု) |
| Status | **FULL_COVERAGE** |

Baud အလိုက် — 230400 မဆံ့ပါ (`total 5.514 ms`, usage 110.3%, slack −0.514 ms, `OVER_BUDGET`)၊ 460800 ဆံ့သည်၊ 921600 သည် ပိုလုံခြုံသည်။

### $\color{cyan}{\text{3. Script က ဘယ်လိုတွက်သလဲ (Protocol 2 အရ)}}$

$$
T_b = \frac{10}{B},\qquad
T_{pc} = 32T_b,\qquad
T_{mcu} = 72T_b,\qquad
T_{seq} = T_{pc} + T_{mcu} = 104T_b
$$

CM 200 Hz ($T_{cm} = 5$ ms) နှင့် 1:1 coverage အတွက် —

$$
T_{wire,usable} = (1 - r)T_{cm} - C_o = 0.8 \times 5 - 1 = 3\,\text{ms}
$$

$$
B_{min} = \max\left(
\frac{N_{seq}\times 10 \times 1000}{T_{wire,usable}},
\; N_{mcu}\times 10 \times f_{mcu},
\; N_{pc}\times 10 \times f_{cm}
\right)
$$

$$
= \max\left(\frac{104 \times 10 \times 1000}{3},\; 72 \times 10 \times 200,\; 32 \times 10 \times 200\right)
= \max(346{,}666.7,\; 144{,}000,\; 64{,}000)
= \mathbf{346{,}666.7\,\text{bps}}
$$

Standard baud စာရင်း (115200, 230400, 460800, 921600) ထဲမှ 346,666.7 bps ထက် မငယ်သော အနိမ့်ဆုံးက **460800 bps** ဖြစ်သည်။ 460800 တွင် wire time 2.257 ms + overhead 1 ms = 3.257 ms < 4 ms usable budget ⇒ CM 200 Hz FULL_COVERAGE ရသည်။

### $\color{cyan}{\text{4. သတိထားရမည့်အချက်များ}}$

- Script ရဲ့ `--overhead-ms` (default 1 ms) နှင့် `--reserve` (default 0.20) သည် **assumption** များဖြစ်သည်။ Target PC ပေါ်တွင် controller/DDS overhead ကို တိုင်းပြီး `--overhead-ms` ပြန်ထည့်သင့်သည်။
- `--cm-hz` mode သည် `--tx-hz` (default = `--mcu-hz`) ကို Protocol 2 TX rate အဖြစ်သုံးသည်။ MCU control loop 200 Hz ဖြစ်ပြီး TX က 100 Hz/50 Hz သာ ပို့လျှင် `--tx-hz 100` / `--tx-hz 50` ထည့်ရမည်။
- Script က `convert_baud_rate()` တွင် 460800 mapping မရှိသေးကြောင်း warning ထုတ်သည် — Q1 အတိုင်း C++ mapping ထည့်ရမည်။
- Script က timing/bandwidth ကိုသာ တွက်သည်; firmware 200 Hz ပြောင်းခြင်း၊ TIM9 200 Hz၊ 2 s → 400 ticks timeout၊ latest-frame buffer logic နှင့် PC/USB jitter တို့ကို သီးခြားစစ်ရမည်။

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
