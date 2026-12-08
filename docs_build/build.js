// Builds the Heart DSP technical report in the layout of the Kidney Project sample:
// US Letter, 1" margins, Times New Roman 12 pt, double-spaced, running head + page
// number, centred bold cover, static Table of Contents with dot leaders, bold
// numbered headings, 0.5" first-line indents, APA figures/tables, hanging-indent refs.
// Usage: node build.js <figDir> <logo> <out.docx> [pages.json]
const fs = require("fs");
const d = require("docx");
const C = require("./content.js");
const [figDir, logoPath, out, pagesPath] = process.argv.slice(2);
const pages = pagesPath && fs.existsSync(pagesPath) ? JSON.parse(fs.readFileSync(pagesPath)) : {};

const FONT = "Times New Roman";
const LINE = 480; // double spacing
const run = (text, o = {}) => new d.TextRun({ text, font: FONT, size: o.size || 24, bold: o.bold, italics: o.italics });

// *italic* markup -> runs
function rich(text, base = {}) {
  const parts = text.split(/(\*[^*]+\*)/g).filter(Boolean);
  return parts.map((p) => (p.startsWith("*") && p.endsWith("*") ? run(p.slice(1, -1), { ...base, italics: true }) : run(p, base)));
}
const P = (children, o = {}) =>
  new d.Paragraph({
    children,
    alignment: o.align || d.AlignmentType.LEFT,
    spacing: { line: o.line || LINE, lineRule: d.LineRuleType.AUTO, before: 0, after: 0 },
    indent: o.indent,
    pageBreakBefore: o.pageBreak,
    keepNext: o.keepNext,
    keepLines: o.keepLines,
  });
const center = (text, size, o = {}) => P([run(text, { bold: true, size })], { align: d.AlignmentType.CENTER, ...o });
const blank = () => P([run("")]);
const body = (text) => P(rich(text), { indent: { firstLine: 720 } });

// ---------------- cover
const logo = fs.readFileSync(logoPath);
const cover = [
  new d.Paragraph({ alignment: d.AlignmentType.CENTER, spacing: { line: LINE, lineRule: d.LineRuleType.AUTO, before: 0, after: 0 },
    children: [new d.ImageRun({ type: "png", data: logo, transformation: { width: 160, height: 210 } })] }),
  center(C.cover.university, 28), center(C.cover.faculty, 28), blank(),
  center(C.cover.courseName, 24), center(C.cover.courseId, 24), blank(),
  ...C.titleLines.map((t) => center(t, 36)), blank(),
  center(C.cover.student, 24), center(C.cover.studentId, 24), center(C.cover.instructor, 24),
];

// ---------------- TOC (static, like the sample; page numbers filled on second pass)
const tocLine = (label, page, bold, indent) =>
  new d.Paragraph({
    spacing: { line: LINE, lineRule: d.LineRuleType.AUTO, before: 0, after: 0 },
    indent: indent ? { left: 360 } : undefined,
    tabStops: [{ type: d.TabStopType.RIGHT, position: 9360, leader: d.LeaderType.DOT }],
    children: [run(label, { bold }), run(`\t${page || ""}`, { bold })],
  });
const shortH = (h) => h.replace(/\?$/, "");
const toc = [center("Table of Contents", 28, { pageBreak: true })];
for (const part of C.parts) {
  toc.push(tocLine(part.title, pages[part.title], true, false));
  for (const s of part.sections) toc.push(tocLine(shortH(s.h), pages[s.h], false, true));
}
toc.push(tocLine("References", pages["References"], true, false));

// ---------------- figures & tables (APA 7)
let figN = 0;
function figure(f) {
  figN += 1;
  const img = fs.readFileSync(`${figDir}/${f.file}`);
  // keep aspect ratio from PNG header
  const w = img.readUInt32BE(16), h = img.readUInt32BE(20);
  const W = 576; // 6.0 in at 96 dpi
  const H = Math.round((W * h) / w);
  const out = [
    P([run(`Figure ${figN}`, { bold: true })], { keepNext: true }),
    P([run(f.title, { italics: true })], { keepNext: true }),
    new d.Paragraph({ alignment: d.AlignmentType.CENTER, spacing: { line: 240, lineRule: d.LineRuleType.AUTO, before: 120, after: 120 }, keepNext: !!f.note,
      children: [new d.ImageRun({ type: "png", data: img, transformation: { width: W, height: H } })] }),
  ];
  if (f.note) out.push(P([run("Note. ", { italics: true }), ...rich(f.note)], { line: LINE }));
  return out;
}
let tabN = 0;
function table(t) {
  tabN += 1;
  const widths = [2400, 720, 720, 720, 1080, 1860, 1860]; // = 9360
  const rule = { style: d.BorderStyle.SINGLE, size: 6, color: "000000" };
  const none = { style: d.BorderStyle.NONE, size: 0, color: "FFFFFF" };
  const cell = (txt, i, isHead, isLast) =>
    new d.TableCell({
      width: { size: widths[i], type: d.WidthType.DXA },
      borders: { top: isHead ? rule : none, bottom: isHead || isLast ? rule : none, left: none, right: none },
      margins: { top: 60, bottom: 60, left: 80, right: 80 },
      children: [new d.Paragraph({ alignment: i === 0 ? d.AlignmentType.LEFT : d.AlignmentType.CENTER, spacing: { line: 240, lineRule: d.LineRuleType.AUTO, before: 0, after: 0 },
        children: [run(txt, { size: 22 })] })],
    });
  const rows = [new d.TableRow({ tableHeader: true, children: t.header.map((h, i) => cell(h, i, true, false)) }),
    ...t.rows.map((r, ri) => new d.TableRow({ cantSplit: true, children: r.map((c, i) => cell(c, i, false, ri === t.rows.length - 1)) }))];
  return [
    P([run(`Table ${tabN}`, { bold: true })], { keepNext: true }),
    P([run(t.title, { italics: true })], { keepNext: true }),
    new d.Table({ width: { size: 9360, type: d.WidthType.DXA }, columnWidths: widths, rows }),
    P([run("Note. ", { italics: true }), ...rich(t.note)], { line: LINE }),
  ];
}

// ---------------- body
const main = [];
main.push(...C.titleLines.map((t, i) => center(t, 36, { pageBreak: i === 0 })));
for (const part of C.parts) {
  main.push(center(part.title, 28, { keepNext: true }));
  for (const s of part.sections) {
    main.push(P([run(s.h, { bold: true })], { keepNext: true }));
    s.body.forEach((b) => main.push(body(b)));
    if (s.equation) {
      main.push(new d.Paragraph({ spacing: { line: LINE, lineRule: d.LineRuleType.AUTO, before: 0, after: 0 },
        tabStops: [{ type: d.TabStopType.CENTER, position: 4680 }, { type: d.TabStopType.RIGHT, position: 9360 }],
        children: [run("\t"), run(s.equation.text, { italics: true }), run(`\t(${s.equation.num})`)] }));
      (s.body2 || []).forEach((b) => main.push(P(rich(b))));
    }
    (s.figures || []).forEach((f, i) => {
      main.push(...figure(f));
      if (s.table && s.table.afterFigureIndex === i) main.push(...table(s.table));
    });
  }
}
main.push(center("References", 28, { pageBreak: true }));
C.references.forEach((r) => main.push(P(rich(r), { indent: { left: 720, hanging: 720 } })));

// ---------------- running head
const header = new d.Header({
  children: [new d.Paragraph({
    tabStops: [{ type: d.TabStopType.RIGHT, position: 9360 }],
    children: [run(C.runningHead), run("\t"), new d.TextRun({ children: [d.PageNumber.CURRENT], font: FONT, size: 24 })],
  })],
});

const doc = new d.Document({
  creator: "Mohannad Banat",
  title: C.titleLines.join(" "),
  styles: { default: { document: { run: { font: FONT, size: 24 } } } },
  sections: [{
    properties: { page: { size: { width: 12240, height: 15840 }, margin: { top: 1440, bottom: 1440, left: 1440, right: 1440, header: 720 } } },
    headers: { default: header },
    children: [...cover, ...toc, ...main],
  }],
});
d.Packer.toBuffer(doc).then((b) => { fs.writeFileSync(out, b); console.log("wrote", out, "figures", figN, "tables", tabN); });
