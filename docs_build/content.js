// Report text. *text* = italic. Numbers come from data/results_summary.json and
// data/github_models_benchmark.json (pipeline run, seed 42).
module.exports = {
  runningHead: "HEART DSP: WEARABLE ECG AND PPG SIGNAL PROCESSING",
  titleLines: ["Heart DSP: Wearable ECG and PPG Signal Processing,", "Filter Design, and Beat Detection"],
  cover: {
    university: "Al-Ahliyya Amman University",
    faculty: "Faculty of Engineering",
    courseName: "Course Name: Digital Signal Processing",
    courseId: "Course ID: A0854303",
    student: "Student Name: Mohannad Banat",
    studentId: "Student ID: 202411643",
    instructor: "Instructor Name: Dr. W. Alamro",
  },
  parts: [
    {
      title: "Part 1: Technical Report",
      sections: [
        {
          h: "1. Introduction",
          body: [
            "Wearable heart monitors, such as chest-strap ECG patches and smartwatches, record two complementary signals. The electrocardiogram (ECG) measures the electrical activity of the heart, while the photoplethysmogram (PPG) uses light to measure the change in blood volume under the skin with every pulse (Allen, 2007). Both signals are weak and are recorded while the wearer moves, so they arrive mixed with interference: slow baseline wander caused by breathing and electrode movement, 50 Hz power-line hum and its harmonics, broadband muscle (EMG) noise, and motion artefacts. If this interference is not removed, it distorts the P-QRS-T waveform and causes a beat detector to miss real beats or report beats that never happened.",
            "This project designs, simulates, and evaluates a complete digital signal processing (DSP) system that cleans both signals, detects every heartbeat, and compares the heart rate measured by the two sensors. The system is written in Python with NumPy and SciPy (Virtanen et al., 2020). A browser version of the system, called Heart DSP, lets each design choice be changed live during the presentation.",
            "Because a real recording has no perfectly clean reference, the project uses synthetic signals whose true waveform and beat times are known exactly. A 60-second Lead-II ECG containing 78 beats was generated at 360 Hz with the dynamical model of McSharry et al. (2003); 360 Hz is also the sampling rate of the widely used MIT-BIH Arrhythmia Database (Moody & Mark, 2001). A matching wrist PPG was generated at 100 Hz, with each pulse arriving a realistic delay after its R-peak. Known noise components were then added, giving a raw ECG with a signal-to-noise ratio (SNR) of −5.98 dB, meaning that the noise carried more power than the heart signal itself (Figure 1).",
          ],
          figures: [{ file: "F02_noisy_vs_clean_ecg.png", title: "Four Seconds of the Raw ECG Compared With the True Heart Signal", note: "The grey trace is what the sensor records; the dark trace is the clean ECG that the system tries to recover." }],
        },
        {
          h: "2. Project Objectives",
          body: [
            "The project addresses the three course objectives and the six core DSP requirements of the project specification. The first objective is to apply sampling, aliasing, quantization, and reconstruction to the ECG and PPG acquisition chain. The second is to analyse the linear time-invariant (LTI) blocks of the system with difference equations, convolution, the z-transform, and the discrete Fourier transform (DFT). The third is to design, simulate, and compare digital IIR and FIR filters. The measurable goals were to raise the ECG SNR substantially without distorting the QRS complex, to detect all 78 beats with no false detections, and to show that the PPG pulse rate agrees with the ECG heart rate closely enough for the two sensors to cross-check each other.",
          ],
        },
        {
          h: "3. System Design and Methodology",
          body: [
            "Figure 2 shows the complete system. The ECG branch is a cascade of three filters followed by a beat detector. A fourth-order Butterworth high-pass filter at 0.5 Hz removes baseline wander. A second-order notch filter, designed by placing poles and zeros in the z-plane, removes the 50 Hz power-line interference. A fourth-order Butterworth low-pass filter at 40 Hz removes muscle noise while keeping the energy of the QRS complex. The IIR filters are applied forward and then backward (zero-phase filtering), so the filtered beat is not shifted in time; the trade-off is that this method needs the whole recording and therefore runs offline. For comparison, the low-pass stage was also built as a 181-tap linear-phase FIR filter designed with a Hamming window (Oppenheim & Schafer, 2010).",
            "The cleaned ECG is passed to a Pan-Tompkins QRS detector (Pan & Tompkins, 1985). The detector band-passes the signal to 5–15 Hz, takes a five-point derivative to emphasise the steep QRS slopes, squares the result, and smooths it with a 150 ms moving-window integrator. An adaptive threshold that follows the signal and noise peak levels then marks each beat, and a 240 ms refractory period stops one beat from being counted twice. The PPG branch uses a fourth-order Butterworth band-pass filter from 0.5 to 8 Hz followed by systolic peak detection (Elgendi, 2012). Pairing each R-peak with the next PPG peak gives the pulse transit time (PTT), the time the pressure pulse takes to travel from the heart to the wrist, which is studied as an input for cuffless blood-pressure monitoring (Mukkamala et al., 2015).",
            "Performance was measured against the known clean signals. Signal quality was measured by the output SNR, the root-mean-square error (RMSE), and the correlation with the clean ECG. A detection counted as correct when it fell within 75 ms of a true R-peak, which gives the sensitivity, the positive predictivity, and the F1 score. Agreement between the ECG and PPG heart rates was assessed with a Bland-Altman analysis (Bland & Altman, 1986).",
          ],
          figures: [{ file: "F01_pipeline.png", title: "Block Diagram of the Heart DSP System" }],
        },
        {
          h: "4. Results and Discussion",
          body: [
            "Each filter stage removed one source of noise, and the SNR was measured after every stage (Figure 3). The high-pass filter raised the SNR from −5.98 dB to −1.96 dB, the notch filter raised it to +5.73 dB, and the low-pass filter raised it to +17.07 dB, an overall improvement of 23.05 dB. The filtered ECG correlates with the clean reference at *r* = 0.990, with an RMSE of 0.028 mV. The PPG band-pass filter improved the PPG SNR from 5.68 dB to 15.50 dB.",
            "Table 1 summarises beat detection. On the raw ECG, the detector found 74 of the 78 beats but also reported 23 false beats, giving an F1 score of 84.6% and a heart-rate error of 21.2 beats per minute (BPM). After filtering, it detected all 78 beats with no false detections, an average timing error of 0.14 ms, and a heart-rate error of 0.04 BPM (Figure 4). The PPG detector likewise found all 77 pulses after filtering. The PPG pulse rate followed the ECG heart rate over the whole recording (Figure 5), with a correlation of *r* = 0.998, a mean difference of −0.01 BPM, and 95% limits of agreement from −1.17 to +1.14 BPM. The mean PTT was 238.6 ms (*SD* = 8.1 ms). The filtered system was also tested at input SNRs from −10 dB to +20 dB and kept an F1 score of 100% at every level tested, with output SNR ranging from 6.4 dB at the noisiest level to 17.6 dB at the cleanest.",
            "These results have two limitations. First, all signals are synthetic: they contain realistic noise types, but real patients add irregular rhythms, changing electrode contact, and motion that a model does not fully capture, so the next step is to test the system on recorded data such as the MIT-BIH database. Second, the best results use zero-phase filtering, which suits offline analysis; a device that must report each beat as it happens would use the causal versions discussed in Part 2.",
          ],
          figures: [
            { file: "F08_snr_by_stage.png", title: "ECG Signal-to-Noise Ratio After Each Filter Stage" },
            { file: "F10_pan_tompkins.png", title: "Pan-Tompkins Beat Detection on the Filtered ECG", note: "Top: filtered ECG with detected R-peaks. Bottom: the integrated QRS energy and the adaptive threshold that decides each beat." },
            { file: "F11_ecg_vs_ppg_hr.png", title: "Heart Rate From the ECG Compared With Pulse Rate From the PPG" },
          ],
          table: {
            title: "Beat Detection Results Before and After Filtering",
            header: ["Signal", "TP", "FP", "FN", "F1 (%)", "Timing error (ms)", "HR error (BPM)"],
            rows: [
              ["ECG, raw", "74", "23", "4", "84.6", "1.99", "21.23"],
              ["ECG, filtered (IIR)", "78", "0", "0", "100.0", "0.14", "0.04"],
              ["ECG, filtered (FIR)", "78", "0", "0", "100.0", "0.07", "0.02"],
              ["PPG, raw", "77", "2", "0", "98.7", "12.08", "3.59"],
              ["PPG, filtered", "77", "0", "0", "100.0", "1.30", "0.22"],
            ],
            note: "TP = true positives; FP = false positives; FN = missed beats. Timing and heart-rate (HR) errors are mean absolute errors against the known beat times.",
            afterFigureIndex: 0,
          },
        },
        {
          h: "5. Conclusion",
          body: [
            "This project shows that a short cascade of well-chosen filters can turn an ECG in which the noise is stronger than the heartbeat into a signal from which every beat is detected with sub-millisecond timing. Each stage targets one noise source and maps to a course concept: the high-pass and low-pass Butterworth filters to IIR design, the 50 Hz notch to pole-zero placement and BIBO stability, and the detector to difference equations and convolution. The optical PPG agreed with the ECG heart rate to within about ±1.2 BPM, which shows that a low-cost wrist sensor can confirm the ECG reading. The next steps are to validate the system on real recordings, to implement the causal version on a microcontroller, and to explore pulse transit time as a basis for cuffless blood-pressure estimation.",
          ],
        },
      ],
    },
    {
      title: "Part 2: Core DSP Requirements",
      sections: [
        {
          h: "1. How were sampling, aliasing, quantization, and reconstruction handled?",
          body: [
            "The ECG is sampled at 360 Hz. After filtering, its useful content lies below 40 Hz, so the Nyquist frequency of 180 Hz leaves a wide margin; the PPG content lies below 8 Hz, so 100 Hz is ample. To show aliasing, the ECG was decimated by *M* = 6 to 60 Hz (Nyquist frequency 30 Hz) without a filter. The 50 Hz hum then folds to |50 − 60| = 10 Hz, inside the QRS band (Figure 6), and the reconstructed signal had an SNR of only −2.15 dB. Applying an anti-aliasing low-pass filter before decimating raised the reconstruction SNR to +11.24 dB. To align the ECG with the PPG, the ECG was resampled by the rational factor *L*/*M* = 5/18 (360 Hz up to 1800 Hz, then down to 100 Hz) with an anti-imaging low-pass filter.",
            "Quantization was studied with a uniform mid-riser converter at 3 to 16 bits. The signal-to-quantization-noise ratio (SQNR) rose by about 5.9 dB per bit, close to the theoretical 6.02 dB per bit, from 4.72 dB at 3 bits to 83.31 dB at 16 bits (Figure 7). Beat detection remained 100% correct even at 3 bits because the QRS complex is large, but at that depth the small P and T waves are reduced to coarse steps. A 12-bit converter, with an SQNR of 60.3 dB, is therefore a sensible choice for a wearable device.",
          ],
          figures: [
            { file: "F03_aliasing.png", title: "Spectrum After Decimating the ECG by 6, With and Without an Anti-Aliasing Filter" },
            { file: "F04_quantization.png", title: "Measured SQNR Against ADC Resolution" },
          ],
        },
        {
          h: "2. How are the LTI blocks described by difference equations and convolution?",
          body: [
            "The two core blocks of the Pan-Tompkins detector are LTI systems. The five-point derivative is",
          ],
          equation: { text: "y[n] = (fₛ / 8)(x[n] + 2x[n − 1] − 2x[n − 3] − x[n − 4]),", num: 1 },
          body2: [
            "so its impulse response is *h*[*n*] = (*f*ₛ/8){1, 2, 0, −2, −1}. The moving-window integrator averages the last *N* = 54 samples (150 ms at 360 Hz), *y*[*n*] = (1/*N*)Σ *x*[*n* − *k*] for *k* = 0 to *N* − 1, which can also be computed recursively as *y*[*n*] = *y*[*n* − 1] + (*x*[*n*] − *x*[*n* − *N*])/*N*. Both blocks have finite impulse responses and are therefore always stable. Each block was implemented twice, once as a difference equation and once as a convolution sum with its impulse response, and the two outputs were identical; the recursive integrator differed only by rounding error of about 10⁻¹⁶.",
          ],
        },
        {
          h: "3. How was the 50 Hz notch designed in the z-domain, and when is it stable?",
          body: [
            "The notch frequency corresponds to ω₀ = 2π(50/360) = 5π/18 rad per sample (50°). Placing zeros on the unit circle at *z* = cos ω₀ ± *j* sin ω₀ gives zero gain at 50 Hz, and placing poles at the same angle with radius *r* = 0.96 keeps the notch narrow (Oppenheim & Schafer, 2010). The transfer function is",
          ],
          equation: { text: "H(z) = G₀ (1 − 2cosω₀ z⁻¹ + z⁻²) / (1 − 2r cosω₀ z⁻¹ + r²z⁻²),", num: 2 },
          body2: [
            "where *G*₀ = 0.9622 sets the gain at 0 Hz to one. This gives the coefficients *b* = [0.9622, −1.2370, 0.9622] and *a* = [1, −1.2342, 0.9216]. The −3 dB bandwidth is approximately (1 − *r*)*f*ₛ/π = 4.58 Hz, a quality factor of 10.9 (Figure 8). Because the filter is causal, its region of convergence is |*z*| > *r*. The filter is BIBO stable only if this region includes the unit circle, which requires *r* < 1. At *r* = 1 the poles sit on the unit circle and the impulse response oscillates forever, and at *r* = 1.02 it grows without bound (Figure 9). Choosing *r* is a trade-off: a radius closer to one gives a narrower notch but a longer ringing time.",
          ],
          figures: [
            { file: "F05_notch.png", title: "Pole-Zero Plot and Frequency Response of the 50 Hz Notch Filter" },
            { file: "F06_stability.png", title: "Impulse Response for a Stable and an Unstable Pole Radius" },
          ],
        },
        {
          h: "4. What does spectral analysis show at each stage?",
          body: [
            "The single-sided spectrum of the signal was computed with the fast Fourier transform (FFT) at each stage. The raw spectrum shows a narrow peak at 50 Hz, a smaller harmonic at 150 Hz, and broadband EMG energy across the band. After the full cascade, the 50 Hz peak is gone, content above 40 Hz is strongly suppressed, and the ECG band between about 1 and 40 Hz is kept (Figure 10). As an alternative, an FFT-domain filter that sets all frequency bins outside the pass band to zero and then applies the inverse FFT reached 15.46 dB, below the 17.07 dB of the IIR cascade, because its abrupt cut-off causes ringing in the time domain.",
          ],
          figures: [{ file: "F09_spectrum.png", title: "ECG Spectrum Before and After Filtering" }],
        },
        {
          h: "5. How do the IIR and FIR filter designs compare?",
          body: [
            "The 40 Hz low-pass stage was built both as a fourth-order Butterworth IIR filter and as a 181-tap FIR filter designed with a Hamming window. The FIR filter has linear phase, so every frequency is delayed by the same 90 samples (250 ms) and the beat keeps its shape once that delay is removed. The IIR cascade reached an SNR of 17.07 dB and the FIR filter 16.56 dB, and both detected all 78 beats. The FIR filter, however, needs 181 multiplications per output sample, while the IIR filter, implemented as two second-order sections, needs about ten. A single forward pass of the IIR cascade has a non-linear phase response: it shifts and distorts the QRS complex (Figure 11) and reached an SNR of only 0.71 dB against the unshifted reference. For a real-time wearable, the FIR filter is the better choice when a fixed delay of 250 ms is acceptable, and the IIR filter is better when computation and battery life are limited.",
          ],
          figures: [{ file: "F07_iir_vs_fir.png", title: "One Heartbeat After Zero-Phase IIR, Linear-Phase FIR, and Single-Pass IIR Filtering" }],
        },
        {
          h: "6. How well does beat detection perform compared with open-source tools?",
          body: [
            "The system was compared on the same raw ECG (SNR −5.98 dB) with two open-source Python libraries: py-ecg-detectors (Howell & Porr, n.d.) and HeartPy (van Gent et al., 2019), as shown in Figure 12. The causal Pan-Tompkins detector in py-ecg-detectors reached an F1 score of only 20.4% because it does not remove the 50 Hz hum before detection, and HeartPy, which was designed mainly for PPG heart-rate analysis, reached 57.1%. The Hamilton (2002) and Christov (2004) detectors both found all 78 beats, with timing errors of 7.44 ms and 2.07 ms, and this project's system also found all beats with a timing error of 0.14 ms. The fair reading of this comparison is that careful filtering matters most: well-designed real-time detectors match the beat count, and this system's advantage is precise timing, which comes partly from offline zero-phase filtering that a real-time detector cannot use.",
          ],
          figures: [{ file: "F12_benchmark.png", title: "Beat Detection on the Raw ECG by Open-Source Detectors and This Project", note: "Bar length is the F1 score; the labels also give the mean timing error." }],
        },
      ],
    },
  ],
  references: [
    "Allen, J. (2007). Photoplethysmography and its application in clinical physiological measurement. *Physiological Measurement, 28*(3), R1–R39. https://doi.org/10.1088/0967-3334/28/3/R01",
    "Bland, J. M., & Altman, D. G. (1986). Statistical methods for assessing agreement between two methods of clinical measurement. *The Lancet, 327*(8476), 307–310. https://doi.org/10.1016/S0140-6736(86)90837-8",
    "Christov, I. I. (2004). Real time electrocardiogram QRS detection using combined adaptive threshold. *BioMedical Engineering OnLine, 3*, Article 28. https://doi.org/10.1186/1475-925X-3-28",
    "Elgendi, M. (2012). On the analysis of fingertip photoplethysmogram signals. *Current Cardiology Reviews, 8*(1), 14–25. https://doi.org/10.2174/157340312801215782",
    "Hamilton, P. (2002). Open source ECG analysis. *Computers in Cardiology, 29*, 101–104. https://doi.org/10.1109/CIC.2002.1166717",
    "Howell, L., & Porr, B. (n.d.). *py-ecg-detectors* [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.3353396",
    "McSharry, P. E., Clifford, G. D., Tarassenko, L., & Smith, L. A. (2003). A dynamical model for generating synthetic electrocardiogram signals. *IEEE Transactions on Biomedical Engineering, 50*(3), 289–294. https://doi.org/10.1109/TBME.2003.808805",
    "Moody, G. B., & Mark, R. G. (2001). The impact of the MIT-BIH Arrhythmia Database. *IEEE Engineering in Medicine and Biology Magazine, 20*(3), 45–50. https://doi.org/10.1109/51.932724",
    "Mukkamala, R., Hahn, J.-O., Inan, O. T., Mestha, L. K., Kim, C.-S., Toreyin, H., & Kyal, S. (2015). Toward ubiquitous blood pressure monitoring via pulse transit time: Theory and practice. *IEEE Transactions on Biomedical Engineering, 62*(8), 1879–1901. https://doi.org/10.1109/TBME.2015.2441951",
    "Oppenheim, A. V., & Schafer, R. W. (2010). *Discrete-time signal processing* (3rd ed.). Pearson.",
    "Pan, J., & Tompkins, W. J. (1985). A real-time QRS detection algorithm. *IEEE Transactions on Biomedical Engineering, BME-32*(3), 230–236. https://doi.org/10.1109/TBME.1985.325532",
    "van Gent, P., Farah, H., van Nes, N., & van Arem, B. (2019). HeartPy: A novel heart rate algorithm for the analysis of noisy signals. *Transportation Research Part F: Traffic Psychology and Behaviour, 66*, 368–378. https://doi.org/10.1016/j.trf.2019.09.015",
    "Virtanen, P., Gommers, R., Oliphant, T. E., Haberland, M., Reddy, T., Cournapeau, D., Burovski, E., Peterson, P., Weckesser, W., Bright, J., van der Walt, S. J., Brett, M., Wilson, J., Millman, K. J., Mayorov, N., Nelson, A. R. J., Jones, E., Kern, R., Larson, E., … van Mulbregt, P. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. *Nature Methods, 17*(3), 261–272. https://doi.org/10.1038/s41592-019-0686-2",
  ],
};
