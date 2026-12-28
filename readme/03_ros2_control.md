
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

References:

- [raw.md](../raw.md) — Control Loop Design အခြေခံ မှတ်စုများ
