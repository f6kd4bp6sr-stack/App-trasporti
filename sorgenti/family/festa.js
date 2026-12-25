/* Family · la piccola festa con i fuochi d'artificio.
   Una sola animazione per tutte le occasioni; cambia solo il testo:
   - 24 dicembre: «Buon Natale!»
   - compleanni (giorno e mese scritti in Regia): «Tanti auguri, …!» per chi festeggia, «Oggi è il compleanno di …» per gli altri.
   Compare alla prima apertura del giorno; si chiude toccando (o da sola dopo qualche secondo).
   Con «Riduci movimento» niente razzi: restano le scintille ferme e il testo.
   Uso: FM_FESTA.oggi(FM, lettera) → { k, titolo, sotto } oppure null;  FM_FESTA.mostra({ titolo, sotto }, poi). */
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
    const bisestile = anno % 4 === 0 && (anno % 100 !== 0 || anno % 400 === 0);
    const chi = Object.keys(comp).filter(c => comp[c] === md || (comp[c] === "02-29" && md === "03-01" && !bisestile)); // nato il 29 febbraio: negli anni normali si festeggia il 1° marzo
    const io_ = chi.includes(io), altriC = chi.filter(c => c !== io && nomeDi(c)), altri = altriC.map(nomeDi);
    if (md === "12-24") return { k: "natale-" + anno, titolo: "Buon Natale!", sotto: "Auguri da tutta la famiglia 🎄" + (io_ ? " e tanti auguri di buon compleanno 🎂" : altri.length ? " · oggi è anche il compleanno di " + elenco(altri) + " 🎂" : "") };
    if (io_) { const n = nomeDi(io); return { k: "comp-" + io + "-" + anno, anni: anni(io), titolo: "Tanti auguri" + (n ? ", " + n : "") + "!", sotto: "Buon compleanno da tutta la famiglia 🎂" + (altri.length ? " · oggi festeggia anche " + elenco(altri) : "") }; }
    if (altri.length) return { k: "comp-" + chi.join("") + "-" + anno, anni: altri.length === 1 ? anni(altriC[0]) : null, titolo: "Oggi è il compleanno di " + elenco(altri) + "!", sotto: FM.chatAttiva && FM.chatAttiva() ? "Scrivi i tuoi auguri in Messaggi 💬🎂" : "Non dimenticare gli auguri 🎂" };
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
.fm-festa .anni{margin:4px 0 14px;font:800 76px/1 -apple-system,system-ui,sans-serif;color:#ffd166;text-shadow:0 0 22px rgba(255,209,102,.6),0 3px 6px rgba(0,0,0,.5)}
.fm-festa .anni span{display:block;margin-top:2px;font-size:22px;letter-spacing:.5px;color:#fff3c4}
.fm-festa p{margin:0;font:600 17px/1.4 -apple-system,system-ui,sans-serif;color:#e8ecff;text-shadow:0 1px 3px rgba(0,0,0,.6)}
.fm-festa small{position:absolute;left:0;right:0;bottom:calc(env(safe-area-inset-bottom) + 26px);text-align:center;font:600 14px -apple-system,system-ui,sans-serif;color:#c9d0f5;opacity:0;transition:opacity .6s}
.fm-festa.tocca small{opacity:.9}
.fm-festa .fermo{position:absolute;inset:0;pointer-events:none;font-size:44px}
.fm-festa .fermo span{position:absolute}
@keyframes fmFestaIn{from{opacity:0}to{opacity:1}}`;

  const COLORI = [["#ffd166", "#fff3c4"], ["#ef476f", "#ffc2d1"], ["#06d6a0", "#c4ffee"], ["#4cc9f0", "#d4f3ff"], ["#f77f00", "#ffd9b3"], ["#c77dff", "#ecd7ff"], ["#ffffff", "#ffffff"]];

  function mostra(o, poi) {
    o = o || {}; if (document.querySelector(".fm-festa")) return;
    if (!document.getElementById("fmFestaCss")) { const st = document.createElement("style"); st.id = "fmFestaCss"; st.textContent = CSS; document.head.appendChild(st); }
    const f = document.createElement("div"); f.className = "fm-festa"; f.setAttribute("role", "dialog"); f.setAttribute("aria-label", String(o.titolo || "Festa"));
    f.innerHTML = `<canvas aria-hidden="true"></canvas><div class="tx"><h1>${X(o.titolo)}</h1>${o.anni ? `<div class="anni" aria-label="${+o.anni} anni">${+o.anni}<span>anni</span></div>` : ""}${o.sotto ? `<p>${X(o.sotto)}</p>` : ""}</div><small>Tocca per entrare</small>`;
    (o.dentro || document.body).appendChild(f); if (o.dentro) f.classList.add("dentro"); // «dentro»: solo per l'anteprima in un riquadro
    let chiuso = false, raf = 0; const timer = [];
    const chiudi = () => { if (chiuso) return; chiuso = true; timer.forEach(clearTimeout); f.classList.add("via"); setTimeout(() => { cancelAnimationFrame(raf); try { removeEventListener("resize", misura); } catch (e) {} f.remove(); if (poi) poi(); }, 600); };
    timer.push(setTimeout(() => f.classList.add("su"), 500), setTimeout(() => f.classList.add("tocca"), 2200), setTimeout(chiudi, 11000));
    f.addEventListener("click", () => { if (f.classList.contains("tocca") || fermo()) chiudi(); });
    if (fermo()) { /* niente movimento: qualche scintilla ferma e il testo */
      f.querySelector("canvas").remove(); const s = document.createElement("div"); s.className = "fermo";
      s.innerHTML = [["🎆", 12, 14], ["🎇", 70, 10], ["✨", 82, 30], ["🎆", 20, 66], ["✨", 58, 72], ["🎇", 78, 60]].map(([e, x, y]) => `<span style="left:${x}%;top:${y}%">${e}</span>`).join("");
      f.prepend(s); f.classList.add("su", "tocca"); return f;
    }
    /* fuochi d'artificio su canvas: razzi che salgono e scoppiano in scintille che cadono e si spengono */
    const cv = f.querySelector("canvas"), cx = cv.getContext("2d"), dpr = Math.min(2, window.devicePixelRatio || 1);
    let W = 0, H = 0; const misura = () => { W = f.clientWidth; H = f.clientHeight; cv.width = W * dpr; cv.height = H * dpr; cx.setTransform(dpr, 0, 0, dpr, 0, 0); };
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
