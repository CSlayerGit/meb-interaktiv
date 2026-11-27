from common import page
from pzlib import PZCSS, PZLIB

BODY = PZCSS + r"""
  <section class="panel">
    <h2><span class="tag">A2 · A3</span>Diskretisierung: CT-Pol → z-Ebene</h2>
    <p class="note">Each method replaces s by a function of z and T. A CT pole s<sub>k</sub> becomes z = 1 + s<sub>k</sub>T (Vorwärts), z = 1/(1 − s<sub>k</sub>T) (Rückwärts) or z = (2 + s<sub>k</sub>T)/(2 − s<sub>k</sub>T) (Trapez). Slide T and watch the DT poles travel along the dotted paths: Vorwärts leaves the unit circle when T is too large, Rückwärts and Trapez stay inside for every T. You can also drag the CT poles in the s-plane.</p>
    <div class="row"><span class="label">System</span><div class="seg" id="pre" role="group" aria-label="System"></div></div>
    <div class="fx" id="Gs"></div>
    <div class="row">
      <div class="slider"><span class="m">T</span><input type="range" id="T" min="0.01" max="1.2" step="0.01" value="0.25" aria-label="Schrittweite T"><span class="val" id="Tv"></span></div>
      <div class="seg" id="Tq" role="group" aria-label="T-Werte aus der Aufgabe"></div>
    </div>
    <div class="row"><span class="label">Methode</span><div class="seg" id="meth"></div>
      <label class="chk" id="exL"><input type="checkbox" id="ex"><span>e<sup>sT</sup> (exakt abgetastet)</span></label></div>
    <div class="two">
      <div><div class="note" style="margin-bottom:4px">s-Ebene (CT)</div><div id="ps"></div>
        <div class="legend" style="margin-top:4px"><span style="--c:var(--fg)">CT-Pol × / -Nullstelle ○ (ziehen)</span></div></div>
      <div><div class="note" style="margin-bottom:4px">z-Ebene (DT) mit Einheitskreis</div><div id="pz"></div>
        <div class="legend" id="legZ" style="margin-top:4px"></div></div>
    </div>
    <div class="tablewrap"><table id="tab"></table></div>
    <p class="note" id="tmax"></p>
    <h2 style="margin-top:4px">Sprungantworten</h2>
    <div class="legend" id="legS"></div>
    <div class="plotbox" id="pst"></div>
    <p class="note">All three methods map s = 0 to z = 1, so G(z = 1) = G(s = 0): the Endwert of the step response is the same as in CT (if the DT system is stable).</p>
  </section>
"""

SCRIPT = PZLIB + r"""
const SYSTEMS = [
  { name: "A2: 0.25ẏ + y = 2x  →  G(s) = 8/(s + 4)", K: 8, items: [{ t: "p", re: -4, im: 0, pair: false }], T: 0.25, Tq: [0.1, 0.25, 0.45, 0.5, 0.6], view: [-5, 1, -2.6, 2.6], on: ["v", "r", "t"] },
  { name: "A3: G(s) = 5(s + 1)/(s² + 2s + 5)", K: 5, items: [{ t: "p", re: -1, im: 2, pair: true }, { t: "z", re: -1, im: 0, pair: false }], T: 0.5, Tq: [0.4, 0.5, 1], view: [-4, 1.5, -3, 3], on: ["v", "t"] },
];
const METH = [
  { k: "v", name: "Vorwärts", color: "--g", map: (s, T) => cadd([1, 0], cscale(s, T)), sub: (T) => ({ a: [[-1, 0], [1, 0]], b: [[T, 0]] }), zero: null },
  { k: "r", name: "Rückwärts", color: "--p", map: (s, T) => cdiv([1, 0], csub([1, 0], cscale(s, T))), sub: (T) => ({ a: [[-1, 0], [1, 0]], b: [[0, 0], [T, 0]] }), zero: [0, 0] },
  { k: "t", name: "Trapez", color: "--y", map: (s, T) => cdiv(cadd([2, 0], cscale(s, T)), csub([2, 0], cscale(s, T))), sub: (T) => ({ a: [[-2, 0], [2, 0]], b: [[T, 0], [T, 0]] }), zero: [-1, 0] },
];
let K = 8, on = new Set(["v", "r", "t"]), cur = 0;
const stS = { kind: "s", view: [-5, 1, -2.6, 2.6], items: [], sel: null, snap: 0.1, maxH: 280, pcolor: "--fg", zcolor: "--fg", onChange: (w) => { if (w === "drag") cur = -1; render(); } };
const stZ = { kind: "z", view: [-2.4, 2.4, -2.2, 2.2], items: [], readonly: true, maxH: 280, extra: [], paths: [] };
const planeS = makePlane($("ps"), stS), planeZ = makePlane($("pz"), stZ);
presetButtons($("pre"), SYSTEMS, (i) => load(i));
METH.forEach((m) => { const l = document.createElement("label"); l.className = "chk"; l.innerHTML = `<input type="checkbox" data-k="${m.k}"><span style="color:var(${m.color});font-weight:600">${m.name}</span>`;
  l.querySelector("input").addEventListener("change", (e) => { if (e.target.checked) on.add(m.k); else on.delete(m.k); render(); }); $("meth").appendChild(l); });
$("T").addEventListener("input", render); $("ex").addEventListener("change", render);
function load(i) {
  const s = SYSTEMS[i]; cur = i; K = s.K; stS.items = s.items.map((o) => Object.assign({}, o)); stS.view = s.view.slice(); stS.sel = null;
  $("T").value = s.T; on = new Set(s.on);
  $("Tq").innerHTML = ""; s.Tq.forEach((t) => { const b = document.createElement("button"); b.className = "mini"; b.textContent = "T = " + t; b.addEventListener("click", () => { $("T").value = t; render(); }); $("Tq").appendChild(b); });
  render();
}
// G(z) coefficients (ascending, real) for a method: substitute s = a(z)/b(z), multiply by b^n
function gz(m, T, zeros, poles) {
  const { a, b } = m.sub(T), n = poles.length;
  const N = pscale(pfromRoots(zeros), K), D = pfromRoots(poles);
  const mk = (P) => { let r = [[0, 0]]; P.forEach((c, k) => { r = padd(r, pscale(pmul(ppow(a, k), ppow(b, n - k)), c)); }); return preal(r); };
  const num = mk(N), den = mk(D);
  while (den.length > 1 && Math.abs(den[den.length - 1]) < 1e-14) den.pop();
  const d = den.length - 1, lead = den[d];
  // y[n] = sum_k A_k y[n-k] + sum_k B_k x[n-k]
  const A = [], B = [];
  for (let k = 1; k <= d; k++) A.push(-den[d - k] / lead);
  for (let k = 0; k <= d; k++) B.push((num[d - k] || 0) / lead);
  return { A, B, num, den };
}
function stepDT(A, B, N) { const y = []; for (let n = 0; n < N; n++) { let v = 0; B.forEach((b, k) => { if (n - k >= 0) v += b; }); A.forEach((a, k) => { if (n - k - 1 >= 0) v += a * y[n - k - 1]; }); y.push(v); } return y; }
function deText(A, B) {
  let s = "y[n] = "; const parts = [];
  A.forEach((a, k) => parts.push(`<span class="box">${nfrac(a, 4)}</span>·y[n−${k + 1}]`));
  B.forEach((b, k) => parts.push(`<span class="box">${nfrac(b, 4)}</span>·x[n${k ? "−" + k : ""}]`));
  return s + parts.join(" + ");
}
function render() {
  pressGroup($("pre"), String(cur));
  const T = parseFloat($("T").value); $("Tv").textContent = "T = " + T.toFixed(2);
  document.querySelectorAll("#meth input").forEach((i) => { i.checked = on.has(i.dataset.k); i.parentElement.classList.toggle("on", i.checked); });
  $("exL").classList.toggle("on", $("ex").checked);
  const zeros = expandItems(stS.items, "z"), poles = expandItems(stS.items, "p");
  const top = (Math.abs(K - 1) > 1e-12 || !zeros.length ? nfrac(K) : "") + (zeros.length ? (Math.abs(K - 1) > 1e-12 ? "·" : "") + ftext(zeros, "s") : "");
  $("Gs").innerHTML = "G(s) = " + fracHTML(top, ptext(preal(pfromRoots(poles)), "s")) + ` &nbsp; <span class="note">CT-Pole: ${poles.filter((p) => p[1] >= -1e-9).map((p) => nfrac(p[0]) + (Math.abs(p[1]) > 1e-9 ? " ± " + nfrac(p[1]) + "i" : "")).join(", ")} → ${poles.every((p) => p[0] < -1e-9) ? "stabil" : "nicht stabil"}</span>`;
  // z-plane content
  stZ.extra = []; stZ.paths = [];
  const Ts = []; for (let t = 0.002; t <= 1.2001; t += 0.01) Ts.push(t);
  let rows = `<thead><tr><th>Methode</th><th style="text-align:left">Pole z</th><th>max |z|</th><th style="text-align:left">stabil?</th></tr></thead><tbody>`;
  const ser = []; const leg = [];
  const gS = residues(pscale(pfromRoots(zeros), K), poles.concat([[0, 0]]));
  const re = poles.map((p) => p[0]); const slow = Math.min(...re.filter((r) => r < -1e-9).map((r) => -r));
  const tmax = isFinite(slow) ? Math.min(12, Math.max(2, 6 / slow)) : 6;
  const hCT = sample((t) => ilaplace(gS, t), 0, tmax, tmax / 400, 1e9);
  const vals = hCT.map((p) => p[1]); const lo = Math.min(0, ...vals), hi = Math.max(...vals), span = Math.max(0.5, hi - lo);
  ser.push({ kind: "line", pts: hCT, color: "--muted", w: 2.4 });
  leg.push(`<span style="--c:var(--muted)">h(t) kontinuierlich</span>`);
  METH.forEach((m, mi) => {
    if (!on.has(m.k)) return;
    const zp = poles.map((p) => m.map(p, T)), zz = zeros.map((p) => m.map(p, T));
    if (m.zero) for (let i = 0; i < poles.length - zeros.length; i++) zz.push(m.zero.slice());
    zp.forEach((z) => stZ.extra.push({ re: z[0], im: z[1], t: "p", color: m.color }));
    zz.forEach((z) => stZ.extra.push({ re: z[0], im: z[1], t: "z", color: m.color }));
    poles.forEach((p) => stZ.paths.push({ pts: Ts.map((t) => m.map(p, t)), color: m.color }));
    const mx = Math.max(...zp.map(cabs)), stab = mx < 1 - 1e-9;
    const g = gz(m, T, zeros, poles);
    rows += `<tr><td style="color:var(${m.color});font-style:normal;font-weight:600">${m.name}</td><td style="text-align:left">${zp.filter((z) => z[1] >= -1e-9).map((z) => nfrac(z[0], 4) + (Math.abs(z[1]) > 1e-9 ? " ± " + nfrac(z[1], 4) + "i" : "")).join(", ")}</td><td>${nfrac(mx, 4)}</td><td style="text-align:left">${stab ? '<span class="pill ok">stabil</span>' : '<span class="pill bad">' + (Math.abs(mx - 1) < 1e-9 ? "grenzstabil" : "instabil") + "</span>"}</td></tr><tr><td></td><td colspan="3" style="text-align:left;font-family:var(--font-math);font-style:normal;color:var(--fg)">${deText(g.A, g.B)}</td></tr>`;
    const N = Math.min(400, Math.floor(tmax / T) + 1); const y = stepDT(g.A, g.B, N);
    const clip = (v) => Math.max(lo - 0.6 * span, Math.min(hi + 0.6 * span, v));
    ser.push({ kind: "stem", pts: y.map((v, n) => [n * T + (mi - 1) * Math.min(0.012 * tmax, T * 0.2), clip(v)]), color: m.color, r: N > 60 ? 2 : 3.5, w: 1.2 });
    leg.push(`<span style="--c:var(${m.color})">${m.name} y[n] bei t = nT</span>`);
  });
  if ($("ex").checked) poles.forEach((p) => { const z = cexp(cscale(p, T)); stZ.extra.push({ re: z[0], im: z[1], t: "p", color: "--muted" }); });
  rows += "</tbody>"; $("tab").innerHTML = rows;
  const st = poles.every((p) => p[0] < -1e-9);
  const tm = st ? Math.min(...poles.map((p) => (-2 * p[0]) / (p[0] * p[0] + p[1] * p[1]))) : NaN;
  const G0 = ratEval(K, zeros, poles, [0, 0])[0];
  $("tmax").innerHTML = st ? `Vorwärts stable iff |1 + s<sub>k</sub>T| &lt; 1 for every pole ⇔ T &lt; −2·Re(s<sub>k</sub>)/|s<sub>k</sub>|² ⇒ <b>T<sub>max</sub> = ${nfrac(tm, 4)}</b> (now T = ${T.toFixed(2)}: ${T < tm - 1e-9 ? "stabil" : Math.abs(T - tm) < 1e-9 ? "grenzstabil, Pol auf dem Einheitskreis" : "instabil"}). Endwert G(s = 0) = G(z = 1) = <b>${nfrac(G0, 4)}</b>.` : "The CT system itself is not stable.";
  $("legZ").innerHTML = METH.filter((m) => on.has(m.k)).map((m) => `<span style="--c:var(${m.color})">${m.name}</span>`).join("") + ($("ex").checked ? `<span style="--c:var(--muted)">e<sup>sT</sup></span>` : "") + `<span class="dash" style="--c:var(--muted)">Pfad für 0 &lt; T ≤ 1.2</span>`;
  planeS.draw(); planeZ.draw();
  $("legS").innerHTML = leg.join("");
  plot($("pst"), { x: [0, tmax], y: [lo - 0.6 * span, hi + 0.6 * span], h: 250, xlabel: "t", series: ser, aria: "Sprungantworten" });
}
onRedraw(render);
load(0);
"""

HTML = page("Diskretisierung: Vorwärts, Rückwärts, Trapez",
            "Diskretisierung: Vorwärts, Rückwärts, Trapez",
            "Kap. 11 Übungsklausur, Aufgaben 2–3, interactive: slide the Schrittweite T and see where the CT poles land in the z-plane "
            "for Vorwärts-Rechteck, Rückwärts-Rechteck and Trapezregel, the resulting Differenzengleichung and the step responses (Folie 280–294, ÜB 11).",
            BODY, SCRIPT, crumb="Signale &amp; Systeme · Kap. 11")
