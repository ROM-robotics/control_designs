
## $\color{red}{\text{Concept သုံးခု ခွဲခြားခြင်း}}$

Sampling Frequency, UART Baud Rate နှင့် Control Bandwidth တို့သည် မတူညီသော Parameter သုံးခု ဖြစ်သည်။

```mermaid
flowchart LR
    subgraph LOOP["Control Loop"]
        FS["Sampling Frequency fs<br/>200 Hz · Ts = 5 ms"]:::freq
        BW["Control Bandwidth fBW<br/>10 Hz"]:::band
    end
    subgraph LINK["UART 8N1 Link"]
        BR["Baud Rate 115200<br/>≈ 11520 Bytes/s"]:::uart
        PK["20-byte Packet<br/>Tpacket = 1.736 ms"]:::packet
    end

    FS -.->|"fs ≥ 10–20 × fBW"| BW
    BR --> PK
    PK -.->|"1.736 ms < Ts (5 ms)"| FS

    classDef freq fill:#C2C3FF,stroke:#2B2579,color:#2B2579,stroke-width:2px
    classDef band fill:#DDF3D5,stroke:#2E7D32,color:#242220,stroke-width:2px
    classDef uart fill:#FFD9C7,stroke:#FC532B,color:#242220,stroke-width:2px
    classDef packet fill:#D6ECF7,stroke:#1565C0,color:#242220,stroke-width:2px
    style LOOP fill:#F6F8FC,stroke:#94A3B8,stroke-width:1px
    style LINK fill:#FFF7ED,stroke:#FDBA74,stroke-width:1px
```

| Parameter | Example | အဓိပ္ပာယ် |
| --- | --- | --- |
| Sampling Frequency | 200 Hz | Controller တစ်စက္ကန့်လျှင် Control Calculation လုပ်သည့်အကြိမ်ရေ |
| UART Baud Rate | 115200 | Communication Channel ၏ Symbol Rate |
| Control Bandwidth | 10 Hz | Control System ၏ Dynamic Response စွမ်းရည် |

### $\color{cyan}{\text{UART 8N1 တွက်ချက်မှု}}$

- UART 115200 baud ≈ 115200 bits/s (1 Symbol = 1 Bit)
- 8N1 တွင် Start 1 bit + Data 8 bits + Stop 1 bit = 10 bits/byte
- Theoretical Maximum Data Rate = $115200 / 10 = 11520\,\text{Bytes/s}$
- 20-byte packet အတွက် —

$$
T_{packet} = \frac{20 \times 10}{115200} = 1.736\,\text{ms}
$$

200 Hz Loop ၏ $T_s = 5\,\text{ms}$ ထက် 1.736 ms နည်းသဖြင့် Theoretical အရ Command Update လုပ်နိုင်သည်။ လက်တွေ့တွင် Protocol Overhead, Processing Time, Communication Latency, Packet Parsing Time, Buffer Management နှင့် Timing Jitter တို့ကို ထပ်မံစစ်ဆေးရမည်။

## $\color{red}{\text{အဓိက သတိပြုရန် အချက်များ}}$

- Loop တစ်ခုနှင့်တစ်ခု Synchronization
- Data Latency နှင့် Communication Delay
- Sampling Time နှင့် Sensor Update Rate
- Stability နှင့် Bandwidth Separation
- Timing Jitter နှင့် Deadline — 200 Hz (5 ms) Loop တွင် Computation Time 7 ms ကြာနေလျှင် Deadline ကျော်လွန်မှု ဖြစ်ပေါ်နိုင်သည်
- Command အမျိုးအစား — Target Wheel Velocity ပို့သလား၊ PWM Value ပို့သလား ဆုံးဖြတ်ရန်

## $\color{red}{\text{နောက်ထပ် ဆွေးနွေးရန်}}$

- Real-time Control System Design
- Deadline and Timing Jitter
- Communication Latency
- Multi-rate Loop Synchronization
- Control Loop Stability

## $\color{red}{\text{Q1 Fs က 200 Hz ( Ts = 5ms ) ဆိုတော့ synchronization, data latency, communication delay, sensor update rate, stability and bandwidth separation, timing jitter and deadline တို့ ကို ထည့်မစဥ်းစားဘူးပဲဆိုပါတော့။ ဒါတိုရင် ( Ts - Tbs ) - 1.736 ms ဆိုတော့ အချိန် လုံလောက်မှုရှိတယ်လို့ ပြောနိုင်လား? }}$

**ဖြေ —** အခြားအချက်များကို လုံးဝမစဉ်းစားဘဲ UART Packet တစ်ခုပို့ရန် လိုအပ်သည့် အချိန်ကိုသာ ကြည့်မည်ဆိုလျှင် **ပို့ဆောင်ရန် အချိန် လုံလောက်သည်ဟု ယာယီပြောနိုင်သည်**။ သို့သော် ၎င်းသည် Paper ပေါ်တွင် တွက်ချက်ရရှိသော Necessary Condition သာဖြစ်ပြီး Real-time System တစ်ခုလုံး လုံလောက်သည်၊ Safe ဖြစ်သည်ဟု အတိအကျ မပြောနိုင်ပါ။

တွက်ချက်ပုံကို ရှင်းရှင်းလင်းလင်း ခွဲရေးပါမည် —

- Loop Period — $T_s = 5\,\text{ms}$
- 20-byte Packet ၏ UART 8N1 Transmission Time — $T_{packet} = 1.736\,\text{ms}$
- ကျန်ရှိသော အချိန် (Slack) —

$$
T_{slack} = T_s - T_{packet} = 5 - 1.736 = 3.264\,\text{ms}
$$

ထို့ကြောင့် —

- Packet တစ်ခုကို Loop တစ်ကြိမ်အတွင်း ပို့မည်ဆိုလျှင် **3.264 ms ကျန်ရှိသည်**။
- ၎င်းသည် Loop Period ၏ **65.28%** ဖြစ်သည်။
- သင့်မေးခွန်းထဲက `(Ts - Tbs) - 1.736 ms` ပုံစံသည် $T_{bs}$ ကို Transmission Time အဖြစ် သတ်မှတ်ထားပြီး နောက်ထပ် 1.736 ms ထပ်နုတ်နေလျှင် **နှစ်ကြိမ်နုတ်သလို ဖြစ်သွားနိုင်သည်**။ $T_{bs}$ သည် အခြား Bus/Processing Time ဖြစ်လျှင် ထိုအချိန်ကိုသာ ထပ်နုတ်ရမည်။ အရေးကြီးသည်မှာ အချိန်အားလုံးကို တစ်ကြိမ်စီသာ နုတ်ရန်ဖြစ်သည်။

**ဘယ်အချိန်မှာ "လုံလောက်သည်" ဟု ပြောနိုင်သနည်း**

- Loop တစ်ကြိမ်လျှင် 20-byte Packet **တစ်ခုသာ** ပို့ပြီး အခြား Telemetry/ACK/Command Packet မရှိခြင်း။
- UART Transmission ကို DMA သို့မဟုတ် Interrupt ဖြင့် နောက်ခံပို့ပြီး CPU က တစ်ပြိုင်နက် အခြားတွက်ချက်မှု မလုပ်ရခြင်း (သို့မဟုတ် CPU Time က 3.264 ms ထဲ ဝင်ခြင်း)။
- Packet တစ်ခုလုံး Loop တစ်ကြိမ်အတွင်း အပြီးပို့နိုင်ပြီး Receiver က အချိန်မီ လက်ခံနိုင်ခြင်း။

ထိုအခြေအနေများအောက်တွင် Packet **တစ်ခု** လုံလောက်သည်။ အကယ်၍ Loop တစ်ကြိမ်လျှင် Packet ၂ ခု ပို့ရလျှင် $2 \times 1.736 = 3.472\,\text{ms}$ ဖြစ်ပြီး 1.528 ms သာ ကျန်မည်။ Packet ၃ ခု ပို့ရလျှင် $3 \times 1.736 = 5.208\,\text{ms} > 5\,\text{ms}$ ဖြစ်သဖြင့် **လုံးဝ မလုံလောက်တော့ပါ**။

**သတိထားရမည့် အချက်**

1.736 ms သည် 115200 baud UART 8N1 ၏ **Theoretical Wire Time** သာဖြစ်သည်။ လက်တွေ့တွင် Protocol Header/Checksum, USB-UART Bridge Latency, Driver/ISR Latency, Buffer Queue, Clock Tolerance, Computation Time နှင့် Jitter တို့ ထပ်တိုးလာမည်။ ထို့ကြောင့် 3.264 ms သည် "အချိန်လုံလောက်ကြောင်း သက်သေ" မဟုတ်ဘဲ **အများဆုံး ခွင့်ပြုနိုင်သော Budget** သာဖြစ်သည်။ မေးခွန်းထဲက Synchronization, Latency, Sensor Update Rate, Bandwidth Separation, Jitter နှင့် Deadline တို့ကို မစဉ်းစားဘဲ ဤတွက်ချက်မှုတစ်ခုတည်းနဲ့ Real-time အတွက် လုံလောက်သည်ဟု မဆုံးဖြတ်သင့်ပါ။

> အတိုချုပ် — အခြားအချက်များကို လုံးဝမစဉ်းစားဘဲ Packet တစ်ခုတည်းအတွက်သာ ကြည့်လျှင် $5 - 1.736 = 3.264\,\text{ms}$ ကျန်သဖြင့် **တွက်ချက်မှုအရ လုံလောက်သည်**။ သို့သော် ၎င်းသည် လက်တွေ့ Real-time စနစ်အတွက် လုံလောက်မှုကို အာမမခံနိုင်ပါ။



## $\color{red}{\text{Q2 Protocol 2 ဖြင့် PC ဘက်မှ Data ပို့လျှင် ဘယ်လိုဖြစ်နိုင်သလဲ}}$

သက်ဆိုင်ရာ File — `readme/cpp_sample/rom_communication.h` (Q1 အတိုင်း $T_{BW}$ မပါဘဲ တွက်ချက်ထားသည်)

**ဖြေ —** `readme/cpp_sample/rom_communication.h` ထဲက `PROTOCOL_2` မှာ PC ကနေ MCU ဆီ ပို့တဲ့ Data Structure က `PC_DATA` ဖြစ်သည်။ `PC_DATA` ထဲမှာ Field အားလုံးက `int16_t` ၁၄ ခုနဲ့ အဆုံးမှာ `int32_t checksum` (4 bytes) ပါသည်။

| အပိုင်း | Field အရေအတွက် | Byte |
| --- | --- | --- |
| `int16_t` Fields (`right_desire_rpm`, `left_desire_rpm`, `led1`–`led4`, `gpio1`–`gpio4`, `adc1`, `adc2`, `estop_status`, `emergency_shutdown`) | 14 | $14 \times 2 = 28$ |
| `int32_t checksum` | 1 | 4 |
| Alignment Padding | — | 0 (28 သည် 4 ဖြင့် စားပြတ်သည်) |
| **စုစုပေါင်း `sizeof(PC_DATA)`** | | **32 bytes** |

ထို့ကြောင့် `PC_DATA` တစ်ခုလုံးကို Raw Struct အဖြစ် တိုက်ရိုက်ပို့မည်ဆိုလျှင် Packet Size မှာ **32 bytes** ဖြစ်သည်။ `PC_DATA` ထဲတွင် Float Field မပါသဖြင့် Checksum တွက်ရာတွင် ပြဿနာမရှိပါ။

### $\color{cyan}{\text{Transmission Time တွက်ချက်မှု}}$

UART 115200 baud, 8N1 (Start 1 bit + Data 8 bits + Stop 1 bit = 10 bits/byte) အရ —

$$
T_{PC} = \frac{32 \times 10}{115200} = \frac{320}{115200} = 0.002777\ldots\,\text{s} \approx 2.778\,\text{ms}
$$

200 Hz Control Loop ၏ $T_s = 5\,\text{ms}$ နှင့် နှိုင်းယှဉ်လျှင် —

$$
T_{slack} = T_s - T_{PC} = 5 - 2.778 = 2.222\,\text{ms}
$$

| အချက် | တန်ဖိုး |
| --- | --- |
| PC_DATA Packet Size | 32 bytes |
| Transmission Time (115200, 8N1) | ≈ 2.778 ms |
| Loop Period $T_s$ (200 Hz) | 5 ms |
| ကျန်ရှိသော အချိန် (Slack) | ≈ 2.222 ms |
| Loop Period ထဲ ကျန်ရှိသော ရာခိုင်နှုန်း | 44.44% |
| 5 ms အတွင်း ပို့နိုင်သော အများဆုံး PC_DATA Packet | **1 Packet** |

**နိဂုံး**

- PC ကနေ `PC_DATA` တစ်ခုကို 200 Hz Loop တစ်ကြိမ်လျှင် **တစ်ခုသာ** ပို့မည်ဆိုလျှင် Theoretical အရ အချိန် **လုံလောက်သည်**။ 2.222 ms ကျန်ရှိသည်။
- `PC_DATA` ၂ ခု ပို့လိုလျှင် $2 \times 2.778 = 5.556\,\text{ms} > 5\,\text{ms}$ ဖြစ်သဖြင့် 200 Hz Loop တစ်ကြိမ်အတွင်း **မလုံလောက်တော့ပါ**။
- Q1 ထဲက 20-byte Packet (1.736 ms) နှင့် နှိုင်းယှဉ်လျှင် Protocol 2 `PC_DATA` သည် 32 bytes ဖြစ်သဖြင့် Packet တစ်ခုပို့ချိန် 1.042 ms ပိုကြာပြီး Slack က 3.264 ms မှ 2.222 ms သို့ လျော့နည်းသွားသည်။

> မှတ်ချက် — `rom_communication.h` ထဲတွင် `PROTOCOL_2` အတွက် `"\r" "\n"` Frame Delimiter ကို မဖော်ပြထားပါ။ အကယ်၍ Framing အတွက် `"\r\n"` ၂ bytes ထပ်ပါလာခဲ့လျှင် Packet Size က 34 bytes ဖြစ်ပြီး $340/115200 \approx 2.951\,\text{ms}$၊ Slack ≈ 2.049 ms ဖြစ်မည်။ ထို့ပြင် MCU ဘက်မှ `MCU_DATA` ပို့မည်ဆိုလျှင် Float များပါသဖြင့် Struct Size က 72 bytes ဖြစ်ပြီး $720/115200 = 6.25\,\text{ms}$ ကြာသဖြင့် 200 Hz Loop တစ်ကြိမ်အတွင်း အပြည့်အဝ မပို့နိုင်ပါ။


## $\color{red}{\text{Q3 ဒါဆို pc ဘက်ကနေ baudrate 115200 ကိုမှ 200 Hz နဲ့ ပို့လို့ရနိုင်တာလား? }}$

**ဖြေ —** **Theoretical အရ ရနိုင်ပါသည်**။ 115200 baud, 8N1 နဲ့ `PC_DATA` 32 bytes တစ်ခုကို 200 Hz (တစ်စက္ကန့် ၂၀၀ ကြိမ်၊ $T_s = 5\,\text{ms}$) နဲ့ ပို့မည်ဆိုလျှင် တစ်ကြိမ်လျှင် 2.778 ms ကြာသဖြင့် 5 ms ထဲ ဝင်နိုင်သည်။ သို့သော် ၎င်းသည် UART Wire Time ပေါ်တွက်ချက်မှုသာဖြစ်ပြီး PC OS နှင့် USB-UART အပိုင်းကို ထည့်မတွက်ရသေးပါ။

### $\color{cyan}{\text{လိုအပ်သော Bandwidth နှင့် အသုံးပြုမှုနှုန်း}}$

- `PC_DATA` အရွယ်အစား — 32 bytes
- 1 Packet ပို့ချိန် — $T_{PC} = 2.778\,\text{ms}$
- 200 Hz တွင် လိုအပ်သော Transmission Time — $200 \times 2.778\,\text{ms} = 555.6\,\text{ms/s}$
- UART 115200 ၏ အများဆုံး Payload Throughput — $115200 / 10 / 32 \approx 360\,\text{packets/s}$
- 200 Hz တွင် Channel Utilization — $2.778 / 5 = 55.56\%$

| အချက် | တန်ဖိုး |
| --- | --- |
| Baud Rate | 115200 bps (8N1) |
| 1 Packet ပို့ချိန် | 2.778 ms |
| 200 Hz Loop Period | 5 ms |
| 1 Loop အတွင်း ပို့နိုင်သော Packet | 1 Packet |
| Utilization | 55.56% |
| ကျန်ရှိသော Budget | 2.222 ms (44.44%) |
| Theoretical Max Packet Rate (32 bytes) | ≈ 360 packets/s |

**အဖြေကို ပိုင်းခြားရေးရန်**

- **Wire Timing** — 200 Hz ရနိုင်သည်။ 1 packet = 2.778 ms < 5 ms ဖြစ်ပြီး utilization 55.56% သာရှိသဖြင့် 44.44% ကျန်သေးသည်။
- **Frame Delimiter ပါလျှင်** — `"\r\n"` ၂ bytes ထပ်ပါလာလျှင် packet 34 bytes ≈ 2.951 ms ဖြစ်ပြီး utilization ≈ 59.0% ဖြစ်သော်လည်း 200 Hz တွင် တစ်ခုတည်း ဆံ့နေဆဲဖြစ်သည်။
- **200 Hz မှာ ပို့လို့ရနိုင်သော်လည်း 400 Hz မရနိုင်ပါ** — 2 packets ကို $2 \times 2.778 = 5.556\,\text{ms} > 5\,\text{ms}$ ဖြစ်သဖြင့် Loop တစ်ကြိမ်အတွင်း မဆံ့ပါ။
- **PC ဘက်မှ Exact 200 Hz ပို့နိုင်ရန်** — PC OS သည် Real-time Scheduler မဟုတ်သဖြင့် Sleep/Timer Jitter၊ USB-UART Bridge Latency၊ Driver Buffer နှင့် Process Scheduling ကြောင့် 5 ms ကို အတိအကျ မထိန်းနိုင်နိုင်ပါ။ ထို့ကြောင့် 200 Hz ပို့ရန် Timer/Scheduler တည်ငြိမ်မှု၊ USB Latency နှင့် Actual Timing Jitter ကို လက်တွေ့ တိုင်းတာစစ်ဆေးရမည်။
- **MCU Loop နှင့် Synchronization** — PC နှင့် MCU Loop နှစ်ခု Phase မတူဘဲ 200 Hz ပို့လျှင် တစ်ခါတစ်ရံ Command သည် Loop Deadline မတိုင်မီ ရောက်နိုင်သလို တစ်ခါတစ်ရံ နောက်ကျနိုင်သည်။ ထို့ကြောင့် Command Buffer/Double Buffer နှင့် Timeout အပြုအမူကို သတ်မှတ်ရမည်။

> အတိုချုပ် — **115200 baud နဲ့ `PC_DATA` ကို 200 Hz (5 ms) နဲ့ ပို့လို့ရနိုင်ပါသည်**၊ သို့သော် တစ်ကြိမ်လျှင် Packet တစ်ခုသာ ဖြစ်ရမည်။ 400 Hz သို့မဟုတ် Packet နှစ်ခုတွဲ ပို့ခြင်းသည် 115200 baud နဲ့ မလုံလောက်ပါ။ လက်တွေ့ PC မှာ OS/USB Jitter ကြောင့် Exact 200 Hz ရရန် Timing ကို သီးခြားစစ်ဆေးရမည်။


## $\color{red}{\text{Q4 200 Hz သည် mobile robot, drone , ရေအောက် uav ဘယ်ကောင်တွေအတွက် လုံလောက်နိုင်ပါသလဲ?/မလုံလောက်နိုင်ပါသလဲ?  }}$

**ဖြေ —** 200 Hz သည် $T_s = 5\,\text{ms}$ ဖြစ်ပြီး Guideline $f_s \geq (10 \sim 20) \times f_{BW}$ အရ Control Bandwidth ကို —

$$
f_{BW} \leq \frac{200}{20} \sim \frac{200}{10} = 10 \sim 20\,\text{Hz}
$$

ခန့်သာ ထိန်းနိုင်သည်။ ထို့ကြောင့် **Platform အားလုံးအတွက် တစ်ပြေးညီ မဟုတ်ပါ**။ အခြေခံစည်းမျဉ်းမှာ လိုအပ်သော Closed-loop Bandwidth က 10–20 Hz အောက် ရှိလျှင် 200 Hz လုံလောက်ပြီး၊ ၎င်းထက် မြင့်လျှင် မလုံလောက်ပါ။

| Platform | အဓိက Inner Control Loop | 200 Hz လုံလောက်သလား | ရှင်းလင်းချက် |
| --- | --- | --- | --- |
| **Mobile Robot** (Wheeled / Tracked) | Wheel Motor Velocity / Torque Loop | **လုံလောက်သည်** (သာမန် Wheel Velocity အတွက်) | Wheel ရဲ့ Mechanical Bandwidth က များသောအားဖြင့် 1–10 Hz ခန့်ဖြစ်သည်။ 200 Hz တွင် 10–20× Margin ရသည်။ Navigation / Path Planning ကို 5–20 Hz သီးခြား Run နိုင်သည်။ |
| **Balancing Robot** (Inverted Pendulum) | Attitude / Balance Loop | **မလုံလောက်နိုင်ပါ** | Balance Loop သည် များသောအားဖြင့် 200–1000 Hz လိုအပ်ပြီး 200 Hz သည် အနိမ့်ဆုံးအဆင့် ဖြစ်သည်။ Onboard MCU မှ 500 Hz–1 kHz နဲ့ Run ရမည်။ |
| **Drone / Multirotor** | Attitude Rate / Angular Velocity Loop | **မလုံလောက်ပါ** | Flight Controller Inner Rate Loop သည် များသောအားဖြင့် 500 Hz–1 kHz သို့မဟုတ် ထို့ထက် မြင့်သည် (Mini Quad တွင် 2–8 kHz ထိ)။ 200 Hz (5 ms) သည် Phase Lag များပြီး Agility နှင့် Stability ကို ထိခိုက်နိုင်သည်။ |
| **Drone Outer Loop** | Position / Velocity / Altitude Loop | **လုံလောက်နိုင်သည်** | Outer Navigation Loop က 5–50 Hz ခန့်သာဖြစ်သည်။ သို့သော် Inner Stabilization ကို Onboard မှ အမြန်နှုန်းနဲ့ သီးခြား Run ရမည်။ |
| **ရေအောက် UAV** (AUV / ROV) | Velocity / Depth / Heading Loop | **လုံလောက်သည် / ပိုလျှံသည်** | ရေရဲ့ Drag နှင့် Added Mass ကြောင့် Dynamics နှေးပြီး Control Bandwidth က များသောအားဖြင့် 0.1–2 Hz ခန့်သာရှိသည်။ 200 Hz သည် လုံလောက်စွာ မြင့်သည်။ Acoustic Communication Rate/Latency က Command Update Rate ကို ကန့်သတ်နိုင်သော်လည်း Onboard Control Loop အတွက် 200 Hz လုံလောက်သည်။ |

### $\color{cyan}{\text{200 Hz ၏ အကန့်အသတ်ကို တွက်ချက်ကြည့်ခြင်း}}$

200 Hz Loop တွင် —

- Sampling Period — $T_s = 5\,\text{ms}$
- Zero-order Hold ကြောင့် ဖြစ်ပေါ်သော Effective Delay — ခန့်မှန်း $T_s/2 = 2.5\,\text{ms}$
- 10 Hz တွင် Phase Lag — $360 \times 10 \times 0.0025 \approx 9^\circ$
- 20 Hz တွင် Phase Lag — $360 \times 20 \times 0.0025 \approx 18^\circ$

ထို Phase Lag သည် Computation Time, Sensor Filter, Communication Latency နှင့် Jitter တို့ ထပ်တိုးလာလျှင် ပိုကြီးလာမည်။ ထို့ကြောင့် 200 Hz သည် 10–20 Hz အောက် Bandwidth ရှိသော System များအတွက်သာ သင့်တော်သည်။

### $\color{cyan}{\text{PC မှ 200 Hz နဲ့ Command ပို့ခြင်းနှင့် နှိုင်းယှဉ်ခြင်း}}$

Q2/Q3 အရ 115200 baud နဲ့ `PC_DATA` (32 bytes) ကို 200 Hz နဲ့ ပို့လျှင် Wire Time 2.778 ms ဖြစ်ပြီး 5 ms ထဲ ဆံ့သော်လည်း PC OS/USB Latency နှင့် Jitter ကြောင့် Command တစ်ခါတစ်ရံ Deadline ကျော်နိုင်သည်။ ထို့ကြောင့် —

- **Mobile Robot / ရေအောက် UAV** — PC က Outer Setpoint ကို 20–50 Hz သို့မဟုတ် 200 Hz ပို့ပြီး MCU က Inner Velocity Loop ကို 200 Hz–1 kHz နဲ့ သီးခြား Close လုပ်ခြင်းက ပိုသင့်တော်သည်။ Command မရောက်လျှင် နောက်ဆုံး Command ကို သုံးခြင်း သို့မဟုတ် Failsafe Timeout သတ်မှတ်ထားရမည်။
- **Drone** — Inner Stabilization Loop ကို PC Link ပေါ် မမှီဘဲ Onboard MCU/Flight Controller ပေါ်တွင် 500 Hz–1 kHz+ နဲ့ Run ရမည်။ PC က Mission/Position Setpoint ကိုသာ ပို့ရမည်။

> အတိုချုပ် — **Mobile Robot ၏ သာမန် Wheel Velocity Loop နှင့် ရေအောက် UAV တို့အတွက် 200 Hz လုံလောက်သည်**။ **Drone ၏ Attitude Rate Inner Loop နှင့် Balancing Robot တို့အတွက် 200 Hz မလုံလောက်ပါ**။ Drone တွင် 200 Hz ကို Outer Loop အတွက်သာ သုံးနိုင်ပြီး Inner Loop ကို 500 Hz–1 kHz+ ဖြင့် Onboard မှ Run ရမည်။