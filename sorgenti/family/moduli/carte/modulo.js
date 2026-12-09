/* Ampliamento «Carte» (sezione 🗓️ Per me): il segnapunti per le partite a carte collezionabili in casa, da 2 a 4 giocatori.
   - Tre modi: Classica (20 punti vita), Commander (40 punti vita, danno dai comandanti, sconfitta a 21 dallo stesso comandante),
     Personalizzata (vita di partenza, limite di veleno e di danno da comandante scelti in casa).
   - Il telefono sta sul tavolo: ogni giocatore ha il suo riquadro girato verso di sé; un tocco a destra +1, a sinistra −1.
   - Serata: chi ha vinto quante partite; storico delle ultime partite. Regole: il turno, le parole chiave, i numeri dei formati,
     e le «regole di casa», che si scrivono e si cambiano qui.
   La grafica richiama il gioco (cinque elementi, cornici da carta) ma è tutta nostra: niente simboli, marchi, immagini o testi ufficiali.
   Dati propri (cifrati, sincronizzati): regole di casa, numeri del modo personalizzato, nomi dei giocatori, storico.
   La partita in corso resta solo sul telefono (localStorage), così un tocco non fa partire una sincronizzazione. */
(function () {
  const ID = "carte", esc = t => FM.esc(t == null ? "" : String(t));
  const MEM = "fm-carte-partita-" + (typeof FM.io === "function" ? FM.io() : "");
  /* i cinque elementi: colori e disegni nostri (sole, onda, ombra, fiamma, foglia) */
  const EL = {
    sole: { n: "Sole", a: "#e3bf55", b: "#8a6412", d: `<polygon points="50,6 58,34 84,16 66,42 94,50 66,58 84,84 58,66 50,94 42,66 16,84 34,58 6,50 34,42 16,16 42,34"/><circle cx="50" cy="50" r="13" fill="none" stroke="currentColor" stroke-width="4"/>` },
    onda: { n: "Onda", a: "#3d8fe0", b: "#123a7a", d: `<g fill="none" stroke="currentColor" stroke-width="9" stroke-linecap="round"><path d="M8 30c10-12 20-12 30 0s20 12 30 0 16-9 24-3"/><path d="M8 52c10-12 20-12 30 0s20 12 30 0 16-9 24-3"/><path d="M8 74c10-12 20-12 30 0s20 12 30 0 16-9 24-3"/></g>` },
    ombra: { n: "Ombra", a: "#6f5a96", b: "#1e1830", d: `<path d="M62 8a42 42 0 1 0 30 62A34 34 0 0 1 62 8z"/><circle cx="74" cy="30" r="4"/><circle cx="86" cy="46" r="2.6"/>` },
    fiamma: { n: "Fiamma", a: "#e0553a", b: "#7a130d", d: `<path d="M52 6c6 18-14 26-14 46 0 6 3 10 7 12-2-10 4-16 9-22 2 12 14 16 14 30 0 12-9 22-20 22S26 84 26 70c0-26 24-34 26-64z"/>` },
    foglia: { n: "Foglia", a: "#3aa35c", b: "#0f4d2a", d: `<path d="M14 86C10 44 40 12 88 12c2 44-22 76-62 76l-4-2c10-22 24-38 44-52-24 10-40 26-52 52z"/>` }
  };
  const ELK = Object.keys(EL), emblema = k => `<svg class="cg-em" viewBox="0 0 100 100" aria-hidden="true" fill="currentColor">${(EL[k] || EL.sole).d}</svg>`;
  const MODI = { classica: { n: "Classica", vita: 20, veleno: 10, cmd: 0, r: "20 punti vita" }, commander: { n: "Commander", vita: 40, veleno: 10, cmd: 21, r: "40 punti vita · danno dai comandanti" } };

  /* ---------- le regole, con parole nostre ---------- */
  const TURNO = [["Stappa", "Raddrizzi tutte le tue carte girate. In questo momento nessuno può giocare niente."], ["Mantenimento", "Scattano le abilità «all'inizio del mantenimento». Si possono giocare istantanei."], ["Pesca", "Peschi una carta. Chi comincia una partita a due salta la prima pescata."],
    ["Prima fase principale", "Giochi una terra (una per turno) e lanci creature, stregonerie e il resto."], ["Combattimento", "Dichiari chi attacca; il difensore dichiara chi blocca; si assegnano i danni. Le creature appena arrivate non attaccano, se non hanno rapidità."],
    ["Seconda fase principale", "Come la prima: quello che non hai giocato prima del combattimento lo giochi adesso."], ["Fine turno", "Scattano le abilità «alla fine del turno», scarti fino a sette carte in mano e i danni sulle creature spariscono."]];
  const PAROLE = [["Volare", "la bloccano solo creature con volare o raggiungere"], ["Raggiungere", "può bloccare le creature con volare"], ["Travolgere", "il danno in più rispetto a quello che serve per i bloccanti passa al giocatore"], ["Tocco letale", "basta un danno per distruggere la creatura colpita"],
    ["Legame vitale", "il danno che infligge ti fa guadagnare altrettanti punti vita"], ["Attacco improvviso", "infligge il danno da combattimento prima delle altre"], ["Doppio attacco", "infligge il danno due volte: con le prime e con le altre"], ["Rapidità", "può attaccare e girarsi nel turno in cui arriva"],
    ["Cautela", "attacca senza girarsi"], ["Minacciare", "servono almeno due creature per bloccarla"], ["Difensore", "non può attaccare"], ["Indistruttibile", "danni ed effetti «distruggi» non la distruggono"], ["Lampo", "puoi lanciarla quando potresti lanciare un istantaneo"], ["Anti-malocchio", "gli avversari non possono bersagliarla"], ["Egida", "chi la bersaglia deve pagare un costo in più, o la magia è neutralizzata"]];
  const FORMATI = [["Classica", "20 punti vita · mazzo da almeno 60 carte · al massimo 4 copie della stessa carta (terre base a parte)"], ["Commander", "40 punti vita · 100 carte tutte diverse, comandante compreso · pensato per 4 giocatori"], ["Danno da comandante", "21 danni da combattimento dallo stesso comandante e hai perso, qualunque sia la tua vita"], ["Tassa del comandante", "ogni volta che lo rilanci dalla zona di comando costa 2 mana in più"],
    ["Veleno", "con 10 segnalini veleno hai perso"], ["Mano iniziale", "7 carte; a ogni mulligan ne ripeschi 7 e ne metti una in fondo al mazzo per ogni mulligan fatto"], ["Mazzo finito", "perdi quando devi pescare e non puoi"]];

  /* ---------- dati ---------- */
  const num = (v, min, max, base) => { const n = parseInt(v, 10); return isNaN(n) ? base : Math.max(min, Math.min(max, n)); };
  function dati() { const d = FM.datiModulo(ID) || {}, p = d.pers && typeof d.pers === "object" ? d.pers : {};
    return { regole: (Array.isArray(d.regole) ? d.regole : []).filter(x => typeof x === "string" && x.trim()).map(x => x.slice(0, 140)).slice(0, 30),
      pers: { vita: num(p.vita, 1, 999, 30), veleno: num(p.veleno, 0, 99, 10), cmd: num(p.cmd, 0, 99, 0) },
      giocatori: (Array.isArray(d.giocatori) ? d.giocatori : []).filter(x => x && typeof x.n === "string").map(x => ({ n: x.n.slice(0, 14), c: ELK.includes(x.c) ? x.c : "sole" })).slice(0, 4),
      storico: (Array.isArray(d.storico) ? d.storico : []).filter(x => x && typeof x.v === "string" && Array.isArray(x.g)).slice(0, 40) }; }
  const salva = o => FM.salvaModulo(ID, Object.assign({}, dati(), o));
  const leggiPartita = () => { try { const p = JSON.parse(localStorage.getItem(MEM) || "null"); return p && Array.isArray(p.g) && p.g.length >= 2 && p.g.length <= 4 ? p : null; } catch (e) { return null; } };
  const scriviPartita = p => { try { if (p) localStorage.setItem(MEM, JSON.stringify(p)); else localStorage.removeItem(MEM); } catch (e) {} };
  const oggiK = t => { const d = new Date(t); return d.getFullYear() + "-" + (d.getMonth() + 1) + "-" + d.getDate(); };
  const serata = () => { const k = oggiK(Date.now()), v = {}; dati().storico.filter(x => oggiK(x.t) === k).forEach(x => { x.g.forEach(n => { v[n] = v[n] || 0; }); v[x.v] = (v[x.v] || 0) + 1; }); return Object.entries(v).sort((a, b) => b[1] - a[1]); };
  const mioNome = () => { try { return String(FM.nome(FM.io()) || "Io").slice(0, 14); } catch (e) { return "Io"; } };

  /* ---------- la partita (stato sul telefono) ---------- */
  let P = leggiPartita(), radice = null, tavolo = null, pop = null, foglio = "", tiro = null, sveglia = null, delta = {}, tDelta = {};
  function nuovaPartita(modo, gioc, pers) { const m = modo === "pers" ? { n: "Personalizzata", vita: pers.vita, veleno: pers.veleno, cmd: pers.cmd } : MODI[modo];
    P = { modo, nome: m.n, vita0: m.vita, veleno: m.veleno, cmd: m.cmd, g: gioc.map(x => ({ n: x.n, c: x.c, v: m.vita, ve: 0, cd: gioc.map(() => 0), ko: "" })), turno: 1, di: Math.floor(Math.random() * gioc.length), t0: Date.now(), log: [], vinta: false };
    P.primo = P.di; scriviPartita(P); }
  function giudica(i) { const g = P.g[i]; g.ko = g.v <= 0 ? "vita" : P.veleno && g.ve >= P.veleno ? "veleno" : P.cmd && g.cd.some(x => x >= P.cmd) ? "comandante" : ""; }
  function applica(i, k, d, j, daLog) { const g = P.g[i]; if (!g) return;
    if (k === "v") g.v = Math.max(-99, Math.min(999, g.v + d)); else if (k === "ve") { const n = Math.max(0, Math.min(99, g.ve + d)); d = n - g.ve; g.ve = n; }
    else if (k === "cd") { const n = Math.max(0, Math.min(99, g.cd[j] + d)); d = n - g.cd[j]; g.cd[j] = n; g.v = Math.max(-99, g.v - d); } /* il danno da comandante è anche danno: toglie vita */
    if (!d) return; giudica(i); if (!daLog) { P.log.push([i, k, d, j == null ? -1 : j]); if (P.log.length > 200) P.log.shift(); }
    if (k !== "ve") { const dv = k === "cd" ? -d : d; delta[i] = (delta[i] || 0) + dv; clearTimeout(tDelta[i]); tDelta[i] = setTimeout(() => { delete delta[i]; disTavolo(); }, 1600); }
    scriviPartita(P); }
  const annulla = () => { const u = P.log.pop(); if (!u) return; applica(u[0], u[1], -u[2], u[3] < 0 ? null : u[3], true); };
  const vivi = () => P.g.map((g, i) => i).filter(i => !P.g[i].ko);
  function prossimo() { const n = P.g.length; let k = P.di; for (let s = 0; s < n; s++) { k = (k + 1) % n; if (k === P.primo) P.turno++; if (!P.g[k].ko) break; } P.di = k; scriviPartita(P); }
  function chiudiPartita(vincitore) { if (vincitore != null) { const d = dati(); d.storico.unshift({ t: Date.now(), m: P.nome, g: P.g.map(x => x.n), v: P.g[vincitore].n, turni: P.turno, min: Math.max(1, Math.round((Date.now() - P.t0) / 60000)) }); salva({ storico: d.storico.slice(0, 40) }); }
    P = null; scriviPartita(null); chiudiTavolo(); }

  /* ---------- il tavolo: a tutto schermo, un riquadro per giocatore girato verso di lui ---------- */
  function stile() { if (document.getElementById("cgStile")) return; const st = document.createElement("style"); st.id = "cgStile"; st.textContent = `
.cg{position:fixed;inset:0;z-index:2147481000;background:#0b0d12;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr auto 1fr;gap:4px;padding:max(4px,env(safe-area-inset-top)) max(4px,env(safe-area-inset-right)) max(4px,env(safe-area-inset-bottom)) max(4px,env(safe-area-inset-left));font-family:-apple-system,system-ui,sans-serif;color:#fff;-webkit-user-select:none;user-select:none;touch-action:manipulation}
.cg *{box-sizing:border-box}.cg button{font:inherit;color:inherit;touch-action:manipulation;-webkit-tap-highlight-color:transparent}
.cg-p{position:relative;overflow:hidden;border-radius:18px;display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:0;min-width:0;background:radial-gradient(120% 90% at 30% 15%,var(--a),var(--b) 75%);box-shadow:inset 0 0 0 2px rgba(255,255,255,.14),inset 0 0 34px rgba(0,0,0,.38)}
.cg-p.su{transform:rotate(180deg)}.cg-p.largo{grid-column:1/3}
.cg-p::before{content:"";position:absolute;inset:7px;border-radius:12px;border:1.5px solid rgba(255,255,255,.34);box-shadow:inset 0 0 0 3px rgba(0,0,0,.16);pointer-events:none}
.cg-p::after{content:"";position:absolute;inset:0;pointer-events:none;background:radial-gradient(circle at 12px 12px,rgba(255,255,255,.7) 0 2.4px,transparent 3px),radial-gradient(circle at calc(100% - 12px) 12px,rgba(255,255,255,.7) 0 2.4px,transparent 3px),radial-gradient(circle at 12px calc(100% - 12px),rgba(255,255,255,.7) 0 2.4px,transparent 3px),radial-gradient(circle at calc(100% - 12px) calc(100% - 12px),rgba(255,255,255,.7) 0 2.4px,transparent 3px)}
.cg-em{position:absolute;left:50%;top:50%;width:min(74%,74vmin);height:min(74%,74vmin);transform:translate(-50%,-50%);opacity:.13;color:#fff;pointer-events:none}
.cg-p.tocca .cg-em{animation:cgRespiro 3.2s ease-in-out infinite}@keyframes cgRespiro{50%{opacity:.24;transform:translate(-50%,-50%) scale(1.05)}}
.cg-p.tocca{box-shadow:inset 0 0 0 3px #ffe08a,inset 0 0 34px rgba(0,0,0,.3),0 0 0 2px #ffe08a}
.cg .cg-meno,.cg .cg-piu{position:absolute;top:0;bottom:0;width:50%;border:0;background:none;font-size:clamp(34px,9vmin,52px);font-weight:300;line-height:1;opacity:.6;display:flex;align-items:center;padding:0 14px;z-index:1}.cg .cg-meno{left:0;justify-content:flex-start}.cg .cg-piu{right:0;justify-content:flex-end}
.cg .cg-meno:active,.cg .cg-piu:active{background:rgba(255,255,255,.1);opacity:1}
.cg-n{position:relative;z-index:2;pointer-events:none;font-size:13px;font-weight:800;letter-spacing:1.2px;text-transform:uppercase;opacity:.92;max-width:70%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.cg-v{position:relative;z-index:2;pointer-events:none;font:700 clamp(58px,21vmin,150px)/1 Georgia,"Palatino Linotype","Times New Roman",serif;text-shadow:0 3px 0 rgba(0,0,0,.35),0 0 26px rgba(255,255,255,.28);font-variant-numeric:lining-nums}
.cg-p.piu .cg-v{animation:cgSu .35s}.cg-p.meno .cg-v{animation:cgGiu .35s}@keyframes cgSu{40%{transform:scale(1.14);color:#b9ffcb}}@keyframes cgGiu{30%{transform:translateX(-5px);color:#ffc2bb}60%{transform:translateX(5px)}}
.cg-d{position:absolute;z-index:2;top:14%;right:16%;pointer-events:none;font-weight:800;font-size:20px;background:rgba(0,0,0,.42);border-radius:10px;padding:2px 9px}
.cg .cg-c{position:relative;z-index:2;margin-top:8px;min-height:38px;border:1px solid rgba(255,255,255,.34);background:rgba(0,0,0,.32);border-radius:999px;padding:6px 13px;font-weight:700;font-size:13.5px;display:flex;gap:9px;align-items:center;white-space:nowrap}.cg-c b.al{color:#ffe08a}
.cg-ko{position:absolute;inset:0;z-index:3;background:rgba(8,9,13,.78);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;text-align:center}.cg-ko b{font:700 24px/1.1 Georgia,serif;letter-spacing:1px}.cg-ko small{opacity:.8;font-size:12.5px}.cg-ko button{margin-top:4px;border:1px solid rgba(255,255,255,.4);background:none;border-radius:999px;padding:7px 14px;font-size:13px;font-weight:700}
.cg-pop{position:absolute;inset:8px;z-index:4;background:rgba(10,12,18,.95);border-radius:13px;padding:10px 12px;display:flex;flex-direction:column;justify-content:center;gap:5px;overflow:auto}
.cg-pop .r{display:grid;grid-template-columns:1fr 1fr 1fr;align-items:center;gap:2px 6px;font-size:12px;font-weight:700}.cg-pop .r span{grid-column:1/4;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;opacity:.85;text-align:center}.cg-pop .r b{text-align:center;font:700 22px/1 Georgia,serif}
.cg .cg-pop button{min-height:38px;border:0;border-radius:10px;background:rgba(255,255,255,.16);font-size:22px;font-weight:700;line-height:1}.cg .cg-pop .x{font-size:14px;margin-top:4px;background:linear-gradient(180deg,#e3bf55,#b08a22);color:#231a02}
.cg-b{grid-column:1/3;display:flex;align-items:center;justify-content:space-between;gap:6px;padding:2px 4px}
.cg-b button{min-width:48px;min-height:48px;border:0;border-radius:14px;background:#1b1f29;font-size:22px;display:flex;align-items:center;justify-content:center}
.cg-b .cg-t{flex:1;font-size:14px;font-weight:800;gap:8px;background:linear-gradient(180deg,#2a3142,#1b1f29);box-shadow:inset 0 0 0 1.5px rgba(255,224,138,.55);padding:0 10px;overflow:hidden;white-space:nowrap}.cg-t small{font-weight:600;opacity:.75;overflow:hidden;text-overflow:ellipsis}
.cg-f{position:absolute;inset:0;z-index:6;background:rgba(6,7,10,.86);display:flex;align-items:center;justify-content:center;padding:20px}
.cg-f .in{width:min(360px,100%);background:#161a23;border-radius:18px;padding:16px;display:flex;flex-direction:column;gap:8px;box-shadow:inset 0 0 0 1.5px rgba(255,224,138,.4);max-height:100%;overflow:auto}
.cg-f h3{margin:0 0 2px;font:700 20px/1.2 Georgia,serif;text-align:center}.cg-f p{margin:0;text-align:center;font-size:14px;opacity:.85}
.cg-f button{min-height:46px;border:0;border-radius:12px;background:#262c3a;font-size:16px;font-weight:700}.cg-f button.pr{background:linear-gradient(180deg,#e3bf55,#b08a22);color:#231a02}.cg-f .due{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.cg-tiro{font:700 88px/1 Georgia,serif;text-align:center;margin:6px 0;animation:cgTiro .6s cubic-bezier(.2,1.6,.4,1)}@keyframes cgTiro{from{transform:rotate(-200deg) scale(.2);opacity:0}}
@media (prefers-reduced-motion:reduce){.cg-p.tocca .cg-em,.cg-p.piu .cg-v,.cg-p.meno .cg-v,.cg-tiro{animation:none}}
.fm .cr .cr-modi{display:grid;grid-template-columns:repeat(3,1fr);gap:6px}.fm .cr .cr-modi button,.fm .cr .cr-num button{padding:10px 4px;background:var(--fm-line);color:var(--fm-ink);font-size:14px;line-height:1.2}.fm .cr .cr-modi button small{display:block;font-weight:500;font-size:11.5px;opacity:.75}
.fm .cr .cr-modi button[aria-pressed=true],.fm .cr .cr-num button[aria-pressed=true]{background:var(--a);color:#fff}.fm .cr .cr-num{display:grid;grid-template-columns:repeat(3,1fr);gap:6px}
.fm .cr .cr-g{display:grid;grid-template-columns:1fr auto;gap:8px;align-items:center;margin-top:8px}.fm .cr .cr-g input{margin:0}.fm .cr .cr-col{display:flex;gap:5px}
.fm .cr .cr-col button{width:34px;height:34px;min-height:0;padding:0;border-radius:50%;background:radial-gradient(circle at 35% 30%,var(--a1),var(--b1));border:2px solid transparent}.fm .cr .cr-col button[aria-pressed=true]{border-color:var(--fm-ink);box-shadow:0 0 0 2px var(--fm-bg) inset}
.fm .cr .cr-pers{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:8px;align-items:end}.fm .cr .cr-pers label{font-size:12px;color:var(--fm-mut)}.fm .cr .cr-pers input{margin:2px 0 0;text-align:center}
.fm .cr .cr-ser{display:flex;justify-content:center;gap:18px;flex-wrap:wrap;margin:4px 0}.fm .cr .cr-ser div{text-align:center}.fm .cr .cr-ser b{display:block;font:700 38px/1 Georgia,serif}.fm .cr .cr-ser small{color:var(--fm-mut);font-size:13px}
.fm .cr .cr-r{display:grid;grid-template-columns:auto 1fr;gap:4px 10px;padding:7px 0;border-top:1px solid var(--fm-line);font-size:14.5px}.fm .cr .cr-r:first-of-type{border-top:0}.fm .cr .cr-r b{white-space:nowrap}.fm .cr .cr-r span{color:var(--fm-mut)}
.fm .cr .cr-r.uno{grid-template-columns:1fr auto;align-items:center}.fm .cr .cr-r.uno span{color:var(--fm-ink)}.fm .cr details{border-top:1px solid var(--fm-line);padding:8px 0}.fm .cr details:first-of-type{border-top:0}.fm .cr summary{font-weight:700;cursor:pointer}.fm .cr details p{margin:6px 0 0;color:var(--fm-mut);font-size:14.5px}`; document.head.appendChild(st); }
  const PERCHE = { vita: "punti vita finiti", veleno: "troppo veleno", comandante: "danno da comandante" };
  function pannello(i, su, largo) { const g = P.g[i], e = EL[g.c] || EL.sole, d = delta[i], altri = P.g.map((x, j) => j).filter(j => j !== i), peggio = P.cmd ? Math.max(0, ...altri.map(j => g.cd[j])) : 0;
    const chip = `<button type="button" class="cg-c" data-cg="pop" data-i="${i}" aria-label="Segnalini di ${esc(g.n)}">☠ <b class="${P.veleno && g.ve >= P.veleno - 3 && g.ve ? "al" : ""}">${g.ve}</b>${P.cmd ? `<span>⚔ ${altri.map(j => `<b class="${g.cd[j] >= P.cmd - 5 && g.cd[j] ? "al" : ""}">${g.cd[j]}</b>`).join(" · ")}</span>` : ""}<span>±5</span></button>`;
    const popH = pop === i ? `<div class="cg-pop"><div class="r"><span>Punti vita ±5</span><button type="button" data-cg="v" data-i="${i}" data-d="-5" aria-label="Meno cinque">−</button><b>${g.v}</b><button type="button" data-cg="v" data-i="${i}" data-d="5" aria-label="Più cinque">+</button></div>
      <div class="r"><span>☠ Veleno${P.veleno ? " (su " + P.veleno + ")" : ""}</span><button type="button" data-cg="ve" data-i="${i}" data-d="-1" aria-label="Meno veleno">−</button><b>${g.ve}</b><button type="button" data-cg="ve" data-i="${i}" data-d="1" aria-label="Più veleno">+</button></div>
      ${P.cmd ? altri.map(j => `<div class="r"><span>⚔ da ${esc(P.g[j].n)}</span><button type="button" data-cg="cd" data-i="${i}" data-j="${j}" data-d="-1" aria-label="Meno danno da ${esc(P.g[j].n)}">−</button><b>${g.cd[j]}</b><button type="button" data-cg="cd" data-i="${i}" data-j="${j}" data-d="1" aria-label="Più danno da ${esc(P.g[j].n)}">+</button></div>`).join("") : ""}
      <button type="button" class="x" data-cg="chiudipop">Fatto</button></div>` : "";
    return `<div class="cg-p${su ? " su" : ""}${largo ? " largo" : ""}${P.di === i && !g.ko ? " tocca" : ""}${d > 0 ? " piu" : d < 0 ? " meno" : ""}" data-p="${i}" style="--a:${e.a};--b:${e.b}">${emblema(g.c)}
      <button type="button" class="cg-meno" data-cg="v" data-i="${i}" data-d="-1" aria-label="${esc(g.n)}: meno uno">−</button><button type="button" class="cg-piu" data-cg="v" data-i="${i}" data-d="1" aria-label="${esc(g.n)}: più uno">+</button>
      <div class="cg-n">${esc(g.n)}</div><div class="cg-v" aria-live="polite">${g.v}</div>${d ? `<div class="cg-d">${d > 0 ? "+" + d : d}</div>` : ""}${chip}
      ${g.ko ? `<div class="cg-ko"><b>Sconfitto</b><small>${esc(g.n)} · ${PERCHE[g.ko]}</small><button type="button" data-cg="annulla">↶ Non era così</button></div>` : ""}${popH}</div>`; }
  function disTavolo() { if (!tavolo || !P) return; const n = P.g.length, v = vivi(), vinc = v.length === 1 && n > 1 ? v[0] : -1, di = P.g[P.di];
    const sopra = n === 2 ? [1] : n === 3 ? [1, 2] : [1, 2], sotto = n === 2 ? [0] : n === 3 ? [0] : [0, 3];
    const foglioH = foglio === "menu" ? `<div class="cg-f" data-cg="chiudifoglio"><div class="in"><h3>${esc(P.nome)}</h3><p>Turno ${P.turno} · ${Math.max(1, Math.round((Date.now() - P.t0) / 60000))} min · ${P.vita0} punti vita${P.cmd ? " · comandante " + P.cmd : ""}</p>
        <button type="button" data-cg="riparti">↺ Ricomincia con gli stessi giocatori</button><button type="button" data-cg="esci">‹ Torna all'app (la partita resta)</button><button type="button" data-cg="butta">Chiudi la partita senza salvarla</button><button type="button" class="pr" data-cg="chiudifoglio">Continua a giocare</button></div></div>`
      : foglio === "dado" ? `<div class="cg-f" data-cg="chiudifoglio"><div class="in"><h3>Dado e moneta</h3>${tiro ? `<div class="cg-tiro" data-k="${tiro.k}">${esc(tiro.v)}</div><p>${esc(tiro.t)}</p>` : `<p>Tira per decidere, o per vedere chi comincia.</p>`}
        <div class="due"><button type="button" data-cg="tira" data-k="d20">🎲 d20</button><button type="button" data-cg="tira" data-k="d6">🎲 d6</button><button type="button" data-cg="tira" data-k="moneta">🪙 Moneta</button><button type="button" data-cg="tira" data-k="chi">👉 Chi comincia</button></div><button type="button" class="pr" data-cg="chiudifoglio">Fatto</button></div></div>`
      : vinc >= 0 && !P.vinta ? `<div class="cg-f"><div class="in"><h3>🏆 Vince ${esc(P.g[vinc].n)}</h3><p>${esc(P.nome)} · ${P.turno} turni · ${Math.max(1, Math.round((Date.now() - P.t0) / 60000))} minuti</p><button type="button" class="pr" data-cg="vince" data-i="${vinc}">Segna nella serata</button><button type="button" data-cg="continua">Non è finita: continua</button><button type="button" data-cg="annulla">↶ Annulla l'ultimo tocco</button></div></div>` : "";
    tavolo.innerHTML = sopra.map((i, k) => pannello(i, true, n === 2)).join("") +
      `<div class="cg-b"><button type="button" data-cg="dado" aria-label="Dado e moneta">🎲</button><button type="button" data-cg="annulla" aria-label="Annulla l'ultimo tocco"${P.log.length ? "" : ' disabled style="opacity:.35"'}>↶</button><button type="button" class="cg-t" data-cg="turno" aria-label="Passa il turno">⏱ Turno ${P.turno}<small>tocca a ${esc(di.n)} · passa ›</small></button><button type="button" data-cg="menu" aria-label="Menu della partita">☰</button></div>` +
      sotto.map(i => pannello(i, false, n === 2 || n === 3)).join("") + foglioH; }
  function apriTavolo() { if (!P) return; stile(); chiudiTavolo(true); tavolo = document.createElement("div"); tavolo.className = "cg"; tavolo.setAttribute("role", "application"); tavolo.setAttribute("aria-label", "Segnapunti"); document.body.appendChild(tavolo);
    tavolo.addEventListener("click", e => { const b = e.target.closest("[data-cg]"); if (!b || !P) return; const a = b.dataset.cg, i = +b.dataset.i;
      if (a === "chiudifoglio") { if (e.target !== b && !e.target.closest("button")) return; foglio = ""; tiro = null; disTavolo(); return; }
      if (a === "v" || a === "ve" || a === "cd") { applica(i, a, +b.dataset.d, a === "cd" ? +b.dataset.j : null); disTavolo(); return; }
      if (a === "pop") { pop = pop === i ? null : i; disTavolo(); return; } if (a === "chiudipop") { pop = null; disTavolo(); return; }
      if (a === "annulla") { annulla(); P.vinta = false; disTavolo(); return; } if (a === "turno") { prossimo(); disTavolo(); return; }
      if (a === "dado" || a === "menu") { foglio = a; tiro = null; disTavolo(); return; }
      if (a === "tira") { const k = b.dataset.k, r = n => 1 + Math.floor(Math.random() * n); tiro = k === "d20" ? { k, v: r(20), t: "dado da venti" } : k === "d6" ? { k, v: r(6), t: "dado da sei" } : k === "moneta" ? { k, v: Math.random() < .5 ? "Testa" : "Croce", t: "moneta" } : (() => { const v = vivi(), c = v[Math.floor(Math.random() * v.length)]; P.di = P.primo = c; scriviPartita(P); return { k, v: "👉", t: "Comincia " + P.g[c].n }; })(); disTavolo(); return; }
      if (a === "continua") { P.vinta = true; scriviPartita(P); disTavolo(); return; } if (a === "vince") { chiudiPartita(i); return; }
      if (a === "riparti") { const g = P.g.map(x => ({ n: x.n, c: x.c })), m = P.modo, pe = { vita: P.vita0, veleno: P.veleno, cmd: P.cmd }; nuovaPartita(m, g, pe); foglio = ""; pop = null; delta = {}; disTavolo(); return; }
      if (a === "esci") { foglio = ""; chiudiTavolo(); return; } if (a === "butta") { foglio = ""; chiudiPartita(null); return; } });
    try { if (navigator.wakeLock && navigator.wakeLock.request) navigator.wakeLock.request("screen").then(s => { sveglia = s; }).catch(() => {}); } catch (e) {} /* lo schermo resta acceso mentre si gioca, dove si può */
    disTavolo(); }
  function chiudiTavolo(zitto) { try { if (sveglia) sveglia.release(); } catch (e) {} sveglia = null; pop = null; if (tavolo) { tavolo.remove(); tavolo = null; } if (!zitto) { if (radice && radice.isConnected && radice._disegna) radice._disegna(); try { if (typeof window.FM_DIS_RINFRESCA === "function") window.FM_DIS_RINFRESCA(); } catch (e) {} } }

  /* ---------- la pagina dell'ampliamento: nuova partita, serata, regole ---------- */
  let scelta = null, cambio = -1;
  function pagina(el) { stile(); radice = el; const d0 = dati();
    if (!scelta) scelta = { modo: "classica", n: Math.max(2, Math.min(4, d0.giocatori.length || 2)), g: [0, 1, 2, 3].map(i => d0.giocatori[i] || { n: i ? "Giocatore " + (i + 1) : mioNome(), c: ELK[[3, 1, 4, 2][i]] }), pers: d0.pers };
    const leggi = () => { el.querySelectorAll("[data-gn]").forEach(x => { scelta.g[+x.dataset.gn].n = x.value.trim().slice(0, 14) || "Giocatore " + (+x.dataset.gn + 1); }); ["vita", "veleno", "cmd"].forEach(k => { const x = el.querySelector(`[data-pe="${k}"]`); if (x) scelta.pers[k] = k === "vita" ? num(x.value, 1, 999, 30) : num(x.value, 0, 99, k === "veleno" ? 10 : 0); }); };
    const disegna = () => { const d = dati(), ser = serata(), at = document.activeElement, fuoco = at && el.contains(at) && at.dataset ? (at.dataset.gn != null ? `[data-gn="${at.dataset.gn}"]` : at.dataset.pe ? `[data-pe="${at.dataset.pe}"]` : at.id === "crNuova" ? "#crNuova" : "") : "", cur = fuoco && at.selectionStart != null ? at.selectionStart : null;
      el.innerHTML = `<div class="cr">${P ? `<div class="card" style="border-left:4px solid var(--a)"><h3>⚔️ Partita in corso</h3><p>${esc(P.nome)} · turno ${P.turno} · ${P.g.map(g => esc(g.n) + " " + g.v).join(" · ")}</p><button type="button" class="w" data-a="riprendi">Riprendi la partita</button></div>` : ""}
        <div class="card" data-s="gioca"><h3>🃏 Nuova partita</h3><div class="cr-modi">${[["classica", "Classica", "20 punti vita"], ["commander", "Commander", "40 · comandanti"], ["pers", "Di casa", "numeri vostri"]].map(([k, a, b]) => `<button type="button" data-modo="${k}" aria-pressed="${scelta.modo === k}">${a}<small>${b}</small></button>`).join("")}</div>
          ${scelta.modo === "pers" ? `<div class="cr-pers"><div><label for="crV">Punti vita</label><input id="crV" data-pe="vita" inputmode="numeric" maxlength="3" value="${scelta.pers.vita}"></div><div><label for="crVe">Veleno (0=no)</label><input id="crVe" data-pe="veleno" inputmode="numeric" maxlength="2" value="${scelta.pers.veleno}"></div><div><label for="crC">Comand. (0=no)</label><input id="crC" data-pe="cmd" inputmode="numeric" maxlength="2" value="${scelta.pers.cmd}"></div></div>` : ""}
          <p class="q">Quanti giocatori</p><div class="cr-num">${[2, 3, 4].map(n => `<button type="button" data-n="${n}" aria-pressed="${scelta.n === n}">${n}</button>`).join("")}</div>
          ${scelta.g.slice(0, scelta.n).map((g, i) => `<div class="cr-g"><input data-gn="${i}" maxlength="14" value="${esc(g.n)}" aria-label="Nome del giocatore ${i + 1}"><div class="cr-col" role="group" aria-label="Elemento del giocatore ${i + 1}">${ELK.map(k => `<button type="button" data-ge="${i}:${k}" aria-pressed="${g.c === k}" aria-label="${EL[k].n}" style="--a1:${EL[k].a};--b1:${EL[k].b}"></button>`).join("")}</div></div>`).join("")}
          <button type="button" class="w" data-a="inizia">Inizia: telefono al centro del tavolo</button><p class="mut" style="font-size:12.5px;margin:6px 0 0">Ognuno ha il suo riquadro girato verso di sé: tocca a destra per +1, a sinistra per −1.</p></div>
        <div class="card" data-s="serata"><h3>🏆 La serata</h3>${ser.length ? `<div class="cr-ser">${ser.map(([n, v]) => `<div><b>${v}</b><small>${esc(n)}</small></div>`).join("")}</div>` : `<p class="mut">Stasera ancora nessuna partita segnata.</p>`}
          ${d.storico.length ? `<details><summary>Le ultime partite (${d.storico.length})</summary>${d.storico.slice(0, 12).map(x => `<p>${new Date(x.t).getDate()}/${new Date(x.t).getMonth() + 1} · ${esc(x.m || "")} · 🏆 <b>${esc(x.v)}</b> su ${x.g.map(esc).join(", ")} · ${x.turni | 0} turni, ${x.min | 0} min</p>`).join("")}<button type="button" class="mini alt" data-a="svuota" style="margin-top:8px">Svuota lo storico</button></details>` : ""}</div>
        <div class="card" data-s="regole"><h3>📖 Le regole in breve</h3><details><summary>Il turno, passo per passo</summary>${TURNO.map(([a, b], i) => `<p><b>${i + 1}. ${a}.</b> ${b}</p>`).join("")}</details>
          <details><summary>Le parole chiave</summary>${PAROLE.map(([a, b]) => `<div class="cr-r"><b>${a}</b><span>${b}</span></div>`).join("")}</details>
          <details><summary>I numeri da ricordare</summary>${FORMATI.map(([a, b]) => `<div class="cr-r"><b>${a}</b><span>${b}</span></div>`).join("")}</details>
          <p class="mut" style="font-size:12px;margin:8px 0 0">Riassunto scritto per giocare in casa: per i casi difficili valgono le regole ufficiali del gioco.</p></div>
        <div class="card" data-s="casa"><h3>🏠 Regole di casa</h3>${d.regole.length ? d.regole.map((r, i) => cambio === i ? `<div class="cr-r uno"><input id="crCambia" maxlength="140" value="${esc(r)}" aria-label="Regola"><button type="button" class="mini" data-a="salvaregola" data-i="${i}">Salva</button></div>` : `<div class="cr-r uno"><span>${i + 1}. ${esc(r)}</span><span><button type="button" class="mini alt" data-a="cambia" data-i="${i}" aria-label="Cambia la regola ${i + 1}">✏️</button> <button type="button" class="mini alt" data-a="togli" data-i="${i}" aria-label="Togli la regola ${i + 1}">✕</button></span></div>`).join("") : `<p class="mut">Ancora nessuna: scrivete qui gli accordi di casa (primo mulligan gratis, chi perde comincia…).</p>`}
          <div class="cr-g"><input id="crNuova" maxlength="140" placeholder="Una regola nuova" aria-label="Una regola nuova"><button type="button" class="mini" data-a="aggiungi">Aggiungi</button></div></div></div>`;
      try { if (typeof window.FM_DIS_RINFRESCA === "function") setTimeout(window.FM_DIS_RINFRESCA, 0); } catch (e) {} /* i tasti in cima portano i numeri: si rifanno */
      if (fuoco) { const x = el.querySelector(fuoco); if (x) { try { x.focus({ preventScroll: true }); if (cur != null) x.setSelectionRange(cur, cur); } catch (e) {} } } };
    el._disegna = disegna;
    el.onclick = e => { const b = e.target.closest("[data-a],[data-modo],[data-n],[data-ge]"); if (!b) return; leggi();
      if (b.dataset.modo) { scelta.modo = b.dataset.modo; disegna(); return; } if (b.dataset.n) { scelta.n = +b.dataset.n; disegna(); return; }
      if (b.dataset.ge) { const [i, k] = b.dataset.ge.split(":"); scelta.g[+i].c = ELK.includes(k) ? k : "sole"; disegna(); return; }
      const a = b.dataset.a, d = dati(), i = +b.dataset.i;
      if (a === "inizia") { const g = scelta.g.slice(0, scelta.n).map(x => ({ n: x.n, c: x.c })); salva({ giocatori: scelta.g.map(x => ({ n: x.n, c: x.c })), pers: scelta.pers }); nuovaPartita(scelta.modo, g, scelta.pers); delta = {}; foglio = ""; apriTavolo(); disegna(); return; }
      if (a === "riprendi") { apriTavolo(); return; }
      if (a === "aggiungi") { const x = el.querySelector("#crNuova"), t = x ? x.value.trim().slice(0, 140) : ""; if (!t) return; d.regole.push(t); salva({ regole: d.regole }); disegna(); return; }
      if (a === "cambia") { cambio = i; disegna(); const x = el.querySelector("#crCambia"); if (x) x.focus(); return; }
      if (a === "salvaregola") { const x = el.querySelector("#crCambia"), t = x ? x.value.trim().slice(0, 140) : ""; if (t) d.regole[i] = t; else d.regole.splice(i, 1); cambio = -1; salva({ regole: d.regole }); disegna(); return; }
      if (a === "togli") { d.regole.splice(i, 1); cambio = -1; salva({ regole: d.regole }); disegna(); return; }
      if (a === "svuota") { if (confirm("Svuoto lo storico delle partite?")) { salva({ storico: [] }); disegna(); } } };
    disegna(); }

  FM.registra({ id: ID, nome: "Carte", icona: "🃏",
    riassunto() { if (P) return "partita in corso · turno " + P.turno; const s = serata(); return s.length ? "stasera: " + s.map(([n, v]) => n + " " + v).join(", ") : "segnapunti da 2 a 4"; },
    /* i tasti animati in cima alla pagina */
    tasti() { const d = dati(), s = serata(); return { lab: "Carte: tasti per giocare, per la serata, per le regole e per le regole di casa", titolo: P ? "partita in corso: turno " + P.turno : "a carte in casa, da 2 a 4",
      tes: [["⚔️", P ? "riprendi" : "gioca", P ? P.g.map(g => g.v).join(" · ") : "nuova partita", "gioca", "salta", P ? "●" : ""], ["🏆", "serata", s.length && s[0][1] ? s[0][0] + " " + s[0][1] : "ancora niente", "serata", "batte"], ["📖", "regole", "turno e parole", "regole", "dondola"], ["🏠", "di casa", d.regole.length ? d.regole.length + (d.regole.length === 1 ? " regola vostra" : " regole vostre") : "da scrivere", "casa", "gira", d.regole.length || ""]] }; },
    azione(a) { if (!radice || !radice.isConnected) return; if (a === "gioca" && P) { apriTavolo(); return; } const x = radice.querySelector(`[data-s="${a}"]`); if (x) { x.scrollIntoView({ behavior: "smooth", block: "start" }); if (a === "regole") { const de = x.querySelector("details"); if (de) de.open = true; } } },
    pagina,
    prova: { partita: () => P, serata, EL: ELK } });
})();
