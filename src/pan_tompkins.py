"""
pan_tompkins.py
---------------
Complete implementation of:
  1. Pan-Tompkins QRS Detection Algorithm (1985) using LTI filtering stages:
       - Bandpass filter (5-15 Hz) to maximize QRS complex energy
       - 5-point derivative LTI filter: y[n] = (fs/8)*(x[n] + 2x[n-1] - 2x[n-3] - x[n-4])
       - Nonlinear point-by-point squaring: y_sq[n] = (y_d[n])^2
       - Moving-window integration LTI filter (150 ms window, N_w = 54 samples at 360 Hz):
         y_mwi[n] = (1/N_w) * sum_{k=0}^{N_w-1} y_sq[n-k]
       - Adaptive thresholding + 200 ms physiological refractory blanking + R-peak refinement
  2. Optical PPG Systolic Peak Detection & Instantaneous Pulse Rate Estimation
  3. ECG vs. PPG Heart-Rate Comparison, Bland-Altman Agreement, and Pulse Transit Time (PTT)
  4. Quantitative Performance Evaluation (SNR, Delta-SNR, MSE, RMSE, PRD, r, Se, +P, F1)
"""

from __future__ import annotations
import numpy as np
from scipy import signal as sp_signal
from typing import Dict, Any, Sequence
from .dsp_filters import apply_convolution_sum_explicit


def pan_tompkins_detector(
    ecg_signal: np.ndarray,
    fs: float = 360.0,
    refractory_sec: float = 0.240,
    apply_qrs_bandpass: bool = True,
) -> Dict[str, Any]:
    """
    Execute the Pan-Tompkins QRS detection pipeline on `ecg_signal` (sampled at `fs` Hz)
    and return all intermediate stage waveforms plus detected R-peak sample indices.
    """
    nyq = 0.5 * fs

    # Step 1: Bandpass filter (5 - 15 Hz) to isolate QRS complex energy and suppress P/T waves & noise
    if apply_qrs_bandpass:
        sos_qrs = sp_signal.butter(3, [5.0 / nyq, 15.0 / nyq], btype="bandpass", output="sos")
        x_bp = sp_signal.sosfiltfilt(sos_qrs, ecg_signal)
    else:
        x_bp = ecg_signal.copy()

    # Step 2: 5-point LTI Derivative Filter (enhances steep QRS slopes)
    # Difference equation: y[n] = (fs/8)*(x[n] + 2x[n-1] - 2x[n-3] - x[n-4])
    h_deriv = (fs / 8.0) * np.array([1.0, 2.0, 0.0, -2.0, -1.0], dtype=float)
    y_deriv = apply_convolution_sum_explicit(h_deriv, x_bp)
    # Compensate 2-sample group delay of the 5-point antisymmetric derivative filter
    y_deriv = np.roll(y_deriv, -2)
    y_deriv[-2:] = 0.0

    # Step 3: Nonlinear Squaring (makes all points positive & amplifies high-slope QRS spikes)
    y_sq = y_deriv ** 2

    # Step 4: Moving-Window Integration LTI Filter (150 ms window -> N_w = 54 samples at 360 Hz)
    N_w = max(1, int(round(0.150 * fs)))
    h_mwi = np.ones(N_w, dtype=float) / float(N_w)
    y_mwi = apply_convolution_sum_explicit(h_mwi, y_sq)
    # Compensate half-window delay (N_w // 2 samples)
    half_w = N_w // 2
    y_mwi_aligned = np.roll(y_mwi, -half_w)
    y_mwi_aligned[-half_w:] = y_mwi_aligned[-half_w - 1]

    # Step 5: Adaptive Thresholding & Peak Detection with Physiological Refractory Period (240 ms)
    min_dist = max(1, int(round(refractory_sec * fs)))
    # Robust threshold based on running percentile / signal & noise level adaptation
    base_thresh = 0.22 * np.percentile(y_mwi_aligned, 96)
    prominence_min = 0.12 * np.percentile(y_mwi_aligned, 95)

    mwi_peaks, _ = sp_signal.find_peaks(
        y_mwi_aligned,
        height=base_thresh,
        distance=min_dist,
        prominence=prominence_min,
    )

    # Adaptive running threshold curve (Pan & Tompkins SPKI / NPKI tracking for visualization)
    spki = float(np.percentile(y_mwi_aligned, 95)) * 0.75
    npki = float(np.percentile(y_mwi_aligned, 50))
    threshold_trace = np.full_like(y_mwi_aligned, npki + 0.25 * (spki - npki))
    all_local_peaks, _ = sp_signal.find_peaks(y_mwi_aligned, distance=max(1, int(0.08 * fs)))
    last_idx = 0
    for pk in all_local_peaks:
        val = float(y_mwi_aligned[pk])
        th = npki + 0.25 * (spki - npki)
        threshold_trace[last_idx:pk] = th
        if val >= th:
            spki = 0.125 * val + 0.875 * spki
        else:
            npki = 0.125 * val + 0.875 * npki
        last_idx = pk
    threshold_trace[last_idx:] = npki + 0.25 * (spki - npki)

    # Step 6: Refine each MWI peak to the exact local R-peak maximum in the signal
    search_rad = int(round(0.085 * fs))
    r_peaks = []
    N = len(ecg_signal)
    for mp in mwi_peaks:
        lo = max(0, mp - search_rad)
        hi = min(N, mp + search_rad + 1)
        local_max = lo + int(np.argmax(ecg_signal[lo:hi]))
        if len(r_peaks) == 0 or (local_max - r_peaks[-1]) >= min_dist:
            r_peaks.append(local_max)

    r_peaks = np.array(r_peaks, dtype=int)
    t_r = r_peaks / fs
    if len(t_r) >= 2:
        rr_intervals_sec = np.diff(t_r)
        hr_bpm = 60.0 / rr_intervals_sec
        t_hr = 0.5 * (t_r[:-1] + t_r[1:])
    else:
        rr_intervals_sec = np.array([])
        hr_bpm = np.array([])
        t_hr = np.array([])

    return {
        "x_bp": x_bp,
        "h_deriv": h_deriv,
        "y_deriv": y_deriv,
        "y_sq": y_sq,
        "N_w": N_w,
        "h_mwi": h_mwi,
        "y_mwi": y_mwi_aligned,
        "threshold_trace": threshold_trace,
        "r_peaks": r_peaks,
        "r_times": t_r,
        "rr_intervals_sec": rr_intervals_sec,
        "hr_bpm": hr_bpm,
        "t_hr": t_hr,
    }


def detect_ppg_systolic_peaks(
    ppg_signal: np.ndarray,
    fs_ppg: float = 100.0,
    min_distance_sec: float = 0.38,
) -> Dict[str, Any]:
    """
    Detect systolic pulse peaks in the conditioned PPG waveform and estimate
    instantaneous Pulse Rate (PR in BPM) and Pulse-to-Pulse (PP) intervals.
    """
    min_dist = max(1, int(round(min_distance_sec * fs_ppg)))
    height_th = float(np.percentile(ppg_signal, 62))
    prom_th = 0.25 * float(np.std(ppg_signal))

    peaks, _ = sp_signal.find_peaks(
        ppg_signal,
        height=height_th,
        distance=min_dist,
        prominence=prom_th,
    )
    peaks = np.asarray(peaks, dtype=int)
    t_peaks = peaks / fs_ppg

    if len(t_peaks) >= 2:
        pp_intervals_sec = np.diff(t_peaks)
        pr_bpm = 60.0 / pp_intervals_sec
        t_pr = 0.5 * (t_peaks[:-1] + t_peaks[1:])
    else:
        pp_intervals_sec = np.array([])
        pr_bpm = np.array([])
        t_pr = np.array([])

    return {
        "ppg_peaks": peaks,
        "ppg_times": t_peaks,
        "pp_intervals_sec": pp_intervals_sec,
        "pr_bpm": pr_bpm,
        "t_pr": t_pr,
    }


# =============================================================================
# Quantitative Performance Metrics (SNR, MSE, RMSE, PRD, Beat Detection Accuracy)
# =============================================================================

def compute_signal_metrics(
    x_ref: np.ndarray,
    x_est: np.ndarray,
) -> Dict[str, float]:
    """
    Compute quantitative waveform restoration metrics relative to ground-truth `x_ref`:
      - SNR (dB) = 10 * log10( sum(x_ref^2) / sum((x_ref - x_est)^2) )
      - MSE = mean((x_ref - x_est)^2)
      - RMSE = sqrt(MSE)
      - PRD (%) = 100 * sqrt( sum((x_ref - x_est)^2) / sum(x_ref^2) )
      - Pearson Correlation Coefficient r
    """
    err = x_ref - x_est
    p_ref = float(np.mean(x_ref ** 2))
    mse = float(np.mean(err ** 2))
    rmse = float(np.sqrt(mse))
    snr_db = float(10.0 * np.log10(p_ref / max(mse, 1e-20)))
    prd_pct = float(100.0 * np.sqrt(mse / max(p_ref, 1e-20)))
    corr = float(np.corrcoef(x_ref, x_est)[0, 1])
    return {
        "snr_db": snr_db,
        "mse": mse,
        "rmse": rmse,
        "prd_pct": prd_pct,
        "corr_r": corr,
    }


def evaluate_beat_detection(
    gt_times: np.ndarray,
    det_times: np.ndarray,
    tolerance_sec: float = 0.075,
) -> Dict[str, float]:
    """
    Evaluate beat-detection accuracy within ANSI/AAMI EC57 tolerance window (+/- 75 ms):
      - True Positives (TP), False Negatives (FN), False Positives (FP)
      - Sensitivity (Se) = TP / (TP + FN)
      - Positive Predictivity (+P / Precision) = TP / (TP + FP)
      - Detection Accuracy = TP / (TP + FP + FN)
      - F1 Score = 2 * TP / (2 * TP + FP + FN)
      - Timing MAE (ms)
    """
    matched_det = set()
    timing_errors = []
    tp = 0

    for t_gt in gt_times:
        if len(det_times) == 0:
            break
        diffs = np.abs(det_times - t_gt)
        idx = int(np.argmin(diffs))
        if diffs[idx] <= tolerance_sec and idx not in matched_det:
            tp += 1
            matched_det.add(idx)
            timing_errors.append(float(diffs[idx]))

    fn = int(len(gt_times) - tp)
    fp = int(len(det_times) - tp)

    se = 100.0 * tp / max(tp + fn, 1)
    pp = 100.0 * tp / max(tp + fp, 1)
    acc = 100.0 * tp / max(tp + fp + fn, 1)
    f1 = 100.0 * (2.0 * tp) / max(2 * tp + fp + fn, 1)
    mae_ms = 1000.0 * float(np.mean(timing_errors)) if timing_errors else float("nan")

    # Compare beat-to-beat HR (BPM)
    if len(gt_times) >= 2 and len(det_times) >= 2:
        hr_gt = 60.0 / np.diff(gt_times)
        t_hr_gt = 0.5 * (gt_times[:-1] + gt_times[1:])
        hr_det = 60.0 / np.diff(det_times)
        t_hr_det = 0.5 * (det_times[:-1] + det_times[1:])
        hr_det_interp = np.interp(t_hr_gt, t_hr_det, hr_det)
        hr_mae_bpm = float(np.mean(np.abs(hr_gt - hr_det_interp)))
        hr_rmse_bpm = float(np.sqrt(np.mean((hr_gt - hr_det_interp) ** 2)))
    else:
        hr_mae_bpm = float("nan")
        hr_rmse_bpm = float("nan")

    return {
        "total_gt_beats": int(len(gt_times)),
        "total_det_beats": int(len(det_times)),
        "TP": int(tp),
        "FP": int(fp),
        "FN": int(fn),
        "sensitivity_pct": float(se),
        "positive_predictivity_pct": float(pp),
        "accuracy_pct": float(acc),
        "f1_pct": float(f1),
        "timing_mae_ms": mae_ms,
        "hr_mae_bpm": hr_mae_bpm,
        "hr_rmse_bpm": hr_rmse_bpm,
    }


def compare_ecg_and_ppg_hr(
    r_times_det: np.ndarray,
    ppg_times_det: np.ndarray,
) -> Dict[str, Any]:
    """
    Compare beat-to-beat Heart Rate (HR from ECG) and Pulse Rate (PR from PPG),
    computing Bland-Altman statistics (mean bias and +/- 1.96 SD limits of agreement),
    Pearson correlation, MAE/RMSE, and beat-to-beat Pulse Transit Time (PTT).
    """
    # Match each detected ECG R-peak to the immediately following PPG systolic peak
    ptt_sec = []
    matched_r_times = []
    matched_ppg_times = []

    for tr in r_times_det:
        candidates = ppg_times_det[(ppg_times_det > tr + 0.10) & (ppg_times_det < tr + 0.45)]
        if len(candidates) > 0:
            t_ppg = float(candidates[0])
            matched_r_times.append(float(tr))
            matched_ppg_times.append(t_ppg)
            ptt_sec.append(t_ppg - float(tr))

    matched_r_times = np.array(matched_r_times)
    matched_ppg_times = np.array(matched_ppg_times)
    ptt_ms = 1000.0 * np.array(ptt_sec)

    # Beat-to-beat instantaneous HR and PR on common time grid
    t_hr_ecg = 0.5 * (r_times_det[:-1] + r_times_det[1:])
    hr_ecg = 60.0 / np.diff(r_times_det)

    t_pr_ppg = 0.5 * (ppg_times_det[:-1] + ppg_times_det[1:])
    pr_ppg = 60.0 / np.diff(ppg_times_det)

    pr_interp = np.interp(t_hr_ecg, t_pr_ppg, pr_ppg)
    diff_bpm = pr_interp - hr_ecg
    mean_bpm = 0.5 * (pr_interp + hr_ecg)

    bias_bpm = float(np.mean(diff_bpm))
    sd_bpm = float(np.std(diff_bpm, ddof=1))
    loa_low = bias_bpm - 1.96 * sd_bpm
    loa_high = bias_bpm + 1.96 * sd_bpm
    mae_bpm = float(np.mean(np.abs(diff_bpm)))
    rmse_bpm = float(np.sqrt(np.mean(diff_bpm ** 2)))
    corr_r = float(np.corrcoef(hr_ecg, pr_interp)[0, 1])

    return {
        "t_common": t_hr_ecg,
        "hr_ecg": hr_ecg,
        "pr_ppg_interp": pr_interp,
        "t_pr_ppg": t_pr_ppg,
        "pr_ppg": pr_ppg,
        "mean_bpm": mean_bpm,
        "diff_bpm": diff_bpm,
        "bias_bpm": bias_bpm,
        "sd_bpm": sd_bpm,
        "loa_low_bpm": loa_low,
        "loa_high_bpm": loa_high,
        "mae_bpm": mae_bpm,
        "rmse_bpm": rmse_bpm,
        "corr_r": corr_r,
        "matched_r_times": matched_r_times,
        "matched_ppg_times": matched_ppg_times,
        "ptt_ms": ptt_ms,
        "ptt_mean_ms": float(np.mean(ptt_ms)) if len(ptt_ms) else float("nan"),
        "ptt_std_ms": float(np.std(ptt_ms)) if len(ptt_ms) else float("nan"),
    }


def run_snr_robustness_sweep(
    ecg_clean: np.ndarray,
    ecg_noise_template: np.ndarray,
    r_times_gt: np.ndarray,
    filter_bank: Dict[str, Any],
    fs: float = 360.0,
    input_snrs_db: Sequence[float] = (-10.0, -5.0, -2.0, 0.0, 3.0, 5.0, 10.0, 15.0, 20.0),
) -> Dict[str, Any]:
    """
    Evaluate output SNR, SNR improvement (Delta-SNR), RMSE, and Pan-Tompkins F1
    score across a wide range of input SNRs (-10 dB to +20 dB), comparing:
      - Unfiltered noisy ECG
      - 3-stage IIR Cascade (Butterworth HP + 50 Hz Pole-Zero Notch + Butterworth LP)
      - Linear-Phase FIR Bandpass + 50 Hz Notch
    """
    from .dsp_filters import filter_ecg_cascade

    rng = np.random.default_rng(123)
    p_clean = float(np.mean(ecg_clean ** 2))
    # Combine structured out-of-band clinical noise (BW + 50 Hz PLI + HF EMG) with 12% broadband thermal noise
    broadband = rng.normal(0.0, np.std(ecg_noise_template) * 0.35, size=len(ecg_clean))
    composite_template = ecg_noise_template + broadband
    p_noise_base = float(np.mean(composite_template ** 2))
    unit_noise = composite_template / np.sqrt(max(p_noise_base, 1e-20))

    out_snr_iir = []
    out_snr_fir = []
    f1_unfiltered = []
    f1_filtered_iir = []
    f1_filtered_fir = []
    rmse_iir = []

    for snr_in in input_snrs_db:
        target_noise_power = p_clean / (10.0 ** (snr_in / 10.0))
        scaled_noise = unit_noise * np.sqrt(target_noise_power)
        x_in = ecg_clean + scaled_noise

        casc = filter_ecg_cascade(x_in, filter_bank, zero_phase=True)
        y_iir = casc["ecg_filtered_iir"]
        y_fir = casc["ecg_filtered_fir"]

        m_iir = compute_signal_metrics(ecg_clean, y_iir)
        m_fir = compute_signal_metrics(ecg_clean, y_fir)
        out_snr_iir.append(m_iir["snr_db"])
        out_snr_fir.append(m_fir["snr_db"])
        rmse_iir.append(m_iir["rmse"])

        # Beat detection on raw noisy (without bandpass prefiltering) vs IIR filtered vs FIR filtered
        pt_raw = pan_tompkins_detector(x_in, fs=fs, apply_qrs_bandpass=False)
        pt_iir = pan_tompkins_detector(y_iir, fs=fs, apply_qrs_bandpass=True)
        pt_fir = pan_tompkins_detector(y_fir, fs=fs, apply_qrs_bandpass=True)

        ev_raw = evaluate_beat_detection(r_times_gt, pt_raw["r_times"])
        ev_iir = evaluate_beat_detection(r_times_gt, pt_iir["r_times"])
        ev_fir = evaluate_beat_detection(r_times_gt, pt_fir["r_times"])

        f1_unfiltered.append(ev_raw["f1_pct"])
        f1_filtered_iir.append(ev_iir["f1_pct"])
        f1_filtered_fir.append(ev_fir["f1_pct"])

    return {
        "input_snrs_db": [float(s) for s in input_snrs_db],
        "out_snr_iir_db": out_snr_iir,
        "out_snr_fir_db": out_snr_fir,
        "delta_snr_iir_db": [float(o - i) for i, o in zip(input_snrs_db, out_snr_iir)],
        "delta_snr_fir_db": [float(o - i) for i, o in zip(input_snrs_db, out_snr_fir)],
        "rmse_iir": rmse_iir,
        "f1_unfiltered_pct": f1_unfiltered,
        "f1_filtered_iir_pct": f1_filtered_iir,
        "f1_filtered_fir_pct": f1_filtered_fir,
    }
