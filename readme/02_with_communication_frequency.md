# $\color{#00c853}{\text{Communication Frequency နှင့် UART / Protocol 2}}$

ဒီစာတမ်းက Sampling Frequency, UART Baud Rate နှင့် Control Bandwidth ကို ခွဲခြားပြီး လက်ရှိ **`stm32f4_system_interface_gpio`** package ရဲ့ **100 Hz / 460800 bps / Protocol 2 binary** setup နှင့် ချိတ်ဆက်ထားပါတယ်။

---

## $\color{red}{\text{Concept သုံးခု ခွဲခြားခြင်း}}$

```mermaid
flowchart LR
    subgraph LOOP["Control Loop"]
        FS["Sampling Frequency fs<br/>100 Hz · Ts = 10 ms"]:::freq
        BW["Control Bandwidth fBW<br/>5–10 Hz"]:::band
    end
    subgraph LINK["UART 460800 8N1 Link"]
        BR["Baud Rate 460800<br/>≈ 46,080 Bytes/s"]:::uart
        PK["Protocol 2 exchange<br/>PC 32 B + MCU 72 B<br/>2.257 ms <= 10 ms"]:::packet
    end

    FS -.->|"fs >= 10–20 × fBW"| BW
    BR --> PK
    PK -.->|"2.257 ms < Ts (10 ms)"| FS

    classDef freq fill:#C2C3FF,stroke:#2B2579,color:#2B2579,stroke-width:2px
    classDef band fill:#DDF3D5,stroke:#2E7D32,color:#242220,stroke-width:2px
    classDef uart fill:#FFD9C7,stroke:#FC532B,color:#242220,stroke-width:2px
    classDef packet fill:#D6ECF7,stroke:#1565C0,color:#242220,stroke-width:2px
    style LOOP fill:#F6F8FC,stroke:#94A3B8,stroke-width:1px
    style LINK fill:#FFF7ED,stroke:#FDBA74,stroke-width:1px
```

| Parameter | Current value | အဓိပ္ပာယ် |
| --- | --- | --- |
| Sampling / Control Frequency | **100 Hz** | Controller တစ်စက္ကန့်လျှင် Control Calculation လုပ်သည့်အကြိမ်ရေ |
| UART Baud Rate | **460800** | Communication Channel ၏ Symbol Rate |
| Control Bandwidth | **5–10 Hz** (guideline) | Controller update rate နှင့် 10–20× ကွာသော Dynamic Response စွမ်းရည် |

### $\color{cyan}{\text{UART 8N1 တွက်ချက်မှု}}$

- UART 460800 baud ≈ 460800 bits/s (1 Symbol = 1 Bit)
- 8N1 တွင် Start 1 bit + Data 8 bits + Stop 1 bit = 10 bits/byte
- Theoretical Maximum Data Rate = $460800 / 10 = 46{,}080\,\text{Bytes/s}$
- 1 byte time = $10 / 460800 = 21.701\,\mu\text{s}$

Protocol 2 binary packet များ —

| Packet | Bytes | Bits (8N1) | Wire time @ 460800 | Max one-way rate |
| --- | ---: | ---: | ---: | ---: |
| `PC_DATA` (PC→MCU) | 32 | 320 | **0.694 ms** | **1,440 Hz** |
| `MCU_DATA` (MCU→PC) | 72 | 720 | **1.562 ms** | **640 Hz** |
| Sequential total | 104 | 1040 | **2.257 ms** | **443.08 Hz** |

100 Hz loop ၏ $T_s = 10\,\text{ms}$ ထဲမှာ sequential wire time 2.257 ms သာ သုံးသဖြင့် **22.57%** ဖြစ်သည်။ Overhead 1 ms ထည့်လျှင် **3.257 ms (32.57%)** ဖြစ်ပြီး slack **6.743 ms** ကျန်သည်။

---

## $\color{red}{\text{အဓိက သတိပြုရန် အချက်များ}}$

- Loop တစ်ခုနှင့်တစ်ခု Synchronization — firmware Version 4 TIM9 scheduler နှင့် ROS controller_manager နှစ်ခုလုံး **100 Hz (10 ms)**
- Data Latency နှင့် Communication Delay — 460800 baud wire time 2.257 ms + console/USB latency
- Sampling Time နှင့် Sensor Update Rate — firmware IMU 100 Hz; GPIO group status 1/1/10/100 Hz
- Stability နှင့် Bandwidth Separation — firmware inner loop 100 Hz = 5–10 Hz guideline bandwidth
- Timing Jitter နှင့် Deadline — 100 Hz (10 ms) loop တွင် `timeout_ms = 3 ms`၊ controller update နှင့် serial exchange စုစုပေါင်း 10 ms အောက် ရှိရမည်
- Command အမျိုးအစား — wheel velocity (rad/s → RPM) နှင့် GPIO command များကို `PC_DATA` 32 B ဖြင့် ပို့သည်

---

## $\color{red}{\text{Q1. 100 Hz (Ts = 10 ms) မှာ Packet တစ်ခုပို့ဖို့ အချိန်လုံလောက်သလား?}}$

**ဖြေ —** လုံလောက်ပါသည်။ သို့သော် ၎င်းသည် wire timing calculation သာဖြစ်ပြီး အခြား timing factor များကို ထည့်တွက်ရမည်။

- Loop Period — $T_s = 10\,\text{ms}$
- Protocol 2 sequential exchange (`PC_DATA` 32 B + `MCU_DATA` 72 B) — $T_{seq} = 2.257\,\text{ms}$
- Slack —

$$
T_{slack} = T_s - T_{seq} = 10 - 2.257 = 7.743\,\text{ms}
$$

- ၎င်းသည် Loop Period ၏ **77.43%** ဖြစ်သည်။
- Overhead 1 ms နှင့် reserve 20% ထည့်တွက်လျှင်လည်း total 3.257 ms ≤ usable budget 8 ms ဖြစ်သည်။

**ဘယ်အချိန်မှာ "လုံလောက်သည်" ဟု ပြောနိုင်သနည်း**

- Loop တစ်ကြိမ်လျှင် `MCU_DATA` တစ်ခုနှင့် `PC_DATA` တစ်ခုသာ exchange လုပ်ခြင်း။
- `read()` / `write()` က 460800 baud နှင့် data timeout 3 ms အတွင်း အပြီးသတ်ခြင်း။
- Controller update များနှင့် DDS/ROS overhead စုစုပေါင်းသည် 10 ms ထဲ ဆံ့ခြင်း။

**သတိထားရမည့် အချက်**

- Firmware UART3 PC mode init က 115200 bps ဖြစ်သည်။ USB CDC (`/dev/ROBOTCOM`) ကို သုံးလျှင် host 460800 သည် virtual line coding ဖြစ်နိုင်ပြီး USB polling/latency ကို လက်တွေ့တိုင်းရမည်။
- UART3 တိုက်ရိုက်သုံးလျှင် firmware UART3 baud ကို 460800 နှင့် ကိုက်အောင် စစ်ရမည်။
- `timeout_ms = 3 ms` သည် per-byte timeout ဖြစ်သဖြင့် partial byte များ ရနေလျှင် စုစုပေါင်း frame ဖတ်ချိန် 3 ms ကျော်နိုင်သည်။

---

## $\color{red}{\text{Q2. Protocol 2 ဖြင့် PC ဘက်မှ Data ပို့လျှင် ဘယ်လိုဖြစ်နိုင်သလဲ}}$

သက်ဆိုင်ရာ File — `readme/cpp_sample/rom_communication.h`

**ဖြေ —** `PROTOCOL_2` ရဲ့ `PC_DATA` ထဲမှာ `int16_t` 14 ခုနှင့် အဆုံးမှာ `int32_t checksum` (4 bytes) ပါသည်။

| အပိုင်း | Field အရေအတွက် | Byte |
| --- | --- | --- |
| `int16_t` fields (`right_desire_rpm`, `left_desire_rpm`, `led1`–`led4`, `gpio1`–`gpio4`, `adc1`, `adc2`, `estop_status`, `emergency_shutdown`) | 14 | $14 \times 2 = 28$ |
| `int32_t checksum` | 1 | 4 |
| Alignment Padding | — | 0 |
| **စုစုပေါင်း `sizeof(PC_DATA)`** | | **32 bytes** |

### $\color{cyan}{\text{Transmission Time တွက်ချက်မှု}}$

UART 460800 baud, 8N1 အရ —

$$
T_{PC} = \frac{32 \times 10}{460800} \approx 0.694\,\text{ms}
$$

100 Hz Control Loop ၏ $T_s = 10\,\text{ms}$ နှင့် နှိုင်းယှဉ်လျှင် —

$$
T_{slack} = T_s - T_{PC} = 10 - 0.694 = 9.306\,\text{ms}
$$

| အချက် | တန်ဖိုး |
| --- | --- |
| PC_DATA Packet Size | 32 bytes |
| Transmission Time (460800, 8N1) | ≈ 0.694 ms |
| Loop Period $T_s$ (100 Hz) | 10 ms |
| ကျန်ရှိသော အချိန် (Slack) | ≈ 9.306 ms |
| Loop Period ထဲ ကျန်ရှိသော ရာခိုင်နှုန်း | 93.06% |
| 10 ms အတွင်း ပို့နိုင်သော PC_DATA Packet | 14 ခု (one-way capacity 1,440 Hz) |

**နိဂုံး**

- PC ကနေ `PC_DATA` တစ်ခုကို 100 Hz Loop တစ်ကြိမ်လျှင် တစ်ခုသာ ပို့သည့်အတွက် အချိန်အလွန်လုံလောက်သည်။
- `PC_DATA` 2 ခုကို 100 Hz နှင့် ပို့လျှင်လည်း 1.389 ms < 10 ms ဖြစ်သော်လည်း ROS loop တစ်ခုလျှင် write တစ်ခုသာ ရှိသည်။
- `MCU_DATA` 72 B ပို့ချိန် 1.562 ms ဖြစ်ပြီး 100 Hz period ထဲ အပြည့်အဝ ဆံ့သည်။

> မှတ်ချက် — `rom_communication.h` ထဲတွင် `PROTOCOL_2` အတွက် `\r\n` Frame Delimiter မပါပါ။ Data frame သည် fixed-length raw binary struct + checksum ဖြစ်သည်။

---

## $\color{red}{\text{Q3. PC ဘက်ကနေ 100 Hz နဲ့ ပို့လို့ရနိုင်တာလား?}}$

**ဖြေ —** **ရနိုင်ပါသည်၊** လက်ရှိ config က `controller_manager.update_rate: 100` နှင့် `baud_rate: 460800` ကို အသုံးပြုထားသည်။

### $\color{cyan}{\text{လိုအပ်သော Bandwidth နှင့် အသုံးပြုမှုနှုန်း}}$

- `PC_DATA` အရွယ်အစား — 32 bytes
- 1 Packet ပို့ချိန် — $T_{PC} = 0.694\,\text{ms}$
- 100 Hz တွင် လိုအပ်သော Transmission Time — $100 \times 0.694\,\text{ms} = 69.4\,\text{ms/s}$
- UART 460800 ၏ အများဆုံး Payload Throughput — $460800 / 10 = 46{,}080\,\text{bytes/s}$
- 100 Hz PC_DATA load — 3,200 bytes/s = **6.94%**
- 100 Hz MCU_DATA load — 7,200 bytes/s = **15.62%**

| အချက် | တန်ဖိုး |
| --- | --- |
| Baud Rate | 460800 bps (8N1) |
| PC_DATA 1 packet | 0.694 ms |
| MCU_DATA 1 packet | 1.562 ms |
| 100 Hz Loop Period | 10 ms |
| Sequential usage | 2.257 ms / 10 ms = 22.57% |
| Per-direction utilization | PC 6.94%; MCU 15.62% |
| Theoretical Max PC_DATA rate | 1,440 packets/s |
| Theoretical Max MCU_DATA rate | 640 packets/s |

**အဖြေကို ပိုင်းခြားရေးရန်**

- **Wire Timing** — 100 Hz ရနိုင်သည်။ Sequential 2.257 ms < 10 ms ဖြစ်ပြီး utilization 22.57% သာရှိသည်။
- **115200 baud နှင့်** — `MCU_DATA` wire time 6.25 ms + `PC_DATA` 2.778 ms = 9.028 ms ဖြစ်ပြီး overhead 1 ms ထည့်လျှင် 10.028 ms > 10 ms ဖြစ်သဖြင့် budget ကျော်သည်။
- **PC ဘက်မှ Exact 100 Hz ပို့နိုင်ရန်** — PC OS သည် Real-time Scheduler မဟုတ်သဖြင့် Sleep/Timer Jitter၊ USB latency နှင့် Process Scheduling ကြောင့် 10 ms ကို အတိအကျ မထိန်းနိုင်နိုင်ပါ။ Timer/Scheduler တည်ငြိမ်မှုနှင့် actual timing ကို လက်တွေ့တိုင်းရမည်။
- **MCU Loop နှင့် Synchronization** — firmware TIM9 scheduler နှင့် ROS loop နှစ်ခုလုံး 100 Hz ဖြစ်သဖြင့် phase ကွာဟမှုကို command timeout (`cmd_vel_timeout: 0.5 s`) နှင့် firmware PC-data timeout (2 s) က ကာကွယ်ထားသည်။

> အတိုချုပ် — **460800 baud နဲ့ `PC_DATA`/`MCU_DATA` ကို 100 Hz (10 ms) နှင့် ပို့လို့ရပါသည်။** 115200 baud သည် 100 Hz sequential exchange + 1 ms overhead အတွက် budget မဆံ့ပါ။

---

## $\color{red}{\text{Q4. 100 Hz သည် mobile robot, drone, ရေအောက် UAV ဘယ်ကောင်တွေအတွက် လုံလောက်နိုင်ပါသလဲ?}}$

**ဖြေ —** 100 Hz သည် $T_s = 10\,\text{ms}$ ဖြစ်ပြီး Guideline $f_s \geq (10 \sim 20) \times f_{BW}$ အရ Control Bandwidth ကို —

$$
f_{BW} \leq \frac{100}{20} \sim \frac{100}{10} = 5 \sim 10\,\text{Hz}
$$

ခန့်သာ ထိန်းနိုင်သည်။ ထို့ကြောင့် **Platform အားလုံးအတွက် တစ်ပြေးညီ မဟုတ်ပါ**။

| Platform | အဓိက Inner Control Loop | 100 Hz လုံလောက်သလား | ရှင်းလင်းချက် |
| --- | --- | --- | --- |
| **Mobile Robot** (Wheeled / Tracked) | Wheel Motor Velocity / Torque Loop | **လုံလောက်သည်** (သာမန် Wheel Velocity အတွက်) | Wheel ရဲ့ Mechanical Bandwidth က များသောအားဖြင့် 1–5 Hz ခန့်ဖြစ်သည်။ 100 Hz တွင် 10–20× margin ရသည်။ Navigation / Path Planning ကို 5–20 Hz သီးခြား Run နိုင်သည်။ |
| **Balancing Robot** (Inverted Pendulum) | Attitude / Balance Loop | **မလုံလောက်နိုင်ပါ** | Balance Loop သည် များသောအားဖြင့် 200–1000 Hz လိုအပ်သည်။ Onboard MCU မှ 500 Hz–1 kHz နဲ့ Run ရမည်။ |
| **Drone / Multirotor** | Attitude Rate / Angular Velocity Loop | **မလုံလောက်ပါ** | Flight Controller Inner Rate Loop သည် 500 Hz–1 kHz+ လိုအပ်သည်။ 100 Hz (10 ms) သည် Phase Lag များပြီး Agility နှင့် Stability ကို ထိခိုက်နိုင်သည်။ |
| **Drone Outer Loop** | Position / Velocity / Altitude Loop | **လုံလောက်နိုင်သည်** | Outer Navigation Loop က 5–50 Hz ခန့်သာဖြစ်သည်။ Inner Stabilization ကို Onboard မှ အမြန်နှုန်းနဲ့ သီးခြား Run ရမည်။ |
| **ရေအောက် UAV** (AUV / ROV) | Velocity / Depth / Heading Loop | **လုံလောက်သည် / ပိုလျှံသည်** | Dynamics နှေးပြီး Control Bandwidth က 0.1–2 Hz ခန့်သာရှိသည်။ 100 Hz သည် လုံလောက်စွာ မြင့်သည်။ |

### $\color{cyan}{\text{100 Hz ၏ အကန့်အသတ်ကို တွက်ချက်ကြည့်ခြင်း}}$

100 Hz Loop တွင် —

- Sampling Period — $T_s = 10\,\text{ms}$
- Zero-order Hold ကြောင့် ဖြစ်ပေါ်သော Effective Delay — ခန့်မှန်း $T_s/2 = 5\,\text{ms}$
- 5 Hz တွင် Phase Lag — $360 \times 5 \times 0.005 \approx 9^\circ$
- 10 Hz တွင် Phase Lag — $360 \times 10 \times 0.005 \approx 18^\circ$

ထို Phase Lag သည် Computation Time, Sensor Filter, Communication Latency နှင့် Jitter တို့ ထပ်တိုးလာလျှင် ပိုကြီးလာမည်။

### $\color{cyan}{\text{PC မှ 100 Hz နဲ့ Command ပို့ခြင်းနှင့် နှိုင်းယှဉ်ခြင်း}}$

လက်ရှိ 100 Hz / 460800 setup တွင် PC_DATA wire time 0.694 ms နှင့် MCU_DATA 1.562 ms ဖြစ်သဖြင့် 10 ms period ထဲ လုံလောက်စွာ ဆံ့သည်။ သို့သော် PC OS/USB latency နှင့် jitter ကြောင့် command တစ်ခါတစ်ရံ deadline ကျော်နိုင်သဖြင့် —

- **Mobile Robot / ရေအောက် UAV** — PC က Outer Setpoint ကို 20–50 Hz ပို့ပြီး MCU က Inner Velocity Loop ကို 100 Hz (သို့မဟုတ် လိုအပ်လျှင် ပိုမြန်) နဲ့ သီးခြား Close လုပ်ခြင်းက သင့်တော်သည်။ Command မရောက်လျှင် failsafe timeout သတ်မှတ်ထားရမည်။
- **Drone** — Inner Stabilization Loop ကို PC Link ပေါ် မမှီဘဲ Onboard MCU/Flight Controller ပေါ်တွင် 500 Hz–1 kHz+ နဲ့ Run ရမည်။ PC က Mission/Position Setpoint ကိုသာ ပို့ရမည်။

> အတိုချုပ် — **Mobile Robot ၏ သာမန် Wheel Velocity Loop နှင့် ရေအောက် UAV တို့အတွက် 100 Hz လုံလောက်သည်**။ **Drone ၏ Attitude Rate Inner Loop နှင့် Balancing Robot တို့အတွက် 100 Hz မလုံလောက်ပါ**။
