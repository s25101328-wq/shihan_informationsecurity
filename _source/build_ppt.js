// Builds docs/Information_Security_Summary.pptx from stats.json.
// Run:  node build_ppt.js   (needs pptxgenjs on NODE_PATH and PPTX_SKILL = folder with scripts/apply_theme.js)
const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require(process.env.PPTX_SKILL + "/scripts/apply_theme.js");
const S = require("./stats.json");

const THEME = { name: "Security Red", headFontFace: "Cambria", bodyFontFace: "Calibri",
  colors: { dk1: "33141A", lt1: "FFFFFF", dk2: "7A0C1E", lt2: "FDEBED", accent1: "C4162F", accent2: "EC7B8A", accent3: "7A0C1E",
    accent4: "FFC2CA", accent5: "82585F", accent6: "1F8F5F", hlink: "C4162F", folHlink: "7A0C1E" } };
const GRID = "F3DADD", ROSE = "EC7B8A";
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Information Security: How Digital Trust Is Built, Broken, and Repaired";
pres.author = "柯詩涵";
const C = pres.SchemeColor;

pres.defineSlideMaster({ title: "DARK", background: { color: C.text2 }, objects: [
  { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 1.3, w: 7.6, h: 2.0, fontSize: 50, bold: true, color: C.background1, valign: "bottom", align: "left", margin: 0 }, text: "" } },
  { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 3.6, w: 7.6, h: 2.8, fontSize: 20, color: C.accent4, valign: "top", align: "left", margin: 0 }, text: "" } }] });
pres.defineSlideMaster({ title: "CONTENT", background: { color: C.background1 }, objects: [
  { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.4, w: 12.1, h: 0.9, fontSize: 36, bold: true, color: C.text2, valign: "middle", align: "left", margin: 0 }, text: "" } },
  { text: { text: "Information Security · 柯詩涵 s25101328", options: { x: 0.6, y: 7.02, w: 6, h: 0.3, fontSize: 10, color: C.accent5, margin: 0 } } }],
  slideNumber: { x: 12.2, y: 7.02, w: 0.5, h: 0.3, fontSize: 10, color: C.accent5, align: "right" } });

const T = (o) => Object.assign({ isTextBox: true, fontSize: 16, color: C.text1, margin: 0, valign: "top" }, o);
const card = (s, x, y, w, h, fill, name) => s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: fill || C.background2 }, line: { color: fill || C.background2 }, objectName: name || "Card" });
const disc = (s, x, y, d, label, fill, size) => s.addText(label, { shape: pres.shapes.OVAL, x, y, w: d, h: d, fill: { color: fill || C.accent1 }, align: "center", valign: "middle", bold: true, fontSize: size || 18, color: C.background1, margin: 0, objectName: "Badge " + label });
const shield = (s, x, y, k) => {           // simple padlock drawn from shapes: the deck's motif on dark slides
  s.addShape(pres.shapes.BLOCK_ARC, { x: x + 0.45 * k, y, w: 2.1 * k, h: 2.6 * k, fill: { color: C.accent2 }, line: { color: C.accent2 }, angleRange: [180, 360], arcThicknessRatio: 0.18, objectName: "Lock shackle" });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: y + 1.25 * k, w: 3 * k, h: 2.3 * k, rectRadius: 0.2, fill: { color: C.accent1 }, line: { color: C.accent1 }, objectName: "Lock body" });
  s.addShape(pres.shapes.OVAL, { x: x + 1.2 * k, y: y + 1.85 * k, w: 0.6 * k, h: 0.6 * k, fill: { color: C.background1 }, line: { color: C.background1 }, objectName: "Keyhole" });
  s.addShape(pres.shapes.RECTANGLE, { x: x + 1.4 * k, y: y + 2.3 * k, w: 0.2 * k, h: 0.65 * k, fill: { color: C.background1 }, line: { color: C.background1 }, objectName: "Keyhole slot" });
};
const chart = () => ({ catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt", legendFontFace: "+mn-lt", catAxisTitleFontFace: "+mn-lt", valAxisTitleFontFace: "+mn-lt",
  catAxisLabelColor: C.accent5, valAxisLabelColor: C.accent5, catAxisLabelFontSize: 12, valAxisLabelFontSize: 12, legendFontSize: 13, legendColor: C.text1,
  valGridLine: { color: GRID, size: 0.75 }, catGridLine: { style: "none" }, showCatAxisTitle: true, catAxisTitleFontSize: 13, catAxisTitleColor: C.accent5 });
const table = (s, rows, o) => s.addTable(rows.map((r, i) => r.map((t, j) => ({ text: String(t), options: { bold: i === 0 || j === 0, color: i === 0 ? C.background1 : C.text1,
  fill: { color: i === 0 ? C.text2 : i % 2 ? C.background2 : C.background1 } } }))), Object.assign({ fontSize: 14, border: { type: "solid", pt: 0.5, color: GRID }, valign: "middle", margin: 0.08 }, o));
const slide = (sec, title, notes) => { const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: sec }); s.addText(title, { placeholder: "title" }); s.addNotes(notes); return s; };
const sig = (v) => (v >= 10 ? Number(v.toPrecision(2)).toLocaleString("en-US") : v.toFixed(1));
const dur = (y) => y < 1 ? (y * 365.25).toFixed(1) + " days" : y < 1e6 ? sig(y) + " years" : y < 1e9 ? sig(y / 1e6) + " million years" : y < 1e12 ? sig(y / 1e9) + " billion years" : sig(y / 1e12) + " trillion years";
const n0 = (v) => Math.round(v).toLocaleString("en-US");
const A = S.avalanche, B = S.birthday, P = S.storage, slowP = (Math.round(P.slow_pbkdf2 / 1000) * 1000).toLocaleString("en-US");
let s;

// 1 title
pres.addSection({ title: "Introduction" });
s = pres.addSlide({ masterName: "DARK", sectionTitle: "Introduction" });
s.addText("INFORMATION SECURITY", { placeholder: "title" });
s.addText([{ text: "How Digital Trust Is Built, Broken, and Repaired", options: { fontSize: 24, color: C.background1, breakLine: true } },
  { text: " ", options: { fontSize: 12, breakLine: true } }, { text: "柯詩涵  ·  s25101328", options: { fontSize: 20, bold: true } }], { placeholder: "body" });
shield(s, 9.1, 1.75, 1.1);
s.addNotes("Hello everyone. My name is 柯詩涵 and my student ID is s25101328. My topic is information security. Every day we trust systems that we cannot see inside: our school portal, our payment apps, our messages. In this presentation I will explain how that trust is built with mathematics, how it was broken in one real case, and what three small experiments can tell us about the tools that protect us.");

// 2 questions
s = slide("Introduction", "Two questions guide this research", "My research asks two questions. First, why do real systems fail? To answer this I study the 2017 Equifax breach with an official framework. Second, what can cryptography actually guarantee? To answer this I ran three experiments on hash functions and password storage. The short answer is already on this slide. The mathematics did exactly what theory predicts. The failures came from everyday management, such as an old contact list and an expired certificate.");
[["?", "Why do real systems fail?", "Case analysis", "The 2017 Equifax breach, read through the six functions of the NIST Cybersecurity Framework 2.0", "Everyday management broke down", C.accent1],
 ["#", "What can cryptography guarantee?", "Three experiments", "Avalanche effect, birthday bound, and the cost of one password guess", "The mathematics kept its promises", C.text2]].forEach(([b, h, m, d, r, col], i) => {
  const x = 0.6 + i * 6.2;
  card(s, x, 1.7, 5.9, 4.7, C.background2, h);
  disc(s, x + 0.4, 2.05, 0.8, b, col, 28);
  s.addText(h, T({ x: x + 0.4, y: 3.05, w: 5.1, h: 0.5, fontSize: 24, bold: true, color: C.text2 }));
  s.addText([{ text: m, options: { bold: true, breakLine: true } }, { text: d }], T({ x: x + 0.4, y: 3.7, w: 5.1, h: 1.2, fontSize: 17 }));
  s.addText(r, { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.1, x: x + 0.4, y: 5.25, w: 5.1, h: 0.75, fill: { color: col }, color: C.background1, bold: true, fontSize: 18, align: "center", valign: "middle", margin: 0, objectName: "Answer" });
});

// 3 goals
s = slide("Introduction", "Security means five different goals", "Security is not one single thing. Confidentiality means only the right people can read the information. Integrity means nobody changed it without permission. Availability means it is there when we need it. Authenticity means the person or website is real. Non-repudiation means a sender cannot deny a message later. These goals can conflict. For example, locking an account after three wrong passwords protects confidentiality, but it can also lock out the real owner.");
[["Confidentiality", "Only the right people can read it", "Encryption"], ["Integrity", "Nobody changed it without permission", "Hash functions"], ["Availability", "It is there when we need it", "Backups"],
 ["Authenticity", "The person or site is real", "Certificates, multi-factor login"], ["Non-repudiation", "The sender cannot deny it later", "Digital signatures"]].forEach(([h, d, t], i) => {
  const y = 1.6 + i * 1.03, col = i % 2 ? C.text2 : C.accent1;
  card(s, 0.6, y, 12.1, 0.88, C.background2, h);
  disc(s, 0.8, y + 0.14, 0.6, h[0], col, 20);
  s.addText(h, T({ x: 1.65, y, w: 2.8, h: 0.88, fontSize: 20, bold: true, color: C.text2, valign: "middle" }));
  s.addText(d, T({ x: 4.6, y, w: 4.6, h: 0.88, fontSize: 17, valign: "middle" }));
  s.addText(t, T({ x: 9.3, y, w: 3.2, h: 0.88, fontSize: 16, bold: true, color: C.accent1, valign: "middle" }));
});

// 4 history
pres.addSection({ title: "Foundations" });
s = slide("Foundations", "From secret methods to public ones", "In 1883 Kerckhoffs argued that a cipher should stay safe even if the enemy knows the method. Only the key should be secret. In 1949 Shannon gave the field its mathematics. In 1976 Diffie and Hellman showed how two strangers can agree on a secret in public, and in 1978 RSA made public-key systems practical. The last two dates show the other side. MD5 was broken in 2005 and SHA-1 in 2017. Algorithms grow old, and we must replace them in time.");
s.addShape(pres.shapes.LINE, { x: 1.0, y: 3.55, w: 11.3, h: 0, line: { color: C.accent2, width: 3 }, objectName: "Timeline" });
[["1883", "Kerckhoffs", "Only the key must be secret"], ["1949", "Shannon", "Mathematics of secrecy"], ["1976", "Diffie & Hellman", "Agree on a key in public"], ["1978", "Rivest, Shamir & Adleman", "RSA public-key system"], ["2005", "Wang & Yu", "MD5 collisions"], ["2017", "Stevens et al.", "SHA-1 collision"]].forEach(([y, w, d], i) => {
  const x = 0.6 + i * 2.05, late = i > 3;
  s.addShape(pres.shapes.OVAL, { x: x + 0.72, y: 3.3, w: 0.5, h: 0.5, fill: { color: late ? C.text2 : C.accent1 }, line: { color: C.background1, width: 2 }, objectName: "Marker " + y });
  s.addText(y, T({ x, y: 2.4, w: 1.95, h: 0.6, align: "center", fontSize: 28, bold: true, color: C.text2, fontFace: "+mj-lt" }));
  s.addText(w, T({ x, y: 4.05, w: 1.95, h: 0.65, align: "center", fontSize: 16, bold: true }));
  s.addText(d, T({ x, y: 4.72, w: 1.95, h: 0.7, align: "center", fontSize: 14, color: C.accent5 }));
});
s.addText("Built", T({ x: 0.9, y: 1.65, w: 7.6, h: 0.4, fontSize: 16, bold: true, color: C.accent1, align: "center" }));
s.addText("Broken and replaced", T({ x: 8.8, y: 1.65, w: 4.0, h: 0.4, fontSize: 16, bold: true, color: C.text2, align: "center" }));
card(s, 0.6, 5.85, 12.1, 0.8);
s.addText("Kerckhoffs’s principle: publish the method, protect the key.", T({ x: 0.6, y: 5.85, w: 12.1, h: 0.8, fontSize: 18, italic: true, color: C.text2, align: "center", valign: "middle" }));

// 5 building blocks
s = slide("Foundations", "Three building blocks of cryptography", "Most security tools are made from three building blocks. Encryption locks a message with a key, and the right key opens it again. A hash function turns any input into a short fingerprint. It has no key and cannot be reversed. A digital signature combines the two ideas: the signer hashes a document and processes the result with a private key, and anyone can check it with the public key. A common mistake is to say that hashing is a kind of encryption. It is not.");
[["Encryption", "Lock and unlock", ["Needs a key", "Can be reversed with the right key", "AES for data, public keys to agree on the AES key"], "Confidentiality"], ["Hash function", "Fingerprint", ["No key", "Cannot be reversed", "SHA-256 always gives 256 bits"], "Integrity"],
 ["Digital signature", "Seal", ["Private key signs", "Public key checks", "One changed character breaks the seal"], "Authenticity"]].forEach(([h, sub, li, g], i) => {
  const x = 0.6 + i * 4.1, col = i === 1 ? C.text2 : C.accent1;
  card(s, x, 1.65, 3.9, 4.9, C.background2, h);
  disc(s, x + 0.35, 1.95, 0.7, String(i + 1), col, 22);
  s.addText(h, T({ x: x + 1.2, y: 1.93, w: 2.6, h: 0.42, fontSize: 21, bold: true, color: C.text2 }));
  s.addText(sub, T({ x: x + 1.2, y: 2.36, w: 2.6, h: 0.35, fontSize: 15, color: C.accent5 }));
  s.addText(li.map((t, k) => ({ text: t, options: { bullet: true, breakLine: k < li.length - 1 } })), T({ x: x + 0.35, y: 3.05, w: 3.3, h: 2.3, fontSize: 17, paraSpaceAfter: 8 }));
  s.addText("Goal: " + g, T({ x: x + 0.35, y: 5.75, w: 3.3, h: 0.45, fontSize: 17, bold: true, color: C.accent1 }));
});

// 6 CSF
s = slide("Foundations", "NIST CSF 2.0: six functions, one system", "Cryptography tells us what a tool can do, but not who installs it or checks it. For that I use the NIST Cybersecurity Framework, version 2.0, from February 2024. It has six functions. Identify, Protect, Detect, Respond, and Recover form a circle. Govern is in the center, because it guides all the others, and it became a separate function in version 2.0. The functions run at the same time. If one is weak, the others lose value too.");
s.addChart(pres.charts.DOUGHNUT, [{ name: "Functions", labels: ["Identify", "Protect", "Detect", "Respond", "Recover"], values: [1, 1, 1, 1, 1] }],
  { x: 0.5, y: 1.5, w: 5.3, h: 5.2, holeSize: 48, chartColors: [C.accent1, C.text2, C.accent1, C.text2, C.accent5], showLegend: false, showPercent: false, showValue: false, showLabel: true, dataLabelColor: C.background1, dataLabelFontSize: 14, dataLabelFontBold: true, dataLabelFontFace: "+mn-lt", dataBorder: { pt: 2, color: "FFFFFF" }, altText: "Ring of five functions around Govern" });
s.addText([{ text: "Govern", options: { fontSize: 24, bold: true, color: C.text2, breakLine: true } }, { text: "guides all others", options: { fontSize: 13, color: C.accent5 } }], T({ x: 2.15, y: 3.65, w: 2.0, h: 0.9, align: "center", valign: "middle" }));
[["Govern", "Set policy and roles, and check that they are followed"], ["Identify", "Know your systems, data, suppliers, and risks"], ["Protect", "Access control, updates, encryption, training"], ["Detect", "Monitor, and notice attacks quickly"], ["Respond", "Contain the incident and communicate"], ["Recover", "Restore services and learn"]].forEach(([h, d], i) => {
  const y = 1.6 + i * 0.85;
  card(s, 6.3, y, 6.4, 0.72, C.background2, h);
  s.addText(h, T({ x: 6.55, y, w: 1.4, h: 0.72, fontSize: 18, bold: true, color: C.accent1, valign: "middle" }));
  s.addText(d, T({ x: 8.0, y, w: 4.6, h: 0.72, fontSize: 15, valign: "middle" }));
});

// 7 Equifax
pres.addSection({ title: "Case" });
s = slide("Case", "Equifax 2017: about 76 days unnoticed", "Equifax is a large credit reporting company in the United States. In March 2017 a serious flaw in the Apache Struts software was announced. Two days after the official warning, someone had already found the flaw in Equifax's dispute portal. On May 13 the attackers began to take data. They ran about 9,000 queries. The tool that should have seen this was blind, because its certificate had expired about ten months earlier. When staff replaced the certificate on July 29, they saw the attack almost at once.");
[["145.5 M", "people affected, at least"], ["76 days", "before discovery, approximately"], ["9,000", "database queries, approximately"], ["$575 M", "settlement, at least"]].forEach(([n, l], i) => {
  const x = 0.6 + i * 3.08;
  card(s, x, 1.6, 2.86, 1.75, C.background2, n);
  s.addText(n, T({ x, y: 1.72, w: 2.86, h: 0.85, fontSize: 38, bold: true, color: C.accent1, align: "center", valign: "middle", fontFace: "+mj-lt" }));
  s.addText(l, T({ x: x + 0.1, y: 2.65, w: 2.66, h: 0.45, fontSize: 14, color: C.accent5, align: "center" }));
});
s.addShape(pres.shapes.LINE, { x: 1.2, y: 4.55, w: 10.9, h: 0, line: { color: C.accent2, width: 3 }, objectName: "Timeline" });
s.addShape(pres.shapes.LINE, { x: 5.5, y: 4.55, w: 2.1, h: 0, line: { color: C.text2, width: 8 }, objectName: "Undetected period" });
[["Mar 8", "Public warning about Apache Struts"], ["Mar 10", "Flaw found in the portal by unknown scanners"], ["May 13", "Data theft begins"], ["Jul 29", "Certificate replaced, attack seen"], ["Jul 30", "Portal taken offline"], ["Sep 7", "Public announcement"]].forEach(([d, t], i) => {
  const x = 0.35 + i * 2.13;
  s.addShape(pres.shapes.OVAL, { x: x + 0.84, y: 4.35, w: 0.4, h: 0.4, fill: { color: C.accent1 }, line: { color: C.background1, width: 2 }, objectName: "Marker " + d });
  s.addText(d, T({ x, y: 3.8, w: 2.08, h: 0.42, fontSize: 18, bold: true, color: C.text2, align: "center" }));
  s.addText(t, T({ x: x + 0.09, y: 4.95, w: 1.9, h: 0.95, fontSize: 14, align: "center" }));
});
s.addText("Sources: GAO (2018); Federal Trade Commission (2019). Timeline not drawn to scale.", T({ x: 0.6, y: 6.4, w: 12, h: 0.3, fontSize: 12, color: C.accent5 }));

// 8 mapping
s = slide("Case", "Ordinary gaps, not broken codes", "Here I map the case to the six functions. Under Govern, a patch was ordered within 48 hours, but nobody confirmed it. Under Identify, the warning went to an old contact list. Under Protect, the databases were not separated and passwords were stored without encryption. Under Detect, an expired certificate made the monitoring tool blind. Notice that no cipher was broken anywhere in this table. The attackers even used encryption themselves, to hide. The assignment to the functions is my own reading of the official reports.");
table(s, [["Function", "What was needed", "What happened"], ["Govern", "Check that urgent orders are carried out", "Patch ordered within 48 hours, never confirmed"], ["Identify", "Complete list of software and contacts", "Warning sent to an outdated list; scan missed the portal"],
  ["Protect", "Separate databases, protect passwords", "No segmentation; unencrypted credentials; no query limit"], ["Detect", "Working traffic inspection", "Certificate expired about ten months before the breach"],
  ["Respond", "Fast containment, clear notice", "Offline after one day; public told after about six weeks"], ["Recover", "Repair and learn", "New controls, credit monitoring, settlement"]],
  { x: 0.6, y: 1.55, w: 12.1, colW: [1.7, 4.6, 5.8], rowH: 0.62, fontSize: 16 });
s.addText("No cipher was broken. The attackers used encryption themselves, to hide.", { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.1, x: 0.6, y: 6.1, w: 12.1, h: 0.7, fill: { color: C.accent1 }, color: C.background1, fontSize: 19, bold: true, align: "center", valign: "middle", margin: 0, objectName: "Key message" });

// 9 avalanche
pres.addSection({ title: "Experiments" });
s = slide("Experiments", "Experiment 1: one bit changes half the hash", `Now the experiments. They are real computations, not simulated people. In the first one I flipped a single bit of a random message and counted how many bits of the SHA-256 output changed. I repeated this ${n0(A.sha256.n)} times. On average ${A.sha256.mean.toFixed(1)} of 256 bits changed, which is ${A.sha256.pct.toFixed(1)} percent. A simple checksum changed only ${A.checksum.pct.toFixed(1)} percent. But be careful: the old MD5 function also scored ${A.md5.pct.toFixed(1)} percent, and MD5 is broken. So passing this test is necessary, but it does not prove security.`);
const lab = A.hist.edges.slice(0, -1).map((e) => `${e}–${e + 3}`);
const exp = A.hist.edges.slice(0, -1).map((e) => { let p = 0; for (let k = e; k < e + 4; k++) p += Math.exp(-((k - 128) ** 2) / 128) / (8 * Math.sqrt(2 * Math.PI)); return Math.round(p * A.sha256.n); });
s.addChart([{ type: pres.charts.BAR, data: [{ name: "Measured", labels: lab, values: A.hist.counts }], options: { chartColors: [ROSE], barGapWidthPct: 12 } },
  { type: pres.charts.LINE, data: [{ name: "Expected", labels: lab, values: exp }], options: { chartColors: [C.text2], lineSize: 2.5, lineDataSymbol: "none", lineSmooth: true } }],
  Object.assign(chart(), { x: 0.5, y: 1.5, w: 8.0, h: 5.3, showLegend: true, legendPos: "t", catAxisTitle: "Output bits changed (out of 256)", catAxisLabelFrequency: 2, altText: "Histogram of changed bits with the expected bell curve" }));
[["sha256", "SHA-256", C.accent1], ["md5", "MD5 (broken since 2005)", C.accent5], ["checksum", "Simple checksum", C.text2]].forEach(([k, l, col], i) => {
  const y = 1.6 + i * 1.75;
  card(s, 8.8, y, 3.9, 1.55, C.background2, l);
  s.addText(A[k].pct.toFixed(1) + "%", T({ x: 9.05, y: y + 0.12, w: 3.4, h: 0.8, fontSize: 40, bold: true, color: col, fontFace: "+mj-lt", valign: "middle" }));
  s.addText(l + ": bits changed", T({ x: 9.05, y: y + 0.98, w: 3.5, h: 0.4, fontSize: 14 }));
});

// 10 birthday
s = slide("Experiments", "Experiment 2: collisions come early", `In a room of 23 people there is about a 50 percent chance that two share a birthday. Hash functions have the same effect. I cut SHA-256 down to short lengths and counted how many hashes I needed until two were the same, ${n0(B[0].n)} times for each length. With 28 bits there are more than 268 million possible outputs, but the first collision came after only about ${n0(B[3].mean)} hashes. The results follow the square-root rule. This is why SHA-256 needs 256 bits: against collisions it gives about 128 bits of strength.`);
s.addChart(pres.charts.LINE, [{ name: "Measured mean", labels: B.map((r) => r.bits + " bits"), values: B.map((r) => Math.round(r.mean)) }, { name: "Birthday-bound prediction", labels: B.map((r) => r.bits + " bits"), values: B.map((r) => Math.round(r.theory)) }],
  Object.assign(chart(), { x: 0.5, y: 1.5, w: 7.0, h: 5.3, chartColors: [C.accent1, C.accent2], lineSize: 2.5, lineDataSymbolSize: 9, showLegend: true, legendPos: "t", valAxisLogScaleBase: 10, valAxisMinVal: 100, valAxisMaxVal: 100000, catAxisTitle: "Digest length (hashes until a collision, log scale)", altText: "Measured and predicted collisions by digest length" }));
table(s, [["Bits", "Possible outputs", "Predicted", "Measured"]].concat(B.map((r) => [r.bits, n0(r.space), n0(r.theory), n0(r.mean)])), { x: 7.9, y: 1.65, w: 4.8, colW: [0.8, 1.7, 1.15, 1.15], rowH: 0.5, fontSize: 15 });
card(s, 7.9, 4.55, 4.8, 2.1);
s.addText([{ text: "The square-root rule", options: { bold: true, fontSize: 19, color: C.text2, breakLine: true } }, { text: "Four more bits give 16 times more outputs, but only about 4 times more work to find a collision.", options: { fontSize: 16 } }], T({ x: 8.15, y: 4.75, w: 4.3, h: 1.7 }));

// 11 storage
s = slide("Experiments", "Experiment 3: slow hashing buys time", `The third experiment measures the cost of one password guess on one ordinary computer. A plain SHA-256 takes under two microseconds. PBKDF2 with the recommended 600,000 rounds takes ${P.timing.pbkdf2.median.toFixed(2)} seconds, about ${slowP} times slower. For a random eight-letter password, the average search grows from ${dur(P.rows[0].sha256_years)} to about ${dur(P.rows[0].pbkdf2_years)}. Real attackers have much faster hardware, so please compare the columns and do not trust the exact years. And this only works for random passwords. A password like password1 is guessed immediately.`);
table(s, [["Random password", "SHA-256", "PBKDF2", "scrypt"]].concat(P.rows.map((r) => [r.name, dur(r.sha256_years), dur(r.pbkdf2_years), dur(r.scrypt_years)])), { x: 0.6, y: 1.65, w: 8.0, colW: [2.45, 1.75, 1.9, 1.9], rowH: 0.62, fontSize: 15 });
s.addText("Average search time on one ordinary computer, one guess at a time. Attackers with graphics cards are far faster, so compare the columns, not the exact years.", T({ x: 0.6, y: 5.1, w: 8.0, h: 0.7, fontSize: 14, italic: true, color: C.accent5 }));
s.addText("A guessable password like “password1” is not saved by any method.", T({ x: 0.6, y: 6.05, w: 8.0, h: 0.5, fontSize: 18, bold: true, color: C.accent1 }));
card(s, 9.0, 1.65, 3.7, 2.4);
s.addText(slowP + "×", T({ x: 9.1, y: 1.85, w: 3.5, h: 0.95, fontSize: 38, bold: true, color: C.accent1, align: "center", valign: "middle", fontFace: "+mj-lt" }));
s.addText("slower per guess with PBKDF2 than with plain SHA-256", T({ x: 9.25, y: 2.85, w: 3.2, h: 0.8, fontSize: 15, align: "center" }));
card(s, 9.0, 4.3, 3.7, 2.4, C.text2);
s.addText([{ text: "15+", options: { fontSize: 38, bold: true, fontFace: "+mj-lt", breakLine: true } }, { text: "characters when a password is the only factor (NIST, 2025)", options: { fontSize: 15 } }], T({ x: 9.25, y: 4.5, w: 3.2, h: 2.0, align: "center", valign: "middle", color: C.background1 }));

// 12 myths
pres.addSection({ title: "Conclusion" });
s = slide("Conclusion", "Four common misunderstandings", "These four ideas sound right but are wrong. First, encrypted does not always mean safe, because attackers may have a valid password. Second, hashing is not encryption. It has no key and no way back. Third, a fast hash is good for checking files, but bad for storing passwords. Fourth, having a security tool is not the same as being protected. Equifax had the right inspection tool, but nobody noticed that it had stopped working.");
[["“Encrypted means safe”", "Not when the attacker has a valid password or key."], ["“Hashing is encryption”", "A hash has no key and cannot be reversed."], ["“A faster hash is better”", "Good for checking files, bad for storing passwords."], ["“We have the tool, so we are covered”", "Equifax had the tool. Its certificate had expired."]].forEach(([m, r], i) => {
  const x = 0.6 + (i % 2) * 6.2, y = 1.65 + Math.floor(i / 2) * 2.55;
  card(s, x, y, 5.9, 2.25, C.background2, m);
  disc(s, x + 0.3, y + 0.35, 0.6, "✗", C.text2, 20);
  s.addText(m, T({ x: x + 1.1, y: y + 0.35, w: 4.6, h: 0.6, fontSize: 20, bold: true, color: C.text2, valign: "middle" }));
  disc(s, x + 0.3, y + 1.25, 0.6, "✓", C.accent6, 20);
  s.addText(r, T({ x: x + 1.1, y: y + 1.2, w: 4.6, h: 0.75, fontSize: 17, valign: "middle" }));
});

// 13 conclusion
s = pres.addSlide({ masterName: "DARK", sectionTitle: "Conclusion" });
s.addText("Strong mathematics needs people who check", { placeholder: "title" });
s.addText([{ text: "Cryptography keeps precise promises: the hash experiments followed the theory closely.", options: { bullet: true, breakLine: true } }, { text: "Equifax failed through a contact list, a certificate, and missing checks.", options: { bullet: true, breakLine: true } }, { text: "What we can do: password manager, multi-factor login, quick updates.", options: { bullet: true } }], { placeholder: "body", paraSpaceAfter: 10 });
shield(s, 9.1, 1.75, 1.1);
s.addNotes("To conclude: the mathematics of security works very well. My experiments followed the theory closely. But no algorithm can update a contact list, renew a certificate, or ask whether an order was carried out. That is the work of people. For us as students, three habits help the most: use a password manager, turn on multi-factor authentication, and install updates quickly. Digital trust is built by mathematics, broken by neglect, and repaired by people who check. Thank you for listening.");

// 14 references
s = slide("Conclusion", "Key references", "These are the most important sources for my presentation. The facts about the Equifax case come from the report of the U.S. Government Accountability Office and from the Federal Trade Commission. The framework and the password rules come from NIST. The complete list of twenty-one references is in my full paper, which you can open from my website. You can also try the quiz there. Thank you.");
const refs = ["Diffie, W., & Hellman, M. E. (1976). New directions in cryptography. IEEE Transactions on Information Theory, 22(6), 644–654.", "Federal Trade Commission. (2019, July 22). Equifax to pay $575 million as part of settlement [Press release].", "Kerckhoffs, A. (1883). La cryptographie militaire. Journal des sciences militaires, 9, 5–38.", "Morris, R., & Thompson, K. (1979). Password security: A case history. Communications of the ACM, 22(11), 594–597.",
  "NIST. (2024). The NIST Cybersecurity Framework (CSF) 2.0 (NIST CSWP 29).", "NIST. (2025). Digital identity guidelines: Authentication and authenticator management (SP 800-63B-4).", "Shannon, C. E. (1949). Communication theory of secrecy systems. Bell System Technical Journal, 28(4), 656–715.", "U.S. Government Accountability Office. (2018). Data protection: Actions taken by Equifax and federal agencies in response to the 2017 breach (GAO-18-559).", "Wang, X., & Yu, H. (2005). How to break MD5 and other hash functions. EUROCRYPT 2005, 19–35."];
card(s, 0.6, 1.55, 12.1, 5.2);
s.addText(refs.map((t, i) => ({ text: t, options: { bullet: { type: "number" }, breakLine: i < refs.length - 1 } })), T({ x: 0.9, y: 1.8, w: 11.5, h: 4.7, fontSize: 16, paraSpaceAfter: 9 }));

(async () => {
  const out = path.join(__dirname, "..", "docs", "Information_Security_Summary.pptx");
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("wrote", out);
})();
