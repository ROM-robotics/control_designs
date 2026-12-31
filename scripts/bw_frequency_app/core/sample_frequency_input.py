"""Parsing and validation of user-entered sample frequency values."""

from __future__ import annotations

import math


def parse_sample_frequency_hz_input(raw_text: str) -> float:
    cleaned_text = raw_text.strip().replace(",", "")
    if not cleaned_text:
        raise ValueError("")
    try:
        sample_frequency_hz = float(cleaned_text)
    except ValueError as parse_error:
        raise ValueError(
            "Sample frequency ကို နံပါတ်ဖြင့်သာ ထည့်ပါ (ဥပမာ 200)။"
        ) from parse_error
    validate_positive_sample_frequency(sample_frequency_hz)
    return sample_frequency_hz


def validate_positive_sample_frequency(sample_frequency_hz: float) -> None:
    if not math.isfinite(sample_frequency_hz):
        raise ValueError("Sample frequency ကို သုညထက်ကြီးသော နံပါတ်ဖြင့် ထည့်ပါ။")
    if sample_frequency_hz <= 0.0:
        raise ValueError("Sample frequency သည် သုညထက်ကြီးရမည်။")
