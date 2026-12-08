#!/usr/bin/env python3
"""
run_pipeline.py
---------------
Master execution script for Topic 1: Wearable Heart Monitoring (ECG/PPG Analysis and Filtering).
Executes the entire DSP simulation, saves CSV/NPZ datasets, computes all quantitative
metrics, exports `data/results_summary.json`, and generates all 12 publication figures.
"""

from __future__ import annotations
import os
os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib")
import json
import numpy as np
import pandas as pd

from src.signal_generation import synthesize_coupled_ecg_ppg
from src.dsp_filters import (
    design_ecg_filter_bank,
    filter_ecg_cascade,
    filter_ppg_signal,
    evaluate_pole_radius_stability,
    verify_lti_blocks_equivalence,
    fft_ifft_spectral_filter,
    demonstrate_aliasing_and_reconstruction,
    multirate_resample_ecg_to_ppg,
    analyze_quantization_sweep,
)
from src.pan_tompkins import (
    pan_tompkins_detector,
    detect_ppg_systolic_peaks,
    compute_signal_metrics,
    evaluate_beat_detection,
    compare_ecg_and_ppg_hr,
    run_snr_robustness_sweep,
)
from src.generate_all_figures import (
    plot_fig00_block_diagram,
    plot_fig01_overview,
    plot_fig02_sampling_aliasing,
    plot_fig03_quantization,
    plot_fig04_z_transform_stability,
    plot_fig05_lti_convolution,
    plot_fig06_filter_design,
    plot_fig07_stage_by_stage_spectra,
    plot_fig08_pan_tompkins,
    plot_fig09_ppg_and_ptt,
    plot_fig10_hr_comparison_bland_altman,
    plot_fig11_performance_evaluation,
)
from src.github_models_benchmark import run_github_benchmark_and_plot


def main() -> None:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(base_dir, "data")
    fig_dir = os.path.join(base_dir, "figures")
    os.makedirs(data_dir, exist_ok=True)
    os.makedirs(fig_dir, exist_ok=True)

    print("[1/7] Synthesizing 60-second coupled ECG (360 Hz) and optical PPG (100 Hz) dataset...")
    data = synthesize_coupled_ecg_ppg(duration_sec=60.0, fs_ecg=360.0, fs_ppg=100.0, seed=42)

    print("[2/7] Designing IIR Butterworth, 50 Hz Pole-Zero Notch, and Linear-Phase FIR filters...")
    filter_bank = design_ecg_filter_bank(
        fs=data["fs_ecg"],
        hp_cutoff=0.5,
        lp_cutoff=40.0,
        notch_f0=50.0,
        notch_r=0.96,
        iir_order=4,
        fir_numtaps=181,
    )
    cascade_res = filter_ecg_cascade(data["ecg_noisy"], filter_bank, zero_phase=True)
    ppg_filt_res = filter_ppg_signal(data["ppg_noisy"], fs_ppg=data["fs_ppg"], lowcut=0.5, highcut=8.0, order=4)
    fft_ifft_res = fft_ifft_spectral_filter(data["ecg_noisy"], fs=data["fs_ecg"])

    print("[3/7] Running Core DSP analyses (Sampling/Aliasing, Multirate, Quantization, LTI, Stability)...")
    alias_res = demonstrate_aliasing_and_reconstruction(
        data["t_ecg"], data["ecg_clean"], data["ecg_noisy"], fs_orig=data["fs_ecg"], M_downsample=6
    )
    multirate_res = multirate_resample_ecg_to_ppg(
        cascade_res["ecg_filtered_iir"], fs_ecg=data["fs_ecg"], fs_ppg=data["fs_ppg"]
    )
    quant_res = analyze_quantization_sweep(data["ecg_clean"], bit_depths=(16, 12, 10, 8, 6, 4, 3))
    quant_f1_scores = {}
    for b, qinfo in quant_res.items():
        pt_q = pan_tompkins_detector(qinfo["x_q"], fs=data["fs_ecg"])
        ev_q = evaluate_beat_detection(data["r_times_gt"], pt_q["r_times"])
        quant_f1_scores[int(b)] = ev_q["f1_pct"]

    stability_res = evaluate_pole_radius_stability(f0=50.0, fs=data["fs_ecg"], radii=(0.85, 0.96, 1.00, 1.02))

    # LTI equivalence check on a 3-second QRS segment (t = 10..13 s)
    seg_mask = (data["t_ecg"] >= 10.0) & (data["t_ecg"] <= 13.0)
    t_seg = data["t_ecg"][seg_mask]
    x_seg = cascade_res["ecg_filtered_iir"][seg_mask]
    lti_res = verify_lti_blocks_equivalence(x_seg, fs=data["fs_ecg"])

    print("[4/7] Running Pan-Tompkins QRS detector, PPG systolic peak detector, and HR/PTT comparison...")
    pt_raw = pan_tompkins_detector(data["ecg_noisy"], fs=data["fs_ecg"], apply_qrs_bandpass=False)
    pt_iir = pan_tompkins_detector(cascade_res["ecg_filtered_iir"], fs=data["fs_ecg"], apply_qrs_bandpass=True)
    pt_fir = pan_tompkins_detector(cascade_res["ecg_filtered_fir"], fs=data["fs_ecg"], apply_qrs_bandpass=True)

    ppg_det_raw = detect_ppg_systolic_peaks(data["ppg_noisy"], fs_ppg=data["fs_ppg"])
    ppg_det_flt = detect_ppg_systolic_peaks(ppg_filt_res["ppg_filtered"], fs_ppg=data["fs_ppg"])

    eval_ecg_raw = evaluate_beat_detection(data["r_times_gt"], pt_raw["r_times"])
    eval_ecg_iir = evaluate_beat_detection(data["r_times_gt"], pt_iir["r_times"])
    eval_ecg_fir = evaluate_beat_detection(data["r_times_gt"], pt_fir["r_times"])
    eval_ppg_raw = evaluate_beat_detection(data["ppg_times_gt"], ppg_det_raw["ppg_times"], tolerance_sec=0.09)
    eval_ppg_flt = evaluate_beat_detection(data["ppg_times_gt"], ppg_det_flt["ppg_times"], tolerance_sec=0.09)

    hr_comp = compare_ecg_and_ppg_hr(pt_iir["r_times"], ppg_det_flt["ppg_times"])

    print("[5/7] Computing stage-by-stage SNR/MSE/PRD metrics and Monte Carlo SNR sweep...")
    stage_metrics = {
        "raw": compute_signal_metrics(data["ecg_clean"], data["ecg_noisy"]),
        "after_hp": compute_signal_metrics(data["ecg_clean"], cascade_res["after_hp"]),
        "after_notch": compute_signal_metrics(data["ecg_clean"], cascade_res["after_notch"]),
        "final_iir": compute_signal_metrics(data["ecg_clean"], cascade_res["ecg_filtered_iir"]),
        "final_fir": compute_signal_metrics(data["ecg_clean"], cascade_res["ecg_filtered_fir"]),
        "causal_iir": compute_signal_metrics(data["ecg_clean"], cascade_res["ecg_filtered_causal_iir"]),
        "fft_ifft": compute_signal_metrics(data["ecg_clean"], fft_ifft_res["y_ifft"]),
        "ppg_raw": compute_signal_metrics(data["ppg_clean"], data["ppg_noisy"]),
        "ppg_filtered": compute_signal_metrics(data["ppg_clean"], ppg_filt_res["ppg_filtered"]),
    }

    snr_sweep = run_snr_robustness_sweep(
        data["ecg_clean"],
        data["ecg_total_noise"],
        data["r_times_gt"],
        filter_bank,
        fs=data["fs_ecg"],
    )

    print("[6/7] Exporting CSV/NPZ datasets and JSON results summary...")
    df_ecg = pd.DataFrame({
        "time_s": data["t_ecg"],
        "ecg_clean_mv": data["ecg_clean"],
        "ecg_noisy_mv": data["ecg_noisy"],
        "ecg_after_hp_mv": cascade_res["after_hp"],
        "ecg_after_notch_mv": cascade_res["after_notch"],
        "ecg_filtered_iir_mv": cascade_res["ecg_filtered_iir"],
        "ecg_filtered_fir_mv": cascade_res["ecg_filtered_fir"],
        "hr_ground_truth_bpm": data["hr_inst_ecg"],
    })
    df_ecg.to_csv(os.path.join(data_dir, "ecg_signals_360hz.csv"), index=False)

    df_ppg = pd.DataFrame({
        "time_s": data["t_ppg"],
        "ppg_clean": data["ppg_clean"],
        "ppg_noisy": data["ppg_noisy"],
        "ppg_filtered": ppg_filt_res["ppg_filtered"],
        "ecg_resampled_100hz_mv": multirate_res["ecg_100hz"],
    })
    df_ppg.to_csv(os.path.join(data_dir, "ppg_signals_100hz.csv"), index=False)

    np.savez_compressed(
        os.path.join(data_dir, "wearable_ecg_ppg_dataset.npz"),
        t_ecg=data["t_ecg"],
        ecg_clean=data["ecg_clean"],
        ecg_noisy=data["ecg_noisy"],
        ecg_filtered_iir=cascade_res["ecg_filtered_iir"],
        ecg_filtered_fir=cascade_res["ecg_filtered_fir"],
        r_peaks_gt=data["r_peaks_gt"],
        r_peaks_det=pt_iir["r_peaks"],
        t_ppg=data["t_ppg"],
        ppg_clean=data["ppg_clean"],
        ppg_noisy=data["ppg_noisy"],
        ppg_filtered=ppg_filt_res["ppg_filtered"],
        ppg_peaks_gt=data["ppg_peaks_gt"],
        ppg_peaks_det=ppg_det_flt["ppg_peaks"],
    )

    notch_info = filter_bank["notch"]
    summary = {
        "sampling": {
            "fs_ecg_hz": data["fs_ecg"],
            "fs_ppg_hz": data["fs_ppg"],
            "duration_sec": data["duration_sec"],
            "n_samples_ecg": int(len(data["t_ecg"])),
            "n_samples_ppg": int(len(data["t_ppg"])),
            "aliasing_demo": {
                "M_downsample": alias_res["M_downsample"],
                "fs_sub_hz": alias_res["fs_sub"],
                "f_alias_expected_hz": alias_res["f_alias_expected_hz"],
                "snr_rec_naive_db": alias_res["snr_rec_naive_db"],
                "snr_rec_aa_db": alias_res["snr_rec_aa_db"],
                "snr_rec_severe_40hz_db": alias_res["snr_rec_severe_db"],
            },
            "multirate": {
                "L": multirate_res["L"],
                "M": multirate_res["M"],
                "fs_intermediate_hz": multirate_res["fs_intermediate"],
            },
        },
        "quantization": {
            str(b): {
                "levels": quant_res[b]["levels"],
                "delta_mv": quant_res[b]["delta_mv"],
                "rmse_mv": quant_res[b]["rmse"],
                "sqnr_emp_db": quant_res[b]["sqnr_emp_db"],
                "sqnr_theo_exact_db": quant_res[b]["sqnr_theo_exact_db"],
                "sqnr_sine_rule_db": quant_res[b]["sqnr_sine_rule_db"],
                "beat_f1_pct": quant_f1_scores[b],
            }
            for b in sorted(quant_res.keys())
        },
        "z_transform_notch": {
            "f0_hz": notch_info["f0"],
            "fs_hz": notch_info["fs"],
            "r": notch_info["r"],
            "omega_0_rad": notch_info["omega_0_rad"],
            "omega_0_deg": notch_info["omega_0_deg"],
            "G0": notch_info["G0"],
            "b": [float(x) for x in notch_info["b"]],
            "a": [float(x) for x in notch_info["a"]],
            "bw_3db_hz": notch_info["bw_3db_hz"],
            "q_factor": notch_info["q_factor"],
            "is_bibo_stable": notch_info["is_bibo_stable"],
        },
        "lti_verification": {
            "max_err_deriv_diffeq_vs_conv": lti_res["max_err_deriv"],
            "max_err_ma_diffeq_vs_conv": lti_res["max_err_ma_conv"],
            "max_err_ma_diffeq_vs_recursive": lti_res["max_err_ma_rec"],
            "N_w_samples": lti_res["N_w"],
        },
        "stage_metrics": stage_metrics,
        "snr_improvements_db": {
            "ecg_iir_delta_snr_db": stage_metrics["final_iir"]["snr_db"] - stage_metrics["raw"]["snr_db"],
            "ecg_fir_delta_snr_db": stage_metrics["final_fir"]["snr_db"] - stage_metrics["raw"]["snr_db"],
            "ecg_fft_delta_snr_db": stage_metrics["fft_ifft"]["snr_db"] - stage_metrics["raw"]["snr_db"],
            "ppg_delta_snr_db": stage_metrics["ppg_filtered"]["snr_db"] - stage_metrics["ppg_raw"]["snr_db"],
        },
        "beat_detection": {
            "ecg_raw": eval_ecg_raw,
            "ecg_filtered_iir": eval_ecg_iir,
            "ecg_filtered_fir": eval_ecg_fir,
            "ppg_raw": eval_ppg_raw,
            "ppg_filtered": eval_ppg_flt,
        },
        "ecg_vs_ppg_comparison": {
            "bias_bpm": hr_comp["bias_bpm"],
            "sd_bpm": hr_comp["sd_bpm"],
            "loa_low_bpm": hr_comp["loa_low_bpm"],
            "loa_high_bpm": hr_comp["loa_high_bpm"],
            "mae_bpm": hr_comp["mae_bpm"],
            "rmse_bpm": hr_comp["rmse_bpm"],
            "corr_r": hr_comp["corr_r"],
            "ptt_mean_ms": hr_comp["ptt_mean_ms"],
            "ptt_std_ms": hr_comp["ptt_std_ms"],
        },
        "snr_sweep": snr_sweep,
    }

    print("[7/8] Generating all 12 publication-grade figures (300 DPI) + Fig 12 Open-Source GitHub Benchmark...")
    gh_bench = run_github_benchmark_and_plot(base_dir)
    summary["github_open_source_benchmark"] = gh_bench

    with open(os.path.join(data_dir, "results_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    f00 = plot_fig00_block_diagram(fig_dir)
    f01 = plot_fig01_overview(data, fig_dir)
    f02 = plot_fig02_sampling_aliasing(data, alias_res, multirate_res, cascade_res["ecg_filtered_iir"], fig_dir)
    f03 = plot_fig03_quantization(data, quant_res, quant_f1_scores, fig_dir)
    f04 = plot_fig04_z_transform_stability(filter_bank, stability_res, fig_dir)
    f05 = plot_fig05_lti_convolution(lti_res, t_seg, fig_dir)
    f06 = plot_fig06_filter_design(data, filter_bank, cascade_res, fig_dir)
    f07 = plot_fig07_stage_by_stage_spectra(data, cascade_res, fft_ifft_res, stage_metrics, fig_dir)
    f08 = plot_fig08_pan_tompkins(data, cascade_res["ecg_filtered_iir"], pt_iir, fig_dir)
    f09 = plot_fig09_ppg_and_ptt(data, cascade_res["ecg_filtered_iir"], ppg_filt_res, ppg_det_flt, hr_comp, fig_dir)
    f10 = plot_fig10_hr_comparison_bland_altman(data, pt_iir, ppg_det_flt, hr_comp, fig_dir)
    f11 = plot_fig11_performance_evaluation(stage_metrics, snr_sweep, fig_dir)

    print("\n=== PIPELINE COMPLETED SUCCESSFULLY ===")
    print(f"Raw ECG SNR:          {stage_metrics['raw']['snr_db']:+.2f} dB")
    print(f"After 0.5 Hz HPF SNR: {stage_metrics['after_hp']['snr_db']:+.2f} dB")
    print(f"After 50 Hz Notch:    {stage_metrics['after_notch']['snr_db']:+.2f} dB")
    print(f"Final IIR ECG SNR:    {stage_metrics['final_iir']['snr_db']:+.2f} dB (Delta SNR = +{summary['snr_improvements_db']['ecg_iir_delta_snr_db']:.2f} dB)")
    print(f"Final FIR ECG SNR:    {stage_metrics['final_fir']['snr_db']:+.2f} dB (Delta SNR = +{summary['snr_improvements_db']['ecg_fir_delta_snr_db']:.2f} dB)")
    print(f"Raw PPG SNR:          {stage_metrics['ppg_raw']['snr_db']:+.2f} dB -> Filtered PPG SNR: {stage_metrics['ppg_filtered']['snr_db']:+.2f} dB")
    print(f"ECG Pan-Tompkins F1:  Raw = {eval_ecg_raw['f1_pct']:.2f}% -> Filtered = {eval_ecg_iir['f1_pct']:.2f}% ({eval_ecg_iir['TP']}/{eval_ecg_iir['total_gt_beats']} beats)")
    print(f"PPG Systolic Peak F1: Raw = {eval_ppg_raw['f1_pct']:.2f}% -> Filtered = {eval_ppg_flt['f1_pct']:.2f}% ({eval_ppg_flt['TP']}/{eval_ppg_flt['total_gt_beats']} beats)")
    print(f"ECG vs PPG HR MAE:    {hr_comp['mae_bpm']:.3f} BPM (r = {hr_comp['corr_r']:.4f}, PTT = {hr_comp['ptt_mean_ms']:.1f} +/- {hr_comp['ptt_std_ms']:.1f} ms)")


if __name__ == "__main__":
    main()
