/* 🚍 Dove sono i mezzi adesso (22/12/2026). Due cose: la PROVA in Regia → Collegamenti (dice se questo iPhone riceve le posizioni e da chi) e,
   dal 23/12/2026, i MEZZI SULLA MAPPA (segui, più sotto): quelli delle linee delle fermate in elenco, finché la mappa è sullo schermo.
   Due fonti pubbliche:
   · «Muoversi a Torino» (5T): un collegamento che resta aperto (MQTT 3.1.1 dentro un WebSocket) e manda la posizione di ogni mezzo.
     Non è documentato e non ha una licenza dichiarata: può cambiare senza avviso. Indirizzo e formato sono stati controllati a dicembre 2026
     sul codice dell'app libera BusTO (MQTTMatoClient.kt): argomento «/linea/vettura» con la linea senza lettere in coda (es. /10/2845);
     messaggio [latitudine, longitudine, direzione, velocità, corsa, verso, prossima fermata, …]. Appena ci si iscrive il server manda
     l'ultima posizione che ricorda di ogni mezzo (messaggi «in memoria»), poi quelle nuove; un messaggio vuoto dice che il mezzo è uscito.
   · il feed ufficiale GTT (GTFS-realtime; licenza GTT: uso non commerciale, citando la fonte): una pagina web di solito non lo può leggere;
     la prova lo conferma dal telefono.
   Si ascolta soltanto, e per la mappa sempre tutte le linee insieme: al server non arrivano né la posizione del telefono né le linee che
   interessano (da quelle si capirebbe all'incirca la zona). La prova in Regia parte col tasto e dura pochi secondi; se «tutte le linee» non
   rispondono prova cinque linee fisse (2, 3, 4, 10, 15), uguali per chiunque e dovunque: lo dice nel risultato, e la mappa non lo fa mai;
   i mezzi sulla mappa arrivano da soli finché la mappa è davanti agli occhi (scelta di Marco, 23/12/2026: eccezione alla regola 9 di REGOLE.md). */
(function () {
  const MATO = "wss://mapi.5t.torino.it/scre", GTT = "https://percorsieorari.gtt.to.it/das_gtfsrt/vehicle_position.aspx";
  const DURATA = 20000, MASSIMO = 20000, ALCUNE = ["2", "3", "4", "10", "15"], enc = new TextEncoder(), dec = new TextDecoder();
  /* ---------- MQTT 3.1.1, solo quello che serve per ascoltare ---------- */
  const testo = s => { const b = enc.encode(s); return [b.length >> 8, b.length & 255, ...b]; };
  const pacchetto = (tipo, corpo) => { const l = []; let n = corpo.length; do { let x = n % 128; n = Math.floor(n / 128); if (n) x |= 128; l.push(x); } while (n); return new Uint8Array([tipo, ...l, ...corpo]); };
  const CONNETTI = () => pacchetto(0x10, [...testo("MQTT"), 4, 2, 0, 60, ...testo("web" + Math.random().toString(16).slice(2, 12))]);
  const ISCRIVI = (n, temi) => pacchetto(0x82, [n >> 8, n & 255, ...temi.flatMap(t => [...testo(t), 0])]);
  /* i pacchetti possono arrivare spezzati o attaccati: si tengono da parte i byte che avanzano */
  function lettore(su) { let resto = new Uint8Array(0);
    return dati => { const b = new Uint8Array(resto.length + dati.length); b.set(resto); b.set(dati, resto.length); let i = 0;
      while (i + 2 <= b.length) { let len = 0, molt = 1, k = i + 1, finito = false; while (k < b.length && k < i + 5) { const x = b[k++]; len += (x & 127) * molt; molt *= 128; if (x < 128) { finito = true; break; } }
        if (!finito && k >= i + 5) throw new Error("lunghezza non valida");
        if (finito && len > 65536) throw new Error("pacchetto troppo grande"); /* una posizione sta in cento byte: un pacchetto enorme non è per noi, e non lo si scarica (chi ascolta chiude e riprova più tardi) */
        if (!finito || k + len > b.length) break; su(b[i], b.subarray(k, k + len)); i = k + len; }
      resto = b.slice(i); }; }
  /* dove si trova un mezzo: i primi due numeri del messaggio. Se un giorno arrivasse un oggetto al posto dell'elenco, si cerca una coppia di numeri vicini che cade nella zona di Torino */
  const inZona = (la, lo) => la > 44.6 && la < 45.7 && lo > 6.9 && lo < 8.4;
  function posizione(j) { if (!j || typeof j !== "object") return null;
    if (Array.isArray(j)) { const a = +j[0], b = +j[1]; return inZona(a, b) ? [a, b] : null; }
    const v = Object.values(j).map(x => typeof x === "string" && x.trim() !== "" ? +x : x);
    for (let i = 0; i + 1 < v.length; i++) if (typeof v[i] === "number" && typeof v[i + 1] === "number") { if (inZona(v[i], v[i + 1])) return [v[i], v[i + 1]]; if (inZona(v[i + 1], v[i])) return [v[i + 1], v[i]]; }
    return null; }
  /* ascolta le posizioni per un po'; avanza(stato) al massimo una volta al secondo. Risponde sempre, anche quando va male (stato.errore) */
  function ascolta(avanza, durata) { const ms = durata || DURATA, t0 = Date.now();
    const S = { aperto: false, accettato: false, tutte: true, alcune: false, messaggi: 0, byte: 0, vivi: {}, memoria: {}, esempi: [], errore: "", primoMs: 0, ms: 0 };
    return new Promise(ok => { let ws = null, fine = false, tm = 0, tm2 = 0, tAv = 0; const es = [0, 0];
      const chiudi = e => { if (fine) return; fine = true; clearTimeout(tm); clearTimeout(tm2); if (e) S.errore = e; S.ms = Date.now() - t0;
        try { if (S.accettato && ws.readyState === 1) ws.send(new Uint8Array([0xE0, 0])); } catch (x) {} try { ws.close(); } catch (x) {} ok(S); };
      const soloAlcune = () => { if (fine || S.alcune) return; S.alcune = true; ws.send(ISCRIVI(2, ALCUNE.map(l => "/" + l + "/#"))); };
      try { ws = new WebSocket(MATO, "mqtt"); } catch (e) { return chiudi("il telefono non apre il collegamento"); }
      ws.binaryType = "arraybuffer";
      tm = setTimeout(() => chiudi(S.accettato ? "" : S.aperto ? "il server ha aperto il collegamento ma non ha risposto" : "nessuna risposta in " + Math.round(ms / 1000) + " secondi"), ms);
      const leggi = lettore((tipo, corpo) => { if (fine) return; const t = tipo >> 4; /* chiuso: quello che resta dello stesso arrivo non si conta più */
        if (t === 2) { if (corpo[1] !== 0) return chiudi("collegamento rifiutato (codice " + corpo[1] + ")"); S.accettato = true; avanza(S); ws.send(ISCRIVI(1, ["#"]));
          tm2 = setTimeout(() => { if (!S.messaggi) soloAlcune(); }, Math.min(5000, ms / 4)); return; } /* se da «tutte le linee» non arriva niente si provano alcune linee */
        if (t === 9) { const n = corpo[0] << 8 | corpo[1], no = corpo.length > 2 && [...corpo.subarray(2)].every(c => c === 0x80); /* 0x80: iscrizione rifiutata */
          if (no && n === 1) { S.tutte = false; soloAlcune(); } else if (no) chiudi("il server non lascia ascoltare le linee"); return; }
        if (t !== 3) return;
        const n = corpo[0] << 8 | corpo[1], tema = dec.decode(corpo.subarray(2, 2 + n)), txt = dec.decode(corpo.subarray(2 + n + (tipo & 6 ? 2 : 0))).trim(), vecchio = tipo & 1; /* bit 0: messaggio «in memoria» sul server */
        S.messaggi++; if (!S.primoMs) S.primoMs = Date.now() - t0;
        if (!txt) { delete S.vivi[tema]; delete S.memoria[tema]; } /* messaggio vuoto: il mezzo è uscito */
        else { if (es[vecchio] < 2) { es[vecchio]++; S.esempi.push((vecchio ? "[in memoria] " : "[adesso] ") + tema + "  " + txt.slice(0, 160)); }
          let j = null; try { j = JSON.parse(txt); } catch (e) {} const p = posizione(j); if (p) (vecchio ? S.memoria : S.vivi)[tema] = p; }
        if (Date.now() - tAv > 900) { tAv = Date.now(); avanza(S); } if (S.messaggi >= MASSIMO) chiudi(""); });
      ws.onopen = () => { S.aperto = true; avanza(S); ws.send(CONNETTI()); };
      ws.onmessage = e => { if (fine) return; try { const d = typeof e.data === "string" ? enc.encode(e.data) : new Uint8Array(e.data); S.byte += d.length; leggi(d); } catch (x) { chiudi("risposta in un formato diverso da quello atteso"); } };
      ws.onerror = () => chiudi(S.messaggi ? "" : "collegamento non riuscito"); ws.onclose = () => chiudi(S.messaggi ? "" : S.accettato ? "chiuso dal server senza dati" : "chiuso dal server"); }); }
  /* il feed ufficiale: prima come lo leggerebbe l'app; se non si può, si guarda almeno se il server risponde. Dieci secondi in tutto per ogni tentativo, lettura compresa */
  async function ufficiale() { const chiedi = async modo => { const c = new AbortController(), tm = setTimeout(() => c.abort(), 10000);
      try { const r = await fetch(GTT, { cache: "no-store", mode: modo, signal: c.signal }); return { ok: r.ok, stato: r.status, byte: modo === "cors" && r.ok ? (await r.arrayBuffer()).byteLength : 0 }; } finally { clearTimeout(tm); } };
    try { const r = await chiedi("cors"); return !r.ok ? "risponde con errore " + r.stato : r.byte > 200 ? "leggibile dal telefono (" + kb(r.byte) + ")" : "leggibile, ma vuoto (" + r.byte + " byte)"; } catch (e) {}
    try { await chiedi("no-cors"); return "il server risponde, ma una pagina web non lo può leggere"; } catch (e) { return "non raggiungibile adesso"; } }
  const quanti = (n, uno, piu) => n + " " + (n === 1 ? uno : piu), kb = b => b < 2048 ? b + " byte" : Math.round(b / 1024) + " KB";
  const lineeDi = o => [...new Set(Object.keys(o).map(t => t.split("/").filter(Boolean)[0]).filter(Boolean))];
  const secondi = S => Math.max(1, Math.round(S.ms / 1000)), soloMemoria = S => Object.keys(S.memoria).filter(t => !(t in S.vivi)).length;
  function esito(S) { const sec = secondi(S), v = Object.keys(S.vivi).length;
    if (v) return ["ok", `✓ Funziona: ${quanti(v, "mezzo", "mezzi")} di ${quanti(lineeDi(S.vivi).length, "linea", "linee")} in ${quanti(sec, "secondo", "secondi")}`];
    if (soloMemoria(S)) return ["mem", `Il collegamento funziona, ma in ${quanti(sec, "secondo", "secondi")} nessun mezzo ha mandato la posizione (di notte è normale)`];
    if (S.messaggi) return ["att", `Arrivano dati (${S.messaggi} messaggi) ma non riconosco le posizioni`];
    return ["ko", "Non arrivano posizioni" + (S.errore ? ": " + S.errore : S.accettato ? ": collegato, ma nessun mezzo" : "")]; }
  function dettagli(S) { const v = Object.keys(S.vivi).length, m = soloMemoria(S);
    return `Muoversi a Torino: ${S.messaggi} messaggi${S.byte ? " (" + kb(S.byte) + ")" : ""} in ${quanti(secondi(S), "secondo", "secondi")}${S.primoMs ? ", il primo dopo " + (S.primoMs / 1000).toFixed(1).replace(".", ",") + " s" : ""}.` +
      (m ? ` Il server ricorda l'ultima posizione di ${quanti(m, v ? "altro mezzo" : "mezzo", v ? "altri mezzi" : "mezzi")}.` : "") +
      (!S.tutte ? ` Il server non lascia ascoltare tutte le linee insieme: ascoltate solo ${ALCUNE.join(", ")}.` : S.alcune ? ` Da «tutte le linee» non arrivava niente: aggiunte ${ALCUNE.join(", ")}.` : ""); }
  /* ---------- i mezzi sulla mappa ----------
     Chi disegna la mappa chiama segui(linee, su, inVista): linee = i nomi (come li scriviamo noi) delle linee da disegnare, cioè quelle delle
     fermate in elenco; su(elenco) riceve i mezzi da disegnare ogni volta che cambiano, al massimo una volta al secondo; inVista() dice se la
     mappa è davvero davanti agli occhi. Finché non lo è, o l'app è in secondo piano, o manca la rete, il collegamento resta chiuso e l'elenco è vuoto.
     Al server si chiedono sempre TUTTE le linee della città («#») e si sceglie qui che cosa disegnare (scelta di Marco, 23/12/2026): chiedere
     solo le linee delle fermate vicine direbbe a chi gestisce il server, all'incirca, in che zona è il telefono. Costa di più (0,3 MB al minuto
     di soli messaggi, fino a 1 MB contando l'involucro di rete: va misurato sul telefono): per questo si ascolta solo a mappa sullo schermo. È anche la strada provata sul server vero (prova del 23/12/2026, 390 mezzi).
     Un mezzo «vivo» ha mandato la posizione da quando ascoltiamo; uno solo «ricordato» dal server (potrebbe essere fermo da ore) si mostra
     sbiadito per pochi secondi e poi sparisce, se non si fa sentire. Se il collegamento cade i mezzi sbiadiscono subito (le posizioni non sono più
     fresche) e si riprova, aspettando ogni volta il doppio (3 s … 60 s): l'attesa riparte da capo solo quando il collegamento ha retto mezzo minuto.
     G.D è un piccolo diario (quante volte ci si è collegati, quanti mezzi): lo mostra la prova in Regia, per capire dal telefono se qualcosa non va. */
  /* il nome della linea come lo usa il server: senza spazi, «barrato» e «più» diventano B, STAR n diventa STn (controllato sulle 81 linee viste il 23/12/2026) */
  const temaDi = n => String(n).replace(/\s+/g, "").replace(/^STAR/i, "ST").replace(/[\/+]$/, "B");
  const VIVO = 90000, RICORDATO = 15000;
  let G = null;
  function segui(linee, su, inVista) { const m = new Map(); (linee || []).forEach(n => m.set(temaDi(n), String(n)));
    if (!G) G = { ws: null, pronto: false, mezzi: {}, riprova: 0, attesa: 0, sentito: 0, ping: 0, ultimo: null, D: { aperture: 0, accettate: 0, rifiuti: 0, messaggi: 0, quando: 0, tutti: 0, mezzi: 0 }, tm: setInterval(passo, 1000) };
    G.linee = m; G.su = su; G.inVista = inVista; G.ultimo = null; /* chi disegna può essere cambiato: al prossimo passo riceve l'elenco anche se è uguale */
    if (!G.ws) passo(); }
  const spedisci = b => { try { if (G.ws && G.ws.readyState === 1) G.ws.send(b); } catch (e) {} };
  const perso = () => Object.values(G.mezzi).forEach(v => { v.vivo = false; }); /* senza collegamento nessuna posizione è fresca: un mezzo già passato non deve sembrare in arrivo */
  function stacca() { const ws = G.ws; if (!ws) return; G.ws = null; G.pronto = false; perso(); try { if (ws.readyState === 1) ws.send(new Uint8Array([0xE0, 0])); } catch (e) {} try { ws.close(); } catch (e) {} }
  function attacca() { const g = G; let ws; g.attesa = Math.min(60000, g.attesa ? g.attesa * 2 : 3000); g.riprova = Date.now() + g.attesa; /* se va male, la prossima prova è più in là */
    g.D.aperture++; try { ws = new WebSocket(MATO, "mqtt"); } catch (e) { return; }
    ws.binaryType = "arraybuffer"; g.ws = ws; g.pronto = false; g.sentito = Date.now();
    const leggi = lettore((tipo, corpo) => { if (g.ws !== ws) return; const t = tipo >> 4;
      if (t === 2) { if (corpo[1] !== 0) { try { ws.close(); } catch (e) {} return; } g.pronto = true; g.ping = Date.now(); g.D.accettate++; spedisci(ISCRIVI(1, ["#"])); return; } /* tutte le linee, sempre: mai una linea per nome */
      if (t === 9) { if ([...corpo.subarray(2)].some(c => c === 0x80)) g.D.rifiuti++; return; } /* 0x80: il server non lascia ascoltare. Non si ripiega sulle singole linee: direbbero la zona */
      if (t === 13) g.attesa = 0; /* la risposta al «ci sei?» arriva dopo mezzo minuto di collegamento: regge, la prossima volta si riprova subito.
        (Non basta che arrivino dati: un server che li manda e poi chiude verrebbe richiamato ogni tre secondi) */
      if (t !== 3) return;
      const n = corpo[0] << 8 | corpo[1], tema = dec.decode(corpo.subarray(2, 2 + n)), txt = dec.decode(corpo.subarray(2 + n + (tipo & 6 ? 2 : 0))).trim();
      if (!txt) { delete g.mezzi[tema]; return; }
      let j = null; try { j = JSON.parse(txt); } catch (e) {} const p = posizione(j); if (!p) return;
      const vivo = !(tipo & 1), prima = g.mezzi[tema]; if (!vivo && prima && prima.vivo) return; /* una posizione ricordata non scavalca una fresca */
      g.D.messaggi++; g.mezzi[tema] = { id: tema, linea: tema.split("/").filter(Boolean)[0], lat: p[0], lon: p[1], dir: Array.isArray(j) && typeof j[2] === "number" ? j[2] : null, vivo, t: Date.now() }; });
    ws.onopen = () => { if (g.ws === ws) ws.send(CONNETTI()); };
    ws.onmessage = e => { if (g.ws !== ws) return; g.sentito = Date.now(); try { leggi(typeof e.data === "string" ? enc.encode(e.data) : new Uint8Array(e.data)); } catch (x) { try { ws.close(); } catch (y) {} } };
    ws.onerror = ws.onclose = () => { if (g.ws === ws) { g.ws = null; g.pronto = false; perso(); } }; }
  function passo() { if (!G) return; const ora = Date.now(); let serve = false; try { serve = G.linee.size > 0 && !document.hidden && navigator.onLine !== false && !!G.inVista(); } catch (e) {}
    if (!serve) { stacca(); G.mezzi = {}; G.attesa = 0; G.riprova = 0; }
    else if (!G.ws) { if (ora >= G.riprova) attacca(); }
    else if (G.pronto) { if (ora - G.ping > 30000) { G.ping = ora; spedisci(new Uint8Array([0xC0, 0])); } /* «ci sei?»: il server risponde, e si capisce se il collegamento è caduto in silenzio */
      if (ora - G.sentito > 75000) stacca(); }
    else if (ora - G.sentito > 20000) stacca(); /* aperto ma il server non saluta */
    Object.keys(G.mezzi).forEach(k => { const v = G.mezzi[k]; if (ora - v.t > (v.vivo ? VIVO : RICORDATO)) delete G.mezzi[k]; });
    /* si ricordano i mezzi di tutta la città (cambiando zona quelli di lì ci sono già), si disegnano quelli delle linee in elenco, col nome scritto come lo scriviamo noi */
    const L = Object.values(G.mezzi).filter(v => G.linee.has(v.linea)).map(v => ({ id: v.id, testo: G.linee.get(v.linea), lat: v.lat, lon: v.lon, dir: v.dir, vivo: v.vivo })), k = L.map(v => v.id + " " + v.lat + " " + v.lon + (v.vivo ? "" : "?")).join("|");
    if (serve && G.pronto) { G.D.quando = ora; G.D.tutti = Object.keys(G.mezzi).length; G.D.mezzi = L.length; }
    if (k !== G.ultimo) { G.ultimo = k; try { G.su(L); } catch (e) {} } }
  /* in secondo piano si chiude subito; tornando si riapre senza aspettare il secondo, ma un attimo dopo: prima l'app decide che pagina mostrare
     (quella di Marco, ripresa dopo cinque minuti, torna a Oggi: lì la mappa non è in vista e non ci si deve collegare) */
  document.addEventListener("visibilitychange", () => { if (document.hidden) passo(); else setTimeout(passo, 0); });
  const diario = () => { const d = G && G.D; if (!d || !d.aperture) return "Mezzi sulla mappa: da quando l'app è aperta non sono ancora stati chiesti.";
    return "Mezzi sulla mappa, da quando l'app è aperta: " + (d.accettate ? "collegato " + quanti(d.accettate, "volta", "volte") + " su " + d.aperture : "collegamento non riuscito (" + quanti(d.aperture, "tentativo", "tentativi") + ")") +
      (d.quando ? "; l'ultima volta, alle " + new Date(d.quando).toLocaleTimeString("it-IT", { hour: "2-digit", minute: "2-digit" }) + ", " + quanti(d.tutti, "mezzo ascoltato", "mezzi ascoltati") + " in città, " + d.mezzi + " sulle linee delle fermate in elenco" : "") +
      "; " + quanti(d.messaggi, "posizione ricevuta", "posizioni ricevute") + (d.rifiuti ? "; il server ha rifiutato l'ascolto" : "") + "."; };
  /* ---------- la scheda in Regia. Lo stato sta qui e non nella scheda: Regia ridisegna la pagina (e ne prepara copie fuori pagina) a ogni
     sincronizzazione, e la prova in corso o il suo risultato non devono sparire. Per questo i tocchi si ascoltano una volta sola, sul documento,
     e a ogni novità si aggiornano tutte le schede che sono in pagina in quel momento ---------- */
  const esc = s => FM.esc(String(s));
  let corre = false, html = "", copia = "";
  const tasto = () => corre ? "Ascolto…" : html ? "Prova di nuovo" : "Prova adesso";
  function disegna() { document.querySelectorAll("[data-mezzi-scheda]").forEach(c => { const b = c.querySelector('[data-mezzi="prova"]'), out = c.querySelector("[data-mezzi-esito]"); if (!b || !out) return;
    b.disabled = corre; b.textContent = tasto(); if (out._h !== html) { out._h = html; out.innerHTML = html; } }); }
  async function prova() { if (corre) return; corre = true;
    const vedi = S => { html = `<p class="mut">${S.accettato ? "Collegato" : S.aperto ? "Mi presento al server" : "Mi collego"} · ${quanti(new Set(Object.keys(S.vivi).concat(Object.keys(S.memoria))).size, "mezzo", "mezzi")} finora…</p>`; disegna(); };
    try { vedi({ vivi: {}, memoria: {} }); const gtt = ufficiale(), S = await ascolta(vedi, M.durata), g = await gtt, [cls, t] = esito(S), d = dettagli(S), dm = diario();
      copia = ["Prova posizioni mezzi " + new Date().toLocaleString("it-IT"), t, d, "linee: " + lineeDi(S.vivi).concat(lineeDi(S.memoria).filter(l => !lineeDi(S.vivi).includes(l)).map(l => "(" + l + ")")).slice(0, 120).join(" "), "esempi:", ...S.esempi, "feed ufficiale GTT: " + g, dm].join("\n");
      html = `<p style="font-weight:700;margin:10px 0 4px" data-esito="${cls}">${esc(t)}</p><p class="mut">${esc(d)}<br>Feed ufficiale GTT: ${esc(g)}.<br>${esc(dm)}</p><button class="mini" data-mezzi="copia">Copia il risultato</button><p class="mut">Copialo e incollalo a Claude: contiene solo dati dei mezzi.</p>`;
    } catch (e) { html = `<p class="mut">La prova non è partita: riprova.</p>`; } finally { corre = false; disegna(); } }
  document.addEventListener("click", async e => { const c = e.target.closest && e.target.closest("[data-mezzi-scheda] [data-mezzi]"); if (!c) return;
    if (c.dataset.mezzi === "prova") prova();
    else if (c.dataset.mezzi === "copia") { try { await navigator.clipboard.writeText(copia); c.textContent = "Copiato ✓"; } catch (x) { c.textContent = "Copia non riuscita"; } } });
  /* la scheda nasce già con lo stato di adesso: anche una copia preparata fuori pagina è giusta quando entra */
  function scheda(el) { if (!el) return;
    el.innerHTML = `<div class="card" data-mezzi-scheda><h3>🚍 Prova posizioni mezzi</h3><p>Ascolta per ${DURATA / 1000} secondi le posizioni di bus e tram e dice se questo iPhone le riceve. Si collega e ascolta soltanto: non manda la tua posizione.</p><button class="w alt" data-mezzi="prova"${corre ? " disabled" : ""}>${tasto()}</button><div data-mezzi-esito role="status">${html}</div></div>`;
    const out = el.querySelector("[data-mezzi-esito]"); if (out) out._h = html; }
  const M = window.FM_MEZZI = { scheda, ascolta, posizione, lettore, pacchetto, durata: DURATA, segui, temaDi, stato: () => G && { aperto: !!G.ws, pronto: G.pronto, linee: [...G.linee.keys()], mezzi: Object.keys(G.mezzi).length, attesa: G.attesa, diario: Object.assign({}, G.D) } };
})();
