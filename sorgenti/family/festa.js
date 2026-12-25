/* Family · la piccola festa.
   - 24 dicembre: fuochi d'artificio e «Buon Natale!»
   - compleanni (data di nascita scritta in Regia): la torta con le candeline. Chi festeggia legge «Tanti auguri, …!» e spegne le candeline
     con un tocco (poi coriandoli e palloncini); gli altri leggono «Oggi è il compleanno di …» davanti alla torta accesa.
   Compare alla prima apertura del giorno; si chiude toccando (o da sola dopo qualche secondo).
   Con «Riduci movimento» niente movimento: le scintille ferme (Natale) o la torta ferma con le candeline accese, e il testo.
   Uso: FM_FESTA.oggi(FM, lettera) → { k, titolo, sotto } (nei compleanni anche scena: "torta", anni, colore, tu) oppure null;  FM_FESTA.mostra(quello, poi). */
(function () {
  const fermo = () => { try { return matchMedia("(prefers-reduced-motion: reduce)").matches; } catch (e) { return false; } };
  const X = v => String(v == null ? "" : v).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const due = n => String(n).padStart(2, "0");
  const elenco = a => a.length < 2 ? a.join("") : a.slice(0, -1).join(", ") + " e " + a[a.length - 1];

  /* che festa c'è oggi per questa persona (lettera dell'app, «r» per Regia) */
  function oggi(FM, io, d) {
    d = d || new Date(); const md = due(d.getMonth() + 1) + "-" + due(d.getDate()), anno = d.getFullYear();
    let comp = {}; try { comp = (FM.compleanni && FM.compleanni()) || {}; } catch (e) {}
    const nomeDi = c => { const n = String((FM.nome && FM.nome(c)) || ""); return /^Ingresso /.test(n) ? "" : n; };
    let nas = {}; try { nas = (FM.nascite && FM.nascite()) || {}; } catch (e) {}
    const anni = c => { const a = nas[c] && nas[c].anno ? anno - nas[c].anno : 0; return a > 0 && a < 130 ? a : null; }; // gli anni che compie, se Regia ha scritto l'anno
    const coloreDi = c => { try { return (FM.colore && FM.colore(c)) || ""; } catch (e) { return ""; } }; // il colore del tondino di quella persona: la glassa della torta
    const bisestile = anno % 4 === 0 && (anno % 100 !== 0 || anno % 400 === 0);
    const chi = Object.keys(comp).filter(c => comp[c] === md || (comp[c] === "02-29" && md === "03-01" && !bisestile)); // nato il 29 febbraio: negli anni normali si festeggia il 1° marzo
    const io_ = chi.includes(io), altriC = chi.filter(c => c !== io && nomeDi(c)), altri = altriC.map(nomeDi);
    if (md === "12-24") return { k: "natale-" + anno, titolo: "Buon Natale!", sotto: "Auguri da tutta la famiglia 🎄" + (io_ ? " e tanti auguri di buon compleanno 🎂" : altri.length ? " · oggi è anche il compleanno di " + elenco(altri) + " 🎂" : "") };
    if (io_) { const n = nomeDi(io); return { k: "comp-" + io + "-" + anno, anni: anni(io), scena: "torta", tu: true, colore: coloreDi(io), titolo: "Tanti auguri" + (n ? ", " + n : "") + "!", sotto: "Buon compleanno da tutta la famiglia 🎂" + (altri.length ? " · oggi festeggia anche " + elenco(altri) : "") }; }
    if (altri.length) return { k: "comp-" + chi.join("") + "-" + anno, anni: altri.length === 1 ? anni(altriC[0]) : null, scena: "torta", colore: altri.length === 1 ? coloreDi(altriC[0]) : "", titolo: "Oggi è il compleanno di " + elenco(altri) + "!", sotto: FM.chatAttiva && FM.chatAttiva() ? "Scrivi i tuoi auguri in Messaggi 💬🎂" : "Non dimenticare gli auguri 🎂" };
    return null;
  }

  /* conto alla rovescia (in Oggi, in tutte le app): la prossima festa. Natale negli ultimi 10 giorni; i compleanni da 30 giorni prima
     (da 30 a 11 una riga sottile, negli ultimi 10 il riquadro blu). Vince la più vicina; il giorno stesso c'è «Rivedi la festa» */
  function prossima(FM, io, d) {
    d = d || new Date(); const o = new Date(d.getFullYear(), d.getMonth(), d.getDate());
    const fra = md => { const [m, g] = md.split("-").map(Number); let t = new Date(o.getFullYear(), m - 1, g); if (t < o) t = new Date(o.getFullYear() + 1, m - 1, g); return { gg: Math.round((t - o) / 864e5), anno: t.getFullYear() }; };
    let nas = {}; try { nas = (FM.nascite && FM.nascite()) || {}; } catch (e) {}
    if (!Object.keys(nas).length) { try { const c = (FM.compleanni && FM.compleanni()) || {}; Object.keys(c).forEach(k => { nas[k] = { md: c[k], anno: null }; }); } catch (e) {} }
    const nomeDi = c => { const n = String((FM.nome && FM.nome(c)) || ""); return /^Ingresso /.test(n) ? "" : n; };
    const cand = [], nat = fra("12-24"); if (nat.gg <= 10) cand.push({ gg: nat.gg, e: "🎄", t: "Natale" });
    const perGiorno = {}; Object.keys(nas).forEach(k => { const f = fra(nas[k].md); (perGiorno[f.gg] = perGiorno[f.gg] || []).push({ k, anni: nas[k].anno ? f.anno - nas[k].anno : null }); });
    Object.keys(perGiorno).forEach(gg => { const l = perGiorno[gg], mio = l.find(x => x.k === io), altri = l.filter(x => x.k !== io && nomeDi(x.k));
      if (mio) cand.push({ gg: +gg, e: "🎂", t: "Il tuo compleanno", tu: true, anni: mio.anni > 0 && mio.anni < 130 ? mio.anni : null });
      else if (altri.length) cand.push({ gg: +gg, e: "🎂", t: "Compleanno di " + elenco(altri.map(x => nomeDi(x.k))), anni: altri.length === 1 && altri[0].anni > 0 && altri[0].anni < 130 ? altri[0].anni : null }); });
    const v = cand.filter(x => x.gg >= 1 && x.gg <= 30).sort((a, b) => a.gg - b.gg);
    return v.length ? v[0] : null;
  }
  /* il riquadrino: «🎄 Natale · tra 7 giorni», «🎂 Compleanno di … · domani · compie 25 anni»; da lontano (più di 10 giorni) una riga sottile, senza gli anni */
  function conto(FM, io, d) {
    const p = prossima(FM, io, d); if (!p) return ""; const lieve = p.gg > 10;
    return `<div class="fm-conto${lieve ? " lieve" : ""}" role="note"><span class="e" aria-hidden="true">${p.e}</span><span class="t"><b>${X(p.t)}</b>${p.anni && !lieve ? `<small>${p.tu ? "compirai" : "compie"} ${+p.anni} anni</small>` : ""}</span><span class="n">${p.gg === 1 ? "<b>domani</b>" : `<small>tra</small><b>${+p.gg}</b><small>giorni</small>`}</span></div>`;
  }
  const CSS_CONTO = `.fm-conto{display:flex;align-items:center;gap:10px;margin:0 0 12px;padding:9px 14px;border-radius:16px;background:linear-gradient(100deg,#1c2766,#3a2c7a);color:#fff;font-family:-apple-system,system-ui,sans-serif}
.fm-conto .e{font-size:24px}.fm-conto .t{flex:1;min-width:0}.fm-conto .t b{display:block;font-size:15px;line-height:1.2}.fm-conto .t small,.fm .fm-conto .t small{display:block;font-size:13px;color:#e4e6ff}
.fm-conto .n{display:flex;align-items:baseline;gap:4px;flex:none}.fm-conto .n b{font-size:26px;font-weight:800;color:#ffd166;line-height:1}.fm-conto .n small,.fm .fm-conto .n small{font-size:13px;color:#e4e6ff}
.fm-conto.lieve{padding:7px 12px;border-radius:12px;background:var(--fm-card);color:var(--fm-ink);box-shadow:inset 0 0 0 1px var(--fm-line)}
.fm-conto.lieve .e{font-size:18px}.fm-conto.lieve .t b{font-size:15px;font-weight:600}
.fm-conto.lieve .n b{font-size:17px;color:var(--fm-ink)}.fm-conto.lieve .n small,.fm .fm-conto.lieve .n small{color:var(--fm-mut)}`;
  if (!document.getElementById("fmContoCss")) { const st = document.createElement("style"); st.id = "fmContoCss"; st.textContent = CSS_CONTO; (document.head || document.documentElement).appendChild(st); }

  const CSS = `.fm-festa{position:fixed;inset:0;z-index:2147483000;display:grid;place-items:center;padding:24px;cursor:pointer;
  background:radial-gradient(ellipse at 50% 115%,#24306e 0%,#0d1336 52%,#05060f 100%);color:#fff;animation:fmFestaIn .45s ease-out;-webkit-user-select:none;user-select:none}
.fm-festa.dentro{position:absolute;border-radius:inherit;overflow:hidden}.fm-festa.via{opacity:0;transition:opacity .6s}.fm-festa canvas{position:absolute;inset:0;width:100%;height:100%}
.fm-festa .tx{position:relative;text-align:center;max-width:440px;opacity:0;transform:scale(.9);transition:opacity .7s,transform .7s cubic-bezier(.2,1.4,.4,1)}
.fm-festa.su .tx{opacity:1;transform:none}
.fm-festa h1,.fm-festa p{text-wrap:balance}.fm-festa h1{margin:0 0 10px;font:800 34px/1.15 -apple-system,system-ui,sans-serif;text-shadow:0 0 18px rgba(255,214,102,.55),0 2px 4px rgba(0,0,0,.5)}
.fm-festa p{margin:0;font:600 17px/1.4 -apple-system,system-ui,sans-serif;color:#e8ecff;text-shadow:0 1px 3px rgba(0,0,0,.6)}
.fm-festa small{position:absolute;left:0;right:0;bottom:calc(env(safe-area-inset-bottom) + 26px);text-align:center;font:600 14px -apple-system,system-ui,sans-serif;color:#c9d0f5;opacity:0;transition:opacity .6s}
.fm-festa.tocca small{opacity:.9}
.fm-festa .fermo{position:absolute;inset:0;pointer-events:none;font-size:44px}
.fm-festa .fermo span{position:absolute}
.fm-festa.torta{background:radial-gradient(ellipse at 50% 104%,#4a2f63 0%,#1b1f52 44%,#070819 100%)}
.fm-festa.torta .tx{position:absolute;z-index:1;top:22.5%;left:0;right:0;margin:0 auto;padding:0 22px;box-sizing:border-box}
.fm-festa.torta .tx::before{content:"";position:absolute;z-index:-1;inset:-26px -6px;background:radial-gradient(closest-side,rgba(7,8,25,.5),rgba(7,8,25,0))}
.fm-festa.torta h1{color:#fff}
.fm-festa .vh{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
@media (min-width:700px) and (min-height:700px){.fm-festa.torta .tx{max-width:640px}.fm-festa.torta h1{font-size:44px}.fm-festa.torta p{font-size:20px}.fm-festa.torta small{font-size:16px}}
@keyframes fmFestaIn{from{opacity:0}to{opacity:1}}`;

  const COLORI = [["#ffd166", "#fff3c4"], ["#ef476f", "#ffc2d1"], ["#06d6a0", "#c4ffee"], ["#4cc9f0", "#d4f3ff"], ["#f77f00", "#ffd9b3"], ["#c77dff", "#ecd7ff"], ["#ffffff", "#ffffff"]];

  /* ---------- la torta con le candeline (compleanni) ----------
     Scena su canvas, uguale per tutti: i festoni si srotolano, la torta sale, le candeline si accendono una a una (le cifre degli anni, oppure
     cinque candeline se l'anno non c'è); chi festeggia le spegne con un tocco (fumo), poi coriandoli e palloncini. Il movimento è calcolato a passi
     fissi di 1/60 di secondo e i numeri casuali hanno un seme (7): la scena è sempre la stessa. Piani, da lontano a vicino: luci sfocate e festone
     chiaro, palloncini dietro, festone, torta, palloncini e coriandoli davanti. La luce è quella calda delle candeline. */
  const PASSO = 1000 / 60, T_FERMA = 3900 /* «Riduci movimento»: il momento che si mostra fermo (festoni stesi, candeline accese) */, TAU = Math.PI * 2;
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x)), lerp = (a, b, k) => a + (b - a) * k, COL = COLORI.map(c => c[0]);
  const mul = a => () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const fuori = k => 1 - Math.pow(1 - clamp(k, 0, 1), 3);
  const molla = k => { k = clamp(k, 0, 1); const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(k - 1, 3) + c1 * Math.pow(k - 1, 2); };
  const rgb = h => { const n = parseInt(h.slice(1), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; };
  const mix = (a, b, k) => { const A = rgb(a), B = rgb(b); return "rgb(" + A.map((v, i) => Math.round(lerp(v, B[i], k))).join(",") + ")"; };
  const tela = (w, h) => { const c = document.createElement("canvas"); c.width = Math.ceil(w); c.height = Math.ceil(h); return c; };
  const FONT_T = 'ui-rounded,"SF Pro Rounded","Arial Rounded MT Bold","Nunito",-apple-system,system-ui,sans-serif';
  /* un alone morbido già pronto (sfumatura a cerchio), da copiare: costa molto meno delle ombre sfocate */
  function alone(r, col, fine) { const c = tela(r * 2, r * 2), g = c.getContext("2d"), gr = g.createRadialGradient(r, r, 0, r, r, r); gr.addColorStop(0, col); gr.addColorStop(1, fine || "rgba(0,0,0,0)"); g.fillStyle = gr; g.fillRect(0, 0, r * 2, r * 2); return c; }
  function rr(c, x, y, w, h, r) { c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }
  /* coriandoli: cartoncini che partono forte, l'aria li frena, poi scendono ondeggiando e girando (al massimo «max») */
  function Coriandoli(rnd, max, z) {
    const P = [], uno = (x, y, vx, vy) => { if (P.length >= max) return; P.push({ x, y, vx, vy, r: rnd() * TAU, vr: (rnd() - .5) * 14, w: (5 + rnd() * 4) * z, h: (8 + rnd() * 6) * z, c: COL[Math.floor(rnd() * COL.length)], f: rnd() * TAU, vf: 5 + rnd() * 7 }); };
    return {
      getto(x, y, ang, apre, forza, n) { for (let i = 0; i < n; i++) { const a = ang + (rnd() - .5) * apre, s = forza * (.4 + rnd() * .6); uno(x, y, Math.cos(a) * s, Math.sin(a) * s); } },
      pioggia(W, n) { for (let i = 0; i < n; i++) uno(rnd() * W, -20 - rnd() * 60, (rnd() - .5) * 60, 40 + rnd() * 90); },
      passo(dt, H) { const s = dt / 1000, k = Math.exp(-2.4 * s); for (let i = P.length - 1; i >= 0; i--) { const p = P[i]; p.vy += 560 * s; p.vx *= k; p.vy *= k; p.f += p.vf * s; p.x += (p.vx + Math.sin(p.f) * 38) * s; p.y += p.vy * s; p.r += p.vr * s; if (p.y > H + 30) P.splice(i, 1); } },
      disegna(c) { for (const p of P) { c.save(); c.translate(p.x, p.y); c.rotate(p.r); c.scale(1, Math.cos(p.f)); c.fillStyle = p.c; c.fillRect(-p.w / 2, -p.h / 2, p.w, p.h); c.restore(); } } };
  }
  /* palloncini su due piani (dietro e davanti alla torta): salgono ondeggiando; il riflesso è in alto a sinistra */
  function Palloncini(rnd) {
    const L = [];
    return {
      crea(x, y, r, col, vy, piano) { L.push({ x, y, r, c: col, vy, piano, f: rnd() * TAU, w: .8 + rnd() * .8, amp: 5 + rnd() * 9, chiaro: mix(col, "#ffffff", .55), scuro: mix(col, "#2a0f4a", .3) }); },
      passo(dt) { const s = dt / 1000; for (let i = L.length - 1; i >= 0; i--) { const b = L[i]; b.y += b.vy * s; if (b.y < -b.r * 4.5) L.splice(i, 1); } },
      disegna(c, t, piano) { for (const b of L) { if (b.piano !== piano) continue; const r = b.r;
        c.save(); c.translate(b.x + Math.sin(t * .002 * b.w + b.f) * b.amp, b.y); c.rotate(Math.sin(t * .002 * b.w + b.f + 1) * .07); c.globalAlpha = piano === 2 ? 1 : .92;
        c.strokeStyle = "rgba(255,255,255,.45)"; c.lineWidth = 1; c.beginPath(); c.moveTo(0, r * 1.3); c.quadraticCurveTo(Math.sin(t * .002 + b.f) * r * .35, r * 2.1, Math.sin(t * .0017 + b.f * 2) * r * .2, r * 3.2); c.stroke();
        const g = c.createRadialGradient(-r * .32, -r * .42, r * .08, 0, 0, r * 1.25); g.addColorStop(0, b.chiaro); g.addColorStop(.38, b.c); g.addColorStop(1, b.scuro);
        c.fillStyle = g; c.beginPath(); c.ellipse(0, 0, r, r * 1.2, 0, 0, TAU); c.fill();
        c.fillStyle = b.scuro; c.beginPath(); c.moveTo(0, r * 1.15); c.lineTo(-r * .14, r * 1.33); c.lineTo(r * .14, r * 1.33); c.closePath(); c.fill();
        c.fillStyle = "rgba(255,255,255,.55)"; c.beginPath(); c.ellipse(-r * .36, -r * .46, r * .13, r * .26, -.5, 0, TAU); c.fill();
        c.restore(); } } };
  }
  /* luci sfocate sullo sfondo, lente */
  function Luci(rnd, W, H, n) {
    const L = [], S = [alone(40, "rgba(255,214,150,1)"), alone(40, "rgba(150,190,255,1)"), alone(40, "rgba(255,150,200,1)")];
    for (let i = 0; i < n; i++) L.push({ x: rnd() * W, y: rnd() * H, r: 10 + rnd() * 26, a: .05 + rnd() * .09, vx: (rnd() - .5) * 8, vy: -3 - rnd() * 8, c: Math.floor(rnd() * 3) });
    return { passo(dt) { const s = dt / 1000; for (const l of L) { l.x += l.vx * s; l.y += l.vy * s; if (l.y < -40) { l.y = H + 40; l.x = rnd() * W; } } },
      disegna(c) { c.globalCompositeOperation = "lighter"; for (const l of L) { c.globalAlpha = l.a; c.drawImage(S[l.c], l.x - l.r, l.y - l.r, l.r * 2, l.r * 2); } c.globalAlpha = 1; c.globalCompositeOperation = "source-over"; } };
  }
  /* festone di bandierine: si srotola una bandierina dopo l'altra e poi dondola appena */
  function Ghirlanda(W, y0, sag, n, alfa, lato, t0, sfasa) {
    const P = [], scarto = 45 * Math.min(1, 12 / n); for (let i = 0; i <= n; i++) { const u = i / n; P.push([-14 + u * (W + 28), y0 + sag * 4 * u * (1 - u)]); }
    return function (c, t) { const a0 = clamp((t - t0 + 150) / 300, 0, 1); if (a0 <= 0) return;
      c.save(); c.globalAlpha = alfa * a0; c.strokeStyle = "rgba(255,255,255,.6)"; c.lineWidth = 1.4; c.beginPath(); P.forEach((p, i) => i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])); c.stroke();
      for (let i = 0; i < n; i++) { const a = P[i], b = P[i + 1], s = molla((t - t0 - i * scarto) / 340); if (s <= 0) continue;
        c.save(); c.translate((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); c.rotate(Math.atan2(b[1] - a[1], b[0] - a[0]) + Math.sin(t * .0016 + i * .9 + sfasa) * .07); c.scale(1, s);
        c.fillStyle = COL[(i + sfasa) % 6]; c.beginPath(); c.moveTo(-lato / 2, 0); c.lineTo(lato / 2, 0); c.lineTo(0, lato * 1.3); c.closePath(); c.fill();
        c.fillStyle = "rgba(255,255,255,.22)"; c.beginPath(); c.moveTo(-lato / 2, 0); c.lineTo(0, 0); c.lineTo(0, lato * 1.3); c.closePath(); c.fill();
        c.restore(); }
      c.restore(); };
  }
  /* la torta, disegnata una volta sola: due piani, glassa del colore della persona che cola, zuccherini, candeline (le cifre degli anni,
     oppure cinque candeline se l'anno non c'è). Origine al centro della base; rende anche dove stanno gli stoppini */
  function spriteTorta(k, colore, rnd, cifre) {
    const u = 2 * k, c = tela(320 * u, 330 * u), g = c.getContext("2d"), ox = 160, oy = 300, st = [];
    g.scale(u, u); g.translate(ox, oy);
    const ell = (x, y, rx, ry, col) => { g.fillStyle = col; g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, TAU); g.fill(); };
    const Fc = mix(colore, "#ffffff", .45), Fs = mix(colore, "#3a1030", .3);
    ell(0, 14, 150, 11, "rgba(0,0,0,.35)"); ell(0, 9, 140, 13, "#9aa5dc"); ell(0, 4, 140, 13, "#eef1ff");
    const piano = (x, y, w, h) => { const gr = g.createLinearGradient(0, y, 0, y + h); gr.addColorStop(0, "#fff7e6"); gr.addColorStop(1, "#efcf9c"); g.fillStyle = gr; rr(g, x, y, w, h, 12); g.fill();
      const lu = g.createLinearGradient(x, 0, x + w, 0); lu.addColorStop(0, "rgba(255,255,255,.28)"); lu.addColorStop(.45, "rgba(255,255,255,0)"); lu.addColorStop(1, "rgba(60,30,60,.2)"); g.fillStyle = lu; rr(g, x, y, w, h, 12); g.fill();
      for (let px = x + 13; px < x + w - 6; px += 15.5) ell(px, y + h - 7, 5, 5, "#fffdf6"); };
    const glassa = (x, y, w) => { g.fillStyle = colore; rr(g, x, y, w, 26, 13); g.fill();
      for (let px = x + 14; px < x + w - 12; px += 19 + rnd() * 9) { const len = 9 + rnd() * 19; g.fillStyle = colore; rr(g, px - 7, y + 14, 14, len, 7); g.fill(); g.fillStyle = Fs; g.globalAlpha = .25; rr(g, px + 2, y + 16, 5, len - 4, 2.5); g.fill(); g.globalAlpha = 1; }
      g.fillStyle = Fc; g.globalAlpha = .6; rr(g, x + 9, y + 4, w - 18, 6, 3); g.fill(); g.globalAlpha = 1;
      for (let i = 0; i < Math.round(w / 13); i++) { const px = x + 10 + rnd() * (w - 20), py = y + 12 + rnd() * 9, a = rnd() * TAU; g.strokeStyle = COL[Math.floor(rnd() * 7)]; g.lineWidth = 2.6; g.lineCap = "round"; g.beginPath(); g.moveTo(px - Math.cos(a) * 3, py - Math.sin(a) * 3); g.lineTo(px + Math.cos(a) * 3, py + Math.sin(a) * 3); g.stroke(); } };
    piano(-104, -74, 208, 76); glassa(-110, -90, 220); piano(-70, -150, 140, 62); glassa(-76, -164, 152);
    const cima = -160;
    if (cifre) { const fs = 66; g.font = "900 " + fs + "px " + FONT_T; g.textAlign = "center"; g.textBaseline = "alphabetic"; g.lineJoin = "round";
      const larg = cifre.map(ch => g.measureText(ch).width + 6), tot = larg.reduce((a, b) => a + b, 0); let x = -tot / 2;
      cifre.forEach((ch, i) => { const cx = x + larg[i] / 2, m = g.measureText(ch), alto = m.actualBoundingBoxAscent || fs * .72; x += larg[i];
        g.strokeStyle = "#8a4b12"; g.lineWidth = 7; g.strokeText(ch, cx, cima + 3);
        const gr = g.createLinearGradient(0, cima - alto, 0, cima); gr.addColorStop(0, "#fff7d6"); gr.addColorStop(.5, "#ffd166"); gr.addColorStop(1, "#e3a224"); g.fillStyle = gr; g.fillText(ch, cx, cima + 3);
        g.strokeStyle = "#2b1d12"; g.lineWidth = 2.2; g.lineCap = "round"; g.beginPath(); g.moveTo(cx, cima - alto + 1); g.lineTo(cx + 1, cima - alto - 8); g.stroke(); st.push({ x: cx + 1, y: cima - alto - 9 }); });
    } else { [-52, -26, 0, 26, 52].forEach((cx, i) => { const h = 36 + rnd() * 12, col = COL[[1, 3, 0, 2, 5][i]];
        g.fillStyle = col; rr(g, cx - 4.5, cima - h + 4, 9, h, 3); g.fill(); g.save(); rr(g, cx - 4.5, cima - h + 4, 9, h, 3); g.clip(); g.strokeStyle = "rgba(255,255,255,.7)"; g.lineWidth = 3; for (let y = cima - h; y < cima + 8; y += 11) { g.beginPath(); g.moveTo(cx - 7, y + 6); g.lineTo(cx + 7, y - 2); g.stroke(); } g.restore();
        g.strokeStyle = "#2b1d12"; g.lineWidth = 2; g.lineCap = "round"; g.beginPath(); g.moveTo(cx, cima - h + 4); g.lineTo(cx + 1, cima - h - 4); g.stroke(); st.push({ x: cx + 1, y: cima - h - 5 }); }); }
    return { img: c, ox, oy, w: 320, h: 330, stoppini: st };
  }
  /* la scena: o = { W, H, su e giu (dove comincia e dove finisce il testo, in punti dall'alto), fondo (dove comincia la scritta in basso), tu (è il mio compleanno: le candeline le spengo io),
     cifre (gli anni, una cifra per candelina; null = cinque candeline), colore (la glassa) }.
     passo(ms) la fa avanzare, disegna(contesto) la disegna, tocco() dice cosa fa un tocco adesso («preso» = candeline spente, «chiudi», «aspetta»),
     stato() dice cosa mostrare (testo, scritta in basso) e quando è finita.
     Le misure seguono lo schermo: la torta (k) sta tra il testo e la scritta in basso, i festoni (kg) sopra il testo; sui telefoni dritti sono quelle della bozza. */
  function Torta(o) {
    const W = o.W, H = o.H, rnd = mul(7), R = (a, b) => a + rnd() * (b - a), bx = W / 2, sta = base => clamp(Math.min(W / 393, (base - o.giu - 14) / 330), .2, 1.6);
    const b0 = Math.round(H * .83), by = Math.min(b0, Math.round(o.fondo - 6 - 30 * sta(b0))), k = sta(by), z = Math.max(1, k), q = H / 852, // il piatto scende sotto la base di 30 k
       y2 = Math.min(70, o.su * .4), kg = clamp((o.su - 22 - y2) / 97, .2, k);
    const kt = k * 1.22, cifre = o.cifre, sp = spriteTorta(kt, o.colore, rnd, cifre);
    const caldo = alone(48, "rgba(255,190,96,.95)"), stanza = alone(160, "rgba(255,170,80,.55)"), nebbia = alone(24, "rgba(205,210,232,.6)", "rgba(205,210,232,0)");
    const F = sp.stoppini.map((s, i) => ({ x: s.x * kt, y: s.y * kt, acc: 2000 + i * (cifre ? 420 : 230), f1: R(0, TAU), f2: R(0, TAU), fatto: false }));
    const ultima = F[F.length - 1].acc + 300, cor = Coriandoli(rnd, 170, z), pal = Palloncini(rnd), luci = Luci(rnd, W, H, 14 * clamp(Math.floor(W * H / 335000), 1, 3)), fumo = [], sc = [];
    const g1 = Ghirlanda(W, y2 - 8, 30 * kg, Math.round(W / (33 * kg)), .42, 19 * kg, 250, 3), g2 = Ghirlanda(W, y2, 62 * kg, Math.round(W / (39 * kg)), 1, 27 * kg, 450, 0);
    let t = 0, soffio = -1, finale = -1, piove = 0, sbuffa = 0;
    const autoFinale = o.tu ? 7600 : 4300, salita = () => (1 - fuori((t - 600) / 1300)) * (H - by + 270 * kt);
    const fiamma = (c, x, y, s, lean) => { if (s <= .02) return;
      c.save(); c.translate(x, y); c.rotate(lean);
      c.globalCompositeOperation = "lighter"; c.globalAlpha = .6 * Math.min(1, s); c.drawImage(caldo, -46 * s, -60 * s, 92 * s, 92 * s);
      c.globalCompositeOperation = "source-over"; c.globalAlpha = 1; const h = 27 * s, w = 8.5 * s, gr = c.createLinearGradient(0, 2, 0, -h); gr.addColorStop(0, "#ff7b1a"); gr.addColorStop(.45, "#ffc94d"); gr.addColorStop(1, "#fff6d0");
      c.fillStyle = gr; c.beginPath(); c.moveTo(0, 2); c.bezierCurveTo(w, -h * .15, w * .9, -h * .6, 0, -h); c.bezierCurveTo(-w * .9, -h * .6, -w, -h * .15, 0, 2); c.fill();
      c.fillStyle = "rgba(255,255,255,.9)"; c.beginPath(); c.ellipse(0, -h * .26, w * .36, h * .2, 0, 0, TAU); c.fill(); c.restore(); };
    /* il finale: due getti di coriandoli dai lati della torta e otto palloncini che salgono, poi una pioggia leggera */
    const scatta = () => { finale = t; cor.getto(bx - 150 * kt, by - 16, -Math.PI * .37, .75, 1500 * z, 62); cor.getto(bx + 150 * kt, by - 16, -Math.PI * .63, .75, 1500 * z, 62);
      for (let i = 0; i < 8; i++) { const lato = i % 2 ? 1 : -1, p = i < 4 ? 1 : 2; pal.crea(W / 2 + lato * W * (.3 + rnd() * .17), H + (40 + rnd() * 280) * q, (p === 2 ? 30 : 21) * k * (.85 + rnd() * .3), COL[i % 6], -(p === 2 ? 118 : 84) * (.85 + rnd() * .3) * q, p); } };
    const accesa = (f, i) => { const on = fuori((t - f.acc) / 260), off = soffio < 0 ? 0 : clamp((t - soffio - i * 70) / 300, 0, 1); return { s: on * (1 - off), off }; };
    return {
      passo(dt) { t += dt; const s = dt / 1000, yT = by + salita(); luci.passo(dt);
        if (finale < 0 && ((soffio >= 0 && t >= soffio + 520) || (soffio < 0 && t >= autoFinale))) scatta();
        if (finale >= 0 && t < finale + 2600) { piove += dt; while (piove > 70) { piove -= 70; cor.pioggia(W, 1); } }
        cor.passo(dt, H); pal.passo(dt);
        F.forEach(f => { if (!f.fatto && t >= f.acc) { f.fatto = true; for (let i = 0; i < 9; i++) { const a = R(0, TAU), v = R(40, 150); sc.push({ x: bx + f.x, y: yT + f.y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 60, v: 1 }); } } }); // scintille dell'accensione
        for (let i = sc.length - 1; i >= 0; i--) { const p = sc[i]; p.vy += 300 * s; p.x += p.vx * s; p.y += p.vy * s; p.v -= s / .45; if (p.v <= 0) sc.splice(i, 1); }
        if (soffio >= 0 && t < soffio + 1300) { sbuffa += dt; while (sbuffa > 85) { sbuffa -= 85; F.forEach((f, i) => { if (t > soffio + i * 70 + 180) fumo.push({ x: bx + f.x, y: yT + f.y - 4, vx: R(16, 46), vy: R(-74, -42), r: 3, v: 1, f: R(0, TAU) }); }); } } // il fumo delle candeline spente
        for (let i = fumo.length - 1; i >= 0; i--) { const p = fumo[i]; p.f += s * 3; p.x += (p.vx + Math.sin(p.f) * 14) * s; p.y += p.vy * s; p.vx *= .985; p.r += 13 * s; p.v -= s / 1.5; if (p.v <= 0) fumo.splice(i, 1); } },
      disegna(c) { const yT = by + salita();
        luci.disegna(c); g1(c, t); pal.disegna(c, t, 1); g2(c, t);
        let luce = 0; const stato = F.map((f, i) => { const a = accesa(f, i); luce += a.s; return a; }); luce /= F.length;
        if (luce > .01) { c.globalCompositeOperation = "lighter"; c.globalAlpha = .5 * luce * (.94 + .06 * Math.sin(t * .011)); const r = 300 * k; c.drawImage(stanza, bx - r, yT - 225 * kt - r, r * 2, r * 2); c.globalAlpha = 1; c.globalCompositeOperation = "source-over"; } // la luce calda delle candeline sulla stanza
        c.drawImage(sp.img, bx - sp.ox * kt, yT - sp.oy * kt, sp.w * kt, sp.h * kt);
        F.forEach((f, i) => { const a = stato[i], tr = 1 + .12 * Math.sin(t * .013 + f.f1) + .06 * Math.sin(t * .031 + f.f2); fiamma(c, bx + f.x, yT + f.y, a.s * tr * kt * 1.45, .12 * Math.sin(t * .005 + f.f1) + a.off * 1.15); });
        c.fillStyle = "#fff3c4"; for (const p of sc) { c.globalAlpha = clamp(p.v, 0, 1); c.beginPath(); c.arc(p.x, p.y, 1.6, 0, TAU); c.fill(); } c.globalAlpha = 1;
        for (const p of fumo) { c.globalAlpha = clamp(p.v, 0, 1) * .5; c.drawImage(nebbia, p.x - p.r, p.y - p.r, p.r * 2, p.r * 2); } c.globalAlpha = 1;
        pal.disegna(c, t, 2); cor.disegna(c); },
      tocco() { if (o.tu && soffio < 0 && finale < 0) { if (t >= ultima) { soffio = t; return "preso"; } return "aspetta"; } return (o.tu ? finale >= 0 && t >= finale + 900 : t >= 3300) ? "chiudi" : "aspetta"; },
      stato() { const prima = o.tu && soffio < 0 && finale < 0, da = soffio >= 0 ? soffio : finale; // «da»: quando è finito il momento delle candeline; la scritta cambia poco dopo, mentre non si vede
        return { testo: t >= 2700, tocca: o.tu ? (prima ? t >= ultima + 400 : finale >= 0 && t >= finale + 900) : t >= 3300, scritta: o.tu && (prima || t < da + 700) ? "Tocca per spegnere le candeline" : "Tocca per entrare", fine: finale >= 0 && t >= finale + 6500 }; },
      tempo: () => t };
  }

  function mostra(o, poi) {
    o = o || {}; if (document.querySelector(".fm-festa")) return;
    if (!document.getElementById("fmFestaCss")) { const st = document.createElement("style"); st.id = "fmFestaCss"; st.textContent = CSS; document.head.appendChild(st); }
    const torta = o.scena === "torta", anni = torta && o.anni > 0 ? Math.round(o.anni) : 0; // nei compleanni la torta; gli anni sono le candeline (e una riga per chi ascolta lo schermo)
    const f = document.createElement("div"); f.className = "fm-festa" + (torta ? " torta" : ""); f.setAttribute("role", "dialog"); f.setAttribute("aria-label", String(o.titolo || "Festa"));
    f.innerHTML = `<canvas aria-hidden="true"></canvas><div class="tx"><h1>${X(o.titolo)}</h1>${anni ? `<p class="vh">${anni} anni</p>` : ""}${o.sotto ? `<p>${X(o.sotto)}</p>` : ""}</div><small>Tocca per entrare</small>`;
    (o.dentro || document.body).appendChild(f); if (o.dentro) f.classList.add("dentro"); // «dentro»: solo per l'anteprima in un riquadro
    let chiuso = false, raf = 0, misura = null, limite = null; const timer = [];
    const chiudi = () => { if (chiuso) return; chiuso = true; timer.forEach(clearTimeout); f.classList.add("via"); setTimeout(() => { cancelAnimationFrame(raf); try { removeEventListener("resize", misura); document.removeEventListener("visibilitychange", limite); } catch (e) {} f.remove(); if (poi) poi(); }, 600); };
    if (torta) {
      const scritta = f.querySelector("small"), tx = f.querySelector(".tx"), cv = f.querySelector("canvas"), dpr = Math.min(2, window.devicePixelRatio || 1), ferma = fermo();
      const colore = /^#[0-9a-f]{6}$/i.test(o.colore) ? o.colore : "#ff5fa2", cifre = anni ? String(anni).split("") : null;
      let sc = null, cx = null, W = 0, H = 0, rotta = false, soffiato = -1, ultimo = 0, resto = 0;
      /* la festa non deve mai bloccare l'app: se il disegno non parte o si rompe restano il testo e «Tocca per entrare» */
      const senza = () => { rotta = true; cancelAnimationFrame(raf); scritta.textContent = "Tocca per entrare"; f.classList.add("su", "tocca"); };
      const dipingi = () => { const st = sc.stato(), s = ferma ? "Tocca per entrare" : st.scritta; f.classList.toggle("su", ferma || st.testo); f.classList.toggle("tocca", ferma || st.tocca); if (scritta.textContent !== s) scritta.textContent = s;
        cx.clearRect(0, 0, W, H); sc.disegna(cx); return st; };
      /* la scena alla misura dello schermo; se lo schermo cambia (rotazione) si rifà uguale e si riporta al punto in cui era, soffio compreso */
      misura = () => { if (rotta) return;
        try { const fin = ferma ? T_FERMA : sc ? sc.tempo() : 0; cx = cx || cv.getContext("2d"); W = f.clientWidth; H = f.clientHeight; cv.width = W * dpr; cv.height = H * dpr; cx.setTransform(dpr, 0, 0, dpr, 0, 0);
          sc = Torta({ W, H, su: tx.offsetTop, giu: tx.offsetTop + tx.offsetHeight, fondo: scritta.offsetTop, tu: !!o.tu, cifre, colore }); while (sc.tempo() < fin) { if (soffiato >= 0 && sc.tempo() >= soffiato) sc.tocco(); sc.passo(PASSO); }
          if (ferma) dipingi(); } catch (e) { senza(); } };
      const giro = ora => { if (rotta) return;
        try { resto += Math.min(100, ora - (ultimo || ora)); ultimo = ora; while (resto >= PASSO) { resto -= PASSO; sc.passo(PASSO); } if (dipingi().fine) chiudi(); } catch (e) { senza(); return; }
        raf = requestAnimationFrame(giro); }; // il browser sospende da solo questo giro quando la pagina non si vede: la scena riprende da dov'era
      f.addEventListener("click", () => { if (rotta || ferma) { chiudi(); return; } const e = sc.tocco(); if (e === "preso") soffiato = sc.tempo(); else if (e === "chiudi") chiudi(); });
      /* in ogni caso non resta aperta (da sola la scena finisce prima: al più tardi dopo 15 secondi). Il conto si fa solo con l'app davanti agli occhi: chi esce
         un momento a festa aperta la ritrova dov'era */
      limite = () => { clearTimeout(timer.pop()); if (!document.hidden) timer.push(setTimeout(chiudi, ferma ? 11000 : 20000)); }; limite(); document.addEventListener("visibilitychange", limite);
      misura(); addEventListener("resize", misura); if (!rotta && !ferma) raf = requestAnimationFrame(giro);
      return f;
    }
    timer.push(setTimeout(() => f.classList.add("su"), 500), setTimeout(() => f.classList.add("tocca"), 2200), setTimeout(chiudi, 11000));
    f.addEventListener("click", () => { if (f.classList.contains("tocca") || fermo()) chiudi(); });
    if (fermo()) { /* niente movimento: qualche scintilla ferma e il testo */
      f.querySelector("canvas").remove(); const s = document.createElement("div"); s.className = "fermo";
      s.innerHTML = [["🎆", 12, 14], ["🎇", 70, 10], ["✨", 82, 30], ["🎆", 20, 66], ["✨", 58, 72], ["🎇", 78, 60]].map(([e, x, y]) => `<span style="left:${x}%;top:${y}%">${e}</span>`).join("");
      f.prepend(s); f.classList.add("su", "tocca"); return f;
    }
    /* fuochi d'artificio su canvas: razzi che salgono e scoppiano in scintille che cadono e si spengono */
    const cv = f.querySelector("canvas"), cx = cv.getContext("2d"), dpr = Math.min(2, window.devicePixelRatio || 1);
    let W = 0, H = 0; misura = () => { W = f.clientWidth; H = f.clientHeight; cv.width = W * dpr; cv.height = H * dpr; cx.setTransform(dpr, 0, 0, dpr, 0, 0); };
    misura(); addEventListener("resize", misura);
    const razzi = [], scintille = [], t0 = performance.now(), R = (a, b) => a + Math.random() * (b - a);
    const piano = [0, 300, 750, 1150, 1600, 2100, 2500, 3000, 3500, 3900, 4400, 4900, 5400, 5900, 6400, 6900, 7000, 7100]; let pi = 0; // gli ultimi tre insieme: il gran finale
    const lancia = () => { const c = COLORI[Math.floor(Math.random() * COLORI.length)];
      const alto = R(.14, .42) * H; razzi.push({ x: R(.16, .84) * W, y: H + 6, vx: R(-.6, .6), vy: -Math.sqrt(2 * .26 * (H + 6 - alto)) * 1.03, alto, c }); }; // arriva in alto in circa un secondo
    const lampi = [];
    const scoppia = r => { const n = Math.round(R(64, 96)), v = R(3.6, 5.4), anello = Math.random() < .35; lampi.push({ x: r.x, y: r.y, vita: 1, c: r.c[1] });
      for (let i = 0; i < n; i++) { const a = (i / n) * Math.PI * 2 + R(-.05, .05), s = anello ? v : v * Math.sqrt(Math.random());
        scintille.push({ x: r.x, y: r.y, vx: Math.cos(a) * s, vy: Math.sin(a) * s, vita: 1, dec: R(.010, .016), c: Math.random() < .25 ? r.c[1] : r.c[0], tw: Math.random() < .3 }); }
      if (!f.classList.contains("su")) f.classList.add("su"); };
    const giro = now => {
      const t = now - t0; while (pi < piano.length && t >= piano[pi]) { lancia(); pi++; }
      cx.globalCompositeOperation = "source-over"; cx.clearRect(0, 0, W, H); cx.globalCompositeOperation = "lighter";
      for (let i = razzi.length - 1; i >= 0; i--) { const r = razzi[i]; r.x += r.vx; r.y += r.vy; r.vy += .26;
        cx.fillStyle = r.c[1]; cx.beginPath(); cx.arc(r.x, r.y, 2.2, 0, 7); cx.fill();
        cx.strokeStyle = "rgba(255,220,160,.45)"; cx.lineWidth = 2; cx.beginPath(); cx.moveTo(r.x, r.y); cx.lineTo(r.x - r.vx * 4, r.y - r.vy * 4); cx.stroke();
        if (r.y <= r.alto || r.vy >= -1.2) { scoppia(r); razzi.splice(i, 1); } }
      for (let i = scintille.length - 1; i >= 0; i--) { const s = scintille[i]; s.x += s.vx; s.y += s.vy; s.vx *= .975; s.vy = s.vy * .975 + .055; s.vita -= s.dec;
        if (s.vita <= 0) { scintille.splice(i, 1); continue; }
        const a = s.tw ? s.vita * (.45 + .55 * Math.abs(Math.sin(t / 60 + i))) : s.vita;
        cx.fillStyle = s.c; cx.globalAlpha = Math.max(0, a) * .22; cx.beginPath(); cx.arc(s.x, s.y, 5 + s.vita * 3, 0, 7); cx.fill(); // alone
        cx.globalAlpha = Math.max(0, a); cx.beginPath(); cx.arc(s.x, s.y, 2 + s.vita * 1.4, 0, 7); cx.fill(); }
      for (let i = lampi.length - 1; i >= 0; i--) { const l = lampi[i]; l.vita -= .08; if (l.vita <= 0) { lampi.splice(i, 1); continue; }
        cx.globalAlpha = l.vita * .5; cx.fillStyle = l.c; cx.beginPath(); cx.arc(l.x, l.y, 26 * (1.4 - l.vita), 0, 7); cx.fill(); }
      cx.globalAlpha = 1;
      if (!chiuso && (pi < piano.length || razzi.length || scintille.length || lampi.length)) raf = requestAnimationFrame(giro);
    };
    raf = requestAnimationFrame(giro);
    return f;
  }

  window.FM_FESTA = { oggi, mostra, prossima, conto };
})();
