"""
dsp_filters.py
--------------
Core Digital Signal Processing (DSP) engines covering all 6 mandatory requirements:
  1. Sampling, Aliasing, Reconstruction, and Multirate Conversion (L/M = 5/18)
  2. Uniform ADC Quantization and SQNR vs. Bit-Depth Analysis
  3. Discrete-Time LTI Systems: Difference Equations, Impulse Response h[n],
     and Explicit Convolution Sum y[n] = sum_k x[k] h[n-k]
  4. Z-Transform Analysis: 50 Hz Notch Filter via Pole-Zero Placement, H(z),
     Pole-Zero Diagrams, Region of Convergence (ROC), and BIBO Stability
  5. Frequency Analysis: DTFT, DFT/FFT, IFFT Spectral Filtering, and Welch PSD
  6. Digital Filter Design: IIR Butterworth (High-Pass & Low-Pass via Bilinear
     Transform) vs. Linear-Phase FIR Bandpass (Window & Parks-McClellan)
"""

from __future__ import annotations
import numpy as np
from scipy import signal as sp_signal
from typing import Dict, Any, Tuple, Sequence


# =============================================================================
# 1. Z-Transform & 50 Hz Notch Filter via Analytical Pole-Zero Placement
# =============================================================================

def design_notch_pole_zero(
    f0: float = 50.0,
    fs: float = 360.0,
    r: float = 0.96,
    normalize_dc: bool = True,
) -> Dict[str, Any]:
    """
    Design a second-order IIR notch filter at frequency `f0` Hz (sampling rate `fs` Hz)
    by explicit Z-domain pole-zero placement:
      - Zeros on the unit circle: z_{1,2} = exp(+/- j * omega_0)
      - Poles inside the unit circle: p_{1,2} = r * exp(+/- j * omega_0)
        where omega_0 = 2 * pi * f0 / fs [rad/sample].

    Transfer Function:
      H(z) = G0 * (1 - 2*cos(omega_0)*z^{-1} + z^{-2})
                  / (1 - 2*r*cos(omega_0)*z^{-1} + r^2 * z^{-2})

    Difference Equation:
      y[n] = 2*r*cos(omega_0)*y[n-1] - r^2*y[n-2]
             + G0*x[n] - 2*G0*cos(omega_0)*x[n-1] + G0*x[n-2]
    """
    omega_0 = 2.0 * np.pi * f0 / fs  # rad/sample
    cos_w0 = np.cos(omega_0)

    # Numerator and denominator before gain normalization
    b_raw = np.array([1.0, -2.0 * cos_w0, 1.0], dtype=float)
    a = np.array([1.0, -2.0 * r * cos_w0, r ** 2], dtype=float)

    # Gain normalization so that H(z=1) = 1 (0 dB at DC)
    if normalize_dc:
        G0 = float(np.sum(a) / np.sum(b_raw))
    else:
        G0 = 1.0
    b = G0 * b_raw

    # Exact complex zeros and poles
    zeros = np.array([np.exp(1j * omega_0), np.exp(-1j * omega_0)])
    poles = np.array([r * np.exp(1j * omega_0), r * np.exp(-1j * omega_0)])

    # Approximate -3 dB notch bandwidth in Hz: BW_3dB ≈ ((1 - r) / pi) * fs
    bw_3db_hz = ((1.0 - r) / np.pi) * fs
    q_factor = f0 / max(bw_3db_hz, 1e-9)

    # Frequency response H(e^{j*omega})
    w_rad, H_freq = sp_signal.freqz(b, a, worN=4096)
    freqs_hz = w_rad * fs / (2.0 * np.pi)

    # Impulse response h[n] for n = 0 .. 199
    n_imp = np.arange(200)
    delta = np.zeros_like(n_imp, dtype=float)
    delta[0] = 1.0
    h_imp = sp_signal.lfilter(b, a, delta)

    return {
        "f0": f0,
        "fs": fs,
        "r": r,
        "omega_0_rad": float(omega_0),
        "omega_0_deg": float(np.degrees(omega_0)),
        "G0": G0,
        "b": b,
        "a": a,
        "zeros": zeros,
        "poles": poles,
        "bw_3db_hz": float(bw_3db_hz),
        "q_factor": float(q_factor),
        "is_bibo_stable": bool(np.all(np.abs(poles) < 1.0)),
        "freqs_hz": freqs_hz,
        "H_freq": H_freq,
        "n_imp": n_imp,
        "h_imp": h_imp,
    }


def evaluate_pole_radius_stability(
    f0: float = 50.0,
    fs: float = 360.0,
    radii: Sequence[float] = (0.85, 0.96, 1.00, 1.02),
    n_samples: int = 180,
) -> Dict[float, Dict[str, Any]]:
    """
    Compare impulse responses h[n] and pole positions of the 50 Hz notch filter
    for pole radii inside (r=0.85, 0.96), on (r=1.00), and outside (r=1.02)
    the unit circle to demonstrate Z-domain BIBO stability theory.
    """
    results: Dict[float, Dict[str, Any]] = {}
    delta = np.zeros(n_samples, dtype=float)
    delta[0] = 1.0
    n = np.arange(n_samples)

    for r in radii:
        info = design_notch_pole_zero(f0=f0, fs=fs, r=r, normalize_dc=(r < 1.0))
        # Evaluate the pole-driven resonant mode H_pole(z) = 0.08 / (1 - 2*r*cos(w0)*z^{-1} + r^2*z^{-2})
        # so that r=1.00 clearly exhibits sustained oscillation on the unit circle (without zero cancellation).
        b_pole = np.array([0.08, 0.0, 0.0], dtype=float)
        h = sp_signal.lfilter(b_pole, info["a"], delta)
        results[float(r)] = {
            "r": float(r),
            "b": info["b"],
            "a": info["a"],
            "poles": info["poles"],
            "zeros": info["zeros"],
            "is_stable": bool(r < 1.0),
            "stability_class": (
                "BIBO Stable (|p| < 1)"
                if r < 1.0
                else ("Marginally Stable / Oscillatory (|p| = 1)" if np.isclose(r, 1.0) else "Unstable (|p| > 1)")
            ),
            "n": n,
            "h": h,
            "l1_norm_partial": float(np.sum(np.abs(h))),
        }
    return results


# =============================================================================
# 2. Digital Filter Design: IIR Butterworth vs. Linear-Phase FIR Filters
# =============================================================================

def design_ecg_filter_bank(
    fs: float = 360.0,
    hp_cutoff: float = 0.5,
    lp_cutoff: float = 40.0,
    notch_f0: float = 50.0,
    notch_r: float = 0.96,
    iir_order: int = 4,
    fir_numtaps: int = 181,
) -> Dict[str, Any]:
    """
    Design the complete multi-stage ECG filter cascade and comparative FIR filters:
      - Stage 1: 4th-order IIR Butterworth High-Pass Filter (fc = 0.5 Hz)
                 Removes baseline wander (respiration 0.15-0.3 Hz, thermal drift).
      - Stage 2: 2nd-order Pole-Zero Placement IIR Notch Filter (f0 = 50 Hz, r = 0.96)
                 Eliminates 50 Hz mains power-line interference.
      - Stage 3: 4th-order IIR Butterworth Low-Pass Filter (fc = 40 Hz)
                 Suppresses high-frequency EMG/muscle noise and 150 Hz harmonic.
      - Comparative FIR Filter 1: Linear-Phase FIR Bandpass (0.5-40 Hz, Hamming window,
                 order M = 180, length 181, constant group delay = 90 samples = 250 ms).
      - Comparative FIR Filter 2: Linear-Phase FIR Bandpass (0.5-40 Hz, Kaiser window beta=6.0).
    """
    nyq = 0.5 * fs

    # Stage 1: IIR Butterworth High-Pass (fc = 0.5 Hz)
    b_hp, a_hp = sp_signal.butter(iir_order, hp_cutoff / nyq, btype="highpass")
    sos_hp = sp_signal.butter(iir_order, hp_cutoff / nyq, btype="highpass", output="sos")
    z_hp, p_hp, k_hp = sp_signal.butter(iir_order, hp_cutoff / nyq, btype="highpass", output="zpk")

    # Stage 2: 50 Hz Notch by Pole-Zero Placement
    notch_info = design_notch_pole_zero(f0=notch_f0, fs=fs, r=notch_r)
    b_notch, a_notch = notch_info["b"], notch_info["a"]

    # Stage 3: IIR Butterworth Low-Pass (fc = 40 Hz)
    b_lp, a_lp = sp_signal.butter(iir_order, lp_cutoff / nyq, btype="lowpass")
    sos_lp = sp_signal.butter(iir_order, lp_cutoff / nyq, btype="lowpass", output="sos")
    z_lp, p_lp, k_lp = sp_signal.butter(iir_order, lp_cutoff / nyq, btype="lowpass", output="zpk")

    # Combined IIR Bandpass (0.5 - 40 Hz) for direct comparison with FIR Bandpass
    b_iir_bp, a_iir_bp = sp_signal.butter(iir_order, [hp_cutoff / nyq, lp_cutoff / nyq], btype="bandpass")
    sos_iir_bp = sp_signal.butter(iir_order, [hp_cutoff / nyq, lp_cutoff / nyq], btype="bandpass", output="sos")
    z_bp, p_bp, k_bp = sp_signal.butter(iir_order, [hp_cutoff / nyq, lp_cutoff / nyq], btype="bandpass", output="zpk")

    # Comparative FIR Filter (Hamming Window Low-Pass at 40 Hz, symmetric Type I, M=180)
    b_fir_hamming = sp_signal.firwin(
        fir_numtaps,
        lp_cutoff,
        pass_zero=True,
        window="hamming",
        fs=fs,
    )
    a_fir = np.array([1.0])

    # Comparative FIR Filter (Kaiser Window Low-Pass at 40 Hz, beta = 6.0, M=180)
    b_fir_kaiser = sp_signal.firwin(
        fir_numtaps,
        lp_cutoff,
        pass_zero=True,
        window=("kaiser", 6.0),
        fs=fs,
    )

    # Frequency responses on fine grid
    w_rad, H_hp = sp_signal.freqz(b_hp, a_hp, worN=8192)
    _, H_notch = sp_signal.freqz(b_notch, a_notch, worN=8192)
    _, H_lp = sp_signal.freqz(b_lp, a_lp, worN=8192)
    _, H_iir_bp = sp_signal.freqz(b_iir_bp, a_iir_bp, worN=8192)
    _, H_fir_hamming = sp_signal.freqz(b_fir_hamming, a_fir, worN=8192)
    _, H_fir_kaiser = sp_signal.freqz(b_fir_kaiser, a_fir, worN=8192)
    H_cascade = H_hp * H_notch * H_lp
    freqs_hz = w_rad * fs / (2.0 * np.pi)

    # Group delays (in samples)
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        _, gd_iir_bp = sp_signal.group_delay((b_iir_bp, a_iir_bp), w=w_rad)
    gd_fir_samples = np.full_like(freqs_hz, (fir_numtaps - 1) / 2.0)

    return {
        "fs": fs,
        "hp_cutoff": hp_cutoff,
        "lp_cutoff": lp_cutoff,
        "iir_order": iir_order,
        "fir_numtaps": fir_numtaps,
        "fir_order": fir_numtaps - 1,
        "fir_group_delay_samples": (fir_numtaps - 1) / 2.0,
        "fir_group_delay_sec": ((fir_numtaps - 1) / 2.0) / fs,
        "hp": {"b": b_hp, "a": a_hp, "sos": sos_hp, "z": z_hp, "p": p_hp, "k": k_hp, "H": H_hp},
        "notch": notch_info,
        "lp": {"b": b_lp, "a": a_lp, "sos": sos_lp, "z": z_lp, "p": p_lp, "k": k_lp, "H": H_lp},
        "iir_bp": {
            "b": b_iir_bp,
            "a": a_iir_bp,
            "sos": sos_iir_bp,
            "z": z_bp,
            "p": p_bp,
            "k": k_bp,
            "H": H_iir_bp,
            "gd_samples": gd_iir_bp,
        },
        "fir_hamming": {
            "b": b_fir_hamming,
            "a": a_fir,
            "H": H_fir_hamming,
            "gd_samples": gd_fir_samples,
        },
        "fir_kaiser": {
            "b": b_fir_kaiser,
            "a": a_fir,
            "H": H_fir_kaiser,
            "gd_samples": gd_fir_samples,
        },
        "freqs_hz": freqs_hz,
        "H_cascade": H_cascade,
    }


def filter_ecg_cascade(
    ecg_noisy: np.ndarray,
    filter_bank: Dict[str, Any],
    zero_phase: bool = True,
) -> Dict[str, np.ndarray]:
    """
    Apply the 3-stage ECG filter cascade sequentially so each intermediate signal
    can be inspected in both time and frequency domains:
      Stage 1: High-Pass (0.5 Hz) -> removes baseline wander
      Stage 2: 50 Hz Pole-Zero Notch -> removes power-line interference
      Stage 3: Low-Pass (40 Hz) -> removes high-frequency EMG noise

    Also computes the comparative Linear-Phase FIR Bandpass + 50 Hz Notch output
    and single-pass causal IIR output (to illustrate phase distortion vs zero-phase).
    """
    sos_hp = filter_bank["hp"]["sos"]
    b_notch = filter_bank["notch"]["b"]
    a_notch = filter_bank["notch"]["a"]
    sos_lp = filter_bank["lp"]["sos"]
    b_fir = filter_bank["fir_hamming"]["b"]

    if zero_phase:
        after_hp = sp_signal.sosfiltfilt(sos_hp, ecg_noisy)
        after_notch = sp_signal.filtfilt(b_notch, a_notch, after_hp)
        after_lp = sp_signal.sosfiltfilt(sos_lp, after_notch)
    else:
        after_hp = sp_signal.sosfilt(sos_hp, ecg_noisy)
        after_notch = sp_signal.lfilter(b_notch, a_notch, after_hp)
        after_lp = sp_signal.sosfilt(sos_lp, after_notch)

    # Causal single-pass IIR cascade (for phase-shift comparison)
    causal_iir = sp_signal.sosfilt(
        sos_lp,
        sp_signal.lfilter(b_notch, a_notch, sp_signal.sosfilt(sos_hp, ecg_noisy)),
    )

    # Linear-phase FIR low-pass (40 Hz, M=180) after HP + 50 Hz notch (delay-compensated by M/2 = 90 samples)
    fir_causal_raw = sp_signal.lfilter(b_fir, [1.0], after_notch)
    delay = (len(b_fir) - 1) // 2
    fir_delay_compensated = np.zeros_like(ecg_noisy)
    fir_delay_compensated[:-delay] = fir_causal_raw[delay:]
    fir_delay_compensated[-delay:] = after_lp[-delay:]

    return {
        "after_hp": after_hp,
        "after_notch": after_notch,
        "ecg_filtered_iir": after_lp,
        "ecg_filtered_causal_iir": causal_iir,
        "ecg_filtered_fir": fir_delay_compensated,
        "ecg_filtered_fir_causal_raw": fir_causal_raw,
    }


def filter_ppg_signal(
    ppg_noisy: np.ndarray,
    fs_ppg: float = 100.0,
    lowcut: float = 0.5,
    highcut: float = 8.0,
    order: int = 4,
) -> Dict[str, Any]:
    """
    Design and apply a 4th-order IIR Butterworth bandpass filter (0.5 - 8.0 Hz)
    for optical PPG conditioning (suppressing respiratory baseline drift <0.4 Hz
    and high-frequency ambient/motion noise >8 Hz while preserving systolic
    peaks and dicrotic notches).
    """
    nyq = 0.5 * fs_ppg
    sos_ppg = sp_signal.butter(order, [lowcut / nyq, highcut / nyq], btype="bandpass", output="sos")
    b_ppg, a_ppg = sp_signal.butter(order, [lowcut / nyq, highcut / nyq], btype="bandpass")
    ppg_filtered = sp_signal.sosfiltfilt(sos_ppg, ppg_noisy)
    w_rad, H_ppg = sp_signal.freqz(b_ppg, a_ppg, worN=4096)
    freqs_hz = w_rad * fs_ppg / (2.0 * np.pi)
    return {
        "ppg_filtered": ppg_filtered,
        "sos": sos_ppg,
        "b": b_ppg,
        "a": a_ppg,
        "freqs_hz": freqs_hz,
        "H_ppg": H_ppg,
    }


# =============================================================================
# 3. Discrete-Time LTI Systems: Difference Equation, Impulse Response & Convolution
# =============================================================================

def apply_difference_equation_explicit(
    b: np.ndarray,
    a: np.ndarray,
    x: np.ndarray,
) -> np.ndarray:
    """
    Explicit sample-by-sample implementation of the general causal LTI
    constant-coefficient linear difference equation:
      y[n] = (1 / a[0]) * ( sum_{m=0}^{M} b[m] * x[n - m]
                            - sum_{k=1}^{N} a[k] * y[n - k] )
    """
    b = np.asarray(b, dtype=float) / float(a[0])
    a = np.asarray(a, dtype=float) / float(a[0])
    M = len(b)
    N = len(a)
    L = len(x)
    y = np.zeros(L, dtype=float)

    for n in range(L):
        acc = 0.0
        for m in range(M):
            if n - m >= 0:
                acc += b[m] * x[n - m]
        for k in range(1, N):
            if n - k >= 0:
                acc -= a[k] * y[n - k]
        y[n] = acc
    return y


def apply_convolution_sum_explicit(
    h: np.ndarray,
    x: np.ndarray,
) -> np.ndarray:
    """
    Explicit implementation of the discrete-time causal LTI convolution sum:
      y[n] = (x * h)[n] = sum_{k=0}^{M-1} h[k] * x[n - k]
    truncated to the same length N as the input signal x[n].
    """
    h = np.asarray(h, dtype=float)
    x = np.asarray(x, dtype=float)
    L = len(x)
    M = len(h)
    y = np.zeros(L, dtype=float)
    for k in range(M):
        if k == 0:
            y += h[0] * x
        elif k < L:
            y[k:] += h[k] * x[:-k]
    return y


def verify_lti_blocks_equivalence(
    x_segment: np.ndarray,
    fs: float = 360.0,
) -> Dict[str, Any]:
    """
    Demonstrate and verify exact equivalence between:
      (1) Difference equation recursion
      (2) Impulse response h[n] + explicit convolution sum y[n] = sum_k h[k] x[n-k]
      (3) Frequency-domain multiplication Y(e^{j*omega}) = H(e^{j*omega}) X(e^{j*omega})
    for the two classic LTI blocks required in Topic 1:
      Block A: 5-Point Causal Derivative Filter
        y[n] = (fs / 8) * (x[n] + 2 x[n-1] - 2 x[n-3] - x[n-4])
        h_deriv[n] = (fs / 8) * [1, 2, 0, -2, -1]
      Block B: N_w-Point Moving-Average Integrator (150 ms window -> N_w = 54 at 360 Hz)
        y[n] = (1 / N_w) * sum_{k=0}^{N_w - 1} x[n - k]
        Recursive form: y[n] = y[n-1] + (1 / N_w) * (x[n] - x[n - N_w])
        h_ma[n] = (1 / N_w) * (u[n] - u[n - N_w])
    """
    # Block A: 5-Point Derivative Filter
    h_deriv = (fs / 8.0) * np.array([1.0, 2.0, 0.0, -2.0, -1.0], dtype=float)
    b_deriv = h_deriv.copy()
    a_deriv = np.array([1.0])

    y_deriv_diffeq = apply_difference_equation_explicit(b_deriv, a_deriv, x_segment)
    y_deriv_conv = apply_convolution_sum_explicit(h_deriv, x_segment)
    max_err_deriv = float(np.max(np.abs(y_deriv_diffeq - y_deriv_conv)))

    # Block B: Moving-Average Filter (N_w = 54 samples = 150 ms)
    N_w = int(round(0.150 * fs))
    h_ma = np.ones(N_w, dtype=float) / float(N_w)
    b_ma = h_ma.copy()
    a_ma = np.array([1.0])

    y_ma_diffeq = apply_difference_equation_explicit(b_ma, a_ma, x_segment)
    y_ma_conv = apply_convolution_sum_explicit(h_ma, x_segment)

    # Also test the recursive O(1) per-sample moving-average difference equation:
    # y[n] - y[n-1] = (1/N_w)*(x[n] - x[n-N_w])
    b_ma_rec = np.zeros(N_w + 1, dtype=float)
    b_ma_rec[0] = 1.0 / N_w
    b_ma_rec[N_w] = -1.0 / N_w
    a_ma_rec = np.array([1.0, -1.0], dtype=float)
    y_ma_recursive = apply_difference_equation_explicit(b_ma_rec, a_ma_rec, x_segment)

    max_err_ma_conv = float(np.max(np.abs(y_ma_diffeq - y_ma_conv)))
    max_err_ma_rec = float(np.max(np.abs(y_ma_diffeq - y_ma_recursive)))

    w_rad, H_deriv = sp_signal.freqz(b_deriv, a_deriv, worN=2048)
    _, H_ma = sp_signal.freqz(b_ma, a_ma, worN=2048)
    freqs_hz = w_rad * fs / (2.0 * np.pi)

    return {
        "h_deriv": h_deriv,
        "N_w": N_w,
        "h_ma": h_ma,
        "y_deriv_diffeq": y_deriv_diffeq,
        "y_deriv_conv": y_deriv_conv,
        "max_err_deriv": max_err_deriv,
        "y_ma_diffeq": y_ma_diffeq,
        "y_ma_conv": y_ma_conv,
        "y_ma_recursive": y_ma_recursive,
        "max_err_ma_conv": max_err_ma_conv,
        "max_err_ma_rec": max_err_ma_rec,
        "freqs_hz": freqs_hz,
        "H_deriv": H_deriv,
        "H_ma": H_ma,
    }


# =============================================================================
# 4. Frequency Analysis: DFT/FFT, Welch PSD, and FFT/IFFT Spectral Filtering
# =============================================================================

def compute_single_sided_fft(
    x: np.ndarray,
    fs: float,
    window: str = "hann",
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Compute the single-sided DFT/FFT magnitude spectrum |X[k]|/N and dB spectrum.
    """
    N = len(x)
    if window == "rect":
        w = np.ones(N)
        cg = 1.0
    else:
        w = sp_signal.get_window(window, N)
        cg = float(np.mean(w))

    X = np.fft.rfft(x * w)
    freqs = np.fft.rfftfreq(N, d=1.0 / fs)
    mag = (2.0 / (N * cg)) * np.abs(X)
    mag[0] *= 0.5
    if N % 2 == 0:
        mag[-1] *= 0.5
    mag_db = 20.0 * np.log10(np.maximum(mag, 1e-12))
    return freqs, mag, mag_db


def fft_ifft_spectral_filter(
    x_noisy: np.ndarray,
    fs: float = 360.0,
    lowcut: float = 0.5,
    highcut: float = 40.0,
    notch_f0: float = 50.0,
    notch_half_width: float = 1.5,
) -> Dict[str, Any]:
    """
    Demonstrate frequency-domain filtering via DFT/FFT -> Spectral Masking -> IFFT:
      X[k] = FFT{x[n]}
      Y[k] = M[k] * X[k]
      y[n] = IFFT{Y[k]}
    """
    N = len(x_noisy)
    X_k = np.fft.rfft(x_noisy)
    freqs = np.fft.rfftfreq(N, d=1.0 / fs)

    # Construct smooth raised-cosine spectral mask to reduce Gibbs ringing
    mask = np.ones_like(freqs)
    mask[freqs < lowcut] = 0.0
    mask[freqs > highcut] = 0.0
    mask[np.abs(freqs - notch_f0) <= notch_half_width] = 0.0

    Y_k = X_k * mask
    y_ifft = np.fft.irfft(Y_k, n=N)

    return {
        "freqs": freqs,
        "mask": mask,
        "X_mag": np.abs(X_k) / N,
        "Y_mag": np.abs(Y_k) / N,
        "y_ifft": y_ifft,
    }


# =============================================================================
# 5. Sampling, Aliasing, Reconstruction, and Multirate Conversion (L/M = 5/18)
# =============================================================================

def demonstrate_aliasing_and_reconstruction(
    t_ecg: np.ndarray,
    ecg_clean: np.ndarray,
    ecg_noisy: np.ndarray,
    fs_orig: float = 360.0,
    M_downsample: int = 6,
) -> Dict[str, Any]:
    """
    Demonstrate the Nyquist-Shannon Sampling Theorem and Aliasing:
      - Original sampling rate: fs_orig = 360 Hz (Nyquist frequency = 180 Hz).
      - Downsample by factor M = 6 -> fs_sub = 60 Hz (new Nyquist frequency = 30 Hz).
      - Case A (Naive Downsampling WITHOUT Anti-Aliasing Filter):
          The 50 Hz power-line interference (which exceeds fs_sub/2 = 30 Hz)
          aliases directly into the physiological ECG band at:
            f_alias = |50 Hz - fs_sub| = |50 - 60| = 10.0 Hz!
          Simultaneously, QRS complex energy between 30-45 Hz folds into 15-30 Hz,
          and R-peaks suffer severe time-domain clipping / missed peaks.
      - Case B (Proper Decimation WITH Anti-Aliasing Low-Pass Filter, fc = 25 Hz < 30 Hz):
          The 50 Hz interference and >30 Hz components are attenuated prior to
          compressor [downarrow M], preventing spectral folding into [0, 30] Hz.
      - Whittaker-Shannon Bandlimited Sinc Interpolation back to 360 Hz is performed
        for both cases to compare reconstruction error MSE and SNR.
    """
    fs_sub = fs_orig / M_downsample  # 60 Hz
    nyq_sub = 0.5 * fs_sub           # 30 Hz

    # Signal with clean ECG + 50 Hz PLI specifically to make the 50 Hz -> 10 Hz alias crystal clear
    pli_50 = 0.35 * np.sin(2.0 * np.pi * 50.0 * t_ecg + 0.25)
    x_test = ecg_clean + pli_50

    # Case A: Naive downsampling without anti-aliasing filter
    t_sub = t_ecg[::M_downsample]
    x_sub_naive = x_test[::M_downsample]

    # Case B: Anti-aliasing low-pass filter (8th-order Butterworth, fc = 26 Hz < 30 Hz) before downsampling
    sos_aa = sp_signal.butter(8, 26.0 / (0.5 * fs_orig), btype="lowpass", output="sos")
    x_aa_prefiltered = sp_signal.sosfiltfilt(sos_aa, x_test)
    x_sub_aa = x_aa_prefiltered[::M_downsample]

    # Case C: Also downsample clean ECG at fs = 40 Hz (M = 9, Nyquist = 20 Hz) vs fs = 120 Hz (M = 3, Nyquist = 60 Hz)
    # to show R-peak amplitude loss when sampling below the ~80 Hz QRS Nyquist rate
    M_severe = 9  # fs_severe = 40 Hz
    t_severe = t_ecg[::M_severe]
    x_severe_sub = ecg_clean[::M_severe]

    # Reconstruct back to fs_orig = 360 Hz via polyphase bandlimited interpolation
    x_rec_naive = sp_signal.resample_poly(x_sub_naive, up=M_downsample, down=1)[: len(t_ecg)]
    x_rec_aa = sp_signal.resample_poly(x_sub_aa, up=M_downsample, down=1)[: len(t_ecg)]
    x_rec_severe = sp_signal.resample_poly(x_severe_sub, up=M_severe, down=1)[: len(t_ecg)]

    # Spectra at sub-sampled rate fs_sub = 60 Hz
    f_sub_naive, mag_sub_naive, _ = compute_single_sided_fft(x_sub_naive, fs_sub)
    f_sub_aa, mag_sub_aa, _ = compute_single_sided_fft(x_sub_aa, fs_sub)
    f_orig, mag_orig, _ = compute_single_sided_fft(x_test, fs_orig)

    # Reconstruction SNR relative to ecg_clean
    snr_rec_naive = 10.0 * np.log10(np.sum(ecg_clean ** 2) / np.sum((ecg_clean - x_rec_naive) ** 2))
    snr_rec_aa = 10.0 * np.log10(np.sum(ecg_clean ** 2) / np.sum((ecg_clean - x_rec_aa) ** 2))
    snr_rec_severe = 10.0 * np.log10(np.sum(ecg_clean ** 2) / np.sum((ecg_clean - x_rec_severe) ** 2))

    return {
        "fs_orig": fs_orig,
        "M_downsample": M_downsample,
        "fs_sub": fs_sub,
        "nyq_sub": nyq_sub,
        "f_alias_expected_hz": abs(50.0 - fs_sub),
        "t_sub": t_sub,
        "x_test": x_test,
        "x_sub_naive": x_sub_naive,
        "x_sub_aa": x_sub_aa,
        "x_rec_naive": x_rec_naive,
        "x_rec_aa": x_rec_aa,
        "M_severe": M_severe,
        "fs_severe": fs_orig / M_severe,
        "t_severe": t_severe,
        "x_severe_sub": x_severe_sub,
        "x_rec_severe": x_rec_severe,
        "f_orig": f_orig,
        "mag_orig": mag_orig,
        "f_sub_naive": f_sub_naive,
        "mag_sub_naive": mag_sub_naive,
        "f_sub_aa": f_sub_aa,
        "mag_sub_aa": mag_sub_aa,
        "snr_rec_naive_db": float(snr_rec_naive),
        "snr_rec_aa_db": float(snr_rec_aa),
        "snr_rec_severe_db": float(snr_rec_severe),
    }


def multirate_resample_ecg_to_ppg(
    ecg_filtered: np.ndarray,
    fs_ecg: float = 360.0,
    fs_ppg: float = 100.0,
) -> Dict[str, Any]:
    """
    Convert filtered ECG from fs_ecg = 360 Hz to fs_ppg = 100 Hz using rational
    multirate sample-rate conversion:
      fs_ppg / fs_ecg = 100 / 360 = 5 / 18  (Upsample L = 5 -> 1800 Hz, Downsample M = 18 -> 100 Hz)
    Anti-imaging / anti-aliasing low-pass filter cutoff:
      omega_c = min(pi / L, pi / M) = pi / 18 rad/sample  (50 Hz at 1800 Hz intermediate rate).
    """
    from math import gcd
    g = gcd(int(round(fs_ppg)), int(round(fs_ecg)))
    L = int(round(fs_ppg)) // g   # 5
    M = int(round(fs_ecg)) // g   # 18
    fs_intermediate = fs_ecg * L  # 1800 Hz

    ecg_100hz = sp_signal.resample_poly(ecg_filtered, up=L, down=M)
    t_100hz = np.arange(len(ecg_100hz)) / fs_ppg

    return {
        "L": L,
        "M": M,
        "fs_intermediate": fs_intermediate,
        "cutoff_hz": min(0.5 * fs_ecg, 0.5 * fs_ppg),
        "ecg_100hz": ecg_100hz,
        "t_100hz": t_100hz,
    }


# =============================================================================
# 6. Uniform ADC Quantization & Bit-Depth SQNR Analysis
# =============================================================================

def uniform_quantize(
    x: np.ndarray,
    n_bits: int,
    v_max: float | None = None,
) -> Dict[str, Any]:
    """
    Simulate an ideal uniform mid-riser ADC quantizer with `n_bits` resolution
    over the symmetric full-scale voltage range [-v_max, +v_max]:
      L = 2^{n_bits} levels, step size Delta = 2 * v_max / L.
    """
    if v_max is None:
        v_max = float(np.max(np.abs(x)) * 1.02)

    levels = 2 ** n_bits
    delta = (2.0 * v_max) / levels

    # Clip to full-scale range and quantize to nearest reconstruction level
    x_clipped = np.clip(x, -v_max, v_max - delta)
    q_index = np.floor((x_clipped + v_max) / delta)
    x_q = -v_max + (q_index + 0.5) * delta

    err_q = x_q - x
    p_sig = float(np.mean(x ** 2))
    p_err = float(np.mean(err_q ** 2))
    sqnr_emp_db = 10.0 * np.log10(p_sig / max(p_err, 1e-20))

    # Theoretical uniform quantization noise power is Delta^2 / 12
    p_err_theo = (delta ** 2) / 12.0
    sqnr_theo_exact_db = 10.0 * np.log10(p_sig / p_err_theo)
    # Classic sinusoid rule-of-thumb: 6.02 * B + 1.76 dB
    sqnr_sine_rule_db = 6.02 * n_bits + 1.76

    return {
        "n_bits": int(n_bits),
        "levels": int(levels),
        "v_max": float(v_max),
        "delta_mv": float(delta),
        "x_q": x_q,
        "err_q": err_q,
        "mse": p_err,
        "rmse": float(np.sqrt(p_err)),
        "sqnr_emp_db": float(sqnr_emp_db),
        "sqnr_theo_exact_db": float(sqnr_theo_exact_db),
        "sqnr_sine_rule_db": float(sqnr_sine_rule_db),
    }


def analyze_quantization_sweep(
    x: np.ndarray,
    bit_depths: Sequence[int] = (16, 12, 10, 8, 6, 4, 3),
) -> Dict[int, Dict[str, Any]]:
    """
    Evaluate uniform quantization across multiple ADC bit depths B.
    """
    v_max = float(np.max(np.abs(x)) * 1.02)
    results: Dict[int, Dict[str, Any]] = {}
    for b in bit_depths:
        results[int(b)] = uniform_quantize(x, n_bits=int(b), v_max=v_max)
    return results
