// Heart DSP defence deck — simplified: one point per slide, one figure, few words.
const pptxgen = require("pptxgenjs");
const path = require("path");
// applyTheme writes the theme colours into the saved deck (optional helper; skipped if absent)
let applyTheme = async () => {};
try { ({ applyTheme } = require(process.env.APPLY_THEME || "./apply_theme.js")); } catch (e) {}
const ROOT = path.join(__dirname, "..");
const FIG = path.join(ROOT, "figures", "clean_slides") + "/";
const OUT = process.argv[2] || "Heart_DSP_Presentation.pptx";

const THEME = {
  name: "Heart DSP", headFontFace: "Cambria", bodyFontFace: "Calibri",
  colors: { dk1: "1B2631", lt1: "FFFFFF", dk2: "1F4A7A", lt2: "EEF3F7",
    accent1: "1F4A7A", accent2: "12657A", accent3: "C8423B", accent4: "D97724", accent5: "2A9D8F", accent6: "6B7B86",
    hlink: "12657A", folHlink: "6B7B86" },
};
const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Heart DSP"; pres.author = "Mohannad Banat";
const C = pres.SchemeColor;

// ---------- layouts
pres.defineSlideMaster({
  title: "DARK", background: { color: "1F4A7A" },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 1.55, w: 8.8, h: 1.5, fontSize: 36, bold: true, color: C.background1, valign: "bottom", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 3.2, w: 8.8, h: 1.6, fontSize: 16, color: "CADCEB", valign: "top", align: "left", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT", background: { color: "FFFFFF" },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.3, w: 9.0, h: 0.75, fontSize: 28, bold: true, color: C.text2, valign: "middle", align: "left", margin: 0 }, text: "" } },
    { text: { text: "Heart DSP", options: { x: 0.5, y: 5.2, w: 3, h: 0.3, fontSize: 10, color: "6B7B86", margin: 0 } } },
  ],
  slideNumber: { x: 9.0, y: 5.2, w: 0.5, h: 0.3, fontSize: 10, color: "6B7B86", align: "right" },
});

const fs = require("fs");
const aspect = (file) => { const b = fs.readFileSync(FIG + file); return b.readUInt32BE(20) / b.readUInt32BE(16); };
// fit inside box (w x maxH), keep aspect ratio
const fig = (s, file, x, y, w, maxH = 3.75, name) => { let W = w, H = w * aspect(file); if (H > maxH) { H = maxH; W = H / aspect(file); } s.addImage({ path: FIG + file, x: x + (w - W) / 2, y, w: W, h: H, objectName: name || file }); return H; };
function points(s, items, x, y, w, h) {
  s.addText(items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1 } })),
    { x, y, w, h, fontSize: 16, color: C.text1, valign: "top", paraSpaceAfter: 10, margin: 0, isTextBox: true, objectName: "Points" });
}
function stat(s, value, label, x, y, w, col) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 1.25, rectRadius: 0.12, fill: { color: C.background2 }, line: { type: "none" }, objectName: "Stat card" });
  s.addText(value, { x: x + 0.2, y: y + 0.12, w: w - 0.4, h: 0.62, fontSize: 30, bold: true, fontFace: "Cambria", color: col || C.accent1, margin: 0, isTextBox: true, objectName: "Stat value" });
  s.addText(label, { x: x + 0.2, y: y + 0.74, w: w - 0.4, h: 0.4, fontSize: 13, color: "4A5A66", margin: 0, isTextBox: true, objectName: "Stat label" });
}
const content = (title, section) => { const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: section }); s.addText(title, { placeholder: "title" }); return s; };
// figure-left / text-right frame
function figSlide(title, section, file, bullets, statArgs, notes) {
  const s = content(title, section);
  fig(s, file, 0.4, 1.3, 6.0);
  if (statArgs) { stat(s, ...statArgs.slice(0, 2), 6.7, 1.35, 2.8, statArgs[2]); points(s, bullets, 6.7, 2.85, 2.8, 2.2); }
  else points(s, bullets, 6.7, 1.4, 2.8, 3.6);
  s.addNotes(notes);
  return s;
}

// ---------- 1 title
pres.addSection({ title: "Opening" });
let s = pres.addSlide({ masterName: "DARK", sectionTitle: "Opening" });
s.addImage({ path: path.join(ROOT, "logo.png"), x: 0.6, y: 0.6, w: 0.75, h: 0.75, objectName: "Heart DSP logo" });
s.addText("Heart DSP", { x: 1.5, y: 0.72, w: 4, h: 0.5, fontSize: 20, bold: true, color: "FFFFFF", margin: 0, isTextBox: true, objectName: "Brand" });
s.addText("Cleaning wearable ECG & PPG signals to detect every heartbeat", { placeholder: "title" });
s.addText("Mohannad Banat · 202411643\nDigital Signal Processing (A0854303) · Dr. W. Alamro\nAl-Ahliyya Amman University · Faculty of Engineering", { placeholder: "body" });
s.addNotes("Introduce yourself and the project: a DSP system that cleans wearable ECG and PPG signals and detects every heartbeat.");

// ---------- 2 problem
pres.addSection({ title: "Problem & system" });
figSlide("The noise is stronger than the heartbeat", "Problem & system", "F02_noisy_vs_clean_ecg.png",
  ["Baseline wander from breathing", "50 Hz power-line hum", "Muscle (EMG) noise"],
  ["−6 dB", "SNR of the raw ECG", C.accent3],
  "Grey is what the sensor records, dark is the true signal. Noise power exceeds signal power: SNR −5.98 dB. Synthetic 60 s ECG at 360 Hz (McSharry model) so the true signal is known.");

// ---------- 3 system
s = content("One filter for each noise source", "Problem & system");
s.addImage({ path: FIG.replace("clean_slides", "clean") + "F01_pipeline.png", x: 0.9, y: 1.3, w: 8.2, h: 8.2 * aspect("F01_pipeline.png"), objectName: "Pipeline diagram" });
s.addText("Zero-phase IIR filters keep each beat in place  ·  PPG confirms the ECG heart rate", { x: 0.5, y: 4.65, w: 9, h: 0.35, fontSize: 15, italic: true, color: C.accent2, align: "center", margin: 0, isTextBox: true, objectName: "Caption" });
s.addNotes("ECG: 0.5 Hz high-pass for wander, 50 Hz notch for hum, 40 Hz low-pass for EMG, then Pan-Tompkins. PPG: 0.5–8 Hz band-pass and peak detection. Comparing the two gives heart-rate agreement and pulse transit time.");

// ---------- 4 aliasing
pres.addSection({ title: "Sampling & quantization" });
figSlide("Without a filter, 50 Hz hum folds to 10 Hz", "Sampling & quantization", "F03_aliasing.png",
  ["Decimating 360 → 60 Hz moves 50 Hz to |50 − 60| = 10 Hz", "Low-pass first, then decimate"],
  ["+11.2 dB", "vs −2.1 dB without the filter", C.accent2],
  "Sampling at 360 Hz is far above twice the 40 Hz ECG band. Decimating by 6 without an anti-alias filter folds 50 Hz into the QRS band at 10 Hz. Filtering first restores reconstruction SNR from −2.15 to +11.24 dB. ECG is resampled by 5/18 to 100 Hz to align with the PPG.");

// ---------- 5 quantization
figSlide("Each extra ADC bit adds about 6 dB", "Sampling & quantization", "F04_quantization.png",
  ["Measured 5.9 dB per bit (theory 6.02)", "Beats still detected at 3 bits", "12 bits keeps P and T waves"],
  ["12 bits", "60 dB SQNR — enough for a wearable", C.accent1],
  "Uniform mid-riser quantizer from 3 to 16 bits. SQNR rises from 4.7 dB to 83.3 dB. QRS is large so detection survives even 3 bits, but small P and T waves need more resolution; 12 bits is a sensible choice.");

// ---------- 6 LTI
pres.addSection({ title: "LTI & z-transform" });
s = content("Difference equation = convolution, exactly", "LTI & z-transform");
const eq = (x, head, body) => {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.35, w: 4.35, h: 2.4, rectRadius: 0.12, fill: { color: C.background2 }, line: { type: "none" }, objectName: head });
  s.addText(head, { x: x + 0.3, y: 1.5, w: 3.8, h: 0.45, fontSize: 18, bold: true, color: C.text2, margin: 0, isTextBox: true, objectName: head + " title" });
  s.addText(body, { x: x + 0.25, y: 2.05, w: 3.9, h: 1.55, fontSize: 14, color: C.text1, fontFace: "Cambria", italic: true, margin: 0, valign: "top", isTextBox: true, objectName: head + " eq" });
};
eq(0.5, "5-point derivative", "y[n] = (fs/8)(x[n] + 2x[n−1] − 2x[n−3] − x[n−4])\n\nh[n] = (fs/8){1, 2, 0, −2, −1}");
eq(5.15, "150 ms integrator (N = 54)", "y[n] = (1/N) Σ x[n−k],  k = 0…N−1\n\nrecursive: y[n] = y[n−1] + (x[n] − x[n−N])/N");
s.addText([{ text: "Both forms gave identical outputs", options: { bold: true, color: C.accent2 } }, { text: "  ·  both are FIR, so always stable", options: { color: C.text1 } }],
  { x: 0.5, y: 4.15, w: 9, h: 0.45, fontSize: 17, align: "center", margin: 0, isTextBox: true, objectName: "Result" });
s.addNotes("The Pan-Tompkins blocks are LTI. Each was implemented as a difference equation and as a convolution sum: outputs matched exactly; the recursive integrator differed only by rounding (1e-16).");

// ---------- 7 notch
figSlide("Poles at r = 0.96 carve a narrow 50 Hz notch", "LTI & z-transform", "F05_notch.png",
  ["Zeros on the unit circle at 50 Hz: zero gain", "Poles just inside keep the notch narrow"],
  ["4.58 Hz", "−3 dB notch width (Q = 10.9)", C.accent2],
  "ω0 = 2π·50/360 = 5π/18. H(z) = G0(1 − 2cosω0 z^-1 + z^-2)/(1 − 2r cosω0 z^-1 + r^2 z^-2), G0 = 0.9622. Bandwidth ≈ (1 − r)fs/π = 4.58 Hz.");

// ---------- 8 stability
figSlide("Stable only while the poles stay inside |z| = 1", "LTI & z-transform", "F06_stability.png",
  ["r = 0.96: impulse response dies out", "r = 1: rings forever", "r = 1.02: grows without bound"],
  ["r < 1", "Causal ROC |z| > r must include the unit circle", C.accent3],
  "Causal filter, ROC |z| > r. BIBO stable only if the ROC contains the unit circle, so r < 1. Trade-off: r closer to 1 gives a narrower notch but longer ringing. Show this live in the demo with the pole-radius slider.");

// ---------- 9 SNR by stage
pres.addSection({ title: "Results" });
figSlide("Each stage removes one noise source", "Results", "F08_snr_by_stage.png",
  ["High-pass: wander", "Notch: 50 Hz hum", "Low-pass: muscle noise"],
  ["+23 dB", "−6.0 → +17.1 dB SNR", C.accent1],
  "SNR after each stage: −5.98, −1.96, +5.73, +17.07 dB. Correlation with the clean ECG r = 0.990, RMSE 0.028 mV. PPG improves from 5.7 to 15.5 dB.");

// ---------- 10 IIR vs FIR
s = content("IIR is cheaper; FIR keeps a fixed delay", "Results");
fig(s, "F07_iir_vs_fir.png", 0.4, 1.3, 5.6);
const col = (x, head, colr, lines) => {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.35, w: 1.7, h: 2.6, rectRadius: 0.1, fill: { color: C.background2 }, line: { type: "none" }, objectName: head + " card" });
  s.addText(head, { x: x + 0.15, y: 1.48, w: 1.4, h: 0.4, fontSize: 17, bold: true, color: colr, margin: 0, isTextBox: true, objectName: head });
  s.addText(lines.map((t, i) => ({ text: t, options: { breakLine: i < lines.length - 1 } })),
    { x: x + 0.15, y: 1.95, w: 1.45, h: 1.9, fontSize: 14, color: C.text1, valign: "top", paraSpaceAfter: 8, margin: 0, isTextBox: true, objectName: head + " text" });
};
col(6.25, "IIR", C.accent2, ["17.1 dB SNR", "~10 multiplies per sample", "Zero-phase only offline"]);
col(8.0, "FIR", C.accent4, ["16.6 dB SNR", "181 multiplies per sample", "Fixed 250 ms delay"]);
s.addNotes("Same 40 Hz low-pass as 4th-order Butterworth IIR vs 181-tap Hamming FIR. Both detect all beats. A single causal IIR pass shifts and distorts the QRS (red), SNR only 0.71 dB. Real-time: FIR if 250 ms delay is fine, IIR when power is limited.");

// ---------- 11 beat detection
figSlide("Every beat found, none invented", "Results", "F10_pan_tompkins.png",
  ["Raw ECG: 23 false beats, F1 84.6%", "Filtered: F1 100%", "Timing error 0.14 ms"],
  ["78 / 78", "beats detected, 0 false", C.accent1],
  "Pan-Tompkins: 5–15 Hz band-pass, derivative, squaring, 150 ms integrator, adaptive threshold, 240 ms refractory. Stays at 100% F1 from −10 to +20 dB input SNR.");

// ---------- 12 ECG vs PPG
s = content("The wrist PPG agrees with the ECG", "Results");
fig(s, "F11_ecg_vs_ppg_hr.png", 0.4, 1.3, 6.0);
stat(s, "±1.2 BPM", "95% limits of agreement", 6.7, 1.35, 2.8, C.accent2);
stat(s, "238.6 ms", "pulse transit time, heart → wrist", 6.7, 2.85, 2.8, C.accent4);
s.addNotes("Correlation r = 0.998, mean difference −0.01 BPM, limits −1.17 to +1.14 BPM. PTT 238.6 ± 8.1 ms, a possible input for cuffless blood pressure.");

// ---------- 13 benchmark
figSlide("Filtering matters more than the detector", "Results", "F12_benchmark.png",
  ["Same raw ECG for every tool", "Hamilton and Christov also find all beats", "Our edge: timing, from offline zero-phase filtering"],
  null,
  "py-ecg-detectors and HeartPy on the same −5.98 dB ECG. Fair reading: good real-time detectors match the beat count; our advantage is timing precision, partly because zero-phase filtering is offline.");

// ---------- 14 live demo
pres.addSection({ title: "Demo & close" });
s = content("Try it live on your phone", "Demo & close");
s.addImage({ path: path.join(__dirname, "demo_qr.png"), x: 0.7, y: 1.3, w: 3.3, h: 3.3, objectName: "QR code to demo" });
points(s, ["Change the notch pole radius and watch stability", "Turn on aliasing and 3-bit quantization", "Compare raw and filtered beat detection"], 4.5, 1.45, 5.0, 2.2);
s.addText("mohannadbanat.github.io/wearable-heart-dsp", { x: 4.5, y: 3.9, w: 5.0, h: 0.4, fontSize: 16, bold: true, color: C.accent2, margin: 0, isTextBox: true, objectName: "Demo URL" });
s.addNotes("Switch to the live demo. Suggested order: Optimal → Unfiltered → Aliasing → 3-bit → Unstable pole.");

// ---------- 15 conclusion
s = pres.addSlide({ masterName: "DARK", sectionTitle: "Demo & close" });
s.addText("A short filter cascade makes noisy heart signals reliable", { placeholder: "title" });
s.addText("Next: test on real MIT-BIH recordings · run causally on a microcontroller · explore PTT for blood pressure\n\nThank you — questions welcome", { placeholder: "body" });
s.addNotes("Recap: +23 dB SNR, 78/78 beats, PPG within ±1.2 BPM. Limitations: synthetic data, offline zero-phase filtering.");

pres.writeFile({ fileName: OUT }).then(async () => { await applyTheme(OUT, THEME); console.log("wrote", OUT); });
