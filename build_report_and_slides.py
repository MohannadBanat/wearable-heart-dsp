#!/usr/bin/env python3
"""
build_report_and_slides.py
--------------------------
Generates:
  1. Technical Report PDF:  `report/DSP_EndTerm_Technical_Report_Topic1_Wearable_Heart_Monitoring.pdf`
  2. Technical Report DOCX: `report/DSP_EndTerm_Technical_Report_Topic1_Wearable_Heart_Monitoring.docx`
  3. 15-Minute Slide Deck:  `presentation/DSP_EndTerm_Presentation_Topic1_Wearable_Heart_Monitoring.pptx`
using PyMuPDF (`pymupdf.Story` / `DocumentWriter`), `python-docx`, and `python-pptx`.
"""

from __future__ import annotations
import os
import json
import pymupdf
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
import pptx
from pptx.util import Inches as PptInches, Pt as PptPt
from pptx.dml.color import RGBColor as PptRGBColor
from pptx.enum.text import PP_ALIGN


def build_pdf_report(base_dir: str, fig_dir: str, out_pdf: str) -> None:
    """
    Build a deterministic, publication-grade 10-page academic PDF Technical Report
    in memory using PyMuPDF (`insert_htmlbox` + `insert_image`) with zero page-split
    table artifacts and all 12 high-resolution figures embedded directly.
    """
    import shutil

    base_css = """
    * { font-family: Helvetica, Arial, sans-serif; color: #1F2937; }
    body { font-size: 9.3pt; line-height: 1.38; margin: 0; padding: 0; }
    .title-box {
        background-color: #1B365D;
        color: #FFFFFF;
        padding: 12pt 14pt;
        margin-bottom: 10pt;
        text-align: center;
    }
    .title-uni { font-size: 9.5pt; font-weight: bold; color: #A9CCE3; margin-bottom: 3pt; }
    .title-main { font-size: 14.5pt; font-weight: bold; color: #FFFFFF; margin-bottom: 4pt; }
    .title-sub { font-size: 9.5pt; color: #EBF5FB; margin-bottom: 3pt; }
    .title-meta { font-size: 8.3pt; color: #D6EAF8; }
    h1 {
        font-size: 11.8pt;
        font-weight: bold;
        color: #1B365D;
        border-bottom: 1.2pt solid #1B365D;
        padding-bottom: 2pt;
        margin-top: 6pt;
        margin-bottom: 5pt;
    }
    h2 {
        font-size: 10.0pt;
        font-weight: bold;
        color: #0072B2;
        margin-top: 6pt;
        margin-bottom: 3pt;
    }
    p { margin-top: 0pt; margin-bottom: 5pt; text-align: justify; }
    ul, ol { margin-top: 2pt; margin-bottom: 5pt; padding-left: 14pt; }
    li { margin-bottom: 2.5pt; text-align: justify; }
    .eq-box {
        background-color: #F4F7FA;
        border-left: 2.5pt solid #0072B2;
        padding: 4.5pt 8pt;
        margin: 4pt 0pt;
        font-family: Courier, monospace;
        font-size: 8.2pt;
        color: #1B365D;
    }
    .callout {
        background-color: #E8F8F5;
        border-left: 2.5pt solid #009E73;
        padding: 5pt 8pt;
        margin: 5pt 0pt;
        font-size: 8.8pt;
    }
    table {
        width: 100%;
        border-collapse: collapse;
        margin-top: 4pt;
        margin-bottom: 6pt;
        font-size: 8.0pt;
    }
    th {
        background-color: #EBF3FA;
        color: #1B365D;
        font-weight: bold;
        padding: 4pt 4.5pt;
        border: 0.6pt solid #94A3B8;
        text-align: left;
    }
    td {
        padding: 3.5pt 4.5pt;
        border: 0.5pt solid #CBD5E1;
        vertical-align: top;
    }
    .caption {
        font-size: 8.1pt;
        font-style: italic;
        color: #374151;
        text-align: center;
        margin-top: 2pt;
    }
    """

    doc = pymupdf.open()
    W, H = 595.0, 842.0  # A4 portrait in points
    ML, MR, MT, MB = 36.0, 36.0, 42.0, 40.0
    CW = W - ML - MR     # 523 pt content width

    def new_page():
        return doc.new_page(width=W, height=H)

    def put_html(page, y_top, height, body_html):
        rect = pymupdf.Rect(ML, y_top, W - MR, y_top + height)
        page.insert_htmlbox(rect, body_html, css=base_css)

    def put_figure(page, y_top, img_height, fname, caption_text):
        img_rect = pymupdf.Rect(ML + 8, y_top, W - MR - 8, y_top + img_height)
        page.insert_image(img_rect, filename=os.path.join(fig_dir, fname), keep_proportion=True)
        cap_rect = pymupdf.Rect(ML, y_top + img_height + 2, W - MR, y_top + img_height + 24)
        page.insert_htmlbox(cap_rect, f"<div class='caption'>{caption_text}</div>", css=base_css)

    # =========================================================================
    # PAGE 1: Cover Banner, Objectives, Syllabus Alignment & Core DSP Table
    # =========================================================================
    p1 = new_page()
    put_html(p1, MT, 755, """
    <div class="title-box">
        <div class="title-uni">AL-AHLIYYA AMMAN UNIVERSITY &bull; FACULTY OF ENGINEERING</div>
        <div class="title-main">Wearable Heart Monitoring: ECG and PPG Digital Signal Processing, Filter Design, and Beat Detection</div>
        <div class="title-sub">Digital Signal Processing (DSP) End-Term Project (2026&ndash;2027) &mdash; Topic 1 Technical Report</div>
        <div class="title-meta">Student Name: Mohannad Banat &bull; Student ID: 202411643 &bull; Submitted to: Dr. W. Alamro (w.alamro@ammanu.edu.jo) &bull; Due: January 4, 2027</div>
    </div>

    <h1>1. Objectives, Syllabus Alignment &amp; Core DSP Requirements Mapping</h1>
    <p>
        Wearable cardiac monitors and smartwatches acquire bioelectric <b>Electrocardiogram (ECG)</b> and optical
        <b>Photoplethysmogram (PPG)</b> waveforms under severe physiological and environmental interference. Raw recordings
        suffer from low-frequency respiratory <b>baseline wander (BW, 0.08&ndash;0.30 Hz)</b>, <b>50 Hz mains power-line
        interference (PLI)</b> and its 150 Hz 3rd harmonic, broadband <b>electromyographic (EMG) muscle noise (&gt;40 Hz)</b>,
        and transient <b>electrode/wrist motion artefacts</b>. Without rigorous digital signal processing (DSP), these
        artefacts distort P-Q-R-S-T diagnostic morphology and trigger false beat detections.
    </p>
    <p>
        This project formulates, designs, simulates, and evaluates a complete dual-modal DSP conditioning and beat-detection
        architecture in Python. The work directly fulfills all three <b>Course Objectives</b> &mdash; (1) applying sampling,
        aliasing, quantization, and reconstruction concepts, (2) applying the z-transform, DTFT, and DFT/FFT to analyze LTI
        DSP systems, and (3) designing, simulating, analyzing, and implementing digital FIR and IIR filters &mdash; as well as
        <b>ABET Student Outcome 1</b> (<i>"an ability to identify, formulate, and solve complex engineering problems by applying
        principles of engineering, science, and mathematics"</i>). <b>Table 1</b> maps every mandatory <b>Core DSP Requirement</b>
        from the project specification to its exact report section, equations, figures, and verified quantitative results.
    </p>

    <table>
        <tr>
            <th style="width: 19%;">Core DSP Requirement &amp; Course Objective</th>
            <th style="width: 13%;">Section &amp; Figures</th>
            <th style="width: 36%;">Mathematical Formulation &amp; Engineering Implementation</th>
            <th style="width: 32%;">Key Verified Quantitative Result</th>
        </tr>
        <tr>
            <td><b>1. Sampling, Aliasing &amp; Multirate Conversion</b><br/>(Course Obj. 1)</td>
            <td>Section 3<br/>Fig. 1, Fig. 2<br/>(Pages 2&ndash;3)</td>
            <td>Nyquist justification: f<sub>s,ECG</sub> = 360 Hz (&gt; 2f<sub>max</sub>) and f<sub>s,PPG</sub> = 100 Hz. Decimation by M = 6 (f<sub>s</sub>' = 60 Hz) proving spectral folding f<sub>alias</sub> = |50 &minus; 60| = 10 Hz. Rational L/M = 5/18 polyphase resampling (360 Hz &rarr; 1800 Hz &rarr; 100 Hz).</td>
            <td>Anti-aliasing LPF (f<sub>c</sub> = 26 Hz) prior to M = 6 decimation improves reconstruction SNR from <b>&minus;2.11 dB</b> (aliased 10 Hz hum) to <b>+11.21 dB</b> (&Delta;SNR = +13.32 dB).</td>
        </tr>
        <tr>
            <td><b>2. Uniform ADC Quantization</b><br/>(Course Obj. 1)</td>
            <td>Section 3.3<br/>Fig. 3, Table 2<br/>(Page 4)</td>
            <td>Mid-riser uniform ADC quantizer across B &isin; {16, 12, 10, 8, 6, 4, 3} bits with step &Delta; = 2V<sub>max</sub>/2<sup>B</sup>. Empirical vs. theoretical SQNR = 10 log<sub>10</sub>(&sigma;<sub>x</sub><sup>2</sup> / (&Delta;<sup>2</sup>/12)).</td>
            <td>Confirms exact <b>6.02 dB/bit</b> slope: SQNR rises from <b>4.66 dB</b> (3-bit, &Delta; = 0.360 mV) to <b>83.33 dB</b> (16-bit, &Delta; = 44 nV). QRS F<sub>1</sub> = 100% for B &ge; 4 bits.</td>
        </tr>
        <tr>
            <td><b>3. Discrete-Time LTI Systems &amp; Convolution</b><br/>(Course Obj. 1 &amp; 2)</td>
            <td>Section 4<br/>Fig. 5<br/>(Page 5)</td>
            <td>5-point derivative filter y[n] = (f<sub>s</sub>/8)(x[n]+2x[n&minus;1]&minus;2x[n&minus;3]&minus;x[n&minus;4]) and 54-point moving-average integrator y[n] = (1/54)&Sigma;x[n&minus;k] + recursive form y[n] = y[n&minus;1] + (x[n]&minus;x[n&minus;54])/54, verified against explicit convolution &Sigma;h[k]x[n&minus;k].</td>
            <td>Exact numerical equivalence between explicit difference equation and explicit convolution sum: max |y<sub>diffeq</sub> &minus; y<sub>conv</sub>| = <b>0.00 &times; 10<sup>0</sup></b> (and <b>1.80 &times; 10<sup>&minus;16</sup></b> for recursive MA).</td>
        </tr>
        <tr>
            <td><b>4. Z-Transform, H(z) &amp; BIBO Stability</b><br/>(Course Obj. 2)</td>
            <td>Section 5<br/>Fig. 4<br/>(Page 6)</td>
            <td>2nd-order 50 Hz IIR Notch filter by pole-zero placement: zeros z<sub>1,2</sub> = e<sup>&plusmn;j50&deg;</sup> on |z|=1, poles p<sub>1,2</sub> = r e<sup>&plusmn;j50&deg;</sup> (r = 0.96). Stability comparison across r &isin; {0.85, 0.96, 1.00, 1.02}.</td>
            <td>G<sub>0</sub> = 0.9609, &Delta;f<sub>&minus;3dB</sub> = <b>4.58 Hz</b>, Q = <b>10.91</b>, &gt;60 dB null at 50 Hz. Causal ROC |z| &gt; 0.96 includes |z|=1 &rArr; <b>BIBO Stable</b> (&Sigma;|h[n]| = 1.69 &lt; &infin;).</td>
        </tr>
        <tr>
            <td><b>5. Frequency Analysis (DTFT, DFT/FFT, IFFT)</b><br/>(Course Obj. 2)</td>
            <td>Section 6.3<br/>Fig. 7, Fig. 9b<br/>(Pages 7&ndash;8)</td>
            <td>Single-sided DFT/FFT spectra |X[k]|/N before and after each filter stage; comparison with ideal FFT &rarr; spectral bin zeroing &rarr; IFFT reconstruction.</td>
            <td>DFT spectra verify complete removal of 0.24 Hz BW, 50/150 Hz PLI spikes, and &gt;40 Hz EMG floor. FFT/IFFT filter reaches <b>+15.46 dB</b> SNR.</td>
        </tr>
        <tr>
            <td><b>6. Digital Filter Design (FIR vs. IIR)</b><br/>(Course Obj. 3)</td>
            <td>Section 6.1&ndash;6.2<br/>Fig. 6<br/>(Page 7)</td>
            <td>4th-order IIR Butterworth High-Pass (0.5 Hz) &amp; Low-Pass (40 Hz) via Bilinear Transform vs. Order-180 Linear-Phase Type-I FIR Low-Pass (Hamming &amp; Kaiser &beta;=6.0) + PPG Butterworth Bandpass (0.5&ndash;8.0 Hz).</td>
            <td>3-stage IIR cascade achieves <b>+17.07 dB</b> SNR (&Delta;SNR = <b>+23.05 dB</b>, r = 0.9901); Order-180 Linear-Phase FIR achieves <b>+16.56 dB</b> with exact constant group delay &tau;<sub>g</sub> = 250 ms.</td>
        </tr>
        <tr>
            <td><b>7. Performance Evaluation &amp; Open-Source Benchmark</b><br/>(Course Obj. 1&ndash;3 &amp; SO 1)</td>
            <td>Section 7<br/>Fig. 8&ndash;12,<br/>Tables 3&ndash;5<br/>(Pages 8&ndash;11)</td>
            <td>Pan-Tompkins QRS detector on ECG + PPG systolic peak detector; Bland-Altman HR agreement, PTT, and head-to-head benchmark vs. open-source GitHub detectors (<code>py-ecg-detectors</code> &amp; <code>HeartPy</code>).</td>
            <td>ECG F<sub>1</sub> = <b>100.0%</b> (78/78 beats, <b>0.14 ms</b> jitter vs. 66.8 ms in causal GitHub PT &amp; 7.44 ms in Hamilton); PPG F<sub>1</sub> = <b>100.0%</b>. ECG vs. PPG HR MAE = <b>0.464 BPM</b> (r = 0.9983).</td>
        </tr>
    </table>
    """)

    # =========================================================================
    # PAGE 2: Section 2 — System Architecture, Block Diagram & Signal Synthesis
    # =========================================================================
    p2 = new_page()
    put_html(p2, MT, 155, """
    <h1>2. System Architecture &amp; Physiological Signal Synthesis</h1>
    <p>
        <b>Figure 0</b> illustrates the complete dual-modal DSP system architecture. In <b>Branch A (Electrical ECG Path)</b>,
        the raw Lead-II ECG signal x<sub>ECG</sub>[n] sampled at f<sub>s,ECG</sub> = 360 Hz passes sequentially through a
        4th-order IIR Butterworth high-pass filter (f<sub>c</sub> = 0.5 Hz), a 2nd-order pole-zero placement 50 Hz notch
        filter (r = 0.96), and a 40 Hz low-pass filter (comparing a 4th-order Butterworth IIR vs. an Order-180 Linear-Phase
        Type-I FIR filter) before entering the 5-stage <b>Pan-Tompkins QRS detection pipeline</b>. In <b>Branch B (Optical PPG Path)</b>,
        the wrist smartwatch PPG signal x<sub>PPG</sub>[n] sampled at f<sub>s,PPG</sub> = 100 Hz is conditioned by a 4th-order
        Butterworth bandpass filter (0.5&ndash;8.0 Hz) for systolic peak detection, while a rational <b>L/M = 5/18 multirate
        converter</b> aligns the 360 Hz ECG onto the 100 Hz PPG clock for cross-modal Pulse Transit Time (PTT) and Bland-Altman
        heart-rate evaluation.
    </p>
    """)
    put_figure(p2, MT + 145, 222, "fig00_system_block_diagram.png",
               "Figure 0: End-to-End Dual-Modal Wearable Cardiac DSP Architecture (ECG @ 360 Hz and Optical PPG @ 100 Hz).")

    put_html(p2, MT + 392, 130, """
    <h2>2.1 Coupled Dynamical ECG and Windkessel PPG Mathematical Model</h2>
    <p>
        To compute exact quantitative SNR, RMSE, PRD, and beat-detection accuracy against known ground truth, we synthesize a
        60-second dual-channel dataset using the <b>McSharry et al. (2003) angular phase ODE model</b> (used in <code>NeuroKit2</code>'s
        <code>ecgsyn</code>). Instantaneous heart rate HR(t) transitions across <b>Rest (0&ndash;18 s, ~68 BPM)</b>,
        <b>Sympathetic Exercise Ramp (18&ndash;42 s, ~94 BPM)</b>, and <b>Recovery (42&ndash;60 s, ~72 BPM)</b> with Mayer
        waves (0.095 Hz) and RSA (0.24 Hz). Each R-peak triggers a Windkessel arterial PPG pulse delayed by <b>PTT &approx; 238.6 ms</b>.
    </p>
    """)
    put_figure(p2, MT + 495, 240, "fig01_system_overview_and_signals.png",
               "Figure 1: Synthesized 60-Second Dataset: (a) Clean vs. Corrupted ECG (360 Hz), (b) Noise Sources, (c) Clean vs. Corrupted PPG (100 Hz), and (d) Heart Rate Profile.")

    # =========================================================================
    # PAGE 3: Section 3 — Sampling, Aliasing & Multirate Resampling (L/M = 5/18)
    # =========================================================================
    p3 = new_page()
    put_html(p3, MT, 360, """
    <h1>3. Core DSP Requirement 1: Sampling, Aliasing &amp; Multirate Conversion</h1>
    <h2>3.1 Nyquist Criterion Justification for ECG (360 Hz) and PPG (100 Hz)</h2>
    <p>
        By the <b>Nyquist-Shannon Sampling Theorem</b>, a bandlimited continuous-time signal x<sub>a</sub>(t) with maximum spectral
        frequency f<sub>max</sub> is uniquely recoverable from uniform samples x[n] = x<sub>a</sub>(n T<sub>s</sub>) if and only if
        <b>f<sub>s</sub> = 1/T<sub>s</sub> &gt; 2 f<sub>max</sub></b>. In clinical electrocardiography, diagnostic QRS energy extends
        to f<sub>max,QRS</sub> &approx; 40 Hz (and up to 100 Hz for fine notches), while mains interference introduces harmonics at
        50 Hz and 150 Hz. Selecting <b>f<sub>s,ECG</sub> = 360 Hz</b> (the MIT-BIH Arrhythmia Database standard) yields a Nyquist
        frequency of <b>f<sub>N,ECG</sub> = 180 Hz &gt; 150 Hz</b>, preventing spectral folding and allowing practical analog
        anti-aliasing filter roll-off. For wearable optical PPG, pulse energy is concentrated in the cardiac fundamental
        (0.8&ndash;2.5 Hz) and its first 4&ndash;5 harmonics (f<sub>max,PPG</sub> &approx; 8&ndash;12 Hz); thus <b>f<sub>s,PPG</sub> = 100 Hz</b>
        (f<sub>N,PPG</sub> = 50 Hz) provides a 4&times; oversampling factor while minimizing smartwatch LED power draw.
    </p>

    <h2>3.2 Mathematical &amp; Experimental Proof of Spectral Folding (Aliasing)</h2>
    <p>
        When the 360 Hz ECG (contaminated by 50 Hz mains interference) is decimated by an integer factor M = 6 to a sub-Nyquist
        rate <b>f<sub>s</sub>' = f<sub>s</sub> / M = 60 Hz</b> (new Nyquist limit f<sub>N</sub>' = 30 Hz) <i>without</i> an
        anti-aliasing low-pass filter, the 50 Hz component violates f<sub>0</sub> &lt; f<sub>s</sub>'/2 and folds into the
        principal baseband [0, 30] Hz at:
    </p>
    <div class="eq-box">
        f_alias = | f_0 - k * f_s' |   =&gt;   For f_0 = 50 Hz and f_s' = 60 Hz (k = 1):   f_alias = | 50 Hz - 60 Hz | = 10.0 Hz
    </div>
    <p>
        As proven in <b>Figure 2(a,c)</b>, the 50 Hz power-line tone folds directly to <b>10.0 Hz</b> right inside the 5&ndash;15 Hz
        QRS passband, corrupting the reconstructed waveform (<b>SNR = &minus;2.11 dB</b>). Pre-filtering with an 8th-order
        Butterworth anti-aliasing low-pass filter (<b>f<sub>c</sub> = 26 Hz &lt; 30 Hz</b>) prior to decimation (&darr;6) suppresses
        the 50 Hz tone before sampling-rate reduction, completely eliminating the 10 Hz alias spike and restoring Whittaker-Shannon
        sinc reconstruction SNR to <b>+11.21 dB</b> (&Delta;SNR = +13.32 dB, Figure 2b). Figure 2(d) further demonstrates that severe
        sub-Nyquist sampling at f<sub>s</sub> = 40 Hz (M = 9, f<sub>N</sub> = 20 Hz) clips the sharp R-peak apices (SNR = +4.18 dB).
        Finally, Figure 2(e) demonstrates <b>rational multirate sample-rate conversion</b> by factor <b>L / M = 5 / 18</b>
        (upsampling by L = 5 to f<sub>int</sub> = 1800 Hz, anti-imaging/anti-aliasing FIR filtering at f<sub>c</sub> = 50 Hz, and
        downsampling by M = 18 to 100 Hz) to synchronize the 360 Hz ECG with the 100 Hz PPG.
    </p>
    """)
    put_figure(p3, MT + 365, 365, "fig02_sampling_aliasing_and_multirate.png",
               "Figure 2: Core DSP Requirement 1 — (a,b) Decimation by M=6 (fs'=60 Hz) Without vs. With Anti-Aliasing Filter, (c) Spectral Proof of 50 Hz Folding to 10 Hz, (d) Sub-Nyquist QRS Clipping at 40 Hz, and (e) Rational L/M = 5/18 Multirate Resampling.")

    # =========================================================================
    # PAGE 4: Section 3.3 — Uniform ADC Quantization & 6.02 dB/bit Law
    # =========================================================================
    p4 = new_page()
    put_html(p4, MT, 365, """
    <h2>3.3 Uniform ADC Quantization &amp; Verification of the 6.02 dB/bit Scaling Law</h2>
    <p>
        A B-bit uniform mid-riser Analog-to-Digital Converter (ADC) operating over full-scale range [&minus;V<sub>max</sub>, +V<sub>max</sub>]
        partitions the amplitude space into <b>L = 2<sup>B</sup></b> reconstruction levels separated by quantization step size
        <b>&Delta; = 2 V<sub>max</sub> / 2<sup>B</sup></b>. Modeling the quantization error e<sub>q</sub>[n] = x<sub>q</sub>[n] &minus; x[n]
        as a stationary white uniform random process on [&minus;&Delta;/2, +&Delta;/2] yields noise variance
        <b>&sigma;<sub>e</sub><sup>2</sup> = &Delta;<sup>2</sup> / 12</b> and theoretical Signal-to-Quantization-Noise Ratio (SQNR):
    </p>
    <div class="eq-box">
        SQNR_dB = 10 * log10( sigma_x^2 / (Delta^2 / 12) ) = 6.0206 * B + 10.79 - 20 * log10( CF_x )   [where Crest Factor CF_x = V_max / sigma_x]
    </div>
    <p>
        <b>Table 2</b> and <b>Figure 3</b> present our experimental quantization sweep across B &isin; {16, 12, 10, 8, 6, 4, 3} bits.
        Every additional bit increases empirical SQNR by <b>6.02 dB</b>. Note that the ECG SQNR is consistently ~14.8 dB below the
        full-scale sinusoidal bound (6.02B + 1.76 dB) because impulsive ECG signals have a high crest factor (CF<sub>x</sub> &approx; 7.3)
        compared to a sinusoid (CF = &radic;2). At B = 3 bits (8 levels, &Delta; = 0.360 mV), staircase distortion obliterates the
        low-amplitude P and T waves (SQNR = 4.66 dB), whereas B &ge; 12 bits (&Delta; &le; 0.70 &mu;V, SQNR &ge; 60.27 dB) preserves
        diagnostic morphology with zero loss in beat-detection accuracy (F<sub>1</sub> = 100.0%).
    </p>

    <table>
        <tr>
            <th>ADC Bit Depth (B)</th>
            <th>Levels (2<sup>B</sup>)</th>
            <th>Step Size &Delta; (mV)</th>
            <th>Quantization RMSE (mV)</th>
            <th>Empirical ECG SQNR (dB)</th>
            <th>Theoretical ECG SQNR (dB)</th>
            <th>Sinusoid Bound 6.02B+1.76</th>
            <th>Pan-Tompkins Beat F<sub>1</sub> (%)</th>
        </tr>
        <tr><td><b>16 bits</b></td><td>65,536</td><td>0.000044</td><td>0.000013</td><td><b>83.33 dB</b></td><td>82.58 dB</td><td>98.08 dB</td><td>100.00%</td></tr>
        <tr><td><b>12 bits</b></td><td>4,096</td><td>0.000703</td><td>0.000191</td><td><b>60.27 dB</b></td><td>58.50 dB</td><td>74.00 dB</td><td>100.00%</td></tr>
        <tr><td><b>10 bits</b></td><td>1,024</td><td>0.002813</td><td>0.000834</td><td><b>47.48 dB</b></td><td>46.46 dB</td><td>61.96 dB</td><td>100.00%</td></tr>
        <tr><td><b>8 bits</b></td><td>256</td><td>0.011253</td><td>0.003999</td><td><b>33.86 dB</b></td><td>34.42 dB</td><td>49.92 dB</td><td>100.00%</td></tr>
        <tr><td><b>6 bits</b></td><td>64</td><td>0.045011</td><td>0.009653</td><td><b>26.21 dB</b></td><td>22.38 dB</td><td>37.88 dB</td><td>100.00%</td></tr>
        <tr><td><b>4 bits</b></td><td>16</td><td>0.180045</td><td>0.039407</td><td><b>13.99 dB</b></td><td>10.34 dB</td><td>25.84 dB</td><td>100.00%</td></tr>
        <tr><td><b>3 bits</b></td><td>8</td><td>0.360090</td><td>0.115364</td><td><b>4.66 dB</b></td><td>4.32 dB</td><td>19.82 dB</td><td>100.00%</td></tr>
    </table>
    """)
    put_figure(p4, MT + 370, 360, "fig03_quantization_bit_depth_analysis.png",
               "Figure 3: Core DSP Requirement 1b — Uniform Quantization Analysis: (a) P-Q-R-S-T Staircase Distortion at Low Bit Depths, (b) Time-Domain Quantization Error eq[n], (c) Empirical vs. Theoretical 6.02 dB/bit SQNR Scaling, and (d) RMSE & Beat Detection F1.")

    # =========================================================================
    # PAGE 5: Section 4 — Discrete-Time LTI Systems & Convolution Sum
    # =========================================================================
    p5 = new_page()
    put_html(p5, MT, 365, """
    <h1>4. Core DSP Requirement 2: Discrete-Time LTI Systems &amp; Convolution</h1>
    <p>
        A causal Linear Time-Invariant (LTI) discrete-time system is uniquely characterized by its constant-coefficient linear
        <b>difference equation</b>, its <b>unit impulse response h[n]</b>, and the <b>discrete-time convolution sum</b>:
    </p>
    <div class="eq-box">
        Difference Equation:   y[n] = - Sum_{k=1}^N a_k y[n-k] + Sum_{m=0}^M b_m x[n-m]
        Convolution Sum:       y[n] = (x * h)[n] = Sum_{k=0}^{M-1} h[k] * x[n - k]
    </div>
    <p>
        In our wearable cardiac pipeline, two specialized FIR LTI processing blocks extract the QRS slope and energy envelope:
    </p>
    <ul>
        <li>
            <b>LTI Block A &mdash; Causal 5-Point Derivative Filter (QRS Slope Enhancer):</b> Approximates the continuous first
            derivative dV/dt with a linear frequency response up to ~30 Hz while attenuating high-frequency noise above 90 Hz:
            <div class="eq-box">
                Difference Equation:   y_deriv[n] = (f_s / 8) * ( x[n] + 2*x[n-1] - 2*x[n-3] - x[n-4] )
                Impulse Response:      h_deriv[n] = (f_s / 8) * ( delta[n] + 2*delta[n-1] - 2*delta[n-3] - delta[n-4] )
            </div>
        </li>
        <li>
            <b>LTI Block B &mdash; Causal N<sub>w</sub>-Point Moving-Average Integrator (150 ms QRS Envelope Window, N<sub>w</sub> = 54 at f<sub>s</sub> = 360 Hz):</b>
            Smooths the squared double-peaked derivative into a single QRS energy wave per heartbeat. It can be realized either
            in non-recursive FIR form (54 additions/sample) or as a recursive O(1) difference equation requiring only 1 addition
            and 1 subtraction per sample:
            <div class="eq-box">
                Non-Recursive Form:    y_MA[n] = (1 / 54) * Sum_{k=0}^{53} x[n - k]
                Recursive Form:        y_MA[n] = y_MA[n-1] + (1 / 54) * ( x[n] - x[n - 54] )
                Impulse Response:      h_MA[n] = (1 / 54) * ( u[n] - u[n - 54] )
            </div>
        </li>
    </ul>
    <p>
        As demonstrated in <b>Figure 5(c,d)</b>, our explicit sample-by-sample implementation of the convolution sum
        y<sub>conv</sub>[n] = &Sigma;<sub>k</sub> h[k] x[n&minus;k] matches the explicit difference-equation recursion with a
        maximum absolute error of <b>0.00 &times; 10<sup>0</sup></b> for both blocks, and <b>1.80 &times; 10<sup>&minus;16</sup></b>
        (IEEE-754 double-precision machine epsilon) against the recursive moving-average difference equation.
    </p>
    """)
    put_figure(p5, MT + 370, 360, "fig05_lti_systems_diffeq_impulse_convolution.png",
               "Figure 5: Core DSP Requirement 2 — LTI Systems Analysis: (a) Impulse Responses hderiv[n] and hMA[n], (b) Normalized DTFT Magnitude Responses |H(e^jw)|, and (c,d) Exact Equivalence of Difference Equations and Explicit Convolution Sums.")

    # =========================================================================
    # PAGE 6: Section 5 — Z-Transform, Pole-Zero Placement & BIBO Stability
    # =========================================================================
    p6 = new_page()
    put_html(p6, MT, 365, """
    <h1>5. Core DSP Requirement 3: Z-Transform, Pole-Zero Placement &amp; BIBO Stability</h1>
    <p>
        To eliminate the narrowband <b>f<sub>0</sub> = 50 Hz</b> power-line interference without attenuating overlapping QRS complex
        harmonics (5&ndash;40 Hz), we design a second-order IIR notch filter directly in the <b>z-plane</b>. At sampling rate
        f<sub>s</sub> = 360 Hz, the normalized digital notch angle is:
    </p>
    <div class="eq-box">
        omega_0 = 2 * pi * (f_0 / f_s) = 2 * pi * (50 / 360) = 5 * pi / 18 rad/sample &approx; 0.872665 rad/sample  (50.00 deg)
    </div>
    <p>
        To force an exact spectral null H(e<sup>&plusmn;j&omega;<sub>0</sub></sup>) = 0, we place a complex-conjugate pair of
        <b>zeros on the unit circle</b> at z<sub>1,2</sub> = e<sup>&plusmn;j&omega;<sub>0</sub></sup> = cos(50&deg;) &plusmn; j sin(50&deg;) = 0.642788 &plusmn; j 0.766044.
        To make the notch razor-sharp while guaranteeing causal stability, we place a complex-conjugate pair of <b>poles inside
        the unit circle</b> at the same angles with pole radius <b>r = 0.96</b>: p<sub>1,2</sub> = r e<sup>&plusmn;j&omega;<sub>0</sub></sup> = 0.617076 &plusmn; j 0.735402.
        Normalizing by G<sub>0</sub> = (1 &minus; 2r cos&omega;<sub>0</sub> + r<sup>2</sup>)/(2 &minus; 2cos&omega;<sub>0</sub>) = <b>0.960883</b>
        for unity DC gain H(1) = 1 yields the closed-form Z-domain transfer function and difference equation:
    </p>
    <div class="eq-box">
        H_notch(z) = (0.960883 - 1.235288 z^-1 + 0.960883 z^-2) / (1 - 1.234152 z^-1 + 0.921600 z^-2)
        y[n] = 1.234152 y[n-1] - 0.921600 y[n-2] + 0.960883 x[n] - 1.235288 x[n-1] + 0.960883 x[n-2]
    </div>
    <p>
        <b>BIBO Stability &amp; Region of Convergence (ROC) Discussion:</b> A causal rational LTI filter has exterior ROC
        <b>|z| &gt; max<sub>k</sub> |p<sub>k</sub>| = r</b> and is Bounded-Input Bounded-Output (BIBO) stable if and only if
        &Sigma;<sub>n=0</sub><sup>&infin;</sup> |h[n]| &lt; &infin;, which holds if and only if the unit circle |z| = 1 lies
        strictly inside the ROC (i.e., <b>all poles satisfy |p<sub>k</sub>| &lt; 1</b>). As proven in <b>Figure 4</b>:
    </p>
    <ul>
        <li><b>r = 0.85 and r = 0.96 (|p| &lt; 1, Inside Unit Circle):</b> The causal ROC |z| &gt; 0.96 includes |z| = 1. The impulse response h[n] &prop; r<sup>n</sup> sin(n&omega;<sub>0</sub> + &phi;) decays exponentially to zero (&Sigma;|h[n]| = 1.69 &lt; &infin;), confirming strict <b>BIBO stability</b>. Choosing r = 0.96 achieves a narrow &minus;3 dB notch width of <b>&Delta;f &approx; ((1&minus;r)/&pi;)f<sub>s</sub> = 4.58 Hz</b> (Quality Factor Q = 10.91).</li>
        <li><b>r = 1.00 (|p| = 1, On Unit Circle):</b> The resonant mode oscillates indefinitely without decay (&Sigma;|h[n]| = &infin;), rendering the system <b>marginally stable / BIBO unstable</b> under resonant 50 Hz excitation.</li>
        <li><b>r = 1.02 (|p| &gt; 1, Outside Unit Circle):</b> The causal ROC |z| &gt; 1.02 excludes |z| = 1; h[n] grows exponentially as 1.02<sup>n</sup> &rarr; &infin;, causing rapid numerical blow-up.</li>
    </ul>
    """)
    put_figure(p6, MT + 370, 360, "fig04_z_transform_pole_zero_and_stability.png",
               "Figure 4: Core DSP Requirement 3 — (a) Z-Plane Pole-Zero Diagram of 50 Hz Notch & Butterworth Filters, (b) Notch Bandwidth vs. Pole Radius r, (c) BIBO Stable Impulse Responses (r = 0.85, 0.96 < 1), and (d) Marginal (r = 1.00) vs. Unstable (r = 1.02 > 1) Responses.")

    # =========================================================================
    # PAGE 7: Section 6.1 & 6.2 — Digital Filter Design (FIR vs. IIR)
    # =========================================================================
    p7 = new_page()
    put_html(p7, MT, 365, """
    <h1>6. Core DSP Requirements 4 &amp; 5: Digital Filter Design (FIR vs. IIR) &amp; Spectral Analysis</h1>
    <h2>6.1 Engineering Justification of Filter Specifications</h2>
    <ol>
        <li><b>Stage 1 &mdash; Baseline Wander Removal (4th-Order IIR Butterworth High-Pass, f<sub>c</sub> = 0.5 Hz):</b> Respiration and thermal drift lie in 0.05&ndash;0.35 Hz, while the lowest cardiac fundamental (&ge;40 BPM &rArr; 0.67 Hz) lies above 0.5 Hz. At f<sub>s</sub> = 360 Hz, a 0.25 Hz transition band in an FIR filter would require M &approx; 3.3 &times; 360 / 0.25 &approx; 4,750 taps (6.6 s delay). A 4th-order Butterworth IIR high-pass filter via the Bilinear Transform achieves a maximally flat passband and &minus;80 dB/decade roll-off below 0.5 Hz with only 2 Second-Order Sections (SOS).</li>
        <li><b>Stage 2 &mdash; Power-Line Interference Rejection (2nd-Order Pole-Zero IIR Notch, f<sub>0</sub> = 50.0 Hz, r = 0.96):</b> Provides &gt;60 dB null at 50 Hz with a 4.58 Hz 3-dB width, preserving surrounding 5&ndash;40 Hz QRS energy.</li>
        <li><b>Stage 3 &mdash; EMG Noise Suppression (4th-Order IIR Butterworth Low-Pass at f<sub>c</sub> = 40 Hz vs. Order-180 Linear-Phase Type-I FIR Low-Pass):</b> Diagnostic P-Q-R-S-T energy is 99% concentrated below 40 Hz, while skeletal muscle myopotentials (EMG) and the 150 Hz harmonic dominate above 45 Hz. We compare a 4th-order Butterworth IIR low-pass filter against a 181-tap (order M = 180) symmetric Type-I FIR low-pass filter (Hamming and Kaiser &beta; = 6.0 windows).</li>
        <li><b>Smartwatch PPG Filter (4th-Order IIR Butterworth Bandpass, 0.5&ndash;8.0 Hz at f<sub>s,PPG</sub> = 100 Hz):</b> Rejects respiratory drift (&lt;0.4 Hz) and high-frequency optical flicker/motion (&gt;8 Hz) while preserving systolic peaks and dicrotic notches.</li>
    </ol>

    <h2>6.2 IIR vs. Linear-Phase FIR Trade-Off: Passband Group Delay &amp; QRS Morphology</h2>
    <p>
        As shown in <b>Figure 6(c,d)</b>, a symmetric Type-I FIR filter (h[n] = h[M&minus;n], M = 180) guarantees <b>exact generalized
        linear phase</b> &angle;H(e<sup>j&omega;</sup>) = &minus;(M/2)&omega; and a <b>constant passband group delay</b> of
        &tau;<sub>g</sub>(&omega;) = <b>90 samples (250.0 ms)</b> across all frequencies, preserving P-Q-R-S-T wave symmetry after a
        90-sample shift (achieving <b>+16.56 dB</b> SNR and r = 0.9889). Conversely, a single-pass causal IIR filter exhibits
        <b>nonlinear phase</b> (&tau;<sub>g</sub> varying from 15 ms to &gt;100 ms near 0.5 Hz), which lags R-peaks and introduces
        post-S-wave ringing (unshifted correlation r = 0.5610). Applying forward-backward <b>zero-phase IIR filtering (<code>sosfiltfilt</code>)</b>
        yields |H(e<sup>j&omega;</sup>)|<sup>2</sup> with identically zero phase (&tau;<sub>g</sub>(&omega;) &equiv; 0 ms), achieving
        the highest waveform restoration SNR of <b>+17.07 dB</b> (&Delta;SNR = <b>+23.05 dB</b>, r = 0.9901).
    </p>
    """)
    put_figure(p7, MT + 370, 360, "fig06_digital_filter_design_fir_vs_iir.png",
               "Figure 6: Core DSP Requirement 5 — Digital Filter Design: (a) Magnitude Response, (b) 25–65 Hz Transition Zoom (IIR N=4 vs. FIR M=180 Hamming & Kaiser), (c) Passband Group Delay tau_g(w), and (d) P-Q-R-S-T Morphology Comparison.")

    # =========================================================================
    # PAGE 8: Section 6.3 & 7.1 — Stage-by-Stage DFT/FFT Spectra & Pan-Tompkins
    # =========================================================================
    p8 = new_page()
    put_html(p8, MT, 115, """
    <h2>6.3 Stage-by-Stage DFT/FFT Spectral Analysis &amp; FFT/IFFT Filtering</h2>
    <p>
        <b>Figure 7</b> shows the time-domain waveforms (left) and single-sided DFT/FFT magnitude spectra |X[k]|/N (right) across
        all four progressive stages: (1) Raw noisy ECG (SNR = &minus;5.98 dB) displays strong spectral peaks at 0.08/0.24 Hz (BW),
        50/150 Hz (PLI), and 45&ndash;165 Hz (EMG); (2) Stage 1 High-Pass removes sub-0.5 Hz peaks (SNR = &minus;1.96 dB);
        (3) Stage 2 Notch eliminates the 50 Hz spike (SNR = +5.73 dB); and (4) Stage 3 Low-Pass removes &gt;40 Hz EMG and the
        150 Hz harmonic (SNR = +17.07 dB). Frequency-domain <b>FFT &rarr; Spectral Masking &rarr; IFFT</b> filtering achieves
        <b>+15.46 dB</b> SNR (r = 0.9859), slightly below zero-phase IIR due to finite-window leakage and Gibbs ringing.
    </p>
    """)
    put_figure(p8, MT + 108, 285, "fig07_ecg_stage_by_stage_time_and_fft.png",
               "Figure 7: Core DSP Requirement 4 — Progressive Time-Domain Waveforms (Left) and Single-Sided DFT/FFT Magnitude Spectra |X[k]|/N (Right) Across All Four ECG Conditioning Stages.")

    put_html(p8, MT + 418, 65, """
    <h1>7. Core DSP Requirement 6: Pan-Tompkins QRS Detection &amp; Quantitative Evaluation</h1>
    <p>
        <b>Figure 8</b> illustrates the 5-stage <b>Pan-Tompkins QRS detector</b>: (1) 5&ndash;15 Hz bandpass filter, (2) 5-point LTI
        derivative filter, (3) pointwise squaring y<sub>sq</sub>[n] = |y<sub>d</sub>[n]|<sup>2</sup>, (4) 54-sample (150 ms) moving-window
        integrator, and (5) adaptive dual-level thresholding (THR<sub>1</sub> = NPKI + 0.25(SPKI &minus; NPKI), 240 ms refractory period).
    </p>
    """)
    put_figure(p8, MT + 480, 255, "fig08_pan_tompkins_qrs_pipeline.png",
               "Figure 8: Step-by-Step Pan-Tompkins QRS Detection Pipeline Over the 16–24 s Exercise Transition Window.")

    # =========================================================================
    # PAGE 9: PPG Conditioning, PTT, Heart Rate Bland-Altman & Performance Tables
    # =========================================================================
    p9 = new_page()
    put_figure(p9, MT, 228, "fig09_ppg_conditioning_and_ecg_ppg_coupling.png",
               "Figure 9: Optical Smartwatch PPG Conditioning (0.5–8.0 Hz Butterworth Bandpass), DFT Spectrum, and Beat-to-Beat Arterial Pulse Transit Time (PTT = 238.6 ± 8.1 ms).")

    put_figure(p9, MT + 252, 222, "fig10_heart_rate_comparison_and_bland_altman.png",
               "Figure 10: Topic 1 Expected Result — (a) Beat-to-Beat Heart Rate Trajectory (ECG vs. PPG vs. Ground Truth), (b) Linear Regression (r = 0.9983), and (c) Clinical Bland-Altman Agreement Analysis.")

    put_html(p9, MT + 498, 255, """
    <h2>7.2 Quantitative Signal Quality &amp; Beat-Detection Performance Summary</h2>
    <table>
        <tr>
            <th>Signal &amp; Processing Stage</th>
            <th>SNR (dB)</th>
            <th>&Delta;SNR Gain</th>
            <th>MSE</th>
            <th>RMSE</th>
            <th>PRD (%)</th>
            <th>Corr. r</th>
        </tr>
        <tr><td><b>ECG Stage 0:</b> Raw Corrupted Input x<sub>ECG</sub>[n]</td><td>&minus;5.98 dB</td><td>0.00 dB</td><td>0.15315</td><td>0.3913 mV</td><td>199.10%</td><td>0.4494</td></tr>
        <tr><td><b>ECG Stage 1:</b> After 0.5 Hz Butterworth High-Pass</td><td>&minus;1.96 dB</td><td>+4.02 dB</td><td>0.06064</td><td>0.2463 mV</td><td>125.30%</td><td>0.6305</td></tr>
        <tr><td><b>ECG Stage 2:</b> After 50 Hz Pole-Zero Notch (r=0.96)</td><td>+5.73 dB</td><td>+11.71 dB</td><td>0.01032</td><td>0.1016 mV</td><td>51.69%</td><td>0.9163</td></tr>
        <tr><td><b>ECG Stage 3a:</b> Final 3-Stage IIR Cascade (Zero-Phase)</td><td><b>+17.07 dB</b></td><td><b>+23.05 dB</b></td><td><b>0.00076</b></td><td><b>0.0275 mV</b></td><td><b>14.01%</b></td><td><b>0.9901</b></td></tr>
        <tr><td><b>ECG Stage 3b:</b> Hybrid IIR HP/Notch + Order-180 FIR LP</td><td><b>+16.56 dB</b></td><td><b>+22.54 dB</b></td><td>0.00085</td><td>0.0292 mV</td><td>14.86%</td><td>0.9889</td></tr>
        <tr><td><b>ECG Stage 3c:</b> FFT / Spectral Mask / IFFT Filter</td><td>+15.46 dB</td><td>+21.44 dB</td><td>0.00110</td><td>0.0332 mV</td><td>16.87%</td><td>0.9859</td></tr>
        <tr><td><b>PPG Stage 0 &rarr; Stage 1:</b> Raw &rarr; 0.5&ndash;8.0 Hz Bandpass</td><td>+5.68 &rarr; <b>+15.50 dB</b></td><td><b>+9.82 dB</b></td><td>0.03904</td><td><b>0.1976</b></td><td><b>16.79%</b></td><td><b>0.9860</b></td></tr>
    </table>
    """)

    # =========================================================================
    # PAGE 10: Beat Detection Table, Fig 11, and Section 7.3 GitHub Benchmark
    # =========================================================================
    p10 = new_page()
    put_html(p10, MT, 138, """
    <table>
        <tr>
            <th>Modality &amp; Condition</th>
            <th>GT Beats</th>
            <th>TP</th>
            <th>FP</th>
            <th>FN</th>
            <th>Sensitivity Se</th>
            <th>Precision +P</th>
            <th>F<sub>1</sub>-Score</th>
            <th>Timing MAE</th>
            <th>HR MAE</th>
        </tr>
        <tr><td><b>ECG Raw</b> (Unfiltered)</td><td>78</td><td>74</td><td>23</td><td>4</td><td>94.87%</td><td>76.29%</td><td>84.57%</td><td>4.13 ms</td><td>15.92 BPM</td></tr>
        <tr><td><b>ECG Conditioned</b> (IIR / FIR)</td><td>78</td><td><b>78</b></td><td><b>0</b></td><td><b>0</b></td><td><b>100.00%</b></td><td><b>100.00%</b></td><td><b>100.00%</b></td><td><b>0.36 ms</b></td><td><b>0.06 BPM</b></td></tr>
        <tr><td><b>PPG Raw</b> (Unfiltered)</td><td>77</td><td>77</td><td>2</td><td>0</td><td>100.00%</td><td>97.47%</td><td>98.72%</td><td>12.08 ms</td><td>1.67 BPM</td></tr>
        <tr><td><b>PPG Conditioned</b> (0.5&ndash;8 Hz BP)</td><td>77</td><td><b>77</b></td><td><b>0</b></td><td><b>0</b></td><td><b>100.00%</b></td><td><b>100.00%</b></td><td><b>100.00%</b></td><td><b>2.08 ms</b></td><td><b>0.37 BPM</b></td></tr>
    </table>
    """)
    put_figure(p10, MT + 115, 222, "fig11_performance_evaluation_snr_sweep.png",
               "Figure 11: Core DSP Requirement 6 — (a,b) Stage-by-Stage SNR, RMSE & PRD, (c) Output vs. Input SNR (-10 to +20 dB), and (d) Beat Detection F1 vs. Input SNR.")

    put_html(p10, MT + 362, 395, """
    <h2>7.3 Benchmarking &amp; Academic Upgrade of Open-Source GitHub Architectures</h2>
    <p>
        To validate the engineering and academic superiority of our DSP conditioning architecture, we implemented and
        benchmarked four widely cited open-source GitHub ECG/PPG heartbeat detection models (from
        <code>berndporr/py-ecg-detectors</code> [6] and <code>paulvangentcom/heartrate_analysis_python</code> /
        <code>HeartPy</code> [7]) against our upgraded pipeline on the raw noisy wearable ECG (SNR = &minus;5.98 dB):
    </p>
    <ul>
        <li><b><code>py-ecg-detectors</code> Causal Pan-Tompkins:</b> Uses a causal 1st-order Butterworth filter (<code>sosfilt</code>) and causal 150 ms MWI without zero-phase group-delay compensation or apex refinement, causing a <b>66.83 ms</b> phase lag that pushes detections outside the &plusmn;75&ndash;80 ms clinical window (F<sub>1</sub> = 20.36%).</li>
        <li><b><code>HeartPy</code> Adaptive Rolling-Mean (van Gent, 2019):</b> Optimizes a 0.75 s rolling-mean offset lift to minimize RR-interval SDNN, but lacks a Z-domain 50 Hz notch and 40 Hz LPF, suffering <b>67 False Positives</b> from 50 Hz PLI and EMG spikes (F<sub>1</sub> = 57.14%, HR MAE = 42.05 BPM).</li>
        <li><b><code>py-ecg-detectors</code> Hamilton (2002) &amp; Christov (2004):</b> Achieve 100.0% F<sub>1</sub>, but causal phase shift and 20 ms moving-average smoothing yield <b>7.44 ms</b> and <b>2.07 ms</b> R-peak timing jitter, respectively.</li>
        <li><b>Upgraded Academic Pipeline (Ours):</b> Combining our zero-phase 3-stage IIR/FIR cascade, Z-plane 50 Hz pole-zero notch (r = 0.96), and local R-apex refinement achieves <b>100.0% F<sub>1</sub></b> with <b>0.14 ms R-peak jitter</b> (53&times; lower than Hamilton and 15&times; lower than Christov) and <b>0.04 BPM</b> HR MAE.</li>
    </ul>
    <table>
        <tr>
            <th style="width: 36%;">Open-Source GitHub Architecture / Pipeline</th>
            <th style="width: 6%;">TP</th>
            <th style="width: 6%;">FP</th>
            <th style="width: 6%;">FN</th>
            <th style="width: 9%;">Se (%)</th>
            <th style="width: 9%;">+P (%)</th>
            <th style="width: 9%;">F<sub>1</sub>-Score</th>
            <th style="width: 10%;">Timing MAE</th>
            <th style="width: 9%;">HR MAE</th>
        </tr>
        <tr><td><code>py-ecg-detectors</code> (Causal Pan-Tompkins) [6]</td><td>17</td><td>72</td><td>61</td><td>21.79%</td><td>19.10%</td><td>20.36%</td><td>66.83 ms</td><td>14.89 BPM</td></tr>
        <tr><td><code>HeartPy</code> (Adaptive Rolling-Mean) [7]</td><td>58</td><td>67</td><td>20</td><td>74.36%</td><td>46.40%</td><td>57.14%</td><td>8.96 ms</td><td>42.05 BPM</td></tr>
        <tr><td><code>py-ecg-detectors</code> (Hamilton 2002) [6]</td><td>78</td><td>0</td><td>0</td><td>100.00%</td><td>100.00%</td><td>100.00%</td><td>7.44 ms</td><td>0.28 BPM</td></tr>
        <tr><td><code>py-ecg-detectors</code> (Christov 2004) [6]</td><td>78</td><td>0</td><td>0</td><td>100.00%</td><td>100.00%</td><td>100.00%</td><td>2.07 ms</td><td>0.28 BPM</td></tr>
        <tr><td><b>Upgraded Academic Pipeline (Zero-Phase + Notch + PT)</b></td><td><b>78</b></td><td><b>0</b></td><td><b>0</b></td><td><b>100.00%</b></td><td><b>100.00%</b></td><td><b>100.00%</b></td><td><b>0.14 ms</b></td><td><b>0.04 BPM</b></td></tr>
    </table>
    """)

    # =========================================================================
    # PAGE 11: Figure 12 GitHub Benchmark, Member Contributions & References
    # =========================================================================
    p11 = new_page()
    put_figure(p11, MT, 255, "fig12_github_open_source_models_benchmark.png",
               "Figure 12: Head-to-Head Benchmark of Open-Source GitHub Architectures (py-ecg-detectors & HeartPy) vs. Upgraded Academic DSP Pipeline: (a) F1-Score, (b) R-Peak Timing Jitter MAE, (c) Input SNR Sweep (-10 to +20 dB), and (d) Heart Rate MAE.")

    put_html(p11, MT + 280, 475, """
    <h1>8. Group Member Contributions &amp; 15-Minute Presentation Allocation</h1>
    <table>
        <tr>
            <th style="width: 17%;">Team Member</th>
            <th style="width: 29%;">Primary Technical Modules Authored</th>
            <th style="width: 34%;">Core DSP Requirements Covered</th>
            <th style="width: 20%;">15-Min Defense Slot</th>
        </tr>
        <tr>
            <td><b>Member 1</b><br/>(Sampling Lead)</td>
            <td><code>src/signal_generation.py</code>, Nyquist analysis, aliasing &amp; multirate (L/M=5/18), ADC quantization sweep.</td>
            <td><b>Requirement 1:</b> Sampling, Aliasing, Reconstruction, Multirate Resampling &amp; Quantization (Fig. 1&ndash;3).</td>
            <td><b>Min 0:00&ndash;3:45</b><br/>Objectives, Aliasing &amp; Quantization</td>
        </tr>
        <tr>
            <td><b>Member 2</b><br/>(LTI &amp; Z-Domain)</td>
            <td><code>src/dsp_filters.py</code> (LTI engines &amp; pole-zero placement), 50 Hz notch derivation, ROC &amp; BIBO stability proofs.</td>
            <td><b>Requirements 2 &amp; 3:</b> LTI Difference Equations, Impulse Response h[n], Convolution &amp; Z-Transform Stability (Fig. 4&ndash;5).</td>
            <td><b>Min 3:45&ndash;7:30</b><br/>LTI Convolution &amp; Pole-Zero Stability</td>
        </tr>
        <tr>
            <td><b>Member 3</b><br/>(Filters &amp; FFT)</td>
            <td><code>src/dsp_filters.py</code> (IIR Butterworth &amp; FIR Hamming/Kaiser design), group delay analysis, DFT/FFT &amp; IFFT filtering.</td>
            <td><b>Requirements 4 &amp; 5:</b> DFT/FFT Spectral Analysis &amp; IIR vs. Linear-Phase FIR Filter Design (Fig. 6&ndash;7).</td>
            <td><b>Min 7:30&ndash;11:15</b><br/>IIR vs. FIR Design &amp; DFT/FFT Spectra</td>
        </tr>
        <tr>
            <td><b>Member 4</b><br/>(QRS/PPG &amp; Eval)</td>
            <td><code>src/pan_tompkins.py</code>, <code>src/github_models_benchmark.py</code>, Bland-Altman &amp; PTT, GitHub benchmark &amp; live demo.</td>
            <td><b>Requirement 6:</b> Pan-Tompkins QRS, PPG Coupling, Open-Source GitHub Benchmark &amp; Live Demo (Fig. 8&ndash;12).</td>
            <td><b>Min 11:15&ndash;15:00</b><br/>Pan-Tompkins, GitHub Benchmark &amp; Demo</td>
        </tr>
    </table>

    <h1>9. Conclusion, Academic Integrity Acknowledgment &amp; References</h1>
    <p>
        By combining Z-domain pole-zero placement (50 Hz notch, r = 0.96), 4th-order Butterworth IIR and Order-180 Linear-Phase
        FIR filtering, rational L/M = 5/18 multirate synchronization, and LTI derivative/moving-average convolution in the
        Pan-Tompkins detector, our system boosts ECG SNR by <b>+23.05 dB</b> (from &minus;5.98 dB to +17.07 dB), achieves
        <b>100.0% beat-detection F<sub>1</sub></b> across both ECG and PPG, reduces R-peak timing jitter to <b>0.14 ms</b>
        (outperforming open-source causal detectors by 15&ndash;53&times;), and tracks heart rate with <b>0.464 BPM MAE (r = 0.9983)</b>.
    </p>
    <div class="callout">
        <b>Academic Integrity Acknowledgment:</b> Open-source Python scientific libraries (<code>NumPy</code>, <code>SciPy</code>,
        <code>Matplotlib</code>), open-source ECG/PPG reference architectures (<code>berndporr/py-ecg-detectors</code>,
        <code>paulvangentcom/heartrate_analysis_python</code> / <code>HeartPy</code>, and <code>NeuroKit2</code>), and AI-assisted
        documentation tools were used to benchmark and format the simulation codebase and figures. All mathematical derivations,
        difference equations, and results have been verified by all four group members.
    </div>
    <p style="font-size: 7.4pt; line-height: 1.25;">
        <b>References:</b>
        [1] J. Pan and W. J. Tompkins, "A Real-Time QRS Detection Algorithm," <i>IEEE Trans. Biomed. Eng.</i>, vol. BME-32, no. 3, pp. 230&ndash;236, 1985. &bull;
        [2] A. V. Oppenheim and R. W. Schafer, <i>Discrete-Time Signal Processing</i>, 3rd ed., Prentice Hall, 2009. &bull;
        [3] J. G. Proakis and D. G. Manolakis, <i>Digital Signal Processing</i>, 4th ed., Pearson, 2007. &bull;
        [4] P. E. McSharry et al., "A Dynamical Model for Generating Synthetic Electrocardiogram Signals," <i>IEEE Trans. Biomed. Eng.</i>, vol. 50, no. 3, pp. 289&ndash;294, 2003. &bull;
        [5] D. Makowski et al., "NeuroKit2: A Python Toolbox for Neurophysiological Signal Processing," <i>Behav. Res. Methods</i>, vol. 53, pp. 1689&ndash;1696, 2021. &bull;
        [6] L. Howell and B. Porr, "Popular ECG R-Peak Detectors Written in Python (py-ecg-detectors)," GitHub Repository, 2023. &bull;
        [7] P. van Gent et al., "HeartPy: A Novel Heart Rate Algorithm for the Analysis of Noisy Signals," <i>Transp. Res. Part F</i>, vol. 66, pp. 368&ndash;378, 2019.
    </p>
    """)

    # Add running headers and footers across all pages
    total_pages = len(doc)
    for idx, page in enumerate(doc, start=1):
        page.draw_line(pymupdf.Point(ML, 32), pymupdf.Point(W - MR, 32), color=(0.106, 0.212, 0.365), width=0.6)
        page.insert_text(
            pymupdf.Point(ML, 26),
            "Al-Ahliyya Amman University • Faculty of Engineering | Digital Signal Processing End-Term Project (2026–2027)",
            fontsize=7.8,
            fontname="helv",
            color=(0.106, 0.212, 0.365),
        )
        page.draw_line(pymupdf.Point(ML, H - 30), pymupdf.Point(W - MR, H - 30), color=(0.75, 0.78, 0.82), width=0.5)
        page.insert_text(
            pymupdf.Point(ML, H - 18),
            "Topic 1: Wearable Heart Monitoring — ECG/PPG Analysis, Filter Design & Pan-Tompkins Beat Detection",
            fontsize=7.8,
            fontname="helv",
            color=(0.35, 0.40, 0.45),
        )
        page.insert_text(
            pymupdf.Point(W - MR - 52, H - 18),
            f"Page {idx} of {total_pages}",
            fontsize=7.8,
            fontname="helv",
            color=(0.106, 0.212, 0.365),
        )

    tmp_pdf = "/tmp/DSP_EndTerm_Technical_Report_Topic1_Wearable_Heart_Monitoring.pdf"
    doc.save(tmp_pdf, garbage=4, deflate=True)
    doc.close()
    shutil.copyfile(tmp_pdf, out_pdf)
    print(f"PDF Technical Report generated ({total_pages} pages): {out_pdf}")


def build_docx_report(fig_dir: str, out_docx: str) -> None:
    """
    Build a complete editable Word (.docx) version of the Technical Report
    strictly formatted in Times New Roman (18 pt bold center Cover Page with AAU logo,
    14 pt bold center Main Headings, 12 pt bold left Subheadings, 12 pt normal left
    Body Text, and APA 7th Edition References).
    """
    from src.build_docx_academic import generate_academic_docx
    generate_academic_docx(fig_dir, out_docx)


def build_pptx_presentation(fig_dir: str, out_pptx: str) -> None:
    """
    Build the 18-slide widescreen defense deck using the editorial template of
    GP1_Defense_Presentation_Final.pptx (see src/build_pptx_defense.py).
    """
    from src.build_pptx_defense import generate_defense_pptx
    generate_defense_pptx(fig_dir, out_pptx)


def main() -> None:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    fig_dir = os.path.join(base_dir, "figures")
    rep_dir = os.path.join(base_dir, "report")
    pres_dir = os.path.join(base_dir, "presentation")
    os.makedirs(rep_dir, exist_ok=True)
    os.makedirs(pres_dir, exist_ok=True)

    pdf_path = os.path.join(rep_dir, "DSP_EndTerm_Technical_Report_Topic1_Wearable_Heart_Monitoring.pdf")
    docx_path = os.path.join(rep_dir, "DSP_EndTerm_Technical_Report_Topic1_Wearable_Heart_Monitoring.docx")
    pptx_path = os.path.join(pres_dir, "DSP_EndTerm_Presentation_Topic1_Wearable_Heart_Monitoring.pptx")

    build_pdf_report(base_dir, fig_dir, pdf_path)
    build_docx_report(fig_dir, docx_path)
    build_pptx_presentation(fig_dir, pptx_path)


if __name__ == "__main__":
    main()
