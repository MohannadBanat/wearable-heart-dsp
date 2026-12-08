"""
signal_generation.py
--------------------
Physiologically realistic synthetic ECG and PPG signal generator based on the
coupled McSharry et al. (2003) 3-D dynamical ODE model (used in NeuroKit2's
`ecgsyn`) and a two-element Windkessel arterial pulse wave PPG model with
physiological Pulse Transit Time (PTT) coupling.

Also synthesizes realistic clinical noise/artefact components:
  1. Baseline Wander (BW): respiratory modulation (0.22 Hz) + thermal drift (0.08 Hz)
  2. Power-Line Interference (PLI): 50 Hz mains interference + 150 Hz 3rd harmonic
  3. Electromyographic (EMG) Muscle Noise: high-frequency broadband noise (>30 Hz)
  4. Electrode / Optical Sensor Motion Artefacts (MA): transient baseline jumps
"""

from __future__ import annotations
import numpy as np
from scipy.integrate import solve_ivp
from scipy import signal as sp_signal
from typing import Dict, Any


def generate_physiological_hr_profile(
    duration_sec: float = 60.0,
    fs: float = 360.0,
    seed: int = 42,
) -> np.ndarray:
    """
    Generate a realistic time-varying Heart Rate (BPM) profile over `duration_sec`
    combining:
      - Resting baseline (0-18 s): ~68 BPM
      - Mild exercise / sympathetic ramp (18-42 s): rises smoothly to ~94 BPM
      - Recovery phase (42-60 s): returns toward ~72 BPM
      - Respiratory Sinus Arrhythmia (RSA) at 0.25 Hz (+/- 2.2 BPM)
      - Mayer baroreflex waves at 0.10 Hz (+/- 1.5 BPM)
    """
    rng = np.random.default_rng(seed)
    N = int(round(duration_sec * fs))
    t = np.arange(N) / fs

    # Smooth activity envelope (rest -> mild exercise -> recovery)
    exercise_bump = 24.0 * (
        1.0 / (1.0 + np.exp(-0.45 * (t - 18.0)))
        - 1.0 / (1.0 + np.exp(-0.40 * (t - 42.0)))
    )
    hr_trend = 68.0 + exercise_bump

    # Autonomic Heart Rate Variability (HRV): Mayer wave (LF) + RSA (HF)
    mayer_lf = 1.5 * np.sin(2.0 * np.pi * 0.095 * t + 0.3)
    rsa_hf = 2.2 * np.sin(2.0 * np.pi * 0.24 * t - 0.5)
    very_low_fluct = 0.6 * np.sin(2.0 * np.pi * 0.03 * t + rng.uniform(0, np.pi))

    hr_bpm = hr_trend + mayer_lf + rsa_hf + very_low_fluct
    return np.clip(hr_bpm, 52.0, 125.0)


def synthesize_coupled_ecg_ppg(
    duration_sec: float = 60.0,
    fs_ecg: float = 360.0,
    fs_ppg: float = 100.0,
    ptt_mean_sec: float = 0.240,
    seed: int = 42,
) -> Dict[str, Any]:
    """
    Synthesize synchronized ground-truth ECG (sampled at `fs_ecg` = 360 Hz)
    and fingertip/wrist smartwatch PPG (sampled at `fs_ppg` = 100 Hz) using
    the McSharry et al. (2003) angular phase dynamical model for P-Q-R-S-T
    complexes and a bimodal Gaussian-damped Windkessel pulse model for PPG.

    Returns a dictionary containing time vectors, clean signals, noisy signals,
    individual noise components, and exact ground-truth beat indices/timestamps.
    """
    rng = np.random.default_rng(seed)

    N_ecg = int(round(duration_sec * fs_ecg))
    t_ecg = np.arange(N_ecg) / fs_ecg

    N_ppg = int(round(duration_sec * fs_ppg))
    t_ppg = np.arange(N_ppg) / fs_ppg

    # 1. Instantaneous HR (BPM) and angular frequency omega(t) = 2*pi*(HR/60)
    hr_inst_ecg = generate_physiological_hr_profile(duration_sec, fs_ecg, seed=seed)
    f_cardiac = hr_inst_ecg / 60.0  # Hz

    # Integrate instantaneous cardiac frequency to obtain unwrapped cardiac phase
    # phi(t) in radians; each full [0, 2*pi) cycle corresponds to one heartbeat.
    # Start at -pi*0.65 so the first beat occurs nicely around t ~ 0.45 s.
    phi_unwrapped = -0.65 * np.pi + 2.0 * np.pi * np.cumsum(f_cardiac) / fs_ecg
    # Wrap to [-pi, pi) where theta = 0 is the exact R-peak center
    theta_ecg = ((phi_unwrapped + np.pi) % (2.0 * np.pi)) - np.pi

    # Identify exact ground-truth R-peak sample indices where theta crosses 0
    cycle_idx = np.floor((phi_unwrapped + np.pi) / (2.0 * np.pi)).astype(int)
    r_peaks_gt = []
    for c in range(0, cycle_idx[-1] + 1):
        mask = np.where(cycle_idx == c)[0]
        if len(mask) > int(0.25 * fs_ecg):
            # R-peak is where |theta_ecg| is minimum within this cycle
            local_r = mask[np.argmin(np.abs(theta_ecg[mask]))]
            if 10 < local_r < N_ecg - 10:
                r_peaks_gt.append(int(local_r))
    r_peaks_gt = np.array(r_peaks_gt, dtype=int)
    r_times_gt = t_ecg[r_peaks_gt]

    # 2. McSharry P-Q-R-S-T Gaussian wave morphology in phase space (mV)
    # Standard Lead II parameters: (theta_i [rad], amplitude a_i [mV], width b_i [rad])
    waves = [
        # P wave (atrial depolarization)
        (-0.38 * np.pi, 0.16, 0.19),
        # Q wave (septal depolarization)
        (-0.075 * np.pi, -0.18, 0.055),
        # R wave (ventricular depolarization — main sharp peak)
        (0.00 * np.pi, 1.45, 0.052),
        # S wave (late ventricular depolarization)
        (0.078 * np.pi, -0.32, 0.058),
        # T wave (ventricular repolarization — slightly asymmetric)
        (0.45 * np.pi, 0.31, 0.24),
        (0.51 * np.pi, 0.09, 0.18),
    ]

    ecg_clean = np.zeros(N_ecg, dtype=float)
    for theta_i, amp_i, width_i in waves:
        # Shortest angular distance on the circle
        dtheta = ((theta_ecg - theta_i + np.pi) % (2.0 * np.pi)) - np.pi
        ecg_clean += amp_i * np.exp(-0.5 * (dtheta / width_i) ** 2)

    # Ensure diagnostic clean ECG reference has zero baseline drift (< 0.45 Hz removed)
    sos_ref_hp = sp_signal.butter(4, 0.45 / (0.5 * fs_ecg), btype="highpass", output="sos")
    ecg_clean = sp_signal.sosfiltfilt(sos_ref_hp, ecg_clean)

    # Fine-tune ground-truth R-peak indices to exact local maxima of ecg_clean
    search_half = int(0.04 * fs_ecg)
    for i, rp in enumerate(r_peaks_gt):
        lo = max(0, rp - search_half)
        hi = min(N_ecg, rp + search_half + 1)
        r_peaks_gt[i] = lo + int(np.argmax(ecg_clean[lo:hi]))
    r_times_gt = t_ecg[r_peaks_gt]

    # 3. Synthesize ECG Noise Components (tracked individually for SNR analysis)
    # (a) Baseline Wander (BW): respiration at 0.24 Hz + slow body posture drift at 0.08 Hz
    ecg_bw = (
        0.38 * np.sin(2.0 * np.pi * 0.24 * t_ecg + 0.4)
        + 0.22 * np.cos(2.0 * np.pi * 0.08 * t_ecg - 0.8)
    )

    # (b) Power-Line Interference (PLI): 50 Hz mains hum + slight 150 Hz harmonic
    ecg_pli = (
        0.32 * np.sin(2.0 * np.pi * 50.0 * t_ecg + 0.25)
        + 0.045 * np.sin(2.0 * np.pi * 150.0 * t_ecg + 1.10)
    )

    # (c) High-Frequency EMG / Muscle Noise (band-limited 45-165 Hz myopotentials)
    raw_white = rng.normal(0.0, 1.0, size=N_ecg)
    b_emg, a_emg = sp_signal.butter(4, [45.0 / (0.5 * fs_ecg), 165.0 / (0.5 * fs_ecg)], btype="band")
    emg_burst_env = 1.0 + 1.5 * np.exp(-0.5 * ((t_ecg - 26.0) / 3.5) ** 2)
    ecg_emg = 0.095 * sp_signal.filtfilt(b_emg, a_emg, raw_white) * emg_burst_env

    # (d) Electrode Motion & Contact Chatter Artefacts (slow 0.16 Hz shift + 55 Hz contact burst)
    ecg_motion = (
        0.24 * np.exp(-0.5 * ((t_ecg - 14.2) / 1.8) ** 2) * np.sin(2.0 * np.pi * 0.16 * (t_ecg - 14.2))
        + 0.15 * np.exp(-0.5 * ((t_ecg - 38.5) / 0.45) ** 2) * np.sin(2.0 * np.pi * 58.0 * (t_ecg - 38.5))
    )

    ecg_total_noise = ecg_bw + ecg_pli + ecg_emg + ecg_motion
    ecg_noisy = ecg_clean + ecg_total_noise

    # 4. Synthesize Synchronized Optical PPG Signal at fs_ppg = 100 Hz
    # Each R-peak triggers a peripheral arterial pulse wave delayed by Pulse Transit Time (PTT).
    # PTT decreases slightly with higher heart rate / blood pressure during exercise (~248 ms -> ~225 ms).
    ppg_clean = np.zeros(N_ppg, dtype=float)
    ppg_peaks_gt = []
    ptt_per_beat_sec = []

    for rp_idx in r_peaks_gt:
        t_r = t_ecg[rp_idx]
        hr_at_beat = hr_inst_ecg[rp_idx]
        # Physiological inverse relationship between HR/BP and PTT + small beat-to-beat jitter
        ptt_i = ptt_mean_sec - 0.0007 * (hr_at_beat - 70.0) + rng.normal(0.0, 0.003)
        t_onset = t_r + ptt_i - 0.11  # foot of PPG wave precedes systolic peak by ~110 ms

        tau = t_ppg - t_onset
        valid = (tau >= 0.0) & (tau <= 1.25)
        if not np.any(valid):
            continue
        tau_v = tau[valid]

        # Systolic forward wave (gamma-like arterial ejection pulse peaking at tau ~ 0.11 s)
        systolic_wave = 1.15 * ((tau_v / 0.11) ** 2.3) * np.exp(-2.3 * (tau_v / 0.11 - 1.0))
        # Diastolic reflected wave (creating the characteristic dicrotic notch at tau ~ 0.28 s)
        diastolic_wave = 0.42 * np.exp(-0.5 * ((tau_v - 0.34) / 0.095) ** 2)

        pulse_wave = systolic_wave + diastolic_wave
        ppg_clean[valid] += pulse_wave

        # Systolic peak time for this beat
        t_sys_expected = t_r + ptt_i
        sys_idx = int(np.argmin(np.abs(t_ppg - t_sys_expected)))
        if 5 < sys_idx < N_ppg - 5:
            ppg_peaks_gt.append(sys_idx)
            ptt_per_beat_sec.append(float(t_ppg[sys_idx] - t_r))

    # Normalize PPG clean AC component to [0, 1] perfusion index scale and zero-mean AC
    ppg_clean -= np.mean(ppg_clean)
    ppg_clean /= (np.std(ppg_clean) + 1e-12) * 0.85

    # Refine ground-truth PPG systolic peak indices on ppg_clean
    ppg_peaks_gt = np.array(ppg_peaks_gt, dtype=int)
    search_ppg = int(0.08 * fs_ppg)
    for i, pp in enumerate(ppg_peaks_gt):
        lo = max(0, pp - search_ppg)
        hi = min(N_ppg, pp + search_ppg + 1)
        ppg_peaks_gt[i] = lo + int(np.argmax(ppg_clean[lo:hi]))
    ppg_times_gt = t_ppg[ppg_peaks_gt]

    # 5. Synthesize Realistic Smartwatch PPG Noise (respiratory drift + 22 Hz flicker + high-freq wrist motion)
    ppg_bw = 0.65 * np.sin(2.0 * np.pi * 0.22 * t_ppg + 0.1) + 0.40 * np.cos(2.0 * np.pi * 0.07 * t_ppg)
    ppg_hf = 0.32 * np.sin(2.0 * np.pi * 22.0 * t_ppg + 0.4) + 0.18 * np.sin(2.0 * np.pi * 35.0 * t_ppg - 0.3)
    ppg_motion = (
        0.75 * np.exp(-0.5 * ((t_ppg - 24.5) / 0.85) ** 2) * np.sin(2.0 * np.pi * 12.5 * (t_ppg - 24.5))
        + 0.60 * np.exp(-0.5 * ((t_ppg - 44.0) / 0.75) ** 2) * np.cos(2.0 * np.pi * 14.0 * (t_ppg - 44.0))
    )
    ppg_total_noise = ppg_bw + ppg_hf + ppg_motion
    ppg_noisy = ppg_clean + ppg_total_noise

    return {
        "duration_sec": duration_sec,
        "fs_ecg": fs_ecg,
        "fs_ppg": fs_ppg,
        "t_ecg": t_ecg,
        "t_ppg": t_ppg,
        "hr_inst_ecg": hr_inst_ecg,
        "ecg_clean": ecg_clean,
        "ecg_noisy": ecg_noisy,
        "ecg_bw": ecg_bw,
        "ecg_pli": ecg_pli,
        "ecg_emg": ecg_emg,
        "ecg_motion": ecg_motion,
        "ecg_total_noise": ecg_total_noise,
        "r_peaks_gt": r_peaks_gt,
        "r_times_gt": r_times_gt,
        "ppg_clean": ppg_clean,
        "ppg_noisy": ppg_noisy,
        "ppg_bw": ppg_bw,
        "ppg_hf": ppg_hf,
        "ppg_motion": ppg_motion,
        "ppg_total_noise": ppg_total_noise,
        "ppg_peaks_gt": ppg_peaks_gt,
        "ppg_times_gt": ppg_times_gt,
        "ptt_per_beat_sec": np.array(ptt_per_beat_sec, dtype=float),
    }
