#!/usr/bin/env python3
"""
generate_clean_figures.py
-------------------------
Readable, single-message figures shared by the technical report and the
defence slides. Each figure makes one point, uses large fonts, and keeps
legends off the data. Output: figures/clean/F01_*.png ... (200 dpi).

Run from the project root:  python src/generate_clean_figures.py
"""
from __future__ import annotations

import json
import os
import sys

os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib")
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from scipy import signal as sps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from src.signal_generation import synthesize_coupled_ecg_ppg
from src.dsp_filters import (
    design_ecg_filter_bank, filter_ecg_cascade, filter_ppg_signal,
    design_notch_pole_zero, evaluate_pole_radius_stability,
    compute_single_sided_fft, demonstrate_aliasing_and_reconstruction,
    analyze_quantization_sweep,
)
from src.pan_tompkins import (
    pan_tompkins_detector, detect_ppg_systolic_peaks, compare_ecg_and_ppg_hr,
    compute_signal_metrics,
)

K = float(os.environ.get("FIG_FONT_SCALE", "1"))  # 1.4 for the slide versions
OUT = os.path.join(ROOT, "figures", os.environ.get("FIG_OUT", "clean"))
os.makedirs(OUT, exist_ok=True)

NAVY, TEAL, GREEN = "#0F3D5E", "#12657A", "#2A9D8F"
RED, AMBER, GREY, LIGHT = "#C8423B", "#D97724", "#6B7B86", "#B9C6CE"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 15 * K, "axes.titlesize": 17 * K,
    "axes.titleweight": "bold", "axes.labelsize": 15 * K, "legend.fontsize": 13.5 * K,
    "xtick.labelsize": 13.5 * K, "ytick.labelsize": 13.5 * K, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": "#E3E9ED",
    "grid.linewidth": 0.9, "axes.edgecolor": "#8A99A3", "savefig.dpi": 200,
    "legend.frameon": False, "axes.axisbelow": True,
})
W, H = 10.0, 5.4


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, name), bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved", name)


def top_legend(ax, ncol):
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.01), ncol=ncol,
              handlelength=1.6, columnspacing=1.4, borderaxespad=0)


# --------------------------------------------------------------- compute
d = synthesize_coupled_ecg_ppg(duration_sec=60.0, fs_ecg=360.0, fs_ppg=100.0, seed=42)
fs, t = d["fs_ecg"], d["t_ecg"]
fb = design_ecg_filter_bank()
casc = filter_ecg_cascade(d["ecg_noisy"], fb, zero_phase=True)
alias = demonstrate_aliasing_and_reconstruction(t, d["ecg_clean"], d["ecg_noisy"], fs_orig=fs, M_downsample=6)
quant = analyze_quantization_sweep(d["ecg_clean"], bit_depths=(16, 12, 10, 8, 6, 4, 3))
notch = design_notch_pole_zero()
stab = evaluate_pole_radius_stability(radii=(0.96, 1.02), n_samples=120)
pt = pan_tompkins_detector(casc["ecg_filtered_iir"], fs=fs, apply_qrs_bandpass=True)
ppg = filter_ppg_signal(d["ppg_noisy"], fs_ppg=d["fs_ppg"], lowcut=0.5, highcut=8.0, order=4)
ppg_det = detect_ppg_systolic_peaks(ppg["ppg_filtered"], fs_ppg=d["fs_ppg"])
hr = compare_ecg_and_ppg_hr(pt["r_times"], ppg_det["ppg_times"])
bench = json.load(open(os.path.join(ROOT, "data", "github_models_benchmark.json")))

win = (t >= 20.0) & (t < 24.0)

# --------------------------------------------------------------- F01 pipeline
fig, ax = plt.subplots(figsize=(W, 4.2))
ax.set_axis_off(); ax.set_xlim(-0.15, 10.1); ax.set_ylim(0, 4.2)
def box(x, y, w, txt, col):
    ax.add_patch(FancyBboxPatch((x, y), w, 0.95, boxstyle="round,pad=0.04,rounding_size=0.12",
                                fc=col, ec="none"))
    ax.text(x + w / 2, y + 0.475, txt, ha="center", va="center", color="white", fontsize=13 * K, fontweight="bold")
def arrow(x0, x1, y):
    ax.annotate("", xy=(x1, y), xytext=(x0, y), arrowprops=dict(arrowstyle="-|>", color=GREY, lw=2))
ax.text(0, 3.75, "ECG branch (360 Hz)", fontsize=14 * K, fontweight="bold", color=NAVY)
ecg = [("Raw ECG", GREY), ("0.5 Hz\nhigh-pass", TEAL), ("50 Hz\nnotch", TEAL), ("40 Hz\nlow-pass", TEAL), ("Pan-Tompkins\nR-peaks", NAVY)]
xs = [0.0, 2.05, 4.1, 6.15, 8.2]
for (txt, c), x in zip(ecg, xs):
    box(x, 2.55, 1.75, txt, c)
for x in xs[:-1]:
    arrow(x + 1.78, x + 2.02, 3.02)
ax.text(0, 1.55, "PPG branch (100 Hz)", fontsize=14 * K, fontweight="bold", color=NAVY)
ppgb = [("Raw PPG", GREY), ("0.5–8 Hz\nband-pass", GREEN), ("Systolic\npeaks", NAVY)]
for (txt, c), x in zip(ppgb, xs[:3]):
    box(x, 0.35, 1.75, txt, c)
for x in xs[:2]:
    arrow(x + 1.78, x + 2.02, 0.82)
box(6.15, 0.35, 3.8, "Compare heart rate\n& pulse transit time", AMBER)
arrow(4.1 + 1.78, 6.12, 0.82)
ax.annotate("", xy=(8.05, 1.33), xytext=(9.07, 2.52), arrowprops=dict(arrowstyle="-|>", color=GREY, lw=2))
save(fig, "F01_pipeline.png")

# --------------------------------------------------------------- F02 problem
fig, ax = plt.subplots(figsize=(W, H))
ax.plot(t[win], d["ecg_noisy"][win], color=LIGHT, lw=1.1, label="Recorded (noisy)")
ax.plot(t[win], d["ecg_clean"][win], color=NAVY, lw=2.0, label="True heart signal")
ax.set_xlabel("Time (s)"); ax.set_ylabel("ECG (mV)")
top_legend(ax, 2)
save(fig, "F02_noisy_vs_clean_ecg.png")

# --------------------------------------------------------------- F03 aliasing
fig, ax = plt.subplots(figsize=(W, H))
ax.plot(alias["f_sub_naive"], alias["mag_sub_naive"], color=RED, lw=1.8, label="Decimate by 6, no filter")
ax.plot(alias["f_sub_aa"], alias["mag_sub_aa"], color=TEAL, lw=2.0, label="Low-pass first, then decimate")
ax.set_xlim(0, 30); ax.set_xlabel("Frequency (Hz)  —  new sampling rate 60 Hz"); ax.set_ylabel("Magnitude")
ymax = float(np.max(alias["mag_sub_naive"]))
ax.annotate("50 Hz hum aliased\nto 10 Hz", xy=(10, ymax * 0.97), xytext=(15.5, ymax * 0.72),
            fontsize=14 * K, color=RED, arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.6))
top_legend(ax, 2)
save(fig, "F03_aliasing.png")

# --------------------------------------------------------------- F04 quantization
bits = [3, 4, 6, 8, 10, 12, 16]
emp = [quant[b]["sqnr_emp_db"] for b in bits]
fit = np.polyfit(bits, emp, 1)
fig, ax = plt.subplots(figsize=(W, H))
bb = np.linspace(3, 16, 50)
ax.plot(bb, 6.02 * bb + (np.mean(emp) - 6.02 * np.mean(bits)), color=GREY, lw=1.6, ls="--", label="Theory: 6.02 dB per bit")
ax.plot(bits, emp, "o-", color=TEAL, lw=2.2, ms=8, label=f"Measured on ECG: {fit[0]:.2f} dB per bit")
ax.set_xlabel("ADC resolution (bits)"); ax.set_ylabel("SQNR (dB)"); ax.set_xticks(bits)
top_legend(ax, 1)
save(fig, "F04_quantization.png")

# --------------------------------------------------------------- F05 notch (2 panels)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(W, 4.9), gridspec_kw={"width_ratios": [1, 1.45]})
th = np.linspace(0, 2 * np.pi, 400)
a1.plot(np.cos(th), np.sin(th), color=GREY, lw=1.3, ls="--")
a1.plot(np.real(notch["zeros"]), np.imag(notch["zeros"]), "o", ms=12, mfc="none", mec=NAVY, mew=2.2, label="Zeros (on circle)")
a1.plot(np.real(notch["poles"]), np.imag(notch["poles"]), "x", ms=12, color=RED, mew=2.6, label="Poles (r = 0.96)")
a1.set_aspect("equal"); a1.set_xlim(-1.25, 1.25); a1.set_ylim(-1.25, 1.25)
a1.set_xlabel("Real"); a1.set_ylabel("Imaginary"); a1.set_title("Z-plane")
a1.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=1, fontsize=12.5 * K)
f = np.asarray(notch["freqs_hz"]); Hm = 20 * np.log10(np.abs(notch["H_freq"]) + 1e-12)
a2.plot(f, Hm, color=TEAL, lw=2.2)
a2.set_xlim(0, 100); a2.set_ylim(-45, 3)
a2.set_xlabel("Frequency (Hz)"); a2.set_ylabel("Gain (dB)"); a2.set_title("Frequency response")
a2.annotate(f"−3 dB width {notch['bw_3db_hz']:.2f} Hz", xy=(50, -40), xytext=(58, -30), fontsize=13.5 * K,
            arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.4))
save(fig, "F05_notch.png")

# --------------------------------------------------------------- F06 stability
fig, ax = plt.subplots(figsize=(W, H))
for r, col, lab in [(0.96, TEAL, "r = 0.96 (inside unit circle): decays"), (1.02, RED, "r = 1.02 (outside): grows without bound")]:
    s = stab[r]
    ax.plot(s["n"], s["h"], color=col, lw=1.8, label=lab)
ax.set_ylim(-1.3, 1.3); ax.set_xlabel("Sample n"); ax.set_ylabel("Impulse response h[n]")
top_legend(ax, 1)
save(fig, "F06_stability.png")

# --------------------------------------------------------------- F07 IIR vs FIR phase (one beat)
r_gt = d["r_peaks_gt"][(d["r_times_gt"] > 21) & (d["r_times_gt"] < 23)][0]
seg = slice(r_gt - int(0.35 * fs), r_gt + int(0.45 * fs))
ts = (np.arange(seg.stop - seg.start) - int(0.35 * fs)) / fs * 1000
fig, ax = plt.subplots(figsize=(W, H))
ax.plot(ts, d["ecg_clean"][seg], color=LIGHT, lw=4, label="True beat")
ax.plot(ts, casc["ecg_filtered_iir"][seg], color=TEAL, lw=2.0, label="Zero-phase IIR")
ax.plot(ts, casc["ecg_filtered_fir"][seg], color=AMBER, lw=1.8, ls="--", label="Linear-phase FIR (delay removed)")
ax.plot(ts, casc["ecg_filtered_causal_iir"][seg], color=RED, lw=1.6, label="One-pass (causal) IIR")
ax.axvline(0, color=GREY, lw=1, ls=":")
ax.set_xlabel("Time from true R-peak (ms)"); ax.set_ylabel("ECG (mV)")
top_legend(ax, 2)
save(fig, "F07_iir_vs_fir.png")

# --------------------------------------------------------------- F08 SNR per stage
clean = d["ecg_clean"]
stages = [("Raw", d["ecg_noisy"]), ("+ High-pass", casc["after_hp"]), ("+ Notch", casc["after_notch"]),
          ("+ Low-pass", casc["ecg_filtered_iir"])]
snrs = [compute_signal_metrics(clean, x)["snr_db"] for _, x in stages]
fig, ax = plt.subplots(figsize=(W, H))
cols = [RED, AMBER, TEAL, NAVY]
bars = ax.bar([s for s, _ in stages], snrs, color=cols, width=0.6)
for b_, v in zip(bars, snrs):
    ax.text(b_.get_x() + b_.get_width() / 2, v + (0.8 if v >= 0 else -2.2), f"{v:+.1f} dB", ha="center", fontsize=15 * K, fontweight="bold")
ax.axhline(0, color=GREY, lw=1); ax.set_ylabel("Output SNR (dB)"); ax.set_ylim(min(snrs) - 4, max(snrs) + 4)
ax.grid(axis="x", visible=False)
save(fig, "F08_snr_by_stage.png")

# --------------------------------------------------------------- F09 spectrum before / after
f0_, m0, _ = compute_single_sided_fft(d["ecg_noisy"], fs)
f1_, m1, _ = compute_single_sided_fft(casc["ecg_filtered_iir"], fs)
fig, ax = plt.subplots(figsize=(W, H))
ax.plot(f0_, m0, color=RED, lw=1.2, alpha=0.8, label="Before filtering")
ax.plot(f1_, m1, color=NAVY, lw=1.8, label="After filtering")
ax.set_xlim(0, 180); ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Magnitude")
pk = float(np.max(m0[(f0_ > 48) & (f0_ < 52)]))
ax.annotate("50 Hz hum removed", xy=(50, pk), xytext=(70, pk * 0.85), fontsize=14 * K, color=RED,
            arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.5))
top_legend(ax, 2)
save(fig, "F09_spectrum.png")

# --------------------------------------------------------------- F10 Pan-Tompkins (2 rows)
fig, (b1, b2) = plt.subplots(2, 1, figsize=(W, 6.2), sharex=True)
b1.plot(t[win], casc["ecg_filtered_iir"][win], color=NAVY, lw=1.6)
rp = pt["r_peaks"]; rp = rp[(t[rp] >= 20) & (t[rp] < 24)]
b1.plot(t[rp], casc["ecg_filtered_iir"][rp], "o", color=RED, ms=9, label="Detected R-peaks")
b1.set_ylabel("ECG (mV)"); top_legend(b1, 1)
y = np.asarray(pt["y_mwi"]); thr = np.asarray(pt["threshold_trace"])
b2.plot(t[win], y[win], color=TEAL, lw=1.8, label="Integrated energy")
b2.plot(t[win], thr[win], color=AMBER, lw=1.8, ls="--", label="Adaptive threshold")
b2.set_xlabel("Time (s)"); b2.set_ylabel("Energy"); top_legend(b2, 2)
save(fig, "F10_pan_tompkins.png")

# --------------------------------------------------------------- F11 ECG vs PPG heart rate
fig, ax = plt.subplots(figsize=(W, H))
ax.plot(hr["t_common"], hr["hr_ecg"], color=NAVY, lw=2.2, label="ECG heart rate")
ax.plot(hr["t_common"], hr["pr_ppg_interp"], color=AMBER, lw=1.8, ls="--", label="PPG pulse rate")
ax.set_xlabel("Time (s)"); ax.set_ylabel("Beats per minute")
top_legend(ax, 2)
save(fig, "F11_ecg_vs_ppg_hr.png")

# --------------------------------------------------------------- F12 benchmark (timing error)
names = {"berndporr/py-ecg-detectors (Causal Pan-Tompkins)": "py-ecg-detectors\nPan-Tompkins",
         "berndporr/py-ecg-detectors (Hamilton 2002)": "py-ecg-detectors\nHamilton",
         "berndporr/py-ecg-detectors (Christov 2004)": "py-ecg-detectors\nChristov",
         "paulvangentcom/HeartPy (Adaptive Rolling-Mean)": "HeartPy",
         "Upgraded Academic Pipeline (Zero-Phase IIR+Notch+PT)": "This project"}
rows = bench["models_comparison"]
fig, ax = plt.subplots(figsize=(W, H))
labels = [names.get(r["model"], r["model"]) for r in rows]
f1s = [r["f1_score_pct"] for r in rows]
cols = [NAVY if "This" in l else LIGHT for l in labels]
bars = ax.barh(labels, f1s, color=cols, height=0.6)
for b_, r in zip(bars, rows):
    ax.text(b_.get_width() + 1.5, b_.get_y() + b_.get_height() / 2,
            f"F1 {r['f1_score_pct']:.0f}%  ·  {r['timing_mae_ms']:.2f} ms", va="center", fontsize=13 * K)
ax.set_xlim(0, 150); ax.set_xticks([0, 25, 50, 75, 100]); ax.set_xlabel("F1 score (%) on the raw noisy ECG")
ax.invert_yaxis(); ax.grid(axis="y", visible=False)
save(fig, "F12_benchmark.png")

json.dump({"snr_by_stage_db": dict(zip([s for s, _ in stages], snrs)),
           "quant_slope_db_per_bit": float(fit[0])},
          open(os.path.join(OUT, "figure_numbers.json"), "w"), indent=1)
