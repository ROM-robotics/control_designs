"""Parsing and validation of user-entered motor time constant values."""

from __future__ import annotations

import math


def parse_tau_ms_input(raw_text: str) -> float:
    cleaned_text = raw_text.strip().replace(",", "")
    if not cleaned_text:
        raise ValueError("")
    try:
        tau_ms = float(cleaned_text)
    except ValueError as parse_error:
        raise ValueError("τ ကို နံပါတ်ဖြင့်သာ ထည့်ပါ (ဥပမာ 50)။") from parse_error
    if not math.isfinite(tau_ms):
        raise ValueError("τ ကို သုညထက်ကြီးသော နံပါတ်ဖြင့် ထည့်ပါ။")
    if tau_ms <= 0.0:
        raise ValueError("τ သည် သုညထက်ကြီးရမည်။")
    return tau_ms
