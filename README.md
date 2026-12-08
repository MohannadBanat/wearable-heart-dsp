# Wearable Heart Monitoring: Multi-Modal ECG & PPG Digital Signal Processing Pipeline

**Al-Ahliyya Amman University — Faculty of Engineering**  
**Department of Electrical, Electronics, and Communications Engineering**  
**Course:** Digital Signal Processing (DSP) — End-Term Project (2026–2027)  
**Selected Topic:** Topic 1 — Wearable Heart Monitoring: ECG/PPG Analysis and Filtering

### ▶ [Live interactive demo](https://mohannadbanat.github.io/wearable-heart-dsp/) · [Technical report (PDF)](report/DSP_EndTerm_Technical_Report_Topic1_Wearable_Heart_Monitoring.pdf) · [Slides](presentation/DSP_EndTerm_Presentation_Topic1_Wearable_Heart_Monitoring.pptx)

Runs on any phone or computer — no install, no login.

---

## 1. Project Overview & Syllabus Alignment

This project implements a complete, end-to-end **Digital Signal Processing (DSP) system** for wearable dual-modal cardiac monitoring using **Lead-II Electrocardiography (ECG, $f_s = 360\text{ Hz}$)** and **Reflectance Photoplethysmography (PPG, $f_s = 100\text{ Hz}$)**. It covers every syllabus topic, Course Objective (1–3), ABET Student Outcome 1, and all six mandatory **Core DSP Requirements** specified in the project handout:

| Core DSP Requirement | Module & Implementation | Key Quantitative Verification |
| :--- | :--- | :--- |
| **1. Sampling, Aliasing, Multirate & Quantization** | [`src/dsp_filters.py`](src/dsp_filters.py) (`demonstrate_aliasing_and_multirate`, `quantize_signal`) | Nyquist justification ($360\text{ Hz}$ ECG, $100\text{ Hz}$ PPG); $M=6$ ($f_s'=60\text{ Hz}$) folds $50\text{ Hz}$ PLI into $10.0\text{ Hz}$ ($\text{SNR}=-2.11\text{ dB}$ vs. $+11.21\text{ dB}$ with $26\text{ Hz}$ anti-aliasing LPF); rational $L/M=5/18$ resampling; ADC quantization across $B \in \{16..3\}$ bits verifies $6.02\text{ dB/bit}$ law ($83.33\text{ dB} \to 4.66\text{ dB}$). |
| **2. Discrete-Time LTI Systems & Convolution** | [`src/dsp_filters.py`](src/dsp_filters.py) (`lti_derivative_filter`, `lti_moving_average_filter`, `explicit_convolution_sum`) | 5-point derivative ($y[n]=\frac{f_s}{8}(x[n]+2x[n-1]-2x[n-3]-x[n-4])$) and 54-point ($150\text{ ms}$) moving-window integrator verified via explicit convolution sum ($\max|y_{\text{diffeq}}-y_{\text{conv}}| = 0.00\times 10^0$) and $O(1)$ recursive accumulator ($1.80\times 10^{-16}$). |
| **3. Z-Transform & Pole-Zero BIBO Stability** | [`src/dsp_filters.py`](src/dsp_filters.py) (`design_pole_zero_notch`, `evaluate_pole_radius_stability`) | Exact unit-circle zeros $z_{1,2}=e^{\pm j 50^\circ}$ ($\omega_0 = 5\pi/18\text{ rad/sample}$) and interior poles $p_{1,2}=0.96e^{\pm j 50^\circ}$ ($G_0=0.960883$, $\Delta f_{-3\text{dB}}=4.58\text{ Hz}$, $Q=10.91$). BIBO stability verified across $r \in \{0.85, 0.96, 1.00, 1.02\}$. |
| **4. Frequency Analysis (DTFT, DFT/FFT & IFFT)** | [`src/dsp_filters.py`](src/dsp_filters.py) (`compute_fft_spectrum`, `fft_spectral_filter`) | Welch PSD and high-resolution FFT spectrum ($N=21,600$, $\Delta f = 0.0167\text{ Hz}$) before and after every filter stage; ideal FFT/IFFT frequency-domain zeroing achieves $+15.46\text{ dB}$ SNR ($r=0.9859$). |
| **5. Digital Filter Design (IIR vs. Linear-Phase FIR)** | [`src/dsp_filters.py`](src/dsp_filters.py) (`design_ecg_filter_bank`, `design_ppg_filter_bank`) | 4th-order Butterworth HPF ($0.5\text{ Hz}$) + 2nd-order Notch ($50\text{ Hz}$) + 4th-order Butterworth LPF ($40\text{ Hz}$) achieves $+17.07\text{ dB}$ SNR ($\Delta\text{SNR}=+23.05\text{ dB}$, $r=0.9901$, 24 MACs/sample) vs. Order-180 Linear-Phase Type-I FIR LPF ($+16.56\text{ dB}$ SNR, constant $\tau_g=90\text{ samples}=250\text{ ms}$, 181 MACs/sample). PPG $0.5\text{--}8.0\text{ Hz}$ Butterworth BPF achieves $+15.50\text{ dB}$ SNR ($\Delta\text{SNR}=+9.82\text{ dB}$). |
| **6. Performance Evaluation, Clinical Biomarkers & Open-Source GitHub Benchmark** | [`src/pan_tompkins.py`](src/pan_tompkins.py), [`src/github_models_benchmark.py`](src/github_models_benchmark.py) | ECG QRS $F_1$ improves from $84.57\%$ (raw) to $100.00\%$ ($78/78$ beats, MAE $0.36\text{ ms}$); PPG systolic $F_1$ reaches $100.00\%$ ($77/77$ beats, MAE $2.08\text{ ms}$). ECG HR vs. PPG PR: $\text{MAE}=0.464\text{ BPM}$, $r=0.9983$, Bland-Altman Bias $= +0.027\text{ BPM}$, Mean $\text{PTT} = 238.6 \pm 8.1\text{ ms}$. Outperforms open-source GitHub detectors (`berndporr/py-ecg-detectors` Causal PT, Hamilton, Christov & `HeartPy`), reducing R-peak jitter to $0.14\text{ ms}$ ($53\times$ lower than Hamilton). |

---

## 2. Repository Structure

```text
DSP_Project_Wearable_Heart_Monitoring/
├── README.md                                 # Project documentation & execution instructions
├── requirements.txt                          # Python package dependencies
├── run_pipeline.py                           # Master CLI runner (executes full pipeline + figures + benchmark)
├── build_notebook.py                         # Generates & executes the Jupyter Notebook in-process
├── build_report_and_slides.py                # Legacy builder for the first report/deck versions
├── docs_build/                               # Current report (APA 7 template) and 15-slide deck builders
├── index.html                                # Interactive HTML5/Canvas DSP simulator (the live demo site)
├── Group1_Wearable_Heart_Monitoring.zip      # Complete submission archive (Group#_TopicName.zip)
├── src/
│   ├── __init__.py
│   ├── signal_generation.py                  # Coupled McSharry 3-D ODE ECG & Windkessel PPG synthesizer
│   ├── dsp_filters.py                        # Z-transform notch, IIR/FIR design, LTI convolution, FFT, ADC
│   ├── pan_tompkins.py                       # 5-stage Pan-Tompkins QRS, PPG detector, Bland-Altman & PTT
│   ├── github_models_benchmark.py            # Head-to-head benchmark vs. py-ecg-detectors & HeartPy
│   ├── generate_all_figures.py               # Generates publication-quality 300-DPI figures
│   ├── generate_clean_figures.py             # Readable figure set used by the current report and slides
│   ├── generate_slide_visuals.py             # Legacy slide figures (figures/slides/)
│   ├── build_docx_academic.py                # Legacy Word report builder
│   └── build_pptx_defense.py                 # Legacy deck builder
├── notebooks/
│   └── Wearable_Heart_Monitoring_DSP_Analysis.ipynb  # Fully executed Jupyter Notebook with outputs
├── data/
│   ├── ecg_signals_360hz.csv                 # 60-second ECG signals (clean, noisy, stage-by-stage filtered)
│   ├── ppg_signals_100hz.csv                 # 60-second PPG signals (clean, noisy, filtered)
│   ├── wearable_ecg_ppg_dataset.npz          # Full NumPy binary archive including R-peaks and PTT
│   ├── github_models_benchmark.json          # Quantitative comparison against open-source GitHub models
│   └── results_summary.json                  # Complete JSON report of all mathematical & clinical metrics
├── figures/
│   ├── fig00_system_block_diagram.png        # End-to-end dual-modal DSP system architecture
│   ├── fig01_system_overview_and_signals.png
│   ├── fig02_sampling_aliasing_and_multirate.png
│   ├── fig03_quantization_bit_depth_analysis.png
│   ├── fig04_z_transform_pole_zero_and_stability.png
│   ├── fig05_lti_systems_diffeq_impulse_convolution.png
│   ├── fig06_digital_filter_design_fir_vs_iir.png
│   ├── fig07_ecg_stage_by_stage_time_and_fft.png
│   ├── fig08_pan_tompkins_qrs_pipeline.png
│   ├── fig09_ppg_conditioning_and_ecg_ppg_coupling.png
│   ├── fig10_heart_rate_comparison_and_bland_altman.png
│   ├── fig11_performance_evaluation_snr_sweep.png
│   ├── fig12_github_open_source_models_benchmark.png
│   ├── aau_logo.png                          # University logo used on the report and slides
│   └── slides/                               # Slide-specific figures (slide08–slide16)
├── report/
│   ├── DSP_EndTerm_Technical_Report_Topic1_Wearable_Heart_Monitoring.pdf   # 18-page technical report (APA 7, course template)
│   └── DSP_EndTerm_Technical_Report_Topic1_Wearable_Heart_Monitoring.docx  # Editable Word Technical Report
└── presentation/
    └── DSP_EndTerm_Presentation_Topic1_Wearable_Heart_Monitoring.pptx      # 15-slide, 15-minute defence deck
```

---

## 3. How to Run the Project

### Step 1: Install Dependencies
Using a virtual environment (Python 3.10+):
```bash
pip install -r requirements.txt
```

### Step 2: Run the Complete DSP Simulation & Figure Generation Pipeline
```bash
python run_pipeline.py
```
This script:
1. Synthesizes the 60-second physiological ECG ($f_s = 360\text{ Hz}$) and PPG ($f_s = 100\text{ Hz}$) dataset across Rest ($0\text{--}20\text{ s}$), Exercise ($20\text{--}42\text{ s}$), and Recovery ($42\text{--}60\text{ s}$).
2. Designs and applies all IIR, FIR, Pole-Zero Notch, and FFT/IFFT filters.
3. Verifies LTI convolution vs. difference equation equivalence, aliasing/multirate decimation, and uniform ADC quantization.
4. Executes the 5-stage Pan-Tompkins QRS detector, PPG systolic peak detector, and Monte Carlo SNR sweep ($-10\text{ dB}$ to $+20\text{ dB}$).
5. Saves all datasets to `data/` and regenerates all 12 figures at 300 DPI in `figures/`.

### Step 3: Explore the Interactive Live Demo (For 15-Minute Presentation)
Open the **[live demo](https://mohannadbanat.github.io/wearable-heart-dsp/)** on any phone or computer, or open [`index.html`](index.html) locally in a desktop browser (Chrome, Safari, Edge, Firefox) — **zero server setup required**. (On iPhone, use the live link: iOS won't run JavaScript in a downloaded HTML file.) The page is fully self-contained (CSS inlined, no internet needed) and responsive. Live SNR/RMSE are computed on mean-removed (AC-coupled) signals, and pole radii $r \ge 1$ run the real causal recursion, so the unstable case genuinely diverges. It provides real-time interactive sliders to toggle:
- $0.5\text{ Hz}$ High-Pass Baseline Wander Filter ON/OFF
- $50\text{ Hz}$ Z-Transform Notch Filter ON/OFF & Pole Radius $r \in [0.80, 0.995]$
- $40\text{ Hz}$ Low-Pass Filter (IIR Butterworth vs. Linear-Phase FIR)
- Sub-Nyquist Downsampling Factor $M \in \{1, 2, 4, 6\}$ & Anti-Aliasing Pre-Filter
- Uniform ADC Quantization Bit Depth $B \in [3, 16]\text{ bits}$
- Live Pan-Tompkins QRS R-peak & PPG Systolic Peak overlay with real-time SNR, RMSE, PRD, and SQNR meters.
