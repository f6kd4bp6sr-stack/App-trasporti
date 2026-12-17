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

  /* 💬 Messaggi: come si usa in un colpo d'occhio. A sinistra una mini conversazione (reazione ❤️, risposta che cita, 📌 fissato, ✓✓ letto);
     a destra la barra che compare toccando un messaggio: le azioni si accendono una alla volta con il loro nome. */
  D.messaggi = () => {
    const dur = 10, az = [["❤️", "reazione"], ["↩︎", "rispondi"], ["📌", "fissa in alto"], ["✏️", "modifica i tuoi"], ["🗑", "elimina i tuoi"]];
    const fase = i => { const a = +(i / 5 + .002).toFixed(3), b = +((i + 1) / 5 - .002).toFixed(3); return ciclo("opacity", "0;0;1;1;0;0", `0;${a};${(a + .01).toFixed(3)};${(b - .01).toFixed(3)};${b};1`, dur); };
    const vedi = t => `<g opacity="${fermo() ? 1 : 0}">${appare(t, dur, .97)}`;
    return S("Messaggi: tocca un messaggio per una reazione, per rispondere citandolo, per fissarlo in alto; i tuoi puoi modificarli o eliminarli; una spunta vuol dire inviato, due spunte letto",
      T(12, 14, 14, "tocca un messaggio", { a: "start", b: 800 }) + T(348, 14, 11.5, "✓ inviato · ✓✓ letto", { a: "end", b: 700, op: .75 }) +
      `<rect x="8" y="24" width="136" height="22" rx="11" fill="currentColor" fill-opacity=".09"/>` + T(18, 39.5, 12, "🚋 Arrivo alle 8:21", { a: "start" }) +
      vedi(.04) + `<rect x="120" y="40" width="24" height="17" rx="8.5" fill="var(--fm-bg, #fff)" stroke="currentColor" stroke-opacity=".18"/>${E(132, 52.5, 10.5, "❤️")}</g>` +
      vedi(.44) + `${E(156, 40, 13, "📌")}</g>` +
      vedi(.24) + `<rect x="56" y="60" width="144" height="36" rx="12" fill="${AC}"/><rect x="64" y="65" width="3" height="11" rx="1.5" fill="#fff" fill-opacity=".85"/>` +
        T(71, 74, 10.5, "Arrivo alle 8:21", { a: "start", b: 500, c: "#fff", op: .9 }) + T(64, 90, 12, "👍 Ok, a dopo!", { a: "start", c: "#fff" }) +
        `<text x="192" y="90" font-size="10.5" text-anchor="end" font-weight="800" fill="#fff">✓✓${A(`<animate attributeName="fill" values="#fff;#fff;#9ff0ff;#9ff0ff" keyTimes="0;.5;.52;1" dur="${dur}s" repeatCount="indefinite"/>`)}</text></g>` +
      `<rect x="210" y="24" width="142" height="30" rx="15" fill="currentColor" fill-opacity=".07"/>` +
      az.map(([e], i) => { const x = 225 + i * 28; return (fermo() ? "" : `<g opacity="0">${fase(i)}<circle cx="${x}" cy="39" r="13" fill="${AC}" fill-opacity=".24"/></g>`) + E(x, 44.5, 14.5, e); }).join("") +
      (fermo() ? T(281, 74, 12.5, "reagisci · rispondi · fissa", { b: 800, c: AC })
        : az.map(([, t], i) => `<g opacity="0">${fase(i)}${T(281, 74, 12.5, t, { b: 800, c: AC })}</g>`).join("")) +
      T(281, 92, 11.5, "una chat sola, per tutti", { b: 600, op: .75 }), 100);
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
        : T(14, 100, 11, "niente in programma: aggiungi un appuntamento", { a: "start", op: .75 })), 120);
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
    let x = 14 + Math.max(0, (332 - lar.reduce((a, b) => a + b, 0) - gap * (v.length - 1)) / 2); /* poche voci: vicine e al centro */ return v.map(([k, t], i) => { const h = `<rect x="${x.toFixed(1)}" y="106" width="14" height="14" rx="4" fill="${col[k]}"/>${T(x + 19, 117, fs, t, { a: "start", b: 700 })}`; x += lar[i] + gap; return h; }).join(""); };
  D.turni = (o) => {
    const dur = 8, gg = ["lun", "mar", "mer", "gio", "ven", "sab", "dom"], tu = ["M", "M", "P", "P", "N", "R", "R"], col = { M: "#f59e0b", P: "#2563eb", N: "#7c3aed", R: "#16a34a", F: "#0891b2", X: "#8e8e93", S: "#e11d48" }; /* ferie azzurro mare: non si confondono con la mattina */
    const ve = o && Array.isArray(o.settimana) && o.settimana.length === 7 && o.settimana.some(x => x && (x.l || x.e)) ? o.settimana : null;
    if (!ve && o && o.vuoto) return S("Turni: " + (o.titolo || "la settimana") + ". " + o.vuoto, T(180, 15, 14, o.titolo || "la settimana", { b: 800 }) + T(180, 68, 13, o.vuoto, { op: .75, b: 600 }));
    if (ve) { const IC = { R: "😴", F: "🏖️", X: "📝", S: "🤒" };
      return S("Turni: " + (o.titolo || "la tua settimana, con i turni di lavoro, i riposi e gli appuntamenti di famiglia"),
        T(180, 15, 14, o.titolo || "la tua settimana: turni e famiglia", { b: 800 }) +
        ve.map((g, i) => { const x = 14 + i * 48, c = col[g.l];
          return `${T(x + 22, 34, 9.5, gg[i], { op: g.oggi ? 1 : .7, b: g.oggi ? 900 : 600 })}<rect x="${x}" y="40" width="44" height="54" rx="9" fill="currentColor" fill-opacity=".07"${g.oggi ? ` stroke="${AC}" stroke-width="2"` : ""}/>` +
            (c ? `<rect x="${x + 4}" y="44" width="36" height="46" rx="7" fill="${c}" fill-opacity=".85"/>` + (IC[g.l] ? E(x + 22, 72, 17, IC[g.l]) : T(x + 22, 68, 17, g.l, { b: 900, c: "#fff" }) + (g.h ? T(x + 22, 84, 9.5, X(g.h), { b: 800, c: "#fff" }) : "")) : "") +
            (g.e ? `<circle cx="${x + 40}" cy="44" r="8.5" fill="var(--fm-bg, #fff)" stroke="currentColor" stroke-opacity=".18"/>${E(x + 40, 47.5, 9.5, X(String(g.e).slice(0, 4)))}` : ""); }).join("") +
        legenda(ve));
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
  window.FM_DISEGNI = { datiTurni, svg: (k, o) => D[k] ? D[k](o) : "", tasti, elenco: Object.keys(D), icona, COL, datiCalendario };
})();
