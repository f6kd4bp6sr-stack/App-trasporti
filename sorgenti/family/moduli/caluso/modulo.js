/* Ampliamento «Caluso» (sezione 🗓️ Per me, 25/12/2026): come si parte da Caluso e come ci si torna, in treno e in bus.
   Spento per tutti: lo accende Regia. Nel codice non c'è scritto a chi serve.
   · Treni: orario ufficiale Trenitalia «Regionale digitale Piemonte - Valle d'Aosta», quadro 113, valido dal 13/12/2026 al 12/6/2027 (aggiornato al 12/12/2026).
     Tre coincidenze che il quadro 113 non stampa vengono dal quadro 11 (Torino-Milano): 2012 per l'11314 e, nei festivi, 2031 per l'11373 e 2039 per l'11380. Circolano tutti i giorni.
     Copiato qui a mano e ricontrollato: a Caluso fermano solo questi treni (i Regionali Veloci no). Fuori da quelle date il modulo non mostra treni.
   · Bus GTT: muoviti/caluso.json, preparato ogni settimana dal GTFS ufficiale (sorgenti/vicino/caluso.py), giorno per giorno.
   Sono orari programmati: ritardi, scioperi e lavori non si vedono, e la pagina lo dice. Le scelte (verso e dove) restano su questo telefono. */
(function () {
  const ID = "caluso", MEM = "fm-caluso-v1", VALE = ["2026-12-13", "2027-06-12"];
  const QUI = (() => { try { return String(document.currentScript.src || "").replace(/[^/]*$/, ""); } catch (e) { return ""; } })();
  /* giorni: T tutti · L lavorativi (lunedì-sabato) · A lavorativi escluso il sabato · F festivi · S il sabato, sospeso 26/12 e 1/5 · una data: solo quel giorno
     [numero, giorni, orari nelle fermate di GIU (o SU), coincidenza a Chivasso, giorni della coincidenza, altro] */
  const GIU = ["Ivrea", "Strambino", "Mercenasco", "Candia Canavese", "Caluso", "Rodallo", "Montanaro", "Chivasso"], SU = GIU.slice().reverse();
  /* verso Chivasso; coincidenza = [parte da Chivasso, Torino Porta Susa, Torino Porta Nuova] */
  const VERSO_CHIVASSO = [
    ["11304", "F", "06.15 06.22 - - 06.31 - 06.39 06.45", "07.10 07.25 07.35"], ["11310", "L", "06.15 06.22 - - 06.31 - 06.39 06.45", "07.10 07.25 07.35"],
    ["11314", "A", "06.50 06.57 07.01 07.05 07.09 07.13 07.19 07.26", "07.42 07.54 08.11"],
    ["11390", "F", "07.50 08.02 08.06 08.13 08.19 08.24 08.32 08.37", "08.42 08.54 09.11"], ["11316", "L", "07.50 08.02 08.06 08.13 08.19 08.24 08.32 08.37", "08.42 08.54 09.11"],
    ["11318", "A", "08.50 09.02 09.06 09.13 09.19 09.24 09.32 09.37", "09.42 09.54 10.11"], ["11324", "L", "11.50 12.02 12.06 12.13 12.19 12.24 12.32 12.37", "12.42 12.54 13.11"],
    ["11326", "T", "12.50 13.02 13.06 13.13 13.19 13.24 13.32 13.37", "13.42 13.54 14.11"], ["11328", "L", "13.50 14.02 14.06 14.13 14.19 14.24 14.32 14.37", "15.00 15.15 15.25"],
    ["11300", "F", "14.50 14.57 15.01 15.08 15.14 15.18 15.24 15.31", "15.42 15.54 16.11"], ["11330", "L", "14.55 15.02 15.06 15.13 15.19 15.24 15.32 15.37", "15.42 15.54 16.11"],
    ["11332", "A", "15.50 16.02 16.06 16.13 16.19 16.24 16.32 16.37", "16.42 16.54 17.11"], ["11334", "A", "16.50 17.02 17.06 17.13 17.19 17.24 17.32 17.37", "17.42 17.54 18.11"],
    ["94256", "2027-02-07", "17.48 17.56 18.00 18.08 18.15 18.21 18.32 18.37", "18.58 19.14 19.25", "T", "diretto"], ["11336", "L", "17.50 18.02 18.06 18.13 18.19 18.24 18.32 18.37", "18.42 18.54 19.11"],
    ["11338", "T", "18.50 19.02 19.06 19.13 19.19 19.24 19.32 19.37", "19.42 19.54 20.11", "T", "attesa"], ["11340", "A", "19.50 20.02 20.06 20.13 20.19 20.24 20.32 20.37", "20.42 20.54 21.11"],
    ["11342", "A", "20.50 21.02 21.06 21.13 21.19 21.24 21.32 21.37", "21.42 21.54 22.11"], ["11362", "S", "20.50 21.02 21.06 21.13 21.19 21.24 21.32 21.37", "21.42 21.54 22.11"],
    ["11382", "F", "20.50 21.02 21.06 21.13 21.19 21.24 21.32 21.37", "21.42 21.54 22.11"]];
  /* verso Ivrea; coincidenza = [Torino Porta Nuova, Torino Porta Susa, arrivo a Chivasso] */
  const VERSO_IVREA = [
    ["11351", "T", "05.25 05.31 05.37 05.42 05.47 05.51 05.56 06.04", ""], ["11352", "L", "06.52 07.02 07.14 07.19 07.24 07.28 07.32 07.39", "- 06.05 06.33"],
    ["11354", "A", "07.27 07.32 07.37 07.42 07.52 07.57 08.01 08.08", "- 06.43 07.09"], ["11356", "T", "08.23 08.33 08.39 08.43 08.52 08.56 09.01 09.08", "07.25 07.34 07.48"],
    ["11365", "A", "12.23 12.33 12.39 12.43 12.52 12.56 13.01 13.08", "11.25 11.34 11.48"], ["11388", "F", "12.23 12.33 12.39 12.43 12.52 12.56 13.01 13.08", "11.25 11.34 11.48"],
    ["11366", "L", "13.23 13.33 13.39 13.43 13.52 13.56 14.01 14.08", "12.25 12.34 12.48"], ["11368", "L", "14.23 14.33 14.42 14.47 14.51 14.54 15.03 15.11", "13.25 13.34 13.48"],
    ["11370", "A", "15.23 15.33 15.39 15.43 15.52 15.56 16.01 16.08", "14.25 14.34 14.48"], ["11373", "L", "16.23 16.33 16.39 16.43 16.52 16.56 17.01 17.08", "- 15.05 15.33"], ["11373", "F", "16.23 16.33 16.39 16.43 16.52 16.56 17.01 17.08", "14.54 15.05 15.18", "T", "dopo 15:54"],
    ["11374", "A", "17.23 17.33 17.39 17.43 17.52 17.56 18.01 18.08", "16.25 16.34 16.48"], ["11376", "T", "18.23 18.33 18.39 18.43 18.52 18.56 19.01 19.08", "17.35 17.43 18.03"],
    ["11378", "L", "19.23 19.33 19.39 19.43 19.52 19.56 20.01 20.08", "18.25 18.34 18.48"], ["11380", "L", "20.23 20.33 20.39 20.43 20.52 20.56 21.01 21.08", "- 19.43 20.11", "T", "attesa"], ["11380", "F", "20.23 20.33 20.39 20.43 20.52 20.56 21.01 21.08", "18.54 19.05 19.18", "T", "attesa dopo 19:54"],
    ["11383", "A", "21.23 21.33 21.39 21.43 21.52 21.56 22.01 22.08", "20.25 20.34 20.48", "T", "attesa"]];

  const esc = t => FM.esc(t == null ? "" : String(t)), due = n => String(n).padStart(2, "0");
  const min = t => t && t !== "-" ? +t.slice(0, 2) * 60 + +t.slice(3) : null, ore = m => due(Math.floor(m / 60) % 24) + ":" + due(m % 60);
  const iso = d => d.getFullYear() + "-" + due(d.getMonth() + 1) + "-" + due(d.getDate()), data = s => new Date(s + "T12:00:00");
  const piu = (s, n) => { const d = data(s); d.setDate(d.getDate() + n); return iso(d); };
  const GG = ["domenica", "lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato"], MM = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"];
  const lungo = s => { const d = data(s); return GG[d.getDay()] + " " + d.getDate() + " " + MM[d.getMonth()]; };
  function pasqua(a) { const g = a % 19, c = Math.floor(a / 100), h = (c - Math.floor(c / 4) - Math.floor((8 * c + 13) / 25) + 19 * g + 15) % 30, i = h - Math.floor(h / 28) * (1 - Math.floor(29 / (h + 1)) * Math.floor((21 - g) / 11)), j = (a + Math.floor(a / 4) + i + 2 - c + Math.floor(c / 4)) % 7, l = i - j, m = 3 + Math.floor((l + 40) / 44); return a + "-" + due(m) + "-" + due(l + 28 - 31 * Math.floor(m / 4)); }
  const festivo = s => data(s).getDay() === 0 || ["01-01", "01-06", "04-25", "05-01", "06-02", "08-15", "10-04", "11-01", "12-08", "12-25", "12-26"].includes(s.slice(5)) || piu(pasqua(+s.slice(0, 4)), 1) === s;
  const corre = (g, s) => g === "T" ? true : g === "F" ? festivo(s) : g === "L" ? !festivo(s) : g === "A" ? !festivo(s) && data(s).getDay() !== 6 : g === "S" ? data(s).getDay() === 6 && !["12-26", "05-01"].includes(s.slice(5)) : g === s;
  const treniValidi = s => s >= VALE[0] && s <= VALE[1];

  /* ---------- bus: dal file preparato ogni settimana; sul telefono resta l'ultima copia ---------- */
  let M = { verso: "da", dove: "torino", bus: null };
  try { const v = JSON.parse(localStorage.getItem(MEM) || "null"); if (v && typeof v === "object") M = Object.assign(M, v); } catch (e) {}
  const DOVE = [["torino", "Torino"], ["chivasso", "Chivasso"], ["ivrea", "Ivrea"], ["bus", "Tutti i bus"]];
  if (!["da", "a"].includes(M.verso)) M.verso = "da"; if (!DOVE.some(x => x[0] === M.dove)) M.dove = "torino";
  const buono = j => j && /^\d{4}-\d\d-\d\d$/.test(j.da) && Array.isArray(j.corse) && j.corse.length && j.corse.every(c => Array.isArray(c) && Array.isArray(c[2]) && c[2].every(f => Array.isArray(f) && typeof f[1] === "number") && /^[01]+$/.test(c[3]));
  if (!buono(M.bus)) M.bus = null;
  const salva = () => { try { localStorage.setItem(MEM, JSON.stringify(M)); } catch (e) {} };
  let letto = 0, errBus = "";
  async function aggiorna(forza) { if (!forza && Date.now() - letto < 6 * 36e5) return; const ctl = new AbortController(), t = setTimeout(() => ctl.abort(), 10000);
    try { const r = await fetch(QUI + "../../muoviti/caluso.json", { cache: "no-store", signal: ctl.signal }); if (!r.ok) throw new Error("risposta " + r.status); const j = await r.json(); if (!buono(j)) throw new Error("file non valido"); M.bus = j; letto = Date.now(); errBus = ""; salva(); }
    catch (e) { errBus = "non letti"; if (forza) throw new Error("orari dei bus non aggiornati: forse manca la rete"); } finally { clearTimeout(t); disegna(); } }
  const giornoBus = s => M.bus ? Math.round((data(s) - data(M.bus.da)) / 864e5) : -1;
  const busCopre = s => { const n = giornoBus(s); return n >= 0 && n < M.bus.corse[0][3].length; };

  /* ---------- le corse di un giorno: { t: "treno"|"bus", p: parte, a: arriva, … } ---------- */
  function corse(s, verso, dove) { const out = [];
    if (dove !== "bus" && treniValidi(s)) { const giu = verso === "da" ? dove !== "ivrea" : dove === "ivrea", F = giu ? GIU : SU;
      (giu ? VERSO_CHIVASSO : VERSO_IVREA).forEach(([num, g, o, c, cg, altro]) => { if (!corre(g, s)) return; const O = o.split(" ").map(min), C = c && corre(cg || "T", s) ? c.split(" ").map(min) : null, cal = O[F.indexOf("Caluso")];
        const x = { t: "treno", k: num, num, altro, ferm: F.map((n, i) => [n, O[i], n === "Caluso"]).filter(f => f[1] != null), fine: O[O.length - 1] };
        if (dove === "torino") { if (!C) return; if (verso === "da") Object.assign(x, { p: cal, a: C[2], da: "Caluso", al: "Torino Porta Nuova", cambio: [x.fine, C[0]], poi: [["Torino Porta Susa", C[1]], ["Torino Porta Nuova", C[2]]] });
          else { const p = C[0] == null ? C[1] : C[0]; Object.assign(x, { p, a: cal, da: C[0] == null ? "Torino Porta Susa" : "Torino Porta Nuova", al: "Caluso", cambio: [C[2], O[0]], prima: [["Torino Porta Nuova", C[0]], ["Torino Porta Susa", C[1]]].filter(f => f[1] != null) }); } }
        else if (verso === "da") Object.assign(x, { p: cal, a: x.fine, da: "Caluso", al: F[F.length - 1] }); else Object.assign(x, { p: O[0], a: cal, da: F[0], al: "Caluso" });
        out.push(x); }); }
    if (dove !== "torino" && busCopre(s)) { const n = giornoBus(s);
      M.bus.corse.forEach(([lin, , f, giorni], k) => { if (giorni[n] !== "1") return; const vuole = i => !f[i][2] && (dove === "bus" || f[i][0].toLowerCase().startsWith(dove)), primo = f.findIndex(y => y[2]); let ult = -1; f.forEach((y, i) => { if (y[2]) ult = i; });
        let i0, i1; if (verso === "da") { i0 = primo; i1 = -1; f.forEach((y, i) => { if (i > primo && vuole(i)) i1 = i; }); /* l'ultima fermata del paese: la prima è spesso in periferia */ } else { i0 = f.findIndex((y, i) => i < ult && vuole(i)); i1 = i0 < 0 ? -1 : ult; }
        if (i0 < 0 || i1 < 0) return; const paesi = [...new Set((verso === "da" ? f.slice(i0) : f.slice(0, i1)).filter(y => !y[2]).map(y => y[0].split(",")[0]))];
        out.push({ t: "bus", k: "b" + lin + "-" + f[0][1] + "-" + k, num: lin, p: f[i0][1], a: f[i1][1], da: f[i0][0], al: f[i1][0], paesi, ferm: f.slice(verso === "da" ? i0 : 0, verso === "da" ? f.length : ult + 1).map(y => [y[0], y[1], !!y[2]]) }); }); }
    return out.sort((x, y) => x.p - y.p || x.a - y.a); }

  /* ---------- pagina ---------- */
  function stile() { if (document.getElementById("clStile")) return; const st = document.createElement("style"); st.id = "clStile"; st.textContent = `
.cl-seg{display:flex;gap:4px;padding:4px;border-radius:12px;background:color-mix(in srgb,var(--fm-ink,#1c1c1e) 9%,transparent);margin:0 0 8px}
.fm .cl-seg button{flex:1 1 auto;min-width:0;min-height:44px;border:0;border-radius:9px;background:none;color:var(--fm-ink,#1c1c1e);font:inherit;font-size:14px;font-weight:600;padding:4px 6px;margin:0;box-shadow:none}
.fm .cl-seg button.on{font-weight:800;background:var(--fm-bg,#fff);box-shadow:0 1px 4px rgba(0,0,0,.28)}
.fm .cl-g{display:flex;align-items:center;gap:6px}.fm .cl-g b{flex:1;text-align:center;font-size:16px}.fm .cl-g b:first-letter{text-transform:uppercase}
.fm .cl-g button{min-width:44px;min-height:44px;border:0;border-radius:10px;background:color-mix(in srgb,var(--fm-ink,#1c1c1e) 9%,transparent);color:var(--fm-ink,#1c1c1e);font:inherit;font-size:18px;margin:0;padding:0 10px}.fm .cl-g button:disabled{opacity:.35}
.fm .cl-v{border:0;border-top:1px solid var(--fm-line,#e3e3e8);border-radius:0;background:none;box-shadow:none;margin:0;padding:0}.fm .cl-v:first-of-type{border-top:0}.fm .cl-v>summary::after,.fm .cl-v[open]>summary::after{content:none}
.fm .cl-v>summary{display:grid;grid-template-columns:auto 1fr auto;gap:2px 10px;align-items:baseline;list-style:none;padding-left:0;padding-right:0;color:var(--fm-ink,#1c1c1e)}.fm .cl-v>summary::-webkit-details-marker{display:none}
.cl-o{font-size:20px;font-weight:800;font-variant-numeric:tabular-nums}.cl-a{font-size:15px;font-weight:600;font-variant-numeric:tabular-nums}.cl-q{font-size:13px;font-weight:700;white-space:nowrap}
.cl-s{grid-column:1/-1;font-size:13.5px;color:var(--fm-mut,#5a5a60);overflow-wrap:anywhere}
.cl-f{list-style:none;margin:0 0 8px;padding:0 0 0 4px;font-size:14.5px;color:var(--fm-ink,#1c1c1e)}.cl-f li{display:flex;gap:10px;padding:2px 0 2px 12px;border-left:3px solid color-mix(in srgb,var(--fm-ink,#1c1c1e) 30%,transparent)}.cl-f li.qui{font-weight:800}.cl-f li.cb{border-left-style:dashed;color:var(--fm-mut,#5a5a60)}.cl-f time{min-width:46px;font-variant-numeric:tabular-nums}.cl-p time{min-width:70px;font-weight:700}
/* 25/12/2026, pagina più compatta: il viaggio, i prezzi e i passi sono disegnati (testo vero, non dentro le figure: si ingrandisce e si legge ad alta voce) */
.fm #clCmd .cl-seg{margin:0 0 6px}.fm #clCorpo .card p{margin:4px 0 0}
.cl-d{display:block;width:100%;height:100%;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}.cl-d .p{fill:color-mix(in srgb,var(--cl-c) 45%,transparent)}.cl-d .c{stroke:var(--cl-c)}
#clCmd,#clCorpo{--cl-c:var(--c,var(--a,var(--or,#ff7a33)))}
.fm .cl-v.pross{border:0}.fm .cl-v.pross>summary{display:block;padding:0 0 6px}.cl-su{display:flex;justify-content:space-between;align-items:center;gap:8px;font-size:14px;font-weight:700}.cl-su b{font-size:15px;padding:3px 10px;border-radius:99px;background:color-mix(in srgb,var(--cl-c) 22%,transparent);white-space:nowrap}
.cl-via{display:flex;align-items:flex-start;margin:4px 0 0}.cl-n{flex:0 1 auto;min-width:min-content;max-width:112px;text-align:center;font-size:13px;line-height:1.25;overflow-wrap:anywhere}.cl-n:first-child{text-align:left}.cl-n:last-child{text-align:right}.cl-n b{display:block;font-size:23px;line-height:28px;font-weight:800;font-variant-numeric:tabular-nums;white-space:nowrap}.cl-n b.cl-ca{font-size:15px}.cl-n:nth-child(3):not(:last-child){flex:0 1 70px}
.cl-l{flex:1 1 38px;min-width:36px;text-align:center;font-size:12.5px;font-weight:600;padding:0 3px;color:var(--fm-mut,#5a5a60);white-space:nowrap}.cl-l i{display:block;height:28px;border-bottom:3px solid var(--cl-c);margin:0 0 3px;color:var(--fm-ink,#1c1c1e)}.cl-l svg{width:100%;max-width:44px;height:26px;margin:0 auto}@media(max-width:350px){.cl-n b{font-size:19px}.cl-n{font-size:12.5px}.fm .cl-v:not(.pross)>summary{column-gap:7px}.cl-m,.cl-q{font-size:12px}}
.fm .cl-v:not(.pross)>summary{grid-template-columns:auto auto 1fr auto;min-height:44px;align-content:center;padding-top:4px;padding-bottom:4px}.cl-m{font-size:13px;color:var(--fm-mut,#5a5a60);min-width:0}
.cl-li{display:grid;grid-template-columns:repeat(5,1fr);text-align:center;font-size:13px;line-height:1.2;margin:4px -6px 0}.cl-li>div{min-width:0}.cl-li i{display:block;width:34px;height:28px;margin:0 auto 2px}.cl-li u{display:block;height:14px;margin:0 0 5px;background:linear-gradient(var(--cl-c),var(--cl-c)) 0 50%/100% 4px no-repeat;position:relative}.cl-li div:first-child u{background-size:51% 4px;background-position:100% 50%}.cl-li div:last-child u{background-size:50% 4px}
.cl-li u::after{content:"";position:absolute;left:50%;top:0;width:8px;height:8px;margin-left:-7px;border:3px solid var(--cl-c);border-radius:50%;background:var(--fm-bg,#fff);box-sizing:content-box}.cl-li .qui u::after{background:var(--cl-c)}.cl-li b{display:block;font-size:16px;line-height:20px;margin-bottom:1px;white-space:nowrap;font-variant-numeric:tabular-nums}.cl-li .qui{font-weight:700}
.cl-3{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin:6px 0 0;font-size:13px;line-height:1.3;text-align:center}.cl-3>div{min-width:0;padding:6px 5px;border-radius:12px;background:color-mix(in srgb,var(--fm-ink,#1c1c1e) 6%,transparent);color:var(--fm-ink,#1c1c1e)}.cl-3 i{display:block;width:48px;height:36px;margin:0 auto 2px}.cl-3 b{display:block;font-size:14px}
.cl-r{display:flex;flex-wrap:wrap;gap:1px 12px;margin:6px 0 0;font-size:14.5px;color:var(--fm-ink,#1c1c1e)}.cl-r b{white-space:nowrap}
.cl-2{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin:6px 0 0}.fm .cl-2 a.cl-t{margin:0;font-size:14px;line-height:1.25}.cl-az{display:flex;flex-wrap:wrap;gap:0 6px}.fm .cl-az button{flex:1 1 auto;width:auto;min-height:44px;padding:4px 6px;font-size:15px;white-space:nowrap}.cl-t small{display:block;font-weight:500;font-size:12.5px}
.fm #clCorpo .card .cl-fo{display:flex;flex-wrap:wrap;align-items:center;gap:12px;margin:0 0 6px;font-size:14px;color:var(--fm-mut,#5a5a60)}.fm #clCorpo .card>.cl-fo:last-child{margin-bottom:-8px}.fm .cl-fo a{display:inline-flex;align-items:center;min-height:44px;margin:-6px 0;color:var(--fm-ink,#1c1c1e);font-weight:600;text-decoration:underline;text-underline-offset:3px}
.cl-b{margin:5px 0 0;font-size:14px;color:var(--fm-ink,#1c1c1e)}.fm .cl-b .mut{margin:0}.cl-b>span{display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap}.cl-b i{display:block;height:8px;border-radius:99px;margin:4px 0 0;background:color-mix(in srgb,var(--fm-ink,#1c1c1e) 14%,transparent);overflow:hidden}.cl-b em{display:block;height:100%;border-radius:99px;background:var(--cl-c)}
.fm a.cl-t{display:flex;align-items:center;justify-content:center;min-height:46px;border-radius:12px;background:color-mix(in srgb,var(--fm-ink,#1c1c1e) 9%,transparent);color:var(--fm-ink,#1c1c1e);font-weight:700;text-decoration:none;margin:6px 0 0;padding:4px 10px;text-align:center}.fm a.cl-t:has(small){flex-direction:column}`; document.head.appendChild(st); }
  const via = (u, t) => `<a class="cl-t" target="_blank" rel="noopener" href="${u}">${t}</a>`, voci = V => V.map(([a, b]) => `<li><time>${a}</time><span>${b}</span></li>`).join("");
  /* prezzi: tariffa 39/13 di Trenitalia (dal 15/9/2026) con i chilometri dei quadri 11 e 113 (43 Porta Nuova, 37 Porta Susa, 14 Chivasso, 19 Ivrea); prontuario GTT dal 1/7/2026; Formula 41/13, 6 zone (U vale due, poi A B C D) */
  const TAR = "https://www.trenitalia.com/content/dam/trenitalia/allegati/info/condizioni-generali-di-trasporto/parte-iii-trasporto-regionale/";
  const fig = d => `<svg class="cl-d" viewBox="0 0 48 32" aria-hidden="true">${d}</svg>`;
  const FIG = {
    treno: fig('<path class="p" d="M3 7h30c7 0 11 6 12 13v3H3z"/><path d="M8 11h6v5H8zM18 11h6v5h-6zM28 11h5c3 0 5 3 6 5H28z"/><circle cx="11" cy="26" r="2.5"/><circle cx="36" cy="26" r="2.5"/><path d="M1 30.5h46"/>'),
    bus: fig('<rect class="p" x="4" y="5" width="40" height="19" rx="4"/><path d="M8 9h8v6H8zM19 9h8v6h-8zM30 9h10v6H30z"/><circle cx="13" cy="25" r="3.5"/><circle cx="35" cy="25" r="3.5"/><path d="M1 30.5h46"/>'),
    monti: fig('<path class="p" d="M3 28 17 7l9 13 6-8 13 16z"/><path d="m13 13 4 3 3-3"/>'),
    casa: fig('<path class="p" d="M10 28V15L24 4l14 11v13z"/><path d="M20 28v-8h8v8"/>'),
    cambio: fig('<path class="c" d="M8 11h28m-6-6 6 6-6 6M40 22H12m6-6-6 6 6 6"/>'),
    torre: fig('<path class="p" d="M10 28V16h28v12z"/><path d="M15 16V9h18v7M24 9V4M19 28v-7h10v7"/>'),
    mole: fig('<path class="p" d="M11 28v-9h26v9zM14 19c1-7 5-10 10-11 5 1 9 4 10 11z"/><path d="M24 8V1M18 28v-5M24 28v-5M30 28v-5"/>'),
    carta: fig('<path class="p" d="M5 8h38v5a3 3 0 0 0 0 6v5H5v-5a3 3 0 0 0 0-6z"/><path d="M12 13h12M12 19h8"/><circle class="c" cx="33" cy="16" r="5"/><path class="c" d="M33 13v3l2 1"/>'),
    telefono: fig('<rect class="p" x="15" y="2" width="18" height="28" rx="4"/><path d="M19 8h4v4h-4zM26 8h3v4h-3zM19 15h4v4h-4zM26 15h3v4h-3zM22 26h4"/>'),
    persona: fig('<circle cx="17" cy="11" r="5"/><path class="p" d="M7 29c0-7 4-10 10-10s10 3 10 10z"/><path d="M11 8h12"/><path class="c" d="M33 5h11v9h-6l-4 4v-4h-1z"/>'),
    chiama: fig('<path class="p" d="M10 5h7l3 8-4 3c2 4 5 7 9 9l3-4 8 3v5c-14 3-28-10-26-24z"/><path class="c" d="M29 5c5 1 8 4 9 9M29 11c2 0 3 1 3 3"/>'),
    paesi: fig('<path class="p" d="M4 28V18l7-6 7 6v10zM30 28V18l7-6 7 6v10z"/><path class="c" d="M18 28c3-6 9-2 12-8" stroke-dasharray="3 4"/>')
  };
  const fonti = L => `<p class="cl-fo">${L.length > 1 ? "Fonti:" : "Fonte:"} ${L.map(([u, t]) => `<a target="_blank" rel="noopener" href="${u}">${t}</a>`).join("")}</p>`;
  const COSTI = `<div class="card" id="clCosti"><h3>💶 Biglietti e costi</h3>
      <div class="cl-li" role="group" aria-label="Prezzo del treno da Caluso, solo andata, seconda classe">${[["monti", "Ivrea", "3,30 €"], ["casa", "Caluso", "", 1], ["torre", "Chivasso", "2,60 €"], ["mole", "Porta Susa", "5,10 €"], ["mole", "Porta Nuova", "5,40 €"]].map(([f, n, p, q]) => `<div${q ? ' class="qui"' : ""}><i>${FIG[f]}</i><u></u><b>${p || "sei qui"}</b>${n}</div>`).join("")}</div>
      <p class="mut">Treno da Caluso, solo andata, seconda classe. Li ho calcolati dai chilometri con le tariffe dal 15 settembre 2026: il prezzo esatto lo dà l'app Trenitalia.</p>
      <div class="cl-3"><div><i>${FIG.carta}</i><b>Di carta</b>Si timbra prima di salire. Da lì vale 4 ore.</div><div><i>${FIG.telefono}</i><b>Digitale</b>Si compra fino a 5 minuti prima. Si mostra con un documento.</div><div><i>${FIG.persona}</i><b>Senza</b>Avvisa subito il capotreno: 5 € in più. Se no, multa.</div></div>
      <p class="cl-r"><span>🚌 <b>Bus GTT:</b></span><span>Chivasso <b>2,70 €</b> (2,80 da Foglizzo)</span><span>Ivrea <b>3,30 €</b></span><span>a bordo <b>+ 1 €</b></span></p>
      <p class="cl-r"><span>🎫 <b>Formula Torino, 6 zone:</b></span><span>settimana <b>30,20 €</b></span><span>mese <b>107 €</b></span></p><p class="mut">Le zone le ho contate io: fattele confermare quando lo compri.</p>
      ${fonti([[TAR + "tariffa-39/Tariffa_39_13_Piemonte.pdf", "Trenitalia"], [TAR + "tariffa-41/Tariffa_41_13_Piemonte_Formula_e_Piemonte_Torino_Integrato.pdf", "Formula"], [TAR + "4-Tipologia_tdv-Utilizzo_convalida_validita.pdf", "regole"], ["https://www.gtt.to.it/cms/risorse/intercomunale/prontuario_tariffe_extr_lug_2026.pdf", "GTT"]])}</div>`;
  /* fino a quando valgono: la barra si accorcia fino all'ultimo giorno (piena = da quando l'orario è cominciato) */
  function scadenze() { const giorni = f => Math.round((data(f) - data(oggi())) / 864e5), r = (t, da, f) => { const n = giorni(f), tot = Math.max(1, Math.round((data(f) - data(da)) / 864e5));
      return `<div class="cl-b"><span><b>${n <= 30 ? "⚠️ " : ""}${t}: ${n < 0 ? "scaduti" : n === 0 ? "ultimo giorno" : n === 1 ? "ancora 1 giorno" : "ancora " + n + " giorni"}</b><span class="mut">fino al ${data(f).getDate()}/${data(f).getMonth() + 1}/${f.slice(0, 4)}</span></span><i><em style="width:${Math.max(0, Math.min(100, Math.round(n / tot * 100)))}%"></em></i></div>`; };
    return r("🚆 Orari treni", VALE[0], VALE[1]) + (M.bus ? r("🚌 Orari bus", M.bus.da, piu(M.bus.da, M.bus.corse[0][3].length - 1)) + (giornoBus(oggi()) > 14 ? `<p class="mut">⚠️ La copia dei bus è del ${lungo(M.bus.da)}: serve la rete per rinnovarla.</p>` : "") : ""); }
  const N = () => FM.moduli.novita && FM.moduli.novita.usa, novita = forza => FM.caricaModuli(["novita"]).then(() => N() && N().aggiorna(forza)).finally(disegna);
  let radice = null, giorno = null, tutte = false, timer = 0, firma = "";
  const oggi = () => iso(new Date()), adesso = () => { const d = new Date(); return d.getHours() * 60 + d.getMinutes(); };
  const tra = m => m <= 0 ? "adesso" : m < 60 ? "tra " + m + " min" : "tra " + Math.floor(m / 60) + " h" + (m % 60 ? " " + m % 60 : "");
  const prossima = () => { const s = oggi(), m = adesso(); return corse(s, M.verso, M.dove).find(c => c.p >= m); };
  function riga(c, m, prossimo) { const via = m != null && c.p < m, cb = c.cambio, dir = c.altro === "diretto";
    const bus = c.t === "bus", cambia = cb && !dir, dur = n => n < 60 ? n + " min" : Math.floor(n / 60) + " h" + (n % 60 ? " " + n % 60 : ""), nomeBus = `GTT ${esc(c.num)} · ${esc(M.dove === "bus" ? (M.verso === "da" ? "per " : "da ") + c.paesi.join(", ") : c.da + " → " + c.al)}`;
    const quando = via ? "passato" : m != null && c.p - m < 180 ? tra(c.p - m) : "", corto = n => esc(n.replace("Torino ", ""));
    /* la prossima corsa è disegnata: da dove, dove si cambia, dove si arriva */
    const nodo = (t, n) => `<span class="cl-n"><b>${ore(t)}</b>${corto(n)}</span>`, tratto = n => `<span class="cl-l"><i>${FIG[bus ? "bus" : "treno"]}</i>${dur(n)}</span>`;
    const testa = prossimo ? `<span class="cl-su"><span>${bus ? "🚌 " + nomeBus : m == null ? "Il primo treno" : "Il prossimo treno"}</span>${quando ? `<b>${quando}</b>` : ""}</span><span class="cl-via">${nodo(c.p, c.da)}${cambia ? tratto(cb[0] - c.p) + `<span class="cl-n"><b class="cl-ca">${cb[1] - cb[0]} min</b>cambio a Chivasso</span>` + tratto(c.a - cb[1]) : tratto(c.a - c.p)}${nodo(c.a, c.al)}</span>`
      : `<span class="cl-o">${ore(c.p)}</span><span class="cl-a">→ ${ore(c.a)}</span><span class="cl-m">${bus ? "" : (M.dove === "torino" ? "" : "🚆 ") + (cambia ? `cambio ${cb[1] - cb[0]} min` : dir ? "senza cambio" : dur(c.a - c.p))}</span><span class="cl-q">${quando}</span>${bus ? `<span class="cl-s">🚌 ${nomeBus}</span>` : ""}`;
    const el = (n, t, q) => `<li${q ? ' class="qui"' : ""}><time>${ore(t)}</time><span>${esc(n)}</span></li>`, stop = c.ferm.map(f => el(...f)), scambio = cb && !dir ? `<li class="cb"><time></time><span>cambio treno a Chivasso</span></li>` : "";
    const pre = (c.prima || []).map(f => el(...f)).join("") + (c.prima ? el("Chivasso, arrivo", cb[0]) + scambio : ""), dopo = c.poi ? scambio + el("Chivasso, partenza", cb[1]) + c.poi.map(f => el(...f)).join("") : "";
    return `<details class="cl-v${via ? " via" : ""}${prossimo ? " pross" : ""}" data-k="${esc(c.k)}" data-o="${ore(c.p)}→${ore(c.a)}"><summary>${testa}</summary>${bus ? "" : `<p class="mut">Regionale ${esc(c.num)}, tutte le fermate</p>`}<ul class="cl-f">${pre}${stop.join("")}${dopo}</ul>${cb && !dir && M.verso === "da" && cb[1] - cb[0] <= 5 ? `<p class="mut">Cambio stretto: solo ${cb[1] - cb[0]} minuti. Se lo perdi, da Chivasso ci sono altri treni per Torino.</p>` : ""}${/dopo/.test(c.altro) && cb ? `<p class="mut">Si può partire anche alle ${c.altro.slice(-5)} da Porta Nuova, ma restano solo 5 minuti per cambiare.</p>` : ""}${/attesa/.test(c.altro) ? `<p class="mut">Può partire dal capolinea fino a 10 minuti dopo, per aspettare una coincidenza.</p>` : ""}</details>`; }
  function disegna() { const el = radice; if (!el || !el.isConnected) return; const s0 = oggi(); if (!giorno || giorno < s0) giorno = s0;
    const s = giorno, m = s === s0 ? adesso() : null, C = corse(s, M.verso, M.dove), avanti = m == null ? C : C.filter(c => c.p >= m), mostro = tutte ? C : avanti.slice(0, 5), nd = (DOVE.find(x => x[0] === M.dove) || [])[1];
    const treni = M.dove !== "bus", bus = M.dove !== "torino", avvisi = [];
    if (treni && !treniValidi(s)) avvisi.push("L'orario dei treni che ho vale fino al 12 giugno 2027: per questo giorno guarda il sito di Trenitalia."); /* prima del 13/12/2026 non si può andare: si parte da oggi */
    if (bus && !busCopre(s)) avvisi.push(M.bus ? "Per questo giorno non ho ancora gli orari dei bus." : errBus ? "Non riesco a leggere gli orari dei bus: forse manca la rete." : "Carico gli orari dei bus…");
    const vuoto = !C.length ? avvisi.length ? "" : `<p class="mut">${M.dove === "bus" ? "Nessun bus GTT" : "Nessuna corsa"} in questo giorno${festivo(s) && bus ? ": la domenica e nei festivi i bus GTT a Caluso di solito non ci sono" : ""}.</p>` : !mostro.length ? `<p class="mut">Per oggi non ci sono altre corse.</p><button class="w alt" data-a="dopo">Guarda domani</button>` : "";
    /* i comandi restano gli stessi tasti (si aggiornano sul posto): toccando «›» più volte in fretta non si perde nessun tocco */
    if (!el.querySelector("#clCmd")) el.innerHTML = `<div class="card" id="clCmd"><div class="cl-seg" role="group" aria-label="Verso"><button data-verso="da">Parto da Caluso</button><button data-verso="a">Torno a Caluso</button></div>
      <div class="cl-seg" role="group" aria-label="Dove">${DOVE.map(([k, n]) => `<button data-dove="${k}">${n}</button>`).join("")}</div>
      <div class="cl-g"><button data-a="prima" aria-label="Giorno prima">‹</button><b aria-live="polite"></b><button data-a="dopo" aria-label="Giorno dopo">›</button></div></div><div id="clCorpo"></div>`;
    el.querySelectorAll("[data-verso],[data-dove]").forEach(b => { const on = b.dataset.verso ? b.dataset.verso === M.verso : b.dataset.dove === M.dove; b.classList.toggle("on", on); b.setAttribute("aria-pressed", on); });
    el.querySelector('[data-a="prima"]').disabled = s <= s0; const gb = el.querySelector(".cl-g b"), gt = (s === s0 ? "oggi, " : s === piu(s0, 1) ? "domani, " : "") + lungo(s); if (gb.textContent !== gt) gb.textContent = gt;
    const html = `<div class="card" id="clLista"><h3>${M.dove === "bus" ? (M.verso === "da" ? "Bus da Caluso" : "Bus per Caluso") : M.verso === "da" ? "Da Caluso a " + nd : "Da " + nd + " a Caluso"}</h3>${avvisi.map(a => `<p class="mut" role="status">⚠️ ${a}</p>`).join("")}${vuoto}${mostro.map((c, i) => riga(c, m, !tutte && !i)).join("")}
      <div class="cl-az">${C.length > avanti.slice(0, 5).length ? `<button class="w alt" data-a="tutte">${tutte ? "Mostra solo le prossime" : "Tutta la giornata (" + C.length + ")"}</button>` : ""}${M.dove === "torino" && window.FM_VAI ? `<button class="w alt" data-apre data-a="mezzi">🚌 Mezzi a Porta Susa</button>` : ""}</div>
      ${M.dove === "torino" ? `<p class="mut">Tocca una corsa per le fermate. Di solito si cambia a Chivasso: se perdi la coincidenza, da lì ci sono altri treni.</p>` : ""}</div>
      ${N() ? N().carta("caluso") : ""}
      <div class="card" id="clChiama"><h3>📞 Provibus, il bus a chiamata</h3><div class="cl-3"><div><i>${FIG.chiama}</i><b>1. Chiama</b>meglio almeno il giorno prima</div><div><i>${FIG.bus}</i><b>2. Accordati</b>giorno, ora e prezzo te li dicono loro</div><div><i>${FIG.paesi}</i><b>3. Parti</b>Caluso e paesi vicini</div></div>
        <div class="cl-2"><a class="cl-t" href="tel:800913291"><small>Prenota</small>800 913 291</a><a class="cl-t" href="tel:0125713913"><small>Rezza Viaggi</small>0125 713913</a></div><p class="mut">Orari e prezzi online non li abbiamo trovati.</p>${fonti([["https://www.extrato.it/wp-content/uploads/2026/04/Locandina-Provibus-di-Caluso-dal-01-04-2026.pdf", "locandina Extra.To"]])}</div>
      ${COSTI}
      <div class="card" id="clPrima"><h3>🧭 Prima di partire</h3><p>Questi sono orari programmati: ritardi, scioperi e lavori non si vedono qui.</p>
        <div class="cl-2">${via("https://www.trenitalia.com/it/informazioni/Infomobilita.html", "Treni: ritardi e scioperi")}${via("https://www.trenitalia.com/it/regionale/piemonte/treni-garantiti-piemonte.html", "Treni garantiti se c'è sciopero")}${via("https://www.rfi.it/it/stazioni/caluso.html", "Stazione di Caluso (RFI)")}${via("https://www.gtt.to.it/cms/percorari/extraurbano?view=palina&amp;bacino=E&amp;palina=17939&amp;realtime=true", "Bus GTT, fermata via Montello")}</div>
        ${scadenze()}${fonti([["https://www.trenitalia.com/content/dam/trenitalia/allegati/info/orario-digitale/orari-regionali/Regionale_Piemonte_Valle_D_Aosta.pdf", "orario Trenitalia (quadri 11 e 113)"]])}
</div>`;
    const corpo = el.querySelector("#clCorpo"); if (html === firma && corpo.firstChild) return; firma = html; const ap = [...el.querySelectorAll("details[open]")].map(d => d.dataset.k); corpo.innerHTML = html;
    el.querySelectorAll("details").forEach(d => { if (ap.includes(d.dataset.k)) d.open = true; }); }
  const cambia = o => { Object.assign(M, o); tutte = false; salva(); disegna(); };
  FM.registra({ id: ID, nome: "Caluso", icona: "🚆",
    riassunto() { const c = prossima(), nd = M.dove === "bus" ? "bus" : (DOVE.find(x => x[0] === M.dove) || [])[1]; return c ? (M.dove === "bus" ? "prossimo bus " : M.verso === "da" ? "per " + nd + " " : "da " + nd + " ") + ore(c.p) : "treni e bus"; },
    aggiorna: forza => Promise.all([aggiorna(forza), novita(forza)]), apertura() { aggiorna(false); novita(false); },
    tasti() { const c = prossima(); return { lab: "Caluso: tasti per la prossima corsa, il verso, domani e il bus a chiamata", titolo: M.verso === "da" ? "si parte da Caluso" : "si torna a Caluso",
      tes: [[c && c.t === "bus" ? "🚌" : "🚆", "prossimo", c ? ore(c.p) : "niente oggi", "lista", "salta"], ["🔁", "inverti", M.verso === "da" ? "torno" : "parto", "inverti", "gira"], ["📅", "domani", "orari", "domani", "batte"], ["📞", "Provibus", "a chiamata", "chiama", "dondola"]] }; },
    azione(a) { const vai = q => { const x = radice && radice.querySelector(q); if (x) x.scrollIntoView({ behavior: "smooth", block: "start" }); };
      if (a === "inverti") cambia({ verso: M.verso === "da" ? "a" : "da" }); else if (a === "domani") { giorno = piu(oggi(), 1); tutte = true; disegna(); vai("#clLista"); } else if (a === "lista") { giorno = oggi(); tutte = false; disegna(); vai("#clLista"); } else if (a === "chiama") vai("#clChiama"); },
    prova: { corse, corre, festivo, treni: () => ({ GIU, SU, VERSO_CHIVASSO, VERSO_IVREA }), memoria: () => M },
    pagina(el) { stile(); radice = el; firma = ""; giorno = oggi(); tutte = false; clearInterval(timer);
      el.onclick = e => { const b = e.target.closest("button"); if (!b) return; if (b.dataset.verso) return cambia({ verso: b.dataset.verso }); if (b.dataset.dove) return cambia({ dove: b.dataset.dove });
        if (b.dataset.a === "mezzi") FM_VAI.cerca("Porta Susa"); else if (b.dataset.a === "tutte") { tutte = !tutte; disegna(); } else if (b.dataset.a === "prima" || b.dataset.a === "dopo") { giorno = piu(giorno, b.dataset.a === "dopo" ? 1 : -1); tutte = false; disegna(); } };
      disegna(); aggiorna(false); novita(false); timer = setInterval(() => { if (!el.isConnected || radice !== el) { clearInterval(timer); return; } if (!document.hidden) disegna(); }, 20000); }
  });
})();
