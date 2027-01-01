# $\color{#00c853}{\text{Control Loop Design — အခြေခံ အကျဉ်းချုပ်}}$

## $\color{red}{\text{Control Loop ဖွဲ့စည်းပုံ}}$

Control Loop တစ်ခုတွင် Reference, Controller, Plant, Sensor နှင့် Feedback ဟူသော Component ငါးခု ပါဝင်သည်။

```mermaid
flowchart LR
    SP["Reference / Setpoint<br/>r(t)"]:::ref
    SUM(("Σ")):::sum
    CTRL["Controller<br/>PID / LQR / MPC"]:::ctrl
    PLANT["Plant<br/>Motor / Robot<br/>G(s)"]:::plant
    OUT["Output<br/>y(t)"]:::out
    SENS["Sensor<br/>Encoder"]:::sensor

    SP --> SUM
    SUM -->|"Error e(t)"| CTRL
    CTRL -->|"Command u(t)"| PLANT
    PLANT --> OUT
    OUT --> SENS
    SENS -->|"Feedback"| SUM

    classDef ref fill:#E8E9F4,stroke:#3B3A8C,color:#242220,stroke-width:2px
    classDef sum fill:#FEFEFE,stroke:#242220,color:#242220,stroke-width:2px
    classDef ctrl fill:#C2C3FF,stroke:#2B2579,color:#2B2579,stroke-width:2px
    classDef plant fill:#FFD9C7,stroke:#FC532B,color:#242220,stroke-width:2px
    classDef out fill:#DDF3D5,stroke:#2E7D32,color:#242220,stroke-width:2px
    classDef sensor fill:#D6ECF7,stroke:#1565C0,color:#242220,stroke-width:2px
```

| Component | တာဝန် |
| --- | --- |
| Reference / Setpoint | လိုချင်သော Target Value |
| Controller | Error ကို တွက်ချက်ပြီး Control Command ထုတ်ပေးသည် |
| Plant | ထိန်းချုပ်ရမည့် Physical System |
| Sensor | System ၏ လက်ရှိအခြေအနေကို တိုင်းတာသည် |
| Feedback | တိုင်းတာထားသော Value ကို Controller ဆီ ပြန်ပို့သည် |

## $\color{red}{\text{Multi-rate Control Architecture}}$

Robot တစ်ခုတွင် Loop တစ်ခုတည်းမဟုတ်ဘဲ Frequency မတူညီသော Loop များ အဆင့်ဆင့် အလုပ်လုပ်ကြသည်။

```mermaid
flowchart TB
    NAV["Navigation / Path Planning<br/>5–20 Hz"]:::nav
    MOT["Motion Controller<br/>20–100 Hz"]:::motion
    MC["Motor Controller<br/>100–1000 Hz"]:::motor
    PL["Physical Plant<br/>Motor · gearbox · wheels"]:::plant

    NAV -->|"velocity / trajectory command"| MOT
    MOT -->|"wheel velocity command"| MC
    MC -->|"torque / PWM"| PL
    PL -.->|"encoder feedback"| MC

    classDef nav fill:#E8E9F4,stroke:#3B3A8C,color:#242220,stroke-width:2px
    classDef motion fill:#C2C3FF,stroke:#2B2579,color:#2B2579,stroke-width:2px
    classDef motor fill:#FFD9C7,stroke:#FC532B,color:#242220,stroke-width:2px
    classDef plant fill:#DDF3D5,stroke:#2E7D32,color:#242220,stroke-width:2px
```

| Control Layer | Example Frequency | တာဝန် |
| --- | --- | --- |
| Navigation / Path Planning | 5–20 Hz | Velocity သို့မဟုတ် trajectory command ထုတ်ခြင်း |
| Motion Controller | 20–100 Hz | လှုပ်ရှားမှုကို wheel velocity များအဖြစ် ပြောင်းခြင်း |
| Motor Controller | 100–1000 Hz | Wheel velocity / torque control |
| Physical Plant | — | Motor, gearbox, wheels နှင့် robot body |

Frequency မတူရခြင်းမှာ Dynamic Response နှင့် Control Objective မတူသောကြောင့် ဖြစ်သည်။ Motor velocity သည် အလျင်မြန်ဆုံး၊ Robot motion က နှေးပြီး Navigation က ပိုကြီးသော Spatial Scale ဖြင့် အလုပ်လုပ်သည်။ ထို့ကြောင့် Navigation ကို 1 kHz ဖြင့် Run ရန် မလိုအပ်သလို Motor Controller ကို 5 Hz ဖြင့် Run ရန်လည်း မသင့်တော်ပါ။

## $\color{red}{\text{Sampling Time နှင့် Control Frequency}}$

Sampling Time $T_s$ နှင့် Sampling Frequency $f_s$ ဆက်နွယ်မှုမှာ —

$$
f_s = \frac{1}{T_s}
$$

| Sampling Time | Sampling Frequency |
| --- | --- |
| 10 ms | 100 Hz |
| 5 ms | 200 Hz |
| 2 ms | 500 Hz |
| 1 ms | 1000 Hz |

Motor ကဲ့သို့ First-order Plant ၏ Transfer Function မှာ $G(s)=\dfrac{K}{\tau s+1}$ ဖြစ်သည်။ Initial Design Guideline များမှာ —

$$
T_s \leq \frac{\tau}{10}
\qquad\text{နှင့်}\qquad
f_s \geq 10 \sim 20 \times f_{BW}
$$

ဥပမာ $\tau = 0.05\,\text{s}$ ဖြစ်လျှင် $T_s \leq 5\,\text{ms}$ ဖြစ်သဖြင့် $f_s \geq 100 \sim 200\,\text{Hz}$ ကို Initial Design Range အဖြစ် စဉ်းစားနိုင်သည်။ လက်ရှိ firmware Version 4 နှင့် `controller_manager` သည် **100 Hz** ($T_s = 10\,\text{ms}$) ဖြင့် run သည်။ ဤအချိုးများသည် Universal Rule မဟုတ်ဘဲ Closed-loop Bandwidth, Phase Margin, Delay နှင့် Computational Constraints များကိုပါ စစ်ဆေးရသည်။

### $\color{cyan}{\text{Control Bandwidth ကို Motor ဥပမာဖြင့် ရှင်းလင်းခြင်း}}$

Control Bandwidth $f_{BW}$ ဆိုသည်မှာ Closed-loop System ၏ Response သည် DC Gain ရဲ့ $1/\sqrt{2} \approx 0.707$ (−3 dB) အထိ ကျဆင်းသွားသော Frequency ဖြစ်သည်။ ဆိုလိုသည်မှာ ထို Frequency အောက်ရှိ Command ပြောင်းလဲမှုများကို ကောင်းစွာ လိုက်နိုင်ပြီး ထိုအထက်တွင် Response ပမာဏ လျော့နည်းလာပြီး Phase Lag များလာမည် ဖြစ်သည်။

Motor Velocity Control တစ်ခုတွင် $f_{BW} = 10\,\text{Hz}$ ဟု သတ်မှတ်ထားသည်ဆိုပါစို့ —

- 10 Hz အောက် Velocity Command ပြောင်းလဲမှုများကို တိကျစွာ လိုက်နိုင်သည်
- 10 Hz Sinusoidal Command တွင် Output ပမာဏသည် ခိုင်းထားသည့်ပမာဏ၏ 70.7% ခန့်သာ ရပြီး Phase Lag ≈ 45° ရှိမည်
- 10 Hz အထက် မြန်သော Command များတွင် Output ပိုမိုကျဆင်းပြီး Lag ပိုများလာသဖြင့် Tracking မကောင်းတော့ပါ

First-order Closed-loop ဟု ခန့်မှန်းလျှင် Time Constant နှင့် Step Response များမှာ —

$$
\tau_{cl} \approx \frac{1}{2\pi f_{BW}} = \frac{1}{2\pi \times 10} \approx 15.9\,\text{ms}
$$

- Step Command 0 → 1 m/s တွင် 63% (0.63 m/s) ကို ~16 ms အတွင်း ရောက်မည်
- 90% (0.9 m/s) ကို $2.2\tau_{cl} \approx 35\,\text{ms}$ အတွင်း ရောက်မည်

ထို $f_{BW} = 10\,\text{Hz}$ အတွက် Sampling Frequency ကို Guideline အရ —

$$
f_s \geq 10 \sim 20 \times f_{BW} = 100 \sim 200\,\text{Hz}
$$

ဟု ရသည်။ လက်ရှိ design ဖြစ်သော $f_s = 100\,\text{Hz}$ ($T_s = 10\,\text{ms}$) ရွေးလျှင် 10 Hz ရဲ့ တစ်ပတ် (100 ms) အတွင်း Control Calculation 10 ကြိမ် ရနိုင်သည်။ $f_s = 100\,\text{Hz}$ သည် Motor ရဲ့ Response Bandwidth ကို 100 Hz ဖြစ်စေခြင်းမဟုတ်ဘဲ $f_{BW} = 5 \sim 10\,\text{Hz}$ ကို အကောင်အထည်ဖော်နိုင်ရန် လုံလောက်သော Sampling ဖြစ်စေခြင်းသာ ဖြစ်သည်။

| အချက် | Motor ဥပမာ တန်ဖိုး |
| --- | --- |
| Closed-loop Bandwidth $f_{BW}$ | 10 Hz |
| Closed-loop Time Constant $\tau_{cl}$ | ≈ 15.9 ms |
| 63% / 90% Rise Time | ≈ 16 ms / ≈ 35 ms |
| လိုအပ်သော Sampling Frequency | 100–200 Hz |
| ရွေးချယ်သည့် $f_s$ / $T_s$ (current design) | 100 Hz / 10 ms |
| 10 Hz တစ်ပတ်အတွင်း Control Update | 10 ကြိမ် |

> မှတ်ချက် — $\tau = 0.05\,\text{s}$ ရှိသော Motor ၏ Open-loop Bandwidth သည် $1/(2\pi\tau) \approx 3.2\,\text{Hz}$ ခန့်ဖြစ်သည်။ Feedback ဖြင့် Closed-loop Bandwidth ကို 10 Hz အထိ တင်နိုင်သော်လည်း Actuator စွမ်းရည်၊ Delay၊ Stability နှင့် Noise များကို မဖြစ်မနေ စစ်ဆေးရမည်။

## $\color{red}{\text{Q1. Main Loop 100 Hz သည် Sampling Frequency ဟုတ်ပါသလား}}$

**ဖြေ —** STM32F4 Main Loop ကို 100 Hz ($T_s = 10\,\text{ms}$) ဖြင့် Run ပြီး တစ်ကြိမ်စီတွင် Sensor/Encoder ဖတ်ခြင်း၊ Motor Command တွက်ချက်ခြင်း၊ Actuator သို့ ရေးခြင်းတို့ကို လုပ်ဆောင်လျှင် ထို Control Loop ၏ Sampling Frequency သည် $f_s = 100\,\text{Hz}$ ဖြစ်သည်။ ဆိုလိုသည်မှာ Main Loop Rate နှင့် Control Sampling Frequency သည် တစ်ခုတည်း ဖြစ်သည်။

သို့သော် Main Loop တစ်ခုတည်းထဲတွင် အလုပ်များစွာ လုပ်ဆောင်နေသဖြင့် အောက်ပါအချက်များကို ခွဲခြားရမည် —

| အလုပ် / Signal | Rate | Sampling Frequency ဟုတ်သလား |
| --- | --- | --- |
| Motor Control Loop (Sensor ဖတ် + Command တွက် + PWM ရေး) | 100 Hz ($T_s = 10\,\text{ms}$) | ဟုတ်သည် — Control Loop ၏ $f_s$ ဖြစ်သည် |
| PC Communication (UART Packet ပို့/လက်) | 100 Hz nominal | Packet Update Rate ဖြစ်သည်; Baud Rate သည် Data Rate ဖြစ်ပြီး $f_s$ မဟုတ်ပါ |
| Sensor တစ်ခုကို Loop တစ်ကြိမ်လျှင် ဖတ် | 100 Hz | ဟုတ်သည် — ထို Sensor ၏ Sample Rate ဖြစ်သည် |
| Sensor တစ်ခုကို Loop 10 ကြိမ်လျှင် တစ်ကြိမ်ဖတ် | 10 Hz | ဟုတ်သည် — ထို Sensor ၏ $f_s$ က 10 Hz ဖြစ်သည် |
| Timer Interrupt ဖြင့် သီးခြား ဖတ်/တွက် | ဥပမာ 1 kHz | ဟုတ်သည် — ထို Interrupt-driven Loop ၏ $f_s$ ဖြစ်သည် |
| PWM Carrier | ဥပမာ 20 kHz | မဟုတ်ပါ — PWM Frequency သာဖြစ်ပြီး Control Update က 100 Hz ဖြစ်နေဆဲ |

ထို့ကြောင့် —

- **Main Loop 100 Hz** သည် သင့် STM32F4 ရဲ့ အဓိက Control Loop Sampling Frequency ဖြစ်သည်။
- ဒါပေမဲ့ Loop ထဲက Sensor တစ်ခုချင်းစီနှင့် Communication ရဲ့ Update Rate သည် ၎င်းတို့ကို အမှန်တကယ် မည်မျှ မကြာခဏ ဖတ်/ပို့သည်ကို ကြည့်ရမည်။ အားလုံးကို 100 Hz ဟု အလွယ်တကူ မသတ်မှတ်သင့်ပါ။
- UART Baud Rate (လက်ရှိ 460800) နှင့် PWM Frequency တို့သည် Sampling Frequency မဟုတ်ပါ။

### $\color{cyan}{\text{100 Hz နဲ့ လုံလောက်ပါသလား}}$

100 Hz သည် $T_s = 10\,\text{ms}$ ဖြစ်သဖြင့် Guideline $f_s \geq 10 \sim 20 \times f_{BW}$ အရ ထိန်းချုပ်နိုင်သော Bandwidth မှာ —

$$
f_{BW} \leq \frac{f_s}{20} \sim \frac{f_s}{10} = 5 \sim 10\,\text{Hz}
$$

ခန့်သာ ဖြစ်သည်။ ထို့ကြောင့် Motor Time Constant $\tau = 0.05\,\text{s}$ ရှိသော Motor အတွက် $T_s \leq \tau/10 = 5\,\text{ms}$ ($f_s \geq 200\,\text{Hz}$) လိုအပ်သဖြင့် 100 Hz သည် နည်းနိုင်သည်။ 100 Hz နဲ့ လုံလောက်မလားဆိုတာ Motor Bandwidth၊ Delay၊ Jitter နှင့် CPU Load ကို တိုင်းတာပြီး ဆုံးဖြတ်ရမည်။

> အရေးကြီးချက် — Main Loop ထဲတွင် UART ဖတ်ခြင်း/စောင့်ခြင်း၊ အခြား Sensor များ ဖတ်ခြင်းတို့ကြောင့် Loop Time သည် 10 ms ထက် ကျော်လွန်နိုင်သည်။ ထိုအခါ Nominal 100 Hz ဖြစ်သော်လည်း Effective Sampling Frequency နည်းသွားပြီး Timing Jitter ဖြစ်နိုင်သည်။

## $\color{red}{\text{Q2. mcu ရဲ့ loop ထဲက တွက်ချက်ချိန် ကို ဘယ်လို ခေါ်သင့်သလဲ}}$

**ဖြေ —** Algorithm အားလုံး တွက်ချက်ပြီး Command ထုတ်ပေးသည့် အချိန် 60 µs ကို **Task Execution Time** သို့မဟုတ် **Computation Time (Processing Time)** ဟု ခေါ်သည်။ အခြေအနေအလိုက် သင့်တော်သော အမည်များမှာ —

| အခြေအနေ | သင့်တော်သော အမည် |
| --- | --- |
| Code တွက်ချက်မှုချည်း ကြာချိန် | Computation Time / Execution Time (C) |
| တစ်ကြိမ် အတွက် ပျမ်းမျှ တိုင်းတာချက် | Average Execution Time |
| အဆိုးဆုံးအခြေအနေ (အကြီးဆုံး) ကြာချိန် | Worst-Case Execution Time (WCET) |
| Sensor ဖတ်ချိန်မှ Command ထွက်ချိန်အထိ စုစုပေါင်း | Control Latency / Input-to-Output Latency |
| တွက်ချက်မှု + ပို့ဆောင်မှု စုစုပေါင်း | End-to-End Latency / Response Time |
| Command ကို Wire ပေါ် အပြီးပို့ချိန် | Transmission Time (TX Time) |

သင့်ရဲ့ 60 µs ဟာ "တွက်ချက် + ပို့ဆောင်" လို့ ဆိုထားတာကြောင့် ပို့ဆောင်မှုကို Wire ပေါ် အပြီးပို့တဲ့အထိ ဆိုလိုတာလား၊ ဒါမှမဟုတ် Send Function/DMA စတင်ခေါ်တဲ့အထိသာ ဆိုလိုတာလား ခွဲကြည့်ရမည်။

- 460800 baud UART နဲ့ Protocol 2 sequential exchange (104 B = PC 32 B + MCU 72 B) ပို့ဖို့ Transmission Time က $2.257\,\text{ms}$ ကြာသဖြင့် 60 µs ထဲ မပါဝင်နိုင်ပါ။
- ထို့ကြောင့် 60 µs သည် Computation Time (သို့) Send/DMA စတင်သည့်အထိ Latency ဖြစ်နိုင်သည်။

### $\color{cyan}{\text{100 Hz Loop နှင့် နှိုင်းယှဉ်ခြင်း}}$

- Loop Period / Deadline — $T_s = 10\,\text{ms} = 10000\,\text{µs}$
- Task Execution Time — $C = 60\,\text{µs}$
- CPU Utilization — $U = C/T_s = 60/10000 = 0.006 = 0.6\%$
- Slack Time — $T_s - C = 9.94\,\text{ms}$

Sampling rate $200\,\text{Hz}$ ($T_s = 5\,\text{ms}$) ဖြစ်လျှင် $U = 60/5000 = 1.2\%$ ဖြစ်မည် (လက်ရှိ 100 Hz မဟုတ်ပါ)။ ထို့ကြောင့် 60 µs သည် **Sampling Time မဟုတ်ပါ**၊ **Sampling Frequency လည်း မဟုတ်ပါ**။ ၎င်းသည် Control Task ၏ Execution Time သာဖြစ်ပြီး 100 Hz Loop အတွက် အချိန်အများကြီး ကျန်နေသေးသည်။ အဆိုးဆုံးကြာချိန် (WCET) နှင့် Timing Jitter ကိုပါ တိုင်းတာထားသင့်သည်။

## $\color{red}{\text{Q3. Data Sheet မရှိဘဲ Bandwidth Frequency ကို ဘယ်လိုတွက်မလဲ}}$

**ဖြေ —** Data Sheet နဲ့ Transfer Function မရှိရင် Bandwidth Frequency ကို တွက်ချက်လို့မရပါ၊ **လက်တွေ့ တိုင်းတာ (System Identification) လုပ်ရမည်**။ မော်တာရဲ့ Bandwidth သည် Motor တစ်ခုတည်းရဲ့ ဂုဏ်သတ္တိမဟုတ်ဘဲ Controller Tuning၊ Sampling Time၊ Delay၊ Sensor နှင့် Load ပေါ်မူတည်သောကြောင့် Closed-loop အခြေအနေမှာ တိုင်းတာရမည်။

![Step Response နှင့် Sine Sweep Bandwidth တိုင်းတာပုံ](../images/control_bandwidth_measurement.png)

*ပုံ — (ဘယ်) Step Response မှ Time Constant နှင့် Rise Time ဖတ်ခြင်း၊ (ညာ) Sine Sweep မှ −3 dB Bandwidth ရှာခြင်း*

### $\color{cyan}{\text{မော်တာ Plant Bandwidth ကို Step Test ဖြင့် ခန့်မှန်းခြင်း}}$

1. မော်တာကို သေးငယ်သော Step Command (ဥပမာ PWM 10–20%) ပေးပါ။
2. Encoder Output ကို Timer/DMA ဖြင့် အမြန်ဆုံး Log ယူပါ (ဥပမာ 1 kHz သို့မဟုတ် 10 kHz)။
3. Response ကို ကြည့်ပြီး အောက်ပါတို့ကို ရှာပါ —
   - Final Value ၏ 63.2% ရောက်ချိန် = Time Constant $\tau$
   - 10% → 90% ရောက်ချိန် = Rise Time $t_r$
   - Command ပေးချိန်နှင့် Response စတင်ချိန် ကွာဟမှု = Dead Time $L$

First-order ဟု ခန့်မှန်းနိုင်လျှင် Open-loop Bandwidth မှာ —

$$
f_{BW} \approx \frac{1}{2\pi \tau}
$$

သို့မဟုတ် Rise Time မှ —

$$
f_{BW} \approx \frac{0.35}{t_r}
$$

ဥပမာ $\tau = 0.05\,\text{s}$ ရလျှင် $f_{BW} \approx 1/(2\pi \times 0.05) \approx 3.2\,\text{Hz}$ ဖြစ်သည်။

### $\color{cyan}{\text{Closed-loop Bandwidth ကို Sine Sweep ဖြင့် တိုင်းတာခြင်း}}$

1. Closed-loop Controller ဖွင့်ထားပြီး Reference ကို သေးငယ်သော Sine Command များ (ဥပမာ 1 Hz, 2 Hz, 5 Hz, 10 Hz, ...) ဖြင့် ပေးပါ။
2. Frequency တစ်ခုစီမှာ Output Amplitude နှင့် Input နှင့် Output ကြား Phase Lag ကို တိုင်းပါ။
3. Output Amplitude သည် Low-frequency Gain ရဲ့ $0.707$ (−3 dB) အထိ ကျဆင်းသွားသော Frequency သည် Closed-loop Bandwidth ဖြစ်သည်။ ထို Frequency တွင် Phase Lag ≈ 45° (First-order) ခန့် ရှိမည်။

### $\color{cyan}{\text{နည်းလမ်းများ နှိုင်းယှဉ်ခြင်း}}$

| နည်းလမ်း | လုပ်ပုံ | ရရှိသောအချက် |
| --- | --- | --- |
| Step Response | သေးငယ်သော Step ပေး၍ Log ယူ | $\tau$, $t_r$, $L$ → $f_{BW}$ ခန့်မှန်းချက် |
| Sine Sweep | Frequency တစ်ခုစီ Sine ပေး၍ Gain/Phase တိုင်း | တိုက်ရိုက် −3 dB Bandwidth |
| Chirp / PRBS + FFT | Broadband Signal ပေး၍ FRF တွက် | Bode Plot အပြည့်အစုံ |
| Closed-loop Tuning | Gain တဖြည်းဖြည်းတင်ပြီး Oscillation စစ် | Stability Margin နှင့် ရနိုင်သော Bandwidth |

### $\color{cyan}{\text{လက်တွေ့ စစ်ဆေးရမည့်အချက်များ}}$

- Logging Rate သည် စမ်းသပ်မည့် Frequency ထက် အနည်းဆုံး 10–20 ဆ မြန်ရမည်။
- Encoder Resolution နိမ့်လျှင် အမြန်နှုန်းတွက်ချက်ရာတွင် Quantization Noise များနိုင်သဖြင့် Filter ဂရုတစိုက်သုံးပါ။
- PWM Frequency, Current Loop, Sampling Time (ဥပမာ 100 Hz) နှင့် Dead Time တို့က ရနိုင်သော Bandwidth ကို ကန့်သတ်သည်။
- Load, ဘက်ထရီ Voltage နှင့် အပူချိန် ပြောင်းလဲမှုများကို ထည့်စဉ်းစားပါ။
- Bandwidth သည် တင်းကျပ်သော Cut-off မဟုတ်ပါ။ ၎င်းအထက် Frequency များတွင် Response ပမာဏ လျော့နည်းပြီး Lag များလာသော်လည်း လုံးဝတုံ့ပြန်မှုမရှိခြင်းမဟုတ်ပါ။

## $\color{red}{\text{Q4. PID ပြောင်းလျှင် Bandwidth ပြောင်းနိုင်ပါသလား}}$

**ဖြေ —** ပြောင်းနိုင်ပါသည်။ Closed-loop Bandwidth သည် Motor တစ်ခုတည်းရဲ့ ဂုဏ်သတ္တိမဟုတ်ဘဲ Controller အမျိုးအစား (P/PI/PD/PID)၊ Gain များ၊ Filter နှင့် Tuning ပေါ်မူတည်သည်။ သို့သော် PID ဘယ်လိုပြောင်းပြောင်း Bandwidth ကို အကန့်အသတ်မရှိ တင်လို့မရပါ။

### $\color{cyan}{\text{PID အမျိုးအစားနှင့် Bandwidth}}$

| Controller | Bandwidth အပေါ် သက်ရောက်မှု |
| --- | --- |
| P | Gain တင်လျှင် Crossover Frequency နှင့် Bandwidth တက်လာသည်။ သို့သော် Phase Margin လျော့ပြီး Oscillation ဖြစ်လာနိုင်သည် |
| PI | Integral က Low-frequency Error ကို ဖယ်ရှားပြီး Low-frequency Disturbance Rejection ကောင်းစေသည်။ Crossover ဝန်းကျင်တွင် Phase Lag ထပ်တိုးစေသဖြင့် Bandwidth ကို အလိုအလျောက် မတင်ပေးပါ |
| PD | Derivative က Phase Lead ပေးသဖြင့် Phase Margin တိုးပြီး Bandwidth ပိုတင်နိုင်သည်။ Sensor Noise ကို ချဲ့ပေးသဖြင့် Derivative Filter လိုအပ်သည် |
| PID | PI နှင့် Filtered D ကို ပေါင်းစပ်ထားသဖြင့် Error နှင့် Phase Margin ကို ချိန်ညှိနိုင်သည်။ Tuning ပေါ်မူတည်၍ Bandwidth ပြောင်းနိုင်သည် |

Feedforward သို့မဟုတ် 2-DOF Controller သည် Reference Tracking ကို ပိုကောင်းစေနိုင်သော်လည်း Feedback Bandwidth နှင့် Physical Limits ကို မကျော်လွှားနိုင်ပါ။

### $\color{cyan}{\text{Open-loop Bandwidth ထက် ကျော်နိုင်ပါသလား}}$

ကျော်နိုင်ပါသည်။ Feedback သည် Closed-loop Bandwidth ကို Plant ရဲ့ Open-loop Bandwidth ထက် တင်ပေးနိုင်သည်။ ဥပမာ $\tau = 0.05\,\text{s}$ Motor ၏ Open-loop Bandwidth သည် ≈ 3.2 Hz ဖြစ်သော်လည်း Controller ကောင်းကောင်းဖြင့် 10 Hz ခန့်အထိ တင်နိုင်သည်။ သို့သော် အောက်ပါအချက်များက ကန့်သတ်သည် —

| ကန့်သတ်ချက် | အဓိပ္ပာယ် |
| --- | --- |
| Sampling Frequency | Guideline $f_s \geq 10 \sim 20 \times f_{BW}$။ 100 Hz Loop ဆိုရင် လက်တွေ့ Bandwidth ≈ 5–10 Hz သာ ယုံကြည်စိတ်ချနိုင်သည် |
| Loop Delay / Dead Time $L$ | Delay က Phase Lag ဖြစ်စေသည်။ $\phi_{delay} = 2\pi f L$ ဖြစ်သဖြင့် $f_{BW}$ ကို $1/L$ နှင့် နှိုင်းယှဉ်၍ မြင့်လွန်းလို့မရပါ |
| Actuator Saturation | PWM/Current Limit၊ Max Torque နှင့် Max Speed ကြောင့် ကြီးမားသော Command များကို လိုက်နိုင်မည်မဟုတ်ပါ |
| Sensor Noise / Resolution | Encoder Quantization နှင့် Noise များကို Derivative က ချဲ့ပေးသဖြင့် Bandwidth တင်လျှင် ပိုဆိုးလာနိုင်သည် |
| Resonance / RHP Zero | Mechanical Resonance သို့မဟုတ် Right-half-plane Zero ရှိလျှင် Bandwidth ကို ထို Frequency အောက် သိသိသာသာ ကန့်သတ်ရသည် |

ထို့ကြောင့် PID ပြောင်းလို့ Bandwidth တင်နိုင်သည်မှာ မှန်သော်လည်း Sampling Time, Delay, Saturation, Noise နှင့် Mechanical Limits ကို မကျော်နိုင်ပါ။

### $\color{cyan}{\text{Bandwidth ထက် မြန်သော Command ပို့သင့်ပါသလား}}$

Tracking အတွက် **မသင့်တော်ပါ**။ Bandwidth $f_{BW}$ အထက် Frequency ရှိသော Command များတွင် Output ပမာဏ လျော့နည်းပြီး Phase Lag များလာသဖြင့် Tracking Error ကြီးလာမည်။ ထို့အပြင် Controller က လိုက်နိုင်ရန် ကြိုးစားသဖြင့် Actuator Saturation၊ Integrator Windup၊ အပူတက်ခြင်းနှင့် Mechanical Stress ဖြစ်နိုင်သည်။

သို့သော် **Command Update Rate** ($f_s = 100\,\text{Hz}$) နှင့် **Command Waveform ၏ Frequency** ကို ခွဲခြားပါ —

- 100 Hz နဲ့ Command အသစ် ပို့နိုင်သည်။ ဒါပေမဲ့ Command လှုပ်ရှားမှုရဲ့ Frequency Content သည် $f_{BW}$ အောက် (လက်တွေ့ ≈ 0.5–1 × $f_{BW}$) ဖြစ်အောင် Trajectory ကို Smooth လုပ်သင့်သည်။
- 5–10 Hz Bandwidth ရှိသော Motor ကို 50 Hz Square Wave မျှော်လင့်ချက်ဖြင့် မခိုင်းသင့်ပါ။
- ပိုမြန်သော Response လိုချင်လျှင် Bandwidth ကို တင်ရန် Sampling Time လျှော့ခြင်း၊ Delay လျှော့ခြင်း၊ Current Loop မြှင့်ခြင်း၊ Controller Tuning ပြင်ခြင်းနှင့် Trajectory ကို Slew/Acceleration Limit ထားခြင်းတို့ လုပ်ရမည်။ Gain ကို မျက်စိမှိတ်တင်ခြင်းသည် မကူညီပါ။

| မေးခွန်း | အတိုချုပ် အဖြေ |
| --- | --- |
| PID ပြောင်းလျှင် $f_{BW}$ ပြောင်းနိုင်သလား | ပြောင်းနိုင်သည် — Gain၊ Structure နှင့် Tuning ပေါ်မူတည်သည် |
| Open-loop Bandwidth ထက် ကျော်နိုင်သလား | ကျော်နိုင်သည် — Feedback ဖြင့် တင်နိုင်သည်၊ Limit ရှိသည် |
| အဓိက Limit များ | Sampling Time၊ Delay၊ Saturation၊ Noise၊ Resonance / RHP Zero |
| $f_{BW}$ ထက် မြန်သော Command ပို့သင့်သလား | Tracking အတွက် မသင့်တော်ပါ — Attenuation နှင့် Phase Lag ကြောင့် Error ကြီးမည် |
| 100 Hz Loop မှာ လက်တွေ့ $f_{BW}$ | ≈ 5–10 Hz (Guideline 10–20×) |

## $\color{red}{\text{Q5. Sampling Frequency ကို 20 ဆ ယူထားတာ ဘာကြောင့်လဲ}}$

**ဖြေ —** အဓိကအကြောင်းရင်းက Motor ကို Bandwidth ထက် မြန်မြန် မောင်းခိုင်းဖို့ မဟုတ်ပါ။ Motor ရဲ့ Response ကို $f_{BW}$ အတိုင်း ထားပြီး Digital Controller ကို Continuous Controller နှင့် အနီးစပ်ဆုံး အလုပ်လုပ်နိုင်အောင်၊ Delay နှင့် Phase Lag နည်းအောင်၊ Response တစ်ခုမပြီးမီ Control Update များစွာ လုပ်နိုင်အောင် Sampling Frequency ကို မြင့်ထားခြင်း ဖြစ်သည်။

### $\color{cyan}{\text{အဓိက အကြောင်းရင်းများ}}$

1. **Digital Delay နှင့် Phase Lag လျှော့ချရန်**
   - Zero-Order Hold (ZOH) က Frequency $f$ တွင် ခန့်မှန်း Phase Lag $\approx \pi f T_s$ ဖြစ်စေသည်
   - Control Calculation နှင့် PWM Update ကြောင့် နောက်ထပ် Sample တစ်ခုစာ Delay ထပ်ရနိုင်သည်
   - $f_s = 20 f_{BW}$ ဆိုလျှင် တစ်ပတ်လျှင် Control Update 20 ကြိမ်ရသဖြင့် ထို Lag သေးငယ်ပြီး Phase Margin ကို များစွာမလျော့စေပါ
   - $f_s = 10 f_{BW}$ သာ ဆိုလျှင် Lag ပိုကြီးလာပြီး Bandwidth တင်နိုင်မှု လျော့နိုင်သည်

2. **Response တစ်ခုမပြီးမီ Update များစွာ ရရှိရန်**
   - Motor Response Time Constant $\tau_{cl}$ သို့မဟုတ် Rise Time အတွင်း Control Update 10–20 ကြိမ်ခန့် ရရှိသည်
   - ဥပမာ $f_{BW} = 5\,\text{Hz}$ ဆိုလျှင် တစ်ပတ် 200 ms ဖြစ်ပြီး $f_s = 100\,\text{Hz}$ မှာ Update 20 ကြိမ် ရသည်
   - ထို့ကြောင့် Error ဖြစ်ပေါ်လာသည့်အခါ Motor Response မပြီးဆုံးမီ Controller က ထပ်ခါတလဲလဲ တွက်ချက်ပြီး ပြုပြင်နိုင်သည်

3. **Discrete Controller ကို Continuous Design နှင့် နီးစေရန်**
   - Sampling နည်းလွန်းလျှင် Digital PID ၏ Derivative/Integral Approximation နှင့် Output Resolution မကောင်းဖြစ်နိုင်သည်
   - Quantization, Jitter နှင့် Limit Cycle များ ဖြစ်နိုင်သည်
   - Update များလျှင် Command ကို ချောမွေ့စွာ ပြောင်းနိုင်ပြီး Controller ရဲ့ လုပ်ဆောင်ချက် ပိုတည်ငြိမ်သည်

4. **Command Frequency နှင့် Update Rate မတူခြင်း**
   - Command Waveform ၏ Frequency သည် $f_{BW}$ အောက်တွင်သာ ထားသင့်သည်
   - သို့သော် Controller Update Rate $f_s$ သည် $10 \sim 20 \times f_{BW}$ ဖြစ်သင့်သည်
   - ဆိုလိုသည်မှာ Motor ကို 100 Hz ဖြင့် လှုပ်ရှားစေခြင်းမဟုတ်ဘဲ 5–10 Hz Response ကို 100 Hz Update ဖြင့် ထိန်းချုပ်ခြင်း ဖြစ်သည်

### $\color{cyan}{\text{Motor ဥပမာဖြင့် နှိုင်းယှဉ်ခြင်း}}$

$f_{BW} = 10\,\text{Hz}$ ရှိသော Motor အတွက် —

| အချက် | တန်ဖိုး |
| --- | --- |
| Motor Bandwidth | 10 Hz (တစ်ပတ် 100 ms) |
| လိုအပ်သော Sampling Frequency | 100–200 Hz |
| ရွေးချယ်သည့် Sampling Frequency (current design) | 100 Hz ($T_s = 10\,\text{ms}$) |
| 10 Hz တစ်ပတ်အတွင်း Update | 10 ကြိမ် |
| Motor ရဲ့ တကယ့် Response Bandwidth | 10 Hz အတိုင်းပဲ (100 Hz မဟုတ်) |

> မှတ်ချက် — $20\times$ သည် Universal Rule မဟုတ်ပါ။ Computation Delay နည်းပြီး Phase Margin လုံလောက်လျှင် $10\times$ ဖြင့်လည်း ရနိုင်သည်။ Sampling Frequency ကို မြှင့်ခြင်းက Motor Bandwidth ကို မြှင့်မပေးနိုင်ပါ။ Motor Bandwidth ကို တင်လိုလျှင် Controller Tuning, Delay လျှော့ချမှု၊ Current Loop နှင့် Hardware စွမ်းရည်ကို ကိုင်တွယ်ရမည်။

## $\color{red}{\text{Q6. First Order System ဆိုတာ ဘာလဲ}}$ 

**ဖြေ —** First-order system ဆိုသည်မှာ Plant/Dynamics ကို First-order Differential Equation (Pole တစ်ခု) ဖြင့် ဖော်ပြနိုင်သော System ဖြစ်သည်။ Transfer Function မှာ —

$$
G(s) = \frac{K}{\tau s + 1}
$$

ပုံမှန် Step Input ပေးလျှင် Response မှာ —

$$
y(t) = K\left(1 - e^{-t/\tau}\right)
$$

ဖြစ်သဖြင့် အောက်ပါလက္ခဏာများ ရှိသည် —

- $\tau$ (Time Constant) အချိန်တွင် Final Value ၏ **63.2%** ရောက်သည်
- $5\tau$ ခန့်တွင် Final Value ၏ 99.3% ရောက်ပြီး Steady State ဖြစ်သည်
- Overshoot မရှိဘဲ Monotonic တက်သွားသည်
- Bandwidth ကို $f_{BW} \approx \dfrac{1}{2\pi\tau}$ ဖြင့် တွက်နိုင်သည်

**အရေးကြီးချက် —** First-order သည် Position Control လား Velocity Control လားဆိုတာကို မဆိုလိုပါ။ ၎င်းသည် **Plant ရဲ့ Dynamic Model အမျိုးအစား** ကိုသာ ဆိုလိုသည်။

### $\color{cyan}{\text{Motor Velocity နှင့် Position ကွာခြားချက်}}$

| ထိန်းချုပ်သည့်အရာ | Plant Model | Order | Bandwidth တွက်ပုံ |
| --- | --- | --- | --- |
| Velocity (PWM/Voltage → Speed) — Inductance ကို လျစ်လျူရှုနိုင်လျှင် | $\dfrac{K}{\tau s+1}$ | First-order | $f_{BW} \approx \dfrac{1}{2\pi\tau}$ |
| Velocity — Inductance ပါထည့်လျှင် | $\dfrac{K}{(\tau_e s+1)(\tau_m s+1)}$ | Second-order | Sine Sweep / FRF ဖြင့် တိုင်း |
| Position (Voltage → Angle) | $\dfrac{K}{s(\tau s+1)}$ | Second-order (Integrator ပါ) | $\tau$ တစ်ခုတည်းဖြင့် မတွက်နိုင်ပါ |
| Current / Torque (Current Loop ပိတ်ထားလျှင်) | $\approx \dfrac{K}{\tau_e s+1}$ | First-order (မြန်သည်) | $f_{BW} \approx \dfrac{1}{2\pi\tau_e}$ |

Dynamics ကို ရှင်းလင်းရန် —

- **Motor Velocity** — Motor ကို PWM/Voltage ပေး၍ Angular Velocity $\omega$ ကို တိုင်းသည်။ Inductance နှင့် Current Loop သက်ရောက်မှုကို လျစ်လျူရှုနိုင်လျှင် Mechanical Inertia နှင့် Damping က ပုံသေရာမှာ $\tau_m \approx J/b$ ဖြစ်ပြီး $G_\omega(s) \approx \dfrac{K}{\tau_m s+1}$ ဖြစ်သည်။ ထို့ကြောင့် $\tau = 0.05\,\text{s}$ မှ $f_{BW} \approx 3.2\,\text{Hz}$ သည် **Velocity Response ၏ Open-loop Bandwidth** ဖြစ်သည်။ Question 3 ရဲ့ `.ino` Step Test က Velocity ကို တိုင်းတာသဖြင့် ဤ First-order Model နှင့် ကိုက်ညီသည်။
- **Motor Position** — Position သည် Velocity ကို Time Integrate လုပ်ထားခြင်းဖြစ်သည် ($\theta = \int \omega\,dt$)။ ထို့ကြောင့် Voltage မှ Position သို့ Transfer Function သည် $G_\theta(s) = \dfrac{K}{s(\tau s+1)}$ ဖြစ်ပြီး Order နှစ်ခုရှိသည်။ Position Step Response သည် S-shape ဖြစ်ပြီး Overshoot/Oscillation ဖြစ်နိုင်သဖြင့် $\tau$ တစ်ခုတည်းနှင့် $1/(2\pi\tau)$ မတွက်နိုင်ပါ။
- **Cascade Position Control** — လက်တွေ့ Robot Motor တွင် Inner Velocity Loop နှင့် Outer Position Loop ကို Cascade ဖြင့် ထိန်းချုပ်လေ့ရှိသည်။ Position Loop Bandwidth သည် Inner Velocity Loop Bandwidth ထက် များစွာနိမ့်ရမည် (Bandwidth Separation)။

### $\color{cyan}{\text{First-order ဟုတ် မဟုတ် စစ်ဆေးခြင်း}}$

Step Test ရလဒ်တွင် —

- Response သည် Monotonic ဖြစ်ပြီး Overshoot မရှိခြင်း
- $t_r = t_{90} - t_{10} \approx 2.2\tau$
- $t_{63} - t_{10} \approx 0.895\tau$
- Dead Time နှင့် Noise နည်းခြင်း

စသည့် အချက်များ ကိုက်ညီလျှင် First-order ဟု ခန့်မှန်းနိုင်သည်။ Overshoot/Oscillation ရှိလျှင် (ဥပမာ Underdamped Second-order) $\omega_n$ နှင့် $\zeta$ ပါသော Model သို့မဟုတ် Sine Sweep FRF ကို သုံးသင့်သည်။

> အတိုချုပ် — $f_{BW} = 1/(2\pi\tau)$ သည် **First-order Approximate Plant Model** အတွက် ဖြစ်ပြီး သင့် Motor Case မှာ **Velocity Response** ကို ဆိုလိုသည်။ Position Control သည် Integrator ပါသဖြင့် Second-order ဖြစ်ပြီး ဤ Formula တိုက်ရိုက် မသုံးနိုင်ပါ။

References:

- [raw.md](../raw.md) — Control Loop Design အခြေခံ မှတ်စုများ

[get_motor_bw_frequency.ino](arduino_sample/01_bw_frequency/get_motor_bw_freqency.ino)

