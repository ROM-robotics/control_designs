"""Generate Q3 figure: step response and sine-sweep bandwidth measurement."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "images" / "control_bandwidth_measurement.png"
OUT.parent.mkdir(parents=True, exist_ok=True)

PURPLE = "#2B2579"
BLUE = "#C2C3FF"
ORANGE = "#FC532B"
GREEN = "#2E7D32"
TEXT = "#242220"
MUTED = "#6B6B6B"
BG = "#FDFBFC"

plt.rcParams.update(
    {
        "figure.facecolor": BG,
        "axes.facecolor": BG,
        "axes.edgecolor": "#B8B8B8",
        "axes.labelcolor": TEXT,
        "xtick.color": TEXT,
        "ytick.color": TEXT,
        "text.color": TEXT,
        "font.size": 10,
        "axes.grid": True,
        "grid.color": "#D9D9D9",
        "grid.alpha": 0.8,
        "grid.linewidth": 0.7,
        "axes.spines.top": False,
        "axes.spines.right": False,
    }
)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.3), dpi=180)

# --- Left: step response ---
tau = 0.05
delay = 0.005
t = np.linspace(0, 0.25, 1200)
y = np.where(t >= delay, 1 - np.exp(-(t - delay) / tau), 0)

ax1.plot(t * 1000, y, color=PURPLE, linewidth=2.4)
ax1.fill_between(t * 1000, 0, y, color=BLUE, alpha=0.35)
ax1.axhline(1.0, color=MUTED, linestyle="--", linewidth=1.0)
ax1.axhline(0.632, color=GREEN, linestyle="--", linewidth=1.1)
ax1.axhline(0.90, color=MUTED, linestyle=":", linewidth=0.9)
ax1.axhline(0.10, color=MUTED, linestyle=":", linewidth=0.9)

t63 = delay + tau
t10 = delay - tau * np.log(0.9)
t90 = delay - tau * np.log(0.1)
tr = t90 - t10

ax1.plot([t63 * 1000], [0.632], "o", color=GREEN, markersize=7, zorder=5)
ax1.annotate(
    "63.2% $\\rightarrow$ $\\tau$ = 50 ms",
    xy=(t63 * 1000, 0.632),
    xytext=(78, 0.48),
    color=GREEN,
    fontsize=9,
    arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.2),
)

ax1.annotate(
    "",
    xy=(t90 * 1000, 0.95),
    xytext=(t10 * 1000, 0.95),
    arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.4),
)
ax1.text(
    (t10 + t90) * 500,
    0.98,
    "$t_r$ (10–90%) $\\approx$ 110 ms",
    ha="center",
    va="bottom",
    color=ORANGE,
    fontsize=9,
)

ax1.axvline(delay * 1000, color=MUTED, linestyle=":", linewidth=0.9)
ax1.text(delay * 1000 + 2, 0.04, "dead time $L$", color=MUTED, fontsize=8)

ax1.set_xlim(0, 250)
ax1.set_ylim(0, 1.12)
ax1.set_xlabel("Time (ms)")
ax1.set_ylabel("Normalized Output")
ax1.set_title(
    "Step Response — estimate $\\tau$ and $t_r$\n$f_{BW} \\approx 1/(2\\pi\\tau) \\approx 3.2$ Hz",
    fontsize=11,
    color=TEXT,
    pad=10,
)

# --- Right: closed-loop frequency response ---
f = np.logspace(-1, 2, 600)
f_bw = 10.0
gain = 1 / np.sqrt(1 + (f / f_bw) ** 2)

ax2.semilogx(f, gain, color=ORANGE, linewidth=2.4)
ax2.fill_between(f, 0, gain, where=f <= f_bw, color=BLUE, alpha=0.35, interpolate=True)
ax2.axhline(1 / np.sqrt(2), color=GREEN, linestyle="--", linewidth=1.1)
ax2.axvline(f_bw, color=GREEN, linestyle="--", linewidth=1.1)
ax2.plot([f_bw], [1 / np.sqrt(2)], "o", color=GREEN, markersize=7, zorder=5)
ax2.annotate(
    "−3 dB (0.707)\n$f_{BW}$ = 10 Hz",
    xy=(f_bw, 1 / np.sqrt(2)),
    xytext=(18, 0.42),
    color=GREEN,
    fontsize=9,
    arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.2),
)

ax2.set_xlim(0.1, 100)
ax2.set_ylim(0, 1.12)
ax2.set_xlabel("Frequency (Hz, log scale)")
ax2.set_ylabel("Normalized Output Amplitude")
ax2.set_title(
    "Sine Sweep — find −3 dB Bandwidth\noutput = 0.707 × low-frequency gain",
    fontsize=11,
    color=TEXT,
    pad=10,
)

fig.tight_layout(pad=1.6)
fig.savefig(OUT, bbox_inches="tight")
print(f"Saved {OUT}")
