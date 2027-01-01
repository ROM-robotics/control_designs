"""Static application text content: checklist, tabs, input specs and table placeholders."""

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
        "Motor PWM · Encoder feedback · τ-based sampling",
    ),
    (
        "UART / USB",
        "Serial Link",
        "Serial link · Protocol 2 baud & control range",
    ),
    (
        "ROS 2 Control",
        "Motion Command",
        "controller_manager update rate · child publish caps",
    ),
    (
        "Navigation",
        "Path Planning",
        "Path planning · 5–20 Hz example",
    ),
]

RESULT_TABLE_COLUMN_TITLES = ("PARAMETER", "RECOMMENDATION", "NOTE")

TAB_INPUT_SPECS = [
    {
        "mode": "tau",
        "label": "INPUT",
        "heading": "Motor Time Constant  τ",
        "description": "First-order plant အတွက် τ (ms) ကို ထည့်ပါ။",
        "prefix": "τ =",
        "unit": "ms",
        "example": "ဥပမာ — τ = 50 ms",
        "status_idle": "τ ထည့်ပြီး Frequency များ အလိုအလျောက် တွက်ပေးမည်။",
        "calculate_label": "Calculate Frequencies",
        "checklist_label": "τ မထည့်မီ စစ်ဆေးရန်  ·  Checklist",
    },
    {
        "mode": "sample_frequency",
        "label": "INPUT",
        "heading": "Sample Frequency  f_s",
        "description": "Protocol 2 UART/USB link အတွက် sample frequency (Hz) ကို ထည့်ပါ။",
        "prefix": "f_s =",
        "unit": "Hz",
        "example": "ဥပမာ — 100 Hz",
        "status_idle": "f_s ထည့်ပြီး baud rate နှင့် frequency အကြံပြုချက်များ တွက်ပေးမည်။",
        "calculate_label": "Calculate Recommendations",
        "checklist_label": None,
    },
    {
        "mode": "sample_frequency",
        "label": "INPUT",
        "heading": "Sample Frequency  f_s",
        "description": "ROS 2 controller_manager အတွက် sample frequency (Hz) ကို ထည့်ပါ။",
        "prefix": "f_s =",
        "unit": "Hz",
        "example": "ဥပမာ — 100 Hz",
        "status_idle": "f_s ထည့်ပြီး ROS 2 Control အကြံပြုချက်များ တွက်ပေးမည်။",
        "calculate_label": "Calculate Recommendations",
        "checklist_label": None,
    },
    {
        "mode": "navigation",
        "label": "GUIDE",
        "heading": "Navigation Loop",
        "description": "Navigation frequency သည် fixed outer-loop guideline ဖြစ်ပြီး input မလိုအပ်ပါ။",
        "guide_lines": [
            "• Recommended path rate — 10 Hz",
            "• Usable outer-loop range — 5–20 Hz",
            "• Keep navigation topics ≤ controller_manager rate",
            "• Navigation stays below the motion-control loop",
        ],
    },
]

MCU_PLACEHOLDER_RESULT_ROWS = [
    {
        "label": "Motor bandwidth f_BW",
        "value": "— Hz",
        "note": "Enter τ to calculate bandwidth",
        "tone": "normal",
    },
    {
        "label": "Usable sample frequency",
        "value": "— Hz",
        "note": "10×–20× f_BW · choose inside this range",
        "tone": "normal",
    },
    {
        "label": "Max sample frequency",
        "value": "— Hz",
        "note": "20× f_BW · recommended upper bound",
        "tone": "highlight",
    },
    {
        "label": "Sample period range",
        "value": "— ms",
        "note": "Ts = 1 / f_s over the usable range",
        "tone": "normal",
    },
    {
        "label": "Debug log frequency",
        "value": "— Hz",
        "note": "Recommended 20× · high-res 50× f_BW",
        "tone": "normal",
    },
]

UART_PLACEHOLDER_RESULT_ROWS = [
    {
        "label": "Sample frequency f_s",
        "value": "— Hz",
        "note": "Enter sample frequency to analyze link",
        "tone": "normal",
    },
    {
        "label": "Required minimum baud",
        "value": "— bps",
        "note": "Protocol 2 32+72 B · 8N1 · 20% reserve + 1 ms",
        "tone": "normal",
    },
    {
        "label": "Recommended baud rate",
        "value": "— bps",
        "note": "Lowest standard baud with full 1:1 coverage",
        "tone": "highlight",
    },
    {
        "label": "Recommended control rate",
        "value": "— Hz",
        "note": "Input fits within Protocol 2 link capacity",
        "tone": "normal",
    },
    {
        "label": "Max supported frequency",
        "value": "— Hz",
        "note": "Full-coverage capacity at recommended baud",
        "tone": "normal",
    },
    {
        "label": "Cycle budget usage",
        "value": "— %",
        "note": "Wire time + overhead / cycle period",
        "tone": "normal",
    },
    {
        "label": "Data timeout / handshake",
        "value": "3–5 ms data",
        "note": "Handshake 1000 ms · read timeout inside cycle",
        "tone": "normal",
    },
]

ROS2_CONTROL_PLACEHOLDER_RESULT_ROWS = [
    {
        "label": "Controller update rate",
        "value": "— Hz",
        "note": "controller_manager.update_rate",
        "tone": "highlight",
    },
    {
        "label": "Recommended baud rate",
        "value": "— bps",
        "note": "Protocol 2 link for the requested sample rate",
        "tone": "normal",
    },
    {
        "label": "Max child publish rate",
        "value": "— Hz",
        "note": "Highest active child cap · never above CM rate",
        "tone": "normal",
    },
    {
        "label": "JSB / odom / cmd_vel",
        "value": "— Hz",
        "note": "joint_state_broadcaster · odometry · cmd_vel",
        "tone": "normal",
    },
    {
        "label": "GPIO IO status",
        "value": "— Hz",
        "note": "10 topics · io_status_publish_rate_hz · default 1 Hz",
        "tone": "normal",
    },
    {
        "label": "GPIO power status",
        "value": "— Hz",
        "note": "3 topics · power_status_publish_rate_hz · default 1 Hz",
        "tone": "normal",
    },
    {
        "label": "GPIO safety status",
        "value": "— Hz",
        "note": "5 topics · safety_status_publish_rate_hz · default 10 Hz",
        "tone": "normal",
    },
    {
        "label": "GPIO IMU status",
        "value": "— Hz",
        "note": "2 topics · imu_status_publish_rate_hz · default 100 Hz",
        "tone": "normal",
    },
]

NAVIGATION_PLACEHOLDER_RESULT_ROWS = [
    {
        "label": "Navigation frequency range",
        "value": "5.0–20.0 Hz",
        "note": "Fixed outer path-planning / localization guideline",
        "tone": "normal",
    },
    {
        "label": "Recommended path rate",
        "value": "10.0 Hz",
        "note": "Recommended mobile robot navigation rate",
        "tone": "highlight",
    },
    {
        "label": "Max navigation rate",
        "value": "20.0 Hz",
        "note": "Practical upper bound for DDS / command smoothing",
        "tone": "normal",
    },
    {
        "label": "Controller coupling",
        "value": "≤ CM rate",
        "note": "Child navigation topics stay at or below CM rate",
        "tone": "normal",
    },
]

TAB_PLACEHOLDER_RESULT_ROWS = (
    tuple(MCU_PLACEHOLDER_RESULT_ROWS),
    tuple(UART_PLACEHOLDER_RESULT_ROWS),
    tuple(ROS2_CONTROL_PLACEHOLDER_RESULT_ROWS),
    tuple(NAVIGATION_PLACEHOLDER_RESULT_ROWS),
)


def get_tab_placeholder_result_rows(tab_index: int) -> Tuple[Dict[str, str], ...]:
    """Return placeholder table rows for the requested pipeline tab."""
    safe_tab_index = tab_index if 0 <= tab_index < len(TAB_PLACEHOLDER_RESULT_ROWS) else 0
    return TAB_PLACEHOLDER_RESULT_ROWS[safe_tab_index]


def get_tab_input_spec(tab_index: int) -> Dict[str, object]:
    """Return the input-card content spec for the requested pipeline tab."""
    safe_tab_index = tab_index if 0 <= tab_index < len(TAB_INPUT_SPECS) else 0
    return TAB_INPUT_SPECS[safe_tab_index]
