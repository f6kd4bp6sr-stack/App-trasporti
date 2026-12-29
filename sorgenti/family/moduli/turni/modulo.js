/* Ampliamento «Calendario e turni» (sezione 🗓️ Per me): calendario del mese con turni di lavoro, riposi, ferie e impegni.
   Tre pagine da scorrere di lato: 🗓 Turni (calendario e giorno) · 💶 Mese (ore, maggiorazioni, paga, avvisi) · 📋 Contratto
   (Commercio, Ristorazione o Personalizzato, tempo pieno o part-time, normativa in breve, legenda, cambio di contratto da una data).
   I conti si fanno minuto per minuto: ore normali, supplementari (part-time), straordinario (per settimana o oltre il previsto del
   giorno), notte, domeniche e festivi; le maggiorazioni non si sommano: vale la più alta. Importi lordi e indicativi.
   I dati restano nel proprio file cifrato. Dopo qualche giorno di uso chiede se servono variazioni (richiesta a Regia). */
(function () {
  const ID = "turni", GIORNI_PRIMA_DOMANDA = 4;
  const TIPI = { lavoro: { n: "Lavoro", i: "💼" }, riposo: { n: "Riposo", i: "😴" }, ferie: { n: "Ferie", i: "🏖️" }, permesso: { n: "Permesso", i: "📝" }, malattia: { n: "Malattia", i: "🤒" } };
  const MODELLI = [{ n: "Mattina", da: "06:00", a: "14:00" }, { n: "Pomeriggio", da: "14:00", a: "22:00" }, { n: "Notte", da: "22:00", a: "06:00" }, { n: "Giornata", da: "09:00", a: "18:00", p: 60 },
    { n: "Spezzato", da: "11:00", a: "15:00", da2: "18:30", a2: "23:00" }];
  const MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"];
  const GG = ["lun", "mar", "mer", "gio", "ven", "sab", "dom"], GGL = ["domenica", "lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato"];
  const iso = FM.iso || (d => d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0"));
  const min = h => { const m = /^(\d{1,2}):(\d{2})$/.exec(String(h || "")); return m ? +m[1] * 60 + +m[2] : null; };
  const hh = m => { m = Math.round(m || 0); const h = Math.floor(m / 60), r = m % 60; return h + " h" + (r ? " " + String(r).padStart(2, "0") : ""); };
  const esc = x => FM.esc(x == null ? "" : String(x));
  const dataIt = k => { const d = new Date(k + "T12:00"); return d.getDate() + " " + MESI[d.getMonth()].slice(0, 3) + " " + d.getFullYear(); };
  const piu = (k, n) => { const d = new Date(k + "T12:00"); d.setDate(d.getDate() + n); return iso(d); };

  /* fasce di un turno di lavoro in minuti del giorno (la fine può andare oltre mezzanotte), con la pausa tolta a metà della prima */
  /* troppi impegni: si tolgono i più vecchi già passati, mai quelli di oggi o futuri */
  const pota = ev => { const MAX = 2000; if (ev.length <= MAX) return ev; const oggiK = iso(new Date()), via = new Set(ev.filter(e => String(e.d) < oggiK).sort((a, b) => String(a.d) < String(b.d) ? -1 : 1).slice(0, ev.length - MAX)); return ev.filter(e => !via.has(e)); };
  const fasce = t => { const out = []; if (!t || t.tipo !== "lavoro") return out;
    const add = (da, a) => { const s = min(da), e0 = min(a); if (s == null || e0 == null || e0 === s) return; /* inizio e fine uguali: è un errore di battitura, non un turno di 24 ore (c'è l'avviso) */ out.push([s, e0 < s ? e0 + 1440 : e0]); };
    add(t.da, t.a); if (t.da2 && t.a2) { add(t.da2, t.a2); const [f1, f2] = out; if (f1 && f2 && f2[0] < f1[0] && f1[0] >= 720 && f2[0] < 720 && f2[0] + 1440 - f1[1] < 480) { f2[0] += 1440; f2[1] += 1440; } } /* 18–23 e poi 00:30–03:00: la seconda fascia è dopo mezzanotte, non la mattina */
    if (out.length === 2) { out.sort((x, y) => x[0] - y[0]); if (out[1][0] < out[0][1]) { out[0][1] = Math.max(out[0][1], out[1][1]); out.pop(); } } /* fasce sovrapposte: una sola */
    const p = Math.max(0, +t.p || 0); if (p && out.length) { const [s, e] = out[0]; if (e - s > p) { const a = Math.round((s + e) / 2) - Math.floor(p / 2); out.splice(0, 1, [s, a], [a + p, e]); } else out.shift(); }
    return out.filter(x => x[1] > x[0]); };
  const durata = t => fasce(t).reduce((s, [a, b]) => s + b - a, 0);
  const uguali = t => !!t && t.tipo === "lavoro" && ((!!t.da && min(t.da) != null && min(t.da) === min(t.a)) || (!!t.da2 && min(t.da2) != null && min(t.da2) === min(t.a2)));
  /* ora legale (Italia, fuso Europe/Rome, deciso dal calendario e non dall'orologio del telefono): l'ultima domenica di marzo le 02:00–03:00
     non esistono (−1: la notte dura 23 ore), l'ultima di ottobre ci sono due volte (+1: 25 ore). Altrimenti 0 */
  const legale = k => { const d = new Date(k + "T12:00"), me = d.getMonth(); if ((me !== 2 && me !== 9) || d.getDay() !== 0 || d.getDate() + 7 <= new Date(d.getFullYear(), me + 1, 0).getDate()) return 0; return me === 2 ? -1 : 1; };
  /* minuti veri di un turno del giorno k: quelli dell'orologio, corretti se dentro cade il cambio dell'ora */
  const durataVera = (t, k) => fasce(t).reduce((s, [a, b]) => { let m = b - a; [0, 1].forEach(g => { const L = legale(piu(k, g)); if (L) m += L * Math.max(0, Math.min(b, g * 1440 + 180) - Math.max(a, g * 1440 + 120)); }); return s + m; }, 0);

  /* ---------- contratti: valori di partenza (modificabili) e normativa in breve ---------- */
  const CONTRATTI = {
    commercio: { n: "Commercio · supermercati", i: "🛒", ore: 40, base: "settimana", str1: 15, soglia: 48, str2: 20, strNotte: 50, strFest: 30, notte: 15, notteDa: "22:00", notteA: "06:00", fest: 30, dom: 30, supp: 35,
      norma: c => [`Orario normale ${c.pt ? c.ore + " ore a settimana (part-time)" : "40 ore a settimana"}.`,
        `Straordinario oltre le 40 ore: +${c.str1}% fino alla ${c.soglia}ª ora, +${c.str2}% oltre; di domenica o festivo +${c.strFest}%, di notte (${c.notteDa}–${c.notteA}) +${c.strNotte}%.`,
        `Lavoro normale di notte +${c.notte}%, nei festivi +${c.fest}%, di domenica +${c.dom}%.`,
        `Part-time: le ore oltre il contratto fino a 40 sono supplementari, +${c.supp}%.`,
        "Le maggiorazioni non si sommano: vale la più alta. Al massimo 250 ore di straordinario l'anno."] },
    ristorazione: { n: "Ristorazione · bar", i: "🍽️", ore: 40, base: "settimana", str1: 30, soglia: 0, str2: 30, strNotte: 60, strFest: 30, notte: 25, notteDa: "00:00", notteA: "06:00", fest: 20, dom: 0, supp: 30,
      norma: c => [`Orario normale ${c.pt ? c.ore + " ore a settimana (part-time)" : "40 ore a settimana, su 5 o 6 giorni"}.`,
        `Straordinario +${c.str1}% di giorno, +${c.strNotte}% di notte (${c.notteDa}–${c.notteA}); la maggiorazione di notte più alta assorbe quella normale.`,
        `Lavoro normale di notte +${c.notte}%, nelle festività +${c.fest}%${c.dom ? `, di domenica +${c.dom}%` : ""} (domenica e festivo non si sommano).`,
        c.dom ? "Al massimo 260 ore di straordinario l'anno." : "Domenica: qui non è maggiorata; se la tua busta paga la prevede, scrivila in «Percentuali». Al massimo 260 ore di straordinario l'anno.",
        `Part-time: supplementari +${c.supp}% (valore da controllare sulla busta paga).`,
        "Turno spezzato: due fasce nello stesso giorno; le ore in mezzo non contano."] },
    personalizzato: { n: "Personalizzato", i: "✏️", ore: 40, base: "giorno", str1: 0, soglia: 0, str2: 0, strNotte: 0, strFest: 0, notte: 0, notteDa: "22:00", notteA: "06:00", fest: 0, dom: 0, supp: 0,
      norma: c => [c.base === "giorno" ? "Straordinario: le ore oltre l'orario previsto del giorno." : `Straordinario: le ore oltre le ${c.ore} della settimana.`,
        "Maggiorazioni: quelle che scrivi tu nelle percentuali (0 = nessuna).",
        "Regole di legge sempre valide: 11 ore di riposo tra due turni, un giorno di riposo ogni 7, al massimo 48 ore medie a settimana, pausa oltre le 6 ore."] }
  };
  const CHIAVI = ["ore", "base", "str1", "soglia", "str2", "strNotte", "strFest", "notte", "notteDa", "notteA", "fest", "dom", "supp"];
  const nuovoContratto = (tipo, base) => { const T = CONTRATTI[tipo] || CONTRATTI.personalizzato, c = { tipo: CONTRATTI[tipo] ? tipo : "personalizzato", pt: false, patrono: "06-24" };
    CHIAVI.forEach(k => c[k] = T[k]); return Object.assign(c, base || {}); };
  const contrattoDel = (d, k) => { const L = d.contratti; if (!L.length) return null; let c = L[0]; for (const x of L) if (x.dal <= k) c = x; return c; };
  /* senza contratto scelto: come prima (straordinario oltre il previsto del giorno, nessuna maggiorazione) */
  const regole = (d, k) => contrattoDel(d, k) || Object.assign(nuovoContratto("personalizzato"), { dal: "2000-01-01" });
  const pagaDi = (d, c) => typeof c.paga === "number" && c.paga > 0 ? c.paga : typeof d.imp.paga === "number" && d.imp.paga > 0 ? d.imp.paga : null;

  /* festività nazionali, Pasqua e Pasquetta, patrono (Torino: San Giovanni, 24 giugno) */
  const pasqua = y => { const a = y % 19, b = Math.floor(y / 100), c = y % 100, d = Math.floor(b / 4), e = b % 4, f = Math.floor((b + 8) / 25), g = Math.floor((b - f + 1) / 3), h = (19 * a + b - d - g + 15) % 30,
    i = Math.floor(c / 4), k = c % 4, l = (32 + 2 * e + 2 * i - h - k) % 7, m = Math.floor((a + 11 * h + 22 * l) / 451), mo = Math.floor((h + l - 7 * m + 114) / 31), gi = ((h + l - 7 * m + 114) % 31) + 1; return new Date(y, mo - 1, gi, 12); };
  const FESTE = { "01-01": "Capodanno", "01-06": "Epifania", "04-25": "Liberazione", "05-01": "Festa del lavoro", "06-02": "Festa della Repubblica", "08-15": "Ferragosto", "11-01": "Ognissanti", "12-08": "Immacolata", "12-25": "Natale", "12-26": "Santo Stefano" };
  const festaDi = (k, patrono) => { const md = k.slice(5); if (FESTE[md]) return FESTE[md]; if (md === "10-04" && +k.slice(0, 4) >= 2026) return "San Francesco"; /* festa nazionale dal 2026 (legge 151/2025) */
    if (patrono && md === patrono) return "Patrono";
    const p = pasqua(+k.slice(0, 4)); if (k === iso(p)) return "Pasqua"; p.setDate(p.getDate() + 1); return k === iso(p) ? "Pasquetta" : ""; };

  /* ---------- i conti del mese, minuto per minuto ---------- */
  const vuotoG = () => ({ lav: 0, ord: 0, supp: 0, str1: 0, str2: 0, notte: 0, fest: 0, dom: 0, base: 0, magg: 0, mStr: 0, mSupp: 0, mNotte: 0, mFest: 0 });
  function calcola(d, y, m) {
    const primo = new Date(y, m, 1, 12), ultimo = iso(new Date(y, m + 1, 0, 12)), G = {}, sett = [];
    for (let w = new Date(y, m, 1 - ((primo.getDay() + 6) % 7), 12); iso(w) <= ultimo; w.setDate(w.getDate() + 7)) {
      const k0 = iso(w), giorno = i => piu(k0, i), segs = [];
      for (let i = 0; i < 7; i++) { const k = giorno(i), t = d.turni[k]; fasce(t).forEach(([s, e]) => segs.push({ s: s + i * 1440, e: e + i * 1440, k })); }
      segs.sort((a, b) => a.s - b.s);
      const lgc = {}, lg = i => i in lgc ? lgc[i] : (lgc[i] = legale(giorno(i)));
      const flag = {}, fl = i => flag[i] || (flag[i] = (() => { const k = giorno(i), c = regole(d, k), f = festaDi(k, c.patrono); return { f: !!f, dom: !f && new Date(k + "T12:00").getDay() === 0 }; })());
      let cum = 0; const perG = {};
      for (const sg of segs) { const C = regole(d, sg.k), r = G[sg.k] || (G[sg.k] = vuotoG()), p = Math.round((pagaDi(d, C) || 0) * 100), /* centesimi all'ora: si divide alla fine */ nDa = min(C.notteDa), nA = min(C.notteA);
        const prev = C.base === "giorno" ? previste(d.turni[sg.k], d.imp) : null;
        for (let x = sg.s; x < sg.e; x++) {
          const i = Math.floor(x / 1440), mm = x - i * 1440, L = mm >= 120 && mm < 180 ? lg(i) : 0; if (L < 0) continue; /* cambio dell'ora: a marzo le 2–3 non ci sono, a ottobre valgono doppio */
          for (let volte = L > 0 ? 2 : 1; volte > 0; volte--) {
          const F = fl(i), notte = nDa != null && nA != null && nDa !== nA && (nDa < nA ? mm >= nDa && mm < nA : mm >= nDa || mm < nA);
          let cat; if (C.base === "giorno") { const dc = perG[sg.k] || 0; perG[sg.k] = dc + 1; cat = prev != null && dc >= prev ? "str1" : "ord"; }
          else cat = cum < C.ore * 60 ? "ord" : C.pt && cum < 2400 ? "supp" : C.soglia && cum >= C.soglia * 60 ? "str2" : "str1";
          cum++; r.lav++; r[cat]++; if (notte) r.notte++; if (F.f) r.fest++; if (F.dom) r.dom++; r.base += p;
          /* maggiorazioni non cumulabili: vale la più alta */
          let pct = 0, voce = "";
          const prova = (v, n) => { if (v > pct) { pct = v; voce = n; } };
          if (cat === "str1" || cat === "str2") { prova(cat === "str2" ? C.str2 : C.str1, "mStr"); if (notte) prova(C.strNotte, "mStr"); if (F.f || F.dom) prova(C.strFest, "mStr"); }
          else { if (cat === "supp") prova(C.supp, "mSupp"); if (notte) prova(C.notte, "mNotte"); if (F.f) prova(C.fest, "mFest"); if (F.dom) prova(C.dom, "mFest"); }
          if (pct) { const v = p * pct; r.magg += v; r[voce] += v; }
          }
        }
      }
      sett.push({ dal: k0, al: giorno(6), min: cum });
    }
    /* da centesimi×minuti a euro (una settimana a cavallo di due mesi viene ricalcolata uguale: si converte una volta sola per giorno) */
    Object.values(G).forEach(r => { if (r.fatto) return; r.fatto = 1; r.base = r.base / 6000; ["magg", "mStr", "mSupp", "mNotte", "mFest"].forEach(x => { r[x] = r[x] / 600000; }); });
    return { G, sett };
  }
  /* avvisi di legge (solo segnalazioni): 11 ore di riposo, 7 giorni di fila, 48 ore a settimana, pausa oltre le 6 ore */
  function avvisiDi(d, y, m, sett) {
    const A = {}, PA = [], NO = {}, add = (k, x) => (A[k] = A[k] || []).push(x), n = new Date(y, m + 1, 0).getDate(), num = k => Math.round(new Date(k + "T12:00").getTime() / 864e5);
    for (let g = 1; g <= n; g++) { const k = iso(new Date(y, m, g, 12)), t = d.turni[k], f = fasce(t);
      if (uguali(t)) add(k, `✏️ inizio e fine uguali (${t.da && min(t.da) === min(t.a) ? t.da + "–" + t.a : t.da2 + "–" + t.a2}): così non conta ore. Correggi l'orario`);
      if (!f.length) continue;
      if (durata(t) > 780) add(k, `✏️ turno di ${hh(durata(t))}: se l'orario è giusto va bene, altrimenti correggilo`);
      { const dv = durataVera(t, k) - durata(t); if (dv) NO[k] = dv < 0 ? "🕑 Stanotte comincia l'ora legale (le 2 diventano le 3): il turno dura un'ora in meno, " + hh(durataVera(t, k)) + " vere." : "🕑 Stanotte torna l'ora solare (le 3 tornano le 2): il turno dura un'ora in più, " + hh(durataVera(t, k)) + " vere."; }
      for (const j of [1, 2]) { const kp = piu(k, -j), fp = fasce(d.turni[kp]); if (!fp.length) continue; const fine = Math.max(...fp.map(x => x[1])) + num(kp) * 1440, inizio = Math.min(...f.map(x => x[0])) + num(k) * 1440;
        if (inizio - fine < 660) add(k, `⏳ solo ${hh(Math.max(0, inizio - fine))} di riposo dal turno prima (ne servono 11)`); break; }
      let fila = 1; while (fila < 31 && fasce(d.turni[piu(k, -fila)]).length) fila++; if (fila >= 7) add(k, `📆 ${fila}° giorno di fila senza riposo`);
      if (!(+t.p > 0) && f.some(([a, b]) => b - a > 360)) PA.push(k); } /* la pausa non segnata è solo un promemoria: non mette ⚠️ sul calendario */
    sett.forEach(s => { if (s.min > 2880) { let k = s.al; while (k >= s.dal && !fasce(d.turni[k]).length) k = piu(k, -1); if (k.slice(0, 7) === iso(new Date(y, m, 1, 12)).slice(0, 7)) add(k, `🕐 settimana di ${hh(s.min)}: oltre 48 ore`); } });
    return { A, PA, NO };
  }

  /* Regia guarda (senza modificare) il calendario di chi ha il modulo; con «✏️ I miei turni» scrive nel proprio */
  const REGIA = () => FM.io() === "r"; let chi = null, sel = null, mese = null, selOggi = "", pag = 0, impegniApri = false, percApri = false, cambiaApri = false, conSel = null; /* conSel: il «dal» del contratto che si sta sistemando (vuoto = quello in vigore oggi) */
  const LEGGO = () => REGIA() && chi !== "r";
  const chiPuo = () => FM.partecipanti(ID).filter(c => c !== "r");
  const dati = () => { if (REGIA() && chi !== "r" && !chiPuo().includes(chi)) chi = chiPuo()[0] || "r"; const d = (LEGGO() ? (FM.datiModuloTutti(ID)[chi] || {}) : FM.datiModulo(ID)) || {};
    return { turni: d.turni && typeof d.turni === "object" ? d.turni : {}, eventi: Array.isArray(d.eventi) ? d.eventi.filter(x => x && typeof x === "object" && typeof x.d === "string") : [],
      modelli: Array.isArray(d.modelli) && d.modelli.length ? d.modelli : MODELLI, primo: d.primo || 0, chiesto: d.chiesto || 0, imp: d.imp && typeof d.imp === "object" ? d.imp : {},
      contratti: (Array.isArray(d.contratti) ? d.contratti.filter(x => x && typeof x === "object" && typeof x.dal === "string") : []).sort((a, b) => a.dal < b.dal ? -1 : 1) }; };
  const salva = d => { if (!LEGGO()) FM.salvaModulo(ID, d); };
  const euro = v => (Math.round(v * 100) / 100).toLocaleString("it-IT", { style: "currency", currency: "EUR" });
  const numIt = x => { const s = String(x == null ? "" : x).trim().replace(",", "."); const m = /^(\d{1,2}):(\d{2})$/.exec(s); if (m) return +m[1] + +m[2] / 60; const v = parseFloat(s); return isFinite(v) && v >= 0 ? v : null; };
  /* correttore dei campi (tastiera numerica, niente rotella) */
  const CORR = {
    ora: v => { const s = String(v || "").trim(); if (!s) return ""; let h, m; const p = /^(\d{1,2})\s*[:.,h ]\s*(\d{0,2})$/.exec(s);
      if (p) { h = +p[1]; m = p[2] === "" ? 0 : p[2].length === 1 ? +p[2] * 10 : +p[2]; }
      else { const d = s.replace(/\D/g, ""); if (!d || d.length > 4 || /[^\d\s]/.test(s)) return null; if (d.length <= 2) { h = +d; m = 0; } else if (d.length === 3) { h = +d[0]; m = +d.slice(1); } else { h = +d.slice(0, 2); m = +d.slice(2); } }
      if (h > 24 || m > 59 || (h === 24 && m)) return null; return String(h).padStart(2, "0") + ":" + String(m).padStart(2, "0"); }, /* «24:00» resta: è la fine di un turno di 24 ore */
    min: v => { const s = String(v || "").trim(); if (!s) return ""; if (!/^\d{1,3}$/.test(s) || +s > 600) return null; return String(+s); },
    euro: v => { const s = String(v || "").trim(); if (!s) return ""; const x = numIt(s); if (x == null || x > 1000 || !/^\d{1,4}([.,]\d{0,2})?$/.test(s)) return null; return x.toFixed(2).replace(".", ","); },
    ore: v => { const s = String(v || "").trim(); if (!s) return ""; const x = numIt(s); if (x == null || x > 24) return null; return String(Math.round(x * 100) / 100).replace(".", ","); },
    pct: v => { const s = String(v || "").trim().replace("%", ""); if (!s) return "0"; if (!/^\d{1,3}$/.test(s) || +s > 300) return null; return String(+s); },
    sett: v => { const s = String(v || "").trim(); if (!s) return ""; const x = numIt(s); if (x == null || x < 1 || x > 60) return null; return String(Math.round(x * 2) / 2).replace(".", ","); },
    data: v => { const s = String(v || "").trim(); if (!s) return ""; const p = /^(\d{1,2})\D+(\d{1,2})(?:\D+(\d{2,4}))?$/.exec(s) || (/^\d{4}$|^\d{6}$|^\d{8}$/.test(s) ? [0, s.slice(0, 2), s.slice(2, 4), s.slice(4) || ""] : null); if (!p) return null;
      const g = +p[1], me = +p[2], ora = new Date(); let y = p[3] ? +p[3] : ora.getFullYear(); if (y < 100) y += 2000;
      if (!p[3] && new Date(y, me - 1, g, 23, 59) < ora) y++; /* senza anno: la prossima volta che capita, non una data già passata */
      if (!p[3]) for (let i = 0; i < 8 && new Date(y, me - 1, g, 12).getMonth() !== me - 1; i++) y++; /* 29/02: il prossimo anno bisestile */
      const d = new Date(y, me - 1, g, 12); if (d.getMonth() !== me - 1 || d.getDate() !== g) return null;
      return String(g).padStart(2, "0") + "/" + String(me).padStart(2, "0") + "/" + y; },
    giorno: v => { const s = String(v || "").trim(); if (!s) return ""; const p = /^(\d{1,2})\D+(\d{1,2})$/.exec(s) || (/^\d{4}$/.test(s) ? [0, s.slice(0, 2), s.slice(2)] : null); if (!p) return null;
      const g = +p[1], me = +p[2], d = new Date(2024, me - 1, g, 12); if (d.getMonth() !== me - 1) return null; return String(g).padStart(2, "0") + "/" + String(me).padStart(2, "0"); }
  };
  const ESEMPI = { ora: "Ora non valida: scrivi 8, 830, 8,30 o 14:15", min: "Pausa in minuti, da 0 a 600", euro: "Per esempio 12,50", ore: "Ore previste: per esempio 6 o 6,5", pct: "Percentuale da 0 a 300",
    sett: "Ore a settimana: per esempio 24 o 30", data: "Data: per esempio 1/1 o 01/01/2027", giorno: "Giorno e mese: per esempio 24/06" };
  const oreIt = m => String(Math.round(m / 60 * 100) / 100).replace(".", ",");
  const durImp = imp => imp && imp.da && imp.a ? durata({ tipo: "lavoro", da: imp.da, a: imp.a, p: imp.p }) : null;
  const previste = (t, imp) => t && t.tipo === "lavoro" ? (typeof t.pr === "number" ? t.pr : durImp(imp)) : null;
  const isoDaIt = s => { const p = /^(\d{2})\/(\d{2})\/(\d{4})$/.exec(s || ""); return p ? `${p[3]}-${p[2]}-${p[1]}` : null; };

  /* impaginazione compatta (una volta sola) */
  const stileTurni = () => { if (document.getElementById("tuStile2")) return; const st = document.createElement("style"); st.id = "tuStile2"; st.textContent = `
.fm .tu .card{padding:10px 12px;margin-bottom:8px}.fm .tu .tu-box{display:grid;grid-template-columns:repeat(3,1fr);gap:4px}
.fm .tu .tu-t{min-width:0;border-radius:10px;padding:4px 3px 5px;text-align:center;background:var(--v-in,var(--fm-bg,#fff));box-shadow:inset 0 2px 4px var(--v-o,rgba(0,0,0,.08)),0 1px 0 var(--v-ib,rgba(255,255,255,.9))}
.fm .tu .tu-t span,.fm .tu .tu-t small{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;color:var(--fm-mut,#6e6e73)}
.fm .tu .tu-t span{font-size:11px;font-weight:600}.fm .tu .tu-t small{font-size:10px}.fm .tu .tu-t b{display:block;font-size:15px;line-height:1.25;white-space:nowrap}
.fm .tu .tu-t.forte{background:color-mix(in srgb,var(--a) 20%,transparent)}.fm .tu .tu-t.forte b{color:var(--at,var(--a));font-size:16px}
.fm .tu details summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:6px;padding:6px 2px 2px;font-size:14px;font-weight:700;color:inherit;border:0;background:none}.fm .tu details:not([open]) summary{padding-bottom:13px;margin-bottom:-11px}
.fm .tu details summary::-webkit-details-marker{display:none}.fm .tu details summary::after,.fm .tu details[open] summary::after{content:none;display:none}
.fm .tu details summary i{margin-left:auto;font-style:normal;transition:transform .2s;color:var(--fm-mut,#6e6e73)}.fm .tu details[open] summary i{transform:rotate(180deg)}
.fm .tu .tu-riga{display:flex;gap:6px;align-items:center;flex-wrap:wrap;margin-top:6px}
.fm .tu .tu-riga input{width:auto;min-height:36px;margin:0;padding:4px 8px;font-size:16px;border-radius:9px}.fm .tu .tu-riga input[data-k=ora]{width:70px;text-align:center}
.fm .tu .tu-riga input.n{width:52px;text-align:center}.fm .tu .tu-riga input.n2{width:76px;text-align:center}.fm .tu .tu-riga input.n3{width:110px;text-align:center}.fm .tu .tu-riga .mut{font-size:13px}
.fm .tu input.err{border-color:#dc2626;box-shadow:0 0 0 2px rgba(220,38,38,.25)}.fm .tu .tu-err{margin:4px 2px 0;font-size:12px;font-weight:700;color:color-mix(in srgb,#dc2626 76%,var(--fm-ink))}
.fm .tu .tu-nota{margin:6px 2px 0;font-size:12px;color:var(--fm-mut,#6e6e73)}.fm .tu .tu-nota-in{margin-top:6px;min-height:36px;padding:6px 10px}
.fm .tu .tu-chi{display:flex;gap:6px;flex-wrap:wrap}.fm .tu .opz{gap:4px}.fm .tu .opz button{min-width:36px;min-height:36px;min-height:32px;padding:4px 9px;font-size:14px;border-radius:10px}
.fm .tu .tu-gh{margin:0 0 4px;font-weight:800;font-size:15px;color:inherit}.fm .tu .tu-sez{margin:8px 0 1px;font-weight:800;font-size:14px;color:inherit}
.fm .tu .tu-str{color:color-mix(in srgb,#c2410c 72%,var(--fm-ink));font-weight:700;font-size:13px}.fm .tu .fm .tu .tu-paga{margin-left:auto;font-weight:800;color:var(--at,var(--a));font-size:14px}
.fm .tu .tu-paga small{font-weight:600;font-size:11px}.fm .tu .w{min-height:40px;padding:8px 12px;font-size:15px}.fm .tu .row{padding:5px 0}
.fm .tu .tu-mese{display:flex;align-items:center;gap:6px;margin-bottom:4px}.fm .tu .tu-mese b{flex:1;text-align:center;font-size:16px}.fm .tu .tu-mese button{min-width:34px;min-height:30px;padding:0}
.fm .tu .tu-tabs{grid-template-columns:repeat(3,1fr);margin:2px 0 6px}.fm .tu .tu-tabs button{min-height:40px;font-size:14px;padding:6px 2px}
.fm .tu .tu-leg{display:flex;flex-wrap:wrap;gap:4px 10px;margin:6px 2px 0;font-size:12px;color:var(--fm-mut,#6e6e73)}.fm .tu .tu-leg b{color:color-mix(in srgb,#c2410c 72%,var(--fm-ink))}
.fm .tu .tu-voci{margin:4px 0 0}.fm .tu .tu-voci div{display:flex;gap:8px;padding:4px 0;font-size:14px;border-bottom:1px solid var(--fm-line,#e3e3e8)}.fm .tu .tu-voci div:last-child{border:0}
.fm .tu .tu-voci span{flex:1;min-width:0}.fm .tu .tu-voci b{white-space:nowrap}.fm .tu .tu-legv span{flex:none}.fm .tu .tu-legv b{flex:1;min-width:0;white-space:normal;text-align:right;font-weight:600}.fm .tu .tu-voci .tot{font-weight:800;color:var(--at,var(--a))}
.fm .tu .tu-av{margin:4px 0 0;padding:6px 8px;border-radius:9px;background:color-mix(in srgb,#f59e0b 16%,transparent);font-size:13px;font-weight:600}
.fm .tu .tu-norma{margin:4px 0 0;padding-left:18px;font-size:14px}.fm .tu .tu-norma li{margin:2px 0}
.fm .tu .tu-perc{display:grid;grid-template-columns:1fr auto;gap:4px 8px;align-items:center;margin-top:6px;font-size:14px}
.fm .tu .tu-perc input{width:62px;min-height:34px;margin:0;padding:3px 6px;font-size:16px;text-align:center;border-radius:9px}.fm .tu .tu-perc .doppio{display:flex;gap:4px;align-items:center}
.fm .tu .tu-cc{display:flex;align-items:center;gap:8px}.fm .tu .tu-cc>div{min-width:0}.fm .tu .tu-cc .ic{font-size:26px}.fm .tu .tu-cc b{display:block;font-size:16px}.fm .tu .tu-cc small{color:var(--fm-mut,#6e6e73)}`; document.head.appendChild(st); };

  FM.registra({
    id: ID, nome: "Calendario e turni", icona: "🗓️",
    scegli: k => { chi = k; }, chiScelto: () => { if (!REGIA()) return null; dati(); return chi; }, /* Regia: di chi sono i turni mostrati (il disegno in alto segue la scelta) */
    prova: { dati: () => dati(), calcola, durata, durataVera, legale, uguali, avvisiDi }, /* per le prove */
    pagina(el) {
      const oggi = new Date(); if (!mese) mese = new Date(oggi.getFullYear(), oggi.getMonth(), 1); if (!sel) sel = iso(oggi); /* restano anche quando la pagina si ridisegna */
      /* passata la mezzanotte con l'app aperta (o in secondo piano), chi era sul giorno di «oggi» passa al nuovo oggi: prima un turno
         segnato la mattina dopo finiva sul giorno prima. Chi aveva scelto un altro giorno ci resta. Torna true se ha spostato. */
      const allinea = () => { const n = new Date(), og = iso(n); if (!selOggi) selOggi = og; if (og === selOggi) return false; const era = sel === selOggi; selOggi = og; if (!era) return false; sel = og; mese = new Date(n.getFullYear(), n.getMonth(), 1); return true; };
      allinea();
      if (!LEGGO()) { const d = dati(); if (!d.primo) { d.primo = Date.now(); salva(d); } }
      const disegna = vivo => {
        stileTurni(); el.classList.add("tu");
        allinea(); const d = dati(), T = d.turni, y = mese.getFullYear(), m = mese.getMonth(), giorniMese = new Date(y, m + 1, 0).getDate(), inizio = (new Date(y, m, 1).getDay() + 6) % 7, oggiS = iso(new Date());
        const { G, sett } = calcola(d, y, m), { A: AV, PA, NO } = avvisiDi(d, y, m, sett), Cnow = contrattoDel(d, oggiS), Cmese = oggi.getFullYear() === y && oggi.getMonth() === m ? Cnow : contrattoDel(d, iso(new Date(y, m + 1, 0))), vedePaga = !LEGGO();
        /* totali del mese (solo i giorni del mese) */
        const M = vuotoG(); let lav = 0, rip = 0, fer = 0, per = 0, mal = 0, eff = 0, mance = 0, bp = 0;
        for (let g = 1; g <= giorniMese; g++) { const k = iso(new Date(y, m, g, 12)), t = T[k], r = G[k]; if (t) { if (t.tipo === "lavoro") lav++; if (t.tipo === "riposo") rip++; if (t.tipo === "ferie") fer++; if (t.tipo === "permesso") per++; if (t.tipo === "malattia") mal++; mance += +t.mance || 0; bp += t.bp ? 1 : 0; }
          if (r) { Object.keys(M).forEach(x => M[x] += r[x]); if (k <= oggiS) eff += r.lav; } }
        const str = M.str1 + M.str2, lordo = M.base + M.magg, pagaM = pagaDi(d, regole(d, iso(new Date(y, m, 1, 12)))),
          pagheM = [...new Set(Array.from({ length: giorniMese }, (_, i) => iso(new Date(y, m, i + 1, 12))).filter(k => G[k] && G[k].lav).map(k => pagaDi(d, regole(d, k))).filter(Boolean))]; /* contratto cambiato a metà mese */
        /* permesso e malattia: giorni (e ore, se c'è l'orario previsto) in vista nel riepilogo, mai sommati alle ore lavorate */
        const oreG = durImp(d.imp), assG = (n, i, nome) => n ? `${i} ${nome}: <b>${n === 1 ? "1 giorno" : n + " giorni"}</b>${oreG ? " (circa " + hh(oreG * n) + ")" : ""}` : "";
        const assenze = per || mal ? `<p class="tu-nota tu-ass">${[assG(per, "📝", "Permesso"), assG(mal, "🤒", "Malattia")].filter(Boolean).join(" · ")}. Non ${per + mal === 1 ? "è contato" : "sono contati"} nelle ore lavorate.</p>` : "";
        const box = (lab, val, sotto, forte) => `<div class="tu-t${forte ? " forte" : ""}"><span>${lab}</span><b>${val}</b><small>${sotto}</small></div>`;
        const t = T[sel] || null, rs = G[sel], evSel = d.eventi.filter(e => e.d === sel).sort((a, b) => (a.h || "") < (b.h || "") ? -1 : 1), dSel = new Date(sel + "T12:00"), cS = regole(d, sel), fS = festaDi(sel, cS.patrono);
        const domanda = !REGIA() && !d.chiesto && d.primo && Date.now() - d.primo > GIORNI_PRIMA_DOMANDA * 864e5;

        /* ---- pagina 1: calendario e giorno ---- */
        const fam = k => LEGGO() || !FM.eventiDelGiorno ? [] : FM.eventiDelGiorno(k), emo = x => { const mm = /^(\p{Extended_Pictographic}(?:️|‍\p{Extended_Pictographic})*)/u.exec(FM.titoloEv(x)); return mm ? mm[1] : String((FM.TIPI_CAL || {})[x.k] || "🍝 ").split(" ")[0]; };
        const oraEv = x => String(x.q || "").slice(11, 16), copre = (k, h) => { const x = min(h); return x != null && (fasce(T[k]).some(([a, b]) => x >= a && x < b) || fasce(T[piu(k, -1)]).some(([a, b]) => x + 1440 >= a && x + 1440 < b)); };
        let celle = ""; for (let i = 0; i < inizio; i++) celle += `<div></div>`;
        for (let g = 1; g <= giorniMese; g++) { const k = iso(new Date(y, m, g, 12)), tt = T[k], ev = d.eventi.filter(e => e.d === k).length, fe = fam(k), r = G[k], sx = r ? r.str1 + r.str2 : 0, fest = festaDi(k, regole(d, k).patrono);
          const col = tt ? (tt.tipo === "lavoro" ? "var(--a)" : tt.tipo === "riposo" ? "#34c759" : tt.tipo === "ferie" ? "#0891b2" : "#8e8e93") : "";
          celle += `<button type="button" data-g="${k}" style="position:relative;padding:3px 0;min-height:44px;border-radius:9px;font-size:14px;display:flex;flex-direction:column;align-items:center;gap:1px;${k === sel ? "outline:2px solid var(--a);" : ""}${col ? `background:color-mix(in srgb,${col} 22%,transparent);color:inherit` : "background:var(--fm-card,#fff);color:inherit"};${k === oggiS ? "font-weight:800" : ""}">` +
            `<span${fest ? ' style="color:color-mix(in srgb,#dc2626 76%,var(--fm-ink));font-weight:800"' : ""}>${g}</span><small style="font-size:10px;opacity:.85">${tt ? (tt.tipo === "lavoro" ? esc(tt.da || "") + (tt.da2 ? "+" : "") : TIPI[tt.tipo] ? TIPI[tt.tipo].i : "") : ""}</small>` +
            `<small style="font-size:${fe.length ? 11 : 9}px;line-height:1">${sx ? `<b style="color:color-mix(in srgb,#c2410c 72%,var(--fm-ink));font-size:10px">+${Math.floor(sx / 60)}h${sx % 60 ? String(Math.round(sx % 60)).padStart(2, "0") : ""}</b>` : ""}${fe.length ? fe.slice(0, 2).map(emo).join("") : ""}${ev ? "•".repeat(Math.min(ev, 3)) : fe.length || sx ? "" : "&nbsp;"}</small>` +
            (AV[k] ? `<i style="position:absolute;top:-4px;right:-3px;font-style:normal;font-size:11px">⚠️</i>` : "") + `</button>`; }
        const giornoTit = `${GGL[dSel.getDay()]} ${dSel.getDate()} ${MESI[dSel.getMonth()]}${fS ? " · 🎉 " + fS : dSel.getDay() === 0 ? " · domenica" : ""}`;
        const dettaglio = rs ? [hh(rs.lav), rs.supp ? "supplem. " + hh(rs.supp) : "", rs.str1 + rs.str2 ? "straord. " + hh(rs.str1 + rs.str2) : "", rs.notte ? "🌙 " + hh(rs.notte) : "", rs.fest ? "🎉 " + hh(rs.fest) : rs.dom ? "☀️ dom. " + hh(rs.dom) : ""].filter(Boolean).join(" · ") : "";
        const pag1 = (domanda ? `<div class="card" style="border-color:var(--a)"><h3>💬 Come ti trovi?</h3><p>Usi il calendario da qualche giorno: vorresti cambiare qualcosa o aggiungere qualcosa? Cosa?</p><textarea id="tuQ" maxlength="1500" placeholder="Es. vorrei il turno spezzato, il totale delle ore della settimana…"></textarea><button class="w" data-a="manda">Invia</button><button class="w alt" data-a="vabene">Va bene così</button></div>` : "") +
          `<div class="card"><div class="tu-box" data-vivo>${box("⏱ Ore " + MESI[m].slice(0, 3), hh(M.lav), "fatte " + hh(eff))}${box("➕ Straord.", hh(str), M.supp ? "supplem. " + hh(M.supp) : M.notte ? "🌙 notte " + hh(M.notte) : "nel mese")}${vedePaga ? box("💶 Mese", pagaM ? euro(lordo) : "—", pagaM ? "lordo" : "manca la paga", true) : box("📅 Giorni", lav, `😴 ${rip} · 🏖️ ${fer}`)}</div>${assenze}` +
            (!Cnow && !LEGGO() ? `<p class="tu-nota" style="margin-top:6px">👉 Scegli il contratto nella pagina <b data-pag="2" style="color:var(--at,var(--a));cursor:pointer">📋 Contratto</b>: straordinario, notte e festivi si calcolano da lì.</p>` : "") + `</div>` +
          `<div class="card"><div class="tu-mese"><button class="mini alt" data-a="prima" aria-label="Mese prima">‹</button><b>${MESI[m]} ${y}</b><button class="mini alt" data-a="dopo" aria-label="Mese dopo">›</button></div>
            <div style="display:grid;grid-template-columns:repeat(7,1fr);gap:3px;text-align:center;font-size:11px;color:var(--fm-mut,#6e6e73)">${GG.map(x => `<div>${x}</div>`).join("")}</div>
            <div style="display:grid;grid-template-columns:repeat(7,1fr);gap:4px 3px;margin-top:3px" data-vivo>${celle}</div>
            <div class="tu-leg"><span>💼 lavoro</span><span>😴 riposo</span><span>🏖️ ferie</span><span><b>+2h</b> straord.</span><span><span style="color:color-mix(in srgb,#dc2626 76%,var(--fm-ink));font-weight:800">24</span> festivo</span><span>⚠️ riposo o ore</span><span>08:00+ spezzato</span></div></div>
          <div class="card tu-giorno"><p class="tu-gh">${giornoTit}</p>
            <div class="opz">${Object.keys(TIPI).map(k => `<button type="button" data-tipo="${k}" aria-pressed="${!!(t && t.tipo === k)}">${TIPI[k].i} ${TIPI[k].n}</button>`).join("")}<button type="button" data-tipo="" aria-pressed="false" aria-label="Niente">✕</button></div>
            ${t && t.tipo === "lavoro" ? `<div class="opz" style="margin-top:6px">${d.modelli.map((x, i) => `<button type="button" data-mod="${i}">${esc(x.n)}</button>`).join("")}</div>
              <div class="tu-riga"><input id="tuDa" data-k="ora" data-dopo="tuA" inputmode="decimal" maxlength="5" autocomplete="off" placeholder="08:00" value="${esc(t.da)}" aria-label="Inizio"><span class="mut">–</span><input id="tuA" data-k="ora" data-dopo="${t.da2 ? "tuDa2" : "tuP"}" inputmode="decimal" maxlength="5" autocomplete="off" placeholder="14:00" value="${esc(t.a)}" aria-label="Fine">
                ${t.da2 ? `<span class="mut">e</span><input id="tuDa2" data-k="ora" data-dopo="tuA2" inputmode="decimal" maxlength="5" autocomplete="off" placeholder="18:30" value="${esc(t.da2)}" aria-label="Inizio seconda fascia"><span class="mut">–</span><input id="tuA2" data-k="ora" data-dopo="tuP" inputmode="decimal" maxlength="5" autocomplete="off" placeholder="23:00" value="${esc(t.a2)}" aria-label="Fine seconda fascia"><button class="mini alt" data-a="nofascia2" aria-label="Togli la seconda fascia">✕</button>`
                  : `<button class="mini alt" data-a="fascia2" title="Turno spezzato">＋ fascia</button>`}</div>
              <div class="tu-riga"><span class="mut">pausa</span><input id="tuP" class="n" data-k="min" inputmode="numeric" maxlength="3" autocomplete="off" placeholder="min" value="${esc(t.p || "")}" aria-label="Pausa in minuti">
                ${cS.base === "giorno" ? `<span class="mut">previste</span><input id="tuPr" class="n" data-k="ore" inputmode="decimal" maxlength="5" autocomplete="off" value="${previste(t, d.imp) != null ? oreIt(previste(t, d.imp)) : ""}" placeholder="6" aria-label="Ore previste"><span class="mut">h</span>` : ""}</div>
              <p style="margin:6px 0 0;font-size:14px;color:inherit" data-vivo>${dettaglio || hh(durataVera(t, sel))}${vedePaga && rs && pagaDi(d, cS) ? `<span class="tu-paga" style="float:right">💶 ${euro(rs.base + rs.magg)}${rs.magg ? ` <small>(+${euro(rs.magg)})</small>` : ""}</span>` : ""}</p>
              ${(AV[sel] || []).map(x => `<p class="tu-av">${esc(x)}</p>`).join("")}${NO[sel] ? `<p class="tu-nota tu-legale">${esc(NO[sel])}</p>` : ""}${PA.includes(sel) ? `<p class="tu-nota">☕ Più di 6 ore di fila: se fai una pausa, scrivila in «pausa».</p>` : ""}
              ${vedePaga ? `<div class="tu-riga"><span class="mut">mance €</span><input id="tuMan" class="n2" data-k="euro" inputmode="decimal" maxlength="7" autocomplete="off" placeholder="0" value="${t.mance ? (+t.mance).toFixed(2).replace(".", ",") : ""}" aria-label="Mance in euro">
                <button type="button" class="mini ${t.bp ? "" : "alt"}" data-a="bp" aria-pressed="${!!t.bp}">🍽 buono pasto</button></div>` : ""}` : ""}
            ${t ? `<input id="tuN" maxlength="100" placeholder="Nota (facoltativa)" value="${esc(t.n || "")}" class="tu-nota-in">` : ""}
            ${fam(sel).length ? `<p class="tu-sez">In famiglia</p>` + fam(sel).map(x => `<div class="row"><div class="t"><b>${esc(oraEv(x))} · ${esc(FM.titoloEv(x))}</b>${copre(sel, oraEv(x)) ? `<small style="color:color-mix(in srgb,#c2410c 72%,var(--fm-ink));font-weight:700">⚠️ sei di turno</small>` : ""}</div></div>`).join("") : ""}
            <details class="tu-imp2"${impegniApri || evSel.length ? " open" : ""}><summary>📌 Impegni del giorno${evSel.length ? " (" + evSel.length + ")" : ""}<i>▾</i></summary>
              ${evSel.map(e => `<div class="row"><div class="t"><b>${e.h ? esc(e.h) + " · " : ""}${esc(e.x)}</b></div><button class="mini alt" data-delev="${esc(e.id)}" aria-label="Togli">✕</button></div>`).join("")}
              <div class="tu-riga"><input id="evH" class="n2" data-k="ora" data-dopo="evX" inputmode="decimal" maxlength="5" autocomplete="off" placeholder="ora" aria-label="Ora"><input id="evX" maxlength="80" placeholder="Impegno (es. dentista)" style="flex:1;min-width:120px"><button class="mini" data-a="evento" aria-label="Aggiungi l'impegno">＋</button></div></details></div>
          <button class="w alt" data-a="ripeti">Copia questa settimana nella prossima</button>`;

        /* ---- pagina 2: il mese ---- */
        const voce = (a, b, cl) => `<div${cl ? ` class="${cl}"` : ""}><span>${a}</span><b>${b}</b></div>`;
        const pag2 = `<div class="card"><div class="tu-mese"><button class="mini alt" data-a="prima" aria-label="Mese prima">‹</button><b>${MESI[m]} ${y}</b><button class="mini alt" data-a="dopo" aria-label="Mese dopo">›</button></div>
            <div class="tu-box" data-vivo>${box("⏱ Ore", hh(M.lav), "fatte " + hh(eff))}${box("🟰 Normali", hh(M.ord), Cnow && Cnow.pt ? "contratto " + esc(String(Cnow.ore).replace(".", ",")) + " h/sett." : "nel mese")}${box("➕ Straord.", hh(str), M.str2 ? "di cui oltre 48ª: " + hh(M.str2) : "nel mese")}
              ${M.supp || (Cnow && Cnow.pt) ? box("🧩 Supplem.", hh(M.supp), "part-time") : ""}${box("🌙 Notte", hh(M.notte), Cmese ? esc(Cmese.notteDa) + "–" + esc(Cmese.notteA) : "22–6")}${box("🎉 Festivi", hh(M.fest + M.dom), "dom. " + hh(M.dom))}
              ${box("📅 Giorni", lav, `😴 ${rip} · 🏖️ ${fer}`)}${vedePaga ? box("💶 Mese", pagaM ? euro(lordo) : "—", "lordo", true) + box("💶 Al giorno", pagaM && lav ? euro(lordo / lav) : "—", "media", true) : ""}</div>${assenze}</div>` +
          (vedePaga ? `<div class="card"><p class="tu-gh">💶 Paga lorda di ${MESI[m]}</p>${pagaM ? `<div class="tu-voci">${voce(pagheM.length > 1 ? `Ore lavorate ${hh(M.lav)} (paga da ${euro(Math.min(...pagheM))} a ${euro(Math.max(...pagheM))})` : `Ore lavorate ${hh(M.lav)} × ${euro(pagaM)}`, euro(M.base))}${M.mStr ? voce("Maggiorazione straordinario", "+" + euro(M.mStr)) : ""}${M.mSupp ? voce("Maggiorazione supplementari", "+" + euro(M.mSupp)) : ""}
              ${M.mNotte ? voce("Maggiorazione notte", "+" + euro(M.mNotte)) : ""}${M.mFest ? voce("Maggiorazione domeniche e festivi", "+" + euro(M.mFest)) : ""}${voce("Totale lordo", euro(lordo), "tot")}${mance ? voce("Mance", euro(mance)) : ""}${bp ? voce("Buoni pasto", bp) : ""}</div>
              <p class="tu-nota">Importi lordi e indicativi, da confrontare con la busta paga. Maggiorazioni non sommate: per ogni ora vale la più alta.</p>` : `<p class="tu-nota">Inserisci la paga oraria in 📋 Contratto.</p>`}</div>` : "") +
          `<div class="card"><p class="tu-gh">🗓 Settimane</p><div class="tu-voci">${sett.map(s => voce(`${dataIt(s.dal).replace(/ \d{4}$/, "")} – ${dataIt(s.al).replace(/ \d{4}$/, "")}`, hh(s.min) + (s.min > (regole(d, s.dal).ore || 40) * 60 && regole(d, s.dal).base === "settimana" ? ` <span class="tu-str">+${hh(s.min - regole(d, s.dal).ore * 60)}</span>` : "") + (s.min > 2880 ? " ⚠️" : ""))).join("")}</div></div>` +
          `<div class="card"><p class="tu-gh">⚠️ Avvisi del mese</p>${Object.keys(AV).sort().map(k => AV[k].map(x => `<p class="tu-av"><span data-g="${k}" style="cursor:pointer;text-decoration:underline">${dataIt(k).replace(/ \d{4}$/, "")}</span> · ${esc(x)}</p>`).join("")).join("") || `<p class="tu-nota">Nessuno: riposi e ore nei limiti.</p>`}${PA.length ? `<p class="tu-nota">☕ ${PA.length === 1 ? "1 turno" : PA.length + " turni"} di più di 6 ore senza pausa segnata (${PA.map(k => +k.slice(8)).join(", ")}): se la fai, scrivila nel giorno o in «Orario previsto».</p>` : ""}
            <p class="tu-nota">Solo segnalazioni: 11 ore di riposo tra due turni, un giorno di riposo ogni 7, al massimo 48 ore a settimana, pausa oltre le 6 ore.</p></div>`;

        /* ---- pagina 3: contratto, normativa e legenda ---- */
        if (conSel && !d.contratti.some(x => x.dal === conSel)) conSel = null;
        const C = (conSel && d.contratti.find(x => x.dal === conSel)) || Cnow || (d.contratti.length ? d.contratti[d.contratti.length - 1] : null), inVigore = !C || C === Cnow, Tm = C ? CONTRATTI[C.tipo] || CONTRATTI.personalizzato : null, ro = LEGGO();
        const perc = (id, lab, v, suf) => `<span>${lab}</span><span class="doppio"><input id="${id}" data-k="pct" inputmode="numeric" maxlength="3" autocomplete="off" value="${esc(v)}"${ro ? " disabled" : ""}>${suf == null ? "%" : suf}</span>`;
        const pag3 = `<div class="card">${C ? `<div class="tu-cc"><span class="ic">${Tm.i}</span><div><b>${esc(Tm.n)}${C.pt ? " · part-time " + esc(String(C.ore).replace(".", ",")) + " h" : " · tempo pieno"}</b><small>${C.dal <= "2000-01-01" ? "da sempre" : "dal " + dataIt(C.dal)} · straordinario ${C.base === "giorno" ? "oltre il previsto del giorno" : "oltre le ore della settimana"}</small></div></div>
              <p class="tu-sez">Normativa in breve</p><ul class="tu-norma">${Tm.norma(C).map(x => `<li>${esc(x)}</li>`).join("")}</ul>
              <p class="tu-nota">Valori del contratto nazionale (possono cambiare tra Confcommercio, Confesercenti e altri): controllali sulla busta paga e correggili in «Percentuali».</p>`
            : `<p class="tu-gh">📋 Che contratto hai?</p><p class="tu-nota">Scegli il tipo: straordinario, notte, domeniche, festivi e part-time si calcolano da qui. Puoi cambiarlo quando vuoi.</p>`}</div>` +
          (ro ? "" : `<div class="card"><p class="tu-sez" style="margin-top:0">${!C ? "Tipo di contratto" : inVigore ? "Il contratto in uso" : `Contratto dal ${dataIt(C.dal)} <span class="tu-str">${C.dal > oggiS ? "non ancora in vigore" : "non più in vigore"}</span>`}</p>
            <div class="opz">${Object.keys(CONTRATTI).map(k => `<button type="button" data-ctipo="${k}" aria-pressed="${!!(C && C.tipo === k)}">${CONTRATTI[k].i} ${CONTRATTI[k].n.split(" · ")[0]}</button>`).join("")}</div>
            ${C ? `<div class="opz" style="margin-top:6px"><button type="button" data-cpt="0" aria-pressed="${!C.pt}">Tempo pieno</button><button type="button" data-cpt="1" aria-pressed="${!!C.pt}">Part-time</button></div>
              <div class="tu-riga">${C.pt ? `<span class="mut">ore a settimana</span><input id="cOre" class="n" data-k="sett" inputmode="decimal" maxlength="4" autocomplete="off" value="${String(C.ore).replace(".", ",")}">` : ""}<span class="mut">paga oraria €</span><input id="cPaga" class="n2" data-k="euro" inputmode="decimal" maxlength="7" autocomplete="off" placeholder="12,50" value="${pagaDi(d, C) ? pagaDi(d, C).toFixed(2).replace(".", ",") : ""}"></div>
              <p class="tu-sez">Straordinario</p><div class="opz"><button type="button" data-cbase="settimana" aria-pressed="${C.base === "settimana"}">oltre le ore della settimana</button><button type="button" data-cbase="giorno" aria-pressed="${C.base === "giorno"}">oltre il previsto del giorno</button></div>
              <p class="tu-sez">Orario previsto <span class="mut" style="font-weight:400;font-size:12px">(diventa quello di ogni nuovo turno)</span></p>
              <div class="tu-riga"><input id="impDa" data-k="ora" data-dopo="impA" inputmode="decimal" maxlength="5" autocomplete="off" placeholder="08:00" value="${esc(d.imp.da)}" aria-label="Inizio previsto"><span class="mut">–</span><input id="impA" data-k="ora" data-dopo="impP" inputmode="decimal" maxlength="5" autocomplete="off" placeholder="14:00" value="${esc(d.imp.a)}" aria-label="Fine prevista"><span class="mut">pausa</span><input id="impP" class="n" data-k="min" inputmode="numeric" maxlength="3" autocomplete="off" placeholder="min" value="${esc(d.imp.p || "")}" aria-label="Pausa in minuti">${durImp(d.imp) != null ? `<span class="mut">= ${hh(durImp(d.imp))}</span>` : ""}</div>
              <details class="tu-percd"${percApri ? " open" : ""}><summary>％ Percentuali e notte<i>▾</i></summary><div class="tu-perc">
                ${perc("cStr1", "Straordinario", C.str1)}${perc("cSoglia", "…fino alla ora (0 = una fascia sola)", C.soglia, "ª")}${perc("cStr2", "Straordinario oltre", C.str2)}${perc("cStrNotte", "Straordinario di notte", C.strNotte)}${perc("cStrFest", "Straordinario festivo/domenica", C.strFest)}
                ${perc("cNotte", "Notte (orario normale)", C.notte)}<span>Fascia di notte</span><span class="doppio"><input id="cNotteDa" data-k="ora" inputmode="decimal" maxlength="5" autocomplete="off" value="${esc(C.notteDa)}">–<input id="cNotteA" data-k="ora" inputmode="decimal" maxlength="5" autocomplete="off" value="${esc(C.notteA)}"></span>
                ${perc("cFest", "Festivo", C.fest)}${perc("cDom", "Domenica", C.dom)}${perc("cSupp", "Supplementari (part-time)", C.supp)}
                <span>Patrono (giorno/mese)</span><span class="doppio"><input id="cPatr" data-k="giorno" inputmode="decimal" maxlength="5" autocomplete="off" value="${C.patrono ? C.patrono.slice(3) + "/" + C.patrono.slice(0, 2) : ""}" style="width:70px"></span></div>
                <button class="w alt" data-a="valori" style="margin-top:6px">↺ Valori del contratto ${esc(Tm.n.split(" · ")[0])}</button></details>
              <details class="tu-cambia"${cambiaApri ? " open" : ""}><summary>🔁 Cambia contratto da una data<i>▾</i></summary>
                <p class="tu-nota">Dal giorno scelto valgono le regole nuove; i mesi prima restano calcolati con il contratto di allora.</p>
                <div class="opz" style="margin-top:6px">${Object.keys(CONTRATTI).map(k => `<button type="button" data-ntipo="${k}" aria-pressed="false">${CONTRATTI[k].i} ${CONTRATTI[k].n.split(" · ")[0]}</button>`).join("")}</div>
                <div class="tu-riga"><span class="mut">dal</span><input id="nDal" class="n3" data-k="data" inputmode="decimal" maxlength="10" autocomplete="off" placeholder="01/01/2027" value="${(() => { const x = new Date(oggi.getFullYear(), oggi.getMonth() + 1, 1); return "01/" + String(x.getMonth() + 1).padStart(2, "0") + "/" + x.getFullYear(); })()}"></div>
                <p class="tu-nota">Tocca il tipo nuovo per crearlo da quella data: poi lo sistemi qui sopra (part-time, paga, percentuali). Per tornare a un altro contratto toccalo nello «Storico».</p></details>
              ${d.contratti.length > 1 ? `<p class="tu-sez">Storico <span class="mut" style="font-weight:400;font-size:12px">(tocca per sistemarlo)</span></p><div class="tu-voci">${d.contratti.map((x, i) => `<div data-csel="${esc(x.dal)}" style="cursor:pointer${x === C ? ";font-weight:800" : ""}"><span>${x === C ? "✏️ " : ""}${x.dal <= "2000-01-01" ? "da sempre" : "dal " + dataIt(x.dal)} · ${(CONTRATTI[x.tipo] || CONTRATTI.personalizzato).i} ${esc((CONTRATTI[x.tipo] || CONTRATTI.personalizzato).n.split(" · ")[0])}${x.pt ? " · part-time " + esc(String(x.ore).replace(".", ",")) + " h" : ""}</span>${i ? `<button class="mini alt" data-delc="${i}" aria-label="Togli">✕</button>` : ""}</div>`).join("")}</div>` : ""}` : ""}</div>`) +
          `<div class="card"><p class="tu-gh">🔎 Legenda</p><div class="tu-voci tu-legv">
            ${voce("💼 😴 🏖️ 📝 🤒", "lavoro · riposo · ferie · permesso · malattia")}${voce("08:00+", "turno spezzato (due fasce)")}${voce('<b style="color:color-mix(in srgb,#c2410c 72%,var(--fm-ink))">+2h</b>', "straordinario del giorno")}${voce('<span style="color:color-mix(in srgb,#dc2626 76%,var(--fm-ink));font-weight:800">24</span>', "festivo (nazionale, Pasqua, patrono)")}
            ${voce("⚠️", "avviso: riposo di 11 ore, 7 giorni di fila, 48 ore")}${voce("🟰 Normali", "ore entro il contratto")}${voce("🧩 Supplem.", "part-time: oltre il contratto fino a 40 h")}${voce("➕ Straord.", "oltre 40 h (o oltre il previsto)")}${voce("🌙 / 🎉", "ore di notte / domeniche e festivi")}</div>
            <p class="tu-nota">Scorri di lato per passare tra 🗓 Turni, 💶 Mese e 📋 Contratto.</p></div>`;

        const scelta = REGIA() && chiPuo().length ? `<div class="tu-chi">${chiPuo().map(c => `<button class="mini ${c === chi ? "" : "alt"}" data-chi="${c}">${esc(FM.nome(c))}</button>`).join("")}<button class="mini ${chi === "r" ? "" : "alt"}" data-chi="r">✏️ I miei turni</button></div>` +
          `<p class="tu-nota" style="margin:3px 2px 5px">${chi === "r" ? "Solo tuoi: compaiono anche nel tuo Calendario." : !chiPuo().length ? "Nessuno usa ancora il calendario dei turni." : "Sola lettura."}</p>` : "";
        const tutto = scelta + `<div class="cal-tab tu-tabs" role="tablist">${["🗓 Turni", "💶 Mese", "📋 Contratto"].map((x, i) => `<button type="button" data-pag="${i}" class="${pag === i ? "on" : ""}" role="tab" aria-selected="${pag === i}">${x}</button>`).join("")}</div>` +
          `<div class="calp tu-pag"><div class="calpg">${pag1}</div><div class="calpg">${pag2}</div><div class="calpg">${pag3}</div></div>`;
        /* mentre si scrive in un campo la pagina non si rifà (la tastiera resta aperta): si aggiornano solo i conti */
        if (vivo === true) { const tmp = document.createElement("div"); tmp.innerHTML = tutto; const nuovi = tmp.querySelectorAll("[data-vivo]"), vecchi = el.querySelectorAll("[data-vivo]");
          if (nuovi.length === vecchi.length) nuovi.forEach((n, i) => { if (vecchi[i].innerHTML !== n.innerHTML) vecchi[i].innerHTML = n.innerHTML; }); return; }
        el.innerHTML = tutto;
        if (LEGGO()) { const box2 = el.querySelector(".tu-giorno"), rip = el.querySelector('[data-a="ripeti"]'); if (rip) rip.remove();
          if (box2) box2.innerHTML = `<p class="tu-gh">${giornoTit}</p>` + (t ? `<p style="color:inherit"><b>${TIPI[t.tipo] ? TIPI[t.tipo].i + " " + TIPI[t.tipo].n : ""}</b>${t.tipo === "lavoro" && t.da ? " · " + esc(t.da) + "–" + esc(t.a || "") + (t.da2 ? " e " + esc(t.da2) + "–" + esc(t.a2 || "") : "") + " · " + hh(durataVera(t, sel)) : ""}</p>${t.n ? `<p>${esc(t.n)}</p>` : ""}` : `<p class="mut">Niente segnato.</p>`) +
            (evSel.length ? `<p class="q">Impegni</p>` + evSel.map(e => `<div class="row"><div class="t">${e.h ? esc(e.h) + " · " : ""}${esc(e.x)}</div></div>`).join("") : ""); }
        /* pagine da scorrere: altezza della pagina aperta, posizione ripresa a ogni ridisegno */
        const cp = el.querySelector(".tu-pag"), pg = [...cp.children], tabs = [...el.querySelectorAll(".tu-tabs [data-pag]")];
        const adatta = () => { if (pg[pag]) cp.style.height = pg[pag].offsetHeight + "px"; if (cp.scrollTop) cp.scrollTop = 0; /* su iPhone toccare scrollTop ferma lo scorrimento laterale appena partito */ };
        let fermo = 0, tv; const vai = (i, liscio) => { pag = i; tabs.forEach((b, j) => { b.classList.toggle("on", j === i); b.setAttribute("aria-selected", j === i); }); cp.scrollTo({ left: i * cp.clientWidth, behavior: liscio ? "smooth" : "auto" }); adatta(); clearTimeout(tv); if (liscio) fermo = Date.now() + 700; if (liscio) tv = setTimeout(() => { const x = pag * cp.clientWidth; if (Math.abs(cp.scrollLeft - x) > 4) cp.scrollTo({ left: x, behavior: "auto" }); }, 500); };
        el._vai = vai; requestAnimationFrame(() => vai(pag, false)); try { const ro2 = new ResizeObserver(adatta); pg.forEach(p => ro2.observe(p)); } catch (q) {}
        let tm; cp.addEventListener("scroll", () => { clearTimeout(tm); tm = setTimeout(() => { if (!cp.isConnected || Date.now() < fermo) return; /* vista già ridisegnata: non riportare alla prima pagina */ const i = Math.round(cp.scrollLeft / Math.max(1, cp.clientWidth)); if (i !== pag) vai(i, false); }, 90); }, { passive: true });
      };
      if (!el.dataset.tuT) { el.dataset.tuT = "1"; el.addEventListener("toggle", e => { const x = e.target; if (!x.classList) return; if (x.classList.contains("tu-imp2")) impegniApri = x.open; if (x.classList.contains("tu-percd")) percApri = x.open; if (x.classList.contains("tu-cambia")) cambiaApri = x.open;
        const cp = el.querySelector(".tu-pag"); if (cp && cp.children[pag]) cp.style.height = cp.children[pag].offsetHeight + "px"; }, true); }
      /* campi: si salva subito, ma la pagina si ridisegna solo quando non si sta più scrivendo (la tastiera resta aperta) */
      let attesa = 0;
      const ridisegna = () => { clearTimeout(attesa); let fatto = false; attesa = setTimeout(function giro() { const a = document.activeElement; if (a && el.isConnected && el.contains(a) && /^(INPUT|TEXTAREA)$/.test(a.tagName)) { if (!fatto) { fatto = true; try { disegna(true); } catch (q) {} } attesa = setTimeout(giro, 400); return; } if (el.isConnected) disegna(); }, 60); };
      const rinfresca = () => { try { if (window.FM_DIS_RINFRESCA) window.FM_DIS_RINFRESCA(); } catch (q) {} };
      const aggiornaCampo = f => { const d = dati(); f(d); salva(d); rinfresca(); ridisegna(); };
      const aggiorna = f => { const d = dati(); f(d); salva(d); rinfresca(); const at = document.activeElement, idA = at && el.contains(at) && /^(INPUT|TEXTAREA)$/.test(at.tagName) && at.id; disegna(); if (idA) { const n = el.querySelector("#" + idA); if (n) try { n.focus(); } catch (x) {} } };
      /* il contratto in uso (quello di oggi; senza, se ne crea uno «da sempre») */
      const conIn = (d, crea) => { let c = (conSel && d.contratti.find(x => x.dal === conSel)) || contrattoDel(d, iso(new Date())); if (!c && crea) { c = nuovoContratto(crea, { dal: "2000-01-01" }); d.contratti.push(c); } return c; };
      el.onclick = e => { if (allinea()) { disegna(); return; } /* primo tocco dopo la mezzanotte: si mostra il nuovo oggi, niente si salva sul giorno di ieri */
        const pgB = e.target.closest("[data-pag]"); if (pgB && el._vai) { el._vai(+pgB.dataset.pag, true); return; }
        const ch = e.target.closest("[data-chi]"); if (ch) { chi = ch.dataset.chi; disegna(); try { if (window.FM_DIS_RINFRESCA) window.FM_DIS_RINFRESCA(); } catch (q) {} return; }
        const g = e.target.closest("[data-g]"); if (g) { sel = g.dataset.g; const dg = new Date(sel + "T12:00"); mese = new Date(dg.getFullYear(), dg.getMonth(), 1); if (pag !== 0) pag = 0; disegna(); if (el._vai) el._vai(0, false); return; }
        if (LEGGO() && !e.target.closest("[data-a=prima],[data-a=dopo]")) return;
        const tp = e.target.closest("[data-tipo]"); if (tp) { aggiorna(d => { if (!tp.dataset.tipo) delete d.turni[sel]; else { const old = d.turni[sel] || {}, mo = d.imp.da && d.imp.a ? d.imp : d.modelli[0]; d.turni[sel] = Object.assign({}, old, { tipo: tp.dataset.tipo }, tp.dataset.tipo === "lavoro" && !old.da ? { da: mo.da, a: mo.a, p: +mo.p || 0 } : {}); } }); return; }
        const mo = e.target.closest("[data-mod]"); if (mo) { aggiorna(d => { const x = d.modelli[+mo.dataset.mod] || MODELLI[+mo.dataset.mod], t = Object.assign({}, d.turni[sel], { tipo: "lavoro", da: x.da, a: x.a, p: x.p != null ? +x.p || 0 : x.da2 ? 0 : +d.imp.p || 0 }); /* senza pausa propria: quella dell'orario previsto */ if (x.da2) { t.da2 = x.da2; t.a2 = x.a2; } else { delete t.da2; delete t.a2; } d.turni[sel] = t; }); return; }
        const de = e.target.closest("[data-delev]"); if (de) { aggiorna(d => { d.eventi = d.eventi.filter(x => x.id !== de.dataset.delev); }); return; }
        const ct = e.target.closest("[data-ctipo]"); if (ct) { aggiorna(d => { const c = conIn(d, ct.dataset.ctipo), nu = nuovoContratto(ct.dataset.ctipo); CHIAVI.forEach(k => { if (!(k === "ore" && c.pt)) c[k] = nu[k]; }); c.tipo = nu.tipo; if (c.pt && nu.tipo !== "personalizzato") c.base = "settimana"; }); return; }
        const cpt = e.target.closest("[data-cpt]"); if (cpt) { aggiorna(d => { const c = conIn(d, "personalizzato"); c.pt = cpt.dataset.cpt === "1"; c.ore = c.pt ? (c.ore && c.ore < 40 ? c.ore : 24) : 40; }); return; }
        const cb = e.target.closest("[data-cbase]"); if (cb) { aggiorna(d => { conIn(d, "personalizzato").base = cb.dataset.cbase; }); return; }
        const nt = e.target.closest("[data-ntipo]"); if (nt) { const v = CORR.data(el.querySelector("#nDal").value), dal = v && isoDaIt(v); if (!dal) { const i = el.querySelector("#nDal"); i.classList.add("err"); return; }
          aggiorna(d => { const vec = contrattoDel(d, dal), c = nuovoContratto(nt.dataset.ntipo, { dal, paga: vec && pagaDi(d, vec) || undefined, patrono: vec ? vec.patrono : "06-24" }); if (!d.contratti.length) c.dal = "2000-01-01"; d.contratti = d.contratti.filter(x => x.dal !== c.dal).concat([c]).sort((a, b) => a.dal < b.dal ? -1 : 1); conSel = c.dal; }); cambiaApri = false; disegna(); return; }
        const dc = e.target.closest("[data-delc]"); if (dc) { if (confirm("Togliere questo contratto dallo storico?")) { conSel = null; aggiorna(d => { d.contratti.splice(+dc.dataset.delc, 1); }); } return; }
        const cs = e.target.closest("[data-csel]"); if (cs) { conSel = cs.dataset.csel; disegna(); return; }
        const a = e.target.closest("[data-a]"); if (!a) return;
        if (a.dataset.a === "prima") { mese = new Date(mese.getFullYear(), mese.getMonth() - 1, 1); disegna(); }
        if (a.dataset.a === "dopo") { mese = new Date(mese.getFullYear(), mese.getMonth() + 1, 1); disegna(); }
        if (a.dataset.a === "fascia2") aggiorna(d => { d.turni[sel] = Object.assign({}, d.turni[sel], { da2: "18:30", a2: "23:00" }); });
        if (a.dataset.a === "nofascia2") aggiorna(d => { const t = Object.assign({}, d.turni[sel]); delete t.da2; delete t.a2; d.turni[sel] = t; });
        if (a.dataset.a === "bp") aggiorna(d => { const t = Object.assign({}, d.turni[sel]); if (t.bp) delete t.bp; else t.bp = 1; d.turni[sel] = t; });
        if (a.dataset.a === "valori") { if (confirm("Rimettere le percentuali del contratto?")) aggiorna(d => { const c = conIn(d, "personalizzato"), nu = nuovoContratto(c.tipo); CHIAVI.forEach(k => { if (k !== "ore" && k !== "base") c[k] = nu[k]; }); }); }
        if (a.dataset.a === "evento") { const x = el.querySelector("#evX").value.trim(); if (!x) return;
          { const h = CORR.ora(el.querySelector("#evH").value) || "", gia = dati().eventi.some(v => v.d === sel && (v.h || "") === h && String(v.x).trim().toLowerCase() === x.toLowerCase()); /* stesso impegno, stesso giorno, stessa ora: non si ripete */
            if (gia) { impegniApri = true; avvisa(el.querySelector("#evX"), `«${x}» c'è già in questo giorno${h ? " alle " + h : ""}.`); return; } }
          impegniApri = true; aggiorna(d => { d.eventi.push({ id: (FM.id ? FM.id() : Math.random().toString(36).slice(2, 10)), d: sel, h: CORR.ora(el.querySelector("#evH").value) || "", x }); d.eventi = pota(d.eventi); }); }
        if (a.dataset.a === "ripeti") { const s = new Date(sel + "T12:00"), lun = iso(new Date(s.getFullYear(), s.getMonth(), s.getDate() - (s.getDay() + 6) % 7, 12)), d0 = dati();
          const da = [0, 1, 2, 3, 4, 5, 6].map(i => piu(lun, i)), gia = da.filter(k => d0.turni[k] && d0.turni[piu(k, 7)]).length;
          if (!da.some(k => d0.turni[k])) { alert("In questa settimana non c'è ancora niente da copiare."); return; }
          if (gia && !confirm(`Nella settimana prossima ${gia === 1 ? "c'è già 1 giorno segnato: verrà sostituito" : "ci sono già " + gia + " giorni segnati: verranno sostituiti"}. Copio lo stesso?`)) return;
          /* si copiano tipo e orari; mance, buono pasto, ore previste e note sono del singolo giorno */
          aggiorna(d => { da.forEach(k => { const t = d.turni[k]; if (!t) return; const n = { tipo: t.tipo }; ["da", "a", "da2", "a2", "p"].forEach(c => { if (t[c] != null && t[c] !== "") n[c] = t[c]; }); d.turni[piu(k, 7)] = n; }); }); }
        if (a.dataset.a === "manda") { const x = el.querySelector("#tuQ").value.trim(); if (!x) return; FM.richiesta("[Calendario e turni] " + x); aggiorna(d => { d.chiesto = Date.now(); }); }
        if (a.dataset.a === "vabene") aggiorna(d => { d.chiesto = Date.now(); });
      };
      /* mentre si scrive: solo i caratteri che servono; 4 cifre di un'ora diventano HH:MM e si passa al campo dopo */
      el.oninput = e => { const x = e.target, k = x.dataset && x.dataset.k; if (!k) return; const v0 = x.value;
        let v = k === "min" || k === "pct" ? v0.replace(/\D/g, "") : k === "euro" || k === "sett" ? v0.replace(/[^\d.,]/g, "").replace(/([.,].*)[.,]/, "$1").replace(/([.,]\d{2})\d+$/, "$1") : k === "data" || k === "giorno" ? v0.replace(/[^\d/.,\- ]/g, "") : v0.replace(/[^\d.,: h]/g, "");
        if (k === "ora" && /^\d{4}$/.test(v)) { const c = CORR.ora(v); if (c) { v = c; if (x.dataset.dopo) { if (v !== v0) x.value = v; const n = el.querySelector("#" + x.dataset.dopo); if (n && document.activeElement !== n) { n.focus(); try { n.select(); } catch (q) {} } return; } } } /* uscendo dal campo «focusout» lo salva */
        if (v !== v0) x.value = v; x.classList.remove("err");
        /* la pausa conta subito, senza uscire dal campo: si salva (poco dopo l'ultima cifra) e si aggiornano solo i conti */
        if (x.id === "tuP") { clearTimeout(el._tuP); el._tuP = setTimeout(() => { if (document.activeElement === x && el.isConnected) { if (el._salva) el._salva({ target: x }); } }, 500); } };
      /* entrando in un campo: si ricorda il valore già salvato e si seleziona tutto (solo se nel frattempo non si è già scritto);
         uscendo: se il valore è cambiato e il browser non ha mandato «change» (WebKit non lo manda quando l'ultima modifica l'ha fatta
         il correttore), si salva lo stesso */
      if (!el.dataset.tuF) { el.dataset.tuF = "1";
        el.addEventListener("focusin", e => { const x = e.target; if (!x || x.tagName !== "INPUT") return; x.dataset.fatto = x.value; if (x.dataset.k) { const v0 = x.value; setTimeout(() => { try { if (document.activeElement === x && x.value === v0) x.select(); } catch (q) {} }, 0); } });
        el.addEventListener("focusout", e => { const x = e.target; if (x && x.tagName === "INPUT" && x.id && x.dataset.fatto !== undefined && x.value !== x.dataset.fatto && el._salva) el._salva({ target: x }); }); }
      const avvisa = (x, msg) => { const r = x.closest(".tu-riga") || x.closest(".tu-perc") || x; let p = r.nextElementSibling; if (!p || !p.classList.contains("tu-err")) { p = document.createElement("p"); p.className = "tu-err"; r.after(p); } p.textContent = msg; p.hidden = !msg; };
      const salvaCampo = e => { if (LEGGO()) return; const id = e.target.id, k = e.target.dataset && e.target.dataset.k, val = () => e.target.value;
        if (k) { const c = CORR[k](val()); if (c === null) { e.target.classList.add("err"); avvisa(e.target, ESEMPI[k]); return; } e.target.classList.remove("err"); avvisa(e.target, ""); e.target.value = c; if (id === "evH" || id === "nDal") { e.target.dataset.fatto = c; return; } }
        if (e.target.dataset && e.target.dataset.fatto === val()) return; /* già salvato così (o mai cambiato) */
        if (e.target.dataset) e.target.dataset.fatto = val();
        if (["impDa", "impA", "impP"].includes(id)) { aggiornaCampo(d => { const i = Object.assign({}, d.imp); if (id === "impDa") i.da = val(); if (id === "impA") i.a = val(); if (id === "impP") i.p = Math.min(600, parseInt(val(), 10) || 0); d.imp = i; }); return; }
        const CAMPI = { cOre: "ore", cStr1: "str1", cSoglia: "soglia", cStr2: "str2", cStrNotte: "strNotte", cStrFest: "strFest", cNotte: "notte", cFest: "fest", cDom: "dom", cSupp: "supp", cNotteDa: "notteDa", cNotteA: "notteA" };
        if (id === "cPaga") { aggiornaCampo(d => { const c = conIn(d, "personalizzato"), v = numIt(val()); if (v == null || v <= 0) { delete c.paga; if (c === contrattoDel(d, iso(new Date()))) delete d.imp.paga; } /* la paga di riserva si toglie solo svuotando il contratto in vigore */ else { c.paga = Math.round(v * 100) / 100; if (c === contrattoDel(d, iso(new Date()))) d.imp = Object.assign({}, d.imp, { paga: c.paga }); } }); return; }
        if (id === "cPatr") { aggiornaCampo(d => { const c = conIn(d, "personalizzato"), v = val(); c.patrono = v ? v.slice(3, 5) + "-" + v.slice(0, 2) : ""; }); return; }
        if (CAMPI[id]) { aggiornaCampo(d => { const c = conIn(d, "personalizzato"), v = val(); c[CAMPI[id]] = id === "cNotteDa" || id === "cNotteA" ? (v || "00:00") : id === "cOre" ? (numIt(v) || 24) : (parseInt(v, 10) || 0); }); return; }
        if (id === "tuPr") { aggiornaCampo(d => { const t = Object.assign({}, d.turni[sel]), v = numIt(val()); if (v == null || v > 24) delete t.pr; else t.pr = Math.round(v * 60); d.turni[sel] = t; }); return; }
        if (id === "tuMan") { aggiornaCampo(d => { const t = Object.assign({}, d.turni[sel]), v = numIt(val()); if (!v) delete t.mance; else t.mance = Math.round(v * 100) / 100; d.turni[sel] = t; }); return; }
        if (!["tuDa", "tuA", "tuDa2", "tuA2", "tuP", "tuN"].includes(id)) return;
        aggiornaCampo(d => { const t = Object.assign({}, d.turni[sel]); if (id === "tuDa") t.da = val(); if (id === "tuA") t.a = val(); if (id === "tuDa2") t.da2 = val(); if (id === "tuA2") t.a2 = val(); if (id === "tuP") t.p = Math.min(600, parseInt(val(), 10) || 0); if (id === "tuN") t.n = val().trim(); d.turni[sel] = t; }); };
      el.onchange = salvaCampo; el._salva = salvaCampo;
      disegna();
    }
  });
})();
