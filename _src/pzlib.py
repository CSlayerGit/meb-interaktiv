"""Shared JS for the SuS Kap. 7/8/11 pages: complex numbers, polynomials, partial fractions
(inverse Laplace / inverse z), number formatting and a draggable pole-zero plane (s or z).
Use:  from pzlib import PZCSS, PZLIB  and put PZCSS into the body (<style>) and PZLIB before the page script."""

PZCSS = r"""
<style>
.plane { touch-action: none; user-select: none; -webkit-user-select: none; }
.plane svg { cursor: crosshair; }
.two { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 14px; align-items: start; }
.facts { display: grid; grid-template-columns: max-content 1fr; gap: 4px 12px; font-size: 0.92rem; align-items: baseline; }
.facts dt { color: var(--muted); font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.06em; font-weight: 600; }
.facts dd { margin: 0; font-family: var(--font-math); }
.mini { font-size: 0.82rem; padding: 4px 9px; }
input[type=number] { font: inherit; font-family: var(--font-mono); font-size: 0.9rem; width: 84px; padding: 4px 6px; border: 1px solid var(--line); border-radius: 6px; background: var(--bg); color: var(--fg); }
.fx { font-family: var(--font-math); font-size: 1.05rem; overflow-x: auto; white-space: nowrap; padding-bottom: 2px; }
.fx sup { font-size: 0.72em; }
.frac { display: inline-flex; flex-direction: column; vertical-align: middle; text-align: center; margin: 0 2px; }
.frac > span:first-child { border-bottom: 1px solid currentColor; padding: 0 3px; }
.frac > span:last-child { padding: 0 3px; }
.box { display: inline-block; min-width: 3.2em; padding: 1px 6px; border: 1.5px solid var(--fg); border-radius: 3px; text-align: center; font-family: var(--font-mono); font-style: normal; margin: 0 2px; }
</style>
"""

PZLIB = r"""
/* ---------- complex numbers [re, im] ---------- */
const cx = (re, im = 0) => [re, im];
const cadd = (a, b) => [a[0] + b[0], a[1] + b[1]];
const csub = (a, b) => [a[0] - b[0], a[1] - b[1]];
const cmul = (a, b) => [a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0]];
const cdiv = (a, b) => { const d = b[0] * b[0] + b[1] * b[1]; return [(a[0] * b[0] + a[1] * b[1]) / d, (a[1] * b[0] - a[0] * b[1]) / d]; };
const cscale = (a, k) => [a[0] * k, a[1] * k];
const cabs = (a) => Math.hypot(a[0], a[1]);
const carg = (a) => Math.atan2(a[1], a[0]);
const cexp = (a) => { const e = Math.exp(a[0]); return [e * Math.cos(a[1]), e * Math.sin(a[1])]; };
const cpowi = (a, n) => { let r = [1, 0]; for (let i = 0; i < n; i++) r = cmul(r, a); return r; };
const cconj = (a) => [a[0], -a[1]];
/* ---------- polynomials: ascending complex coefficient arrays ---------- */
function pmul(a, b) { const r = Array.from({ length: a.length + b.length - 1 }, () => [0, 0]); a.forEach((x, i) => b.forEach((y, j) => { r[i + j] = cadd(r[i + j], cmul(x, y)); })); return r; }
function padd(a, b) { const n = Math.max(a.length, b.length); const r = []; for (let i = 0; i < n; i++) r.push(cadd(a[i] || [0, 0], b[i] || [0, 0])); return r; }
function pscale(a, k) { return a.map((c) => cmul(c, typeof k === "number" ? [k, 0] : k)); }
function pfromRoots(roots) { let p = [[1, 0]]; roots.forEach((r) => { p = pmul(p, [[-r[0], -r[1]], [1, 0]]); }); return p; }
function peval(p, x) { let r = [0, 0]; for (let i = p.length - 1; i >= 0; i--) r = cadd(cmul(r, x), p[i]); return r; }
function pshift(p, c) { const q = p.map((x) => x.slice()); const n = q.length - 1; for (let i = 0; i < n; i++) for (let j = n - 1; j >= i; j--) q[j] = cadd(q[j], cmul(c, q[j + 1])); return q; } // q(u) = p(u + c)
function preal(p) { return p.map((c) => c[0]); }
function ppow(p, k) { let r = [[1, 0]]; for (let i = 0; i < k; i++) r = pmul(r, p); return r; }
/* ---------- partial fractions: N(s) / prod(s - p_i) ---------- */
// num: ascending complex coeffs; poles: list of complex. Returns [{p, m, A:[A1..Am]}] with term A_k/(s-p)^k
function residues(num, poles, tol = 1e-7) {
  const groups = [];
  poles.forEach((p) => { const g = groups.find((q) => cabs(csub(q.p, p)) < tol); if (g) g.m++; else groups.push({ p: p.slice(), m: 1 }); });
  groups.forEach((g) => {
    const others = []; groups.forEach((h) => { if (h !== g) for (let i = 0; i < h.m; i++) others.push(h.p); });
    const N = pshift(num, g.p), Q = pshift(pfromRoots(others), g.p);
    const c = [];
    for (let j = 0; j < g.m; j++) { let s = N[j] ? N[j].slice() : [0, 0]; for (let i = 1; i <= j; i++) if (Q[i]) s = csub(s, cmul(Q[i], c[j - i])); c.push(cdiv(s, Q[0])); }
    g.A = []; for (let k = 1; k <= g.m; k++) g.A.push(c[g.m - k]);
  });
  return groups;
}
const fact = (n) => (n <= 1 ? 1 : n * fact(n - 1));
const binom = (n, k) => { if (k < 0 || n < k) return 0; let r = 1; for (let i = 0; i < k; i++) r = (r * (n - i)) / (i + 1); return r; };
// inverse Laplace of a strictly proper N/D from residue groups
function ilaplace(groups, t) { let s = [0, 0]; groups.forEach((g) => { const e = cexp(cscale(g.p, t)); g.A.forEach((A, i) => { s = cadd(s, cmul(cscale(A, Math.pow(t, i) / fact(i)), e)); }); }); return s[0]; }
/* ---------- rational functions from zeros / poles / gain ---------- */
function ratFromPZ(K, zeros, poles) { return { num: pscale(pfromRoots(zeros), K), poles: poles.map((p) => p.slice()) }; }
function ratEval(K, zeros, poles, s) { let v = [K, 0]; zeros.forEach((z) => { v = cmul(v, csub(s, z)); }); poles.forEach((p) => { v = cdiv(v, csub(s, p)); }); return v; }
// DT sequence by long division (power series in 1/z) of K*prod(z - z_i)/prod(z - p_i), deg num <= deg den
function zseries(K, zeros, poles, N) {
  const d = poles.length, m = zeros.length; if (m > d) return null;
  const nu = preal(pscale(pfromRoots(zeros), K)), de = preal(pfromRoots(poles));
  const b = [], a = []; for (let j = 0; j <= d; j++) { b.push(nu[d - j] || 0); a.push(de[d - j]); }
  const f = []; for (let n = 0; n < N; n++) { let v = n < b.length ? b[n] : 0; for (let k = 1; k <= d && k <= n; k++) v -= a[k] * f[n - k]; f.push(v / a[0]); }
  return f;
}
/* ---------- number formatting ---------- */
const MINUS = "−";
function nfrac(v, d = 4) {
  if (!isFinite(v)) return "∞";
  if (Math.abs(v) < 1e-10) return "0";
  const sgn = v < 0 ? MINUS : ""; const a = Math.abs(v);
  if (Math.abs(a - Math.round(a)) < 1e-9) return sgn + Math.round(a);
  if (Math.abs(a * 1e4 - Math.round(a * 1e4)) < 1e-6) return sgn + String(Math.round(a * 1e4) / 1e4);
  const gcd = (x, y) => (y ? gcd(y, x % y) : x);
  for (let q = 3; q <= 12; q++) { const p = Math.round(a * q); if (p && Math.abs(a - p / q) < 1e-9 && gcd(p, q) === 1) return sgn + p + "/" + q; }
  return sgn + String(Math.round(a * Math.pow(10, d)) / Math.pow(10, d));
}
function npi(v) { // angle as multiple of π if nice
  if (Math.abs(v) < 1e-10) return "0";
  const r = v / Math.PI, sgn = r < 0 ? MINUS : "", a = Math.abs(r);
  for (let q = 1; q <= 12; q++) { const p = Math.round(a * q); if (p && Math.abs(a - p / q) < 1e-9) return sgn + (p === 1 ? "" : p) + "π" + (q === 1 ? "" : "/" + q); }
  return sgn + String(Math.round(Math.abs(v) * 1e4) / 1e4);
}
function sig2(v) { // like the exam: two significant digits
  if (Math.abs(v) < 1e-10) return "0";
  if (Math.abs(v - Math.round(v)) < 1e-9) return (v < 0 ? MINUS : "") + Math.abs(Math.round(v));
  const s = Math.abs(v).toPrecision(2); return (v < 0 ? MINUS : "") + (s.includes("e") ? String(Number(s)) : s);
}
// polynomial (real, ascending) -> "3z² − 2z" text
const SUP = { 0: "⁰", 1: "¹", 2: "²", 3: "³", 4: "⁴", 5: "⁵", 6: "⁶", 7: "⁷", 8: "⁸", 9: "⁹" };
function ptext(p, v = "s") {
  let out = "";
  for (let i = p.length - 1; i >= 0; i--) {
    const c = p[i]; if (Math.abs(c) < 1e-10) continue;
    const a = Math.abs(c), sg = c < 0 ? " " + MINUS + " " : out ? " + " : "";
    const cs = i > 0 && Math.abs(a - 1) < 1e-10 ? "" : nfrac(a);
    out += (out ? sg : c < 0 ? MINUS : "") + cs + (i > 0 ? v + (i > 1 ? SUP[i] : "") : "");
  }
  return out || "0";
}
// linear factor text (v − r) for a real r
function lin(v, r) { return Math.abs(r) < 1e-10 ? v : "(" + v + (r > 0 ? " " + MINUS + " " : " + ") + nfrac(Math.abs(r)) + ")"; }
// factored text of the product prod(v - r) for a list of complex roots (pairs as quadratic)
function ftext(roots, v = "s") {
  const parts = []; const used = roots.map(() => false);
  roots.forEach((r, i) => {
    if (used[i]) return; used[i] = true;
    if (Math.abs(r[1]) < 1e-9) { parts.push(lin(v, r[0])); return; }
    const j = roots.findIndex((q, k) => !used[k] && Math.abs(q[0] - r[0]) < 1e-9 && Math.abs(q[1] + r[1]) < 1e-9);
    if (j >= 0) used[j] = true;
    parts.push("(" + ptext([r[0] * r[0] + r[1] * r[1], -2 * r[0], 1], v) + ")");
  });
  // collapse equal neighbours into powers
  const out = []; parts.forEach((p) => { const last = out[out.length - 1]; if (last && last.p === p) last.k++; else out.push({ p, k: 1 }); });
  return out.map((o) => (o.k > 1 ? o.p + SUP[o.k] : o.p)).join("·") || "1";
}
function fracHTML(top, bot) { return `<span class="frac"><span>${top}</span><span>${bot}</span></span>`; }
/* ---------- closed-form text of a time signal from residue groups ---------- */
// kind "s": sum A_k t^(k-1)/(k-1)! e^{pt};  kind "z" (groups of F(z)/z): sum A_k C(n,k-1) p^(n-k+1)
function termsText(groups, kind, nv = "n") {
  const terms = []; // {c, basis}
  const exps = (a) => (Math.abs(a) < 1e-10 ? "" : "e<sup>" + (a < 0 ? MINUS : "") + (Math.abs(Math.abs(a) - 1) < 1e-10 ? "" : nfrac(Math.abs(a))) + "t</sup>");
  const pw = (r) => (Math.abs(r - 1) < 1e-10 ? "" : (r < 0 ? "(" + nfrac(r) + ")" : nfrac(r)) + "<sup>" + nv + "</sup>");
  const tp = (k) => (k === 0 ? "" : k === 1 ? "t" : "t<sup>" + k + "</sup>");
  const np = (k) => (k === 0 ? "" : k === 1 ? nv : k === 2 ? `${nv}(${nv}−1)` : `C(${nv},${k})`);
  const arg = (b, v) => { if (Math.abs(b - 1) < 1e-10) return v; const c = kind === "z" ? npi(b) : nfrac(b); return c + (/[π/]/.test(c) ? "·" : "") + v; };
  const order = groups.slice().sort((a, b) => b.p[0] - a.p[0] || b.p[1] - a.p[1]);
  order.forEach((g) => {
    if (g.p[1] < -1e-9) return;
    const cplx = g.p[1] > 1e-9;
    const idx = g.A.map((_, i) => i); if (kind === "s" && cabs(g.p) < 1e-10) idx.reverse();
    idx.forEach((i) => { const A = g.A[i];
      if (kind === "s") {
        const f = 1 / fact(i);
        if (!cplx) { terms.push({ c: A[0] * f, b: [tp(i), exps(g.p[0])].filter(Boolean).join("·") }); }
        else {
          const e = [tp(i), exps(g.p[0])].filter(Boolean).join("·");
          terms.push({ c: 2 * A[0] * f, b: [e, "cos(" + arg(g.p[1], "t") + ")"].filter(Boolean).join("·") });
          terms.push({ c: -2 * A[1] * f, b: [e, "sin(" + arg(g.p[1], "t") + ")"].filter(Boolean).join("·") });
        }
      } else {
        if (cabs(g.p) < 1e-10) { terms.push({ c: A[0], b: "δ[" + (i === 0 ? nv : nv + "−" + i) + "]", delta: true }); return; }
        const Ap = cdiv(A, cpowi(g.p, i)); // A_k / p^(k-1), basis C(n,k-1) p^n
        const nb = i === 0 ? "" : i === 1 ? (nv.length > 1 ? "(" + nv + ")" : nv) : np(i) + "/" + fact(i);
        if (!cplx) terms.push({ c: Ap[0], b: [nb, pw(g.p[0])].filter(Boolean).join("·") });
        else {
          const r = cabs(g.p), w = carg(g.p), e = [nb, pw(r)].filter(Boolean).join("·");
          terms.push({ c: 2 * Ap[0], b: [e, "cos(" + arg(w, nv) + ")"].filter(Boolean).join("·") });
          terms.push({ c: -2 * Ap[1], b: [e, "sin(" + arg(w, nv) + ")"].filter(Boolean).join("·") });
        }
      }
    });
  });
  let s = "";
  terms.forEach((q) => {
    if (Math.abs(q.c) < 1e-9) return;
    const a = Math.abs(q.c), one = Math.abs(a - 1) < 1e-9 && q.b;
    const body = (one ? "" : nfrac(a)) + (q.b ? (one ? "" : "·") + q.b : "");
    s += (s ? (q.c < 0 ? " − " : " + ") : q.c < 0 ? MINUS : "") + body;
  });
  return s || "0";
}
function wrapSig(body, sg) { return (/ [+−] /.test(body) ? "(" + body + ")" : body) + "·" + sg; }
// discrete closed form with an optional pure delay d: returns {text, d}
function zClosedForm(K, zeros, poles) {
  const at0 = (L) => L.filter((r) => cabs(r) < 1e-9).length;
  const e = at0(zeros) - at0(poles), rel = poles.length - zeros.length;
  let d = 0, Z = zeros.slice(), P = poles.slice();
  if (e <= 0 && 1 - e <= rel) { d = 1 - e; for (let i = 0; i < d; i++) { const j = P.findIndex((r) => cabs(r) < 1e-9); if (j >= 0) P.splice(j, 1); else Z.push([0, 0]); } }
  // F~/z : remove one zero at 0 (or add a pole at 0)
  const j0 = Z.findIndex((r) => cabs(r) < 1e-9); if (j0 >= 0) Z.splice(j0, 1); else P.push([0, 0]);
  const groups = residues(pscale(pfromRoots(Z), K), P);
  const nv = d ? "n−" + d : "n";
  return { text: termsText(groups, "z", nv), d, groups };
}
/* ---------- pole-zero plane with dragging ---------- */
// st: {kind:'s'|'z', view:[x0,x1,y0,y1], items:[{t:'p'|'z', re, im, pair}], sel, snap, maxH, readonly,
//      extra:[{re,im,t,color,op}], paths:[{pts,color}], onChange()}
function expandItems(items, t) { const L = []; items.forEach((it) => { if (it.t !== t) return; L.push([it.re, it.im]); if (it.pair) L.push([it.re, -it.im]); }); return L; }
function makePlane(el, st) {
  el.classList.add("plane");
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg"); el.appendChild(svg);
  let geo = null, drag = null;
  function layout() {
    let [x0, x1, y0, y1] = st.view; const W = Math.max(240, el.clientWidth || 360);
    let H = (W * (y1 - y0)) / (x1 - x0); const maxH = st.maxH || 360;
    if (H > maxH) { const k = maxH / H; const cx0 = (x0 + x1) / 2; const hw = ((x1 - x0) / 2) / k; x0 = cx0 - hw; x1 = cx0 + hw; H = maxH; }
    const sx = (x) => ((x - x0) / (x1 - x0)) * W, sy = (y) => ((y1 - y) / (y1 - y0)) * H;
    geo = { W, H, x0, x1, y0, y1, sx, sy, ix: (px) => x0 + (px / W) * (x1 - x0), iy: (py) => y1 - (py / H) * (y1 - y0) };
  }
  function draw() {
    layout(); const { W, H, x0, x1, y0, y1, sx, sy } = geo;
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`); svg.setAttribute("width", W); svg.setAttribute("height", H);
    svg.setAttribute("role", "img"); svg.setAttribute("aria-label", (st.kind === "z" ? "z" : "s") + "-Ebene");
    let s = "";
    if (st.kind === "s") s += `<rect x="0" y="0" width="${Math.max(0, sx(0))}" height="${H}" fill="${css("--win")}"/>`;
    else s += `<circle cx="${sx(0)}" cy="${sy(0)}" r="${sx(1) - sx(0)}" fill="${css("--win")}" stroke="${css("--x")}" stroke-width="1.4"/>`;
    const step = niceStep(x1 - x0, Math.max(4, Math.floor(W / 60)));
    for (let v = Math.ceil(x0 / step) * step; v <= x1 + 1e-9; v += step) { if (Math.abs(v) < 1e-9) continue; s += `<line x1="${sx(v)}" x2="${sx(v)}" y1="0" y2="${H}" stroke="${css("--grid")}"/><text x="${sx(v)}" y="${Math.min(H - 4, Math.max(12, sy(0) + 14))}" text-anchor="middle">${fmt(v, 2)}</text>`; }
    for (let v = Math.ceil(y0 / step) * step; v <= y1 + 1e-9; v += step) { if (Math.abs(v) < 1e-9) continue; s += `<line x1="0" x2="${W}" y1="${sy(v)}" y2="${sy(v)}" stroke="${css("--grid")}"/><text x="${Math.min(W - 4, Math.max(18, sx(0) - 5))}" y="${sy(v) + 4}" text-anchor="end">${fmt(v, 2)}i</text>`; }
    s += `<line x1="0" x2="${W}" y1="${sy(0)}" y2="${sy(0)}" stroke="${css("--muted")}"/><line x1="${sx(0)}" x2="${sx(0)}" y1="0" y2="${H}" stroke="${css("--muted")}"/>`;
    s += `<text x="${W - 4}" y="${sy(0) - 6}" text-anchor="end" style="font-style:italic">Re</text><text x="${sx(0) + 6}" y="12" style="font-style:italic">Im</text>`;
    (st.paths || []).forEach((p) => { if (p.pts.length < 2) return; s += `<path d="${p.pts.map((q, i) => (i ? "L" : "M") + sx(q[0]).toFixed(1) + "," + sy(q[1]).toFixed(1)).join(" ")}" fill="none" stroke="${col(p.color)}" stroke-width="1.3" stroke-dasharray="${p.dash || "3 3"}" opacity="0.7"/>`; });
    const marks = []; // for multiplicity labels
    const mark = (re, im, t, c, op, selected, big) => {
      const X = sx(re), Y = sy(im); const r = big ? 7 : 6;
      if (selected) s += `<circle cx="${X}" cy="${Y}" r="13" fill="none" stroke="${css("--fg")}" stroke-width="1.2" stroke-dasharray="3 2"/>`;
      if (t === "p") s += `<path d="M${X - r},${Y - r}L${X + r},${Y + r}M${X - r},${Y + r}L${X + r},${Y - r}" stroke="${c}" stroke-width="2.6" stroke-linecap="round" opacity="${op}"/>`;
      else s += `<circle cx="${X}" cy="${Y}" r="${r}" fill="${css("--panel")}" fill-opacity="0.6" stroke="${c}" stroke-width="2.2" opacity="${op}"/>`;
      const m = marks.find((q) => q.t === t && Math.abs(q.re - re) < 1e-9 && Math.abs(q.im - im) < 1e-9 && q.c === c);
      if (m) m.k++; else marks.push({ re, im, t, c, k: 1 });
    };
    (st.extra || []).forEach((e) => mark(e.re, e.im, e.t, col(e.color), e.op ?? 1, false, false));
    (st.items || []).forEach((it, i) => {
      const c = col(it.t === "p" ? st.pcolor || "--g" : st.zcolor || "--x");
      mark(it.re, it.im, it.t, c, 1, st.sel === i, true); if (it.pair) mark(it.re, -it.im, it.t, c, 1, st.sel === i, true);
    });
    marks.forEach((m) => { if (m.k > 1) s += `<text x="${sx(m.re) + 9}" y="${sy(m.im) - 9}" style="fill:${m.c};font-weight:600">${m.k}</text>`; });
    svg.innerHTML = s;
  }
  const pos = (ev) => { const r = svg.getBoundingClientRect(); return [((ev.clientX - r.left) / r.width) * geo.W, ((ev.clientY - r.top) / r.height) * geo.H]; };
  svg.addEventListener("pointerdown", (ev) => {
    if (st.readonly) return;
    const [px, py] = pos(ev); let best = -1, bd = 22, mir = false;
    (st.items || []).forEach((it, i) => {
      const d1 = Math.hypot(geo.sx(it.re) - px, geo.sy(it.im) - py); if (d1 < bd) { bd = d1; best = i; mir = false; }
      if (it.pair) { const d2 = Math.hypot(geo.sx(it.re) - px, geo.sy(-it.im) - py); if (d2 < bd) { bd = d2; best = i; mir = true; } }
    });
    if (best < 0) { if (st.sel != null) { st.sel = null; st.onChange && st.onChange("select"); } return; }
    drag = { i: best, mir, moved: false }; st.sel = best; svg.setPointerCapture(ev.pointerId); ev.preventDefault(); st.onChange && st.onChange("select");
  });
  svg.addEventListener("pointermove", (ev) => {
    if (!drag) return; const [px, py] = pos(ev); const it = st.items[drag.i]; const sn = st.snap || 0.1;
    let re = Math.round(geo.ix(px) / sn) * sn, im = Math.round(geo.iy(py) / sn) * sn;
    re = Math.max(geo.x0, Math.min(geo.x1, re)); re = Math.round(re * 1e6) / 1e6; im = Math.round(im * 1e6) / 1e6;
    if (it.fixRe != null) re = it.fixRe;
    if (it.pair) { im = Math.abs(im); } else im = 0;
    if (Math.abs(re - it.re) > 1e-12 || Math.abs(im - it.im) > 1e-12) { it.re = re; it.im = im; drag.moved = true; st.onChange && st.onChange("drag"); }
  });
  const end = () => { if (drag) { drag = null; st.onChange && st.onChange("end"); } };
  svg.addEventListener("pointerup", end); svg.addEventListener("pointercancel", end);
  return { draw };
}
/* editor: add / remove items, numeric fields for the selected one */
function makeEditor(el, st, opts) {
  const o = Object.assign({ maxPoles: 6, strict: true }, opts || {});
  el.innerHTML = `<div class="seg" role="group" aria-label="Pole und Nullstellen">
    <button class="mini" data-a="p">+ Pol</button><button class="mini" data-a="pp">+ Polpaar</button>
    <button class="mini" data-a="z">+ Nullstelle</button><button class="mini" data-a="zp">+ Nullstellenpaar</button>
    <button class="mini" data-a="del">Auswahl löschen</button></div>
    <div class="row" style="margin-top:6px"><span class="label">Auswahl</span><span class="note" data-r="none">tap a × or ○ (or drag it)</span>
    <span data-r="ed" hidden>Re <input type="number" step="${st.snap || 0.1}" data-f="re" aria-label="Realteil"> Im <input type="number" step="${st.snap || 0.1}" data-f="im" aria-label="Imaginärteil"></span></div>`;
  const cnt = (t) => expandItems(st.items, t).length;
  el.querySelectorAll("button").forEach((b) => b.addEventListener("click", () => {
    const a = b.dataset.a;
    if (a === "del") { if (st.sel != null) { st.items.splice(st.sel, 1); st.sel = null; } }
    else {
      const t = a[0], pair = a.length === 2, add = pair ? 2 : 1;
      if (t === "p" && cnt("p") + add > o.maxPoles) return o.warn && o.warn("Höchstens " + o.maxPoles + " Pole.");
      if (t === "z" && cnt("z") + add > cnt("p") - (o.strict ? 1 : 0)) return o.warn && o.warn(o.strict ? "Zählergrad muss kleiner als der Nennergrad bleiben: erst einen Pol hinzufügen." : "Zählergrad darf den Nennergrad nicht übersteigen.");
      const d = o.defaults[a]; st.items.push({ t, re: d[0], im: pair ? d[1] : 0, pair }); st.sel = st.items.length - 1;
    }
    st.onChange && st.onChange("edit");
  }));
  el.querySelectorAll("input").forEach((inp) => inp.addEventListener("change", () => {
    const it = st.items[st.sel]; if (!it) return; let v = parseFloat(inp.value); if (!isFinite(v)) return;
    if (inp.dataset.f === "re") it.re = v; else { it.im = it.pair ? Math.abs(v) : 0; }
    st.onChange && st.onChange("edit");
  }));
  return {
    sync() {
      const it = st.items[st.sel]; el.querySelector('[data-r="none"]').hidden = !!it; el.querySelector('[data-r="ed"]').hidden = !it;
      if (it) { const [r, i] = el.querySelectorAll("input"); if (document.activeElement !== r) r.value = +it.re.toFixed(4); if (document.activeElement !== i) i.value = +it.im.toFixed(4); i.disabled = !it.pair; }
    },
  };
}
function presetButtons(el, list, onPick) {
  el.innerHTML = ""; list.forEach((p, i) => { const b = document.createElement("button"); b.className = "mini"; b.dataset.key = String(i); b.textContent = p.name; b.title = p.title || ""; b.addEventListener("click", () => onPick(i)); el.appendChild(b); });
}
"""
