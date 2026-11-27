from common import page
from pzlib import PZCSS, PZLIB

BODY = PZCSS + r"""
<style>
.chips { display: flex; flex-wrap: wrap; gap: 6px; }
.chip { display: inline-flex; align-items: center; gap: 6px; padding: 4px 6px 4px 10px; border: 1px solid var(--line); border-radius: 999px; background: var(--bg); font-size: 0.86rem; cursor: pointer; }
.chip.sel { border-color: var(--fg); box-shadow: 0 0 0 1px var(--fg) inset; }
.chip button { border: none; background: none; padding: 0 4px; font-size: 1rem; line-height: 1; color: var(--muted); }
.bode svg { touch-action: none; }
#nodes td, #nodes th { padding: 4px 8px; }
</style>
  <section class="panel">
    <h2><span class="tag">A2 · A3 · A4</span>Bodediagramm: Asymptoten und exakter Verlauf</h2>
    <p class="note">|G| is drawn on a logarithmic axis as in the lecture (dB on the right), ω on a log axis. Drag a round handle (a Knickfrequenz) left or right: the asymptotes (straight node-to-node lines) and the exact curve follow. Each first-order factor bends the magnitude by ±1 Dek./Dek. at ω = a and ramps the phase by ±π/4 per decade from 0.1·a to 10·a.</p>
    <div class="row"><span class="label">Preset</span><div class="seg" id="pre" role="group" aria-label="Preset"></div></div>
    <div class="fx" id="Gn"></div>
    <div class="fx" id="Gp"></div>
    <div class="row"><span class="label">Faktoren</span><div class="chips" id="chips"></div></div>
    <div class="row"><span class="label">Hinzufügen</span><div class="seg">
      <button class="mini" data-add="z">+ Nullstelle</button><button class="mini" data-add="p">+ Pol</button>
      <button class="mini" data-add="z0">+ s</button><button class="mini" data-add="p0">+ 1/s</button>
      <button class="mini" data-add="cp">+ kompl. Polpaar</button><button class="mini" data-add="cz">+ kompl. Nullstellenpaar</button></div></div>
    <div class="row">
      <span class="label">K</span><input type="number" id="K" step="any" value="1" aria-label="Faktor K der Normalform">
      <span class="label">Totzeit T</span><input type="number" id="T" step="0.01" min="0" value="0" aria-label="Totzeit T">
      <div class="slider" id="zrow" hidden><span class="m">ζ</span><input type="range" id="zeta" min="0.01" max="1" step="0.01" value="0.1" aria-label="Dämpfung ζ"><span class="val" id="zv"></span></div>
    </div>
    <div class="row"><label class="chk" id="gL"><input type="checkbox" id="grund"><span>Grundglieder einzeln zeigen</span></label>
      <div class="slider"><span class="m">ω</span><input type="range" id="cur" min="-3" max="5" step="0.01" value="1" aria-label="Kursor ω (log)"><span class="val" id="curv"></span></div></div>
    <div class="fx" id="read"></div>
    <div class="legend"><span style="--c:var(--bad)">Asymptoten</span><span class="dash" style="--c:var(--x)">exakter Verlauf</span><span class="dash" style="--c:var(--muted)">Grundglieder</span><span style="--c:var(--g)">Knick (ziehen)</span></div>
    <div class="plotbox bode" id="pm"></div>
    <div class="plotbox bode" id="pp"></div>
    <h2 style="margin-top:6px">Knotenpunkte an den Dekaden (Asymptoten)</h2>
    <div class="tablewrap"><table id="nodes"></table></div>
    <p class="note" id="foot"></p>
  </section>
"""

SCRIPT = PZLIB + r"""
const F = (k, a, extra) => Object.assign({ k, a }, extra || {});
const PRESETS = [
  { name: "A2", K: 1, T: 0, f: [F("z", 1), F("p", 10), F("p", 100)], note: "G(s) = (s + 1)/((0.1s + 1)(0.01s + 1))" },
  { name: "A3a", K: 1, T: 0, f: [F("z", 1), F("p", 10), F("p", 10)] },
  { name: "A3b", K: 1, T: 0, f: [F("z0"), F("p", 1), F("p", 1000)] },
  { name: "A3c (1)", K: 1, T: 0, f: [F("p0"), F("z", 1), F("p", 10)] },
  { name: "A3c (2)", K: 10, T: 0, f: [F("p0"), F("z", 10), F("p", 1)] },
  { name: "A3c (3)", K: 0.1, T: 0, f: [F("p0"), F("z", 1), F("p", 10)] },
  { name: "A3c (4)", K: 0.1, T: 0, f: [F("p0"), F("z", 1, { rhp: true }), F("p", 10)] },
  { name: "A4 G₁", K: 1, T: 0, f: [F("cp", 10, { zeta: 0.1 })] },
  { name: "A4 G₂", K: 1, T: 0, f: [F("p", 10), F("p", 10)] },
  { name: "A4 G₃ (Notch)", K: 1, T: 0, f: [F("cz", 10, { zeta: 0.05 }), F("p", 10), F("p", 10)] },
  { name: "A4 G₄ (Totzeit)", K: 1, T: 0.05, f: [F("p", 10)] },
];
let Kn = 1, T = 0, fac = [], sel = null, cur = 0, xr = [-2, 4];
const NAMES = { z: "Nullstelle", p: "Pol", z0: "Nullstelle in 0 (s)", p0: "Integrator 1/s", cz: "kompl. Nullstellenpaar", cp: "kompl. Polpaar" };
presetButtons($("pre"), PRESETS, (i) => load(i));
function load(i) { const p = PRESETS[i]; cur = i; Kn = p.K; T = p.T; fac = p.f.map((o) => Object.assign({}, o)); sel = null; $("K").value = Kn; $("T").value = T; autoRange(); $("cur").value = 1; render(); }
function autoRange() {
  const c = fac.filter((f) => f.a).map((f) => Math.log10(f.a)); if (!c.length) c.push(0);
  let lo = Math.floor(Math.min(...c)) - 2, hi = Math.ceil(Math.max(...c)) + 2;
  if (fac.some((f) => f.k === "cp" || f.k === "cz")) { lo += 1; hi -= 1; }
  while (hi - lo < 4) { lo--; hi++; } if (hi - lo > 8) hi = lo + 8;
  xr = [lo, hi]; $("cur").min = lo; $("cur").max = hi;
}
document.querySelectorAll("[data-add]").forEach((b) => b.addEventListener("click", () => {
  const k = b.dataset.add; if (fac.length >= 8) return;
  fac.push(k === "z0" || k === "p0" ? F(k) : k[0] === "c" ? F(k, 10, { zeta: 0.2 }) : F(k, 10)); sel = fac.length - 1; cur = -1; autoRange(); render();
}));
$("K").addEventListener("input", () => { const v = parseFloat($("K").value); if (isFinite(v) && v > 0) { Kn = v; cur = -1; render(); } });
$("T").addEventListener("input", () => { const v = parseFloat($("T").value); if (isFinite(v) && v >= 0) { T = v; cur = -1; render(); } });
$("zeta").addEventListener("input", () => { const f = fac[sel]; if (f && f.zeta != null) { f.zeta = parseFloat($("zeta").value); cur = -1; render(); } });
$("grund").addEventListener("change", render);
$("cur").addEventListener("input", render);

/* ---- factor math ---- */
const lg = Math.log10;
const f2 = (v) => (v < -0.005 ? MINUS : "") + Math.abs(v).toFixed(2);
function asymMag(f, w) { // contribution, linear
  if (f.k === "z") return Math.max(1, w / f.a); if (f.k === "p") return 1 / Math.max(1, w / f.a);
  if (f.k === "z0") return w; if (f.k === "p0") return 1 / w;
  if (f.k === "cz") return Math.max(1, (w / f.a) ** 2); if (f.k === "cp") return 1 / Math.max(1, (w / f.a) ** 2);
}
const ramp = (w, a) => Math.max(0, Math.min(1, (lg(w / a) + 1) / 2)); // 0 at 0.1a, 1 at 10a
function asymPh(f, w) {
  if (f.k === "z") return f.rhp ? Math.PI - (Math.PI / 2) * ramp(w, f.a) : (Math.PI / 2) * ramp(w, f.a);
  if (f.k === "p") return -(Math.PI / 2) * ramp(w, f.a);
  if (f.k === "z0") return Math.PI / 2; if (f.k === "p0") return -Math.PI / 2;
  if (f.k === "cz") return Math.PI * ramp(w, f.a); if (f.k === "cp") return -Math.PI * ramp(w, f.a);
}
function exact(f, w) { // complex value of the normalised factor
  if (f.k === "z") return f.rhp ? [-1, w / f.a] : [1, w / f.a];
  if (f.k === "p") return cdiv([1, 0], [1, w / f.a]);
  if (f.k === "z0") return [0, w]; if (f.k === "p0") return [0, -1 / w];
  const q = [1 - (w / f.a) ** 2, (2 * f.zeta * w) / f.a];
  return f.k === "cz" ? q : cdiv([1, 0], q);
}
function exactPh(f, w) {
  if (f.k === "z") return f.rhp ? Math.atan2(w / f.a, -1) : Math.atan(w / f.a);
  if (f.k === "p") return -Math.atan(w / f.a);
  if (f.k === "z0") return Math.PI / 2; if (f.k === "p0") return -Math.PI / 2;
  const a = Math.atan2((2 * f.zeta * w) / f.a, 1 - (w / f.a) ** 2); return f.k === "cz" ? a : -a;
}
const Amag = (w) => fac.reduce((m, f) => m * asymMag(f, w), Kn);
const Aph = (w) => fac.reduce((m, f) => m + asymPh(f, w), 0) - T * w;
const Emag = (w) => fac.reduce((m, f) => m * cabs(exact(f, w)), Kn);
const Eph = (w) => fac.reduce((m, f) => m + exactPh(f, w), 0) - T * w;
function snapW(w) {
  const k = Math.floor(lg(w)); let best = w, bd = 1e9;
  [1, 1.5, 2, 2.5, 3, 4, 5, 6, 7, 8, 9, 10].forEach((m) => { const c = m * Math.pow(10, k); const d = Math.abs(lg(c) - lg(w)); if (d < bd) { bd = d; best = c; } });
  return +best.toPrecision(3);
}
/* ---- texts ---- */
function normTxt(f) {
  const c = (v) => (Math.abs(v - 1) < 1e-12 ? "" : nfrac(v, 6));
  if (f.k === "z" || f.k === "p") return f.rhp ? `(${c(1 / f.a)}s − 1)` : `(${c(1 / f.a)}s + 1)`;
  if (f.k === "z0" || f.k === "p0") return "s";
  return `(${ptext([1, (2 * f.zeta) / f.a, 1 / (f.a * f.a)], "s")})`;
}
function pzTxt(f) {
  if (f.k === "z" || f.k === "p") return `(s ${f.rhp ? "−" : "+"} ${nfrac(f.a)})`;
  if (f.k === "z0" || f.k === "p0") return "s";
  return `(${ptext([f.a * f.a, 2 * f.zeta * f.a, 1], "s")})`;
}
function pzK() { let K = Kn; fac.forEach((f) => { if (f.k === "z") K /= f.a; if (f.k === "p") K *= f.a; if (f.k === "cz") K /= f.a * f.a; if (f.k === "cp") K *= f.a * f.a; }); return K; }
function prodTxt(list, txt) { const parts = list.map(txt); const out = []; parts.forEach((p) => { const l = out[out.length - 1]; if (l && l.p === p) l.k++; else out.push({ p, k: 1 }); }); return out.map((o) => (o.k > 1 ? o.p + SUP[o.k] : o.p)).join(""); }
function gTxt(Kv, txt) {
  const zs = fac.filter((f) => f.k === "z" || f.k === "z0" || f.k === "cz");
  const P = fac.filter((f) => f.k === "p" || f.k === "p0" || f.k === "cp");
  const top = (Math.abs(Kv - 1) > 1e-12 || !zs.length ? nfrac(Kv, 6) : "") + prodTxt(zs, txt);
  const bot = prodTxt(P, txt) || "1";
  return fracHTML(top, bot) + (T > 0 ? `·e<sup>−${nfrac(T)}s</sup>` : "");
}
/* ---- log plot with draggable handles ---- */
function makeBode(el) {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg"); el.appendChild(svg); return svg;
}
const svgM = makeBode($("pm")), svgP = makeBode($("pp"));
let gm = null, drag = null;
function frame(svg, H, yr, yt, ylab, rlab) {
  const W = Math.max(300, $("pm").clientWidth || 600), ml = 52, mr = 48, mt = 12, mb = 26;
  const sx = (w) => ml + ((lg(w) - xr[0]) / (xr[1] - xr[0])) * (W - ml - mr);
  const sy = (v) => mt + ((yr[1] - Math.max(yr[0], Math.min(yr[1], v))) / (yr[1] - yr[0])) * (H - mt - mb);
  let s = "";
  for (let d = xr[0]; d <= xr[1]; d++) {
    for (let m = 2; m < 10 && d < xr[1]; m++) s += `<line x1="${sx(m * 10 ** d)}" x2="${sx(m * 10 ** d)}" y1="${mt}" y2="${H - mb}" stroke="${css("--grid")}" stroke-width="0.6"/>`;
    s += `<line x1="${sx(10 ** d)}" x2="${sx(10 ** d)}" y1="${mt}" y2="${H - mb}" stroke="${css("--line")}"/><text x="${sx(10 ** d)}" y="${H - 8}" text-anchor="middle">10${d < 0 ? "⁻" : ""}${String(Math.abs(d)).split("").map((c) => SUP[c]).join("")}</text>`;
  }
  yt.forEach((v) => { s += `<line x1="${ml}" x2="${W - mr}" y1="${sy(v)}" y2="${sy(v)}" stroke="${css("--line")}" stroke-width="${Math.abs(v) < 1e-9 ? 1.2 : 0.7}"/><text x="${ml - 6}" y="${sy(v) + 4}" text-anchor="end">${ylab(v)}</text>`; if (rlab) s += `<text x="${W - mr + 6}" y="${sy(v) + 4}">${rlab(v)}</text>`; });
  s += `<text x="${W - mr}" y="${H - mb - 5}" text-anchor="end" style="font-style:italic">ω</text>`;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`); svg.setAttribute("width", W); svg.setAttribute("height", H);
  return { W, H, sx, sy, s, ml, mr, ix: (px) => 10 ** (xr[0] + ((px - ml) / (W - ml - mr)) * (xr[1] - xr[0])) };
}
const path = (pts, sx, sy) => pts.map((p, i) => (i ? "L" : "M") + sx(p[0]).toFixed(1) + "," + sy(p[1]).toFixed(1)).join(" ");
function ws(n) { const a = []; for (let i = 0; i <= n; i++) a.push(10 ** (xr[0] + ((xr[1] - xr[0]) * i) / n)); return a; }
function render(why) {
  pressGroup($("pre"), String(cur));
  // chips
  $("chips").innerHTML = "";
  fac.forEach((f, i) => {
    const c = document.createElement("span"); c.className = "chip" + (sel === i ? " sel" : ""); c.tabIndex = 0;
    c.innerHTML = `${NAMES[f.k]}${f.rhp ? " (rechte Halbebene)" : ""}${f.a ? ` ω = ${nfrac(f.a)}` : ""}${f.zeta != null ? `, ζ = ${nfrac(f.zeta)}` : ""}<button aria-label="entfernen">×</button>`;
    c.addEventListener("click", (e) => { if (e.target.tagName === "BUTTON") { fac.splice(i, 1); sel = null; } else sel = i; cur = -1; render(); });
    $("chips").appendChild(c);
  });
  const sf = fac[sel]; $("zrow").hidden = !(sf && sf.zeta != null); if (sf && sf.zeta != null) { $("zeta").value = sf.zeta; $("zv").textContent = "ζ = " + nfrac(sf.zeta); }
  $("gL").classList.toggle("on", $("grund").checked);
  $("Gn").innerHTML = "Normalform: G(s) = " + gTxt(Kn, normTxt);
  $("Gp").innerHTML = "Pol-/Nullstellenform: G(s) = " + gTxt(pzK(), pzTxt);
  // magnitude plot
  const W = ws(600);
  const mags = W.map((w) => [w, lg(Amag(w))]), mex = W.map((w) => [w, lg(Emag(w))]);
  let lo = Math.floor(Math.min(...mags.map((p) => p[1]), ...mex.map((p) => p[1]))), hi = Math.ceil(Math.max(...mags.map((p) => p[1]), ...mex.map((p) => p[1])));
  lo = Math.max(lo, hi - 8); if (hi - lo < 2) { lo -= 1; hi += 1; }
  const yt = []; for (let d = lo; d <= hi; d++) yt.push(d);
  const sup = (d) => "10" + (d < 0 ? "⁻" : "") + String(Math.abs(d)).split("").map((c) => SUP[c]).join("");
  const fm = frame(svgM, 280, [lo, hi], yt, sup, (d) => (d * 20) + " dB");
  let s = fm.s;
  if ($("grund").checked) {
    fac.forEach((f) => { s += `<path d="${path(W.map((w) => [w, lg(asymMag(f, w))]), fm.sx, fm.sy)}" fill="none" stroke="${css("--muted")}" stroke-dasharray="4 3" stroke-width="1.2"/>`; });
    if (Math.abs(Kn - 1) > 1e-12) s += `<path d="${path([[W[0], lg(Kn)], [W[W.length - 1], lg(Kn)]], fm.sx, fm.sy)}" fill="none" stroke="${css("--muted")}" stroke-dasharray="4 3" stroke-width="1.2"/>`;
  }
  s += `<path d="${path(mex, fm.sx, fm.sy)}" fill="none" stroke="${css("--x")}" stroke-width="2" stroke-dasharray="2 3"/>`;
  s += `<path d="${path(mags, fm.sx, fm.sy)}" fill="none" stroke="${css("--bad")}" stroke-width="2.4"/>`;
  const cw = 10 ** parseFloat($("cur").value);
  s += `<line x1="${fm.sx(cw)}" x2="${fm.sx(cw)}" y1="12" y2="${fm.H - 26}" stroke="${css("--muted")}" stroke-dasharray="4 3"/>`;
  fac.forEach((f, i) => { if (!f.a) return; const X = fm.sx(f.a), Y = fm.sy(lg(Amag(f.a)));
    s += `<circle cx="${X}" cy="${Y}" r="${sel === i ? 9 : 7}" fill="${css("--panel")}" stroke="${css("--g")}" stroke-width="2.4"/>`; });
  svgM.innerHTML = s; gm = fm;
  // phase plot
  const phs = W.map((w) => [w, Aph(w)]), pex = W.map((w) => [w, Eph(w)]);
  const q = Math.PI / 4; let plo = Math.floor(Math.min(...phs.map((p) => p[1]), ...pex.map((p) => p[1])) / q - 1e-9), phi = Math.ceil(Math.max(...phs.map((p) => p[1]), ...pex.map((p) => p[1])) / q + 1e-9);
  plo = Math.max(plo, -40); if (phi - plo < 2) { plo -= 1; phi += 1; }
  const stepq = Math.max(1, Math.ceil((phi - plo) / 10)); const pt = []; for (let k = plo; k <= phi; k += stepq) pt.push(k * q);
  const fp = frame(svgP, 240, [plo * q, phi * q], pt, (v) => npi(v), null);
  let t = fp.s;
  if ($("grund").checked) fac.forEach((f) => { t += `<path d="${path(W.map((w) => [w, asymPh(f, w)]), fp.sx, fp.sy)}" fill="none" stroke="${css("--muted")}" stroke-dasharray="4 3" stroke-width="1.2"/>`; });
  t += `<path d="${path(pex, fp.sx, fp.sy)}" fill="none" stroke="${css("--x")}" stroke-width="2" stroke-dasharray="2 3"/>`;
  t += `<path d="${path(phs, fp.sx, fp.sy)}" fill="none" stroke="${css("--bad")}" stroke-width="2.4"/>`;
  t += `<line x1="${fp.sx(cw)}" x2="${fp.sx(cw)}" y1="12" y2="${fp.H - 26}" stroke="${css("--muted")}" stroke-dasharray="4 3"/>`;
  svgP.innerHTML = t;
  // readout
  const em = Emag(cw);
  $("curv").textContent = "ω = " + (+cw.toPrecision(3));
  $("read").innerHTML = `at ω = ${+cw.toPrecision(3)}: exakt |G| = <b>${+em.toPrecision(3)}</b> (${(20 * lg(em)).toFixed(1)} dB), ∠G = <b>${f2(Eph(cw))}</b> rad &nbsp;·&nbsp; Asymptote |G| = ${+Amag(cw).toPrecision(3)}, ∠G = ${f2(Aph(cw))} rad`;
  // node table
  const dec = []; for (let d = xr[0]; d <= xr[1]; d++) dec.push(d);
  const mtxt = (v) => { const L = lg(v); return Math.abs(L - Math.round(L)) < 1e-9 ? (Math.round(L) === 0 ? "1" : sup(Math.round(L))) : +v.toPrecision(3); };
  let h = `<thead><tr><th>ω</th>${dec.map((d) => `<th>${sup(d)}</th>`).join("")}</tr></thead><tbody>`;
  if (Math.abs(Kn - 1) > 1e-12) h += `<tr><td>K = ${nfrac(Kn)}</td>${dec.map(() => `<td>${nfrac(Kn)}</td>`).join("")}</tr>`;
  fac.forEach((f) => { h += `<tr><td>${f.k === "p" || f.k === "p0" || f.k === "cp" ? "1/" : ""}${normTxt(f)}</td>${dec.map((d) => `<td>${mtxt(asymMag(f, 10 ** d))}</td>`).join("")}</tr>`; });
  h += `<tr><td><b>|G| Asymptote</b></td>${dec.map((d) => `<td><b>${mtxt(Amag(10 ** d))}</b></td>`).join("")}</tr>`;
  h += `<tr><td>|G| exakt</td>${dec.map((d) => `<td>${+Emag(10 ** d).toPrecision(3)}</td>`).join("")}</tr>`;
  fac.forEach((f) => { h += `<tr><td>∠ ${f.k === "p" || f.k === "p0" || f.k === "cp" ? "1/" : ""}${normTxt(f)}</td>${dec.map((d) => `<td>${npi(asymPh(f, 10 ** d))}</td>`).join("")}</tr>`; });
  if (T > 0) h += `<tr><td>∠ e<sup>−Ts</sup> = −Tω</td>${dec.map((d) => `<td>${f2(-T * 10 ** d)}</td>`).join("")}</tr>`;
  h += `<tr><td><b>∠G Asymptote</b></td>${dec.map((d) => `<td><b>${T > 0 ? f2(Aph(10 ** d)) : npi(Aph(10 ** d))}</b></td>`).join("")}</tr>`;
  h += `<tr><td>∠G exakt</td>${dec.map((d) => `<td>${f2(Eph(10 ** d))}</td>`).join("")}</tr></tbody>`;
  $("nodes").innerHTML = h;
  $("foot").innerHTML = (T > 0 ? "The Totzeit leaves |G| unchanged and adds −T·ω to the phase: that part is not a straight line on the log axis. " : "") +
    (fac.some((f) => f.rhp) ? "A zero in the right half-plane has the same |G| as the mirrored one, but its phase goes from π down to π/2. " : "") +
    (fac.some((f) => f.zeta != null) ? "Complex pair: asymptote bends by ±2 at ω = |p|; the exact curve has a peak (Pol) or dip (Nullstelle) of about 1/(2ζ) there." : "");
}
svgM.addEventListener("pointerdown", (ev) => {
  const r = svgM.getBoundingClientRect(), px = ((ev.clientX - r.left) / r.width) * gm.W, py = ((ev.clientY - r.top) / r.height) * gm.H;
  let best = -1, bd = 24; fac.forEach((f, i) => { if (!f.a) return; const d = Math.hypot(gm.sx(f.a) - px, gm.sy(lg(Amag(f.a))) - py); if (d < bd) { bd = d; best = i; } });
  if (best < 0) return; drag = best; sel = best; svgM.setPointerCapture(ev.pointerId); ev.preventDefault(); render();
});
svgM.addEventListener("pointermove", (ev) => {
  if (drag === null) return; const r = svgM.getBoundingClientRect(), px = ((ev.clientX - r.left) / r.width) * gm.W;
  const w = Math.min(10 ** (xr[1] - 0.3), Math.max(10 ** (xr[0] + 0.3), snapW(gm.ix(px))));
  if (w !== fac[drag].a) { fac[drag].a = w; cur = -1; render(); }
});
const endDrag = () => { drag = null; };
svgM.addEventListener("pointerup", endDrag); svgM.addEventListener("pointercancel", endDrag);
onRedraw(() => render());
load(0);
"""

HTML = page("Bodediagramm mit ziehbaren Knickfrequenzen",
            "Bodediagramm mit ziehbaren Knickfrequenzen",
            "Kap. 10 Übungsklausur, Aufgaben 2–4, interactive: build |G(iω)| and ∠G(iω) from Grundglieder, drag the Knickfrequenzen, "
            "and compare the asymptotes (node grid) with the exact curve, incl. complex pairs and Totzeit (Folie 249–265, ÜB 10).",
            BODY, SCRIPT, crumb="Signale &amp; Systeme · Kap. 10")
