# $\color{#00c853}{\text{STM32 → Controller Manager Frequency Design — Protocol 2 Coverage Algorithm}}$

ဒီစာတမ်းက STM32 firmware frequency (default **100 Hz**) ကို အခြေခံပြီး ROS 2 `controller_manager` ရဲ့ `update_rate` ကို ဘယ်လောက်ထားသင့်သလဲ၊ Protocol 2 packet များကို **coverage 100%** ဖြစ်အောင် baud rate နှင့် timing ကို ဘယ်လိုတွက်ချက်မလဲ ဆိုတာကို algorithm အနေနဲ့ ဖော်ပြထားပါတယ်။

- Algorithm script — [`scripts/mcu_to_cm_freq.py`](../mcu_to_cm_freq.py)
- ဆက်စပ်စာတမ်း — [`readme/03_ros2_control.md`](../../readme/03_ros2_control.md) (Q1/Q2)

---

## $\color{red}{\text{အဓိကရလဒ် (current 100 Hz design)}}$

Script ရဲ့ default assumption များဖြစ်သည့် controller/ROS overhead **1.0 ms/cycle** နှင့် jitter အတွက် period ၏ **20%** ကို ချန်ထားသည့် အခြေအနေတွင် —

| အချက် | Auto mode default | Current configured design |
| --- | --- | --- |
| STM32 firmware frequency | **100 Hz** ($T_s = 10\,\text{ms}$) | **100 Hz** ($T_s = 10\,\text{ms}$) |
| Protocol 2 `PC_DATA` / `MCU_DATA` | **32 B / 72 B** | **32 B / 72 B** |
| လိုအပ်သော အနိမ့်ဆုံး baud (budget အရ) | **148,571.4 bps** | 148,571.4 bps (same budget) |
| ရွေးချယ်ရမည့် standard baud | **230400 bps** (lowest feasible) | **460800 bps** (configured for margin) |
| `controller_manager.update_rate` | **100 Hz** — 1:1 coverage (100%) | **100 Hz** — 1:1 coverage (100%) |
| Sequential wire time (MCU + PC) | **4.514 ms** @ 230400 | **2.257 ms** @ 460800 |
| Overhead ပါ total budget | **5.514 ms** (period ၏ 55.1%) | **3.257 ms** (period ၏ 32.57%) |
| ကျန်ရှိသော slack | **4.486 ms** (44.9%) | **6.743 ms** (67.43%) |
| 115200 baud | **မလုံလောက်ပါ** — +1 ms overhead = 10.028 ms > 10 ms | — |
| 230400 baud | **FULL_COVERAGE** | — |
| 460800 baud | FULL_COVERAGE | **အကြံပြု / configured** (margin ပိုများ) |

> **အရေးကြီး —** `stm32_comms.hpp` ရဲ့ `convert_baud_rate()` တွင် 460800 နှင့် 921600 mapping များ ပါပြီး xacro က `baud_rate: 460800`, `timeout_ms: 3`, `handshake_timeout_ms: 1000` ကို အသုံးပြုထားသည်။

---

## $\color{red}{\text{Variable နှင့် Constant များ}}$

| Symbol | အဓိပ္ပာယ် | Default / တန်ဖိုး |
| --- | --- | --- |
| $f_{mcu}$ | STM32 firmware/streaming frequency | **100 Hz** |
| $T_{mcu} = 1/f_{mcu}$ | MCU frame period | **10 ms** |
| $f_{cm}$ | `controller_manager` update rate | တွက်ချက်မည့်တန်ဖိုး |
| $T_{cm} = 1/f_{cm}$ | CM cycle period | 10 ms (100 Hz တွင်) |
| $B$ | UART baud rate | 115200 / 230400 / 460800 / 921600 |
| $N_{pc}$ | `sizeof(PC_DATA)` | 32 bytes |
| $N_{mcu}$ | `sizeof(MCU_DATA)` | 72 bytes |
| $N_{seq}$ | $N_{pc}+N_{mcu}$ | 104 bytes |
| $n_{bit}$ | 8N1 byte တစ်ခုအတွက် bit အရေအတွက် | 10 bits |
| $C_o$ | controller update + ROS/DDS overhead / cycle | 1.0 ms (assumption) |
| $r$ | jitter အတွက် ချန်ထားသော period ratio | 0.20 (20%) |

### $\color{cyan}{\text{Protocol 2 Wire Time များ}}$

$$
T_b = \frac{n_{bit}}{B} = \frac{10}{B}
$$

$$
T_{pc} = N_{pc}T_b = 32T_b,\qquad
T_{mcu} = N_{mcu}T_b = 72T_b
$$

$$
T_{seq} = T_{pc} + T_{mcu} = 104T_b
$$

`T_seq` ကို ROS code ရဲ့ `read()` ပြီးမှ `write()` လုပ်သည့် **sequential budget** အဖြစ် သုံးထားပါတယ်။ UART သည် full-duplex ဖြစ်သောကြောင့် direction တစ်ခုချင်းစီကို သီးခြားတွက်လျှင် ပိုမြန်နိုင်သော်လည်း code ၏ read → write အစဉ်နှင့် OS/USB jitter များကို ထည့်တွက်ရန် conservative `T_seq` ကို အသုံးပြုထားပါတယ်။

---

## $\color{red}{\text{Coverage ဆိုတာ ဘာလဲ}}$

> MCU က $f_{mcu}$ နှုန်းနဲ့ ပို့သော frame တစ်ခုစီကို ROS 2 `controller_manager` ရဲ့ cycle တစ်ခုစီက **တစ်ကြိမ်စီ ဖတ်ပြီး update/write လုပ်နိုင်ခြင်း** ဖြစ်သည်။

- **100% coverage** — $f_{cm} = f_{mcu}$ ဖြစ်ပြီး MCU frame တစ်ခုလျှင် CM cycle တစ်ခု ရှိသည်။ Frame ကျန်ခြင်း၊ ထပ်ဖတ်ခြင်း မရှိပါ။
- **Partial coverage** — $f_{cm} < f_{mcu}$ ဖြစ်ပြီး CM က MCU frame များထဲမှ တစ်စိတ်တစ်ပိုင်းကိုသာ ဖတ်သည်။ ဥပမာ coverage 50% ဆိုလျှင် frame ၂ ခုလျှင် ၁ ခုသာ ဖတ်သည်။
- CM ကို MCU ထက်မြန်အောင် မတင်သင့်ပါ — frame အသစ် မရောက်သေးမီ frame ဟောင်းကို ထပ်ဖတ်ခြင်း သို့မဟုတ် `read()` မှာ block ဖြစ်ခြင်း ဖြစ်နိုင်သည်။
- Frame များ buffer ထဲ စုပုံခြင်း (backlog) မဖြစ်အောင် $f_{cm} \le f_{mcu}$ ထားပြီး 1:1 coverage ကို ရည်မှန်းပါသည်။

---

## $\color{red}{\text{Algorithm (အဆင့်လိုက်)}}$

### $\color{cyan}{\text{Step 1 — Input များလက်ခံခြင်း}}$

လိုအပ်သော input များ — $f_{mcu}$, candidate baud များ, $C_o$, $r$, Protocol 2 packet size များ။ Default များမှာ $f_{mcu}=100$ Hz, $C_o=1.0$ ms, $r=0.20$, standard baud များ = 115200, 230400, 460800, 921600 ဖြစ်သည်။

### $\color{cyan}{\text{Step 2 — Baud တစ်ခုစီအတွက် Wire Time တွက်ခြင်း}}$

$$
T_b = \frac{10}{B},\qquad
T_{pc} = 32T_b,\qquad
T_{mcu} = 72T_b,\qquad
T_{seq} = T_{pc}+T_{mcu}
$$

Direction တစ်ခုချင်းစီ၏ capacity ကိုလည်း ရှာသည် —

$$
f_{mcu,max}^{dir} = \frac{1}{T_{mcu}},\qquad
f_{cm,max}^{dir} = \frac{1}{T_{pc}}
$$

### $\color{cyan}{\text{Step 3 — 1:1 Coverage အတွက် အနိမ့်ဆုံး Baud ရှာခြင်း}}$

CM cycle period $T_{cm}=1/f_{cm}$ ထဲမှာ jitter အတွက် $r$ ချန်ပြီး overhead $C_o$ နုတ်လျှင် wire transmission အတွက် ရနိုင်သော အချိန်မှာ —

$$
T_{wire,usable} = (1-r)T_{cm} - C_o
$$

1:1 coverage အတွက် $f_{cm}=f_{mcu}$ ဖြစ်ရမည်ဖြစ်သဖြင့် —

$$
B_{min,seq} = \frac{N_{seq}n_{bit}}{T_{wire,usable}}
= \frac{1040}{(1-r)T_{mcu} - C_o/1000}
$$

Directional limit များကိုပါ ထည့်လျှင် —

$$
B_{min} = \max\left(
B_{min,seq},\;
N_{mcu}n_{bit}f_{mcu},\;
N_{pc}n_{bit}f_{mcu}
\right)
$$

ထို့နောက် standard baud စာရင်းထဲမှ $B_{min}$ ထက် မငယ်သော **အနိမ့်ဆုံး baud** ကို ရွေးသည်။

### $\color{cyan}{\text{Step 4 — Baud တစ်ခုအတွက် အများဆုံး CM Rate ရှာခြင်း}}$

Baud $B$ ကို သတ်မှတ်ထားပြီး MCU က $f_{mcu}$ ဖြင့် အမြဲ stream ပို့နေလျှင် CM cycle တစ်ခုအတွင်း MCU frame အရေအတွက်မှာ $f_{mcu}/f_{cm}$ ဖြစ်သည်။ ထို့ကြောင့် CM cycle တစ်ခုရဲ့ wire time မှာ —

$$
T_{wire,cycle} = \frac{f_{mcu}}{f_{cm}}T_{mcu} + T_{pc}
$$

ထို့ကြောင့် budget condition $(1-r)T_{cm} - C_o$ ထဲ ဆံ့ရန် —

$$
f_{cm,max} = \frac{(1-r) - f_{mcu}T_{mcu}}{T_{pc} + C_o}
$$

1:1 coverage ($f_{cm}=f_{mcu}$) အတွက်သာ ဒီပုံသေနည်းသည် —

$$
f_{cm,max} = \frac{1-r}{T_{seq}+C_o}
$$

သို့ ပြန်လည်ရောက်သွားသည်။

### $\color{cyan}{\text{Step 5 — CM Update Rate ဆုံးဖြတ်ခြင်း}}$

- $f_{mcu} \le f_{cm,max}$ ဖြစ်လျှင် **$f_{cm}=f_{mcu}$** နှင့် coverage = **100%** ဖြစ်သည်။
- မဖြစ်လျှင် CM ကို MCU frame များထဲမှ အညီအမျှ ဖတ်နိုင်ရန် integer divisor သုံးသည် —

$$
n = \left\lceil \frac{f_{mcu}}{f_{cm,max}} \right\rceil,\qquad
f_{cm} = \frac{f_{mcu}}{n},\qquad
coverage = \frac{1}{n}
$$

ဒီအခြေအနေမှာ coverage မပြည့်တော့ဘဲ **baud မြှင့်ရန် သို့မဟုတ် firmware frequency လျှော့ရန်** လိုအပ်ကြောင်း warning ထုတ်သည်။

### $\color{cyan}{\text{Step 6 — Timeout နှင့် Safety Check}}$

Data read timeout သည် CM cycle တစ်ခုထက် မကြီးသင့်ပါ။ အကြံပြုတန်ဖိုးမှာ —

$$
T_{timeout} \le \min\left(T_{cm},\; \max(2T_{mcu},\; 2\,\text{ms})\right)
$$

ဖြစ်ပြီး handshake အတွက် timeout ကို သီးခြားထားသင့်သည်။ ဥပမာ 100 Hz တွင် data `timeout_ms = 3–5 ms` (current config **3 ms**) နှင့် handshake `ROM_ACK` timeout = **1000 ms** ဖြစ်သည်။ `timeout_ms = 1000` ကို data read တွင် မသုံးရပါ (CM cycle 100 ခုနှင့် ညီသည်)။

Final check များ — coverage 100% ဖြစ်ရမည်၊ `MCU_DATA` သည် period တစ်ခုထဲ ဆံ့ရမည်၊ C++ က baud ကို support လုပ်ရမည်၊ firmware control loop/TIM9/timeout ticks များလည်း တူညီရမည်။

### $\color{cyan}{\text{Algorithm Flow (Color Mermaid)}}$

```mermaid
flowchart TD
    A["Input<br/>f_mcu = 100 Hz, baud list, C_o, r"]:::input
    B["Wire timing<br/>T_b = 10/B<br/>T_pc = 32T_b, T_mcu = 72T_b"]:::calc
    C["Compute budget minimum baud<br/>B_min_seq and directional limits"]:::calc
    D{"Any standard baud<br/>B >= B_min?"}:::decision
    E["Choose lowest feasible baud<br/>Example: 230400 bps"]:::select
    F["Compute max CM rate<br/>f_cm,max = (1-r)/(T_seq + C_o)"]:::calc
    G{"f_mcu <= f_cm,max?"}:::decision
    H["Full coverage<br/>f_cm = f_mcu<br/>coverage = 100%"]:::ok
    I["Partial coverage<br/>n = ceil(f_mcu / f_cm,max)<br/>f_cm = f_mcu / n"]:::warn
    J["Check timeout, C++ baud mapping,<br/>firmware loop and buffer backlog"]:::check
    K["Output selected design<br/>CM rate, baud, coverage, slack"]:::output

    A --> B --> C --> D
    D -- "Yes" --> E --> F --> G
    D -- "No" --> J
    G -- "Yes" --> H --> J
    G -- "No" --> I --> J
    J --> K

    classDef input fill:#D6ECF7,stroke:#1565C0,color:#242220,stroke-width:2px
    classDef calc fill:#C2C3FF,stroke:#2B2579,color:#2B2579,stroke-width:2px
    classDef decision fill:#FFD9C7,stroke:#FC532B,color:#242220,stroke-width:2px
    classDef select fill:#DDF3D5,stroke:#2E7D32,color:#242220,stroke-width:2px
    classDef ok fill:#C8E6C9,stroke:#1B5E20,color:#242220,stroke-width:2px
    classDef warn fill:#FFE0B2,stroke:#E65100,color:#242220,stroke-width:2px
    classDef check fill:#E1BEE7,stroke:#6A1B9A,color:#242220,stroke-width:2px
    classDef output fill:#E8E9F4,stroke:#3B3A8C,color:#242220,stroke-width:2px
```

---

## $\color{red}{\text{ဥပမာ — STM32 100 Hz အတွက် တွက်ချက်ခြင်း}}$

### $\color{cyan}{\text{Step 1 — 460800 bps ရဲ့ Wire Time}}$

$$
T_b = \frac{10}{460800} = 21.701\,\mu\text{s}
$$

$$
T_{pc} = 32 \times 21.701\,\mu\text{s} = 0.694\,\text{ms}
$$

$$
T_{mcu} = 72 \times 21.701\,\mu\text{s} = 1.562\,\text{ms}
$$

$$
T_{seq} = 0.694 + 1.562 = 2.257\,\text{ms}
$$

230400 bps တွင် wire times နှစ်ဆဖြစ်သည် — $T_{pc}=1.389$ ms, $T_{mcu}=3.125$ ms, $T_{seq}=4.514$ ms။

### $\color{cyan}{\text{Step 2 — လိုအပ်သော အနိမ့်ဆုံး Baud}}$

100 Hz အတွက် $T_{cm}=10$ ms၊ $r=0.20$၊ $C_o=1$ ms ဖြစ်သဖြင့် —

$$
T_{wire,usable} = (1-0.20)(10) - 1 = 7.0\,\text{ms}
$$

$$
B_{min,seq} = \frac{104 \times 10 \times 1000}{7.0}
= 148{,}571.4\,\text{bps}
$$

Directional limits — $72 \times 10 \times 100 = 72{,}000$ bps နှင့် $32 \times 10 \times 100 = 32{,}000$ bps ဖြစ်သည်။ ထို့ကြောင့် $B_{min}=148{,}571.4$ bps ဖြစ်ပြီး standard baud စာရင်းထဲက အနိမ့်ဆုံးမှာ **230400 bps** ဖြစ်သည်။

### $\color{cyan}{\text{Step 3 — CM Rate နှင့် Coverage}}$

230400 bps တွင် —

$$
f_{cm,max} = \frac{0.80}{4.514 + 1.0} \times 1000
= \frac{800}{5.514} = 145.1\,\text{Hz}
$$

$100 \le 145.1$ ဖြစ်သဖြင့် —

$$
f_{cm} = 100\,\text{Hz},\qquad coverage = 100\%
$$

| တွက်ချက်မှု | 230400 (auto) | 460800 (configured) |
| --- | ---: | ---: |
| Cycle period $T_{cm}$ | 10.000 ms | 10.000 ms |
| $T_{seq}$ | 4.514 ms | 2.257 ms |
| $T_{seq}+C_o$ | 5.514 ms | 3.257 ms |
| Period usage | 55.1% | 32.57% |
| Remaining slack | 4.486 ms (44.9%) | 6.743 ms (67.43%) |
| MCU→PC one-way load | 31.2% (capacity 320 Hz) | 15.62% (capacity 640 Hz) |
| PC→MCU one-way load | 13.9% (capacity 720 Hz) | 6.94% (capacity 1,440 Hz) |
| Max CM rate | 204.1 Hz | 379.9 Hz |

### $\color{cyan}{\text{Step 4 — Baud အလိုက် နှိုင်းယှဉ်ချက်}}$

| Baud | `PC_DATA` | `MCU_DATA` | Sequential | Max CM rate | Rec CM rate | Coverage | အဖြေ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 115200 | 2.778 ms | 6.250 ms | 9.028 ms | 46.3 Hz | 33.33 Hz | 33.3% | +1 ms overhead = 10.028 ms > 10 ms — **budget over** |
| **230400** | 1.389 ms | 3.125 ms | 4.514 ms | 204.1 Hz | **100.00 Hz** | 100.0% | **lowest feasible standard baud** |
| **460800** | **0.694 ms** | **1.562 ms** | **2.257 ms** | **379.9 Hz** | **100.00 Hz** | **100.0%** | **current configured — margin ပိုများ** |
| 921600 | 0.347 ms | 0.781 ms | 1.128 ms | 535.8 Hz | 100.00 Hz | 100.0% | full coverage; 460800 လုံလောက် |

### $\color{cyan}{\text{Budget Coverage Map (460800, 100 Hz)}}$

```mermaid
flowchart LR
    subgraph PERIOD["CM Period 10.000 ms — 100 Hz"]
        WIRE["Protocol 2 wire<br/>2.257 ms · 22.6%"]:::wire
        COMP["Controller + ROS/DDS<br/>1.000 ms · 10.0%"]:::comp
        SLACK["Reserved / slack<br/>6.743 ms · 67.4%"]:::slack
    end

    subgraph LINK["UART 460800 8N1"]
        PC["PC_DATA 32 B<br/>0.694 ms"]:::pc
        MCU["MCU_DATA 72 B<br/>1.562 ms"]:::mcu
    end

    MCU --> PC
    WIRE --> PC
    WIRE --> MCU
    COMP --> OUT["100 Hz CM update<br/>100% coverage"]:::out
    SLACK --> OUT

    classDef wire fill:#FFD9C7,stroke:#FC532B,color:#242220,stroke-width:2px
    classDef comp fill:#C2C3FF,stroke:#2B2579,color:#2B2579,stroke-width:2px
    classDef slack fill:#DDF3D5,stroke:#2E7D32,color:#242220,stroke-width:2px
    classDef pc fill:#FEFEFE,stroke:#94A3B8,color:#242220,stroke-width:2px
    classDef mcu fill:#D6ECF7,stroke:#1565C0,color:#242220,stroke-width:2px
    classDef out fill:#C8E6C9,stroke:#1B5E20,color:#242220,stroke-width:2px
    style PERIOD fill:#F6F8FC,stroke:#94A3B8,stroke-width:1px
    style LINK fill:#FFF7ED,stroke:#FDBA74,stroke-width:1px
```

---

## $\color{red}{\text{Script အသုံးပြုနည်း}}$

```bash
cd /home/mr_robot/Desktop/control_designs

# Default: 100 Hz, overhead 1 ms, reserve 20%, choose lowest standard baud
python3 scripts/mcu_to_cm_freq.py

# သတ်မှတ် baud တစ်ခုကို စစ်ဆေးရန်
python3 scripts/mcu_to_cm_freq.py --baud 460800
python3 scripts/mcu_to_cm_freq.py --baud 230400
python3 scripts/mcu_to_cm_freq.py --baud 115200

# အခြား firmware frequency / overhead / reserve
python3 scripts/mcu_to_cm_freq.py --mcu-hz 100 --overhead-ms 0.5 --reserve 0.2

# Current configured design ကို တိုက်ရိုက်စစ်ရန်
python3 scripts/mcu_to_cm_freq.py --mcu-hz 100 --cm-hz 100 --baud 460800
python3 scripts/mcu_to_cm_freq.py --mcu-hz 100 --cm-hz 100 --baud 230400

# JSON output
python3 scripts/mcu_to_cm_freq.py --json
```

| Option | Default | အဓိပ္ပာယ် |
| --- | --- | --- |
| `--mcu-hz` | `100` | STM32 firmware/streaming frequency |
| `--baud` | auto | စစ်ဆေးလိုသော baud rate; မပေးလျှင် lowest feasible standard baud |
| `--cm-hz` | auto | CM update rate ကို ကိုယ်တိုင်ရွေးပြီး feasibility စစ်ရန် (ဥပမာ `--cm-hz 100`) |
| `--tx-hz` | = `--mcu-hz` | STM32 Protocol 2 telemetry TX frequency; `--mcu-hz` ထက်နည်းထားလျှင် TX decimation model ဖြစ်သည် |
| `--overhead-ms` | `1.0` | controller update + ROS/DDS overhead / cycle |
| `--reserve` | `0.20` | jitter အတွက် period ၏ ချန်ထားမည့် ratio |
| `--json` | off | machine-readable JSON output |

Script က output ထဲမှာ — timing table၊ လိုအပ်သော minimum baud၊ ရွေးထားသော design၊ coverage၊ budget usage၊ slack၊ timeout suggestion၊ child controller/topic frequency recommendations နှင့် warnings များကို ပြပါတယ်။ Child recommendation များသည် CM rate ထက် မကျော်အောင် cap လုပ်ထားသည် — `joint_state_broadcaster` 50 Hz၊ `diffbot_base_controller.publish_rate` 50 Hz၊ `cmd_vel` 50 Hz၊ `gpio_controller` IO 1 Hz / power 1 Hz / safety 10 Hz / IMU 100 Hz နှင့် data `timeout_ms` 3–5 ms / handshake `ROM_ACK` 1000 ms ဖြစ်သည်။ `--overhead-ms` သည် **assumption** ဖြစ်သဖြင့် target PC ပေါ်တွင် တကယ့် controller/DDS overhead ကို တိုင်းတာပြီး ပြန်ထည့်သင့်ပါတယ်။

---

## $\color{red}{\text{Design ရလဒ်ကို Config ထဲ ဘယ်လိုထည့်မလဲ}}$

Current 100 Hz / 460800 design ကို အတည်ပြုပြီးသားဖြစ်ပြီး configuration များမှာ —

| File / Component | Current setting | မှတ်ချက် |
| --- | --- | --- |
| STM32 firmware Version 4 | TIM9 scheduler 100 Hz; telemetry 100 Hz; PC timeout 2 s = 200 ticks | Firmware 100 Hz; UART2 motor chain ~50–70 Hz |
| `stm32f4_system_interface_gpio/stm32_comms.hpp` | `convert_baud_rate()` တွင် 460800/921600 mapping ပါသည်; data/handshake timeout ခွဲထားသည် | `timeout_ms` = 3 ms, `handshake_timeout_ms` = 1000 ms |
| `diffbot_controllers.yaml` | `controller_manager.update_rate: 100` | Firmware telemetry 100 Hz နှင့် 1:1 coverage |
| `diffbot_controllers.yaml` | `joint_state_broadcaster` → `use_local_topics: true`; launch throttle 50 Hz | `/joint_states` 50 Hz |
| `diffbot_controllers.yaml` | `diffbot_base_controller.publish_rate: 50.0`, `cmd_vel_timeout: 0.5` | `/odom` & `/tf` 50 Hz |
| `diffbot_controllers.yaml` | `gpio_controller`: `io_status_publish_rate_hz: 1.0`, `power_status_publish_rate_hz: 1.0`, `safety_status_publish_rate_hz: 10.0`, `imu_status_publish_rate_hz: 100.0` | 10 + 3 + 5 + 2 topics; total 263 msg/s; ≤ CM rate |
| `diffbot.ros2_control.xacro` | `baud_rate: 460800`, `timeout_ms: 3`, `handshake_timeout_ms: 1000` | Unused `loop_rate`/`pid_*` params ဖယ်ထားသည် |
| `stm32_comms.hpp` read logic | `rx_buffer_` max 4 frames (288 B) | 100 Hz တွင် 4 frames = 40 ms stale data အထိ; latest-frame-only logic လိုအပ်နိုင်သည် |

### $\color{cyan}{\text{USB CDC ဖြစ်လျှင် သတိထားရန်}}$

`/dev/ROBOTCOM` ကဲ့သို့ native USB CDC device ဖြစ်လျှင် host ဘက်က baud သည် virtual line coding သာဖြစ်နိုင်ပြီး အမှန်တကယ် throughput/latency ကို USB polling နှင့် firmware response time က ဆုံးဖြတ်မည်ဖြစ်သည်။ ထိုအခြေအနေတွင် script ရဲ့ UART 8N1 model ကို ခန့်မှန်းချက်အဖြစ်သာ သုံးပြီး USB latency ကို လက်တွေ့တိုင်းတာစစ်ဆေးရမည်။

---

## $\color{red}{\text{Q \& A}}$

### $\color{cyan}{\text{Q1. 230400 baud နှင့် 460800 baud ဘာကွာသလဲ?}}$

**ဖြေ —** 100 Hz / 1 ms overhead / 20% reserve budget အောက်မှာ နှစ်ခုလုံး **FULL_COVERAGE 100%** ဖြစ်သည်။

- **230400 bps** — auto mode က ရွေးသော lowest feasible standard baud။ $T_{seq}=4.514$ ms, budget usage 55.1%, slack 4.486 ms။
- **460800 bps** — current config က margin အတွက် ရွေးထားသော baud။ $T_{seq}=2.257$ ms, budget usage 32.57%, slack 6.743 ms။ USB/OS jitter နှင့် future headroom ပိုရှိသည်။
- 115200 bps — $T_{seq}=9.028$ ms ဖြစ်ပြီး overhead 1 ms ထည့်လျှင် 10.028 ms > 10 ms ဖြစ်သဖြင့် budget မဆံ့ပါ။

### $\color{cyan}{\text{Q2. 100 Hz CM နှင့် firmware 100 Hz ကို 1:1 ထားရတဲ့ အကြောင်းရင်း}}$

**ဖြေ —** Firmware Version 4 ရဲ့ TIM9 scheduler နှင့် telemetry က 100 Hz ဖြစ်သဖြင့် CM ကို 100 Hz ထားခြင်းဖြင့် —

- `read()` တစ်ကြိမ်လျှင် `MCU_DATA` တစ်ခုကို 1:1 ဖတ်သည် (100% coverage)။
- GPIO IMU status 100 Hz ကို CM rate ဖြင့် တိုက်ရိုက် ပေးနိုင်သည်။
- Frame backlog/stale data မဖြစ်စေရန် သေချာစေသည်။

Reproduce —

```bash
python3 scripts/mcu_to_cm_freq.py --mcu-hz 100 --cm-hz 100 --baud 460800
python3 scripts/mcu_to_cm_freq.py --mcu-hz 100 --cm-hz 100 --baud 230400
```

---

## $\color{red}{\text{Model ၏ အကန့်အသတ်များ}}$

1. **Sequential conservative model** — `T_seq = T_pc + T_mcu` ကို သုံးထားသဖြင့် full-duplex UART ၏ direction တစ်ခုချင်းစီ capacity ထက် တင်းကျပ်သည်။
2. **Overhead သည် assumption** — $C_o=1$ ms သည် တိုင်းတာထားသော တန်ဖိုးမဟုတ်ပါ။ Target PC ပေါ်တွင် controller update/DDS overhead ကို တိုင်းတာပြီး `--overhead-ms` ဖြင့် ပြန်ထည့်ပါ။
3. **Timeout သည် per-byte timeout** — `read_values()` သည် byte တစ်ခုချင်းစီအတွက် timeout ကို ပြန်စတွက်သဖြင့် partial byte များ ရနေလျှင် စုစုပေါင်း frame ဖတ်ချိန် timeout ထက် ကျော်နိုင်သည်။
4. **CPU/DDS load** — script သည် serial timing ကိုသာ တွက်သည်။ GPIO decimation load (10×1 + 3×1 + 5×10 + 2×100 = 263 msg/s) နှင့် TUI/RViz load များကို သီးခြားတိုင်းတာရမည်။
5. **Firmware source** — firmware Version 4 documentation ပေါ် အခြေခံထားပြီး UART2 motor chain (~50–70 Hz), IWDG (200 ms health-gated) နှင့် CAN 500 kbps တို့ကို သီးခြားစစ်ဆေးရမည်။

References:

- [ROS 2 Control Frequency နှင့် Time Extraction](../../readme/03_ros2_control.md)
- [Control Loop Design — အခြေခံ အကျဉ်းချုပ်](../../readme/01_bw_frequency_to_sampling_frequency.md)
- [Communication Frequency နှင့် UART/Protocol 2](../../readme/02_with_communication_frequency.md)
- [STM32 Firmware Package README](../../readme/cpp_sample/stm32f4_system_interface_gpio/README.md)
- [Frequency Design Script](../mcu_to_cm_freq.py)
