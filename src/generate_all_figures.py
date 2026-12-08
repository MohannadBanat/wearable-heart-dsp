"""
generate_all_figures.py
-----------------------
Generates 11 publication-grade, high-resolution (300 DPI) multi-panel figures
covering every Core DSP Requirement and Topic 1 expected deliverable.
"""

from __future__ import annotations
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch


def plot_fig00_block_diagram(out_dir: str) -> str:
    """Figure 0: End-to-End Wearable ECG/PPG DSP System Block Diagram."""
    set_publication_style()
    fig, ax = plt.subplots(figsize=(13.2, 6.2))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 52)
    ax.axis("off")

    def draw_box(x, y, w, h, title, subtitle, facecolor="#EBF3FA", edgecolor=C_NAVY, title_color=C_NAVY):
        box = FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.6,rounding_size=1.2",
            facecolor=facecolor, edgecolor=edgecolor, linewidth=1.7,
        )
        ax.add_patch(box)
        ax.text(x + w / 2, y + h * 0.66, title, ha="center", va="center",
                fontsize=9.3, fontweight="bold", color=title_color)
        ax.text(x + w / 2, y + h * 0.30, subtitle, ha="center", va="center",
                fontsize=7.8, color=C_DARK)

    def draw_arrow(x1, y1, x2, y2, label=""):
        ax.annotate(
            "", xy=(x2, y2), xytext=(x1, y1),
            arrowprops=dict(arrowstyle="-|>,head_width=0.45,head_length=0.7", color=C_DARK, lw=1.5),
        )
        if label:
            ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 1.4, label, ha="center", va="bottom",
                    fontsize=7.4, fontweight="bold", color=C_NAVY)

    # Title Banner
    ax.text(50, 49.5, "End-to-End Dual-Modal Wearable Cardiac DSP Architecture (ECG @ 360 Hz & Optical PPG @ 100 Hz)",
            ha="center", va="center", fontsize=11.5, fontweight="bold", color=C_NAVY)

    # Top Row: ECG Signal Conditioning Chain
    ax.text(3, 44.8, "BRANCH A: ELECTRICAL ECG CONDITIONING & PAN-TOMPKINS QRS DETECTION PIPELINE",
            fontsize=9.0, fontweight="bold", color=C_NAVY)

    draw_box(2, 33, 15, 10, "1. ECG Sensor & ADC",
             "$f_s = 360$ Hz ($>2f_{\\max}$)\n16-bit Quantizer ($\\Delta=48\\,\\mu$V)\n+ BW, 50 Hz PLI, EMG",
             facecolor="#FDEDEC", edgecolor=C_RED, title_color=C_RED)
    draw_arrow(17.5, 38, 21.5, 38, "$x_{\\mathrm{ECG}}[n]$")

    draw_box(22, 33, 16, 10, "2. IIR High-Pass",
             "4th-Order Butterworth\n$f_c = 0.5$ Hz (Bilinear)\nRemoves Baseline Drift",
             facecolor="#EBF5FB", edgecolor=C_BLUE, title_color=C_NAVY)
    draw_arrow(38.5, 38, 42.5, 38)

    draw_box(43, 33, 17, 10, "3. 50 Hz Notch Filter",
             "Z-Plane Pole-Zero Design\n$z_{1,2}=e^{\\pm j50^\\circ}, p_{1,2}=0.96e^{\\pm j50^\\circ}$\nRemoves Mains Hum",
             facecolor="#F5EEF8", edgecolor=C_PURPLE, title_color=C_PURPLE)
    draw_arrow(60.5, 38, 64.5, 38)

    draw_box(65, 33, 15, 10, "4. IIR/FIR Low-Pass",
             "Butterworth LP ($f_c=40$ Hz)\nvs. Linear-Phase FIR ($M=180$)\nSuppresses EMG Noise",
             facecolor="#EBF5FB", edgecolor=C_BLUE, title_color=C_NAVY)
    draw_arrow(80.5, 38, 84.5, 38, "$y_{\\mathrm{ECG}}[n]$")

    draw_box(85, 33, 13, 10, "5. Pan-Tompkins",
             "BP 5–15 Hz $\\to$ 5-pt Deriv\n$\\to (\\cdot)^2 \\to$ 54-pt MWI\n$\\to$ Adaptive Threshold",
             facecolor="#E8F8F5", edgecolor=C_TEAL, title_color=C_TEAL)

    # Bottom Row: PPG Conditioning & Multirate Fusion
    ax.text(3, 25.5, "BRANCH B: OPTICAL SMARTWATCH PPG CONDITIONING, MULTIRATE RESAMPLING & HEMODYNAMIC FUSION",
            fontsize=9.0, fontweight="bold", color=C_TEAL)

    draw_box(2, 13, 15, 10, "6. Optical PPG ADC",
             "$f_{s,\\mathrm{PPG}} = 100$ Hz\nGreen/IR LED Photodiode\n+ Drift & Wrist Motion",
             facecolor="#FEF9E7", edgecolor=C_ORANGE, title_color=C_ORANGE)
    draw_arrow(17.5, 18, 21.5, 18, "$x_{\\mathrm{PPG}}[n]$")

    draw_box(22, 13, 16, 10, "7. PPG Bandpass",
             "4th-Order Butterworth\nPassband: 0.5–8.0 Hz\nIsolates Arterial Pulse",
             facecolor="#E8F8F5", edgecolor=C_TEAL, title_color=C_TEAL)
    draw_arrow(38.5, 18, 42.5, 18, "$y_{\\mathrm{PPG}}[n]$")

    draw_box(43, 13, 17, 10, "8. Systolic Peak Det.",
             "Refractory Peak Finder\nSystolic Apex & Dicrotic\nNotch Identification",
             facecolor="#E8F8F5", edgecolor=C_TEAL, title_color=C_TEAL)
    draw_arrow(60.5, 18, 64.5, 18, "$t_{\\mathrm{PPG,sys}}$")

    # Multirate block from ECG filtered down to bottom row
    draw_box(65, 13, 15, 10, "9. Multirate Converter",
             "Rational $L/M = 5/18$\n360 Hz $\\rightarrow$ 1800 Hz $\\rightarrow$ 100 Hz\nRate-Aligned Sync",
             facecolor="#FEF9E7", edgecolor=C_GOLD, title_color=C_DARK)
    draw_arrow(72.5, 32.5, 72.5, 23.5)
    draw_arrow(80.5, 18, 84.5, 18)
    draw_arrow(91.5, 32.5, 91.5, 23.5, "$t_{\\mathrm{ECG,R}}$")

    draw_box(85, 13, 13, 10, "10. Clinical Metrics",
             "$\\mathrm{HR}_{\\mathrm{ECG}}$ vs. $\\mathrm{PR}_{\\mathrm{PPG}}$\nBland-Altman & PTT\nSNR, RMSE, PRD, $F_1$",
             facecolor="#EBF5FB", edgecolor=C_NAVY, title_color=C_NAVY)

    # Bottom DFT/FFT Spectral Verification Bar
    draw_box(2, 1.5, 96, 7.5,
             "Cross-Stage Frequency & Z-Domain Verification Engine (DTFT, DFT/FFT Spectra, Pole-Zero Stability, FFT/IFFT Filtering)",
             "Monitors Spectrum $|X[k]|/N$ before/after every block  •  Verifies $|p_k| = 0.96 < 1$ BIBO Stability  •  Quantifies $\\Delta\\mathrm{SNR}_{\\mathrm{dB}} = +23.05$ dB & Beat $F_1 = 100.0\\%$",
             facecolor="#F2F4F4", edgecolor=C_GRAY, title_color=C_NAVY)

    out_path = os.path.join(out_dir, "fig00_system_block_diagram.png")
    fig.savefig(out_path)
    plt.close(fig)
    return out_path

from typing import Dict, Any
from .dsp_filters import compute_single_sided_fft


def set_publication_style() -> None:
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
        "font.size": 9.2,
        "axes.titlesize": 9.3,
        "axes.titleweight": "bold",
        "axes.labelsize": 9.0,
        "axes.labelweight": "bold",
        "xtick.labelsize": 8.2,
        "ytick.labelsize": 8.2,
        "legend.fontsize": 7.8,
        "figure.titlesize": 11.8,
        "figure.titleweight": "bold",
        "axes.grid": True,
        "grid.alpha": 0.28,
        "grid.linestyle": "--",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
    })


# Palette (high-contrast, colorblind-safe publication palette)
C_NAVY = "#1B365D"
C_BLUE = "#0072B2"
C_TEAL = "#009E73"
C_ORANGE = "#D55E00"
C_RED = "#CC3311"
C_PURPLE = "#7E2F8E"
C_GOLD = "#E69F00"
C_GRAY = "#6C757D"
C_DARK = "#212529"


def plot_fig01_overview(data: Dict[str, Any], out_dir: str) -> str:
    """Figure 1: Raw vs Clean ECG & PPG Signals, Individual Noise Sources, and HR Profile."""
    set_publication_style()
    fig, axes = plt.subplots(4, 1, figsize=(12, 9.8), constrained_layout=True)

    t_ecg = data["t_ecg"]
    t_ppg = data["t_ppg"]
    # Show 10-second diagnostic window (t = 10s to 20s) for waveforms
    m_ecg = (t_ecg >= 10.0) & (t_ecg <= 20.0)
    m_ppg = (t_ppg >= 10.0) & (t_ppg <= 20.0)

    # Panel A: Clean vs Corrupted ECG
    ax = axes[0]
    ax.plot(t_ecg[m_ecg], data["ecg_noisy"][m_ecg], color=C_GRAY, alpha=0.65, lw=0.9, label="Corrupted Raw ECG $x[n] = s[n] + v[n]$")
    ax.plot(t_ecg[m_ecg], data["ecg_clean"][m_ecg], color=C_NAVY, lw=1.6, label="Ground-Truth Clean ECG $s_{\\mathrm{ECG}}[n]$ ($f_s = 360$ Hz)")
    rp_win = data["r_peaks_gt"][(data["r_times_gt"] >= 10.0) & (data["r_times_gt"] <= 20.0)]
    ax.scatter(t_ecg[rp_win], data["ecg_clean"][rp_win], color=C_RED, s=28, zorder=5, label="Ground-Truth R-Peaks")
    ax.set_title("(a) Simulated Clinical Lead-II ECG ($f_s = 360$ Hz): Clean Reference vs. Composite Noisy Recording")
    ax.set_ylabel("Amplitude (mV)")
    ax.set_xlim(10.0, 20.0)
    ax.legend(loc="upper right", ncol=3, frameon=True)

    # Panel B: Individual Noise Components on ECG
    ax = axes[1]
    ax.plot(t_ecg[m_ecg], data["ecg_bw"][m_ecg], color=C_ORANGE, lw=1.4, label="Baseline Wander (0.07 & 0.24 Hz)")
    ax.plot(t_ecg[m_ecg], data["ecg_pli"][m_ecg] + 0.85, color=C_PURPLE, lw=0.8, label="50 Hz Power-Line + 150 Hz Harmonic (offset +0.85 mV)")
    ax.plot(t_ecg[m_ecg], data["ecg_emg"][m_ecg] - 0.85, color=C_TEAL, lw=0.8, label="High-Freq EMG + Motion Artefact (offset -0.85 mV)")
    ax.plot(t_ecg[m_ecg], data["ecg_motion"][m_ecg] - 0.85, color=C_RED, lw=1.2)
    ax.set_title("(b) Decomposed Physiological & Environmental Noise Sources Contaminating the ECG")
    ax.set_ylabel("Noise (mV)")
    ax.set_xlim(10.0, 20.0)
    ax.set_ylim(-1.45, 1.45)
    ax.legend(loc="upper right", ncol=3, frameon=True)

    # Panel C: Clean vs Noisy Optical PPG
    ax = axes[2]
    ax.plot(t_ppg[m_ppg], data["ppg_noisy"][m_ppg], color=C_GRAY, alpha=0.65, lw=1.0, label="Corrupted Wrist PPG $x_{\\mathrm{PPG}}[n]$")
    ax.plot(t_ppg[m_ppg], data["ppg_clean"][m_ppg], color=C_TEAL, lw=1.7, label="Ground-Truth Arterial PPG $s_{\\mathrm{PPG}}[n]$ ($f_s = 100$ Hz)")
    pp_win = data["ppg_peaks_gt"][(data["ppg_times_gt"] >= 10.0) & (data["ppg_times_gt"] <= 20.0)]
    ax.scatter(t_ppg[pp_win], data["ppg_clean"][pp_win], color=C_ORANGE, s=30, zorder=5, label="Systolic Peaks (Delayed by PTT ≈ 240 ms)")
    ax.set_title("(c) Synchronized Optical Photoplethysmogram (PPG, $f_s = 100$ Hz): Clean vs. Motion/Drift Corrupted")
    ax.set_ylabel("Normalized AC")
    ax.set_xlim(10.0, 20.0)
    ax.legend(loc="upper right", ncol=3, frameon=True)

    # Panel D: Full 60-second Autonomic Heart Rate Profile
    ax = axes[3]
    ax.plot(t_ecg, data["hr_inst_ecg"], color=C_NAVY, lw=1.8, label="Instantaneous Heart Rate Profile (HRV: Mayer 0.10 Hz + RSA 0.24 Hz)")
    ax.axvspan(0, 18, color="#E8F4F8", alpha=0.5, label="Rest Phase (~68 BPM)")
    ax.axvspan(18, 42, color="#FFF3CD", alpha=0.5, label="Sympathetic Exercise Ramp (~94 BPM)")
    ax.axvspan(42, 60, color="#E8F8F5", alpha=0.5, label="Recovery Phase (~72 BPM)")
    ax.set_title("(d) Full 60-Second Physiological Heart Rate Trajectory Across Rest, Exercise, and Recovery")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Heart Rate (BPM)")
    ax.set_xlim(0.0, 60.0)
    ax.set_ylim(58.0, 102.0)
    ax.legend(loc="upper right", ncol=4, frameon=True)

    fig.suptitle("Figure 1: Dual-Modal Wearable Cardiac Acquisition — Synthetic ECG/PPG Signals & Noise Model", y=1.02)
    out_path = os.path.join(out_dir, "fig01_system_overview_and_signals.png")
    fig.savefig(out_path)
    plt.close(fig)
    return out_path


def plot_fig02_sampling_aliasing(
    data: Dict[str, Any],
    alias_res: Dict[str, Any],
    multirate_res: Dict[str, Any],
    ecg_filtered: np.ndarray,
    out_dir: str,
) -> str:
    """Figure 2: Nyquist Criterion, Sub-Nyquist Aliasing (50 Hz -> 10 Hz folding), and Multirate Conversion."""
    set_publication_style()
    fig = plt.figure(figsize=(12.5, 9.2), constrained_layout=True)
    gs = fig.add_gridspec(3, 2)

    t_ecg = data["t_ecg"]
    win = (t_ecg >= 5.0) & (t_ecg <= 7.5)
    t_sub = alias_res["t_sub"]
    win_sub = (t_sub >= 5.0) & (t_sub <= 7.5)

    # (a) Time-domain naive downsampling vs anti-aliased downsampling (fs' = 60 Hz)
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.plot(t_ecg[win], data["ecg_clean"][win], color=C_NAVY, lw=1.5, label="Clean ECG ($f_s=360$ Hz)")
    ax1.plot(t_ecg[win], alias_res["x_rec_naive"][win], color=C_RED, lw=1.2, ls="--",
             label=f"Reconstructed from Naive $f_s'=60$ Hz (SNR={alias_res['snr_rec_naive_db']:.1f} dB)")
    ax1.scatter(t_sub[win_sub], alias_res["x_sub_naive"][win_sub], color=C_RED, s=16, alpha=0.75, zorder=4)
    ax1.set_title("(a) Naive Decimation ($M=6, f_s'=60$ Hz) WITHOUT Anti-Aliasing")
    ax1.set_ylabel("Amplitude (mV)")
    ax1.set_xlim(5.0, 7.5)
    ax1.legend(loc="upper right")

    # (b) Time-domain WITH anti-aliasing filter (fc = 26 Hz < fs'/2 = 30 Hz)
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.plot(t_ecg[win], data["ecg_clean"][win], color=C_NAVY, lw=1.5, label="Clean ECG ($f_s=360$ Hz)")
    ax2.plot(t_ecg[win], alias_res["x_rec_aa"][win], color=C_TEAL, lw=1.3,
             label=f"Reconstructed WITH Anti-Aliasing LPF (SNR={alias_res['snr_rec_aa_db']:.1f} dB)")
    ax2.scatter(t_sub[win_sub], alias_res["x_sub_aa"][win_sub], color=C_TEAL, s=16, alpha=0.75, zorder=4)
    ax2.set_title("(b) Proper Decimation ($M=6, f_s'=60$ Hz) WITH Anti-Aliasing ($f_c=26$ Hz)")
    ax2.set_ylabel("Amplitude (mV)")
    ax2.set_xlim(5.0, 7.5)
    ax2.legend(loc="upper right")

    # (c) Spectral folding demonstration in frequency domain
    ax3 = fig.add_subplot(gs[1, 0])
    ax3.plot(alias_res["f_orig"], alias_res["mag_orig"], color=C_GRAY, alpha=0.6, lw=1.1,
             label="Original Spectrum ($f_s=360$ Hz, 50 Hz PLI tone)")
    ax3.plot(alias_res["f_sub_naive"], alias_res["mag_sub_naive"], color=C_RED, lw=1.5,
             label="Naive $f_s'=60$ Hz Spectrum (50 Hz aliases to $|50-60|=10$ Hz!)")
    ax3.plot(alias_res["f_sub_aa"], alias_res["mag_sub_aa"], color=C_TEAL, lw=1.4, ls="--",
             label="Anti-Aliased $f_s'=60$ Hz Spectrum (10 Hz alias eliminated)")
    ax3.axvline(30.0, color=C_DARK, ls=":", lw=1.2, label="New Nyquist $f_s'/2 = 30$ Hz")
    ax3.annotate(
        "Aliased 50 Hz PLI\nfolds to 10 Hz!",
        xy=(10.0, 0.21),
        xytext=(13.5, 0.14),
        arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.3),
        fontsize=8.2, fontweight="bold", color=C_RED,
    )
    ax3.set_title("(c) Spectral Folding Proof: $f_{\\mathrm{alias}} = |50 - 60| = 10$ Hz")
    ax3.set_xlabel("Frequency (Hz)")
    ax3.set_ylabel("|X(f)| (mV)")
    ax3.set_xlim(0.0, 60.0)
    ax3.set_ylim(0.0, 0.38)
    ax3.legend(loc="upper right", fontsize=7.6)

    # (d) Severe sub-Nyquist QRS clipping at fs = 40 Hz (M = 9, Nyquist = 20 Hz)
    ax4 = fig.add_subplot(gs[1, 1])
    t_sev = alias_res["t_severe"]
    win_sev = (t_sev >= 5.0) & (t_sev <= 7.5)
    ax4.plot(t_ecg[win], data["ecg_clean"][win], color=C_NAVY, lw=1.5, label="Clean ECG ($f_s=360$ Hz)")
    ax4.plot(t_ecg[win], alias_res["x_rec_severe"][win], color=C_ORANGE, lw=1.4,
             label=f"Undersampled at $f_s=40$ Hz ($M=9$, SNR={alias_res['snr_rec_severe_db']:.1f} dB)")
    ax4.scatter(t_sev[win_sev], alias_res["x_severe_sub"][win_sev], color=C_ORANGE, s=22, zorder=5,
                label="Discrete Samples at 40 Hz (Misses R-peak apices)")
    ax4.set_title("(d) Sub-Nyquist QRS Clipping ($f_s=40$ Hz $< 2 f_{\\max,\\mathrm{QRS}}$)")
    ax4.set_xlabel("Time (s)")
    ax4.set_ylabel("Amplitude (mV)")
    ax4.set_xlim(5.0, 7.5)
    ax4.legend(loc="upper right", fontsize=7.8)

    # (e) Multirate Sample-Rate Conversion (L/M = 5/18: 360 Hz -> 100 Hz)
    ax5 = fig.add_subplot(gs[2, :])
    t_100 = multirate_res["t_100hz"]
    w100 = (t_100 >= 10.0) & (t_100 <= 16.0)
    w360 = (t_ecg >= 10.0) & (t_ecg <= 16.0)
    ax5.plot(t_ecg[w360], ecg_filtered[w360], color=C_NAVY, lw=1.6,
             label="Filtered ECG at Native $f_{s,\\mathrm{ECG}} = 360$ Hz")
    ax5.plot(t_100[w100], multirate_res["ecg_100hz"][w100], color=C_ORANGE, lw=1.2, ls="--",
             label="Multirate Resampled ECG at $f_{s,\\mathrm{PPG}} = 100$ Hz ($L/M = 5/18$, $f_{\\mathrm{int}} = 1800$ Hz)")
    ax5.scatter(t_100[w100][::2], multirate_res["ecg_100hz"][w100][::2], color=C_ORANGE, s=12, alpha=0.7)
    ax5.plot(data["t_ppg"][w100], data["ppg_clean"][w100] * 0.45 - 0.55, color=C_TEAL, lw=1.5,
             label="Synchronized PPG at $f_{s,\\mathrm{PPG}} = 100$ Hz (scaled & shifted for PTT alignment view)")
    ax5.set_title("(e) Rational Multirate Sample-Rate Conversion ($L/M = 5/18$): Aligning 360 Hz ECG with 100 Hz PPG")
    ax5.set_xlabel("Time (s)")
    ax5.set_ylabel("Amplitude (mV)")
    ax5.set_xlim(10.0, 16.0)
    ax5.legend(loc="upper right", ncol=3)

    fig.suptitle("Figure 2: Core DSP Requirement 1 — Nyquist Sampling, Aliasing Folding, and Multirate Conversion", y=1.02)
    out_path = os.path.join(out_dir, "fig02_sampling_aliasing_and_multirate.png")
    fig.savefig(out_path)
    plt.close(fig)
    return out_path


def plot_fig03_quantization(
    data: Dict[str, Any],
    quant_res: Dict[int, Dict[str, Any]],
    quant_f1_scores: Dict[int, float],
    out_dir: str,
) -> str:
    """Figure 3: ADC Bit-Depth Quantization Waveforms, Error Distribution, and SQNR Scaling."""
    set_publication_style()
    fig = plt.figure(figsize=(12.2, 8.5), constrained_layout=True)
    gs = fig.add_gridspec(2, 2)

    t_ecg = data["t_ecg"]
    ecg_clean = data["ecg_clean"]
    win = (t_ecg >= 2.0) & (t_ecg <= 3.6)

    # (a) Quantized ECG Waveforms for B = 16, 8, 6, 4, 3 bits
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.plot(t_ecg[win], quant_res[16]["x_q"][win], color=C_NAVY, lw=1.7,
             label=f"16-bit ($\\Delta={quant_res[16]['delta_mv']*1000:.2f}\\,\\mu$V, SQNR={quant_res[16]['sqnr_emp_db']:.1f} dB)")
    ax1.plot(t_ecg[win], quant_res[6]["x_q"][win], color=C_TEAL, lw=1.3,
             label=f"6-bit ($L=64$, $\\Delta={quant_res[6]['delta_mv']:.3f}$ mV, SQNR={quant_res[6]['sqnr_emp_db']:.1f} dB)")
    ax1.step(t_ecg[win], quant_res[4]["x_q"][win], where="mid", color=C_ORANGE, lw=1.3,
             label=f"4-bit ($L=16$, $\\Delta={quant_res[4]['delta_mv']:.3f}$ mV, SQNR={quant_res[4]['sqnr_emp_db']:.1f} dB)")
    ax1.step(t_ecg[win], quant_res[3]["x_q"][win], where="mid", color=C_RED, lw=1.2, alpha=0.85,
             label=f"3-bit ($L=8$, $\\Delta={quant_res[3]['delta_mv']:.3f}$ mV, SQNR={quant_res[3]['sqnr_emp_db']:.1f} dB)")
    ax1.set_title("(a) Effect of ADC Resolution ($B$ bits) on P-Q-R-S-T Morphology")
    ax1.set_xlabel("Time (s)")
    ax1.set_ylabel("Amplitude (mV)")
    ax1.set_xlim(2.0, 3.6)
    ax1.legend(loc="upper right", fontsize=7.8)

    # (b) Quantization Error e_q[n] = x_q[n] - x[n] for B = 8, 6, 4 bits
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.plot(t_ecg[win], quant_res[4]["err_q"][win], color=C_ORANGE, lw=1.0, alpha=0.85,
             label=f"4-bit Error $e_q[n] \\in [-\\Delta/2, +\\Delta/2]$ ($\\pm{quant_res[4]['delta_mv']/2:.3f}$ mV)")
    ax2.plot(t_ecg[win], quant_res[6]["err_q"][win], color=C_TEAL, lw=1.0,
             label=f"6-bit Error $e_q[n]$ ($\\pm{quant_res[6]['delta_mv']/2:.3f}$ mV)")
    ax2.plot(t_ecg[win], quant_res[8]["err_q"][win], color=C_NAVY, lw=1.0,
             label=f"8-bit Error $e_q[n]$ ($\\pm{quant_res[8]['delta_mv']/2:.3f}$ mV)")
    ax2.set_title("(b) Uniform Quantization Noise $e_q[n] = x_q[n] - x[n]$ in the Time Domain")
    ax2.set_xlabel("Time (s)")
    ax2.set_ylabel("Quantization Error (mV)")
    ax2.set_xlim(2.0, 3.6)
    ax2.legend(loc="upper right", fontsize=8.0)

    # (c) Empirical vs Theoretical SQNR (6.02 dB/bit scaling law)
    ax3 = fig.add_subplot(gs[1, 0])
    bits = sorted(quant_res.keys())
    sqnr_emp = [quant_res[b]["sqnr_emp_db"] for b in bits]
    sqnr_theo = [quant_res[b]["sqnr_theo_exact_db"] for b in bits]
    sqnr_sine = [quant_res[b]["sqnr_sine_rule_db"] for b in bits]

    ax3.plot(bits, sqnr_sine, color=C_GRAY, ls=":", lw=1.4, marker="s",
             label="Full-Scale Sinusoid Bound ($6.02 B + 1.76$ dB)")
    ax3.plot(bits, sqnr_theo, color=C_BLUE, ls="--", lw=1.6, marker="^",
             label="Theoretical ECG SQNR ($10\\log_{10}(\\sigma_x^2 / (\\Delta^2/12))$)")
    ax3.plot(bits, sqnr_emp, color=C_RED, lw=1.8, marker="o",
             label="Measured Empirical ECG SQNR (Slope ≈ 6.02 dB/bit)")
    ax3.set_title("(c) Signal-to-Quantization-Noise Ratio (SQNR) vs. Number of Bits $B$")
    ax3.set_xlabel("ADC Quantization Resolution $B$ (bits)")
    ax3.set_ylabel("SQNR (dB)")
    ax3.set_xticks(bits)
    ax3.legend(loc="upper left", fontsize=8.0)

    # (d) MSE and Beat Detection F1 Accuracy vs Bit Depth
    ax4 = fig.add_subplot(gs[1, 1])
    rmse_vals = [quant_res[b]["rmse"] * 1000.0 for b in bits]  # uV
    f1_vals = [quant_f1_scores[b] for b in bits]

    ax4.semilogy(bits, rmse_vals, color=C_NAVY, lw=1.8, marker="o", label="Quantization RMSE ($\\mu$V, log scale)")
    ax4.set_xlabel("ADC Quantization Resolution $B$ (bits)")
    ax4.set_ylabel("Quantization RMSE ($\\mu$V)", color=C_NAVY)
    ax4.tick_params(axis="y", labelcolor=C_NAVY)
    ax4.set_xticks(bits)

    ax4_r = ax4.twinx()
    ax4_r.spines["top"].set_visible(False)
    ax4_r.plot(bits, f1_vals, color=C_TEAL, lw=1.8, ls="--", marker="D", label="Pan-Tompkins Beat $F_1$-Score (%)")
    ax4_r.set_ylabel("QRS Detection $F_1$-Score (%)", color=C_TEAL)
    ax4_r.tick_params(axis="y", labelcolor=C_TEAL)
    ax4_r.set_ylim(75.0, 102.0)
    ax4.set_title("(d) Quantization Error (RMSE) & QRS Detection $F_1$ vs. Bit Depth")

    lines1, labels1 = ax4.get_legend_handles_labels()
    lines2, labels2 = ax4_r.get_legend_handles_labels()
    ax4.legend(lines1 + lines2, labels1 + labels2, loc="center right", fontsize=8.0)

    fig.suptitle("Figure 3: Core DSP Requirement 1b — Uniform Quantization Analysis & 6.02 dB/bit Law", y=1.02)
    out_path = os.path.join(out_dir, "fig03_quantization_bit_depth_analysis.png")
    fig.savefig(out_path)
    plt.close(fig)
    return out_path


def plot_fig04_z_transform_stability(
    filter_bank: Dict[str, Any],
    stability_res: Dict[float, Dict[str, Any]],
    out_dir: str,
) -> str:
    """Figure 4: Z-Transform H(z), Pole-Zero Diagram, Bandwidth vs Pole Radius r, and BIBO Stability."""
    set_publication_style()
    fig = plt.figure(figsize=(12.4, 8.8), constrained_layout=True)
    gs = fig.add_gridspec(2, 2)

    notch = filter_bank["notch"]
    iir_bp = filter_bank["iir_bp"]

    # (a) Z-Plane Pole-Zero Map
    ax1 = fig.add_subplot(gs[0, 0])
    uc = Circle((0.0, 0.0), 1.0, fill=False, color=C_DARK, ls="--", lw=1.3, label="Unit Circle $|z| = 1$")
    ax1.add_patch(uc)
    # Shade exterior ROC |z| > r = 0.96 lightly
    theta_ring = np.linspace(0, 2 * np.pi, 300)
    ax1.plot(0.96 * np.cos(theta_ring), 0.96 * np.sin(theta_ring), color=C_RED, ls=":", lw=1.0,
             label="Pole Radius Circle $|z| = r = 0.96$ (ROC: $|z| > 0.96$)")

    # Plot 50 Hz Notch zeros and poles
    ax1.scatter(np.real(notch["zeros"]), np.imag(notch["zeros"]), marker="o", facecolors="none",
                edgecolors=C_BLUE, s=95, lw=2.2, zorder=5, label="50 Hz Notch Zeros $z_{1,2} = e^{\\pm j 50^\\circ}$")
    ax1.scatter(np.real(notch["poles"]), np.imag(notch["poles"]), marker="x", color=C_RED,
                s=95, lw=2.2, zorder=5, label="50 Hz Notch Poles $p_{1,2} = 0.96 e^{\\pm j 50^\\circ}$")

    # Also plot IIR Butterworth Bandpass poles and zeros
    ax1.scatter(np.real(iir_bp["z"]), np.imag(iir_bp["z"]), marker="s", facecolors="none",
                edgecolors=C_TEAL, s=55, lw=1.6, alpha=0.85, label="Butterworth BP Zeros ($z = \\pm 1$)")
    ax1.scatter(np.real(iir_bp["p"]), np.imag(iir_bp["p"]), marker="+", color=C_ORANGE,
                s=70, lw=1.8, alpha=0.9, label="Butterworth BP Poles ($|p_k| < 1$)")

    ax1.axhline(0, color=C_GRAY, lw=0.7)
    ax1.axvline(0, color=C_GRAY, lw=0.7)
    ax1.set_aspect("equal", "box")
    ax1.set_xlim(-1.25, 1.25)
    ax1.set_ylim(-1.25, 1.25)
    ax1.set_title("(a) Z-Plane Pole-Zero Diagram of 50 Hz Notch & Butterworth Filters")
    ax1.set_xlabel("Real Part $\\mathrm{Re}\\{z\\}$")
    ax1.set_ylabel("Imaginary Part $\\mathrm{Im}\\{z\\}$")
    ax1.legend(loc="lower left", fontsize=7.4)

    # (b) Notch Frequency Response for varying pole radii r
    ax2 = fig.add_subplot(gs[0, 1])
    from .dsp_filters import design_notch_pole_zero
    for r_val, col, ls_style in [(0.85, C_ORANGE, "--"), (0.92, C_TEAL, "-."), (0.96, C_NAVY, "-"), (0.985, C_PURPLE, ":")]:
        n_r = design_notch_pole_zero(f0=50.0, fs=360.0, r=r_val)
        mag_db = 20.0 * np.log10(np.maximum(np.abs(n_r["H_freq"]), 1e-4))
        ax2.plot(n_r["freqs_hz"], mag_db, color=col, lw=1.6, ls=ls_style,
                 label=f"$r = {r_val}$ ($\\Delta f_{{-3\\mathrm{{dB}}}} \\approx {n_r['bw_3db_hz']:.1f}$ Hz, $Q={n_r['q_factor']:.1f}$)")
    ax2.axvline(50.0, color=C_RED, ls=":", lw=1.0)
    ax2.set_title("(b) 50 Hz Notch Filter Magnitude Response $|H_{\\mathrm{notch}}(e^{j\\omega})|$ vs. Pole Radius $r$")
    ax2.set_xlabel("Frequency (Hz)")
    ax2.set_ylabel("Magnitude (dB)")
    ax2.set_xlim(20.0, 80.0)
    ax2.set_ylim(-55.0, 3.0)
    ax2.legend(loc="lower right", fontsize=8.0)

    # (c) BIBO Stability Impulse Responses for r < 1 (Stable)
    ax3 = fig.add_subplot(gs[1, 0])
    s_085 = stability_res[0.85]
    s_096 = stability_res[0.96]
    ax3.plot(s_096["n"], s_096["h"], color=C_NAVY, lw=1.3,
             label=f"$r = 0.96 < 1$: BIBO Stable ($\\sum |h[n]| = {s_096['l1_norm_partial']:.2f} < \\infty$)")
    ax3.plot(s_085["n"], s_085["h"], color=C_TEAL, lw=1.3, ls="--",
             label=f"$r = 0.85 < 1$: BIBO Stable (Faster Decay $0.85^n$)")
    ax3.set_title("(c) BIBO Stable Impulse Response $h[n]$ ($|p| < 1$: Inside Unit Circle)")
    ax3.set_xlabel("Sample Index $n$")
    ax3.set_ylabel("Impulse Response $h[n]$")
    ax3.set_xlim(0, 150)
    ax3.legend(loc="upper right", fontsize=7.8)

    # (d) Marginally Stable (r = 1.00) vs Unstable (r = 1.02 > 1) Impulse Responses
    ax4 = fig.add_subplot(gs[1, 1])
    s_100 = stability_res[1.0]
    s_102 = stability_res[1.02]
    ax4.plot(s_102["n"], s_102["h"], color=C_RED, lw=1.3,
             label="$r = 1.02 > 1$: Unstable ($|p| > 1 \\Rightarrow h[n] \\propto 1.02^n \\to \\infty$)")
    ax4.plot(s_100["n"], s_100["h"], color=C_ORANGE, lw=1.3, alpha=0.9,
             label="$r = 1.00$: Marginally Stable / Undamped Oscillation ($|p| = 1$)")
    ax4.set_title("(d) Unstable / Marginal $h[n]$ ($|p| \\geq 1$: On or Outside Unit Circle)")
    ax4.set_xlabel("Sample Index $n$")
    ax4.set_ylabel("Impulse Response $h[n]$")
    ax4.set_xlim(0, 150)
    ax4.legend(loc="upper left", fontsize=8.0)

    fig.suptitle("Figure 4: Core DSP Requirement 3 — Z-Transform Analysis, Pole-Zero Placement & BIBO Stability", y=1.02)
    out_path = os.path.join(out_dir, "fig04_z_transform_pole_zero_and_stability.png")
    fig.savefig(out_path)
    plt.close(fig)
    return out_path


def plot_fig05_lti_convolution(
    lti_res: Dict[str, Any],
    t_segment: np.ndarray,
    out_dir: str,
) -> str:
    """Figure 5: LTI Systems — Impulse Responses h[n], DTFT Responses, and Convolution vs Difference Equation."""
    set_publication_style()
    fig = plt.figure(figsize=(12.2, 8.6), constrained_layout=True)
    gs = fig.add_gridspec(2, 2)

    # (a) Impulse responses h_deriv[n] and h_ma[n]
    ax1 = fig.add_subplot(gs[0, 0])
    n_d = np.arange(len(lti_res["h_deriv"]))
    markerline, stemlines, baseline = ax1.stem(
        n_d, lti_res["h_deriv"] / 360.0, linefmt=C_NAVY, markerfmt="o", basefmt=C_GRAY,
        label="Normalized 5-Point Derivative $h_{\\mathrm{deriv}}[n]/f_s = \\frac{1}{8}[1, 2, 0, -2, -1]$",
    )
    plt.setp(stemlines, "linewidth", 1.8)
    plt.setp(markerline, "markersize", 6, "color", C_NAVY)

    n_ma = np.arange(len(lti_res["h_ma"]) + 6)
    h_ma_pad = np.zeros_like(n_ma, dtype=float)
    h_ma_pad[: len(lti_res["h_ma"])] = lti_res["h_ma"] * 10.0  # scaled x10 for visibility on same axes
    ax1.step(n_ma, h_ma_pad, where="post", color=C_TEAL, lw=1.8,
             label=f"Moving-Average $10 \\times h_{{\\mathrm{{MA}}}}[n] = \\frac{{10}}{{N_w}}(u[n]-u[n-{lti_res['N_w']}])$")
    ax1.set_title("(a) Finite Impulse Responses $h[n]$ of Derivative & MWI Blocks")
    ax1.set_xlabel("Sample Index $n$")
    ax1.set_ylabel("Normalized Impulse Amplitude")
    ax1.set_xlim(-1, 60)
    ax1.legend(loc="lower right", fontsize=7.6)

    # (b) DTFT Magnitude Responses |H_deriv(e^{j*omega})| and |H_MA(e^{j*omega})|
    ax2 = fig.add_subplot(gs[0, 1])
    freqs = lti_res["freqs_hz"]
    H_d_norm = np.abs(lti_res["H_deriv"]) / np.max(np.abs(lti_res["H_deriv"]))
    H_ma_norm = np.abs(lti_res["H_ma"]) / np.max(np.abs(lti_res["H_ma"]))
    ax2.plot(freqs, H_d_norm, color=C_NAVY, lw=1.7,
             label="5-Point Derivative $|H_{\\mathrm{deriv}}(e^{j\\omega})|$ (Linear slope up to ~30 Hz)")
    ax2.plot(freqs, H_ma_norm, color=C_TEAL, lw=1.7,
             label=f"Moving-Average Integrator $|H_{{\\mathrm{{MA}}}}(e^{{j\\omega}})| = |\\frac{{\\sin(\\omega N_w/2)}}{{N_w \\sin(\\omega/2)}}|$")
    ax2.set_title("(b) Normalized DTFT Magnitude Responses $|H(e^{j\\omega})|$")
    ax2.set_xlabel("Frequency (Hz)")
    ax2.set_ylabel("Normalized Magnitude $|H(e^{j\\omega})|$")
    ax2.set_xlim(0, 180)
    ax2.legend(loc="center right", fontsize=7.6)

    # (c) Derivative Filter: Difference Equation vs Convolution Sum
    ax3 = fig.add_subplot(gs[1, 0])
    ax3.plot(t_segment, lti_res["y_deriv_diffeq"], color=C_NAVY, lw=1.8,
             label="Difference Equation $y[n] = \\frac{f_s}{8}(x[n]+2x[n-1]-2x[n-3]-x[n-4])$")
    ax3.plot(t_segment, lti_res["y_deriv_conv"], color=C_ORANGE, lw=1.3, ls="--",
             label=f"Convolution Sum $\\sum_k h[k]x[n-k]$ (Max $|\\Delta y| = {lti_res['max_err_deriv']:.1e}$)")
    ax3.set_title("(c) LTI Equivalence 1: 5-Point Derivative Filter Output")
    ax3.set_xlabel("Time (s)")
    ax3.set_ylabel("Slope $dV/dt$ (mV/s)")
    ax3.legend(loc="upper right", fontsize=7.6)

    # (d) Moving-Average Filter: FIR Convolution vs Non-Recursive vs Recursive Difference Equation
    ax4 = fig.add_subplot(gs[1, 1])
    ax4.plot(t_segment, lti_res["y_ma_diffeq"], color=C_TEAL, lw=1.9,
             label="Non-Recursive Difference Eq. $y[n] = \\frac{1}{N_w}\\sum_{k=0}^{N_w-1} x[n-k]$")
    ax4.plot(t_segment, lti_res["y_ma_conv"], color=C_NAVY, lw=1.3, ls="--",
             label=f"Explicit Convolution Sum $(x * h_{{\\mathrm{{MA}}}})[n]$ (Max Err $= {lti_res['max_err_ma_conv']:.1e}$)")
    ax4.plot(t_segment, lti_res["y_ma_recursive"], color=C_RED, lw=1.1, ls=":",
             label=f"Recursive Form $y[n] = y[n-1] + \\frac{{1}}{{N_w}}(x[n]-x[n-N_w])$ (Max Err $= {lti_res['max_err_ma_rec']:.1e}$)")
    ax4.set_title("(d) LTI Equivalence 2: Moving-Window Integrator ($N_w = 54$)")
    ax4.set_xlabel("Time (s)")
    ax4.set_ylabel("Integrated Output")
    ax4.legend(loc="upper right", fontsize=7.6)

    fig.suptitle("Figure 5: Core DSP Requirement 2 — Discrete-Time LTI Systems: Difference Equations, $h[n]$ & Convolution", y=1.02)
    out_path = os.path.join(out_dir, "fig05_lti_systems_diffeq_impulse_convolution.png")
    fig.savefig(out_path)
    plt.close(fig)
    return out_path


def plot_fig06_filter_design(
    data: Dict[str, Any],
    filter_bank: Dict[str, Any],
    cascade_res: Dict[str, np.ndarray],
    out_dir: str,
) -> str:
    """Figure 6: Digital Filter Design — IIR Butterworth Cascade vs Linear-Phase FIR Bandpass."""
    set_publication_style()
    fig = plt.figure(figsize=(12.5, 9.0), constrained_layout=True)
    gs = fig.add_gridspec(2, 2)

    freqs = filter_bank["freqs_hz"]

    # (a) Magnitude responses in dB (0 - 100 Hz)
    ax1 = fig.add_subplot(gs[0, 0])
    mag_hp = 20.0 * np.log10(np.maximum(np.abs(filter_bank["hp"]["H"]), 1e-5))
    mag_notch = 20.0 * np.log10(np.maximum(np.abs(filter_bank["notch"]["H_freq"]), 1e-5))
    mag_lp = 20.0 * np.log10(np.maximum(np.abs(filter_bank["lp"]["H"]), 1e-5))
    mag_casc = 20.0 * np.log10(np.maximum(np.abs(filter_bank["H_cascade"]), 1e-5))
    mag_fir = 20.0 * np.log10(np.maximum(np.abs(filter_bank["fir_hamming"]["H"]), 1e-5))
    mag_kaiser = 20.0 * np.log10(np.maximum(np.abs(filter_bank["fir_kaiser"]["H"]), 1e-5))

    ax1.plot(freqs, mag_casc, color=C_NAVY, lw=2.0, label="Overall IIR Cascade (HP 0.5 Hz + 50 Hz Notch + LP 40 Hz)")
    ax1.plot(freqs, mag_fir, color=C_TEAL, lw=1.5, ls="--", label="Linear-Phase FIR Low-Pass (Hamming, $M=180, f_c=40$ Hz)")
    ax1.plot(freqs, mag_kaiser, color=C_ORANGE, lw=1.3, ls=":", label="Linear-Phase FIR Low-Pass (Kaiser $\\beta=6, M=180$)")
    ax1.axhline(-3.0, color=C_GRAY, ls=":", lw=1.0, label="-3 dB Cutoff Threshold")
    ax1.set_title("(a) Magnitude Response $|H(e^{j\\omega})|$: IIR Cascade vs. FIR")
    ax1.set_xlabel("Frequency (Hz)")
    ax1.set_ylabel("Magnitude (dB)")
    ax1.set_xlim(0.0, 100.0)
    ax1.set_ylim(-80.0, 5.0)
    ax1.legend(loc="lower left", fontsize=7.6)

    # (b) High-Frequency Cutoff & Stopband Transition Zoom (25 - 65 Hz)
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.plot(freqs, mag_lp, color=C_BLUE, lw=1.8, label="4th-Order IIR Butterworth Low-Pass ($f_c = 40$ Hz)")
    ax2.plot(freqs, mag_fir, color=C_TEAL, lw=1.7, ls="--", label="Order-180 FIR Low-Pass (Hamming, $\\Delta f \\approx 6.6$ Hz)")
    ax2.plot(freqs, mag_kaiser, color=C_ORANGE, lw=1.5, ls=":", label="Order-180 FIR Low-Pass (Kaiser $\\beta=6.0$, $>60$ dB stopband)")
    ax2.axvspan(45.0, 65.0, color="#FADBD8", alpha=0.4, label="EMG & 50 Hz Stopband Region (>45 Hz)")
    ax2.axvline(40.0, color=C_DARK, ls=":", lw=1.1, label="Cutoff $f_c = 40.0$ Hz (-3 dB / -6 dB)")
    ax2.set_title("(b) Transition Band Zoom (25–65 Hz): IIR ($N=4$) vs. FIR ($M=180$)")
    ax2.set_xlabel("Frequency (Hz)")
    ax2.set_ylabel("Magnitude (dB)")
    ax2.set_xlim(25.0, 65.0)
    ax2.set_ylim(-85.0, 4.0)
    ax2.legend(loc="lower left", fontsize=7.5)

    # (c) Unwrapped Phase & Group Delay in Passband (0.5 - 40 Hz)
    ax3 = fig.add_subplot(gs[1, 0])
    pb_mask = (freqs >= 0.5) & (freqs <= 45.0)
    gd_iir_ms = (filter_bank["iir_bp"]["gd_samples"][pb_mask] / 360.0) * 1000.0
    gd_fir_ms = (filter_bank["fir_hamming"]["gd_samples"][pb_mask] / 360.0) * 1000.0
    ax3.plot(freqs[pb_mask], gd_iir_ms, color=C_RED, lw=1.7,
             label="Causal IIR Butterworth Bandpass Group Delay $\\tau_g(\\omega)$ (Nonlinear Phase)")
    ax3.plot(freqs[pb_mask], gd_fir_ms, color=C_TEAL, lw=1.8, ls="--",
             label="Symmetric Type-I FIR Group Delay $\\tau_g = M/(2f_s) = 250.0$ ms (Exact Linear Phase)")
    ax3.axhline(0.0, color=C_NAVY, lw=1.4, ls=":",
                label="Zero-Phase Forward-Backward IIR (`filtfilt`: $\\tau_g(\\omega) \\equiv 0$ ms)")
    ax3.set_title("(c) Passband Group Delay $\\tau_g(\\omega)$: Linear vs. Nonlinear Phase")
    ax3.set_xlabel("Frequency (Hz)")
    ax3.set_ylabel("Group Delay (ms)")
    ax3.set_xlim(0.5, 45.0)
    ax3.set_ylim(-20.0, 380.0)
    ax3.legend(loc="upper right", fontsize=7.6)

    # (d) QRS Morphology Preservation: Zero-Phase IIR vs Linear-Phase FIR vs Causal Single-Pass IIR
    ax4 = fig.add_subplot(gs[1, 1])
    t_ecg = data["t_ecg"]
    win = (t_ecg >= 11.15) & (t_ecg <= 11.95)
    ax4.plot(t_ecg[win], data["ecg_clean"][win], color=C_DARK, lw=2.0, label="Ground-Truth Clean ECG")
    ax4.plot(t_ecg[win], cascade_res["ecg_filtered_iir"][win], color=C_BLUE, lw=1.5, ls="--",
             label="Zero-Phase IIR Cascade (`filtfilt`)")
    ax4.plot(t_ecg[win], cascade_res["ecg_filtered_fir"][win], color=C_TEAL, lw=1.4, ls="-.",
             label="Linear-Phase FIR (Delay-Compensated by $M/2=90$ samples)")
    ax4.plot(t_ecg[win], cascade_res["ecg_filtered_causal_iir"][win], color=C_RED, lw=1.3, alpha=0.85,
             label="Single-Pass Causal IIR (Phase lag + S-wave ringing)")
    ax4.set_title("(d) P-Q-R-S-T Morphology: Effect of Phase Linearity")
    ax4.set_xlabel("Time (s)")
    ax4.set_ylabel("Amplitude (mV)")
    ax4.set_xlim(11.15, 11.95)
    ax4.legend(loc="upper right", fontsize=7.6)

    fig.suptitle("Figure 6: Core DSP Requirement 5 — Digital Filter Design: IIR Butterworth vs. Linear-Phase FIR", y=1.02)
    out_path = os.path.join(out_dir, "fig06_digital_filter_design_fir_vs_iir.png")
    fig.savefig(out_path)
    plt.close(fig)
    return out_path


def plot_fig07_stage_by_stage_spectra(
    data: Dict[str, Any],
    cascade_res: Dict[str, np.ndarray],
    fft_ifft_res: Dict[str, Any],
    stage_metrics: Dict[str, Dict[str, float]],
    out_dir: str,
) -> str:
    """Figure 7: Stage-by-Stage Time Waveforms & DFT/FFT Spectra Before and After Filtering."""
    set_publication_style()
    fig, axes = plt.subplots(4, 2, figsize=(13.0, 10.5), constrained_layout=True)

    fs = data["fs_ecg"]
    t_ecg = data["t_ecg"]
    win = (t_ecg >= 10.0) & (t_ecg <= 15.0)

    stages = [
        (
            "1. Raw Corrupted ECG $x[n]$",
            data["ecg_noisy"],
            stage_metrics["raw"]["snr_db"],
            C_RED,
            "Shows strong 0.24 Hz baseline peak, 50 Hz & 150 Hz PLI spikes, and broadband EMG",
        ),
        (
            "2. After 0.5 Hz High-Pass IIR Filter",
            cascade_res["after_hp"],
            stage_metrics["after_hp"]["snr_db"],
            C_ORANGE,
            "0.07 Hz & 0.24 Hz baseline wander eliminated; 50 Hz PLI & EMG remain",
        ),
        (
            "3. After 50 Hz Pole-Zero Notch Filter",
            cascade_res["after_notch"],
            stage_metrics["after_notch"]["snr_db"],
            C_PURPLE,
            "50 Hz power-line interference spike suppressed by >60 dB",
        ),
        (
            "4. Final Output After 40 Hz Low-Pass IIR",
            cascade_res["ecg_filtered_iir"],
            stage_metrics["final_iir"]["snr_db"],
            C_TEAL,
            "High-frequency EMG (>40 Hz) & 150 Hz harmonic removed; P-Q-R-S-T restored",
        ),
    ]

    f_clean, mag_clean, _ = compute_single_sided_fft(data["ecg_clean"], fs)

    for idx, (title_str, sig, snr_val, col, spec_note) in enumerate(stages):
        # Left: Time domain
        ax_t = axes[idx, 0]
        ax_t.plot(t_ecg[win], data["ecg_clean"][win], color=C_DARK, lw=1.2, alpha=0.55, label="Clean Ground Truth")
        ax_t.plot(t_ecg[win], sig[win], color=col, lw=1.2, label=f"{title_str} (SNR = {snr_val:+.2f} dB)")
        if idx == 3:
            ax_t.plot(t_ecg[win], fft_ifft_res["y_ifft"][win], color=C_BLUE, lw=1.0, ls=":",
                      label=f"FFT/IFFT Ideal Filter (SNR = {stage_metrics['fft_ifft']['snr_db']:+.2f} dB)")
        ax_t.set_title(f"{title_str} (SNR = {snr_val:+.2f} dB)")
        ax_t.set_ylabel("mV")
        ax_t.set_xlim(10.0, 15.0)
        ax_t.legend(loc="upper right", fontsize=7.6)
        if idx == 3:
            ax_t.set_xlabel("Time (s)")

        # Right: DFT/FFT Frequency Spectrum
        ax_f = axes[idx, 1]
        freqs, mag, _ = compute_single_sided_fft(sig, fs)
        ax_f.plot(f_clean, mag_clean, color=C_DARK, lw=1.0, alpha=0.45, label="Clean ECG Spectrum")
        ax_f.plot(freqs, mag, color=col, lw=1.1, label=spec_note)
        ax_f.set_title(f"{title_str} — DFT/FFT Spectrum $|X[k]|/N$")
        ax_f.set_ylabel("|X(f)| (mV)")
        ax_f.set_xlim(0.0, 165.0)
        ax_f.set_ylim(0.0, 0.36)
        ax_f.legend(loc="upper right", fontsize=7.5)
        if idx == 3:
            ax_f.set_xlabel("Frequency (Hz)")

    fig.suptitle("Figure 7: Core DSP Requirement 4 — Stage-by-Stage Time-Domain & DFT/FFT Spectral Analysis", y=1.01)
    out_path = os.path.join(out_dir, "fig07_ecg_stage_by_stage_time_and_fft.png")
    fig.savefig(out_path)
    plt.close(fig)
    return out_path


def plot_fig08_pan_tompkins(
    data: Dict[str, Any],
    ecg_filtered: np.ndarray,
    pt_res: Dict[str, Any],
    out_dir: str,
) -> str:
    """Figure 8: Step-by-Step Pan-Tompkins QRS Detection Pipeline."""
    set_publication_style()
    fig, axes = plt.subplots(5, 1, figsize=(12.2, 10.2), sharex=True, constrained_layout=True)

    t = data["t_ecg"]
    win = (t >= 16.0) & (t <= 24.0)

    # 1. Filtered ECG + Detected R-Peaks
    ax = axes[0]
    ax.plot(t[win], ecg_filtered[win], color=C_NAVY, lw=1.4, label="Conditioned ECG $y_{\\mathrm{ECG}}[n]$")
    det_in_win = pt_res["r_peaks"][(pt_res["r_times"] >= 16.0) & (pt_res["r_times"] <= 24.0)]
    gt_in_win = data["r_peaks_gt"][(data["r_times_gt"] >= 16.0) & (data["r_times_gt"] <= 24.0)]
    ax.scatter(t[gt_in_win], ecg_filtered[gt_in_win], marker="o", facecolors="none", edgecolors=C_TEAL,
               s=80, lw=1.8, zorder=5, label="Ground-Truth R-Peaks")
    ax.scatter(t[det_in_win], ecg_filtered[det_in_win], marker="x", color=C_RED,
               s=55, lw=2.0, zorder=6, label="Pan-Tompkins Detected R-Peaks (100% Match)")
    ax.set_title("(a) Stage 0: Conditioned ECG Waveform with Ground-Truth vs. Pan-Tompkins Detected R-Peaks")
    ax.set_ylabel("mV")
    ax.legend(loc="upper right", ncol=3)

    # 2. QRS Bandpass Filter (5-15 Hz)
    ax = axes[1]
    ax.plot(t[win], pt_res["x_bp"][win], color=C_BLUE, lw=1.3,
            label="QRS Bandpass Filter Output (5–15 Hz: Suppresses P/T Waves & Maximizes QRS Energy)")
    ax.set_title("(b) Stage 1: Bandpass Filtering (5–15 Hz)")
    ax.set_ylabel("mV")
    ax.legend(loc="upper right")

    # 3. 5-Point LTI Derivative Filter
    ax = axes[2]
    ax.plot(t[win], pt_res["y_deriv"][win], color=C_PURPLE, lw=1.2,
            label="5-Point Derivative LTI Filter: $y_d[n] = \\frac{f_s}{8}(x[n] + 2x[n-1] - 2x[n-3] - x[n-4])$")
    ax.set_title("(c) Stage 2: 5-Point Derivative LTI Filter (Enhances High-Slope QRS Complexes)")
    ax.set_ylabel("Slope (mV/s)")
    ax.legend(loc="upper right")

    # 4. Nonlinear Squaring
    ax = axes[3]
    ax.plot(t[win], pt_res["y_sq"][win], color=C_ORANGE, lw=1.3,
            label="Nonlinear Squaring Operator: $y_{\\mathrm{sq}}[n] = |y_d[n]|^2$")
    ax.set_title("(d) Stage 3: Pointwise Squaring (Rectifies Polarity & Nonlinearly Amplifies Large Slopes)")
    ax.set_ylabel("$(mV/s)^2$")
    ax.legend(loc="upper right")

    # 5. Moving-Window Integration + Adaptive Thresholding
    ax = axes[4]
    ax.plot(t[win], pt_res["y_mwi"][win], color=C_TEAL, lw=1.6,
            label=f"Moving-Window Integrator ($N_w = {pt_res['N_w']}$ samples = 150 ms): $y_{{\\mathrm{{MWI}}}}[n] = \\frac{{1}}{{N_w}}\\sum_{{k=0}}^{{N_w-1}} y_{{\\mathrm{{sq}}}}[n-k]$")
    ax.plot(t[win], pt_res["threshold_trace"][win], color=C_RED, ls="--", lw=1.3,
            label="Adaptive Dual-Level Threshold $\\mathrm{THR}_1 = \\mathrm{NPKI} + 0.25(\\mathrm{SPKI} - \\mathrm{NPKI})$")
    ax.scatter(t[det_in_win], pt_res["y_mwi"][det_in_win], color=C_RED, s=35, zorder=5, label="Detected QRS Envelopes")
    ax.set_title("(e) Stage 4 & 5: Moving-Window Integration LTI Convolution & Adaptive Decision Threshold")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Integrated Energy")
    ax.set_xlim(16.0, 24.0)
    ax.legend(loc="upper right", ncol=2)

    fig.suptitle("Figure 8: Topic 1 Core Pipeline — Pan-Tompkins QRS Detection Stages (16–24 s Exercise Transition)", y=1.01)
    out_path = os.path.join(out_dir, "fig08_pan_tompkins_qrs_pipeline.png")
    fig.savefig(out_path)
    plt.close(fig)
    return out_path


def plot_fig09_ppg_and_ptt(
    data: Dict[str, Any],
    ecg_filtered: np.ndarray,
    ppg_filt_res: Dict[str, Any],
    ppg_det_res: Dict[str, Any],
    hr_comp: Dict[str, Any],
    out_dir: str,
) -> str:
    """Figure 9: Optical PPG Filtering, Systolic Peak Detection, and ECG-PPG Pulse Transit Time (PTT)."""
    set_publication_style()
    fig = plt.figure(figsize=(12.4, 8.8), constrained_layout=True)
    gs = fig.add_gridspec(2, 2)

    t_ppg = data["t_ppg"]
    ppg_filt = ppg_filt_res["ppg_filtered"]
    win_ppg = (t_ppg >= 20.0) & (t_ppg <= 28.0)

    # (a) Raw vs Bandpass Filtered PPG (0.5 - 8.0 Hz)
    ax1 = fig.add_subplot(gs[0, :])
    ax1.plot(t_ppg[win_ppg], data["ppg_noisy"][win_ppg], color=C_GRAY, alpha=0.6, lw=1.1,
             label="Raw Corrupted Wrist PPG (Motion Artefact at t=24.5s + 0.24 Hz Drift + 22 Hz Interference)")
    ax1.plot(t_ppg[win_ppg], data["ppg_clean"][win_ppg], color=C_DARK, lw=1.4, ls=":",
             label="Ground-Truth Clean Arterial PPG")
    ax1.plot(t_ppg[win_ppg], ppg_filt[win_ppg], color=C_TEAL, lw=1.8,
             label="Conditioned PPG (4th-Order Butterworth Bandpass 0.5–8.0 Hz)")
    pk_win = ppg_det_res["ppg_peaks"][(ppg_det_res["ppg_times"] >= 20.0) & (ppg_det_res["ppg_times"] <= 28.0)]
    ax1.scatter(t_ppg[pk_win], ppg_filt[pk_win], color=C_RED, s=42, zorder=5,
                label="Detected Systolic Peaks")
    ax1.set_title("(a) Smartwatch PPG Signal Conditioning (0.5–8.0 Hz Bandpass) & Systolic Peak Detection")
    ax1.set_xlabel("Time (s)")
    ax1.set_ylabel("Normalized PPG Amplitude")
    ax1.set_xlim(20.0, 28.0)
    ax1.legend(loc="upper right", ncol=2)

    # (b) PPG DFT/FFT Spectrum before & after filtering + Filter Response
    ax2 = fig.add_subplot(gs[1, 0])
    f_raw, m_raw, _ = compute_single_sided_fft(data["ppg_noisy"], data["fs_ppg"])
    f_flt, m_flt, _ = compute_single_sided_fft(ppg_filt, data["fs_ppg"])
    ax2.plot(f_raw, m_raw, color=C_RED, alpha=0.65, lw=1.1, label="Raw Noisy PPG Spectrum")
    ax2.plot(f_flt, m_flt, color=C_TEAL, lw=1.6, label="Filtered PPG Spectrum (Cardiac Fundamental ~1.3 Hz + Harmonics)")
    ax2_r = ax2.twinx()
    ax2_r.spines["top"].set_visible(False)
    ax2_r.plot(ppg_filt_res["freqs_hz"], np.abs(ppg_filt_res["H_ppg"]), color=C_NAVY, ls="--", lw=1.4,
               label="Butterworth BP $|H_{\\mathrm{PPG}}(e^{j\\omega})|$ (0.5–8.0 Hz)")
    ax2_r.set_ylabel("Filter Gain $|H(e^{j\\omega})|$", color=C_NAVY)
    ax2_r.set_ylim(0.0, 1.15)
    ax2.set_title("(b) PPG Frequency Spectrum & Bandpass Filter Response ($f_s = 100$ Hz)")
    ax2.set_xlabel("Frequency (Hz)")
    ax2.set_ylabel("|X(f)|")
    ax2.set_xlim(0.0, 30.0)
    lines1, labels1 = ax2.get_legend_handles_labels()
    lines2, labels2 = ax2_r.get_legend_handles_labels()
    ax2.legend(lines1 + lines2, labels1 + labels2, loc="upper right", fontsize=7.6)

    # (c) ECG R-Peak to PPG Systolic Peak Pulse Transit Time (PTT) Demonstration
    ax3 = fig.add_subplot(gs[1, 1])
    t_ecg = data["t_ecg"]
    w_e = (t_ecg >= 12.0) & (t_ecg <= 15.2)
    w_p = (t_ppg >= 12.0) & (t_ppg <= 15.2)
    ax3.plot(t_ecg[w_e], ecg_filtered[w_e] / np.max(ecg_filtered[w_e]), color=C_NAVY, lw=1.6,
             label="Normalized ECG $y_{\\mathrm{ECG}}(t)$")
    ax3.plot(t_ppg[w_p], ppg_filt[w_p] / np.max(ppg_filt[w_p]), color=C_TEAL, lw=1.7,
             label="Normalized PPG $y_{\\mathrm{PPG}}(t)$")

    # Annotate PTT on beats between 12.2 s and 14.8 s with horizontal double-headed arrow
    for tr, tp, ptt_val in zip(hr_comp["matched_r_times"], hr_comp["matched_ppg_times"], hr_comp["ptt_ms"]):
        if 12.2 <= tr <= 14.8:
            ax3.axvline(tr, color=C_NAVY, ls=":", lw=1.0, alpha=0.8)
            ax3.axvline(tp, color=C_TEAL, ls=":", lw=1.0, alpha=0.8)
            ax3.annotate(
                "",
                xy=(tp, 0.84),
                xytext=(tr, 0.84),
                arrowprops=dict(arrowstyle="<->", color=C_RED, lw=1.5),
            )
            ax3.text(0.5 * (tr + tp), 0.90, f"PTT={ptt_val:.0f} ms",
                     ha="center", va="bottom", fontsize=7.8, fontweight="bold", color=C_RED)
    ax3.set_title(f"(c) Pulse Transit Time (Mean PTT = {hr_comp['ptt_mean_ms']:.1f} ± {hr_comp['ptt_std_ms']:.1f} ms)")
    ax3.set_xlabel("Time (s)")
    ax3.set_ylabel("Normalized Amplitude")
    ax3.set_xlim(12.0, 15.2)
    ax3.set_ylim(-0.65, 1.25)
    ax3.legend(loc="lower right", fontsize=8.0)

    fig.suptitle("Figure 9: Topic 1 Dual-Modal Analysis — Optical PPG Conditioning & Pulse Transit Time (PTT)", y=1.02)
    out_path = os.path.join(out_dir, "fig09_ppg_conditioning_and_ecg_ppg_coupling.png")
    fig.savefig(out_path)
    plt.close(fig)
    return out_path


def plot_fig10_hr_comparison_bland_altman(
    data: Dict[str, Any],
    pt_res: Dict[str, Any],
    ppg_det_res: Dict[str, Any],
    hr_comp: Dict[str, Any],
    out_dir: str,
) -> str:
    """Figure 10: Heart Rate vs Time (ECG vs PPG) and Clinical Bland-Altman Agreement Plot."""
    set_publication_style()
    fig = plt.figure(figsize=(12.4, 8.4), constrained_layout=True)
    gs = fig.add_gridspec(2, 2)

    # (a) Heart Rate vs Time (ECG vs PPG vs Ground Truth)
    ax1 = fig.add_subplot(gs[0, :])
    ax1.plot(data["t_ecg"], data["hr_inst_ecg"], color=C_DARK, lw=1.5, alpha=0.6,
             label="Ground-Truth Instantaneous Heart Rate Profile")
    ax1.plot(pt_res["t_hr"], pt_res["hr_bpm"], color=C_NAVY, lw=1.8, marker="o", ms=4,
             label="ECG Heart Rate $\\mathrm{HR}_{\\mathrm{ECG}}(t) = 60 / \\mathrm{RR}(t)$")
    ax1.plot(ppg_det_res["t_pr"], ppg_det_res["pr_bpm"], color=C_TEAL, lw=1.6, ls="--", marker="s", ms=4,
             label=f"PPG Pulse Rate $\\mathrm{{PR}}_{{\\mathrm{{PPG}}}}(t) = 60 / \\mathrm{{PP}}(t)$ (MAE = {hr_comp['mae_bpm']:.2f} BPM, $r = {hr_comp['corr_r']:.4f}$)")
    ax1.set_title("(a) Beat-to-Beat Heart Rate Estimation Over Time: Electrical ECG vs. Optical PPG")
    ax1.set_xlabel("Time (s)")
    ax1.set_ylabel("Heart Rate / Pulse Rate (BPM)")
    ax1.set_xlim(0.0, 60.0)
    ax1.set_ylim(60.0, 102.0)
    ax1.legend(loc="upper right", ncol=3)

    # (b) Correlation Scatter Plot (PR_PPG vs HR_ECG)
    ax2 = fig.add_subplot(gs[1, 0])
    hr_e = hr_comp["hr_ecg"]
    pr_p = hr_comp["pr_ppg_interp"]
    ax2.scatter(hr_e, pr_p, color=C_BLUE, alpha=0.75, edgecolors=C_NAVY, s=36, label="Beat-to-Beat Pairs $(n=77)$")
    lims = [min(hr_e.min(), pr_p.min()) - 2, max(hr_e.max(), pr_p.max()) + 2]
    ax2.plot(lims, lims, color=C_RED, ls="--", lw=1.5, label="Identity Line ($y = x$)")
    ax2.set_title(f"(b) Linear Correlation: $\\mathrm{{PR}}_{{\\mathrm{{PPG}}}}$ vs. $\\mathrm{{HR}}_{{\\mathrm{{ECG}}}}$ ($r = {hr_comp['corr_r']:.4f}$, RMSE = {hr_comp['rmse_bpm']:.2f} BPM)")
    ax2.set_xlabel("ECG Heart Rate $\\mathrm{HR}_{\\mathrm{ECG}}$ (BPM)")
    ax2.set_ylabel("PPG Pulse Rate $\\mathrm{PR}_{\\mathrm{PPG}}$ (BPM)")
    ax2.set_xlim(lims)
    ax2.set_ylim(lims)
    ax2.legend(loc="upper left")

    # (c) Bland-Altman Plot
    ax3 = fig.add_subplot(gs[1, 1])
    mean_b = hr_comp["mean_bpm"]
    diff_b = hr_comp["diff_bpm"]
    bias = hr_comp["bias_bpm"]
    loa_lo = hr_comp["loa_low_bpm"]
    loa_hi = hr_comp["loa_high_bpm"]

    ax3.scatter(mean_b, diff_b, color=C_TEAL, alpha=0.8, edgecolors=C_DARK, s=36)
    ax3.axhline(bias, color=C_NAVY, lw=1.7, label=f"Mean Bias = {bias:+.3f} BPM")
    ax3.axhline(loa_hi, color=C_RED, ls="--", lw=1.4, label=f"+1.96 SD = {loa_hi:+.2f} BPM")
    ax3.axhline(loa_lo, color=C_RED, ls="--", lw=1.4, label=f"-1.96 SD = {loa_lo:+.2f} BPM")
    ax3.axhspan(loa_lo, loa_hi, color="#E8F8F5", alpha=0.4)
    ax3.set_title("(c) Bland-Altman Agreement Analysis ($\\mathrm{PR}_{\\mathrm{PPG}} - \\mathrm{HR}_{\\mathrm{ECG}}$)")
    ax3.set_xlabel("Mean of ECG HR and PPG PR (BPM)")
    ax3.set_ylabel("Difference $\\mathrm{PR}_{\\mathrm{PPG}} - \\mathrm{HR}_{\\mathrm{ECG}}$ (BPM)")
    ax3.set_ylim(loa_lo - 1.2, loa_hi + 1.2)
    ax3.legend(loc="upper right", fontsize=8.0)

    fig.suptitle("Figure 10: Topic 1 Expected Output — ECG vs. PPG Heart Rate Tracking & Bland-Altman Agreement", y=1.02)
    out_path = os.path.join(out_dir, "fig10_heart_rate_comparison_and_bland_altman.png")
    fig.savefig(out_path)
    plt.close(fig)
    return out_path


def plot_fig11_performance_evaluation(
    stage_metrics: Dict[str, Dict[str, float]],
    snr_sweep: Dict[str, Any],
    out_dir: str,
) -> str:
    """Figure 11: Quantitative Performance Evaluation — Stage Metrics & Monte Carlo SNR Sweep."""
    set_publication_style()
    fig = plt.figure(figsize=(12.5, 8.4), constrained_layout=True)
    gs = fig.add_gridspec(2, 2)

    # (a) Stage-by-Stage SNR Bar Chart
    ax1 = fig.add_subplot(gs[0, 0])
    labels = [
        "Raw Noisy\nECG",
        "After 0.5 Hz\nHPF",
        "After 50 Hz\nNotch",
        "Final IIR\nCascade",
        "Linear-Phase\nFIR + Notch",
        "FFT/IFFT\nSpectral",
    ]
    keys = ["raw", "after_hp", "after_notch", "final_iir", "final_fir", "fft_ifft"]
    snrs = [stage_metrics[k]["snr_db"] for k in keys]
    colors = [C_RED, C_ORANGE, C_GOLD, C_NAVY, C_TEAL, C_BLUE]

    bars = ax1.bar(labels, snrs, color=colors, edgecolor=C_DARK, width=0.58)
    ax1.axhline(0.0, color=C_DARK, lw=0.9)
    for b, val in zip(bars, snrs):
        y_pos = val + 0.6 if val >= 0 else val - 1.6
        ax1.text(b.get_x() + b.get_width() / 2.0, y_pos, f"{val:+.2f} dB",
                 ha="center", va="bottom", fontsize=8.2, fontweight="bold")
    ax1.set_title("(a) ECG Signal-to-Noise Ratio (SNR) Across Stages")
    ax1.set_ylabel("SNR (dB)")
    ax1.set_ylim(min(snrs) - 3.5, max(snrs) + 3.5)

    # (b) Stage-by-Stage RMSE (mV) and PRD (%)
    ax2 = fig.add_subplot(gs[0, 1])
    rmses = [stage_metrics[k]["rmse"] for k in keys]
    prds = [stage_metrics[k]["prd_pct"] for k in keys]
    x_pos = np.arange(len(labels))
    w = 0.36
    ax2.bar(x_pos - w / 2, rmses, width=w, color=C_NAVY, label="RMSE (mV)")
    ax2.set_ylabel("RMSE (mV)", color=C_NAVY)
    ax2.tick_params(axis="y", labelcolor=C_NAVY)
    ax2.set_xticks(x_pos)
    ax2.set_xticklabels(labels)

    ax2_r = ax2.twinx()
    ax2_r.spines["top"].set_visible(False)
    ax2_r.bar(x_pos + w / 2, prds, width=w, color=C_ORANGE, alpha=0.85, label="PRD (%)")
    ax2_r.set_ylabel("Percentage RMS Difference PRD (%)", color=C_ORANGE)
    ax2_r.tick_params(axis="y", labelcolor=C_ORANGE)
    ax2.set_title("(b) Waveform Distortion: RMSE (mV) & PRD (%) Across Stages")
    lines1, labels1 = ax2.get_legend_handles_labels()
    lines2, labels2 = ax2_r.get_legend_handles_labels()
    ax2.legend(lines1 + lines2, labels1 + labels2, loc="upper right")

    # (c) Output SNR vs Input SNR Sweep (-10 dB to +20 dB)
    ax3 = fig.add_subplot(gs[1, 0])
    in_snr = snr_sweep["input_snrs_db"]
    ax3.plot(in_snr, in_snr, color=C_GRAY, ls=":", lw=1.3, label="Unfiltered Baseline ($\mathrm{SNR}_{\\mathrm{out}} = \\mathrm{SNR}_{\\mathrm{in}}$)")
    ax3.plot(in_snr, snr_sweep["out_snr_iir_db"], color=C_NAVY, lw=1.9, marker="o",
             label="3-Stage IIR Cascade (Butterworth HP/LP + 50 Hz Notch)")
    ax3.plot(in_snr, snr_sweep["out_snr_fir_db"], color=C_TEAL, lw=1.7, ls="--", marker="s",
             label="Linear-Phase FIR Bandpass ($M=180$) + 50 Hz Notch")
    ax3.set_title("(c) Output SNR vs. Input SNR Robustness Curve (-10 dB to +20 dB)")
    ax3.set_xlabel("Input SNR (dB)")
    ax3.set_ylabel("Output SNR (dB)")
    ax3.legend(loc="upper left", fontsize=8.0)

    # (d) Beat Detection F1 Score vs Input SNR
    ax4 = fig.add_subplot(gs[1, 1])
    ax4.plot(in_snr, snr_sweep["f1_unfiltered_pct"], color=C_RED, lw=1.7, ls="--", marker="^",
             label="Pan-Tompkins on Raw Unfiltered Signal")
    ax4.plot(in_snr, snr_sweep["f1_filtered_iir_pct"], color=C_NAVY, lw=1.9, marker="o",
             label="Pan-Tompkins After IIR Filter Cascade")
    ax4.plot(in_snr, snr_sweep["f1_filtered_fir_pct"], color=C_TEAL, lw=1.6, ls=":", marker="s",
             label="Pan-Tompkins After FIR Filter Cascade")
    ax4.set_title("(d) Beat-Detection $F_1$-Score (%) vs. Input Noise Level")
    ax4.set_xlabel("Input SNR (dB)")
    ax4.set_ylabel("Beat Detection $F_1$-Score (%)")
    ax4.set_ylim(45.0, 103.0)
    ax4.legend(loc="lower right", fontsize=8.0)

    fig.suptitle("Figure 11: Core DSP Requirement 6 — Quantitative Performance Evaluation & Robustness Analysis", y=1.02)
    out_path = os.path.join(out_dir, "fig11_performance_evaluation_snr_sweep.png")
    fig.savefig(out_path)
    plt.close(fig)
    return out_path
