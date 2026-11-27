from common import page
from pzlib import PZCSS, PZLIB

BODY = PZCSS + r"""
  <section class="panel">
    <h2><span class="tag">A2 · A3</span>Sinus rein → Sinus raus</h2>
    <p class="note">An LTI system keeps the frequency of a sine. It only multiplies the amplitude by |G(iω)| and shifts the phase by ∠G(iω). Pick a system, move ω and compare the input with the stationary output. Switch on “eingeschaltet bei t = 0” to see the full Laplace solution: Einschwingvorgang (from the system poles) + stationärer Anteil (from the input poles ± iω).</p>
    <div class="row"><span class="label">System</span><div class="seg" id="sys" role="group" aria-label="System"></div></div>
    <div class="fx" id="Gx"></div>
    <div class="row">
      <div class="slider"><span class="m">A</span><input type="range" id="A" min="0.5" max="6" step="0.5" value="4" aria-label="Amplitude A"><span class="val" id="Av"></span></div>
      <div class="slider"><span class="m">ω</span><input type="range" id="w" min="0.2" max="15" step="0.1" value="5" aria-label="Kreisfrequenz ω"><span class="val" id="wv"></span></div>
      <div class="slider"><span class="m">φ</span><input type="range" id="ph" min="-12" max="12" step="1" value="2" aria-label="Phase φ in Schritten von π/12"><span class="val" id="phv"></span></div>
    </div>
    <div class="row"><label class="chk" id="onL"><input type="checkbox" id="on"><span>eingeschaltet bei t = 0 (mit Einschwingvorgang)</span></label></div>
    <div class="fx" id="calc1"></div>
    <div class="fx" id="calc2"></div>
    <div class="fx" id="schema"></div>
    <div class="fx" id="lap"></div>
    <div class="legend" id="legT"></div>
    <div class="plotbox" id="pT"></div>
    <div class="two">
      <div><div class="legend"><span style="--c:var(--g)">|G(iω)|</span></div><div class="plotbox" id="pM"></div></div>
      <div><div class="legend"><span style="--c:var(--p)">∠G(iω) in rad</span></div><div class="plotbox" id="pP"></div></div>
    </div>
  </section>

  <section class="panel">
    <h2><span class="tag">A4 · A5</span>DT: cos(Ω n) und das Alias 2π − Ω</h2>
    <p class="note">A DT signal only exists at integer n. Adding 2π to Ω changes nothing, and cos(Ω n) = cos((2π − Ω) n). So every Ω has a twin in [0, π]: the stems of the fast oscillation (grey) lie exactly on the slow one (orange). For sin the sign flips. With sampling, Ω = 2π·f/f<sub>A</sub>, and the reconstructed tone has f′ = Ω′·f<sub>A</sub>/(2π).</p>
    <div class="row"><span class="label">Preset</span><div class="seg" id="pre2" role="group" aria-label="Preset"></div></div>
    <div class="row"><span class="label">Signal</span><div class="seg" id="fn" role="group" aria-label="cos oder sin"><button data-key="cos">cos</button><button data-key="sin">sin</button></div>
      <span class="label">Eingabe</span><div class="seg" id="mode" role="group" aria-label="Eingabe"><button data-key="om">Ω direkt</button><button data-key="fs">Abtastung f, f<sub>A</sub></button></div></div>
    <div class="row" id="rowOm">
      <div class="slider"><span class="m">Ω</span><input type="range" id="Om" min="0" max="9.42" step="0.01" value="5" aria-label="Ω"><span class="val" id="Omv"></span></div>
    </div>
    <div class="row" id="rowFs" hidden>
      <div class="slider"><span class="m">f</span><input type="range" id="f" min="10" max="400" step="10" value="150" aria-label="Frequenz f in Hz"><span class="val" id="fv"></span></div>
      <div class="slider"><span class="m">f<sub>A</sub></span><input type="range" id="fA" min="50" max="1000" step="10" value="200" aria-label="Abtastfrequenz in Hz"><span class="val" id="fAv"></span></div>
    </div>
    <div class="row">
      <div class="slider"><span class="m">A</span><input type="range" id="A2" min="0.5" max="5" step="0.5" value="1" aria-label="Amplitude"><span class="val" id="A2v"></span></div>
      <div class="slider"><span class="m">φ</span><input type="range" id="ph2" min="-12" max="12" step="1" value="0" aria-label="Phase in Schritten von π/12"><span class="val" id="ph2v"></span></div>
    </div>
    <div class="row"><label class="chk" id="gL"><input type="checkbox" id="g"><span>durch G(z) = z/(z − 0.75) schicken (Aufgabe 5)</span></label></div>
    <div class="fx" id="al1"></div>
    <div class="fx" id="al2"></div>
    <div class="fx" id="al3"></div>
    <div class="fx" id="al4"></div>
    <div class="legend" id="legD"></div>
    <div class="plotbox" id="pD"></div>
  </section>
"""

SCRIPT = PZLIB + r"""
/* ---------- CT part ---------- */
const S24 = Math.sqrt(24);
const SYS = [
  { key: "a", name: "A2a: 10/(s + 5)", K: 10, z: [], p: [[-5, 0]], A: 4, w: 5, ph: 2, on: false },
  { key: "b", name: "A2b: (s − 5)/(s + 5)", K: 1, z: [[5, 0]], p: [[-5, 0]], A: 4, w: 5, ph: 2, on: false },
  { key: "c", name: "A2c: 50/(s² + 2s + 25)", K: 50, z: [], p: [[-1, S24], [-1, -S24]], A: 4, w: 5, ph: 2, on: false },
  { key: "d", name: "A2d: s/(s + 5) (aus dem Frequenzgang)", K: 1, z: [[0, 0]], p: [[-5, 0]], A: 4, w: 5, ph: 2, on: false },
  { key: "e", name: "A3: 2/(s + 2), x = sin(2t)·σ(t)", K: 2, z: [], p: [[-2, 0]], A: 1, w: 2, ph: 0, on: true },
];
let sk = 0;
SYS.forEach((s, i) => { const b = document.createElement("button"); b.className = "mini"; b.textContent = s.name; b.dataset.key = String(i); b.addEventListener("click", () => pick(i)); $("sys").appendChild(b); });
function pick(i) { sk = i; const s = SYS[i]; $("A").value = s.A; $("w").value = s.w; $("ph").value = s.ph; $("on").checked = s.on; render1(); }
const phTxt = (k) => (k === 0 ? "0" : npi((k * Math.PI) / 12));
const wrapPi = (a) => { let x = a; while (x > Math.PI + 1e-12) x -= 2 * Math.PI; while (x <= -Math.PI + 1e-12) x += 2 * Math.PI; return x; };
function Gtext(s) {
  const top = (Math.abs(s.K - 1) > 1e-12 || !s.z.length ? nfrac(s.K) : "") + (s.z.length ? (Math.abs(s.K - 1) > 1e-12 ? "·" : "") + ftext(s.z, "s") : "");
  return "G(s) = " + fracHTML(top, ptext(preal(pfromRoots(s.p)), "s"));
}
const cnum = (c) => Math.abs(c[1]) < 1e-12 ? nfrac(c[0], 4) : nfrac(c[0], 4) + (c[1] < 0 ? " − " : " + ") + (Math.abs(Math.abs(c[1]) - 1) < 1e-9 ? "" : nfrac(Math.abs(c[1]), 4)) + "i";
function render1() {
  pressGroup($("sys"), String(sk)); const s = SYS[sk];
  const A = parseFloat($("A").value), w = parseFloat($("w").value), k = parseInt($("ph").value, 10), ph = (k * Math.PI) / 12, on = $("on").checked;
  $("Av").textContent = "A = " + A; $("wv").textContent = "ω = " + w; $("phv").textContent = "φ = " + phTxt(k);
  $("onL").classList.toggle("on", on);
  $("Gx").innerHTML = Gtext(s);
  const Gw = ratEval(s.K, s.z, s.p, [0, w]), mag = cabs(Gw), ang = carg(Gw);
  const out = wrapPi(ph + ang);
  // angle by numerator/denominator factors (quadrant rule)
  let q = "";
  const parts = [];
  s.z.forEach((z) => { const v = csub([0, w], z); parts.push({ v, s: +1 }); });
  s.p.forEach((p) => { const v = csub([0, w], p); parts.push({ v, s: -1 }); });
  const neg = parts.filter((o) => o.v[0] < -1e-12);
  if (neg.length) q = ` <span class="note">(a factor with real part &lt; 0: arctan + π!)</span>`;
  $("calc1").innerHTML = `s = iω = ${nfrac(w)}i: &nbsp; G(${nfrac(w)}i) = ${cnum(Gw)}`;
  $("calc2").innerHTML = `|G(iω)| = <b>${nfrac(mag, 4)}</b>, &nbsp; ∠G(iω) = <b>${npi(ang)}</b>${/π/.test(npi(ang)) ? " ≈ " + nfrac(ang, 4) : ""}${q}`;
  $("schema").innerHTML = `y(t) = A·|G|·sin(ωt + φ + ∠G) = <span class="box">${sig2(A * mag)}</span>·sin(<span class="box">${sig2(w)}</span>·t + <span class="box">${sig2(out)}</span>) <span class="note">exact: ${nfrac(A * mag, 4)}, phase ${nfrac(out, 4)}</span>`;
  // Laplace solution of the switched-on sine
  const num = pmul(pscale(pfromRoots(s.z), s.K), [[A * w * Math.cos(ph), 0], [A * Math.sin(ph), 0]]);
  const poles = s.p.concat([[0, w], [0, -w]]);
  const gr = residues(num, poles);
  const isIn = (g) => Math.abs(g.p[0]) < 1e-9 && Math.abs(Math.abs(g.p[1]) - w) < 1e-9;
  const tr = gr.filter((g) => !isIn(g)), sta = gr.filter(isIn);
  const stable = s.p.every((p) => p[0] < -1e-9);
  $("lap").innerHTML = on ? `Laplace: y(t) = [ <span style="color:var(--x)">${termsText(tr, "s")}</span> ] + [ <span style="color:var(--y)">${termsText(sta, "s")}</span> ] for t ≥ 0 <span class="note">(Einschwingvorgang + stationärer Anteil)</span>` : "";
  const per = (2 * Math.PI) / w, slow = Math.min(...s.p.map((p) => -p[0]));
  const tmax = Math.min(30, Math.max(3 * per, on ? 5 / slow : 0, 3));
  const dt = tmax / 700;
  const xin = (t) => A * Math.sin(w * t + ph), ys = (t) => A * mag * Math.sin(w * t + out);
  const ser = [
    { kind: "line", pts: sample(on ? (t) => (t < 0 ? 0 : xin(t)) : xin, on ? -0.05 * tmax : 0, tmax, dt, 1e9), color: "--muted", w: 1.6 },
    { kind: "line", pts: sample(ys, 0, tmax, dt, 1e9), color: "--y", w: 2, dash: on ? "5 4" : "" },
  ];
  if (on) ser.push({ kind: "line", pts: sample((t) => (t < 0 ? 0 : ilaplace(gr, t)), -0.05 * tmax, tmax, dt, 1e9), color: "--g", w: 2.4 });
  $("legT").innerHTML = `<span style="--c:var(--muted)">x(t) = ${nfrac(A)}·sin(${nfrac(w)}t${k ? (k > 0 ? " + " : " − ") + phTxt(Math.abs(k)) : ""})</span><span class="${on ? "dash" : ""}" style="--c:var(--y)">stationärer Anteil</span>` + (on ? `<span style="--c:var(--g)">y(t) mit Einschwingvorgang</span>` : "");
  plot($("pT"), { x: [on ? -0.05 * tmax : 0, tmax], h: 230, xlabel: "t", series: ser, aria: "x(t) und y(t)" });
  const W = 15, ws = []; for (let v = 0.02; v <= W; v += 0.03) ws.push(v);
  const Gm = (v) => cabs(ratEval(s.K, s.z, s.p, [0, v]));
  let pa = 0, prev = null; const ph_ = [];
  ws.forEach((v) => { let a = carg(ratEval(s.K, s.z, s.p, [0, v])); if (prev !== null) { while (a - prev > Math.PI) a -= 2 * Math.PI; while (a - prev < -Math.PI) a += 2 * Math.PI; } prev = a; ph_.push([v, a]); });
  const shift = Math.round(((ph_.find((q) => q[0] >= w - 0.015) || ph_[ph_.length - 1])[1] - ang) / (2 * Math.PI));
  plot($("pM"), { x: [0, W], h: 190, xlabel: "ω", series: [{ kind: "line", pts: ws.map((v) => [v, Gm(v)]), color: "--g", w: 2 }], dots: [{ x: w, y: mag, color: "--g", label: nfrac(mag, 3) }], vlines: [{ x: w, color: "--muted" }] });
  plot($("pP"), { x: [0, W], h: 190, xlabel: "ω", series: [{ kind: "line", pts: ph_.map((q) => [q[0], q[1] - shift * 2 * Math.PI]), color: "--p", w: 2 }], dots: [{ x: w, y: ang, color: "--p", label: nfrac(ang, 3) }], vlines: [{ x: w, color: "--muted" }] });
}
["A", "w", "ph"].forEach((id) => $(id).addEventListener("input", render1));
$("on").addEventListener("change", render1);

/* ---------- DT part ---------- */
const PRE2 = [
  { name: "A4a cos(5n)", fn: "cos", mode: "om", Om: 5, A: 1, k: 0, g: false },
  { name: "A4b sin(4n)", fn: "sin", mode: "om", Om: 4, A: 1, k: 0, g: false },
  { name: "A4b 3cos(2.5πn)", fn: "cos", mode: "om", Om: 2.5 * Math.PI, A: 3, k: 0, g: false },
  { name: "A4c 150 Hz, f_A = 200 Hz", fn: "cos", mode: "fs", f: 150, fA: 200, A: 1, k: 0, g: false },
  { name: "A4d f_A = 400 Hz", fn: "cos", mode: "fs", f: 150, fA: 400, A: 1, k: 0, g: false },
  { name: "A5c 2cos(π/2·n + π/3)", fn: "cos", mode: "om", Om: Math.PI / 2, A: 2, k: 4, g: true },
  { name: "A5d 3(−1)ⁿ", fn: "cos", mode: "om", Om: Math.PI, A: 3, k: 0, g: true },
  { name: "A5e 5sin(πn)", fn: "sin", mode: "om", Om: Math.PI, A: 5, k: 0, g: true },
  { name: "A5e 2cos(1.5πn)", fn: "cos", mode: "om", Om: 1.5 * Math.PI, A: 2, k: 0, g: true },
];
let fn = "cos", mode = "om", Omv = 5, c2 = 0;
presetButtons($("pre2"), PRE2, (i) => {
  const p = PRE2[i]; c2 = i; fn = p.fn; mode = p.mode; Omv = p.Om ?? Omv; $("Om").value = Omv; if (p.f) { $("f").value = p.f; $("fA").value = p.fA; }
  $("A2").value = p.A; $("ph2").value = p.k; $("g").checked = p.g; render2();
});
[...$("fn").children].forEach((b) => b.addEventListener("click", () => { fn = b.dataset.key; c2 = -1; render2(); }));
[...$("mode").children].forEach((b) => b.addEventListener("click", () => { mode = b.dataset.key; c2 = -1; render2(); }));
$("Om").addEventListener("input", () => { Omv = parseFloat($("Om").value); c2 = -1; render2(); });
["f", "fA", "A2", "ph2"].forEach((id) => $(id).addEventListener("input", () => { c2 = -1; render2(); }));
$("g").addEventListener("change", render2);
const Gz = (Om) => { const z = [Math.cos(Om), Math.sin(Om)]; return cdiv(z, csub(z, [0.75, 0])); };
function sigTxt(A, f, Om, ph, v) {
  const a = Math.abs(A) < 1e-12 ? "0" : (A < 0 ? MINUS : "") + (Math.abs(Math.abs(A) - 1) < 1e-9 ? "" : nfrac(Math.abs(A), 4) + "·");
  if (a === "0") return "0";
  const o = npi(Om); const oo = /π/.test(o) ? o + "·" : o === "1" ? "" : o;
  const q = (ph * 12) / Math.PI, pt = Math.abs(q - Math.round(q)) < 1e-9 ? npi(Math.abs(ph)) : Math.abs(ph).toFixed(2);
  return `${a}${f}(${oo}${v}${Math.abs(ph) < 1e-9 ? "" : (ph > 0 ? " + " : " − ") + pt})`;
}
function omExpr(Om, r) {
  const k = Math.round((Om - r) / (2 * Math.PI)), O = /π/.test(npi(Om)) ? npi(Om) : nfrac(Om, 4);
  if (r > Math.PI + 1e-12) return `${k + 1 === 1 ? "" : k + 1}2π − ${O}`;
  return k ? `${O} − ${k === 1 ? "" : k}2π` : "Ω";
}
function render2() {
  pressGroup($("fn"), fn); pressGroup($("mode"), mode); pressGroup($("pre2"), String(c2));
  $("rowOm").hidden = mode !== "om"; $("rowFs").hidden = mode !== "fs";
  const A = parseFloat($("A2").value), k = parseInt($("ph2").value, 10), ph = (k * Math.PI) / 12, useG = $("g").checked;
  $("gL").classList.toggle("on", useG);
  let Om = Omv; const f = parseFloat($("f").value), fA = parseFloat($("fA").value);
  if (mode === "fs") Om = (2 * Math.PI * f) / fA;
  $("Omv").textContent = "Ω = " + nfrac(Om, 3) + (/π/.test(npi(Om)) ? " = " + npi(Om) : "");
  $("fv").textContent = "f = " + f + " Hz"; $("fAv").textContent = "f_A = " + fA + " Hz";
  $("A2v").textContent = "A = " + A; $("ph2v").textContent = "φ = " + phTxt(k);
  // alias into [0, π]
  const r = ((Om % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI);
  let Oa = r, pa = ph, sg = 1;
  if (r > Math.PI + 1e-12) { Oa = 2 * Math.PI - r; pa = -ph; if (fn === "sin") sg = -1; }
  const xf = (t) => A * (fn === "cos" ? Math.cos(Om * t + ph) : Math.sin(Om * t + ph));
  const xa = (t) => sg * A * (fn === "cos" ? Math.cos(Oa * t + pa) : Math.sin(Oa * t + pa));
  const N = 20, ns = []; for (let n = 0; n <= N; n++) ns.push(n);
  const zeroSig = ns.every((n) => Math.abs(xf(n)) < 1e-9);
  $("al1").innerHTML = `x[n] = ${sigTxt(A, fn, Om, ph, "n")} = ${zeroSig ? "<b>0</b> for every n" : sigTxt(sg * A, fn, Oa, pa, "n")} <span class="note">Ω′ = ${omExpr(Om, r)} = ${nfrac(Oa, 4)}${/π/.test(npi(Oa)) ? " = " + npi(Oa) : ""} ∈ [0, π]</span>`;
  if (mode === "fs") {
    const fp = (Oa * fA) / (2 * Math.PI), ok = fA >= 2 * f;
    $("al2").innerHTML = `Ω = 2π·${f}/${fA} = ${npi(Om)} → reconstructed tone f′ = Ω′·f<sub>A</sub>/(2π) = <b>${nfrac(fp, 2)} Hz</b> &nbsp; ${ok ? `<span class="pill ok">Nyquist ok: f<sub>A</sub> ≥ 2f = ${2 * f} Hz</span>` : `<span class="pill bad">Aliasing: f<sub>A</sub> = ${fA} Hz &lt; 2f = ${2 * f} Hz</span>`}`;
  } else $("al2").innerHTML = "";
  const ser = [
    { kind: "line", pts: sample(xf, -0.5, N + 0.5, 0.01, 1e9), color: "--muted", w: 1, op: 0.55 },
    { kind: "line", pts: sample(xa, -0.5, N + 0.5, 0.02, 1e9), color: "--g", w: 2, dash: "6 4" },
    { kind: "stem", pts: ns.map((n) => [n, xf(n)]), color: "--x" },
  ];
  let leg = `<span style="--c:var(--x)">x[n]</span><span style="--c:var(--muted)">${sigTxt(A, fn, Om, ph, "t")}</span><span class="dash" style="--c:var(--g)">Alias ${sigTxt(sg * A, fn, Oa, pa, "t")}</span>`;
  if (useG) {
    const G = Gz(Om), m = cabs(G), a = carg(G), Ga = Gz(Oa), aa = carg(Ga);
    const yv = (n) => A * m * (fn === "cos" ? Math.cos(Om * n + ph + a) : Math.sin(Om * n + ph + a));
    ser.push({ kind: "stem", pts: ns.map((n) => [n + 0.18, yv(n)]), color: "--y", r: 3.5 });
    leg += `<span style="--c:var(--y)">y[n] (stationär)</span>`;
    $("al3").innerHTML = `G(e<sup>iΩ</sup>) = ${cnum(G)}: |G| = <b>${nfrac(m, 4)}</b>, ∠G = <b>${nfrac(a, 4)}</b> `;
    $("al4").innerHTML = `y[n] = ${zeroSig ? "<b>0</b> (the input is already 0 at every sample)" : sigTxt(A * m, fn, Om, ph + a, "n") + " = " + sigTxt(sg * A * cabs(Ga), fn, Oa, pa + aa, "n") + ` &nbsp; <span class="note">Lösungsschema (Ω′ form):</span> <span class="box">${sig2(sg * A * m)}</span>·${fn}(<span class="box">${sig2(Oa)}</span>·n + <span class="box">${sig2(wrapPi(pa + aa))}</span>)`}`;
  } else { $("al3").innerHTML = ""; $("al4").innerHTML = ""; }
  $("legD").innerHTML = leg;
  plot($("pD"), { x: [-0.6, N + 0.6], xint: true, y: [-Math.max(A, useG ? A * cabs(Gz(Om)) : 0) * 1.25 - 0.1, Math.max(A, useG ? A * cabs(Gz(Om)) : 0) * 1.25 + 0.1], h: 230, xlabel: "n", series: ser, aria: "x[n] und Alias" });
}
onRedraw(() => { render1(); render2(); });
pick(0); $("pre2").children[0].click();
"""

HTML = page("Frequenzantwort: Sinus rein, Sinus raus",
            "Frequenzantwort: Sinus rein, Sinus raus",
            "Kap. 9 Übungsklausur, Aufgaben 2–5, interactive: amplitude and phase of the sine response from |G(iω)| and ∠G(iω), "
            "Einschwingvorgang vs. stationärer Anteil, and aliasing of DT oscillations (Folie 228–245, ÜB 9).",
            BODY, SCRIPT, crumb="Signale &amp; Systeme · Kap. 9")
