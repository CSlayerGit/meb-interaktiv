from common import page
from pzlib import PZCSS, PZLIB

BODY = PZCSS + r"""
  <section class="panel">
    <h2><span class="tag">A2 · A3 · A4 · A5</span>Pol-Nullstellen-Diagramm → Zeitfunktion</h2>
    <p class="note">Drag a pole (×) or zero (○) in the s-plane. A complex pair moves together with its mirror image; drop a pair onto the real axis and it becomes a double pole. The shaded half-plane is Re(s) &lt; 0. The page does the Partialbruchzerlegung for you and shows the time function, the Anfangswert and whether the Endwertsatz is zulässig.</p>
    <div class="row"><span class="label">Preset</span><div class="seg" id="pre" role="group" aria-label="Preset"></div></div>
    <div class="row"><span class="label">Ansicht</span><div class="seg" id="view" role="group" aria-label="Ansicht">
      <button data-key="sig">Signal f(t) = ℒ⁻¹{F(s)}</button><button data-key="sys">System: g(t) und Sprungantwort h(t)</button></div></div>
    <div class="two">
      <div>
        <div id="plane"></div>
        <div class="legend" style="margin-top:4px"><span style="--c:var(--g)">Pol ×</span><span style="--c:var(--x)">Nullstelle ○</span><span style="--c:var(--win)">Re(s) &lt; 0</span></div>
        <div id="ed" style="margin-top:8px"></div>
      </div>
      <div style="display:flex;flex-direction:column;gap:10px;min-width:0">
        <div class="row"><span class="label">Faktor K</span><input type="number" id="K" step="0.5" value="1" aria-label="Faktor K"></div>
        <dl class="facts" id="facts"></dl>
        <p class="note" id="warn" role="status"></p>
      </div>
    </div>
    <div class="fx" id="Fx"></div>
    <div class="fx" id="ft"></div>
    <div class="fx" id="ht"></div>
    <div class="legend" id="leg"></div>
    <div class="plotbox" id="pt"></div>
  </section>

  <section class="panel">
    <h2>Pole position ↔ signal shape (ÜB 7 A7)</h2>
    <div class="tablewrap"><table>
      <thead><tr><th>Pol(e)</th><th style="text-align:left">Zeitfunktion</th><th style="text-align:left">Endwertsatz</th></tr></thead>
      <tbody>
        <tr><td>p &lt; 0 reell</td><td style="text-align:left">e<sup>pt</sup> klingt ab</td><td style="text-align:left">ok</td></tr>
        <tr><td>p &gt; 0 reell</td><td style="text-align:left">e<sup>pt</sup> wächst</td><td style="text-align:left">nicht zulässig</td></tr>
        <tr><td>p = 0 einfach</td><td style="text-align:left">Konstante (Sprung)</td><td style="text-align:left">ok (die einzige Ausnahme)</td></tr>
        <tr><td>p = 0 doppelt</td><td style="text-align:left">Rampe t</td><td style="text-align:left">nicht zulässig</td></tr>
        <tr><td>Doppelpol p</td><td style="text-align:left">extra Faktor t: t·e<sup>pt</sup></td><td style="text-align:left">ok, falls p &lt; 0</td></tr>
        <tr><td>a ± bi</td><td style="text-align:left">e<sup>at</sup>·(Schwingung mit ω = b)</td><td style="text-align:left">ok nur für a &lt; 0</td></tr>
        <tr><td>± bi</td><td style="text-align:left">Dauerschwingung</td><td style="text-align:left">nicht zulässig</td></tr>
      </tbody></table></div>
    <p class="note">Zeros do not change the poles: they only change the weights and the mix of cos and sin (try A5 Diagramm 4 vs. (A): same poles, zero at −3 vs. −1). The Anfangswert is f(0⁺) = lim<sub>s→∞</sub> s·F(s): with one more pole than zeros it is K, with two or more it is 0.</p>
  </section>
"""

SCRIPT = PZLIB + r"""
const P = (re) => ({ t: "p", re, im: 0, pair: false });
const PP = (re, im) => ({ t: "p", re, im, pair: true });
const Z = (re) => ({ t: "z", re, im: 0, pair: false });
const ZP = (re, im) => ({ t: "z", re, im, pair: true });
const PRESETS = [
  { name: "A5 Diagramm 1", K: 1, items: [P(2)], view: "sig", note: "F = 1/(s − 2) → (E) e^{2t}" },
  { name: "A5 Diagramm 2", K: 1, items: [PP(0, 2), Z(0)], view: "sig", note: "(D) cos(2t): the zero at 0 marks the cosine" },
  { name: "A5 Diagramm 3", K: 1, items: [P(-1), P(-1)], view: "sig", note: "(B) t·e^{−t}" },
  { name: "A5 Diagramm 4", K: 1, items: [PP(-1, 2), Z(-3)], view: "sig", note: "(G)" },
  { name: "A5 (A) e⁻ᵗ·cos 2t", K: 1, items: [PP(-1, 2), Z(-1)], view: "sig", note: "distractor (A)" },
  { name: "A5 (F) sin 2t", K: 2, items: [PP(0, 2)], view: "sig", note: "distractor (F): no zero" },
  { name: "A2b", K: 2, items: [PP(-3, 2), Z(-3.5)], view: "sig" },
  { name: "A2c", K: 1, items: [P(0), P(-1), P(-1), Z(-5)], view: "sig" },
  { name: "A3 G(s)", K: 8, items: [P(-1), P(-4)], view: "sys" },
  { name: "A4a G₁(s)", K: 6, items: [P(-2)], view: "sys" },
  { name: "A4b G = G₁·1/s", K: 6, items: [P(0), P(-2)], view: "sys" },
];
const st = { kind: "s", view: [-5.5, 3.5, -3.6, 3.6], items: [], sel: null, snap: 0.1, maxH: 340, onChange: (why) => render(why) };
let K = 1, view = "sig", cur = 0;
const plane = makePlane($("plane"), st);
const ed = makeEditor($("ed"), st, { maxPoles: 5, strict: true, defaults: { p: [-1, 0], pp: [-1, 1], z: [-2, 0], zp: [-2, 1] }, warn: (m) => { $("warn").textContent = m; } });
presetButtons($("pre"), PRESETS, (i) => load(i));
[...$("view").children].forEach((b) => b.addEventListener("click", () => { view = b.dataset.key; render(); }));
$("K").addEventListener("input", () => { const v = parseFloat($("K").value); if (isFinite(v) && v !== 0) { K = v; cur = -1; render(); } });
function load(i) { const p = PRESETS[i]; cur = i; K = p.K; view = p.view; st.items = p.items.map((o) => Object.assign({}, o)); st.sel = null; $("K").value = K; $("warn").textContent = ""; render(); }

function ews(poles) { // Zulässigkeit of the Endwertsatz for F with these poles
  const at0 = poles.filter((p) => cabs(p) < 1e-9).length;
  if (poles.some((p) => p[0] > 1e-9)) return { ok: false, why: "Pol in der rechten Halbebene (Re > 0)" };
  if (at0 > 1) return { ok: false, why: "mehrfacher Pol bei s = 0" };
  if (poles.some((p) => cabs(p) >= 1e-9 && Math.abs(p[0]) < 1e-9)) return { ok: false, why: "Pole auf der imaginären Achse (± bi)" };
  return { ok: true, why: at0 ? "alle Pole Re < 0, dazu ein einfacher Pol bei 0" : "alle Pole Re < 0" };
}
function limS0(groups, poles) { const at0 = poles.filter((p) => cabs(p) < 1e-9).length; if (at0 === 0) return 0; if (at0 > 1) return Infinity; const g = groups.find((q) => cabs(q.p) < 1e-9); return g.A[0][0]; }
function poleText(poles) {
  const gs = residues([[1, 0]], poles); const out = [];
  gs.forEach((g) => { if (g.p[1] < -1e-9) return; const m = g.m > 1 ? ` (${g.m}-fach)` : "";
    out.push(g.p[1] > 1e-9 ? `${Math.abs(g.p[0]) < 1e-9 ? "" : nfrac(g.p[0]) + " "}± ${nfrac(g.p[1])}i${m}` : nfrac(g.p[0]) + m); });
  return out.join(", ") || "–";
}
function Ftext(Kv, zeros, poles, v) {
  const top = (Math.abs(Kv - 1) > 1e-12 || !zeros.length ? nfrac(Kv) : "") + (zeros.length ? (Math.abs(Kv - 1) > 1e-12 ? "·" : "") + ftext(zeros, v) : "");
  const exTop = ptext(preal(pscale(pfromRoots(zeros), Kv)), v), exBot = ptext(preal(pfromRoots(poles)), v);
  return fracHTML(top, ftext(poles, v)) + (poles.length > 1 || zeros.length > 1 ? " = " + fracHTML(exTop, exBot) : "");
}
function tRange(poles) {
  let tmax = 6; const re = poles.map((p) => p[0]), maxRe = Math.max(...re);
  if (maxRe > 1e-9) tmax = Math.min(8, Math.max(1.5, 3 / maxRe));
  else { const dec = re.filter((r) => r < -1e-9).map((r) => -r); if (dec.length) tmax = Math.min(12, Math.max(3, 5 / Math.min(...dec))); if (re.some((r) => Math.abs(r) < 1e-9)) tmax = Math.max(tmax, 6);
    const b = Math.max(0, ...poles.map((p) => Math.abs(p[1]))); if (b > 1e-9) tmax = Math.min(12, Math.max(tmax, (2 * 2 * Math.PI) / b)); }
  return tmax;
}
function render(why) {
  pressGroup($("view"), view); pressGroup($("pre"), String(cur));
  if (why === "drag" || why === "edit") cur = -1, pressGroup($("pre"), "-1");
  const zeros = expandItems(st.items, "z"), poles = expandItems(st.items, "p");
  plane.draw(); ed.sync();
  const sys = view === "sys", F = sys ? "G" : "F";
  if (!poles.length || zeros.length >= poles.length) {
    $("Fx").innerHTML = ""; $("ft").innerHTML = ""; $("ht").innerHTML = ""; $("facts").innerHTML = ""; $("pt").innerHTML = ""; $("leg").innerHTML = "";
    $("warn").textContent = "Add poles: F(s) must be echt gebrochen (more poles than zeros) to transform it back with the table."; return;
  }
  if (why !== "edit") $("warn").textContent = "";
  const num = pscale(pfromRoots(zeros), K), gF = residues(num, poles);
  $("Fx").innerHTML = `${F}(s) = ` + Ftext(K, zeros, poles, "s");
  const rel = poles.length - zeros.length, f0 = rel === 1 ? K : 0;
  const e1 = ews(poles), lim1 = limS0(gF, poles);
  const hp = poles.concat([[0, 0]]), gH = residues(num, hp), e2 = ews(hp), lim2 = limS0(gH, hp);
  const stable = poles.every((p) => p[0] < -1e-9);
  const tmax = tRange(sys ? hp : poles);
  let facts = `<dt>Pole</dt><dd>${poleText(poles)}</dd><dt>Nullstellen</dt><dd>${zeros.length ? poleText(zeros) : "keine"}</dd>`;
  const series = [];
  if (!sys) {
    $("ft").innerHTML = "f(t) = " + wrapSig(termsText(gF, "s"), "σ(t)");
    $("ht").innerHTML = "";
    facts += `<dt>Anfangswert</dt><dd>f(0⁺) = lim<sub>s→∞</sub> s·F(s) = <b>${nfrac(f0)}</b></dd>`;
    facts += `<dt>Endwertsatz</dt><dd>${e1.ok ? '<span class="pill ok">zulässig</span>' : '<span class="pill bad">nicht zulässig</span>'} ${e1.why}</dd>`;
    facts += `<dt>Endwert</dt><dd>${e1.ok ? "f(∞) = lim<sub>s→0</sub> s·F(s) = <b>" + nfrac(lim1) + "</b>" : "— " + (isFinite(lim1) ? `(the formula would still give ${nfrac(lim1)}, but that is wrong)` : "")}</dd>`;
    series.push({ kind: "line", pts: sample((t) => ilaplace(gF, t), 0, tmax, tmax / 500, 1e9), color: "--g", w: 2.4 });
    if (e1.ok) series.push({ kind: "line", pts: [[0, lim1], [tmax, lim1]], color: "--muted", dash: "5 4", w: 1.2 });
    $("leg").innerHTML = `<span style="--c:var(--g)">f(t)</span>` + (e1.ok ? `<span class="dash" style="--c:var(--muted)">Endwert</span>` : "");
  } else {
    $("ft").innerHTML = "g(t) = ℒ⁻¹{G(s)} = " + wrapSig(termsText(gF, "s"), "σ(t)");
    $("ht").innerHTML = "h(t) = ℒ⁻¹{G(s)/s} = " + wrapSig(termsText(gH, "s"), "σ(t)");
    facts += `<dt>Stabilität</dt><dd>${stable ? '<span class="pill ok">stabil</span> alle Pole Re < 0' : '<span class="pill bad">nicht stabil</span> ' + (poles.some((p) => p[0] > 1e-9) ? "Pol mit Re > 0" : "Pol auf der imaginären Achse (Re = 0)")}</dd>`;
    facts += `<dt>Endwertsatz</dt><dd>for Y(s) = G(s)/s: ${e2.ok ? '<span class="pill ok">zulässig</span>' : '<span class="pill bad">nicht zulässig</span>'} ${e2.why}</dd>`;
    facts += `<dt>y∞</dt><dd>${e2.ok ? "lim<sub>s→0</sub> s·G(s)/s = G(0) = <b>" + nfrac(lim2) + "</b>" : "— (h(t) does not settle)"}</dd>`;
    series.push({ kind: "line", pts: sample((t) => ilaplace(gF, t), 0, tmax, tmax / 500, 1e9), color: "--x", w: 2 });
    series.push({ kind: "line", pts: sample((t) => ilaplace(gH, t), 0, tmax, tmax / 500, 1e9), color: "--y", w: 2.4 });
    if (e2.ok) series.push({ kind: "line", pts: [[0, lim2], [tmax, lim2]], color: "--muted", dash: "5 4", w: 1.2 });
    $("leg").innerHTML = `<span style="--c:var(--x)">g(t) Impulsantwort</span><span style="--c:var(--y)">h(t) Sprungantwort</span>` + (e2.ok ? `<span class="dash" style="--c:var(--muted)">y∞</span>` : "");
  }
  $("facts").innerHTML = facts;
  plot($("pt"), { x: [0, tmax], h: 240, xlabel: "t", series, aria: sys ? "g(t) und h(t)" : "f(t)" });
}
onRedraw(() => render());
load(0);
"""

HTML = page("Pol-Nullstellen-Diagramm & Laplace-Rücktransformation",
            "Pol-Nullstellen-Diagramm & Laplace-Rücktransformation",
            "Kap. 7 Übungsklausur, Aufgaben 2–5, interactive: move the poles and zeros of F(s) or G(s) and watch the time function, "
            "the impulse and step response, the Anfangswert and the Zulässigkeit of the Endwertsatz change (Folie 170–188, ÜB 7 A7).",
            BODY, SCRIPT, crumb="Signale &amp; Systeme · Kap. 7")
