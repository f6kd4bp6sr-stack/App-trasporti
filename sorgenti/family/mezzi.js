/* 🚍 Dove sono i mezzi adesso (22/12/2026). Per ora c'è solo la PROVA, in Regia → Collegamenti: dice se questo iPhone riceve le posizioni e da chi.
   Due fonti pubbliche:
   · «Muoversi a Torino» (5T): un collegamento che resta aperto (MQTT dentro un WebSocket) e manda la posizione di ogni mezzo. Non è documentato:
     può cambiare senza avviso, quindi si legge con prudenza e il formato vero lo dice la prova (esempio copiabile).
   · il feed ufficiale GTT (GTFS-realtime): le pagine web di solito non lo possono leggere; la prova lo conferma dal telefono.
   Si ascolta soltanto, per pochi secondi e solo quando si tocca il tasto: non parte niente dal telefono, nemmeno la posizione. */
(function () {
  const MATO = "wss://mapi.5t.torino.it/scre", GTT = "https://percorsieorari.gtt.to.it/das_gtfsrt/vehicle_position.aspx";
  const DURATA = 20000, MASSIMO = 6000, enc = new TextEncoder(), dec = new TextDecoder();
  /* ---------- MQTT 3.1.1, solo quello che serve per ascoltare ---------- */
  const testo = s => { const b = enc.encode(s); return [b.length >> 8, b.length & 255, ...b]; };
  const pacchetto = (tipo, corpo) => { const l = []; let n = corpo.length; do { let x = n % 128; n = Math.floor(n / 128); if (n) x |= 128; l.push(x); } while (n); return new Uint8Array([tipo, ...l, ...corpo]); };
  const CONNETTI = () => pacchetto(0x10, [...testo("MQTT"), 4, 2, 0, 60, ...testo("web" + Math.random().toString(16).slice(2, 12))]);
  const ISCRIVI = (n, temi) => pacchetto(0x82, [n >> 8, n & 255, ...temi.flatMap(t => [...testo(t), 0])]);
  /* i pacchetti possono arrivare spezzati o attaccati: si tengono da parte i byte che avanzano */
  function lettore(su) { let resto = new Uint8Array(0);
    return dati => { const b = new Uint8Array(resto.length + dati.length); b.set(resto); b.set(dati, resto.length); let i = 0;
      while (i + 2 <= b.length) { let len = 0, molt = 1, k = i + 1, finito = false; while (k < b.length && k < i + 5) { const x = b[k++]; len += (x & 127) * molt; molt *= 128; if (x < 128) { finito = true; break; } }
        if (!finito || k + len > b.length) break; su(b[i], b.subarray(k, k + len)); i = k + len; }
      resto = b.slice(i); }; }
  /* dove si trova un mezzo, dentro un messaggio di cui non conosciamo con certezza il formato: una coppia di numeri che cade nella zona di Torino */
  const inZona = (la, lo) => la > 44.6 && la < 45.7 && lo > 6.9 && lo < 8.4;
  function posizione(j) { if (!j || typeof j !== "object") return null; const v = Object.values(j).map(x => typeof x === "string" && x.trim() !== "" ? +x : x);
    for (let i = 0; i + 1 < v.length; i++) if (typeof v[i] === "number" && typeof v[i + 1] === "number") { if (inZona(v[i], v[i + 1])) return [v[i], v[i + 1]]; if (inZona(v[i + 1], v[i])) return [v[i + 1], v[i]]; }
    return null; }
  /* ascolta le posizioni per un po'; avanza(stato) a ogni novità */
  function ascolta(avanza, durata) { const S = { aperto: false, accettato: false, messaggi: 0, mezzi: {}, linee: new Set(), esempi: [], errore: "", primoMs: 0 }, t0 = Date.now();
    return new Promise(ok => { let ws = null, fine = false, tm = 0, tm2 = 0;
      const chiudi = e => { if (fine) return; fine = true; clearTimeout(tm); clearTimeout(tm2); if (e) S.errore = e; try { ws.close(); } catch (x) {} ok(S); };
      try { ws = new WebSocket(MATO, "mqtt"); } catch (e) { return chiudi("il telefono non apre il collegamento"); }
      ws.binaryType = "arraybuffer"; tm = setTimeout(() => chiudi(S.aperto ? "" : "nessuna risposta in " + Math.round((durata || DURATA) / 1000) + " secondi"), durata || DURATA);
      const leggi = lettore((tipo, corpo) => {
        if (tipo >> 4 === 2) { if (corpo[1] !== 0) return chiudi("collegamento rifiutato (codice " + corpo[1] + ")"); S.accettato = true; avanza(S); ws.send(ISCRIVI(1, ["#"]));
          tm2 = setTimeout(() => { if (!S.messaggi && !fine) ws.send(ISCRIVI(2, ["/4U/#", "/10U/#", "/15U/#", "/3U/#", "/2U/#"])); }, 5000); return; } /* se «tutto» non è permesso si provano alcune linee */
        if (tipo >> 4 !== 3) return;
        const n = corpo[0] << 8 | corpo[1], tema = dec.decode(corpo.subarray(2, 2 + n)), txt = dec.decode(corpo.subarray(2 + n + (tipo & 6 ? 2 : 0))); S.messaggi++; if (!S.primoMs) S.primoMs = Date.now() - t0;
        if (S.esempi.length < 3) S.esempi.push((tema + "  " + txt).slice(0, 220));
        let j = null; try { j = JSON.parse(txt); } catch (e) {} const p = posizione(j); if (p) { S.mezzi[tema] = p; const l = tema.split("/").filter(Boolean)[0]; if (l) S.linee.add(l); }
        if (S.messaggi % 25 === 1) avanza(S); if (S.messaggi >= MASSIMO) chiudi(""); });
      ws.onopen = () => { S.aperto = true; avanza(S); ws.send(CONNETTI()); };
      ws.onmessage = e => { if (fine) return; try { leggi(new Uint8Array(e.data)); } catch (x) { chiudi("risposta in un formato diverso da quello atteso"); } };
      ws.onerror = () => chiudi(S.messaggi ? "" : "collegamento non riuscito"); ws.onclose = () => chiudi(S.messaggi ? "" : S.accettato ? "chiuso dal server senza dati" : "chiuso dal server"); }); }
  async function ufficiale() { const c = new AbortController(), tm = setTimeout(() => c.abort(), 12000);
    try { const r = await fetch(GTT, { cache: "no-store", signal: c.signal }); if (!r.ok) return "risponde con errore " + r.status; const b = (await r.arrayBuffer()).byteLength; return b > 200 ? "leggibile dal telefono: " + Math.round(b / 1024) + " KB" : "leggibile, ma vuoto (" + b + " byte)"; }
    catch (e) { return c.signal.aborted ? "nessuna risposta in 12 secondi" : "non leggibile dal telefono"; } finally { clearTimeout(tm); } }
  function esito(S) { const n = Object.keys(S.mezzi).length;
    return n ? ["ok", `✓ Funziona: ${n} mezzi di ${S.linee.size} linee`] : S.messaggi ? ["att", `Arrivano dati (${S.messaggi} messaggi) ma non riconosco le posizioni`] : ["ko", "Non arrivano posizioni" + (S.errore ? ": " + S.errore : S.accettato ? ": collegato, ma nessun mezzo" : "")]; }
  const esc = s => FM.esc(String(s));
  function scheda(el) { if (!el) return;
    el.innerHTML = `<h2>Mezzi in tempo reale</h2><div class="card"><h3>🚍 Prova posizioni mezzi</h3><p>Ascolta per ${DURATA / 1000} secondi le posizioni di bus e tram e dice se questo iPhone le riceve. Non invia niente, nemmeno la tua posizione.</p><button class="w alt" data-mezzi="prova">Prova adesso</button><div data-mezzi-esito role="status"></div></div>`;
    const out = el.querySelector("[data-mezzi-esito]"), b = el.querySelector('[data-mezzi="prova"]'); let ultimo = "";
    el.addEventListener("click", async e => {
      if (e.target.closest('[data-mezzi="copia"]')) { const c = e.target.closest("button"); try { await navigator.clipboard.writeText(ultimo); c.textContent = "Copiato ✓"; } catch (x) { c.textContent = "Copia non riuscita"; } return; }
      if (!e.target.closest('[data-mezzi="prova"]') || b.disabled) return; b.disabled = true; b.textContent = "Ascolto…";
      const vedi = S => { if (el.isConnected) out.innerHTML = `<p class="mut">${S.accettato ? "Collegato" : S.aperto ? "Mi presento al server" : "Mi collego"} · ${Object.keys(S.mezzi).length} mezzi finora…</p>`; };
      vedi({ mezzi: {} }); const gtt = ufficiale(), S = await ascolta(vedi), g = await gtt, [cls, t] = esito(S);
      ultimo = ["Prova posizioni mezzi " + new Date().toLocaleString("it-IT"), t, "messaggi: " + S.messaggi + (S.primoMs ? ", primo dopo " + (S.primoMs / 1000).toFixed(1) + " s" : ""), "linee: " + [...S.linee].sort().slice(0, 60).join(" "), "esempi:", ...S.esempi, "feed ufficiale GTT: " + g].join("\n");
      if (!el.isConnected) return; b.disabled = false; b.textContent = "Prova di nuovo";
      out.innerHTML = `<p style="font-weight:700;margin:10px 0 4px" data-esito="${cls}">${esc(t)}</p><p class="mut">Muoversi a Torino: ${S.messaggi} messaggi in ${DURATA / 1000} secondi${S.primoMs ? ", il primo dopo " + (S.primoMs / 1000).toFixed(1).replace(".", ",") + " s" : ""}.<br>Feed ufficiale GTT: ${esc(g)}.</p><button class="mini" data-mezzi="copia">Copia il risultato</button><p class="mut">Copialo e incollalo a Claude: contiene solo dati dei mezzi.</p>`; }); }
  window.FM_MEZZI = { scheda, ascolta, posizione, lettore, pacchetto };
})();
