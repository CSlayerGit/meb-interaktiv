from common import page
from pzlib import PZCSS, PZLIB

BODY = PZCSS + r"""
  <section class="panel">
    <h2><span class="tag">A2 · A3 · A4 · A5</span>z-Ebene → Folge f[n]</h2>
    <p class="note">Drag a pole (×) or zero (○) in the z-plane. The shaded disk is the inside of the unit circle |z| &lt; 1. The stems come from the Polynomdivision of F(z) (coefficient of z<sup>−n</sup> = f[n]); the closed form comes from the PBZ of F(z)/z. Watch the Endwerttheorem switch between zulässig and nicht zulässig when a pole touches or leaves the unit circle.</p>
    <div class="row"><span class="label">Preset</span><div class="seg" id="pre" role="group" aria-label="Preset"></div></div>
    <div class="row"><span class="label">Ansicht</span><div class="seg" id="view" role="group" aria-label="Ansicht">
      <button data-key="sig">Signal f[n] = 𝒵⁻¹{F(z)}</button><button data-key="sys">System: g[n] und Sprungantwort h[n]</button></div></div>
    <div class="two">
      <div>
        <div id="plane"></div>
        <div class="legend" style="margin-top:4px"><span style="--c:var(--g)">Pol ×</span><span style="--c:var(--x)">Nullstelle ○</span><span style="--c:var(--win)">|z| &lt; 1</span></div>
        <div id="ed" style="margin-top:8px"></div>
      </div>
      <div style="display:flex;flex-direction:column;gap:10px;min-width:0">
        <div class="row"><span class="label">Faktor K</span><input type="number" id="K" step="0.1" value="1" aria-label="Faktor K"></div>
        <dl class="facts" id="facts"></dl>
        <p class="note" id="warn" role="status"></p>
      </div>
    </div>
    <div class="fx" id="Fx"></div>
    <div class="fx" id="ft"></div>
    <div class="fx" id="ht"></div>
    <div class="legend" id="leg"></div>
    <div class="plotbox" id="pt"></div>
    <div class="tablewrap"><table id="tab"></table></div>
  </section>

  <section class="panel">
    <h2>Endwerttheorem: the pole check comes first</h2>
    <p class="note">DT rule: all poles strictly inside the unit circle (|p| &lt; 1), with one exception: a <b>simple</b> pole at z = 1. A pole on the circle (e.g. z = −1: f[n] alternates forever) or outside (e.g. z = 2: f[n] explodes) makes it nicht zulässig, even though lim<sub>z→1</sub>(z − 1)·F(z) still returns a number (A5 F2: −1, F4: 0). The Anfangswert is f[0] = lim<sub>z→∞</sub> F(z), <b>without</b> a factor z: equal degrees give K, otherwise 0.</p>
  </section>
"""

SCRIPT = PZLIB + r"""
const P = (re) => ({ t: "p", re, im: 0, pair: false });
const PP = (re, im) => ({ t: "p", re, im, pair: true });
const Z = (re) => ({ t: "z", re, im: 0, pair: false });
const PRESETS = [
  { name: "A5 F₁", K: 3, items: [P(1), P(0.6), Z(0), Z(2 / 3)], view: "sig" },
  { name: "A5 F₂", K: 1, items: [P(1), P(2), Z(0)], view: "sig" },
  { name: "A5 F₃", K: 1, items: [PP(0, 0.8), Z(0)], view: "sig" },
  { name: "A5 F₄", K: 2, items: [P(-1), P(0.5), Z(0), Z(0)], view: "sig" },
  { name: "A1d", K: 2, items: [PP(0.25, Math.sqrt(0.1875)), Z(0), Z(0.25)], view: "sig" },
  { name: "A2a", K: 2, items: [P(0), P(0), P(0.8)], view: "sig" },
  { name: "A2b", K: 3, items: [P(0.6), P(0.6), Z(0)], view: "sig" },
  { name: "A2c", K: 1, items: [P(1), P(0.5), P(0.5), Z(0), Z(-0.5)], view: "sig" },
  { name: "A3 G(z)", K: 0.3, items: [P(0.5), P(0.2), Z(0), Z(0)], view: "sys" },
  { name: "A4a G₁(z)", K: 1, items: [P(0.5)], view: "sys" },
  { name: "A4b G = G₁·z/(z−1)", K: 1, items: [P(0.5), P(1), Z(0)], view: "sys" },
];
const st = { kind: "z", view: [-2.3, 2.3, -1.5, 1.5], items: [], sel: null, snap: 0.05, maxH: 330, onChange: (why) => render(why) };
let K = 1, view = "sig", cur = 0;
const NN = 16;
const plane = makePlane($("plane"), st);
const ed = makeEditor($("ed"), st, { maxPoles: 5, strict: false, defaults: { p: [0.5, 0], pp: [0.5, 0.5], z: [0, 0], zp: [-0.5, 0.5] }, warn: (m) => { $("warn").textContent = m; } });
presetButtons($("pre"), PRESETS, (i) => load(i));
[...$("view").children].forEach((b) => b.addEventListener("click", () => { view = b.dataset.key; render(); }));
$("K").addEventListener("input", () => { const v = parseFloat($("K").value); if (isFinite(v) && v !== 0) { K = v; cur = -1; render(); } });
function load(i) { const p = PRESETS[i]; cur = i; K = p.K; view = p.view; st.items = p.items.map((o) => Object.assign({}, o)); st.sel = null; $("K").value = K; $("warn").textContent = ""; render(); }

function ewt(poles) {
  const at1 = poles.filter((p) => cabs(csub(p, [1, 0])) < 1e-9).length;
  const out = poles.filter((p) => cabs(p) > 1 + 1e-9), on = poles.filter((p) => Math.abs(cabs(p) - 1) <= 1e-9 && cabs(csub(p, [1, 0])) >= 1e-9);
  if (out.length) return { ok: false, why: "Pol außerhalb des Einheitskreises (|p| > 1)" };
  if (on.length) return { ok: false, why: "Pol auf dem Einheitskreis (|p| = 1, aber nicht z = 1)" };
  if (at1 > 1) return { ok: false, why: "mehrfacher Pol bei z = 1" };
  return { ok: true, why: at1 ? "alle Pole |p| < 1, dazu ein einfacher Pol bei z = 1" : "alle Pole |p| < 1" };
}
function lim1(Kv, zeros, poles) { // lim_{z->1} (z-1) F(z)
  const at1 = poles.filter((p) => cabs(csub(p, [1, 0])) < 1e-9).length;
  if (at1 > 1) return Infinity;
  if (at1 === 0) return 0;
  const P2 = poles.slice(); P2.splice(P2.findIndex((p) => cabs(csub(p, [1, 0])) < 1e-9), 1);
  return ratEval(Kv, zeros, P2, [1, 0])[0];
}
function poleText(L, isZero) {
  const gs = residues([[1, 0]], L); const out = [];
  gs.forEach((g) => { if (g.p[1] < -1e-9) return; const m = g.m > 1 ? ` (${g.m}-fach)` : "";
    out.push((g.p[1] > 1e-9 ? `${Math.abs(g.p[0]) < 1e-9 ? "" : nfrac(g.p[0]) + " "}± ${nfrac(g.p[1])}i` : nfrac(g.p[0])) + m + (isZero ? "" : ` <span class="note">|p| = ${nfrac(cabs(g.p), 3)}</span>`)); });
  return out.join(", ") || "–";
}
function Ftext(Kv, zeros, poles, v) {
  const top = (Math.abs(Kv - 1) > 1e-12 || !zeros.length ? nfrac(Kv) : "") + (zeros.length ? (Math.abs(Kv - 1) > 1e-12 ? "·" : "") + ftext(zeros, v) : "");
  const exTop = ptext(preal(pscale(pfromRoots(zeros), Kv)), v), exBot = ptext(preal(pfromRoots(poles)), v);
  return fracHTML(top, ftext(poles, v)) + (poles.length > 1 || zeros.length > 1 ? " = " + fracHTML(exTop, exBot) : "");
}
function closed(Kv, zeros, poles) { const c = zClosedForm(Kv, zeros, poles); return wrapSig(c.text, "σ[" + (c.d ? "n−" + c.d : "n") + "]"); }
function render(why) {
  pressGroup($("view"), view);
  if (why === "drag" || why === "edit") cur = -1;
  pressGroup($("pre"), String(cur));
  const zeros = expandItems(st.items, "z"), poles = expandItems(st.items, "p");
  plane.draw(); ed.sync();
  const sys = view === "sys", F = sys ? "G" : "F";
  if (!poles.length || zeros.length > poles.length) {
    ["Fx", "ft", "ht", "facts", "pt", "leg", "tab"].forEach((id) => ($(id).innerHTML = ""));
    $("warn").textContent = "Add poles: the Zählergrad of F(z) must not exceed the Nennergrad (causal signal)."; return;
  }
  if (why !== "edit") $("warn").textContent = "";
  $("Fx").innerHTML = `${F}(z) = ` + Ftext(K, zeros, poles, "z");
  const f = zseries(K, zeros, poles, NN), f0 = zeros.length === poles.length ? K : 0;
  const hz = zeros.concat([[0, 0]]), hp = poles.concat([[1, 0]]), h = zseries(K, hz, hp, NN);
  const e1 = ewt(poles), l1 = lim1(K, zeros, poles), e2 = ewt(hp), l2 = lim1(K, hz, hp);
  const stable = poles.every((p) => cabs(p) < 1 - 1e-9);
  let facts = `<dt>Pole</dt><dd>${poleText(poles)}</dd><dt>Nullstellen</dt><dd>${zeros.length ? poleText(zeros, true) : "keine"}</dd>`;
  const ns = []; for (let n = 0; n < NN; n++) ns.push(n);
  const series = []; let rows = "";
  const clip = (v) => Math.max(-50, Math.min(50, v));
  if (!sys) {
    $("ft").innerHTML = "f[n] = " + closed(K, zeros, poles); $("ht").innerHTML = "";
    facts += `<dt>Anfangswert</dt><dd>f[0] = lim<sub>z→∞</sub> F(z) = <b>${nfrac(f0)}</b></dd>`;
    facts += `<dt>Endwerttheorem</dt><dd>${e1.ok ? '<span class="pill ok">zulässig</span>' : '<span class="pill bad">nicht zulässig</span>'} ${e1.why}</dd>`;
    facts += `<dt>Endwert</dt><dd>${e1.ok ? "f[∞] = lim<sub>z→1</sub> (z − 1)·F(z) = <b>" + nfrac(l1) + "</b>" : "— " + (isFinite(l1) ? `(the formula would still give ${nfrac(l1)}, but that is wrong)` : "")}</dd>`;
    series.push({ kind: "stem", pts: ns.map((n) => [n, clip(f[n])]), color: "--g", labels: NN <= 16 });
    if (e1.ok) series.push({ kind: "line", pts: [[-0.5, l1], [NN - 0.5, l1]], color: "--muted", dash: "5 4", w: 1.2 });
    $("leg").innerHTML = `<span style="--c:var(--g)">f[n]</span>` + (e1.ok ? `<span class="dash" style="--c:var(--muted)">Endwert</span>` : "");
    rows = `<tr><td>f[n]</td>${ns.map((n) => `<td>${fmt(f[n], 4)}</td>`).join("")}</tr>`;
  } else {
    $("ft").innerHTML = "g[n] = 𝒵⁻¹{G(z)} = " + closed(K, zeros, poles);
    $("ht").innerHTML = "h[n] = 𝒵⁻¹{G(z)·z/(z − 1)} = " + closed(K, hz, hp);
    facts += `<dt>Stabilität</dt><dd>${stable ? '<span class="pill ok">stabil</span> alle |p| < 1' : '<span class="pill bad">nicht stabil</span> ' + (poles.some((p) => cabs(p) > 1 + 1e-9) ? "Pol außerhalb des Einheitskreises" : "Pol auf dem Einheitskreis")}</dd>`;
    facts += `<dt>Endwerttheorem</dt><dd>for Y(z) = G(z)·z/(z − 1): ${e2.ok ? '<span class="pill ok">zulässig</span>' : '<span class="pill bad">nicht zulässig</span>'} ${e2.why}</dd>`;
    facts += `<dt>y∞</dt><dd>${e2.ok ? "lim<sub>z→1</sub> (z − 1)·Y(z) = G(1) = <b>" + nfrac(l2) + "</b>" : "— (h[n] does not settle)"}</dd>`;
    series.push({ kind: "stem", pts: ns.map((n) => [n - 0.12, clip(f[n])]), color: "--x", r: 3.5 });
    series.push({ kind: "stem", pts: ns.map((n) => [n + 0.12, clip(h[n])]), color: "--y", r: 3.5 });
    if (e2.ok) series.push({ kind: "line", pts: [[-0.5, l2], [NN - 0.5, l2]], color: "--muted", dash: "5 4", w: 1.2 });
    $("leg").innerHTML = `<span style="--c:var(--x)">g[n] Impulsantwort</span><span style="--c:var(--y)">h[n] Sprungantwort</span>` + (e2.ok ? `<span class="dash" style="--c:var(--muted)">y∞</span>` : "");
    rows = `<tr><td>g[n]</td>${ns.map((n) => `<td>${fmt(f[n], 4)}</td>`).join("")}</tr><tr><td>h[n]</td>${ns.map((n) => `<td>${fmt(h[n], 4)}</td>`).join("")}</tr>`;
  }
  $("facts").innerHTML = facts;
  plot($("pt"), { x: [-0.8, NN - 0.2], xint: true, h: 240, xlabel: "n", series, aria: sys ? "g[n] und h[n]" : "f[n]" });
  $("tab").innerHTML = `<thead><tr><th>n</th>${ns.map((n) => `<th>${n}</th>`).join("")}</tr></thead><tbody>${rows}</tbody>`;
}
onRedraw(() => render());
load(0);
"""

HTML = page("z-Ebene: Pole, Nullstellen & Rücktransformation",
            "z-Ebene: Pole, Nullstellen &amp; Rücktransformation",
            "Kap. 8 Übungsklausur, Aufgaben 2–5, interactive: move poles and zeros of F(z) or G(z) around the unit circle and see f[n], "
            "the impulse and step response, the Anfangswert and the Zulässigkeit of the Endwerttheorem live (Folie 195–219, ÜB 8 A6).",
            BODY, SCRIPT, crumb="Signale &amp; Systeme · Kap. 8")
