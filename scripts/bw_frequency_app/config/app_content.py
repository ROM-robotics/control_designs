"""Static application text content: checklist, tabs, formulas and placeholders."""

from __future__ import annotations

from typing import Dict, List, Tuple

# ======================= Checklist dialog text =======================

FIRST_ORDER_CHECKLIST_SECTIONS: List[Tuple[str, List[str]]] = [
    (
        "၁။ First-order Model ကိုက်ညီမှုရှိမရှိ အရင်စစ်ပါ",
        [
            "• Step Response သည် Monotonic ဖြစ်ပြီး Overshoot/Oscillation မရှိရပါ။",
            "• Sensor/Encoder Noise နည်းပြီး Dead Time သေးငယ်ရပါမည်။",
            "• .ino က နည်းလမ်းနှစ်ခုနဲ့ တွက်ပြီး နှိုင်းယှဉ်ထားသည် —",
            "    τ = (t63 − t10) / 0.89464",
            "    τ = tr / 2.1972   (where tr = t90 − t10)",
            "• နှစ်ခုကွာခြားမှု 20% ထက်ကြီးရင် WARNING: Estimates differ by >20% ထွက်လာမည်ဖြစ်ပြီး Response က First-order မဟုတ်နိုင်ပါ။ ထိုအခါ Sine Sweep/System Identification ကို သုံးရမည်။",
            "• ဤ Test သည် Motor Velocity Response (Open-loop) ရဲ့ τm ကို တိုင်းတာခြင်းဖြစ်သည်။ Position Control ရဲ့ τ မဟုတ်ပါ။ Inductance/Current Loop သက်ရောက်မှု များနေရင် First-order ခန့်မှန်းချက် မတိကျနိုင်ပါ။",
        ],
    ),
    (
        "၂။ Step Test ပြုလုပ်ရမည့် အခြေအနေများ",
        [
            "• Motor ကို ရပ်နားထားသည့် အခြေအနေမှ စတင်ပါ။ .ino က Motor ရပ်ပြီး 1 s စောင့်သည်။",
            "• Baseline အချိန် 100 ms အတွင်း Noise နှင့် Zero Offset ကို တိုင်းပြီး နုတ်ရမည်။",
            "• STEP_DUTY သည် လုံလောက်စွာသေးငယ် ပြီး Linearity ထဲမှာရှိရမည် — Saturation၊ Max Speed၊ Current Limit နှင့် အပူမတက်အောင် ထိန်းပါ။ ဒါပေမဲ့ Static Friction/Deadband ကို ကျော်နိုင်လောက်အောင်လည်း ရှိရမည်။",
            "• Step Amplitude သည် Noise ထက် သိသာကြီးရမည် — .ino က stepAmp > 5 × noiseStd စစ်ပေးသည်။",
            "• Test အချိန်သည် အနည်းဆုံး 5τ (ပိုကောင်းလျှင် 10τ) ဖြစ်ရမည်။ .ino ရဲ့ 600 ms သည် τ ≈ 120 ms အထိသာ လုံလောက်သည်။ နောက်ဆုံး 10% မှာ Steady State မရောက်သေးရင် Warning ထွက်သည်။",
            "• Load၊ Battery Voltage နှင့် Temperature ပြောင်းလဲလျှင် τ ပြောင်းနိုင်သဖြင့် အမှန်တကယ် အသုံးပြုမည့် Load အခြေအနေနှင့် အနည်းဆုံး 3–5 ကြိမ် ထပ်စမ်းပါ။",
        ],
    ),
    (
        "၃။ Sampling နှင့် Data Logging စည်းမျဉ်းများ",
        [
            "• Sampling Frequency သည် Bandwidth ထက် 10–20 ဆ မြန်ရမည် — Ts ≤ τ/10 (ပိုကောင်းလျှင် τ/20)။",
            "• .ino တွင် SAMPLE_PERIOD_US = 2000 ဖြစ်သဖြင့် 500 Hz ဖြစ်ပြီး τ = 50 ms အတွက် 25 Sample/τ ရသည်။ τ သေးငယ်ရင် SAMPLE_PERIOD_US ကို လျှော့ပါ။",
            "• t10 မှ t90 အတွင်း Sample အနည်းဆုံး 5–10 ခု ရှိရမည်။",
            "• Sampling Loop အတွင်း Serial.print() မလုပ်ပါနှင့် — .ino က Motor ရပ်ပြီးမှ CSV ထုတ်သဖြင့် Timing Jitter မဖြစ်စေပါ။",
            "• Encoder Velocity ကို Sample တစ်ခုစီ၏ အလယ်အချိန် (i + 0.5) × Ts နဲ့ Timestamp လုပ်ပြီး Crossing Time များကို Linear Interpolation နဲ့ ရှာရမည်။",
            "• Encoder Quantization ကြောင့် Staircase Noise များနိုင်သည်။ ထို့ကြောင့် Heavy Low-pass Filter မထည့်သင့်ပါ — Filter က Lag ထပ်တိုးပြီး τ ကို ကြီးသွားစေနိုင်သည်။",
            "• Velocity Scale (counts/s သို့မဟုတ် rad/s) သည် τ ကို မသက်ရောက်ပါ — Normalized Response (v − baseline) / (v_final − baseline) ကိုသာ သုံးသည်။",
        ],
    ),
    (
        "၄။ τ တွက်ချက်ရာတွင် သတိထားရမည့်အချက်များ",
        [
            "First-order step response y(t) = 1 − e^(−t/τ) အတွက် —",
            "    t10 = −τ ln(0.9) = 0.10536τ",
            "    t63.2 = τ",
            "    t90 = −τ ln(0.1) = 2.3026τ",
            "    tr = t90 − t10 = 2.1972τ",
            "    t63 − t10 = 0.89464τ",
            "",
            "ထို့ကြောင့် —",
            "• Dead Time L ပါနေလျှင် t63 တစ်ခုတည်းကနေ τ = t63 လို့ တိုက်ရိုက်မယူပါနှင့်။ Difference ဖြစ်သော t63 − t10 သို့မဟုတ် t90 − t10 ကို သုံးပါ — Dead Time ပျောက်သွားမည်။",
            "• Crossing အတွက် 0.63 မဟုတ်ဘဲ 0.632 ကို သုံးပါ။",
            "• τ ကို s သို့ ပြောင်းပြီးမှ f_BW = 1 / (2πτ) တွက်ပါ။",
            "• f_BW ≈ 0.35 / tr နှင့် f_BW = 1 / (2πτ) နှစ်ခုကို နှိုင်းယှဉ်ပါ။ ကွာလွန်းရင် Model မကိုက်ညီကြောင်း သိရမည်။",
            "• ရလဒ်သည် Open-loop Plant Bandwidth သာဖြစ်သည်။ Closed-loop Bandwidth ကို Controller ဖွင့်ပြီး Sine Sweep နဲ့ သီးခြားတိုင်းရမည်။",
            "• Response မှာ Overshoot ရှိရင် (Underdamped Second-order) ωn နှင့် ζ ကို Identify လုပ်ရမည်ဖြစ်ပြီး τ တစ်ခုတည်းနဲ့ မလုံလောက်ပါ။",
        ],
    ),
]

PIPELINE_TAB_SPECS = [
    (
        "MCU",
        "Motor Loop",
        "Motor PWM · Encoder feedback · 100 Hz loop example",
    ),
    (
        "UART / USB",
        "Serial Link",
        "Serial command link · 115200 baud example",
    ),
    (
        "ROS 2 Control",
        "Motion Command",
        "Motion controller · trajectory / velocity command",
    ),
    (
        "Navigation",
        "Path Planning",
        "Path planning · 5–20 Hz example",
    ),
]

FORMULA_MOTOR_BANDWIDTH = r"f_{BW} = \frac{1}{2\pi\tau}"
FORMULA_SAMPLING_FREQUENCY = (
    r"f_s = (10 \sim 20)\,f_{BW}, \quad T_s = \frac{1}{f_s}"
)
FORMULA_DEBUG_LOG = r"f_{\mathrm{log}} \approx 20\,f_{BW}"

PLACEHOLDER_RESULT_ROWS = [
    {
        "title": "MOTOR BANDWIDTH FREQUENCY",
        "value": "— Hz",
        "detail": "Open-loop velocity plant",
        "formula": FORMULA_MOTOR_BANDWIDTH,
        "accent": "accent_yellow",
    },
    {
        "title": "SUGGESTED SAMPLING FREQUENCY",
        "value": "— Hz",
        "detail": "Recommended 20× · Range 10×–20× f_BW",
        "formula": FORMULA_SAMPLING_FREQUENCY,
        "accent": "button_primary",
    },
    {
        "title": "DEBUG LOG FREQUENCY",
        "value": "— Hz",
        "detail": "Recommended 20× f_BW · Min 10× · High-res 50×",
        "formula": FORMULA_DEBUG_LOG,
        "accent": "foreground_muted",
    },
]
