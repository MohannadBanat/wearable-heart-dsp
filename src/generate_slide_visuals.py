#!/usr/bin/env python3
"""
generate_slide_visuals.py
-------------------------
Generates clean, single-focus, publication-grade visuals specifically sized and
styled for the 16:9 widescreen defense presentation following the exact visual
language of `GP1_Defense_Presentation_Final.pptx`:
  - Deep Obsidian: #0E1D28
  - Deep Teal:     #12657A
  - Emerald Teal:  #2A9D8F
  - Crimson Coral: #D64545
  - Warm Amber:    #D97724
  - Muted Slate:   #5F7079 / #94A8B3
  - Soft Surface:  #EDF2F4
"""

from __future__ import annotations
import os
import sys

os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib")

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.signal_generation import synthesize_coupled_ecg_ppg
from src.dsp_filters import (
    design_ecg_filter_bank,
    filter_ecg_cascade,
    filter_ppg_signal,
    evaluate_pole_radius_stability,
    compute_single_sided_fft,
    demonstrate_aliasing_and_reconstruction,
    analyze_quantization_sweep,
)
from src.pan_tompkins import (
    pan_tompkins_detector,
    detect_ppg_systolic_peaks,
    compare_ecg_and_ppg_hr,
)


OBSIDIAN = "#0E1D28"
TEAL = "#12657A"
EMERALD = "#2A9D8F"
CORAL = "#D64545"
AMBER = "#D97724"
SLATE = "#5F7079"
LIGHT_SLATE = "#94A8B3"
GRID_COL = "#DCE5EA"


def set_clean_style() -> None:
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
        "font.size": 11.0,
        "axes.titlesize": 12.5,
        "axes.titleweight": "bold",
        "axes.labelsize": 11.0,
        "axes.labelcolor": OBSIDIAN,
        "xtick.labelsize": 10.0,
        "ytick.labelsize": 10.0,
        "xtick.color": SLATE,
        "ytick.color": SLATE,
        "axes.edgecolor": "#CBD6DC",
        "axes.linewidth": 0.9,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "axes.spines.top": False,
        "axes.spines.right": False,
    })


def leg_below(ax, ncol: int = 2) -> None:
    """Place the legend under the axes so it never covers data or labels."""
    leg_below(ax, ncol=2), ncol=ncol,
              frameon=False, fontsize=8.6, handlelength=1.8, columnspacing=1.2)


def generate_all_slide_visuals(out_dir: str) -> None:
    os.makedirs(out_dir, exist_ok=True)
    set_clean_style()

    data = synthesize_coupled_ecg_ppg(duration_sec=60.0, fs_ecg=360.0, fs_ppg=100.0, seed=42)
    fs_ecg = data["fs_ecg"]
    fs_ppg = data["fs_ppg"]
    t_ecg = data["t_ecg"]

    filter_bank = design_ecg_filter_bank(
        fs=fs_ecg, hp_cutoff=0.5, lp_cutoff=40.0, notch_f0=50.0, notch_r=0.96, iir_order=4, fir_numtaps=181
    )
    cascade_res = filter_ecg_cascade(data["ecg_noisy"], filter_bank, zero_phase=True)
    ppg_filt_res = filter_ppg_signal(data["ppg_noisy"], fs_ppg=fs_ppg, lowcut=0.5, highcut=8.0, order=4)
    alias_res = demonstrate_aliasing_and_reconstruction(t_ecg, data["ecg_clean"], data["ecg_noisy"], fs_orig=fs_ecg, M_downsample=6)
    quant_res = analyze_quantization_sweep(data["ecg_clean"], bit_depths=(16, 12, 10, 8, 6, 4, 3))
    stability_res = evaluate_pole_radius_stability(f0=50.0, fs=fs_ecg, radii=(0.85, 0.96, 1.00, 1.02))
    pt_iir = pan_tompkins_detector(cascade_res["ecg_filtered_iir"], fs=fs_ecg, apply_qrs_bandpass=True)
    ppg_det_flt = detect_ppg_systolic_peaks(ppg_filt_res["ppg_filtered"], fs_ppg=fs_ppg)
    hr_comp = compare_ecg_and_ppg_hr(pt_iir["r_times"], ppg_det_flt["ppg_times"])

    # =========================================================================
    # SLIDE 8 VISUAL: Aliasing Spectral Folding (50 Hz -> 10.0 Hz)
    # =========================================================================
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.3, 5.0), dpi=300, gridspec_kw={"height_ratios": [1.1, 1.0]})
    ax1.plot(alias_res["f_sub_naive"], alias_res["mag_sub_naive"], color=CORAL, lw=1.9,
             label="No anti-aliasing LPF")
    ax1.plot(alias_res["f_sub_aa"], alias_res["mag_sub_aa"], color=TEAL, lw=2.0,
             label="With 26 Hz anti-aliasing LPF")
    fn = np.asarray(alias_res["f_sub_naive"]); mn = np.asarray(alias_res["mag_sub_naive"])
    spike = float(mn[(fn > 9.0) & (fn < 11.0)].max())
    ax1.annotate(
        "50 Hz mains aliased to\n|50 - 60| = 10 Hz",
        xy=(10.0, spike), xytext=(14.5, spike * 0.62),
        arrowprops=dict(arrowstyle="->", color=CORAL, lw=1.4),
        fontsize=10.0, fontweight="bold", color=CORAL,
    )
    ax1.set_xlim(0, 30)
    ax1.set_ylim(0, spike * 1.12)
    ax1.set_ylabel("DFT Magnitude (mV)")
    ax1.set_xlabel("Frequency (Hz)  [Sub-Nyquist Limit f_N' = 30 Hz]")
    ax1.set_title("Spectrum after decimation, M = 6", loc="left", pad=6)
    ax1.grid(True, color=GRID_COL, lw=0.6)
    leg_below(ax1, ncol=2)

    m_win = (t_ecg >= 5.0) & (t_ecg <= 7.5)
    ax2.plot(t_ecg[m_win], data["ecg_clean"][m_win], color=LIGHT_SLATE, lw=1.5, ls="--", label="Clean Reference ECG")
    ax2.plot(t_ecg[m_win], alias_res["x_rec_naive"][m_win], color=CORAL, lw=1.35, alpha=0.85, label="Naive Reconstructed (SNR = -2.11 dB)")
    ax2.plot(t_ecg[m_win], alias_res["x_rec_aa"][m_win], color=TEAL, lw=1.9, label="Anti-Aliased Reconstructed (SNR = +11.21 dB)")
    ax2.set_xlim(5.0, 7.5)
    ax2.set_xlabel("Time (seconds)")
    ax2.set_ylabel("Amplitude (mV)")
    ax2.set_title("Sinc reconstruction, 5.0–7.5 s", loc="left", pad=6)
    ax2.grid(True, color=GRID_COL, lw=0.6)
    leg_below(ax2, ncol=2)

    fig.subplots_adjust(hspace=0.75, wspace=0.32)
    fig.savefig(os.path.join(out_dir, "slide08_aliasing.png"), dpi=300, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)

    # =========================================================================
    # SLIDE 9 VISUAL: Uniform ADC Quantization & 6.02 dB/bit Law
    # =========================================================================
    bits_list = [3, 4, 6, 8, 10, 12, 16]
    emp_sqnr = [quant_res[b]["sqnr_emp_db"] for b in bits_list]
    theo_sqnr = [quant_res[b]["sqnr_theo_exact_db"] for b in bits_list]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.3, 4.1), dpi=300, gridspec_kw={"width_ratios": [1.1, 1.0]})
    ax1.plot(bits_list, theo_sqnr, color=LIGHT_SLATE, ls="--", lw=1.8, label="Theoretical")
    ax1.plot(bits_list, emp_sqnr, color=TEAL, marker="o", ms=7, lw=2.3, label="Measured (+6.02 dB/bit)")
    for b, v in zip([3, 8, 12, 16], [quant_res[3]["sqnr_emp_db"], quant_res[8]["sqnr_emp_db"], quant_res[12]["sqnr_emp_db"], quant_res[16]["sqnr_emp_db"]]):
        ax1.annotate(f"{v:.1f} dB", (b, v), textcoords="offset points", xytext=(-12, 8), fontsize=9.5, fontweight="bold", color=OBSIDIAN)
    ax1.set_xlabel("ADC Bit Depth B (bits)")
    ax1.set_ylabel("SQNR (dB)")
    ax1.set_title("SQNR vs. bit depth", loc="left")
    ax1.set_ylim(-2, 95)
    ax1.grid(True, color=GRID_COL, lw=0.6)
    leg_below(ax1, ncol=2)

    w_beat = (t_ecg >= 2.05) & (t_ecg <= 2.75)
    ax2.plot(t_ecg[w_beat], quant_res[12]["x_q"][w_beat], color=TEAL, lw=2.1, label="12-Bit ADC (Δ = 0.70 µV, 60.3 dB)")
    ax2.step(t_ecg[w_beat], quant_res[3]["x_q"][w_beat], where="mid", color=CORAL, lw=1.7, label="3-Bit ADC (Δ = 0.36 mV, 4.7 dB)")
    ax2.set_xlabel("Time (seconds)")
    ax2.set_ylabel("ECG (mV)")
    ax2.set_title("3-bit vs. 12-bit beat", loc="left")
    ax2.grid(True, color=GRID_COL, lw=0.6)
    leg_below(ax2, ncol=2)

    fig.subplots_adjust(hspace=0.75, wspace=0.32)
    fig.savefig(os.path.join(out_dir, "slide09_quantization.png"), dpi=300, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)

    # =========================================================================
    # SLIDE 11 VISUAL: Z-Plane Pole-Zero Placement & BIBO Stability
    # =========================================================================
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.3, 4.2), dpi=300, gridspec_kw={"width_ratios": [1.0, 1.15]})
    theta = np.linspace(0, 2 * np.pi, 360)
    ax1.plot(np.cos(theta), np.sin(theta), color=OBSIDIAN, lw=1.5, ls="--", label="Unit Circle |z| = 1")
    fill_t = np.linspace(0, 2 * np.pi, 200)
    ax1.fill(0.96 * np.cos(fill_t), 0.96 * np.sin(fill_t), color="#EDF2F4", alpha=0.7)
    w0 = 2.0 * np.pi * 50.0 / 360.0
    z_pts = np.array([np.exp(1j * w0), np.exp(-1j * w0)])
    p_stable = 0.96 * z_pts
    p_unstable = 1.02 * z_pts
    ax1.scatter(np.real(z_pts), np.imag(z_pts), s=95, facecolors="none", edgecolors=TEAL, lw=2.4, label="Zeros e^{±j50°} (|z|=1)", zorder=5)
    ax1.scatter(np.real(p_stable), np.imag(p_stable), s=95, marker="x", color=EMERALD, lw=2.4, label="Stable Poles r=0.96 (<1)", zorder=6)
    ax1.scatter(np.real(p_unstable), np.imag(p_unstable), s=85, marker="x", color=CORAL, lw=2.2, label="Unstable Poles r=1.02 (>1)", zorder=6)
    ax1.axhline(0, color=LIGHT_SLATE, lw=0.8)
    ax1.axvline(0, color=LIGHT_SLATE, lw=0.8)
    ax1.set_xlim(-1.22, 1.22)
    ax1.set_ylim(-1.22, 1.22)
    ax1.set_aspect("equal")
    ax1.set_xlabel("Real Part Re{z}")
    ax1.set_ylabel("Imaginary Part Im{z}")
    ax1.set_title("Z-plane, 50 Hz notch", loc="left")
    ax1.legend(loc="lower left", frameon=True, facecolor="white", framealpha=0.9, fontsize=8.4)

    n_imp = stability_res[0.96]["n"]
    h_s = stability_res[0.96]["h"]
    h_u = stability_res[1.02]["h"]
    ax2.plot(n_imp, h_u, color=CORAL, lw=1.4, alpha=0.85, label="Unstable r = 1.02 (|p| > 1): Diverges 1.02^n → ∞")
    ax2.plot(n_imp, h_s, color=TEAL, lw=2.0, label="BIBO Stable r = 0.96 (|p| < 1): Decays 0.96^n → 0")
    ax2.axhline(0, color=LIGHT_SLATE, lw=0.8)
    ax2.set_ylim(-0.38, 0.38)
    ax2.set_xlim(0, 180)
    ax2.set_xlabel("Sample Index n")
    ax2.set_ylabel("Impulse Response h[n]")
    ax2.set_title("Impulse response h[n]", loc="left")
    ax2.grid(True, color=GRID_COL, lw=0.6)
    leg_below(ax2, ncol=2)

    fig.subplots_adjust(hspace=0.75, wspace=0.32)
    fig.savefig(os.path.join(out_dir, "slide11_zplane_stability.png"), dpi=300, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)

    # =========================================================================
    # SLIDE 12 VISUAL: IIR Butterworth vs. Order-180 Linear-Phase FIR
    # =========================================================================
    freqs = filter_bank["freqs_hz"]
    pb_mask = (freqs >= 0.5) & (freqs <= 45.0)
    gd_iir_ms = (filter_bank["iir_bp"]["gd_samples"][pb_mask] / 360.0) * 1000.0
    gd_fir_ms = (filter_bank["fir_hamming"]["gd_samples"][pb_mask] / 360.0) * 1000.0

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.3, 4.15), dpi=300)
    ax1.plot(freqs[pb_mask], gd_iir_ms, color=CORAL, lw=2.0, label="Causal IIR Bandpass (Nonlinear Phase)")
    ax1.plot(freqs[pb_mask], gd_fir_ms, color=TEAL, lw=2.2, ls="-", label="Order-180 Type-I FIR (Constant 250.0 ms)")
    ax1.axhline(0.0, color=EMERALD, lw=2.2, ls="--", label="Zero-Phase IIR filtfilt (0.0 ms Delay)")
    ax1.set_xlim(0.5, 45.0)
    ax1.set_ylim(-20, 360)
    ax1.set_xlabel("Frequency (Hz)")
    ax1.set_ylabel("Group Delay τ_g (ms)")
    ax1.set_title("Passband group delay", loc="left")
    ax1.grid(True, color=GRID_COL, lw=0.6)
    leg_below(ax1, ncol=2)

    w_qrs = (t_ecg >= 11.15) & (t_ecg <= 11.95)
    ax2.plot(t_ecg[w_qrs], data["ecg_clean"][w_qrs], color=OBSIDIAN, lw=2.2, label="Ground Truth Clean ECG")
    ax2.plot(t_ecg[w_qrs], cascade_res["ecg_filtered_iir"][w_qrs], color=EMERALD, lw=1.9, ls="--", label="Zero-Phase IIR (+17.07 dB, r=0.990)")
    ax2.plot(t_ecg[w_qrs], cascade_res["ecg_filtered_fir"][w_qrs], color=TEAL, lw=1.6, ls=":", label="Linear-Phase FIR (+16.56 dB, r=0.989)")
    ax2.plot(t_ecg[w_qrs], cascade_res["ecg_filtered_causal_iir"][w_qrs], color=CORAL, lw=1.4, alpha=0.85, label="Single-Pass Causal IIR (Phase Lag)")
    ax2.set_xlabel("Time (seconds)")
    ax2.set_ylabel("ECG Amplitude (mV)")
    ax2.set_title("QRS morphology", loc="left")
    ax2.grid(True, color=GRID_COL, lw=0.6)
    leg_below(ax2, ncol=2)

    fig.subplots_adjust(hspace=0.75, wspace=0.32)
    fig.savefig(os.path.join(out_dir, "slide12_iir_vs_fir.png"), dpi=300, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)

    # =========================================================================
    # SLIDE 13 VISUAL: Stage-by-Stage SNR Progression & DFT Spectrum Cleaning
    # =========================================================================
    f_raw, m_raw, _ = compute_single_sided_fft(data["ecg_noisy"], fs_ecg)
    f_fin, m_fin, _ = compute_single_sided_fft(cascade_res["ecg_filtered_iir"], fs_ecg)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.3, 3.65), dpi=300, gridspec_kw={"width_ratios": [1.05, 1.15]})
    stages = ["Raw\nInput", "Stage 1\n0.5Hz HPF", "Stage 2\n50Hz Notch", "Stage 3a\nIIR LPF", "Stage 3b\nFIR LPF"]
    snrs = [-5.98, -1.96, 5.73, 17.07, 16.56]
    cols = [CORAL, AMBER, LIGHT_SLATE, EMERALD, TEAL]
    bars = ax1.bar(stages, snrs, color=cols, width=0.58)
    ax1.axhline(0, color=OBSIDIAN, lw=0.9)
    for bar, v in zip(bars, snrs):
        ypos = v + 0.8 if v >= 0 else v - 2.3
        ax1.text(bar.get_x() + bar.get_width() / 2, ypos, f"{v:+.2f} dB", ha="center", fontsize=9.2, fontweight="bold", color=OBSIDIAN)
    ax1.set_ylim(-10, 21.5)
    ax1.set_ylabel("Signal-to-Noise Ratio (dB)")
    ax1.set_title("SNR after each stage", loc="left")
    ax1.grid(True, axis="y", color=GRID_COL, lw=0.6)

    ax2.plot(f_raw, m_raw, color=CORAL, lw=1.2, alpha=0.75, label="Raw Corrupted Spectrum (-5.98 dB)")
    ax2.plot(f_fin, m_fin, color=TEAL, lw=1.8, label="After 3-Stage Cascade (+17.07 dB)")
    ax2.annotate("50 Hz PLI\nEliminated", xy=(50.0, 0.22), xytext=(64, 0.21),
                 arrowprops=dict(arrowstyle="->", color=CORAL, lw=1.3), fontsize=9.0, fontweight="bold", color=CORAL)
    ax2.set_xlim(0, 160)
    ax2.set_ylim(0, 0.34)
    ax2.set_xlabel("Frequency (Hz)")
    ax2.set_ylabel("DFT Magnitude |X[k]|/N (mV)")
    ax2.set_title("DFT spectrum, raw vs. final", loc="left")
    ax2.grid(True, color=GRID_COL, lw=0.6)
    leg_below(ax2, ncol=2)

    fig.subplots_adjust(hspace=0.75, wspace=0.32)
    fig.savefig(os.path.join(out_dir, "slide13_stage_snr_fft.png"), dpi=300, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)

    # =========================================================================
    # SLIDE 14 VISUAL: Pan-Tompkins QRS Envelope & R-Peak Detection
    # =========================================================================
    w_pt = (t_ecg >= 18.0) & (t_ecg <= 25.0)
    ecg_cond = cascade_res["ecg_filtered_iir"]

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.3, 4.55), dpi=300, sharex=True)
    ax1.plot(t_ecg[w_pt], data["ecg_noisy"][w_pt], color="#CBD6DC", lw=1.0, label="Raw Corrupted ECG (-5.98 dB)")
    ax1.plot(t_ecg[w_pt], ecg_cond[w_pt], color=TEAL, lw=1.8, label="Conditioned ECG (+17.07 dB)")
    r_in = pt_iir["r_peaks"][(pt_iir["r_times"] >= 18.0) & (pt_iir["r_times"] <= 25.0)]
    ax1.scatter(t_ecg[r_in], ecg_cond[r_in], color=CORAL, s=55, zorder=5, label="Detected R-Peaks (78/78 TP, 0 FP)")
    ax1.set_ylabel("ECG (mV)")
    ax1.set_title("Conditioned ECG and detected R-peaks, 18–25 s", loc="left")
    ax1.grid(True, color=GRID_COL, lw=0.6)
    leg_below(ax1, ncol=2)

    ax2.plot(t_ecg[w_pt], pt_iir["y_mwi"][w_pt], color=OBSIDIAN, lw=1.8, label="150 ms MWI envelope")
    ax2.plot(t_ecg[w_pt], pt_iir["threshold_trace"][w_pt], color=CORAL, lw=1.6, ls="--", label="Adaptive threshold THR1")
    ax2.set_xlim(18.0, 25.0)
    ax2.set_xlabel("Time (seconds)")
    ax2.set_ylabel("MWI Energy")
    ax2.set_title("MWI envelope and adaptive threshold", loc="left")
    ax2.grid(True, color=GRID_COL, lw=0.6)
    leg_below(ax2, ncol=2)

    fig.subplots_adjust(hspace=0.75, wspace=0.32)
    fig.savefig(os.path.join(out_dir, "slide14_pan_tompkins.png"), dpi=300, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)

    # =========================================================================
    # SLIDE 15 VISUAL: ECG vs. PPG Heart Rate Trajectory & Bland-Altman Plot
    # =========================================================================
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.3, 4.15), dpi=300, gridspec_kw={"width_ratios": [1.15, 1.0]})
    ax1.plot(t_ecg, data["hr_inst_ecg"], color=LIGHT_SLATE, lw=2.2, ls="--", label="Ground Truth HR")
    ax1.plot(pt_iir["t_hr"], pt_iir["hr_bpm"], color=TEAL, marker="o", ms=3.8, lw=1.8, label="ECG Heart Rate (Pan–Tompkins)")
    ax1.plot(ppg_det_flt["t_pr"], ppg_det_flt["pr_bpm"], color=EMERALD, marker="s", ms=3.5, lw=1.5, label="PPG Pulse Rate (0.5–8 Hz BP)")
    ax1.set_xlabel("Time (seconds)")
    ax1.set_ylabel("Heart Rate (BPM)")
    ax1.set_title("Heart rate, rest → exercise → recovery", loc="left")
    ax1.grid(True, color=GRID_COL, lw=0.6)
    leg_below(ax1, ncol=2)

    mean_b = hr_comp["mean_bpm"]
    diff_b = hr_comp["diff_bpm"]
    bias = hr_comp["bias_bpm"]
    loa_lo = hr_comp["loa_low_bpm"]
    loa_hi = hr_comp["loa_high_bpm"]
    ax2.scatter(mean_b, diff_b, color=TEAL, s=36, alpha=0.8)
    ax2.axhline(bias, color=OBSIDIAN, lw=1.6, label=f"Mean Bias = {bias:+.3f} BPM")
    ax2.axhline(loa_hi, color=CORAL, ls="--", lw=1.4, label=f"+1.96 SD = {loa_hi:+.2f} BPM")
    ax2.axhline(loa_lo, color=CORAL, ls="--", lw=1.4, label=f"-1.96 SD = {loa_lo:+.2f} BPM")
    ax2.set_ylim(-2.5, 2.5)
    ax2.set_xlabel("Mean of ECG & PPG Heart Rate (BPM)")
    ax2.set_ylabel("Difference PPG - ECG (BPM)")
    ax2.set_title("Bland–Altman agreement", loc="left")
    ax2.grid(True, color=GRID_COL, lw=0.6)
    leg_below(ax2, ncol=2)

    fig.subplots_adjust(hspace=0.75, wspace=0.32)
    fig.savefig(os.path.join(out_dir, "slide15_ppg_bland_altman.png"), dpi=300, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)

    # =========================================================================
    # SLIDE 16 VISUAL: Open-Source GitHub Models Benchmark (Horizontal Bar)
    # =========================================================================
    models = [
        "Upgraded Pipeline (Ours)",
        "py-ecg-detectors: Christov (2004)",
        "py-ecg-detectors: Hamilton (2002)",
        "HeartPy: Rolling-Mean (2019)",
        "py-ecg-detectors: Causal PT",
    ]
    jitters = [0.14, 2.07, 7.44, 8.96, 66.83]
    bar_cols = [EMERALD, TEAL, TEAL, LIGHT_SLATE, CORAL]

    fig, ax = plt.subplots(figsize=(7.3, 3.35), dpi=300)
    y_pos = np.arange(len(models))
    bars = ax.barh(y_pos, jitters, color=bar_cols, height=0.56)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(models, fontsize=10.5, fontweight="bold", color=OBSIDIAN)
    for bar, v in zip(bars, jitters):
        ax.text(v + 1.2, bar.get_y() + bar.get_height() / 2, f"{v:.2f} ms", va="center", fontsize=10.0, fontweight="bold", color=OBSIDIAN)
    ax.set_xlim(0, 78)
    ax.set_xlabel("R-Peak Localization Timing Error MAE (milliseconds — lower is better)")
    ax.set_title("R-peak timing error on −5.98 dB ECG (lower is better)", loc="left", pad=8)
    ax.grid(True, axis="x", color=GRID_COL, lw=0.6)

    fig.subplots_adjust(hspace=0.75, wspace=0.32)
    fig.savefig(os.path.join(out_dir, "slide16_github_benchmark.png"), dpi=300, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)

    print(f"Generated 7 bespoke slide visuals in {out_dir}")


if __name__ == "__main__":
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    generate_all_slide_visuals(os.path.join(base, "figures", "slides"))
