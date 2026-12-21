#!/usr/bin/env python3
"""Generate Phase-1 figures (generated diagrams, NOT Wokwi screenshots).
Run: python3 make_figures.py   (needs matplotlib)"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "screenshots")
os.makedirs(OUT, exist_ok=True)

# ---------- 1. Wiring schematic ----------
fig, ax = plt.subplots(figsize=(11, 6.2))
ax.set_xlim(0, 11); ax.set_ylim(0, 6.2); ax.axis("off")
ax.set_title("FloodAlert Phase 1 - wiring schematic (generated diagram, not a Wokwi screenshot)\n"
             "HC-SR04 mounted 300 cm above road  |  depth = 300 - measured distance",
             fontsize=11, fontweight="bold")

def box(x, y, w, h, face, label, sub=""):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08",
                                fc=face, ec="black", lw=1.2))
    ax.text(x + w/2, y + h/2 + (0.12 if sub else 0), label, ha="center", va="center",
            fontsize=10, fontweight="bold")
    if sub:
        ax.text(x + w/2, y + h/2 - 0.22, sub, ha="center", va="center", fontsize=8)

box(0.3, 2.2, 2.2, 2.4, "#dbeafe", "Arduino Uno", "controller")
box(3.1, 3.6, 2.4, 1.2, "#fef9c3", "HC-SR04", "TRIG D2  ECHO D3")
box(3.1, 2.2, 2.4, 1.0, "#e0e7ff", "Servo barrier", "PWM D9  V+ 5V  GND")
for i, (pin, col, lab) in enumerate([(4, "#22c55e", "Green D4"), (5, "#f59e0b", "Amber D5"), (6, "#ef4444", "Red D6")]):
    box(3.1, 0.45 + i*0.5 - 0.0, 1.5, 0.38, col, lab)
    ax.text(4.75, 0.64 + i*0.5, "220 ohm -> GND", fontsize=8, va="center")
box(6.2, 2.2, 2.2, 1.0, "#fce7f3", "Buzzer", "D8 / GND")
box(6.2, 3.6, 2.4, 1.2, "#fee2e2", "Barrier arm", "down = road closed")
box(9.0, 2.2, 1.7, 2.4, "#dcfce7", "Underpass", "water depth\n<15 SAFE\n15-29 WARN\n>=30 CRITICAL")

def wire(x1, y1, x2, y2, col="black"):
    ax.plot([x1, x2], [y1, y2], color=col, lw=1.4)
wire(2.5, 4.0, 3.1, 4.2, "#16a34a")   # uno -> sonar
wire(2.5, 2.7, 3.1, 2.7, "#f97316")   # uno -> servo
wire(5.5, 2.7, 6.2, 2.7, "#ec4899")
wire(8.4, 4.2, 9.0, 4.2, "#dc2626")
wire(2.5, 3.2, 3.1, 1.4, "gray")
ax.text(5.5, 0.25, "Hysteresis: barrier closes at 30 cm, reopens only at <=25 cm.  "
                   "Sensor timeout -> FAULT_FAILSAFE (red + buzzer + barrier down).",
        ha="center", fontsize=9, style="italic")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "circuit_diagram.png"), dpi=200, bbox_inches="tight")
plt.close(fig)

# ---------- 2. State timeline from floodalert_log.csv ----------
import csv
rows = list(csv.DictReader(open(os.path.join(HERE, "floodalert_log.csv"))))
fig, ax = plt.subplots(figsize=(11, 3.6))
depths = [int(r["depth_cm"]) if r["depth_cm"] not in ("", "-1") else 0 for r in rows]
xs = list(range(len(rows)))
ax.axhspan(0, 15, color="#dcfce7", alpha=.7); ax.axhspan(15, 30, color="#fef9c3", alpha=.8)
ax.axhspan(30, 45, color="#fee2e2", alpha=.7)
ax.axhline(15, color="#ca8a04", ls="--", lw=1); ax.axhline(30, color="#dc2626", ls="--", lw=1)
ax.axhline(25, color="#7c3aed", ls=":", lw=1.2)
ax.plot(xs, depths, "-o", ms=3, color="#1d4ed8")
ax.text(len(xs)-1, 15.7, "WARNING 15 cm", fontsize=8, color="#854d0e")
ax.text(len(xs)-1, 30.7, "CRITICAL 30 cm", fontsize=8, color="#991b1b")
ax.text(len(xs)-1, 25.7, "reopen 25 cm (hysteresis)", fontsize=8, color="#5b21b6")
ax.set_ylabel("Water depth (cm)"); ax.set_xlabel("Sample index (test_logic.py sequence: dry -> warning -> critical -> hysteresis -> sensor fault)")
ax.set_title("Phase 1 logic-test depth timeline (from test_logic.py / floodalert_log.csv)", fontsize=11, fontweight="bold")
ax.set_ylim(-2, 45); ax.grid(alpha=.3)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "state_timeline.png"), dpi=200, bbox_inches="tight")
plt.close(fig)
print("Wrote screenshots/circuit_diagram.png and screenshots/state_timeline.png")
