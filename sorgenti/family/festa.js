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
  const CSS_CONTO = `.fm-conto{display:flex;align-items:center;gap:10px;margin:0 0 8px;padding:7px 12px;border-radius:16px;background:linear-gradient(100deg,#1c2766,#3a2c7a);color:#fff;font-family:-apple-system,system-ui,sans-serif}
.fm-conto .e{font-size:24px}.fm-conto .t{flex:1;min-width:0}.fm-conto .t b{display:block;font-size:15px;line-height:1.2}.fm-conto .t small,.fm .fm-conto .t small{display:block;font-size:13px;color:#e4e6ff}
.fm-conto .n{display:flex;align-items:baseline;gap:4px;flex:none}.fm-conto .n b{font-size:26px;font-weight:800;color:#ffd166;line-height:1}.fm-conto .n small,.fm .fm-conto .n small{font-size:13px;color:#e4e6ff}
.fm-conto.lieve{padding:5px 12px;border-radius:12px;background:var(--fm-card);color:var(--fm-ink);box-shadow:inset 0 0 0 1px var(--fm-line)}
.fm-conto.lieve .e{font-size:18px}.fm-conto.lieve .t b{font-size:15px;font-weight:600}
.fm-conto.lieve .n b{font-size:17px;color:var(--fm-ink)}.fm-conto.lieve .n small,.fm .fm-conto.lieve .n small{color:var(--fm-mut)}`;
  if (!document.getElementById("fmContoCss")) { const st = document.createElement("style"); st.id = "fmContoCss"; st.textContent = CSS_CONTO; (document.head || document.documentElement).appendChild(st); }

  const CSS = `.fm-festa{position:fixed;inset:0;z-index:2147483000;display:grid;place-items:center;padding:24px;cursor:pointer;
  background:radial-gradient(ellipse at 50% 115%,#24306e 0%,#0d1336 52%,#05060f 100%);color:#fff;animation:fmFestaIn .45s ease-out;-webkit-user-select:none;user-select:none}
.fm-festa.dentro{position:absolute;border-radius:inherit;overflow:hidden}.fm-festa.via{opacity:0;transition:opacity .6s}.fm-festa canvas{position:absolute;inset:0;width:100%;height:100%}.fm-festa .fondale{z-index:-1}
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
     Scena su due tele. Dietro, il fondale fermo, dipinto una volta sola: la parete della stanza in penombra, due mazzi di palloncini lontani (un po' sfocati)
     e il tavolo con la tovaglia a pallini, in prospettiva: verso il fondo i pallini rimpiccioliscono, si schiacciano e si infittiscono. Davanti, la tela che
     si muove: i festoni si srotolano, la torta arriva sul tavolo, le candeline si accendono una a una (le cifre degli anni, oppure cinque candeline se
     l'anno non c'è); chi festeggia le spegne con un tocco (fumo), poi coriandoli e palloncini; i coriandoli che cadono si posano sul tavolo e ci restano.
     Si guarda da davanti, un po' dall'alto: ogni cerchio appoggiato (piatto, piani della torta) è un ovale alto RHO volte la sua larghezza.
     La luce viene da sinistra, in alto: riflessi a sinistra, ombre a destra (sul tavolo, sul piatto, sul piano di sotto, sotto la glassa e le cifre);
     in più c'è la luce calda delle candeline, che rischiara la torta, la parete e la tovaglia finché sono accese.
     Il movimento è calcolato a passi fissi di 1/60 di secondo e i numeri casuali hanno un seme (7): la scena è sempre la stessa.
     Piani, da lontano a vicino: parete, palloncini del fondale, luci sfocate e festone chiaro, palloncini dietro, festone, tavolo, torta, palloncini e coriandoli davanti. */
  const PASSO = 1000 / 60, T_FERMA = 3900 /* «Riduci movimento»: il momento che si mostra fermo (festoni stesi, candeline accese) */, TAU = Math.PI * 2;
  const RHO = .27; // quanto si guarda dall'alto: un cerchio appoggiato si vede come un ovale alto RHO volte la larghezza
  const OMB = "34,10,58"; // il colore delle ombre (un viola scuro, non nero: la stanza è blu)
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x)), lerp = (a, b, k) => a + (b - a) * k, COL = COLORI.map(c => c[0]);
  const mul = a => () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const fuori = k => 1 - Math.pow(1 - clamp(k, 0, 1), 3);
  const molla = k => { k = clamp(k, 0, 1); const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(k - 1, 3) + c1 * Math.pow(k - 1, 2); };
  const rgb = h => { const n = parseInt(h.slice(1), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; };
  const mix = (a, b, k) => { const A = rgb(a), B = rgb(b); return "#" + A.map((v, i) => Math.round(lerp(v, B[i], k)).toString(16).padStart(2, "0")).join(""); }; // due colori mescolati (k = quanto del secondo)
  const tela = (w, h) => { const c = document.createElement("canvas"); c.width = Math.ceil(w); c.height = Math.ceil(h); return c; };
  const FONT_T = 'ui-rounded,"SF Pro Rounded","Arial Rounded MT Bold","Nunito",-apple-system,system-ui,sans-serif';
  /* un alone morbido già pronto (sfumatura a cerchio), da copiare: costa molto meno delle ombre sfocate */
  function alone(r, col, fine) { const c = tela(r * 2, r * 2), g = c.getContext("2d"), gr = g.createRadialGradient(r, r, 0, r, r, r); gr.addColorStop(0, col); gr.addColorStop(1, fine || "rgba(0,0,0,0)"); g.fillStyle = gr; g.fillRect(0, 0, r * 2, r * 2); return c; }
  /* una macchia morbida a ovale (un'ombra o una luce): piena fino a «m» del raggio, poi sfuma fino al bordo. col = "r,g,b,alfa" */
  function macchia(g, x, y, rx, ry, col, m) { const gr = g.createRadialGradient(0, 0, rx * (m || 0), 0, 0, rx); gr.addColorStop(0, "rgba(" + col + ")"); gr.addColorStop(1, "rgba(" + col.replace(/[^,]+$/, "0") + ")");
    g.save(); g.translate(x, y); g.scale(1, ry / rx); g.fillStyle = gr; g.beginPath(); g.arc(0, 0, rx, 0, TAU); g.fill(); g.restore(); }
  /* un rettangolo con gli angoli tondi, aggiunto al tracciato (di una tela o di un Path2D), in senso orario */
  function tondo(c, x, y, w, h, r) { c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }
  function rr(c, x, y, w, h, r) { c.beginPath(); tondo(c, x, y, w, h, r); }
  /* la prospettiva del tavolo. «u» dice quanto è lontano un punto rispetto alla torta (1 = alla torta, più di 1 = più in là, meno di 1 = più vicino a chi guarda):
     da u si ricava l'altezza sullo schermo, e viceversa. ye = l'orlo del tavolo contro la parete; z(d) = u di un punto d unità (della torta) dietro la torta */
  function Vista(bx, by, kt) { const D = 205 * kt, yv = by - D; return { ye: by - 64 * kt, u: y => D / Math.max(1, y - yv), y: u => yv + D / u, x: (X, u) => bx + X * kt / u, z: d => 1 + d * RHO / 205 }; }
  /* coriandoli: cartoncini che partono forte, l'aria li frena, poi scendono ondeggiando e girando (al massimo «max»). Stanno su due piani: quelli lontani (più piccoli e
     lenti) passano dietro la torta, quelli vicini davanti. Ognuno ha la sua riga d'arrivo sul tavolo («terra»): quando la tocca si posa («posa» lo dipinge sul fondale,
     oppure rende una riga più avanti se lì non può stare). Il rovescio del cartoncino è più scuro */
  function Coriandoli(rnd, max, z, terra, posa) {
    const P = [], ROV = COL.map(c => mix(c, "#1a0b33", .4));
    const uno = (x, y, vx, vy, d) => { if (P.length >= max) return; const s = d ? 1 : .64; P.push({ x, y, vx: vx * (d ? 1 : .82), vy: vy * (d ? 1 : .82), r: rnd() * TAU, vr: (rnd() - .5) * 14, w: (5 + rnd() * 4) * z * s, h: (8 + rnd() * 6) * z * s, c: Math.floor(rnd() * COL.length), f: rnd() * TAU, vf: 5 + rnd() * 7, d, yl: terra(d) }); };
    return {
      getto(x, y, ang, apre, forza, n) { for (let i = 0; i < n; i++) { const a = ang + (rnd() - .5) * apre, s = forza * (.4 + rnd() * .6); uno(x, y, Math.cos(a) * s, Math.sin(a) * s, rnd() < .7 ? 1 : 0); } },
      pioggia(W, n) { for (let i = 0; i < n; i++) uno(rnd() * W, -20 - rnd() * 60, (rnd() - .5) * 60, 40 + rnd() * 90, rnd() < .55 ? 1 : 0); },
      passo(dt, H) { const s = dt / 1000, k = Math.exp(-2.4 * s); for (let i = P.length - 1; i >= 0; i--) { const p = P[i]; p.vy += 560 * s; p.vx *= k; p.vy *= k; p.f += p.vf * s; p.x += (p.vx + Math.sin(p.f) * 38) * s; p.y += p.vy * s; p.r += p.vr * s;
        if (p.vy > 0 && p.y >= p.yl) { const oltre = posa(p); if (oltre) { p.yl = oltre; continue; } P.splice(i, 1); } else if (p.y > H + 30) P.splice(i, 1); } },
      disegna(c, d) { for (const p of P) { if (p.d !== d) continue; const cs = Math.cos(p.f); c.save(); c.translate(p.x, p.y); c.rotate(p.r); c.scale(1, cs); c.fillStyle = cs < 0 ? ROV[p.c] : COL[p.c]; c.fillRect(-p.w / 2, -p.h / 2, p.w, p.h); c.restore(); } } };
  }
  /* un palloncino attorno all'origine: il riflesso è in alto a sinistra, il lato in ombra a destra in basso. b = { c, chiaro, scuro } */
  function palloncino(c, r, b, riflesso) {
    const g = c.createRadialGradient(-r * .32, -r * .42, r * .08, 0, 0, r * 1.25); g.addColorStop(0, b.chiaro); g.addColorStop(.38, b.c); g.addColorStop(1, b.scuro);
    c.fillStyle = g; c.beginPath(); c.ellipse(0, 0, r, r * 1.2, 0, 0, TAU); c.fill();
    c.fillStyle = b.scuro; c.beginPath(); c.moveTo(0, r * 1.15); c.lineTo(-r * .14, r * 1.33); c.lineTo(r * .14, r * 1.33); c.closePath(); c.fill();
    c.fillStyle = "rgba(255,255,255," + riflesso + ")"; c.beginPath(); c.ellipse(-r * .36, -r * .46, r * .13, r * .26, -.5, 0, TAU); c.fill();
  }
  /* palloncini su due piani (dietro e davanti alla torta): salgono ondeggiando */
  function Palloncini(rnd) {
    const L = [];
    return {
      crea(x, y, r, col, vy, piano) { L.push({ x, y, r, c: col, vy, piano, f: rnd() * TAU, w: .8 + rnd() * .8, amp: 5 + rnd() * 9, chiaro: mix(col, "#ffffff", .55), scuro: mix(col, "#2a0f4a", .3) }); },
      passo(dt) { const s = dt / 1000; for (let i = L.length - 1; i >= 0; i--) { const b = L[i]; b.y += b.vy * s; if (b.y < -b.r * 4.5) L.splice(i, 1); } },
      disegna(c, t, piano) { for (const b of L) { if (b.piano !== piano) continue; const r = b.r;
        c.save(); c.translate(b.x + Math.sin(t * .002 * b.w + b.f) * b.amp, b.y); c.rotate(Math.sin(t * .002 * b.w + b.f + 1) * .07); c.globalAlpha = piano === 2 ? 1 : .92;
        c.strokeStyle = "rgba(255,255,255,.45)"; c.lineWidth = 1; c.beginPath(); c.moveTo(0, r * 1.3); c.quadraticCurveTo(Math.sin(t * .002 + b.f) * r * .35, r * 2.1, Math.sin(t * .0017 + b.f * 2) * r * .2, r * 3.2); c.stroke();
        palloncino(c, r, b, .55); c.restore(); } } };
  }
  /* luci sfocate sullo sfondo, lente */
  function Luci(rnd, W, H, n) {
    const L = [], S = [alone(40, "rgba(255,214,150,1)"), alone(40, "rgba(150,190,255,1)"), alone(40, "rgba(255,150,200,1)")];
    for (let i = 0; i < n; i++) L.push({ x: rnd() * W, y: rnd() * H, r: 10 + rnd() * 26, a: .05 + rnd() * .09, vx: (rnd() - .5) * 8, vy: -3 - rnd() * 8, c: Math.floor(rnd() * 3) });
    return { passo(dt) { const s = dt / 1000; for (const l of L) { l.x += l.vx * s; l.y += l.vy * s; if (l.y < -40) { l.y = H + 40; l.x = rnd() * W; } } },
      disegna(c) { c.globalCompositeOperation = "lighter"; for (const l of L) { c.globalAlpha = l.a; c.drawImage(S[l.c], l.x - l.r, l.y - l.r, l.r * 2, l.r * 2); } c.globalAlpha = 1; c.globalCompositeOperation = "source-over"; } };
  }
  /* festone di bandierine: si srotola una bandierina dopo l'altra e poi dondola appena. Sulla parete, un po' più in basso e a destra, c'è la sua ombra («om» = di quanti punti).
     Di ogni bandierina si calcolano una volta per fotogramma i due angoli in alto, la punta e il mezzo del lato in alto (in Q); l'ombra di tutte è un tracciato solo */
  function Ghirlanda(W, y0, sag, n, alfa, lato, t0, sfasa, om) {
    const P = [], A = [], Q = new Float32Array(n * 8), scarto = 45 * Math.min(1, 12 / n); for (let i = 0; i <= n; i++) { const u = i / n; P.push([-14 + u * (W + 28), y0 + sag * 4 * u * (1 - u)]); }
    for (let i = 0; i < n; i++) A.push(Math.atan2(P[i + 1][1] - P[i][1], P[i + 1][0] - P[i][0]));
    const filo = c => { c.lineWidth = 1.4; c.beginPath(); P.forEach((p, i) => i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])); c.stroke(); };
    const triangolo = (c, j, k) => { c.moveTo(Q[j], Q[j + 1]); c.lineTo(Q[j + k], Q[j + k + 1]); c.lineTo(Q[j + 4], Q[j + 5]); c.closePath(); };
    return function (c, t) { const a0 = clamp((t - t0 + 150) / 300, 0, 1); if (a0 <= 0) return; let m = 0;
      for (; m < n; m++) { const s = molla((t - t0 - m * scarto) / 340); if (s <= 0) break; // le bandierine dopo questa non sono ancora uscite
        const a = A[m] + Math.sin(t * .0016 + m * .9 + sfasa) * .07, cs = Math.cos(a) * lato / 2, sn = Math.sin(a) * lato / 2, mx = (P[m][0] + P[m + 1][0]) / 2, my = (P[m][1] + P[m + 1][1]) / 2, j = m * 8;
        Q[j] = mx - cs; Q[j + 1] = my - sn; Q[j + 2] = mx + cs; Q[j + 3] = my + sn; Q[j + 4] = mx - sn * 2.6 * s; Q[j + 5] = my + cs * 2.6 * s; Q[j + 6] = mx; Q[j + 7] = my; }
      c.save(); c.globalAlpha = alfa * a0 * .5; c.translate(om, om * 1.6); c.strokeStyle = c.fillStyle = "#04031a"; filo(c); c.beginPath(); for (let i = 0; i < m; i++) triangolo(c, i * 8, 2); c.fill(); c.restore();
      c.save(); c.globalAlpha = alfa * a0; c.strokeStyle = "rgba(255,255,255,.6)"; filo(c);
      for (let i = 0; i < m; i++) { c.fillStyle = COL[(i + sfasa) % 6]; c.beginPath(); triangolo(c, i * 8, 2); c.fill(); c.fillStyle = "rgba(255,255,255,.22)"; c.beginPath(); triangolo(c, i * 8, 6); c.fill(); }
      c.restore(); };
  }
  /* il fondale fermo, dipinto una volta sola sulla tela di dietro: la parete (rischiarata da sinistra, e più chiara dietro la torta), due mazzi di palloncini
     lontani, fuori fuoco, e il tavolo con la tovaglia in prospettiva; verso chi guarda la tovaglia si perde nel buio (lì sta la scritta in basso) */
  function fondale(g, W, H, v, bx, by, kt) {
    const ye = v.ye, largo = Math.max(W * .75, 320 * kt);
    let gr = g.createLinearGradient(0, 0, 0, ye); gr.addColorStop(0, "#080a28"); gr.addColorStop(.5, "#141950"); gr.addColorStop(1, "#2a2064"); g.fillStyle = gr; g.fillRect(0, 0, W, ye + 1);
    macchia(g, W * .1, 0, W * 1.1, W * 1.1, "112,126,235,.17", 0); // la luce della stanza: da sinistra, in alto
    macchia(g, bx, ye - 20 * kt, largo, largo * .8, "128,84,180,.36", 0);
    /* i palloncini lontani, legati dietro il tavolo: il bordo sfuma (sono fuori fuoco) e i colori virano verso il blu della stanza */
    [-1, 1].forEach(lato => { const ax = bx + lato * Math.min(212 * kt, W / 2 - 34 * kt);
      [[-15, -112, 20], [16, -150, 24], [3, -80, 17]].forEach((b, i) => { const x = ax + lato * b[0] * kt, y = ye + b[1] * kt, r = b[2] * kt, col = mix(COL[((lato < 0 ? 0 : 3) + i * 2 + 1) % 6], "#1b1f52", .4), buio = mix(col, "#0a0b2a", .3);
        g.strokeStyle = "rgba(220,220,255,.2)"; g.lineWidth = Math.max(1, kt); g.beginPath(); g.moveTo(x, y + r * 1.2); g.quadraticCurveTo(x + lato * 5 * kt, (y + ye) / 2, ax, ye + 4); g.stroke();
        const gr = g.createRadialGradient(-r * .3, -r * .38, r * .05, 0, 0, r * 1.14); gr.addColorStop(0, mix(col, "#ffffff", .3)); gr.addColorStop(.45, col); gr.addColorStop(.76, buio); gr.addColorStop(1, "rgba(" + rgb(buio) + ",0)");
        g.save(); g.translate(x, y); g.rotate(lato * (.05 + i * .04)); g.scale(1, 1.2); g.fillStyle = gr; g.beginPath(); g.arc(0, 0, r * 1.14, 0, TAU); g.fill(); g.restore(); }); });
    /* la tovaglia */
    gr = g.createLinearGradient(0, ye, 0, H); gr.addColorStop(0, "#33256b"); gr.addColorStop(.3, "#43297f"); gr.addColorStop(1, "#2b1b55"); g.fillStyle = gr; g.fillRect(0, ye, W, H - ye);
    g.save(); g.beginPath(); g.rect(0, ye, W, H - ye); g.clip();
    const A = 58, B = 50, R = 9.5, zl = (v.u(ye) - 1) * 205 / RHO, zv = (v.u(H + 40) - 1) * 205 / RHO; // pallini a file sfalsate, ogni A unità di lato e B di profondità: lontano sono più piccoli, più schiacciati e più fitti
    for (let j = Math.max(-14, Math.floor(zv / B)); j <= Math.ceil(zl / B); j++) { const u = v.z(j * B), y = v.y(u), rx = R * kt / u, ry = R * kt * RHO / (u * u), n = Math.ceil(W / 2 * u / (A * kt)) + 1;
      g.fillStyle = "rgba(198,172,255," + (.24 * clamp(2.1 - u, .5, 1)).toFixed(3) + ")"; g.beginPath();
      for (let i = -n; i <= n; i++) { const x = v.x((i + (j & 1 ? .5 : 0)) * A, u); g.moveTo(x + rx, y); g.ellipse(x, y, rx, ry, 0, 0, TAU); }
      g.fill(); }
    macchia(g, bx, by + 4 * kt, 300 * kt, 300 * kt * .36, "176,146,255,.2", .1); // un po' di chiaro attorno alla torta, anche a candeline spente
    gr = g.createLinearGradient(0, by, 0, H); gr.addColorStop(0, "rgba(6,4,22,0)"); gr.addColorStop(1, "rgba(6,4,22,.7)"); g.fillStyle = gr; g.fillRect(0, by, W, H - by);
    g.restore();
    /* l'orlo del tavolo: appena sopra la parete è in ombra, sul bordo della tovaglia corre un filo di luce */
    gr = g.createLinearGradient(0, ye - 18 * kt, 0, ye); gr.addColorStop(0, "rgba(4,3,18,0)"); gr.addColorStop(1, "rgba(4,3,18,.5)"); g.fillStyle = gr; g.fillRect(0, ye - 18 * kt, W, 18 * kt);
    g.fillStyle = "rgba(214,196,255,.26)"; g.fillRect(0, ye, W, Math.max(1, 1.3 * kt));
  }
  /* la torta, disegnata una volta sola e vista un po' dall'alto: l'ombra sul tavolo, il piatto, due piani a cilindro con la glassa del colore della persona che cola,
     perle e zuccherini; a parte (cif) le candeline: le cifre degli anni in rilievo, oppure cinque candeline se l'anno non c'è; e (luce) il chiarore caldo che le
     candeline accese danno alla torta. Origine al centro della base; rende anche dove stanno gli stoppini. La glassa ha il colore pieno della persona
     sopra e davanti: il volume lo danno il filo di luce sul bordo, il riflesso a sinistra e l'ombra a destra */
  function spriteTorta(k, colore, rnd, cifre) {
    const u = 2 * k, LW = 404, LH = 266, ox = 150, oy = 188, c = tela(LW * u, LH * u), g = c.getContext("2d"), st = [];
    g.scale(u, u); g.translate(ox, oy); g.lineCap = "round";
    const R1 = 104, R2 = 72, SP = 6, Y1 = -80, G1 = Y1 - SP, Y2 = -154, cima = Y2 - SP, FASCIA = 19; // raggi dei due piani, quanto sporge (ed è spessa) la glassa, le altezze
    const ov = (x, y, r, a0, a1, cc) => g.ellipse(x, y, r, r * RHO, 0, a0 || 0, a1 == null ? TAU : a1, !!cc);
    const pieno = (x, y, r, col) => { g.fillStyle = col; g.beginPath(); ov(x, y, r); g.fill(); };
    const parete = (r, ys, yb) => { g.beginPath(); g.moveTo(-r, ys); g.lineTo(r, ys); g.lineTo(r, yb); ov(0, yb, r, 0, Math.PI); g.closePath(); }; // il fianco di un cilindro: sotto finisce con mezzo ovale
    /* dove stanno le candeline (serve prima, per le loro ombre sulla glassa) */
    g.font = "900 66px " + FONT_T;
    let x0 = 0; const larg = cifre ? cifre.map(ch => g.measureText(ch).width + 6) : [], tot = larg.reduce((a, b) => a + b, 0);
    const cand = cifre ? cifre.map((ch, i) => { const cx = -tot / 2 + x0 + larg[i] / 2; x0 += larg[i]; return { ch, cx, y: cima + 3, alto: g.measureText(ch).actualBoundingBoxAscent || 47.5, mezzo: larg[i] / 2 }; })
      : [-52, -26, 0, 26, 52].map((cx, i) => ({ cx, y: cima - 1 + 9 * Math.sqrt(1 - cx * cx / 3136), alto: 36 + rnd() * 12, mezzo: 5, col: COL[[1, 3, 0, 2, 5][i]] })); // cinque candeline su un arco: quella in mezzo è la più vicina
    /* 1. le ombre sul tavolo: la luce viene da sinistra e un po' da dietro, quindi cadono a destra e verso chi guarda; larga e sfumata, più scura sotto il piatto */
    macchia(g, 52, 20, 200, 56, OMB + ",.24", .2); macchia(g, 34, 16, 178, 52, OMB + ",.44", .45); macchia(g, 3, 9.5, 143, 39.5, "16,5,34,.62", .86);
    /* 2. il piatto: lo spessore del bordo, il sopra, la conca, il riflesso a sinistra, l'ombra della torta */
    let gr = g.createLinearGradient(-138, 0, 138, 0); gr.addColorStop(0, "#c3ccf5"); gr.addColorStop(1, "#747ec2"); pieno(0, 7, 138, gr);
    gr = g.createLinearGradient(-138, -20, 138, 30); gr.addColorStop(0, "#ffffff"); gr.addColorStop(.55, "#eef1ff"); gr.addColorStop(1, "#c3cbf2"); pieno(0, 0, 138, gr);
    g.strokeStyle = "rgba(128,138,200,.42)"; g.lineWidth = 1.6; g.beginPath(); ov(0, 1.5, 121); g.stroke();
    g.strokeStyle = "rgba(255,255,255,.95)"; g.lineWidth = 2.2; g.beginPath(); ov(0, 0, 135.5, Math.PI * .8, Math.PI * 1.3); g.stroke();
    g.save(); g.beginPath(); ov(0, 0, 138); g.clip(); macchia(g, 13, 3, R1 + 22, (R1 + 22) * RHO, OMB + ",.36", .6); g.restore();
    /* i pezzi di un piano: il fianco color panna (più chiaro a sinistra, in ombra a destra e verso il basso), le perle alla base, la glassa */
    const piano = (r, ys, yb) => { parete(r, ys, yb); let gr = g.createLinearGradient(-r, 0, r, 0); [[0, "#e2c391"], [.22, "#fff9ea"], [.45, "#fbeac8"], [.8, "#e3c08b"], [1, "#b88c5a"]].forEach(s => gr.addColorStop(s[0], s[1])); g.fillStyle = gr; g.fill();
      gr = g.createLinearGradient(0, ys, 0, yb + r * RHO); gr.addColorStop(.55, "rgba(110,60,40,0)"); gr.addColorStop(1, "rgba(110,60,40,.2)"); g.fillStyle = gr; g.fill(); };
    const perle = (r, yb) => { for (let a = .075; a <= .926; a += 15.2 / (Math.PI * r)) { const th = Math.PI * (1 - a), x = (r + 1.5) * Math.cos(th), y = yb + (r + 1.5) * RHO * Math.sin(th) - 4;
        macchia(g, x + 2, y + 4.4, 6.5, 2.4, OMB + ",.3", .3); const gr = g.createRadialGradient(x - 1.7, y - 1.9, .4, x, y, 5.4); gr.addColorStop(0, "#ffffff"); gr.addColorStop(.5, "#fff3dc"); gr.addColorStop(1, "#cfae80"); g.fillStyle = gr; g.beginPath(); g.arc(x, y, 5.2, 0, TAU); g.fill(); } };
    const zuccherino = (x, y, dx, dy, w) => { g.lineWidth = w; g.strokeStyle = "rgba(" + OMB + ",.3)"; g.beginPath(); g.moveTo(x - dx + .8, y - dy + 1); g.lineTo(x + dx + .8, y + dy + 1); g.stroke(); g.strokeStyle = COL[Math.floor(rnd() * 7)]; g.beginPath(); g.moveTo(x - dx, y - dy); g.lineTo(x + dx, y + dy); g.stroke(); };
    const glassa = (r, ys, yb, sopra) => { const R = r + SP, yt = ys - SP, ry = R * RHO, p = new Path2D(); // la fascia che scende dal bordo, con le gocce: un tracciato solo
      p.moveTo(-R, yt); p.lineTo(R, yt); p.lineTo(R, yt + FASCIA); p.ellipse(0, yt + FASCIA, R, ry, 0, 0, Math.PI); p.closePath();
      for (let a = .1 + rnd() * .03; a < .9; a += (21 + rnd() * 10) / (Math.PI * R)) { const sn = Math.sin(Math.PI * a), x = -R * Math.cos(Math.PI * a), w = 4 + 10 * sn, len = (7 + rnd() * 19) * (.45 + .55 * sn); tondo(p, x - w / 2, yt + FASCIA + ry * sn - 7, w, len + 7, w / 2); }
      g.save(); parete(r, ys, yb); g.clip(); g.translate(2, 3.5); g.fillStyle = "rgba(96,52,44,.24)"; g.fill(p); g.restore(); // l'ombra della glassa sul fianco, appena sotto
      g.fillStyle = colore; g.fill(p);
      g.save(); g.clip(p); let gr = g.createLinearGradient(-R, 0, R, 0); gr.addColorStop(0, "rgba(" + OMB + ",.26)"); gr.addColorStop(.1, "rgba(" + OMB + ",0)"); gr.addColorStop(.64, "rgba(" + OMB + ",0)"); gr.addColorStop(1, "rgba(" + OMB + ",.5)"); g.fillStyle = gr; g.fillRect(-R, yt, 2 * R, FASCIA + ry + 40); g.restore();
      g.strokeStyle = "rgba(255,255,255,.3)"; g.lineWidth = 3.4; g.beginPath(); g.ellipse(0, yt + 6.5, R - 1, ry, 0, Math.PI * .86, Math.PI * .62, true); g.stroke(); // il riflesso lucido sulla fascia
      for (let i = 0, n = Math.round(R / 6); i < n; i++) { const a = .07 + rnd() * .86, sn = Math.sin(Math.PI * a), an = rnd() * TAU; zuccherino(-(R - 1) * Math.cos(Math.PI * a), yt + ry * sn + 5 + rnd() * (FASCIA - 8), Math.cos(an) * 3 * (.35 + .65 * sn), Math.sin(an) * 3, 2.5); }
      g.fillStyle = colore; g.beginPath(); g.ellipse(0, yt, R, ry, 0, 0, TAU); g.fill(); // la faccia di sopra
      g.save(); g.beginPath(); g.ellipse(0, yt, R, ry, 0, 0, TAU); g.clip(); sopra();
      for (let i = 0, n = Math.round(R / 7); i < n; i++) { const fi = rnd() * TAU, d = (.3 + rnd() * .62) * R, an = rnd() * TAU; zuccherino(Math.cos(fi) * d, yt + Math.sin(fi) * d * RHO, Math.cos(an) * 2.8, Math.sin(an) * 2.8 * RHO, 2.2); }
      g.restore();
      gr = g.createLinearGradient(-R, 0, R, 0); gr.addColorStop(0, "rgba(255,255,255,.1)"); gr.addColorStop(.22, "rgba(255,255,255,.72)"); gr.addColorStop(.6, "rgba(255,255,255,.14)"); gr.addColorStop(1, "rgba(255,255,255,0)");
      g.strokeStyle = gr; g.lineWidth = 2.2; g.beginPath(); g.ellipse(0, yt + .6, R - 1.2, ry - .6, 0, Math.PI * .98, Math.PI * .08, true); g.stroke(); }; // il bordo arrotondato prende luce
    /* 3. il piano di sotto, poi quello di sopra (che gli fa ombra, a destra) */
    piano(R1, Y1, 0); perle(R1, 0);
    glassa(R1, Y1, 0, () => { macchia(g, 15, G1 + 3.5, R2 + 17, (R2 + 17) * RHO, OMB + ",.36", .6); macchia(g, 1, G1 + 1, R2 + 8, (R2 + 8) * RHO, OMB + ",.3", .8); });
    piano(R2, Y2, G1); perle(R2, G1);
    glassa(R2, Y2, G1, () => cand.forEach(q => macchia(g, q.cx + 5 + q.mezzo * .25, q.y + 1.5, q.mezzo + 7, 4.8, OMB + ",.44", .4)));
    /* il chiarore delle candeline sulla torta: una luce calda dall'alto, solo dove arriva (il piano di sopra) e ritagliata sulla torta; a metà misura: è una sfumatura */
    const LX = 120, LY = oy, LA = 100, lu = tela(LX * u, LA * u / 2), gl = lu.getContext("2d"); gl.scale(u / 2, u / 2); gl.translate(LX, LY);
    gr = gl.createRadialGradient(0, cima - 50, 8, 0, cima - 50, 122); gr.addColorStop(0, "rgba(255,206,130,.85)"); gr.addColorStop(1, "rgba(255,206,130,0)"); gl.fillStyle = gr; gl.fillRect(-LX, -LY, 2 * LX, LA);
    gl.setTransform(1, 0, 0, 1, 0, 0); gl.globalCompositeOperation = "destination-in"; gl.drawImage(c, (ox - LX) * u, 0, 2 * LX * u, LA * u, 0, 0, lu.width, lu.height);
    /* 4. le candeline, su una tela loro, grande quanto serve (sopra la torta e sopra il chiarore) */
    const CX = (cifre ? tot / 2 : 57) + 8, SU = Math.max(...cand.map(q => q.alto)) + 20, cf = tela(2 * CX * u, (SU + 12) * u), h = cf.getContext("2d"); h.scale(u, u); h.translate(CX, SU - cima); h.lineCap = "round"; h.lineJoin = "round";
    if (cifre) { const SPES = 6; h.font = "900 66px " + FONT_T; h.textAlign = "center"; h.textBaseline = "alphabetic"; // cifre d'oro spesse: da sopra se ne vede lo spessore, in piena luce
      cand.forEach(q => { const top = q.y - q.alto;
        h.strokeStyle = "#8a4b12"; h.lineWidth = 7; for (let i = SPES; i >= 0; i--) h.strokeText(q.ch, q.cx, q.y - i);
        h.fillStyle = "#fff0bd"; for (let i = SPES; i >= 1; i--) h.fillText(q.ch, q.cx, q.y - i);
        h.lineWidth = 4; h.strokeText(q.ch, q.cx, q.y);
        const gr = h.createLinearGradient(0, top, 0, q.y); gr.addColorStop(0, "#fff7d6"); gr.addColorStop(.5, "#ffd166"); gr.addColorStop(1, "#e3a224"); h.fillStyle = gr; h.fillText(q.ch, q.cx, q.y);
        h.strokeStyle = "#2b1d12"; h.lineWidth = 2.2; h.beginPath(); h.moveTo(q.cx, top - SPES / 2); h.lineTo(q.cx + 1, top - SPES - 6); h.stroke(); st.push({ x: q.cx + 1, y: top - SPES - 7 }); });
    } else cand.forEach(q => { const x = q.cx, top = q.y - q.alto, gr = h.createLinearGradient(x - 4.5, 0, x + 4.5, 0); gr.addColorStop(0, mix(q.col, "#ffffff", .4)); gr.addColorStop(.45, q.col); gr.addColorStop(1, mix(q.col, "#2a0f4a", .42));
        h.fillStyle = gr; rr(h, x - 4.5, top, 9, q.alto + 1.5, 2.4); h.fill(); h.save(); rr(h, x - 4.5, top, 9, q.alto + 1.5, 2.4); h.clip(); h.strokeStyle = "rgba(255,255,255,.7)"; h.lineWidth = 3; for (let y = top - 4; y < q.y + 8; y += 11) { h.beginPath(); h.moveTo(x - 7, y + 6); h.lineTo(x + 7, y - 2); h.stroke(); } h.restore();
        h.fillStyle = mix(q.col, "#ffffff", .55); h.beginPath(); h.ellipse(x, top + 1.2, 4.5, 1.5, 0, 0, TAU); h.fill();
        h.strokeStyle = "#2b1d12"; h.lineWidth = 2; h.beginPath(); h.moveTo(x, top + 1); h.lineTo(x + 1, top - 8); h.stroke(); st.push({ x: x + 1, y: top - 9 }); });
    return { img: c, ox, oy, w: LW, h: LH, luce: lu, lx: LX, ly: LY, lw: 2 * LX, lh: LA, cif: cf, cx: CX, cy: SU - cima, cw: 2 * CX, ch: SU + 12, stoppini: st };
  }
  /* la scena: o = { W, H, su e giu (dove comincia e dove finisce il testo, in punti dall'alto), fondo (dove comincia la scritta in basso), scritta (la riga della scritta
     in basso: su, giu, mezzo = metà larghezza), tu (è il mio compleanno: le candeline le spengo io), cifre (gli anni, una cifra per candelina; null = cinque candeline),
     colore (la glassa), dietro (il contesto della tela del fondale: qui viene dipinto il fondale, e poi i coriandoli che si posano) }.
     passo(ms) la fa avanzare, disegna(contesto) la disegna, tocco() dice cosa fa un tocco adesso («preso» = candeline spente, «chiudi», «aspetta»),
     stato() dice cosa mostrare (testo, scritta in basso), quando comincia la festa vera e propria (coriandoli e palloncini) e quando è finita.
     Le misure seguono lo schermo: la torta (k) sta tra il testo e la scritta in basso, i festoni (kg) sopra il testo; il tavolo segue la torta. */
  function Torta(o) {
    const W = o.W, H = o.H, rnd = mul(7), R = (a, b) => a + rnd() * (b - a), bx = W / 2, sta = base => clamp(Math.min(W / 393, (base - o.giu - 14) / 330), .2, 1.6);
    const b0 = Math.round(H * .83), by = Math.min(b0, Math.round(o.fondo - 6 - 58 * sta(b0))), k = sta(by), z = Math.max(1, k), q = H / 852, // il piatto, visto dall'alto, scende sotto la base di 58 k
       y2 = Math.min(70, o.su * .4), kg = clamp((o.su - 22 - y2) / 97, .2, k);
    const kt = k * 1.22, cifre = o.cifre, sp = spriteTorta(kt, o.colore, rnd, cifre), v = Vista(bx, by, kt), dietro = o.dietro, riga = o.scritta;
    if (dietro) fondale(dietro, W, H, v, bx, by, kt);
    const caldo = alone(48, "rgba(255,190,96,.95)"), stanza = alone(160, "rgba(255,170,80,.55)"), nebbia = alone(24, "rgba(205,210,232,.6)", "rgba(205,210,232,0)");
    /* la luce delle candeline sulla tovaglia, già tagliata all'orlo del tavolo: attorno al piatto non arriva (la torta le fa ombra) e si spegne prima della scritta in basso.
       Si vede solo ai lati della torta: dove lo schermo è stretto (telefono in piedi) non c'è */
    let pozza = null; if (W / 2 > 250 * kt) { pozza = tela(W, H - v.ye); const gp = pozza.getContext("2d"); macchia(gp, bx, by - v.ye + 8 * kt, 330 * kt, 330 * kt * .36, "255,170,92,.5", .12);
      gp.globalCompositeOperation = "destination-out"; macchia(gp, bx + 8 * kt, by - v.ye + 12 * kt, 214 * kt, 214 * kt * .31, "0,0,0,1", .7);
      if (riga) { const y = riga.su - v.ye, gr = gp.createLinearGradient(0, y - 44, 0, y - 4); gr.addColorStop(0, "rgba(0,0,0,0)"); gr.addColorStop(1, "rgba(0,0,0,1)"); gp.fillStyle = gr; gp.fillRect(0, y - 44, W, H); } }
    const F = sp.stoppini.map((s, i) => ({ x: s.x * kt, y: s.y * kt, acc: 2000 + i * (cifre ? 420 : 230), f1: R(0, TAU), f2: R(0, TAU), fatto: false }));
    /* dove si posa un coriandolo: quelli lontani dietro la torta (tra l'orlo del tavolo e la base), quelli vicini davanti al piatto o più giù dello schermo */
    const terra = d => d ? by + 52 * kt + rnd() * (H + 70 - by - 52 * kt) * 1.2 : v.ye + 5 + rnd() * Math.max(4, by - v.ye - 9);
    const stesa = y => clamp(RHO / v.u(y), .16, .6), pezzo = (g, p, dx, dy, col) => { g.save(); g.translate(p.x + dx, p.y + dy); g.scale(1, stesa(p.y)); g.rotate(p.r); g.fillStyle = col; g.fillRect(-p.w / 2, -p.h / 2, p.w, p.h); g.restore(); };
    /* un coriandolo tocca il tavolo: non sotto la scritta in basso né a ridosso (5 punti liberi oltre il pezzo steso e la sua ombra: su iPad i pezzi sono più grandi). Lì prosegue
       e si posa più avanti, dove capita fino a fuori schermo (non tutti in fila sotto la scritta); altrimenti resta dipinto sul fondale, steso, con la sua ombra */
    const posa = p => { if (riga) { const e = 6.3 + stesa(p.y) * Math.hypot(p.w, p.h) / 2; if (Math.abs(p.x - bx) < riga.mezzo + p.h && p.y > riga.su - e && p.y < riga.giu + e) return riga.giu + e + rnd() * Math.max(24, H + 40 - riga.giu - e); }
      if (dietro && p.y < H + 10) { dietro.globalAlpha = lerp(1, .5, clamp((p.y - by) / Math.max(1, H - by), 0, 1)); pezzo(dietro, p, 1.3, 1.3, "rgba(10,4,28,.5)"); pezzo(dietro, p, 0, 0, COL[p.c]); dietro.globalAlpha = 1; }
      return 0; };
    const ultima = F[F.length - 1].acc + 300, cor = Coriandoli(rnd, 170, z, terra, posa), pal = Palloncini(rnd), luci = Luci(rnd, W, H, 14 * clamp(Math.floor(W * H / 335000), 1, 3)), fumo = [], sc = [];
    const g1 = Ghirlanda(W, y2 - 8, 30 * kg, Math.round(W / (33 * kg)), .42, 19 * kg, 250, 3, 3 * kg), g2 = Ghirlanda(W, y2, 62 * kg, Math.round(W / (39 * kg)), 1, 27 * kg, 450, 0, 6 * kg);
    let t = 0, soffio = -1, finale = -1, piove = 0, sbuffa = 0;
    /* la torta arriva da davanti (dal basso dello schermo), scivolando sul tavolo verso il suo posto: «arrivo» va da 1 a 0, e più è vicina più è grande */
    const autoFinale = o.tu ? 7600 : 4300, arrivo = () => 1 - fuori((t - 600) / 1300), salita = () => arrivo() * (H - by + 330 * kt);
    const fiamma = (c, x, y, s, lean) => { if (s <= .02) return;
      c.save(); c.translate(x, y); c.rotate(lean);
      c.globalCompositeOperation = "lighter"; c.globalAlpha = .6 * Math.min(1, s); c.drawImage(caldo, -46 * s, -60 * s, 92 * s, 92 * s);
      c.globalCompositeOperation = "source-over"; c.globalAlpha = 1; const h = 27 * s, w = 8.5 * s, gr = c.createLinearGradient(0, 2, 0, -h); gr.addColorStop(0, "#ff7b1a"); gr.addColorStop(.45, "#ffc94d"); gr.addColorStop(1, "#fff6d0");
      c.fillStyle = gr; c.beginPath(); c.moveTo(0, 2); c.bezierCurveTo(w, -h * .15, w * .9, -h * .6, 0, -h); c.bezierCurveTo(-w * .9, -h * .6, -w, -h * .15, 0, 2); c.fill();
      c.fillStyle = "rgba(255,255,255,.9)"; c.beginPath(); c.ellipse(0, -h * .26, w * .36, h * .2, 0, 0, TAU); c.fill(); c.restore(); };
    /* il finale: due getti di coriandoli dai lati della torta e otto palloncini che salgono (i quattro vicini da sotto lo schermo, i quattro lontani da dietro il tavolo:
       spuntano subito dall'orlo), poi una pioggia leggera */
    const scatta = () => { finale = t; cor.getto(bx - 150 * kt, by - 16, -Math.PI * .37, .75, 1500 * z, 62); cor.getto(bx + 150 * kt, by - 16, -Math.PI * .63, .75, 1500 * z, 62);
      for (let i = 0; i < 8; i++) { const lato = i % 2 ? 1 : -1, p = i < 4 ? 1 : 2; pal.crea(W / 2 + lato * W * (.3 + rnd() * .17), p === 2 ? H + (40 + rnd() * 280) * q : v.ye + (40 + rnd() * 180) * q, (p === 2 ? 30 : 21) * k * (.85 + rnd() * .3), COL[i % 6], -(p === 2 ? 118 : 84) * (.85 + rnd() * .3) * q, p); } };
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
      disegna(c) { const yT = by + salita(), kk = kt * (1 + .4 * arrivo());
        c.save(); c.beginPath(); c.rect(0, 0, W, v.ye); c.clip(); luci.disegna(c); g1(c, t); pal.disegna(c, t, 1); c.restore(); // luci e palloncini lontani stanno dietro il tavolo
        g2(c, t);
        let luce = 0; const stato = F.map((f, i) => { const a = accesa(f, i); luce += a.s; return a; }); luce /= F.length; const trema = .94 + .06 * Math.sin(t * .011);
        if (luce > .01) { c.globalCompositeOperation = "lighter"; c.globalAlpha = .5 * luce * trema; const r = 300 * k; c.drawImage(stanza, bx - r, yT - 225 * kt - r, r * 2, r * 2); // la luce calda delle candeline sulla stanza…
          c.globalCompositeOperation = "source-over"; if (pozza) { c.globalAlpha = luce * trema; c.drawImage(pozza, 0, v.ye); } c.globalAlpha = 1; } // …e sulla tovaglia
        cor.disegna(c, 0);
        c.drawImage(sp.img, bx - sp.ox * kk, yT - sp.oy * kk, sp.w * kk, sp.h * kk);
        if (luce > .01) { c.globalCompositeOperation = "lighter"; c.globalAlpha = .55 * luce * trema; c.drawImage(sp.luce, bx - sp.lx * kk, yT - sp.ly * kk, sp.lw * kk, sp.lh * kk); c.globalAlpha = 1; c.globalCompositeOperation = "source-over"; }
        c.drawImage(sp.cif, bx - sp.cx * kk, yT - sp.cy * kk, sp.cw * kk, sp.ch * kk);
        F.forEach((f, i) => { const a = stato[i], tr = 1 + .12 * Math.sin(t * .013 + f.f1) + .06 * Math.sin(t * .031 + f.f2); fiamma(c, bx + f.x, yT + f.y, a.s * tr * kt * 1.45, .12 * Math.sin(t * .005 + f.f1) + a.off * 1.15); });
        c.fillStyle = "#fff3c4"; for (const p of sc) { c.globalAlpha = clamp(p.v, 0, 1); c.beginPath(); c.arc(p.x, p.y, 1.6, 0, TAU); c.fill(); } c.globalAlpha = 1;
        for (const p of fumo) { c.globalAlpha = clamp(p.v, 0, 1) * .5; c.drawImage(nebbia, p.x - p.r, p.y - p.r, p.r * 2, p.r * 2); } c.globalAlpha = 1;
        pal.disegna(c, t, 2); cor.disegna(c, 1); },
      tocco() { if (o.tu && soffio < 0 && finale < 0) { if (t >= ultima) { soffio = t; return "preso"; } return "aspetta"; } return (o.tu ? finale >= 0 && t >= finale + 900 : t >= 3300) ? "chiudi" : "aspetta"; },
      stato() { const prima = o.tu && soffio < 0 && finale < 0, da = soffio >= 0 ? soffio : finale; // «da»: quando è finito il momento delle candeline; la scritta cambia poco dopo, mentre non si vede
        return { testo: t >= 2700, tocca: o.tu ? (prima ? t >= ultima + 400 : finale >= 0 && t >= finale + 900) : t >= 3300, scritta: o.tu && (prima || t < da + 700) ? "Tocca per spegnere le candeline" : "Tocca per entrare", festa: finale >= 0, fine: finale >= 0 && t >= finale + 6500 }; },
      tempo: () => t };
  }

  function mostra(o, poi) {
    o = o || {}; if (document.querySelector(".fm-festa")) return;
    if (!document.getElementById("fmFestaCss")) { const st = document.createElement("style"); st.id = "fmFestaCss"; st.textContent = CSS; document.head.appendChild(st); }
    const torta = o.scena === "torta", anni = torta && o.anni > 0 ? Math.round(o.anni) : 0; // nei compleanni la torta; gli anni sono le candeline (e una riga per chi ascolta lo schermo)
    const f = document.createElement("div"); f.className = "fm-festa" + (torta ? " torta" : ""); f.setAttribute("role", "dialog"); f.setAttribute("aria-label", String(o.titolo || "Festa"));
    f.innerHTML = `<canvas aria-hidden="true"></canvas>${torta ? `<canvas class="fondale" aria-hidden="true"></canvas>` : ""}<div class="tx"><h1>${X(o.titolo)}</h1>${anni ? `<p class="vh">${anni} anni</p>` : ""}${o.sotto ? `<p>${X(o.sotto)}</p>` : ""}</div><small>Tocca per entrare</small>`;
    (o.dentro || document.body).appendChild(f); if (o.dentro) f.classList.add("dentro"); // «dentro»: solo per l'anteprima in un riquadro
    let chiuso = false, raf = 0, misura = null, limite = null, canto = false; const timer = [], suoni = window.FM && window.FM.suoni;
    const chiudi = () => { if (chiuso) return; chiuso = true; timer.forEach(clearTimeout); if (canto) try { suoni.zitto(); } catch (e) {} f.classList.add("via"); setTimeout(() => { cancelAnimationFrame(raf); try { removeEventListener("resize", misura); document.removeEventListener("visibilitychange", limite); } catch (e) {} f.remove(); if (poi) poi(); }, 600); };
    if (torta) {
      const scritta = f.querySelector("small"), tx = f.querySelector(".tx"), cv = f.querySelector("canvas"), fo = f.querySelector(".fondale"), dpr = Math.min(2, window.devicePixelRatio || 1), ferma = fermo();
      const colore = /^#[0-9a-f]{6}$/i.test(o.colore) ? o.colore : "#ff5fa2", cifre = anni ? String(anni).split("") : null;
      let sc = null, cx = null, cf = null, W = 0, H = 0, rotta = false, soffiato = -1, ultimo = 0, resto = 0;
      /* la festa non deve mai bloccare l'app: se il disegno non parte o si rompe, anche a scena avviata, restano il testo e «Tocca per entrare» sullo sfondo di sempre:
         il fondale se ne va e la tela che si muove si svuota (riassegnarle la larghezza la azzera, qualunque cosa fosse rimasta a metà) */
      const senza = () => { rotta = true; cancelAnimationFrame(raf); fo.remove(); cv.width = cv.width; scritta.textContent = "Tocca per entrare"; f.classList.add("su", "tocca"); };
      const dipingi = () => { const st = sc.stato(), s = ferma ? "Tocca per entrare" : st.scritta; f.classList.toggle("su", ferma || st.testo); f.classList.toggle("tocca", ferma || st.tocca); if (scritta.textContent !== s) scritta.textContent = s;
        cx.clearRect(0, 0, W, H); sc.disegna(cx); return st; };
      /* la scena alla misura dello schermo; se lo schermo cambia (rotazione) si rifà uguale e si riporta al punto in cui era, soffio compreso */
      misura = () => { if (rotta) return;
        try { const fin = ferma ? T_FERMA : sc ? sc.tempo() : 0; cx = cx || cv.getContext("2d"); cf = cf || fo.getContext("2d"); W = f.clientWidth; H = f.clientHeight; [[cv, cx], [fo, cf]].forEach(([e, g]) => { e.width = W * dpr; e.height = H * dpr; g.setTransform(dpr, 0, 0, dpr, 0, 0); });
          const st = getComputedStyle(scritta); cx.font = st.fontWeight + " " + st.fontSize + " " + st.fontFamily; // quanto è larga la scritta in basso (la più lunga): lì sotto i coriandoli non si posano
          sc = Torta({ W, H, su: tx.offsetTop, giu: tx.offsetTop + tx.offsetHeight, fondo: scritta.offsetTop, scritta: { su: scritta.offsetTop, giu: scritta.offsetTop + scritta.offsetHeight, mezzo: cx.measureText("Tocca per spegnere le candeline").width / 2 + 10 }, tu: !!o.tu, cifre, colore, dietro: cf }); while (sc.tempo() < fin) { if (soffiato >= 0 && sc.tempo() >= soffiato) sc.tocco(); sc.passo(PASSO); }
          if (ferma) dipingi(); } catch (e) { senza(); } };
      /* la canzoncina («Tanti auguri a te», dal motore dei suoni dell'app: rispetta «Suoni» spenti e il tasto del silenzioso) parte con la festa vera e propria, una volta sola
         (non riparte se la scena si rifà). L'iPhone lascia suonare solo dopo un tocco: per chi festeggia è il tocco che spegne le candeline (la musica attacca mezzo secondo dopo,
         coi coriandoli); quando la festa comincia da sola (gli altri, o chi non tocca) suona solo se l'audio è già sveglio, se no si resta in silenzio come prima.
         La si chiede solo ad audio sveglio: se al tocco dorme ancora (è il primo tocco, e il telefono ci mette un attimo) parte appena è sveglio, dal finale in poi,
         invece di andare persa; a festa chiusa non parte più (la scena gira ancora mentre sfuma, e nessuno la fermerebbe).
         Finché suona la festa resta aperta (un tocco la chiude comunque, e la musica tace), e il limite di sicurezza la aspetta: i 20 secondi di prima più i 12 della canzoncina */
      const canta = tra => { if (canto || chiuso) return;
        try { if (!suoni || suoni.stato() !== "running") return; canto = true; if (suoni.suona("auguri", { sempre: true, tra })) { clearTimeout(timer.pop()); timer.push(setTimeout(chiudi, 32000)); } } catch (e) {} };
      const suona = () => { try { return suoni.resta() > 0; } catch (e) { return false; } };
      const giro = ora => { if (rotta) return;
        try { resto += Math.min(100, ora - (ultimo || ora)); ultimo = ora; while (resto >= PASSO) { resto -= PASSO; sc.passo(PASSO); } const st = dipingi(); if (st.festa) canta(0); if (st.fine && !suona()) chiudi(); } catch (e) { senza(); return; }
        raf = requestAnimationFrame(giro); }; // il browser sospende da solo questo giro quando la pagina non si vede: la scena riprende da dov'era
      f.addEventListener("click", () => { if (rotta || ferma) { chiudi(); return; } const e = sc.tocco(); if (e === "preso") { soffiato = sc.tempo(); canta(.52); } else if (e === "chiudi") chiudi(); });
      /* in ogni caso non resta aperta (da sola la scena finisce prima: al più tardi dopo 15 secondi, 19 con la canzoncina). Il conto si fa solo con l'app davanti agli occhi: chi esce
         un momento a festa aperta la ritrova dov'era, ridipinta da capo (iOS può svuotare le tele di un'app in secondo piano, e il fondale si dipinge una volta sola) */
      limite = () => { clearTimeout(timer.pop()); if (!document.hidden) { timer.push(setTimeout(chiudi, ferma ? 11000 : 20000)); if (sc) misura(); } }; limite(); document.addEventListener("visibilitychange", limite);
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
