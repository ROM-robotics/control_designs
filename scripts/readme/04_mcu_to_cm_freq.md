# $\color{#00c853}{\text{STM32 → Controller Manager Frequency Design — Protocol 2 Coverage Algorithm}}$

ဒီစာတမ်းက STM32 firmware frequency (ဥပမာ **200 Hz**) ကို အခြေခံပြီး ROS 2 `controller_manager` ရဲ့ `update_rate` ကို ဘယ်လောက်ထားသင့်သလဲ၊ Protocol 2 packet များကို **coverage 100%** ဖြစ်အောင် baud rate နှင့် timing ကို ဘယ်လိုတွက်ချက်မလဲ ဆိုတာကို algorithm အနေနဲ့ ဖော်ပြထားပါတယ်။

- Algorithm script — [`scripts/mcu_to_cm_freq.py`](../mcu_to_cm_freq.py)
- ဆက်စပ်စာတမ်း — [`readme/03_ros2_control.md`](../../readme/03_ros2_control.md) (Q1/Q2)

---

## $\color{red}{\text{အဓိကရလဒ် (200 Hz အတွက်)}}$

Script ရဲ့ default assumption များဖြစ်သည့် controller/ROS overhead **1.0 ms/cycle** နှင့် jitter အတွက် period ၏ **20%** ကို ချန်ထားသည့် အခြေအနေတွင် —

| အချက် | တန်ဖိုး |
| --- | --- |
| STM32 firmware frequency | **200 Hz** ($T_s = 5\,\text{ms}$) |
| Protocol 2 `PC_DATA` / `MCU_DATA` | **32 B / 72 B** |
| လိုအပ်သော အနိမ့်ဆုံး baud (budget အရ) | **346,666.7 bps** |
| ရွေးချယ်ရမည့် standard baud | **460800 bps** |
| `controller_manager.update_rate` | **200 Hz** — 1:1 coverage (100%) |
| Sequential wire time (MCU + PC) | **2.257 ms** |
| overhead ပါ total budget | **3.257 ms** (period ၏ 65.1%) |
| ကျန်ရှိသော slack | **1.743 ms** (34.9%) |
| လက်ရှိ 115200 baud | **မဖြစ်နိုင်ပါ** — `MCU_DATA` 6.25 ms > 5 ms |
| 230400 baud | 200 Hz အတွက် **မလုံလောက်ပါ** — auto fallback CM = 66.67 Hz (coverage 33.3%) |

> **အရေးကြီး —** `stm32_comms.hpp` ရဲ့ `convert_baud_rate()` တွင် 460800 နှင့် 921600 mapping များ ပါပြီး xacro က `baud_rate: 460800` ကို အသုံးပြုထားသည်။

---

## $\color{red}{\text{Variable နှင့် Constant များ}}$

| Symbol | အဓိပ္ပာယ် | Default / တန်ဖိုး |
| --- | --- | --- |
| $f_{mcu}$ | STM32 firmware/streaming frequency | 200 Hz |
| $T_{mcu} = 1/f_{mcu}$ | MCU frame period | 5 ms |
| $f_{cm}$ | `controller_manager` update rate | တွက်ချက်မည့်တန်ဖိုး |
| $T_{cm} = 1/f_{cm}$ | CM cycle period | 5 ms (200 Hz တွင်) |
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

ဒီ algorithm မှာ **Protocol 2 coverage** ဆိုတာက —

> MCU က $f_{mcu}$ နှုန်းနဲ့ ပို့သော frame တစ်ခုစီကို ROS 2 `controller_manager` ရဲ့ cycle တစ်ခုစီက **တစ်ကြိမ်စီ ဖတ်ပြီး update/write လုပ်နိုင်ခြင်း** ဖြစ်သည်။

- **100% coverage** — $f_{cm} = f_{mcu}$ ဖြစ်ပြီး MCU frame တစ်ခုလျှင် CM cycle တစ်ခု ရှိသည်။ Frame ကျန်ခြင်း၊ ထပ်ဖတ်ခြင်း မရှိပါ။
- **Partial coverage** — $f_{cm} < f_{mcu}$ ဖြစ်ပြီး CM က MCU frame များထဲမှ တစ်စိတ်တစ်ပိုင်းကိုသာ ဖတ်သည်။ ဥပမာ coverage 50% ဆိုလျှင် frame ၂ ခုလျှင် ၁ ခုသာ ဖတ်သည်။
- CM ကို MCU ထက်မြန်အောင် မတင်သင့်ပါ — frame အသစ် မရောက်သေးမီ frame ဟောင်းကို ထပ်ဖတ်ခြင်း သို့မဟုတ် `read()` မှာ block ဖြစ်ခြင်း ဖြစ်နိုင်သည်။
- Frame များ buffer ထဲ စုပုံခြင်း (backlog) မဖြစ်အောင် $f_{cm} \le f_{mcu}$ ထားပြီး 1:1 coverage ကို ရည်မှန်းပါသည်။

---

## $\color{red}{\text{Algorithm (အဆင့်လိုက်)}}$

### $\color{cyan}{\text{Step 1 — Input များလက်ခံခြင်း}}$

လိုအပ်သော input များ — $f_{mcu}$, candidate baud များ, $C_o$, $r$, Protocol 2 packet size များ။ Default များမှာ $f_{mcu}=200$ Hz, $C_o=1.0$ ms, $r=0.20$, standard baud များ = 115200, 230400, 460800, 921600 ဖြစ်သည်။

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

(အချိန်အားလုံးကို second ဖြင့် ထည့်တွက်သည်။ ms ဖြင့်ဆိုလျှင် $1000[(1-r)-f_{mcu}T_{mcu,ms}/1000]/(T_{pc,ms}+C_{o,ms})$ ဖြစ်သည်။)

1:1 coverage ($f_{cm}=f_{mcu}$) အတွက်သာ ဒီပုံသေနည်းသည် —

$$
f_{cm,max} = \frac{1-r}{T_{seq}+C_o}
$$

သို့ ပြန်လည်ရောက်သွားသည်။ CM ကို MCU ထက်နှေးအောင် ($f_{cm}<f_{mcu}$) လုပ်လျှင် MCU frame ၂ ခု သို့မဟုတ် ထိုထက်ပို၍ CM cycle တစ်ခုထဲ ဝင်လာမည်ဖြစ်သဖြင့် **wire time ကို frame အားလုံးအတွက် တွက်ရမည်**။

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

ဖြစ်ပြီး handshake အတွက် timeout ကို သီးခြားထားသင့်သည်။ ဥပမာ 200 Hz တွင် data `timeout_ms = 3–5 ms` နှင့် handshake `ROM_ACK` timeout = **1000 ms** ဖြစ်သည်။ `timeout_ms = 1000` ကို data read တွင် မသုံးရပါ (CM cycle 200 ခုနှင့် ညီသည်)။

Final check များ — coverage 100% ဖြစ်ရမည်၊ `MCU_DATA` သည် period တစ်ခုထဲ ဆံ့ရမည်၊ C++ က baud ကို support လုပ်ရမည်၊ firmware control loop/TIM9/timeout ticks များလည်း တူညီရမည်။

### $\color{cyan}{\text{Algorithm Flow (Color Mermaid)}}$

```mermaid
flowchart TD
    A["Input<br/>f_mcu, baud list, C_o, r"]:::input
    B["Wire timing<br/>T_b = 10/B<br/>T_pc = 32T_b, T_mcu = 72T_b"]:::calc
    C["Compute budget minimum baud<br/>B_min_seq and directional limits"]:::calc
    D{"Any standard baud<br/>B >= B_min?"}:::decision
    E["Choose lowest feasible baud<br/>Example: 460800 bps"]:::select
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

## $\color{red}{\text{ဥပမာ — STM32 200 Hz အတွက် တွက်ချက်ခြင်း}}$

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

### $\color{cyan}{\text{Step 2 — လိုအပ်သော အနိမ့်ဆုံး Baud}}$

200 Hz အတွက် $T_{cm}=5$ ms၊ $r=0.20$၊ $C_o=1$ ms ဖြစ်သဖြင့် —

$$
T_{wire,usable} = (1-0.20)(5) - 1 = 3.0\,\text{ms}
$$

$$
B_{min,seq} = \frac{104 \times 10 \times 1000}{3.0}
= 346,666.7\,\text{bps}
$$

Directional limits —  $72 \times 10 \times 200 = 144,000$ bps နှင့် $32 \times 10 \times 200 = 64,000$ bps ဖြစ်သည်။ ထို့ကြောင့် $B_{min}=346,666.7$ bps ဖြစ်ပြီး standard baud စာရင်းထဲက နောက်တန်ဖိုးမှာ **460800 bps** ဖြစ်သည်။

### $\color{cyan}{\text{Step 3 — CM Rate နှင့် Coverage}}$

$$
f_{cm,max} = \frac{0.80}{2.257 + 1.0} \times 1000
= \frac{800}{3.257} = 245.6\,\text{Hz}
$$

$200 \le 245.6$ ဖြစ်သဖြင့် —

$$
f_{cm} = 200\,\text{Hz},\qquad coverage = 100\%
$$

| တွက်ချက်မှု | တန်ဖိုး |
| --- | --- |
| Cycle period $T_{cm}$ | 5.000 ms |
| $T_{seq}+C_o$ | 3.257 ms |
| Period usage | 65.1% |
| Remaining slack | 1.743 ms (34.9%) |
| MCU→PC one-way load | 31.2% (capacity 640 Hz) |
| PC→MCU one-way load | 13.9% (capacity 1,440 Hz) |

### $\color{cyan}{\text{Step 4 — Baud အလိုက် နှိုင်းယှဉ်ချက်}}$

| Baud | `PC_DATA` | `MCU_DATA` | Sequential | Max CM rate | Rec CM rate | Coverage | အဖြေ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 115200 | 2.778 ms | 6.250 ms | 9.028 ms | 0.0 Hz | 0.00 Hz | 0.0% | `MCU_DATA` 6.25 ms > 5 ms — **မဖြစ်နိုင်ပါ** |
| 230400 | 1.389 ms | 3.125 ms | 4.514 ms | 73.3 Hz | 66.67 Hz | 33.3% | 200 Hz မရနိုင်ပါ — partial coverage |
| **460800** | **0.694 ms** | **1.562 ms** | **2.257 ms** | **287.7 Hz** | **200.00 Hz** | **100.0%** | **အကြံပြု — full coverage** |
| 921600 | 0.347 ms | 0.781 ms | 1.128 ms | 477.8 Hz | 200.00 Hz | 100.0% | ပိုလုံခြုံသော်လည်း 460800 လုံလောက်သည် |

### $\color{cyan}{\text{Budget Coverage Map (Color Mermaid)}}$

```mermaid
flowchart LR
    subgraph PERIOD["CM Period 5.000 ms — 200 Hz"]
        WIRE["Protocol 2 wire<br/>2.257 ms · 45.1%"]:::wire
        COMP["Controller + ROS/DDS<br/>1.000 ms · 20.0%"]:::comp
        SLACK["Reserved / slack<br/>1.743 ms · 34.9%"]:::slack
    end

    subgraph LINK["UART 460800 8N1"]
        PC["PC_DATA 32 B<br/>0.694 ms"]:::pc
        MCU["MCU_DATA 72 B<br/>1.562 ms"]:::mcu
    end

    MCU --> PC
    WIRE --> PC
    WIRE --> MCU
    COMP --> OUT["200 Hz CM update<br/>100% coverage"]:::out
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

# Default: 200 Hz, overhead 1 ms, reserve 20%, choose lowest standard baud
python3 scripts/mcu_to_cm_freq.py

# သတ်မှတ် baud တစ်ခုကို စစ်ဆေးရန်
python3 scripts/mcu_to_cm_freq.py --baud 230400
python3 scripts/mcu_to_cm_freq.py --baud 115200

# အခြား firmware frequency / overhead / reserve
python3 scripts/mcu_to_cm_freq.py --mcu-hz 100 --overhead-ms 0.5 --reserve 0.2

# CM 100 Hz (MCU ၏ တစ်ဝက်) ကို တိုက်ရိုက်စစ်ဆေးရန်
python3 scripts/mcu_to_cm_freq.py --mcu-hz 200 --cm-hz 100
python3 scripts/mcu_to_cm_freq.py --mcu-hz 200 --cm-hz 100 --baud 230400

# STM32 control loop 200 Hz ထားပြီး Protocol 2 TX ကို 100 Hz သာ ပို့သည့် model
python3 scripts/mcu_to_cm_freq.py --mcu-hz 200 --tx-hz 100 --cm-hz 100 --baud 115200
python3 scripts/mcu_to_cm_freq.py --mcu-hz 200 --tx-hz 100 --cm-hz 100 --baud 230400

# JSON output
python3 scripts/mcu_to_cm_freq.py --json
```

| Option | Default | အဓိပ္ပာယ် |
| --- | --- | --- |
| `--mcu-hz` | `200` | STM32 firmware/streaming frequency |
| `--baud` | auto | စစ်ဆေးလိုသော baud rate; မပေးလျှင် lowest feasible standard baud |
| `--cm-hz` | auto | CM update rate ကို ကိုယ်တိုင်ရွေးပြီး feasibility စစ်ရန် (ဥပမာ `--cm-hz 100`) |
| `--tx-hz` | = `--mcu-hz` | STM32 Protocol 2 telemetry TX frequency; `--mcu-hz` ထက်နည်းထားလျှင် firmware က frame တစ်ချို့ကို မပို့ဘဲ decimate/request-response လုပ်သည့် model ဖြစ်သည် |
| `--overhead-ms` | `1.0` | controller update + ROS/DDS overhead / cycle |
| `--reserve` | `0.20` | jitter အတွက် period ၏ ချန်ထားမည့် ratio |
| `--json` | off | machine-readable JSON output |

Script က output ထဲမှာ — timing table၊ လိုအပ်သော minimum baud၊ ရွေးထားသော design၊ coverage၊ budget usage၊ slack၊ timeout suggestion၊ child controller/topic frequency recommendations နှင့် warnings များကို ပြပါတယ်။ Child recommendation များသည် CM rate ထက် မကျော်အောင် cap လုပ်ထားသည် — `joint_state_broadcaster` 50 Hz၊ `diffbot_base_controller.publish_rate` 50 Hz၊ `cmd_vel` 50 Hz၊ `gpio_controller` slow 1 Hz / safety 10 Hz / yaw 100 Hz နှင့် data `timeout_ms` 3–5 ms / handshake `ROM_ACK` 1000 ms ဖြစ်သည်။ `--overhead-ms` သည် **assumption** ဖြစ်သဖြင့် target PC ပေါ်တွင် တကယ့် controller/DDS overhead ကို တိုင်းတာပြီး ပြန်ထည့်သင့်ပါတယ်။

---

## $\color{red}{\text{Design ရလဒ်ကို Config ထဲ ဘယ်လိုထည့်မလဲ}}$

200 Hz/460800 design ကို လက်ခံပြီး firmware/link ကို အမှန်တကယ်ပြောင်းပြီးမှသာ —

| File / Component | ပြောင်းရမည့်အချက် | မှတ်ချက် |
| --- | --- | --- |
| STM32 firmware | control loop/PID, TIM9 transmit → 200 Hz; 2 s timeout ticks = 400 | `main.c` package ထဲမရှိသဖြင့် firmware engineer နှင့် လုပ်ရမည် |
| `stm32f4_system_interface_gpio/stm32_comms.hpp` | `convert_baud_rate()` ထဲ 460800/921600 mapping ပါပြီ; data/handshake timeout ခွဲထားပြီး | `timeout_ms` = 3 ms, `handshake_timeout_ms` = 1000 ms |
| `diffbot_controllers.yaml` | `controller_manager.update_rate: 200` | Firmware/link အသင့်ဖြစ်ပြီးမှသာ |
| `diffbot_controllers.yaml` | `joint_state_broadcaster` → `use_local_topics: true`; launch throttle 50 Hz | `/joint_states` 50 Hz |
| `diffbot_controllers.yaml` | `diffbot_base_controller.publish_rate: 50.0`, `cmd_vel_timeout: 0.5` | `/cmd_vel` 50 Hz (publisher side) |
| `diffbot_controllers.yaml` | `gpio_controller`: slow 1 Hz, safety 10 Hz, yaw 100 Hz | 13 + 5 + 2 topics; ≤ CM rate |
| `diffbot.ros2_control.xacro` | `baud_rate: 460800`, `timeout_ms: 3`, `handshake_timeout_ms: 1000` | Unused params ဖယ်ထားသည် |
| `stm32_comms.hpp` read logic | Stale frame မဖတ်ရအောင် latest frame ကိုသာ ယူပါ | `rx_buffer_` = 4 frames = 20 ms at 200 Hz |

### $\color{cyan}{\text{USB CDC ဖြစ်လျှင် သတိထားရန်}}$

`/dev/ROMVCP` ကဲ့သို့ native USB CDC device ဖြစ်လျှင် host ဘက်က baud သည် virtual line coding သာဖြစ်နိုင်ပြီး အမှန်တကယ် throughput/latency ကို USB polling နှင့် firmware response time က ဆုံးဖြတ်မည်ဖြစ်သည်။ ထိုအခြေအနေတွင် script ရဲ့ UART 8N1 model ကို ခန့်မှန်းချက်အဖြစ်သာ သုံးပြီး USB latency ကို လက်တွေ့တိုင်းတာစစ်ဆေးရမည်။

---

## $\color{red}{\text{Q3. MCU frequency ၏ တစ်ဝက်ကို ယူရင်ရော — MCU 200 Hz, CM 100 Hz ဆိုရင်ရော?}}$

**အဖြေ —** MCU 200 Hz ကို ဆက်ထားပြီး `controller_manager.update_rate` ကို **100 Hz** ($T_{cm}=10\,\text{ms}$) ပြောင်းလျှင် —

- CM cycle တစ်ခုအတွင်း MCU frame **၂ ခု** ဝင်လာမည်။ `read()` တစ်ခုက frame တစ်ခုကိုသာ ယူသဖြင့် **Protocol 2 frame coverage = 50%** ဖြစ်သည်။
- ROS state/command update rate က **100 Hz** ဖြစ်သွားမည်။ သို့သော် STM32 firmware ရဲ့ motor control loop/PID ကို 200 Hz မှာ ဆက်ထားလျှင် **MCU inner loop သည် 200 Hz အတိုင်း ဆက်လုပ်နေမည်** — လျှော့သွားသည်မှာ ROS outer/motion/diff-drive/odometry update rate သာဖြစ်သည်။
- **100% Protocol 2 coverage မရတော့ပါ**။ Frame အားလုံးကို ဖတ်လိုလျှင် CM 200 Hz နှင့် 460800 bps ကို ပြန်ထားရမည်။

### $\color{cyan}{\text{100 Hz CM အတွက် Wire Time တွက်ချက်ခြင်း}}$

CM period $T_{cm}=10$ ms အတွင်း MCU frame ၂ ခု ($2\times72=144$ B) နှင့် PC command တစ်ခု (32 B) ပို့မည်ဖြစ်သဖြင့် —

$$
N_{cycle} = \frac{f_{mcu}}{f_{cm}}N_{mcu} + N_{pc}
= 2(72) + 32 = 176\,\text{bytes}
$$

$$
T_{wire,cycle} = \frac{176 \times 10}{B} \times 1000\,\text{ms}
$$

| Baud | 2×`MCU_DATA` | `PC_DATA` | Wire total | + overhead 1 ms | Period usage | 20% reserve budget (≤8 ms) | အဖြေ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 115200 | 12.500 ms | 2.778 ms | **15.278 ms** | 16.278 ms | **162.8%** | 8.000 ms | **မဖြစ်နိုင်ပါ** — MCU stream တစ်ခုတည်းက period ထက်ကြာသည် |
| 230400 | 6.250 ms | 1.389 ms | 7.639 ms | **8.639 ms** | **86.4%** | 8.000 ms | **OVER_BUDGET** — 0.639 ms ကျော်သည်; directional capacity ကတော့ ဆံ့သော်လည်း conservative budget မဆံ့ပါ |
| **460800** | **3.125 ms** | **0.694 ms** | **3.819 ms** | **4.819 ms** | **48.2%** | 8.000 ms | **အကြံပြု — ဆံ့သည်** (slack 5.181 ms) |
| 921600 | 1.562 ms | 0.347 ms | 1.910 ms | 2.910 ms | 29.1% | 8.000 ms | ဆံ့သည်၊ ပိုလုံခြုံသည် |

100 Hz CM နှင့် MCU 200 Hz အတွက် budget အရ လိုအပ်သော အနိမ့်ဆုံး baud —

$$
B_{min} = \frac{176 \times 10 \times 1000}{(1-0.20)(10) - 1}
= \frac{1{,}760{,}000}{7}
= 251{,}428.6\,\text{bps}
$$

ထို့ကြောင့် standard baud စာရင်းထဲမှ **460800 bps** ကို ရွေးရမည်။ **230400 bps သည် directional one-way capacity အရတော့ ဆံ့သော်လည်း** (MCU→PC load 62.5%, PC→MCU load 13.9%) sequential + 1 ms overhead + 20% reserve အောက်မှာ 0.639 ms ကျော်လွန်နေသဖြင့် default design အရ မလုံလောက်ပါ။ Reserve မထားဘဲ 1 ms overhead ကိုသာ ထည့်လျှင် 8.639 ms < 10 ms ဖြစ်သဖြင့် borderline အနေဖြင့် လုပ်နိုင်သော်လည်း jitter margin နည်းသဖြင့် အကြံမပြုပါ။

### $\color{cyan}{\text{CM 100 Hz ၏ ကောင်းကျိုး / ဆိုးကျိုး}}$

| အချက် | CM 200 Hz (MCU 200 Hz) | CM 100 Hz (MCU 200 Hz) |
| --- | --- | --- |
| Protocol 2 frame coverage | **100%** | **50%** — frame ၂ ခုလျှင် ၁ ခုသာ ဖတ်သည် |
| ROS update rate | 200 Hz ($T=5$ ms) | 100 Hz ($T=10$ ms) |
| MCU inner motor loop | 200 Hz | 200 Hz (မပြောင်းလဲ) |
| လိုအပ်သော baud (default budget) | 460800 | 460800 |
| GPIO status (configured decimation) | 263 msg/s (13×1 + 5×10 + 2×100) | 263 msg/s (yaw 100 Hz ≤ CM 100 Hz) |
| `cmd_vel_timeout = 0.5 s` | cycle 100 ခု | cycle 50 ခု (wall-clock 0.5 s အတူတူ) |
| Guideline control bandwidth ($f_s/10 \sim f_s/20$) | 10–20 Hz | 5–10 Hz |
| Robot motion layer အတွက် | ပိုမြန်၊ load ပို | Mobile robot outer motion/odometry အတွက် လုံလောက်နိုင်သည် |
| Latency / freshness | frame တစ်ခုစီ | frame အဟောင်း 1 ခု ကျန်နိုင်သဖြင့် latency ပိုများ |

**သတိထားရမည့် အချက် —** CM 100 Hz နှင့် MCU 200 Hz ကို သုံးလျှင် `read()` တစ်ကြိမ်လျှင် frame တစ်ခုသာ ယူသော လက်ရှိ `read_values()` က frame ကျန်များကို OS serial buffer / `rx_buffer_` ထဲ စုပုံစေမည်။ ထို့ကြောင့် **latest complete frame ကိုသာ ယူပြီး အဟောင်း frame များကို drop/flush လုပ်သော logic** ကို မဖြစ်မနေ ထည့်ရမည်။ မထည့်လျှင် stale state ဖတ်ခြင်း၊ buffer overflow နှင့် latency ကြီးထွားခြင်း ဖြစ်နိုင်သည်။

**ဘယ်အခြေအနေမှာ ရွေးမလဲ —**

- **100% frame coverage လိုလျှင်** — CM 200 Hz + 460800 bps (MCU 200 Hz နှင့် 1:1) ကို ရွေးပါ။
- **MCU 200 Hz ကို ဆက်ထားပြီး ROS/DDS load ကို လျှော့လိုလျှင်** — CM 100 Hz + 460800 bps ကို ရွေးနိုင်သည်။ သို့သော် coverage 50% ဖြစ်ကြောင်း လက်ခံပြီး latest-frame logic ထည့်ရမည်။ Mobile robot ၏ outer motion/odometry အတွက် 100 Hz သည် များသောအားဖြင့် လုံလောက်ပြီး MCU ရဲ့ inner motor loop က 200 Hz ဆက်ရှိနေမည်။
- **115200 bps ကို မပြောင်းဘဲ** — MCU 200 Hz stream ကို ထိန်းထားသရွေ့ CM ကို 100 Hz လျှော့ရုံဖြင့် မရပါ။ Link က 200 Hz frame အားလုံးကို သယ်နိုင်ရမည်ဖြစ်သဖြင့် baud မြှင့်ရမည်။
- **Firmware ကို 100 Hz သို့ လျှော့မည်ဆိုလျှင်** — CM 100 Hz နှင့် 1:1 coverage ရနိုင်သော်လည်း default budget အရ 230400 bps လိုအပ်မည်။ သို့သော် ထိုအခါ MCU control/PID ကလည်း 100 Hz ဖြစ်သွားမည်ဖြစ်သဖြင့် 200 Hz inner loop မရတော့ပါ။

Reproduce လုပ်ရန် —

```bash
python3 scripts/mcu_to_cm_freq.py --mcu-hz 200 --cm-hz 100
python3 scripts/mcu_to_cm_freq.py --mcu-hz 200 --cm-hz 100 --baud 230400
```

---

## $\color{red}{\text{Q4. 115200 baud + CM 100 Hz မှာ message ၂ ခုထဲက ၁ ခု drop ဖြစ်တာပဲဆိုတော့ အဆင်မပြေဘူးလား?}}$

**အဖြေ —** **Receiver (ROS) ဘက်က drop လုပ်ခြင်းက UART wire ပေါ်က bandwidth ကို မသက်သာစေပါ။** Frame ကို CM က မဖတ်ဘဲ drop လုပ်လျှင်တောင် STM32 က ထို frame ကို 115200 baud wire ပေါ်မှာ အရင်ပို့ပြီးသားဖြစ်သည်။ ထို့ကြောင့် မေးခွန်းကို အပိုင်း ၂ ပိုင်းခွဲရမည် —

### $\color{cyan}{\text{1. Firmware က 200 Hz stream ဆက်ပို့နေလျှင် — 115200 မဖြစ်နိုင်ပါ}}$

| အချက် | တန်ဖိုး |
| --- | --- |
| 115200 8N1 capacity | $115200 / 10 = 11{,}520\,\text{bytes/s}$ |
| `MCU_DATA` 1 frame | 72 bytes = **6.250 ms** → max **160 frames/s** |
| 200 Hz stream လိုအပ်ချက် | $200 \times 72 = 14{,}400\,\text{bytes/s}$ = **125% of line capacity** |
| 100 Hz ဖြင့်ဖတ်လျှင် receiver လိုအပ်ချက် | $100 \times 72 = 7{,}200\,\text{bytes/s}$ = 62.5% (ဒါပေမယ့် firmware က 200 Hz ပို့နေတုန်း) |

STM32 က 5 ms တစ်ခါ `MCU_DATA` (6.25 ms) ပို့ရန် ကြိုးစားနေမည်ဖြစ်သဖြင့် transmit က period ထက်ကြာသည်။ ထို့ကြောင့် UART TX/DMA overrun၊ frame ပျက်ခြင်း၊ buffer ပြည့်ခြင်း ဖြစ်နိုင်ပြီး CM ကို 200 Hz၊ 100 Hz၊ 50 Hz ဘယ်လောက်ထားထား **wire က 200 Hz stream ကို မသယ်နိုင်ပါ**။ Drop လုပ်သည့်နေရာက receiver ဖြစ်နေရမည့်အစား transmitter (firmware) ဘက်မှာ ဖြစ်ရမည်။

### $\color{cyan}{\text{2. Firmware က Protocol 2 TX ကို 100 Hz သာ ပို့လျှင် — 115200 နိုင်/မနိုင်?}}$

STM32 ရဲ့ control/PID loop ကို 200 Hz ဆက်ထားပြီး Protocol 2 telemetry ကို frame ၂ ခုလျှင် ၁ ခု (100 Hz) သာ ပို့သည့် model ကို `--tx-hz 100` ဖြင့် စစ်နိုင်သည်။ CM 100 Hz နှင့် 1:1 coverage (100%) ရသော်လည်း wire budget မှာ —

$$
N_{cycle} = 72 + 32 = 104\,\text{bytes}
\qquad\Rightarrow\qquad
T_{wire} = \frac{104 \times 10 \times 1000}{115200} = 9.028\,\text{ms}
$$

| Baud | Wire total | + overhead 1 ms | Period usage (10 ms) | 20% reserve budget (≤8 ms) | Status |
| --- | --- | --- | --- | --- | --- |
| **115200** | 9.028 ms | **10.028 ms** | **100.3%** | 8.000 ms | **OVER_BUDGET** (2.028 ms ကျော်) |
| **230400** | 4.514 ms | 5.514 ms | 55.1% | 8.000 ms (2.486 ms ကျန်) | **FULL_COVERAGE — အကြံပြု** |
| 460800 | 2.257 ms | 3.257 ms | 32.6% | 8.000 ms (4.743 ms ကျန်) | FULL_COVERAGE |

- 115200 မှာ sequential wire time 9.028 ms က period 10 ms ရဲ့ 90.3% ကို ယူပြီး **0.972 ms သာ** ကျန်သည်။ ထို 0.972 ms ထဲမှာ controller/ROS/DDS overhead၊ OS scheduling၊ USB CDC latency နှင့် clock jitter အားလုံး ဝင်ရမည်ဖြစ်သဖြင့် လက်တွေ့မှာ မလုံခြုံပါ။ Default assumption (overhead 1 ms + reserve 20%) ဖြင့်ဆိုလျှင် overhead 1 ms တစ်ခုတည်းကတင် 10.028 ms > 10 ms ဖြစ်သည်။
- `--overhead-ms 0 --reserve 0` ဖြင့် model လုပ်လျှင် 115200 သည် 9.028 ms ≤ 10 ms ဖြစ်၍ script က FULL_COVERAGE ပြမည်ဖြစ်သော်လည်း ၎င်းသည် wire calculation သာဖြစ်ပြီး practical margin မရှိပါ။
- `--tx-hz 100` ကို auto mode ဖြင့်စစ်လျှင် budget အရ minimum baud 148,571.4 bps → ရွေးချယ်ရမည့် baud **230400 bps**, CM **100 Hz** ဖြစ်သည်။

### $\color{cyan}{\text{ရွေးချယ်စရာများ နှိုင်းယှဉ်ချက်}}$

| ရည်မှန်းချက် | MCU control loop | Protocol 2 TX | CM rate | Baud | ရလဒ် |
| --- | --- | --- | --- | --- | --- |
| 200 Hz frame အားလုံး ဖတ်ချင်သည် | 200 Hz | 200 Hz | 200 Hz | **460800** | Coverage 100%; wire budget 65.1% |
| MCU 200 Hz stream ဆက်ထားပြီး ROS load လျှော့ | 200 Hz | 200 Hz | 100 Hz | **460800** | Coverage 50%; wire က 200 Hz အားလုံးသယ်ရသည်; latest-frame logic လိုသည် |
| 115200 မပြောင်းဘဲ MCU 200 Hz stream | 200 Hz | 200 Hz | 100 Hz | 115200 | **မဖြစ်နိုင်** — TX 125% overload |
| 115200 မပြောင်းဘဲ firmware TX ကိုသာ 100 Hz လျှော့ | 200 Hz | 100 Hz | 100 Hz | 115200 | Coverage 100% သော်လည်း wire 90.3%; overhead/jitter မဆံ့ → **မအကြံပြု**; **230400** သုံးပါ |
| Firmware ကို 100 Hz သို့ အပြည့်လျှော့ | 100 Hz | 100 Hz | 100 Hz | 230400 | Coverage 100%; inner loop ပါ 100 Hz ဖြစ်သွားသည် |

**အတိုချုပ် —** ROS ဘက်က frame တစ်ခု drop လုပ်ခြင်းက ပို့ပြီးသား wire bandwidth ကို ပြန်မသက်သာစေပါ။ 115200 နှင့် 200 Hz `MCU_DATA` stream သည် **transmitter ဘက်ကတည်းက မဖြစ်နိုင်ပါ**။ Firmware က TX ကို 100 Hz သာ ပို့အောင် ပြောင်းလျှင် 115200 သည် theoretical အနေဖြင့် 9.028 ms / 10 ms ဖြစ်သော်လည်း margin မရှိသဖြင့် **230400 bps** ကို ရွေးသင့်သည်။ 200 Hz stream ကို ဆက်ထားလိုလျှင် **460800 bps** လိုအပ်ပြီး CM 100 Hz သုံးလျှင် latest-frame-only parsing ကို မဖြစ်မနေ ထည့်ရမည် (လက်ရှိ `read_values()` သည် `rx_buffer_` ထဲမှ **အဟောင်းဆုံး frame** ကို ယူသဖြင့် CM 100 Hz / MCU 200 Hz တွင် frame ၂ ခုလျှင် ၁ ခု backlog တိုးပြီး buffer အကန့်အသတ် 4 frames ထိ ရောက်နိုင်သည်)။

Reproduce လုပ်ရန် —

```bash
python3 scripts/mcu_to_cm_freq.py --mcu-hz 200 --cm-hz 100
python3 scripts/mcu_to_cm_freq.py --mcu-hz 200 --tx-hz 100 --cm-hz 100 --baud 115200
python3 scripts/mcu_to_cm_freq.py --mcu-hz 200 --tx-hz 100 --cm-hz 100 --baud 230400
python3 scripts/mcu_to_cm_freq.py --mcu-hz 200 --tx-hz 100
```

---

## $\color{red}{\text{Model ၏ အကန့်အသတ်များ}}$

1. **Sequential conservative model** — `T_seq = T_pc + T_mcu` ကို သုံးထားသဖြင့် full-duplex UART ၏ direction တစ်ခုချင်းစီ capacity ထက် တင်းကျပ်သည်။ သို့သော် ROS code ရဲ့ read → write အစဉ်၊ per-byte read call များနှင့် OS/USB jitter များကြောင့် လက်တွေ့တွင် ဒီ conservative budget က ပိုလုံခြုံသည်။
2. **Overhead သည် assumption** — $C_o=1$ ms သည် တိုင်းတာထားသော တန်ဖိုးမဟုတ်ပါ။ Target PC ပေါ်တွင် controller update/DDS overhead ကို တိုင်းတာပြီး `--overhead-ms` ဖြင့် ပြန်ထည့်ပါ။
3. **Timeout သည် per-byte timeout** — `read_values()` သည် byte တစ်ခုချင်းစီအတွက် timeout ကို ပြန်စတွက်သဖြင့် partial byte များ ရနေလျှင် စုစုပေါင်း frame ဖတ်ချိန် timeout ထက် ကျော်နိုင်သည်။
4. **CPU/DDS load** — script သည် serial timing ကိုသာ တွက်သည်။ GPIO decimation load (13×1 + 5×10 + 2×100 = 263 msg/s) နှင့် TUI/RViz load များကို သီးခြားတိုင်းတာရမည်။
5. **Firmware source မပါ** — 200 Hz firmware ပြောင်းခြင်း၊ TIM9 ISR နှင့် timeout tick များကို package documentation အပေါ် အခြေခံထားပြီး source code အဆင့် အတည်ပြုမရပါ။

References:

- [ROS 2 Control Frequency နှင့် Time Extraction](../../readme/03_ros2_control.md)
- [Control Loop Design — အခြေခံ အကျဉ်းချုပ်](../../readme/01_bw_frequency_to_sampling_frequency.md)
- [Communication Frequency နှင့် UART/Protocol 2](../../readme/02_with_communication_frequency.md)
- [STM32 Firmware Package README](../../readme/cpp_sample/stm32f4_system_interface_gpio/README.md)
- [Frequency Design Script](../mcu_to_cm_freq.py)
