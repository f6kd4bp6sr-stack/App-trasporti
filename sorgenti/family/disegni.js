/* Family · disegni animati delle sezioni (una striscia sotto il titolo che spiega a che cosa serve la pagina) e icone della barra in basso.
   Stesso stile dei disegni di Pianificazione: testi in currentColor (chiaro e scuro), colore dell'app in var(--a).
   Larghi come il telefono (viewBox 360 × 130). Con «Riduci movimento» i disegni restano fermi nel loro stato finale.
   Uso: FM_DISEGNI.svg("oggi") → stringa SVG; FM_DISEGNI.icona("oggi", "linea" | "tessera", acceso) → stringa SVG. */
(function () {
  const fermo = () => { if (window.FM_DIS_FERMO != null) return !!window.FM_DIS_FERMO; try { return matchMedia("(prefers-reduced-motion: reduce)").matches; } catch (e) { return false; } };
  const AC = "var(--a, #e8590c)";
  const X = v => String(v == null ? "" : v).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c])); // testi che arrivano dai dati: sempre come testo
  const T = (x, y, s, t, o = {}) => `<text x="${x}" y="${y}" font-size="${s}" text-anchor="${o.a || "middle"}" font-weight="${o.b || 600}" fill="${o.c || "currentColor"}"${o.op != null ? ` opacity="${o.op}"` : ""}${o.id ? ` id="${o.id}"` : ""}>${t}${o.an || ""}</text>`;
  const E = (x, y, s, e, an = "") => `<text x="${x}" y="${y}" font-size="${s}" text-anchor="middle">${e}${an}</text>`;
  const S = (lab, corpo, h = 130, ruolo = "img") => `<svg class="fm-dis" viewBox="0 0 360 ${h}" role="${ruolo}" aria-label="${lab}" style="font-family:-apple-system,system-ui,sans-serif">${corpo}</svg>`;
  /* animazioni: si scrivono solo se il movimento è permesso; senza, resta lo stato finale */
  const A = s => fermo() ? "" : s;
  const ciclo = (attr, values, keyTimes, dur) => A(`<animate attributeName="${attr}" values="${values}" keyTimes="${keyTimes}" dur="${dur}s" repeatCount="indefinite"/>`);
  const moto = (path, dur, kp, kt) => A(`<animateMotion dur="${dur}s" repeatCount="indefinite" path="${path}"${kp ? ` keyPoints="${kp}" keyTimes="${kt}" calcMode="linear"` : ""}/>`);
  /* compare a t1 (frazione del ciclo), resta fino a t2, poi sparisce prima del giro dopo */
  const appare = (t1, dur, t2 = .94) => ciclo("opacity", "0;0;1;1;0", `0;${t1};${Math.min(t1 + .05, t2 - .01)};${t2};1`, dur);
  const lampo = (t, dur) => ciclo("opacity", "0;0;1;0;0", `0;${Math.max(.001, t - .06)};${t};${Math.min(.999, t + .1)};1`, dur);

  const D = {};

  /* 🏠 Oggi: i riquadri della pagina si accendono uno dopo l'altro, dal mattino alla sera */
  /* o.quarto (facoltativo): il quarto riquadro [emoji, riga 1, riga 2, dove porta] per chi non ha la lista della spesa */
  D.oggi = (o) => {
    const q = o && Array.isArray(o.quarto) && o.quarto.length === 4 ? o.quarto.map(String) : ["🛒", "la lista", "della spesa", "spesa"];
    const dur = 8, tes = [["🚏", "fermate", "vicine", "fermate"], ["💬", "messaggi", "nuovi", "messaggi"], ["🗓️", "calendario", "il prossimo", "calendario"], [X(q[0]), X(q[1]), X(q[2]), X(q[3])]];
    return S(`Oggi: in una pagina sola le fermate vicine, i messaggi nuovi, il prossimo appuntamento e ${X(q[1] + " " + q[2])}; i riquadri sono scorciatoie`,
      T(180, 15, 14, "tutta la giornata in una pagina", { b: 800 }) +
      tes.map(([e, a, b, v], i) => { const x = 14 + i * 84, t = .14 + i * .22;
        return `<g data-vai="${v}" role="link" tabindex="0" aria-label="Apri ${a} ${b}" style="cursor:pointer"><rect x="${x}" y="26" width="80" height="80" rx="14" fill="${AC}" fill-opacity=".11"/>` +
          `<rect x="${x}" y="26" width="80" height="80" rx="14" fill="${AC}" fill-opacity=".22" stroke="${AC}" stroke-width="2.5" opacity="0">${lampo(t, dur)}</rect>` +
          `<g>${A(`<animateTransform attributeName="transform" type="translate" values="0 0;0 0;0 -4;0 0;0 0" keyTimes="0;${(t - .06).toFixed(2)};${t.toFixed(2)};${(t + .1).toFixed(2)};1" dur="${dur}s" repeatCount="indefinite"/>`)}${E(x + 40, 62, 26, e)}</g>` +
          T(x + 40, 84, 11.5, a, { b: 800 }) + T(x + 40, 97, 9.5, b, { op: .75 }) + T(x + 70, 42, 13, "›", { b: 800, op: .45 }) + `</g>`; }).join("") +
      `<line x1="62" y1="119" x2="312" y2="119" stroke="currentColor" stroke-width="1.5" stroke-dasharray="3 5" opacity=".35"/><polygon points="310,115 318,119 310,123" fill="currentColor" opacity=".4"/>` +
      T(14, 123, 9.5, "mattino", { a: "start", op: .7 }) + T(346, 123, 9.5, "sera", { a: "end", op: .7 }), 130, "group");
  };

  /* 🚋 Muoviti (le tue linee): tocchi «Aggiorna orario», arriva il tempo e il tram arriva, poi va dove scendi */
  D.muoviti = (o) => {
    /* o (facoltativo, dall'app): { min: minuti al prossimo passaggio o null, carica: true mentre chiede } → il tasto diventa vero */
    const dur = 9, vero = !!o, min = o && typeof o.min === "number" ? o.min : null, ico = o && o.ico === "🚌" ? "🚌" : "🚋";
    const bolla = vero ? (o.carica ? T(309, 81, 11, "chiedo a GTT…", { b: 800, op: .8 }) : min != null ? T(309, 82, 17, min <= 0 ? "ora" : min + "′", { b: 800, c: AC }) : T(309, 80, 10, "tocca il tasto", { b: 700, op: .75 }))
      : T(309, 81, 15, "4′", { b: 800, c: AC }) + T(284, 81, 9, "●", { c: "#16a34a" });
    return S("Muoviti: tocchi Aggiorna orario e vedi fra quanti minuti passa il tuo mezzo; poi da solo ogni minuto per dieci minuti",
      T(130, 15, 14, "il tuo mezzo: quando passa", { b: 800 }) +
      `<line x1="14" y1="74" x2="250" y2="74" stroke="currentColor" stroke-width="3" opacity=".25" stroke-linecap="round"/>` +
      [[46, "salgo"], [226, "scendo"]].map(([x, t], i) => `<circle cx="${x}" cy="74" r="7" fill="${i ? "#16a34a" : AC}" stroke="#fff" stroke-width="2"/>${T(x, 96, 10.5, t, { b: 800 })}`).join("") +
      [96, 136, 176].map(x => `<circle cx="${x}" cy="74" r="3.5" fill="currentColor" opacity=".35"/>`).join("") +
      (fermo() ? `<g transform="translate(226,60)">${E(0, 6, 20, ico)}</g>` : `<g>${E(0, 6, 20, ico)}${moto("M-10,60 L246,60", dur, "0;0;.22;.22;.92;.92", "0;.18;.38;.52;.86;1")}</g>`) +
      `<g opacity="${fermo() ? 1 : 0}">${appare(.86, dur)}<rect x="146" y="104" width="100" height="20" rx="10" fill="#16a34a" fill-opacity=".21"/>${T(196, 118, 10, "arrivo alle 8:21", { b: 800, c: "#16a34a" })}</g>` +
      `<g${vero ? ` data-vai="aggiorna" role="button" tabindex="0" aria-label="Aggiorna orario" style="cursor:pointer"` : ""}><rect x="258" y="${vero ? 24 : 28}" width="100" height="${vero ? 30 : 24}" rx="${vero ? 15 : 12}" fill="${AC}"${vero ? ` stroke="${AC}" stroke-width="2"` : ""}/>${T(308, 44, vero ? 10.5 : 9.5, "🔄 Aggiorna orario", { b: 800, c: "#fff" })}</g>` +
      (vero && o.carica ? "" : A(`<circle cx="309" cy="40" r="4" fill="#fff" opacity="0" pointer-events="none">${ciclo("r", "4;4;20;20", "0;.04;.16;1", dur)}${ciclo("opacity", "0;.7;0;0", "0;.04;.16;1", dur)}</circle>`)) +
      `<g opacity="${fermo() || vero ? 1 : 0}">${vero ? "" : appare(.12, dur)}<rect x="270" y="60" width="78" height="32" rx="10" fill="currentColor" fill-opacity=".10"/>${bolla}</g>` +
      T(309, 108, 9, "poi da solo", { op: .8 }) + T(309, 119, 9, "ogni minuto per 10′", { op: .8 }), 130, vero ? "group" : "img");
  };

  /* 📍 Fermate vicine: il punto blu sei tu, l'onda trova le fermate intorno, con la distanza e la ☆ dei preferiti */
  D.vicine = () => {
    const dur = 6, cx = 86, cy = 80;
    const vie = `<g stroke="currentColor" stroke-width="5" stroke-linecap="round" opacity=".1"><line x1="20" y1="64" x2="160" y2="96"/><line x1="70" y1="30" x2="108" y2="128"/><line x1="24" y1="118" x2="150" y2="40"/></g>`;
    const fer = [[56, 54, "15 m", .18], [126, 66, "60 m", .32], [104, 116, "120 m", .46]];
    return S("Fermate vicine: dal punto dove sei trova le fermate intorno, con la distanza, le linee, la direzione e la stella dei preferiti",
      T(180, 15, 14, "le fermate intorno a te", { b: 800 }) + vie +
      A(`<circle cx="${cx}" cy="${cy}" r="8" fill="none" stroke="#0a84ff" stroke-width="2">${ciclo("r", "8;58", "0;1", 2)}${ciclo("opacity", ".7;0", "0;1", 2)}</circle>`) +
      `<circle cx="${cx}" cy="${cy}" r="7" fill="#0a84ff" stroke="#fff" stroke-width="2.5"/>` +
      fer.map(([x, y, d, t]) => `<g opacity="${fermo() ? 1 : 0}">${appare(t, dur)}<circle cx="${x}" cy="${y}" r="9" fill="${AC}"/>${E(x, y + 4, 10, "🚏")}${T(x + 13, y + 4, 9.5, d, { a: "start", b: 800 })}</g>`).join("") +
      `<rect x="186" y="28" width="166" height="96" rx="12" fill="currentColor" fill-opacity=".08"/>` +
      `<rect x="196" y="38" width="34" height="18" rx="6" fill="${AC}"/>${T(213, 51, 10, "2719", { b: 800, c: "#fff" })}${T(238, 51, 11, "fermata · 15 m", { a: "start", b: 800 })}` +
      `${E(338, 52, 13, "☆")}<g opacity="${fermo() ? 1 : 0}">${appare(.6, dur)}${E(338, 52, 13, "⭐")}</g>` +
      [["60", "verso il centro", "13′", 78], ["67", "verso Moncalieri", "18′", 104]].map(([l, d, m, y]) => `<line x1="196" y1="${y - 16}" x2="342" y2="${y - 16}" stroke="currentColor" opacity=".15"/>${T(206, y, 13, l, { b: 900, c: AC })}${T(226, y - 3, 9.5, d, { a: "start", b: 700 })}${T(226, y + 8, 8.5, "prossima fermata ›", { a: "start", op: .65 })}<g opacity="${fermo() ? 1 : 0}">${appare(.74, dur)}${T(338, y, 12, m, { a: "end", b: 800 })}</g>`).join(""));
  };

  /* Ⓜ️ Metro: il treno va e torna sulla linea; il cartello dice se è aperta o quando riapre */
  D.metro = () => {
    const dur = 10, st = Array.from({ length: 9 }, (_, i) => 24 + i * 39);
    return S("Metro: il treno sulla linea da Fermi a Bengasi, partenza e arrivo indicativi e il cartello che dice se la metro è aperta o quando riapre",
      T(180, 15, 14, "la metro: orari, apertura, viaggio", { b: 800 }) +
      `<line x1="24" y1="62" x2="336" y2="62" stroke="#0a84ff" stroke-width="6" stroke-linecap="round" opacity=".35"/>` +
      st.map((x, i) => `<circle cx="${x}" cy="62" r="${i === 0 || i === 8 ? 6 : 4}" fill="#fff" stroke="#0a84ff" stroke-width="2.5"/>`).join("") +
      T(24, 84, 10, "Fermi", { b: 800 }) + T(336, 84, 10, "Bengasi", { b: 800 }) +
      (fermo() ? `<g transform="translate(180,48)">${E(0, 6, 18, "🚇")}</g>` : `<g>${E(0, 6, 18, "🚇")}${moto("M24,48 L336,48", dur, "0;1;1;0;0", "0;.42;.5;.92;1")}</g>`) +
      `<g>${ciclo("opacity", "1;1;0;0;1", "0;.45;.5;.95;1", dur)}<rect x="60" y="96" width="240" height="26" rx="13" fill="#16a34a" fill-opacity=".20"/>${T(180, 113, 11, "🟢 aperta · chiude a mezzanotte", { b: 800 })}</g>` +
      (fermo() ? "" : `<g opacity="0">${ciclo("opacity", "0;0;1;1;0", "0;.45;.5;.95;1", dur)}<rect x="60" y="96" width="240" height="26" rx="13" fill="#64748b" fill-opacity=".22"/>${T(180, 113, 11, "🌙 chiusa · riapre alle 5:30", { b: 800 })}</g>`));
  };

  /* 🚌 Linee: scegli dove sali e dove scendi, vedi le fermate e l'ora d'arrivo */
  D.linee = () => {
    const dur = 8, xs = [30, 80, 130, 180, 230, 280, 330];
    return S("Linee: tutte le linee di metro, tram e bus; scegli dove sali e dove scendi e vedi le fermate e l'ora di arrivo",
      T(180, 15, 14, "ogni linea: dove sali, dove scendi", { b: 800 }) +
      `<path d="M30,64 L330,64" stroke="currentColor" stroke-width="3" opacity=".2"/><path d="M80,64 L280,64" stroke="${AC}" stroke-width="4"/>` +
      xs.map((x, i) => `<circle cx="${x}" cy="64" r="${i === 1 || i === 5 ? 7 : 4}" fill="${i === 1 ? AC : i === 5 ? "#16a34a" : "#fff"}" stroke="${i === 1 || i === 5 ? "#fff" : "currentColor"}" stroke-width="2" stroke-opacity="${i === 1 || i === 5 ? 1 : .4}"/>`).join("") +
      T(80, 45, 12.5, "salgo 8:12", { b: 800, c: AC }) + T(280, 45, 12.5, "scendo 8:21", { b: 800, c: "#16a34a" }) +
      (fermo() ? `<g transform="translate(280,80)">${E(0, 6, 16, "🚌")}</g>` : `<g>${E(0, 6, 16, "🚌")}${moto("M80,82 L280,82", dur, "0;0;1;1", "0;.15;.8;1")}</g>`) +
      [["🚇", "metro"], ["🚋", "tram"], ["🚌", "bus"]].map(([e, t], i) => `<rect x="${45 + i * 92}" y="99" width="82" height="27" rx="13.5" fill="currentColor" fill-opacity=".08"/>${T(86 + i * 92, 117, 12.5, e + " " + t, { b: 700 })}`).join(""));
  };

  /* 🗓️ Calendario: sempre la settimana di oggi (oggi pieno, i giorni con appuntamenti segnati), il mese in piccolo
     e sotto il prossimo appuntamento con i tasti per rispondere. o = { eventi: [{ d: "AAAA-MM-GG", e: "🍝" }], prossimo: { e, t, q, n } } */
  D.calendario = (o = {}) => {
    const dur = 7, MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"];
    const oggi = new Date(), lun = new Date(oggi.getFullYear(), oggi.getMonth(), oggi.getDate() - ((oggi.getDay() + 6) % 7));
    const gg = Array.from({ length: 7 }, (_, i) => new Date(lun.getFullYear(), lun.getMonth(), lun.getDate() + i));
    const iso = d => d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
    const ev = Array.isArray(o.eventi) ? o.eventi : [], tu = o.turni && typeof o.turni === "object" ? o.turni : {}, oi = iso(oggi), m1 = gg[0].getMonth(), m2 = gg[6].getMonth();
    const mese = (m1 === m2 ? MESI[m1] : MESI[m1] + " – " + MESI[m2]) + " " + gg[6].getFullYear();
    const pr = o.prossimo, cut = (x, n) => x.length > n ? x.slice(0, n - 1) + "…" : x;
    return S("Calendario: la settimana di oggi con gli appuntamenti di famiglia; per ognuno si risponde se si c'è o se si porta qualcosa",
      T(14, 14, 14, "questa settimana", { a: "start", b: 800 }) + T(346, 14, 11, mese, { a: "end", op: .7 }) +
      gg.map((d, i) => { const x = 12 + i * 49, on = iso(d) === oi, e = ev.find(z => z.d === iso(d)), passato = iso(d) < oi;
        const t = tu[iso(d)], tt = t ? X(String(t).slice(0, 5)) : "", c0 = on ? "#fff" : "currentColor";
        return `<rect x="${x}" y="22" width="44" height="54" rx="9" fill="${on || e ? AC : "currentColor"}" fill-opacity="${on ? 1 : e ? .16 : .06}">${on ? ciclo("fill-opacity", "1;.75;1", "0;.5;1", 3) : ""}</rect>` +
          T(x + 22, 34, 10, ["lun", "mar", "mer", "gio", "ven", "sab", "dom"][i], { c: c0, op: on ? 1 : passato ? .45 : .7 }) +
          T(x + 22, 51, 14, d.getDate(), { b: 800, c: c0, op: passato && !on ? .5 : 1 }) +
          (e && t ? E(x + 11, 68, 9.5, X(String(e.e || "•").slice(0, 4))) + T(x + 29, 68, /\d/.test(tt) ? 8.5 : 9.5, tt, { b: 800, c: c0 }) : e ? E(x + 22, 68, 10, X(String(e.e || "•").slice(0, 4))) : t ? T(x + 22, 68, /\d/.test(tt) ? 9.5 : 10, tt, { b: 800, c: c0, op: on ? 1 : .8 }) : ""); }).join("") +
      (pr ? T(14, 94, 11, X(cut(`${String(pr.e || "🗓️").slice(0, 4)} ${pr.t} · ${pr.q}`, 46)), { a: "start", b: 800 }) +
        (pr.n === null ? [] : [["✓ ci sono", "#16a34a", 14, 66], ["✗ no", "#64748b", 86, 40], ["🍰 porto io", AC, 132, 72]]).map(([t, c, x, w]) => `<rect x="${x}" y="100" width="${w}" height="19" rx="9.5" fill="${c}" fill-opacity=".20"/>${T(x + w / 2, 113.5, 10.5, t, { b: 800, c })}`).join("") +
        A(`<circle cx="45" cy="109.5" r="3" fill="#16a34a" opacity="0">${ciclo("r", "3;3;14;14", "0;.3;.45;1", dur)}${ciclo("opacity", "0;0;.5;0;0", "0;.3;.32;.45;1", dur)}</circle>`) +
        (typeof pr.n === "number" ? T(346, 114, 11.5, pr.n + (pr.n === 1 ? " presente" : " presenti"), { a: "end", b: 800, c: AC }) : "")
        : T(14, 94, 11, "niente in programma: aggiungi un appuntamento", { a: "start", op: .75 })), pr && pr.n !== null ? 120 : 100); /* i tasti per rispondere stanno sotto: senza, la striscia finisce qui */
  };

  /* 💞 Noi due: una lista sola su due telefoni: spunti da una parte, si spunta anche dall'altra */
  D.noi = () => {
    const dur = 8, vv = [["pane", .16, .3], ["latte", .52, .38], ["🎁 regalo", .7, .84]];
    const tel = (x, lato) => `<rect x="${x}" y="26" width="112" height="98" rx="14" fill="currentColor" fill-opacity=".07"/>` +
      vv.map(([v, a, b], i) => { const y = 52 + i * 26, t = lato ? b : a; return `<rect x="${x + 12}" y="${y - 11}" width="14" height="14" rx="4" fill="none" stroke="currentColor" stroke-opacity=".5" stroke-width="1.5"/>${T(x + 34, y, 11, v, { a: "start", b: 700 })}<g opacity="${fermo() ? 1 : 0}">${appare(t, dur)}${T(x + 19, y, 13, "✓", { b: 900, c: "#16a34a" })}<line x1="${x + 34}" y1="${y - 4}" x2="${x + 34 + v.length * 5.3}" y2="${y - 4}" stroke="currentColor" opacity=".5"/></g>`; }).join("");
    return S("Noi due: una lista sola, la spesa, i regali e le note, che si aggiorna su tutti e due i telefoni",
      T(180, 15, 14, "una lista sola, per tutti e due", { b: 800 }) + tel(40, 0) + tel(208, 1) +
      `<path d="M158,66 L202,66" stroke="${AC}" stroke-width="2" stroke-dasharray="3 3"/><polygon points="200,61 208,66 200,71" fill="${AC}"/><polygon points="160,79 152,84 160,89" fill="${AC}"/><path d="M158,84 L202,84" stroke="${AC}" stroke-width="2" stroke-dasharray="3 3"/>` +
      A(`<circle r="3.5" fill="${AC}" opacity="0">${ciclo("opacity", "0;0;1;1;0;0", "0;.17;.18;.29;.3;1", dur)}${moto("M158,66 L202,66", dur, "0;0;1;1", "0;.18;.29;1")}</circle><circle r="3.5" fill="${AC}" opacity="0">${ciclo("opacity", "0;0;1;1;0;0", "0;.39;.4;.51;.52;1", dur)}${moto("M202,84 L158,84", dur, "0;0;1;1", "0;.4;.51;1")}</circle>`));
  };

  /* Striscia di «tasti funzione» (FM_DISEGNI.tasti): fino a quattro riquadri animati, ognuno fa una cosa precisa della pagina e porta un dato vero.
     Ogni riquadro ha il suo gesto (salta, gira, batte, dondola) e si accendono uno dopo l'altro, come in Oggi. */
  const GESTI = { salta: (t, d) => `<animateTransform attributeName="transform" type="translate" values="0 0;0 0;0 -9;0 0;0 -4;0 0;0 0" keyTimes="0;${(t - .05).toFixed(2)};${t.toFixed(2)};${(t + .06).toFixed(2)};${(t + .1).toFixed(2)};${(t + .14).toFixed(2)};1" dur="${d}s" repeatCount="indefinite"/>`,
    gira: (t, d) => `<animateTransform attributeName="transform" type="rotate" values="0;0;360;360" keyTimes="0;${(t - .05).toFixed(2)};${(t + .12).toFixed(2)};1" dur="${d}s" repeatCount="indefinite"/>`,
    batte: (t, d) => `<animateTransform attributeName="transform" type="scale" values="1;1;1.28;1;1.14;1;1" keyTimes="0;${(t - .05).toFixed(2)};${t.toFixed(2)};${(t + .06).toFixed(2)};${(t + .1).toFixed(2)};${(t + .14).toFixed(2)};1" dur="${d}s" repeatCount="indefinite"/>`,
    dondola: (t, d) => `<animateTransform attributeName="transform" type="rotate" values="0;0;-16;14;-8;0;0" keyTimes="0;${(t - .05).toFixed(2)};${t.toFixed(2)};${(t + .06).toFixed(2)};${(t + .11).toFixed(2)};${(t + .15).toFixed(2)};1" dur="${d}s" repeatCount="indefinite"/>` };
  /* tes: fino a quattro [emoji, nome, riga con il dato vero, che cosa fa (data-vai), gesto, segno]; segno: "●" = sta succedendo adesso, oppure un numero (quanti).
     I testi arrivano anche dai dati (titoli di appuntamenti, squadre…): passano sempre da X() e vengono accorciati per stare nel riquadro. */
  const corto = (t, n) => { t = String(t == null ? "" : t); return t.length > n ? t.slice(0, n - 1).trimEnd() + "…" : t; };
  const tasti = (lab, titolo, tes) => { tes = (tes || []).filter(Boolean).slice(0, 4); const dur = 8, n = tes.length || 1, w = n > 3 ? 80 : n === 3 ? 108 : 164, passo = w + 4, x0 = (360 - (n * passo - 4)) / 2, na = w > 100 ? 17 : 12, nb = w > 100 ? 23 : 17;
    return S(X(lab), T(180, 14, 13.5, X(corto(titolo, 46)), { b: 800 }) + tes.map(([e, a, b, v, gesto, segno], i) => { const x = x0 + i * passo, t = .14 + i * (.66 / n), sg = segno == null ? "" : String(segno);
      return `<g data-vai="${X(v)}" role="button" tabindex="0" aria-label="${X(a + ": " + b)}" style="cursor:pointer"><rect x="${x}" y="24" width="${w}" height="80" rx="14" fill="${AC}" fill-opacity=".11"/>` +
        `<rect x="${x}" y="24" width="${w}" height="80" rx="14" fill="${AC}" fill-opacity=".22" stroke="${AC}" stroke-width="2.5" opacity="0">${lampo(t, dur)}</rect>` +
        `<g transform="translate(${x + w / 2} 51)"><g>${A((GESTI[gesto] || GESTI.salta)(t, dur))}<text x="0" y="9" font-size="26" text-anchor="middle">${X(e)}</text></g></g>` +
        T(x + w / 2, 82, 11.5, X(corto(a, na)), { b: 800 }) + T(x + w / 2, 95, 9.5, X(corto(b, nb)), { op: .78 }) +
        (sg === "●" ? `<circle cx="${x + w - 12}" cy="36" r="5" fill="#e03131">${A(`<animate attributeName="opacity" values="1;.25;1" dur="1.2s" repeatCount="indefinite"/>`)}</circle>`
          : sg ? `<circle cx="${x + w - 13}" cy="37" r="9.5" fill="#e03131"/><text x="${x + w - 13}" y="40.6" font-size="10.5" font-weight="800" text-anchor="middle" fill="#fff">${X(corto(sg, 2))}</text>` : "") + `</g>`; }).join(""), 108, "group"); };

  /* ⭐ Il mio angolo: le cose entrano nello zaino e la barra si riempie */
  D.angolo = () => {
    const dur = 8, co = ["📘", "✏️", "🍎", "⚽"], bx = 262, by = 82;
    return S("Il mio angolo: lo zaino per domani, con le cose da mettere dentro, e la settimana con scuola e attività",
      T(150, 15, 14, "lo zaino pronto per domani", { b: 800 }) +
      co.map((e, i) => { const x = 34 + i * 46, t1 = .1 + i * .18, t2 = t1 + .12;
        return fermo() ? E(x, 76, 22, e) + T(x, 96, 13, "✓", { b: 900, c: "#16a34a" }) : `${E(x, 76, 22, e, ciclo("opacity", "1;1;.25;.25;1", `0;${t1};${t2};.96;1`, dur))}<g opacity="0">${ciclo("opacity", "0;0;1;1;0;0", `0;${t1};${t1 + .01};${t2};${t2 + .01};1`, dur)}${E(0, 8, 20, e)}${moto(`M${x},68 Q${(x + bx) / 2},14 ${bx},${by - 6}`, dur, "0;0;1;1", `0;${t1};${t2};1`)}</g><g opacity="0">${appare(t2, dur)}${T(x, 96, 13, "✓", { b: 900, c: "#16a34a" })}</g>`; }).join("") +
      E(bx, by + 22, 58, "🎒") +
      `<rect x="${bx - 44}" y="114" width="88" height="10" rx="5" fill="currentColor" fill-opacity=".1"/><rect x="${bx - 44}" y="114" width="${fermo() ? 88 : 0}" height="10" rx="5" fill="#16a34a">${A(`<animate attributeName="width" values="0;0;22;22;44;44;66;66;88;88;0" keyTimes="0;.22;.23;.4;.41;.58;.59;.76;.77;.96;1" dur="${dur}s" repeatCount="indefinite"/>`)}</rect>` +
      T(34, 122, 10, "tocca quello che hai messo dentro", { a: "start", op: .75 }));
  };

  /* 💼 Turni: la settimana si riempie dei turni, con i colori di mattina, pomeriggio, notte e riposo */
  /* o.settimana (facoltativo): i 7 giorni veri da lunedì [{ l: "M"|"P"|"N"|"R"|"F"|"X"|"S"|"", h: "08:00", e: "🍝", oggi: true }]; senza, l'esempio animato */
  /* la legenda della settimana vera: solo i tipi di giorno che ci sono (mattina, pomeriggio, notte, riposo, ferie, permesso, malattia) */
  const legenda = ve => { const col = { M: "#f59e0b", P: "#2563eb", N: "#7c3aed", R: "#16a34a", F: "#0891b2", X: "#8e8e93", S: "#e11d48" },
      v = [["M", "mattina"], ["P", "pomeriggio"], ["N", "notte"], ["R", "riposo"], ["F", "ferie"], ["X", "permesso"], ["S", "malattia"]].filter(([k], i, tutti) => ve.some(g => g && g.l === k) || (i < 4 && !ve.some(g => g && tutti.some(([q]) => q === g.l)))), /* solo quello che c'è in settimana */
      testo = v.reduce((a, [, t]) => a + t.length * 6.1, 0), k = Math.min(1, (332 - v.length * 19 - 6 * (v.length - 1)) / testo), fs = 10.5 * k, /* tante voci: scritte più piccole, sempre su una riga */
      lar = v.map(([, t]) => 19 + t.length * 6.1 * k), gap = Math.min(26, Math.max(6, (332 - lar.reduce((a, b) => a + b, 0)) / Math.max(1, v.length - 1)));
    let x = 14 + Math.max(0, (332 - lar.reduce((a, b) => a + b, 0) - gap * (v.length - 1)) / 2); /* poche voci: vicine e al centro */ return v.map(([k, t], i) => { const h = `<rect x="${x.toFixed(1)}" y="100" width="14" height="14" rx="4" fill="${col[k]}"/>${T(x + 19, 111, fs, t, { a: "start", b: 700 })}`; x += lar[i] + gap; return h; }).join(""); };
  D.turni = (o) => {
    const dur = 8, gg = ["lun", "mar", "mer", "gio", "ven", "sab", "dom"], tu = ["M", "M", "P", "P", "N", "R", "R"], col = { M: "#f59e0b", P: "#2563eb", N: "#7c3aed", R: "#16a34a", F: "#0891b2", X: "#8e8e93", S: "#e11d48" }; /* ferie azzurro mare: non si confondono con la mattina */
    const ve = o && Array.isArray(o.settimana) && o.settimana.length === 7 && o.settimana.some(x => x && (x.l || x.e)) ? o.settimana : null;
    if (!ve && o && o.vuoto) return S("Turni: " + (o.titolo || "la settimana") + ". " + o.vuoto, T(180, 15, 14, o.titolo || "la settimana", { b: 800 }) + T(180, 38, 13, o.vuoto, { op: .75, b: 600 }), 48);
    if (ve) { const IC = { R: "😴", F: "🏖️", X: "📝", S: "🤒" };
      return S("Turni: " + (o.titolo || "la tua settimana, con i turni di lavoro, i riposi e gli appuntamenti di famiglia"),
        T(180, 15, 14, o.titolo || "la tua settimana: turni e famiglia", { b: 800 }) +
        ve.map((g, i) => { const x = 14 + i * 48, c = col[g.l];
          return `${T(x + 22, 34, 9.5, gg[i], { op: g.oggi ? 1 : .7, b: g.oggi ? 900 : 600 })}<rect x="${x}" y="40" width="44" height="54" rx="9" fill="currentColor" fill-opacity=".07"${g.oggi ? ` stroke="${AC}" stroke-width="2"` : ""}/>` +
            (c ? `<rect x="${x + 4}" y="44" width="36" height="46" rx="7" fill="${c}" fill-opacity=".85"/>` + (IC[g.l] ? E(x + 22, 72, 17, IC[g.l]) : T(x + 22, 68, 17, g.l, { b: 900, c: "#fff" }) + (g.h ? T(x + 22, 84, 9.5, X(g.h), { b: 800, c: "#fff" }) : "")) : "") +
            (g.e ? `<circle cx="${x + 40}" cy="44" r="8.5" fill="var(--fm-bg, #fff)" stroke="currentColor" stroke-opacity=".18"/>${E(x + 40, 47.5, 9.5, X(String(g.e).slice(0, 4)))}` : ""); }).join("") +
        legenda(ve), 118);
    }
    return S("Turni: i turni di lavoro della settimana, mattina, pomeriggio, notte e riposo, a colpo d'occhio",
      T(180, 15, 14, "i turni della settimana, a colpo d'occhio", { b: 800 }) +
      gg.map((g, i) => { const x = 14 + i * 48, c = col[tu[i]];
        return `${T(x + 22, 34, 9.5, g, { op: .7 })}<rect x="${x}" y="40" width="44" height="54" rx="9" fill="currentColor" fill-opacity=".07"/>` +
          `<g opacity="${fermo() ? 1 : 0}">${appare(.08 + i * .1, dur)}<rect x="${x + 4}" y="44" width="36" height="46" rx="7" fill="${c}" fill-opacity=".85"/>${T(x + 22, 74, 18, tu[i], { b: 900, c: "#fff" })}</g>`; }).join("") +
      [["M", "mattina", 16], ["P", "pomeriggio", 100], ["N", "notte", 206], ["R", "riposo", 280]].map(([k, t, x]) => `<rect x="${x}" y="106" width="14" height="14" rx="4" fill="${col[k]}"/>${T(x + 19, 117, 10.5, t, { a: "start", b: 700 })}`).join(""));
  };

  /* 🧭 Regia: al centro la regia, intorno la famiglia; i dati vanno e vengono */
  D.regia = () => {
    const dur = 4, cx = 140, cy = 70, P = [[52, 44], [62, 108], [218, 108], [228, 44], [140, 114]], fac = ["👩", "👧", "👦", "👨", "🧑"];
    return S("Regia: al centro la regia della famiglia, con le richieste, i moduli da accendere e le statistiche; intorno i telefoni di tutti, collegati",
      T(18, 15, 14, "la regia: tutta la famiglia", { a: "start", b: 800 }) +
      P.map(([x, y]) => `<line x1="${cx}" y1="${cy}" x2="${x}" y2="${y}" stroke="currentColor" stroke-width="1.5" stroke-dasharray="3 4" opacity=".35"/>`).join("") +
      (fermo() ? "" : P.map(([x, y], i) => `<circle r="3" fill="${AC}">${moto(i % 2 ? `M${cx},${cy} L${x},${y}` : `M${x},${y} L${cx},${cy}`, dur + i * .4)}</circle>`).join("")) +
      `<circle cx="${cx}" cy="${cy}" r="22" fill="#f5b700" fill-opacity=".18" stroke="#d99a00" stroke-width="2.5"/>${E(cx, cy + 8, 22, "🧭")}` +
      P.map(([x, y], i) => `<circle cx="${x}" cy="${y}" r="12" fill="currentColor" fill-opacity=".10" stroke="currentColor" stroke-opacity=".35"/>${E(x, y + 5, 13, fac[i])}`).join("") +
      [["📥", "richieste", 40], ["🧩", "moduli", 72], ["📊", "statistiche", 104]].map(([e, t, y], i) => `<g>${A(`<animate attributeName="opacity" values=".55;.55;1;1;.55;.55" keyTimes="0;${i / 3};${i / 3 + .04};${i / 3 + .3};${i / 3 + .33};1" dur="9s" repeatCount="indefinite"/>`)}<rect x="262" y="${y - 14}" width="92" height="22" rx="11" fill="#d99a00" fill-opacity=".20"/>${T(272, y + 1, 10.5, e + " " + t, { a: "start", b: 800 })}</g>`).join(""));
  };

  /* ---------- icone della barra in basso ---------- */
  const GLIFI = {
    oggi: { l: `<path d="M3.5 11.2 12 4.3l8.5 6.9"/><path d="M5.8 9.6V19.2a1 1 0 0 0 1 1h3.7v-5.4h3v5.4h3.7a1 1 0 0 0 1-1V9.6"/><circle cx="18.6" cy="4.6" r="1.6"/>`,
      p: `<path d="M12 3.4 2.9 10.8l1.3 1.6 1.1-.9V19.4c0 1 .8 1.8 1.8 1.8h3.6v-5.6h2.6v5.6h3.6c1 0 1.8-.8 1.8-1.8v-7.9l1.1.9 1.3-1.6z"/><circle cx="19" cy="4.4" r="1.9"/>` },
    muoviti: { l: `<rect x="5.5" y="6.5" width="13" height="12" rx="3"/><rect x="7.8" y="8.8" width="8.4" height="3.8" rx="1"/><path d="M9.5 3.5h5M12 3.5v3M9 16h.01M15 16h.01M8.5 18.5 7 21M15.5 18.5 17 21"/>`,
      p: `<path d="M9.5 2.6h5v1.8h-1.6V5.6h1.6a4.5 4.5 0 0 1 4.5 4.5v6a3 3 0 0 1-2 2.8l1.3 2.2-1.6.9-1.6-2.8H9.2l-1.6 2.8-1.6-.9 1.3-2.2a3 3 0 0 1-2-2.8v-6a4.5 4.5 0 0 1 4.5-4.5h1.6V4.4H9.5zM8 8.5v4h8v-4zm1 7.8a1 1 0 1 0 0-2 1 1 0 0 0 0 2zm6 0a1 1 0 1 0 0-2 1 1 0 0 0 0 2z"/>` },
    messaggi: { l: `<path d="M5.5 4.8h13a2 2 0 0 1 2 2v7.4a2 2 0 0 1-2 2h-6.8L7 19.8v-3.6H5.5a2 2 0 0 1-2-2V6.8a2 2 0 0 1 2-2z"/><path d="M8.3 10.5h.01M12 10.5h.01M15.7 10.5h.01"/>`,
      p: `<path d="M5.5 3.9h13a2.9 2.9 0 0 1 2.9 2.9v7.4a2.9 2.9 0 0 1-2.9 2.9h-6.5L6.1 21.4v-4.3h-.6a2.9 2.9 0 0 1-2.9-2.9V6.8a2.9 2.9 0 0 1 2.9-2.9zM8.3 11.8a1.3 1.3 0 1 0 0-2.6 1.3 1.3 0 0 0 0 2.6zm3.7 0a1.3 1.3 0 1 0 0-2.6 1.3 1.3 0 0 0 0 2.6zm3.7 0a1.3 1.3 0 1 0 0-2.6 1.3 1.3 0 0 0 0 2.6z"/>` },
    calendario: { l: `<rect x="3.8" y="5.3" width="16.4" height="15" rx="2.6"/><path d="M3.8 9.8h16.4M8.3 3.3v4M15.7 3.3v4"/><rect x="13.2" y="13.2" width="3.6" height="3.6" rx=".8" fill="currentColor" stroke="none"/>`,
      p: `<path d="M7.4 2.6h1.8v2h5.6v-2h1.8v2h.8a3.4 3.4 0 0 1 3.4 3.4v1.2H3.2V8a3.4 3.4 0 0 1 3.4-3.4h.8zM3.2 10.9h17.6v6.8a3.4 3.4 0 0 1-3.4 3.4H6.6a3.4 3.4 0 0 1-3.4-3.4zm10 2.3v3.6h3.6v-3.6z"/>` },
    regia: { l: `<circle cx="12" cy="12" r="8.6"/><path d="m15.6 8.4-2.3 4.9-4.9 2.3 2.3-4.9z"/><path d="M12 2.6v1.6M12 19.8v1.6M2.6 12h1.6M19.8 12h1.6"/>`,
      p: `<path d="M12 2.4a9.6 9.6 0 1 1 0 19.2 9.6 9.6 0 0 1 0-19.2zm4.4 5.2-6.4 3-3 6.4 6.4-3zM12 13.2a1.2 1.2 0 1 1 0-2.4 1.2 1.2 0 0 1 0 2.4z"/>` }
  };
  const COL = { oggi: "#ff9500", muoviti: "#34c759", messaggi: "#0a84ff", calendario: "#ff3b30", regia: "#d99a00" };
  /* «linea»: contorno, e pieno nel colore dell'app quando la pagina è aperta; «tessera»: piccola tessera colorata come le icone dell'iPhone */
  function icona(k, stile, acceso) {
    const g = GLIFI[k]; if (!g) return "";
    if (stile === "tessera") return `<svg class="fm-ico tessera" viewBox="0 0 30 30" width="30" height="30" aria-hidden="true"><rect width="30" height="30" rx="8" fill="${acceso ? COL[k] : "currentColor"}" fill-opacity="${acceso ? 1 : .14}"/><g transform="translate(3,3)" fill="${acceso ? "#fff" : "currentColor"}">${g.p}</g></svg>`;
    return `<svg class="fm-ico" viewBox="0 0 24 24" width="26" height="26" aria-hidden="true">${acceso ? `<g fill="currentColor">${g.p}</g>` : `<g fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${g.l}</g>`}</svg>`;
  }

  /* dati del disegno del Calendario, dal motore di Family (stessi in Muoviti e nelle app di tutti) */
  const EMO = /^(\p{Extended_Pictographic}(?:\uFE0F|\u200D\p{Extended_Pictographic})*)\s*/u;
  function datiCalendario(FM) {
    const emo = x => { const m = EMO.exec(FM.titoloEv(x)); return m ? m[1] : String(((FM.TIPI_CAL || {})[x.k] || "🍝 ")).split(" ")[0]; };
    const n = new Date(), lun = new Date(n.getFullYear(), n.getMonth(), n.getDate() - ((n.getDay() + 6) % 7)), fine = new Date(lun.getFullYear(), lun.getMonth(), lun.getDate() + 7);
    const ev = FM.eventi().filter(x => { const t = new Date(x.q); return t >= lun && t < fine; }), pe = FM.prossimoEvento();
    const quando = q => { const d = new Date(q); return isNaN(d) ? "" : ["dom", "lun", "mar", "mer", "gio", "ven", "sab"][d.getDay()] + " " + d.getDate() + " " + (FM.MESI3 ? FM.MESI3[d.getMonth()] : "") + ", " + String(d.getHours()).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0"); };
    const turni = {}; if (FM.turnoDel) for (let i = 0; i < 7; i++) { const d = new Date(lun.getFullYear(), lun.getMonth(), lun.getDate() + i), k = FM.iso(d), t = FM.turnoDel(k); if (t) turni[k] = FM.turnoCorto(t); }
    return { turni, eventi: ev.map(x => ({ d: x.q.slice(0, 10), e: emo(x) })), prossimo: pe ? { e: emo(pe), t: FM.titoloEv(pe).replace(EMO, ""), q: quando(pe.q), n: ["cena", "festa"].includes(pe.k || "cena") ? FM.presenti(pe) : null } : null };
  }
  /* dati del disegno dei Turni: la settimana vera (turni dal proprio file, appuntamenti di famiglia) */
  function datiTurni(FM, chi) {
    if (!FM.turnoDel) return {};
    if (chi && chi !== "r" && FM.datiModuloTutti) { /* Regia che guarda i turni di un altro: la sua settimana, senza gli appuntamenti di Marco */
      const n = new Date(), lun = new Date(n.getFullYear(), n.getMonth(), n.getDate() - ((n.getDay() + 6) % 7)), oggi = FM.iso(n), tt = ((FM.datiModuloTutti("turni") || {})[chi] || {}).turni || {};
      return { titolo: "la settimana di " + String(FM.nome(chi)).replace(/[<>&"]/g, ""), vuoto: "Nessun turno segnato questa settimana", settimana: Array.from({ length: 7 }, (_, i) => { const k = FM.iso(new Date(lun.getFullYear(), lun.getMonth(), lun.getDate() + i)), t = tt[k] && typeof tt[k] === "object" ? tt[k] : null;
        let l = ""; if (t) { if (t.tipo === "lavoro") { const h = parseInt(String(t.da || "").slice(0, 2), 10); l = isNaN(h) ? "M" : h >= 19 || h < 4 ? "N" : h >= 12 ? "P" : "M"; } else l = { riposo: "R", ferie: "F", permesso: "X", malattia: "S" }[t.tipo] || ""; }
        return { l, h: t && t.tipo === "lavoro" ? t.da || "" : "", e: "", oggi: k === oggi }; }) };
    } const n = new Date(), lun = new Date(n.getFullYear(), n.getMonth(), n.getDate() - ((n.getDay() + 6) % 7)), oggi = FM.iso(n);
    const emo = x => { const m = EMO.exec(FM.titoloEv(x)); return m ? m[1] : String(((FM.TIPI_CAL || {})[x.k] || "🍝 ")).split(" ")[0]; };
    return { ...(FM.io && FM.io() === "r" ? { vuoto: "Nessun turno segnato questa settimana" } : {}) /* in Regia niente settimana d'esempio: sembrerebbero turni veri */, settimana: Array.from({ length: 7 }, (_, i) => { const d = new Date(lun.getFullYear(), lun.getMonth(), lun.getDate() + i), k = FM.iso(d), t = FM.turnoDel(k), ev = FM.eventiDelGiorno(k);
      let l = ""; if (t) { if (t.tipo === "lavoro") { const h = parseInt(String(t.da || "").slice(0, 2), 10); l = isNaN(h) ? "M" : h >= 19 || h < 4 ? "N" : h >= 12 ? "P" : "M"; } else l = { riposo: "R", ferie: "F", permesso: "X", malattia: "S" }[t.tipo] || ""; }
      return { l, h: t && t.tipo === "lavoro" ? t.da || "" : "", e: ev.length ? emo(ev[0]) : "", oggi: k === oggi }; }) };
  }
  /* 💬 Messaggi, «? Come si usa» (25/12/2026): un telefono disegnato che risponde ai tocchi. Sei argomenti (l'ultimo, «Limiti», dal 26/12/2026: che cosa la chat non fa); la manina dice che cosa toccare, la frase sopra che cosa
     è successo. È un esempio: non manda e non salva niente. Le parole dei tasti sono quelle della chat vera (le confronta messaggi_guida_t). A che punto si è arrivati
     resta in GD: la pagina intorno si può riscrivere senza ricominciare. Ogni argomento: via = da dove si parte, tel = il telefono, su = [che cosa toccare, la frase],
     tocca = che cosa succede, poi = il passo che va avanti da solo. */
  const GD = { k: "scrivi", s: null }, GENTE = [["Anna", "#b3403c"], ["Bice", "#1f6cb0"], ["Carlo", "#17794a"]], PRONTE = ["👍 Ok", "✅ Ci sono", "⏰ Faccio tardi"];
  const gdT = (a, t, cls = "", altro = "") => `<button type="button"${cls && ` class="${cls}"`} data-ga="${a}"${altro}>${t}</button>`;
  /* un fumetto: di chi è (nessuno = mio), il testo, l'ora con le spunte; a = si può toccare */
  const gdB = o => { const t = o.a ? "button" : "div"; return `<${t}${o.a ? ` type="button" data-ga="${o.a}"` : ""} class="gd-b${o.da ? "" : " mio"}${o.sel ? " sel" : ""}${o.rz ? " rz" : ""}">${o.da ? `<b>${o.da}</b>` : ""}${o.cit ? `<em>↩ ${o.cit}</em>` : ""}${o.x}<i>${o.o}</i>${o.rz ? `<u>${o.rz}</u>` : ""}</${t}>`; };
  const gdAlto = (t, x) => `<div class="gd-fi">📌<span>${t}</span>${x || ""}</div>`, gdFila = (cls, b) => `<div class="${cls}">${b.join("")}</div>`;
  const gdCasella = (t, ok) => `<div class="gd-ca">${gdT("casella", t || "Scrivi a tutti…", "gd-tx" + (t ? "" : " vuota"))}${gdT("invia", ok || "➤", "gd-vi", ` aria-label="${ok ? "Salva la modifica" : "Invia"}"`)}</div>`;
  const gdAzioni = mio => `<div class="gd-az">${gdFila("gd-rz", ["❤️", "👍", "😂", "😮", "🙏", "✅"].map((e, i) => gdT("z" + i, e)))}${gdFila("gd-tt", [gdT("rispondi", "↩︎ Rispondi"), gdT("fissa", "📌 In alto")].concat(mio ? [gdT("modifica", "✏️ Modifica"), gdT("elimina", "🗑 Elimina")] : []))}</div>`;
  /* col 🔔 campanello collegato da Regia (1/1/2027) un avviso c'è, e il numero sull'icona cambia anche ad app chiusa */
  const suona = () => !!(window.FM && FM.campanello && FM.campanello.collegato());
  /* «Limiti»: il riquadro (segno, nome) e la frase; i 300 sono MAXMSG del motore (lo confronta messaggi_guida_t), il pallino è quello delle Impostazioni */
  const limiti = () => [["✍️", "Solo testo", "Qui si scrive soltanto: niente foto, video o vocali."], ["300", "messaggi a testa", "Di ognuno restano gli ultimi 300: i più vecchi spariscono per tutti."],
    suona() ? ["🔔", "Avviso con il nome", "Dice chi scrive, non il testo. «🔔 Chiama tutti» è sopra la casella: manda frasi pronte."] : ["🔕", "Nessun avviso", "Con l'app chiusa non arriva niente: i messaggi nuovi si vedono aprendola."],
    ['<span class="gd-ic"><s>2</s></span>', suona() ? "Numero sull'icona" : "Pallino sull'icona", suona() ? "Cambia anche ad app chiusa, con l'avviso. Si attivano all'apertura o da Impostazioni." : "Si attiva da Impostazioni. Ad app chiusa il numero non cambia da solo."]];
  const PROPOSTE = { anna: ["Anna propone", "🍝 Cena", "sabato, ore 20", [0, 1]], mia: ["Proponi tu", "🎉 Festa", "domenica, ore 16", [0, 2]], sond: ["Chiedi tu", "📊 Mare o montagna?", "", [1, 0]] };
  const SCENE = {
    scrivi: { n: "Scrivi",
      via: () => ({ t: "", m: [] }),
      tel: s => [gdB({ da: "Bice", x: "Ceniamo tutti insieme?", o: "18:31" }), gdB({ da: "Anna", x: "Compro io il pane?", o: "18:40" })].concat(s.m.map(m => gdB({ x: m.x, o: "18:42 " + (m.ok ? "✓" : "🕓 invio…") }))).slice(-3).join("") + gdFila("gd-ra", PRONTE.map((t, i) => gdT("r" + i, t))) + gdCasella(s.t),
      su: s => { const u = s.m[s.m.length - 1]; return s.t ? ["invia", "Per mandarlo <b>tocca ➤</b>. Finché non lo mandi resta qui, anche se chiudi l'app."] : !u ? ["r0", "Scrivi nella casella, o usa una risposta pronta: <b>tocca 👍 Ok</b>."] : u.ok ? ["", "✓ È arrivato: lo leggono tutti quelli che hanno la chat."] : ["", "🕓 Sta partendo, un attimo…"]; },
      tocca: (s, a) => { if (a[0] === "r") { if (s.t.length < 16) s.t = (s.t + " " + PRONTE[a[1]]).trim(); } else if (a === "casella") s.t = s.t || "Sì, grazie!"; else if (s.t) { s.m.push({ x: s.t }); s.t = ""; } },
      poi: s => s.m.some(m => !m.ok) && (() => s.m.forEach(m => { m.ok = true; })) },
    spunte: { n: "Spunte",
      via: () => ({ rete: false, l: [], chi: "" }),
      tel: s => gdT("rete", s.rete ? "📶 C'è la rete" : "📵 Manca la rete", "gd-re", s.rete ? " disabled" : "") + gdFila("gd-le", [["🕓", "aspetta"], ["✓", "arrivato"], ["✓✓", "letto"]].map(([c, t], i) => `<span${i === (!s.rete ? 0 : s.l.length ? 2 : 1) ? ' class="on"' : ""}><b>${c}</b> ${t}</span>`)) + gdB({ x: "Arrivo alle otto", o: "18:42 " + (!s.rete ? "🕓 in attesa della rete" : !s.l.length ? "✓" : s.l.length < 3 ? `✓✓ ${s.l.length}/3` : "<strong>✓✓</strong>") }) +
        gdFila("gd-pe", GENTE.map(([n, c], i) => gdT("l" + i, `<s style="background:${c}">${n[0]}</s>${n}<small>${s.l.includes(i) ? "ha letto" : "apre la chat"}</small>`, "", s.l.includes(i) ? " disabled" : ""))),
      su: s => { const n = s.l.length, i = [0, 1, 2].find(x => !s.l.includes(x)); return !s.rete ? ["rete", s.chi ? `${s.chi} non lo vede ancora: è fermo sul tuo telefono. <b>Rimetti la rete.</b>` : "🕓 Senza rete aspetta, poi parte da solo con l'app aperta. <b>Rimetti la rete.</b>"]
        : !n ? ["l0", "✓ vuol dire arrivato. Ora <b>tocca Anna</b>: è come se aprisse la chat."] : n < 3 ? ["l" + i, `✓✓ ${n}/3: ${n === 1 ? "l'ha letto una persona" : "l'hanno letto due persone"} su tre. <b>Tocca ${GENTE[i][0]}.</b>`] : ["", "✓✓ senza numeri: letto da tutti. Toccando il messaggio vedi i nomi."]; },
      tocca: (s, a) => { if (a === "rete") s.rete = true; else if (s.rete) s.l.push(+a[1]); else s.chi = GENTE[a[1]][0]; } },
    tocca: { n: "Tocca",
      via: () => ({ sel: "", rz: "", alto: false, ri: false, ed: false, via: false, ba: "", f: "" }),
      tel: s => (s.alto ? gdAlto("<b>Anna:</b> Stasera pizza?", gdT("sfissa", "✕", "", ` aria-label="Togli dall'alto"`)) : "") + (s.sel || s.ba || s.alto ? "" : gdB({ da: "Carlo", x: "Sono appena uscito", o: "18:31" })) + (s.alto && s.sel === "mio" ? "" : gdB({ da: "Anna", x: "Stasera pizza?", o: "18:40", a: "anna", sel: s.sel === "anna", rz: s.rz })) + (s.sel === "anna" ? gdAzioni() : "") +
        (s.via ? "" : gdB({ x: s.ed ? "Porto il gelato" : "Porto il dolce", o: (s.ed ? "modificato " : "") + "18:42 ✓✓", a: "mio", sel: s.sel === "mio" })) + (s.sel === "mio" ? gdAzioni(true) : "") + (s.ri && !s.sel && !s.ba ? gdB({ cit: "Anna: Stasera pizza?", x: "Sì, alle 20", o: "18:43 ✓" }) : "") +
        (s.ba ? `<div class="gd-fi gd-ba">${s.ba === "ri" ? "↩<span><b>Anna:</b> Stasera pizza?</span>" : "✏️<span><b>Modifica:</b> Porto il dolce</span>"}</div>` + gdCasella(s.ba === "ri" ? "Sì, alle 20" : "Porto il gelato", s.ba === "mo" && "✓") : ""),
      su: s => { const poi = s.ed || s.via ? "" : "mio"; return s.ba === "ri" ? ["invia", "Scrivi la risposta e <b>tocca ➤</b>: sopra resta la frase di Anna."] : s.ba ? ["invia", "Il testo torna nella casella: si corregge e poi <b>si tocca ✓</b>."]
        : s.sel === "anna" ? (!s.rz ? ["z0", "Compaiono i tasti: una reazione, una risposta, o in alto per tutti. <b>Prova il ❤️.</b>"] : !s.ri ? ["rispondi", "<b>Prova «↩︎ Rispondi»</b>: si capisce subito a che cosa rispondi."] : ["fissa", "<b>Prova «📌 In alto»</b>: per le cose da non perdere di vista."])
        : s.sel ? (s.ed ? ["elimina", "<b>Prova «🗑 Elimina»</b>: nella chat vera prima ti chiede se sei sicuro."] : ["modifica", "Questo è tuo: si può anche correggere o eliminare. <b>Prova «✏️ Modifica».</b>"])
        : { rz: [poi, "La vedono tutti; toccandola di nuovo si toglie." + (poi && " <b>Ora tocca il messaggio tuo.</b>")], nz: [poi, "Reazione tolta. " + (poi ? "<b>Ora tocca il messaggio tuo.</b>" : "Si può cambiare quando si vuole.")], ri: [poi, "Chi legge vede a quale messaggio hai risposto." + (poi && " <b>Ora tocca il messaggio tuo.</b>")],
          al: [poi, "In cima per tutti, finché non tocchi ✕ o ne metti un altro." + (poi && " <b>Ora tocca il tuo.</b>")], sf: [poi, "Tolto dall'alto: il messaggio resta al suo posto nella chat."], ed: ["", "Corretto sui telefoni di tutti. Prova anche ↩︎ Rispondi, 📌 In alto e 🗑 Elimina."], el: ["", "Eliminato: sparisce anche dai telefoni degli altri."] }[s.f] || ["anna", "Per fare qualcosa con un messaggio basta toccarlo. <b>Tocca quello di Anna.</b>"]; },
      tocca: (s, a) => { const chi = s.sel; if (a === "anna" || a === "mio") { s.ba = ""; s.sel = chi === a ? "" : a; return; }
        if (a === "casella") return; s.sel = "";
        if (a === "invia") { s.f = s.ba === "ri" ? "ri" : "ed"; if (s.ba === "ri") s.ri = true; else s.ed = true; s.ba = ""; } else if (a === "rispondi" || a === "modifica") s.ba = a.slice(0, 2);
        else if (a === "fissa" || a === "sfissa") { s.alto = a === "fissa"; s.f = s.alto ? "al" : "sf"; } else if (a === "elimina") { s.via = true; s.f = "el"; }
        else { const e = ["❤️", "👍", "😂", "😮", "🙏", "✅"][a[1]]; s.f = s.rz === e ? "nz" : "rz"; s.rz = s.rz === e ? "" : e; } } },
    decidi: { n: "Decidi",
      via: () => ({ p: "anna", io: -1, altri: false, scegli: false, dec: -1 }),
      tel: s => { const [chi, che, q, alt] = PROPOSTE[s.p], sond = s.p === "sond", O = sond ? ["Mare", "Montagna"] : ["✓ Ci sono", "? Forse", "✗ No"], R = sond ? O : ["✓ Ci sono", "? Forse", "✗ Non riesce"], v = [["Anna", s.p === "anna" || s.altri ? alt[0] : -1], ["tu", s.io], ["Carlo", s.altri ? alt[1] : -1]], no = v.filter(x => x[1] < 0).map(x => x[0]);
        return (s.dec >= 0 ? gdAlto(`<b>Deciso:</b> ${sond ? O[s.dec] + " · " + che.slice(3) : che}`) : "") + `<div class="gd-cr"><b>${chi}</b><strong>${che}${q && ` <em>${q}</em>`}</strong>` + gdFila("gd-ri" + (sond ? " due" : ""), O.map((t, i) => gdT("v" + i, t, "", ` aria-pressed="${s.io === i}"${s.dec >= 0 ? " disabled" : ""}`))) +
          O.map((_, i) => { const n = v.filter(x => x[1] === i).map(x => x[0]); return n.length ? `<small>${R[i]}: ${n.join(", ")}</small>` : ""; }).join("") + `<small>${no.length ? `⏳ ${no.length > 1 ? "Mancano" : "Manca"}: ${no.join(", ")}` : sond ? "Hanno votato tutti" : "Hanno risposto tutti"}</small>` +
          (s.dec >= 0 ? "" : gdT("deciso", s.scegli ? "Annulla" : sond ? "📌 Deciso…" : "📌 Deciso: metti in alto", "gd-de")) + `</div>` + gdFila("gd-ra", [gdT("anna", "🍝 Proponi"), gdT("sond", "📊 Sondaggio")]); },
      su: s => s.dec >= 0 ? ["", `In cima per tutti${s.p === "sond" ? "" : ", e nel Calendario"}. Per proporre tu: 🍝 e 📊, sopra la casella.`] : s.scegli ? ["v1", "Adesso <b>tocca la risposta che vale per tutti</b>."] : s.io < 0 ? ["v0", s.p === "sond" ? "Una domanda con le risposte già pronte: <b>tocca la tua</b>." : "Anna propone una cena: si risponde con un tocco. <b>Tocca «✓ Ci sono».</b>"]
        : !s.altri ? ["", s.p === "mia" ? "La proposta è partita, e tu ci sei già. Ora rispondono gli altri…" : "Si vede chi ha risposto e chi manca. Aspettiamo gli altri…"] : ["deciso", s.p === "sond" ? "Hanno votato tutti: <b>tocca «📌 Deciso…»</b> per chiudere." : "Hanno risposto tutti: <b>tocca «📌 Deciso»</b> per metterla in alto."],
      tocca: (s, a) => { if (a === "anna" || a === "sond") Object.assign(s, { p: a === "sond" ? "sond" : "mia", io: a === "sond" ? -1 : 0, altri: false, scegli: false, dec: -1 }); else if (a !== "deciso") { if (s.scegli) { s.dec = +a[1]; s.scegli = false; } else s.io = +a[1]; } else if (s.p === "sond") s.scegli = !s.scegli; else s.dec = 0; },
      poi: s => s.io >= 0 && !s.altri && s.dec < 0 && (() => { s.altri = true; }) },
    nuovi: { n: "Nuovi",
      via: () => ({ p: 0 }),
      tel: s => { const n = [3, 2, 0][s.p], num = n ? `<s>${n}</s>` : "";
        return (s.p ? "" : `<div class="gd-og" aria-hidden="true"><span>🚋<br>4 minuti</span><span>💬<br>3 da leggere</span><span>🗓️<br>domenica</span><span>☀️<br>18 gradi</span></div>`) + (s.p === 1 ? gdB({ da: "Carlo", x: "Buongiorno!", o: "9:10" }) + `<div class="gd-nu"><span>Nuovi messaggi</span></div>` : "") + (s.p ? gdB({ da: "Bice", x: "Domenica venite da noi?", o: "12:30" }) : "") +
          (s.p > 1 ? gdB({ da: "Anna", x: "Sì! Porto io il dolce", o: "12:34" }) + gdB({ da: "Carlo", x: "Ci sono anch'io", o: "12:41" }) : "") + (s.p === 1 ? gdT("giu", "↓ 2 nuovi", "gd-gi") : "") +
          gdFila("gd-na", [`<span${s.p ? "" : ' class="on"'}><em>🏠</em>Oggi</span><span><em>🚋</em>Muoviti</span>`, s.p ? `<span class="on"><em>💬</em>Messaggi${num}</span>` : gdT("msg", `<em>💬</em>Messaggi${num}`), `<span><em>🗓️</em>Calendario</span>`]); },
      su: s => [["msg", "Il numero dice quanti messaggi non hai ancora letto. <b>Tocca 💬 Messaggi.</b>"], ["giu", "Si apre dal primo che non hai letto, sotto «Nuovi messaggi». <b>Tocca ↓</b> per gli altri."], ["", "Letti tutti: il numero sparisce. " + (suona() ? "Ad app chiusa arriva un avviso, se l'hai attivato." : "Con l'app chiusa non arrivano avvisi.")]][s.p],
      tocca: s => { s.p++; } },
    limiti: { n: "Limiti",
      via: () => ({ v: [], u: -1 }),
      tel: s => gdFila("gd-li", limiti().map(([e, t], i) => gdT("f" + i, `<em aria-hidden="true">${e}</em>${t}`, s.v.includes(i) ? "on" : "", /^\d+$/.test(e) ? ` aria-label="${e} ${t}"` : ""))), /* il segno è un disegno e non si legge ad alta voce; il 300 invece fa parte del nome */
      su: s => { const L = limiti(), i = L.findIndex((_, x) => !s.v.includes(x)); return [i < 0 ? "" : "f" + i, s.u < 0 ? "Quattro cose da sapere su questa chat. <b>Tocca la prima.</b>" : L[s.u][2]]; },
      tocca: (s, a) => { s.u = +a[1]; if (!s.v.includes(s.u)) s.v.push(s.u); } }
  };
  function stileGuida() { if (document.getElementById("fmGuida")) return; const st = document.createElement("style"), scuro = "--gs:#1c1c1e;--gb:#2f2f32;--gl:#3d3d41"; st.id = "fmGuida"; st.textContent = `
.gd{container-type:inline-size;color:var(--fm-ink,#1c1c1e)}.gd-in{display:grid;grid-template-columns:minmax(0,1fr);gap:10px}
.gd-te{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:5px}.fm .gd button{margin:0;box-shadow:none;text-shadow:none}
.fm .gd-te button{min-width:0;min-height:44px;padding:4px 0;border-radius:12px;background:color-mix(in srgb,var(--fm-ink,#1c1c1e) 7%,transparent);color:var(--fm-ink,#1c1c1e);font-size:14px;line-height:1.15}.fm .gd-te button[aria-selected=true]{background:color-mix(in srgb,var(--a) 24%,transparent);box-shadow:inset 0 0 0 2px var(--a)}
.fm .gd p.gd-di{display:grid;align-items:center;min-height:2.7em;margin:0;font-size:17px;line-height:1.35;color:var(--fm-ink,#1c1c1e)}
.gd-pi{display:flex;align-items:center;gap:12px;font-size:14px;line-height:1.3;color:var(--fm-mut,#5a5a60)}.gd-pi span{flex:1}.fm .gd-pi button{flex:none;min-height:44px;padding:8px 14px;border-radius:12px;background:color-mix(in srgb,var(--fm-ink,#1c1c1e) 9%,transparent);color:var(--fm-ink,#1c1c1e);font-size:15px}.fm .gd-pi button.ok{background:var(--a);color:#fff}
/* il telefono: alto sempre uguale, i messaggi partono dal basso come nella chat; col tema scuro è grigio, non nero */
.gd-tel{--gs:var(--fm-bg,#fff);--gb:var(--fm-card,#f5f5f7);--gl:var(--fm-line,#e3e3e8)}:root[data-tema=scuro] .gd-tel{${scuro}}@media (prefers-color-scheme:dark){:root:not([data-tema=chiaro]) .gd-tel{${scuro}}}
.gd-tel{box-sizing:border-box;display:flex;flex-direction:column;justify-content:flex-end;gap:7px;width:100%;max-width:380px;min-height:312px;margin:0 auto;padding:10px;border:3px solid color-mix(in srgb,var(--fm-ink,#1c1c1e) 28%,transparent);border-radius:26px;background:var(--gs);font-size:16px;line-height:1.3}
.fm .gd-b{position:relative;align-self:flex-start;max-width:88%;padding:6px 10px;border-radius:14px;background:var(--gb);color:var(--fm-ink,#1c1c1e);font-size:16px;font-weight:400;line-height:1.3;text-align:left}.fm button.gd-b{min-height:44px}.fm .gd-b.mio{align-self:flex-end;background:var(--a);color:#fff}
.gd-b b{display:block;font-size:14px}.gd-b i{float:right;margin:5px 0 0 9px;font-size:13px;line-height:1.2;font-style:normal;color:var(--fm-mut,#5a5a60)}.gd-b.mio i{color:#fff}.gd-b em{display:block;margin-bottom:3px;padding:3px 8px;border-left:3px solid currentColor;border-radius:6px;background:rgba(0,0,0,.18);font-size:14px;font-style:normal}
.gd-b.rz{margin-bottom:15px}.gd-b u{position:absolute;left:8px;bottom:-16px;padding:1px 7px;border-radius:10px;background:var(--gs);box-shadow:0 0 0 1px var(--gl);font-size:14px;line-height:1.4;text-decoration:none}.fm .gd button.gd-b.sel{box-shadow:0 0 0 2px var(--gs),0 0 0 4px var(--a)}
.gd-ra{display:flex;gap:6px}.fm .gd-ra button{min-height:44px;padding:8px 9px;border-radius:14px;background:var(--gl);color:var(--fm-ink,#1c1c1e);font-size:14px;white-space:nowrap}
.gd-ca{display:flex;gap:6px}.fm .gd-tx{flex:1;min-width:0;min-height:44px;padding:8px 14px;border:1px solid var(--gl);border-radius:20px;background:var(--gb);color:var(--fm-ink,#1c1c1e);font-size:16px;font-weight:400;text-align:left;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.fm .gd-tx.vuota{color:var(--fm-mut,#5a5a60)}.fm .gd-vi{flex:none;width:48px;min-height:44px;padding:0;border-radius:20px;font-size:18px}
.gd-az{padding:6px;border-radius:14px;background:var(--gb);box-shadow:0 0 0 1px var(--gl),0 4px 14px rgba(0,0,0,.18)}.gd-rz{display:flex}.fm .gd-rz button{flex:1;min-width:0;height:44px;padding:0;background:none;font-size:24px;line-height:1}.gd-tt{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-top:6px}.fm .gd-tt button{min-width:0;min-height:44px;padding:6px 4px;border-radius:10px;background:var(--gl);color:var(--fm-ink,#1c1c1e);font-size:15px}
.gd-fi{display:flex;align-items:center;gap:6px;min-height:44px;margin-bottom:auto;padding:0 0 0 10px;border-radius:12px;background:color-mix(in srgb,var(--a) 13%,transparent);font-size:15px}.gd-fi span{flex:1;min-width:0;padding-right:8px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.fm .gd-fi button{min-width:44px;min-height:44px;padding:0;background:none;color:inherit}.gd-ba{margin-bottom:0}
.gd-cr{padding:8px 10px;border-left:4px solid var(--a);border-radius:12px;background:var(--gb);font-size:15px}.gd-cr b{display:block;font-size:14px;color:var(--fm-mut,#5a5a60)}.gd-cr strong{display:block;font-size:17px;line-height:1.25}.gd-cr em{font-size:15px;font-style:normal;font-weight:400}.gd-cr small{display:block;margin-top:3px;font-size:14px;line-height:1.3}.gd-ri+small{margin-top:16px}
.gd-ri{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-top:6px}.gd-ri.due{grid-template-columns:1fr 1fr}.fm .gd-ri button{min-width:0;min-height:44px;padding:6px 2px;border-radius:10px;background:var(--gl);color:var(--fm-ink,#1c1c1e);font-size:15px}.fm .gd-ri button[aria-pressed=true]{background:var(--a);color:#fff}.fm .gd .gd-de{display:block;width:100%;min-height:44px;margin-top:6px;padding:6px;background:none;color:var(--at,var(--a));font-size:15px}
.fm .gd-re{align-self:center;min-height:44px;padding:8px 16px;border-radius:12px;background:var(--gl);color:var(--fm-ink,#1c1c1e);font-size:15px}.fm .gd button:disabled{opacity:1;cursor:default}
.gd-le{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-bottom:auto;font-size:14px;text-align:center}.gd-le span{padding:7px 2px;border-radius:10px;color:var(--fm-mut,#5a5a60)}.gd-le .on{background:color-mix(in srgb,var(--a) 20%,transparent);color:var(--fm-ink,#1c1c1e);font-weight:700}
.gd-pe{display:grid;grid-template-columns:repeat(3,1fr);gap:6px}.fm .gd-pe button{min-width:0;padding:8px 2px;border-radius:12px;background:var(--gl);color:var(--fm-ink,#1c1c1e);font-size:15px;line-height:1.25}.gd-pe s{display:grid;place-items:center;width:32px;height:32px;margin:0 auto 3px;border-radius:50%;color:#fff;font-weight:700;text-decoration:none}.gd-pe small{display:block;font-size:13px;font-weight:500}.fm .gd-pe button:disabled{background:color-mix(in srgb,var(--a) 20%,transparent)}
.gd-og{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:auto}.gd-og span{display:grid;place-content:center;height:92px;border-radius:14px;background:var(--gb);font-size:14px;text-align:center}
.gd-nu{display:flex;align-items:center;gap:8px;color:var(--at,var(--a));font-size:14px;font-weight:700}.gd-nu::before,.gd-nu::after{content:"";flex:1;height:2px;background:currentColor;opacity:.5}.fm .gd-gi{align-self:flex-end;min-height:44px;padding:8px 14px;border-radius:20px;font-size:15px}
.gd-na{display:grid;grid-template-columns:repeat(4,1fr);margin:3px -10px -10px;padding:4px;border-top:1px solid var(--gl)}.fm .gd-na>*{position:relative;min-width:0;min-height:52px;padding:5px 0;background:none;color:var(--fm-mut,#5a5a60);font-size:13px;font-weight:500;line-height:1.35;text-align:center}.gd-na em{display:block;font-size:20px;line-height:1.1;font-style:normal}.fm .gd-na>:is(button,.on){color:var(--fm-ink,#1c1c1e);font-weight:700}
.gd-na s{position:absolute;left:calc(50% + 4px);top:1px;min-width:18px;height:18px;padding:0 5px;box-sizing:border-box;border-radius:9px;background:#c4281c;color:#fff;font-size:13px;font-weight:800;line-height:18px;text-decoration:none}
.gd-li{flex:1;display:grid;grid-template-columns:1fr 1fr;grid-auto-rows:1fr;gap:8px}.fm .gd-li button{display:grid;place-content:center;justify-items:center;gap:5px;min-width:0;min-height:44px;padding:6px 4px;border-radius:14px;background:var(--gb);color:var(--fm-ink,#1c1c1e);font-size:15px;line-height:1.25}.fm .gd-li button.on{background:color-mix(in srgb,var(--a) 20%,transparent)}
.gd-li em{display:block;font-size:30px;font-weight:800;line-height:1.15;font-style:normal}.gd-ic{position:relative;display:block;width:42px;height:42px;margin:4px 0 2px;border-radius:11px;background:var(--a);box-shadow:inset 0 0 0 1px rgba(255,255,255,.25)}.gd-ic s{position:absolute;right:-8px;top:-8px;min-width:20px;height:20px;padding:0 5px;box-sizing:border-box;border-radius:10px;background:#c4281c;color:#fff;font-size:13px;font-weight:800;line-height:20px;text-decoration:none}
/* la manina: un bordo intorno al tasto da toccare, e tre piccoli saltelli */
.gd .gd-qui{outline:3px solid var(--at,var(--a));outline-offset:2px;overflow:visible;scroll-margin:90px 0 96px}.fm .gd :is(.gd-na .gd-qui,.gd-de){outline-offset:-3px}.fm .gd .gd-qui{position:relative}.gd .gd-qui::after{content:"👆";position:absolute;right:4px;bottom:-15px;z-index:2;font-size:24px;line-height:1;pointer-events:none}.gd .gd-b:not(.mio).gd-qui::after{right:-20px;bottom:-6px}.gd .gd-rz .gd-qui::after{right:-8px;bottom:-8px}
@media (prefers-reduced-motion:no-preference){.gd .gd-qui::after{animation:gdQui .45s ease-in-out 6 alternate}}@keyframes gdQui{from{transform:translateY(7px)}to{transform:none}}
@container (max-width:319px){.gd-tel{min-height:324px}.gd-te{grid-template-columns:repeat(3,1fr)}.fm .gd p.gd-di{min-height:5.4em}:is(.gd-rz,.gd-ra) button:nth-child(6),.gd-ra button:nth-child(3),.gd-na>:nth-child(4){display:none}.gd-na{grid-template-columns:repeat(3,1fr)}.gd-pi{flex-wrap:wrap;justify-content:space-between}.gd-pi span{flex:1 0 100%;order:-1}}
@container (max-width:229px){.gd-tel{min-height:430px}.gd-ra{flex-wrap:wrap}.gd-rz button:nth-child(5){display:none}}
@container (min-width:620px){.gd-in{grid-template-columns:minmax(0,1fr) 380px;grid-template-rows:auto auto 1fr;column-gap:22px}.gd-tel{grid-column:2;grid-row:1/-1}.gd-pi{align-self:start}}`; document.head.appendChild(st); }
  function guidaChat(box, daCapo) { stileGuida(); if (daCapo || !GD.s) { GD.k = "scrivi"; GD.s = SCENE.scrivi.via(); } let t = 0;
    box.innerHTML = `<div class="gd"><div class="gd-in"><div class="gd-te" role="tablist" aria-label="Come si usano i messaggi">${Object.entries(SCENE).map(([k, c]) => `<button type="button" role="tab" data-gt="${k}">${c.n}</button>`).join("")}</div>` +
      `<p class="gd-di" role="status"></p><div class="gd-tel" role="group" aria-label="Telefono disegnato, di esempio"></div><div class="gd-pi"><button type="button" data-ga="capo">↻ Da capo</button><span>È un esempio: non parte niente.</span><button type="button" data-ga="avanti">Avanti ›</button></div></div></div>`;
    const q = x => box.querySelector(x), tel = q(".gd-tel"), av = q('[data-ga="avanti"]'), dopo = () => { const kk = Object.keys(SCENE); return kk[kk.indexOf(GD.k) + 1]; };
    const disegna = dopoTocco => { const C = SCENE[GD.k], [qui, frase] = C.su(GD.s), poi = C.poi && C.poi(GD.s), fuoco = tel.contains(document.activeElement);
      box.querySelectorAll("[data-gt]").forEach(b => b.setAttribute("aria-selected", b.dataset.gt === GD.k)); tel.innerHTML = C.tel(GD.s); q(".gd-di").innerHTML = `<span>${frase}</span>`;
      const z = qui && tel.querySelector(`[data-ga="${qui}"]`); if (z) { z.classList.add("gd-qui"); if (dopoTocco) z.scrollIntoView({ block: "nearest", behavior: fermo() ? "auto" : "smooth" }); } /* sui telefoni piccoli o col testo grande la manina resta in vista */ av.style.display = dopo() ? "" : "none"; av.classList.toggle("ok", !qui && !poi);
      if (fuoco) (z || (dopo() ? av : q('[data-ga="capo"]'))).focus({ preventScroll: true });
      clearTimeout(t); if (poi) t = setTimeout(() => { if (tel.isConnected) { poi(); disegna(true); } }, 900); };
    box.onclick = e => { const g = e.target.closest("[data-gt]"), a = e.target.closest("[data-ga]"); if (!g && !a) return; const x = g ? "" : a.dataset.ga; if (g) GD.k = g.dataset.gt; else if (x === "avanti") GD.k = dopo();
      if (g || x === "capo" || x === "avanti") GD.s = SCENE[GD.k].via(); else SCENE[GD.k].tocca(GD.s, x); disegna(true); };
    disegna(); }
  window.FM_DISEGNI = { guidaChat, datiTurni, svg: (k, o) => D[k] ? D[k](o) : "", tasti, elenco: Object.keys(D), icona, COL, datiCalendario };
})();
