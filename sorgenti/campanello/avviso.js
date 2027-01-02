/* ---------- 🔔 campanello: l'avviso e il numero ad app chiusa (1/1/2027) ----------
   Questo pezzo finisce nel service worker delle app di famiglia e di Muoviti (lo aggiungono i due pubblica.py). Lo sveglia l'iPhone quando arriva una busta, già aperta: dentro ci
   sono ore, { f: fin dove questo telefono ha letto, m: messaggi da leggere, n: quanti sono }, e il nome di chi ha scritto (da). Il testo dei messaggi non c'è mai.
   Se tra i messaggi da leggere c'è una chiamata a tutti, c = [quando, chi, frase]: la frase è sempre una di quelle dell'app. i = gli inviti (cene e feste) che aspettano una risposta; se a far
   partire la busta è un invito messo o spostato, e = che cosa è successo, a che cosa e se è lontano, ed è il primo di i; o = di ognuno di i quando è stato messo o cambiato. Titolo, luogo e data non ci sono
   mai. w: chi manda e a che punto era il suo file nello spazio di famiglia ([lettera, quando]). p: 1 = è la prova di Regia.
   Ogni busta dice tutto quello che aspetta, non solo la cosa che la fa partire: di quelle che un telefono spento o senza rete non ha ancora ricevuto Apple tiene solo l'ultima.
   L'app tiene aggiornata in «fm-campana» (memoria che resta quando l'app si aggiorna) la sua parte: campana-stato = { f, v: visti più avanti di f, m: da leggere, x: altre novità, c: l'ultima chiamata
   da leggere, i: gli inviti che nell'app aspettano una risposta, k: 1 = il suo numero conta anche quelli, g: gli inviti che l'app conosce, [quale, fin dove] }; qui si aggiungono j = gli inviti
   arrivati con una busta che l'app non ha ancora visto, o non ancora così ([quale, quando]), b = quando è arrivata l'ultima busta e w = i w delle buste arrivate. campana-detti = gli ultimi
   messaggi e inviti di cui qui si è già dato l'avviso.
   L'iPhone pretende un avviso per ogni busta, e a chi non lo mostra toglie l'iscrizione: niente di quello che può andare storto deve fermarlo. Per questo ogni passo sta in «prova»:
   se non riesce, o dopo un secondo (tre per leggere la memoria) non ha ancora risposto, si va avanti senza. Se è la memoria che non risponde l'avviso suona lo stesso e il numero è
   quello della busta, ma quello che c'era scritto resta: la busta dopo, o l'app, lo rimettono a posto. */
{
  const testo = (v, lungo) => typeof v === "string" ? [...v.replace(/\p{Cs}/gu, "").replace(/\s+/g, " ").trim()].slice(0, lungo).join("") : ""; /* una riga sola, e corta (nel titolo l'iPhone ne mostra una trentina), senza mezze faccine */
  const ore = v => Array.isArray(v) ? v.filter(Number.isFinite) : [], prova = (f, se, ms = 1000) => Promise.race([(async () => f())().catch(() => se), new Promise(ok => setTimeout(ok, ms, se))]);
  const memoria = () => caches.open("fm-campana"), leggi = dove => prova(async () => { const r = await (await memoria()).match(dove); if (!r) return null; try { return await r.json(); } catch (e) { return null; } }, undefined, 3000), scrivi = (dove, x) => prova(async () => (await memoria()).put(dove, new Response(x))), avvisi = () => prova(() => registration.getNotifications(), []);
  const finestre = () => prova(async () => (await clients.matchAll({ type: "window", includeUncontrolled: true })).filter(c => c.url.startsWith(registration.scope)), []);
  /* gli inviti: di ognuno quando è stato messo o cambiato; se uno c'è due volte vale la più recente */
  const coppie = v => { const o = new Map(); (Array.isArray(v) ? v : []).forEach(x => { if (Array.isArray(x) && typeof x[0] === "string" && x[0] && x[0].length <= 40 && Number.isFinite(x[1]) && !(o.get(x[0]) >= x[1])) o.set(x[0], x[1]); }); return o; };
  const avvisa = async busta => {
    let d = {}; try { d = busta.json() || {}; } catch (e) {}
    const [letto, gia, prima, app] = await Promise.all([leggi("campana-stato"), leggi("campana-detti"), avvisi(), finestre()]), s = letto || {};
    /* tolta: la chiamata che questo telefono ricorda, se chi l'aveva fatta manda dopo una busta che non la conta più. L'ha eliminata: non c'è più da nessuna parte */
    const mia = Array.isArray(s.c) ? s.c : [], tolta = Array.isArray(d.w) && d.w[1] >= mia[0] && testo(d.da, 30) === mia[1] && !ore(d.m).includes(mia[0]) ? mia[0] : -1;
    /* da leggere: quelli che sapeva l'app e quelli nella busta, tolti quelli già letti; chi scrive può non sapere ancora di un messaggio appena partito da un altro */
    const f = Math.max(ore([s.f])[0] || 0, ore([d.f])[0] || 0), visti = ore(s.v), nuovo = t => t > f && !visti.includes(t) && t !== tolta, m = [...new Set(ore(s.m).concat(ore(d.m)))].filter(nuovo), x = ore([s.x])[0] || 0;
    const n = Math.max(m.length, ore(d.m).length && ore(d.m).every(nuovo) && ore([d.n])[0] || 0);
    /* chi ha scritto (dall'1/1/2027, deciso da Marco: il nome sì, il testo mai). Una busta della versione di prima non lo porta: per quella l'avviso resta senza nome */
    const invito = typeof d.e === "string" && /^[ns][cf]l?$/.test(d.e) ? d.e : "", da = testo(d.da, 30), scritto = ore(d.m).length > 0, quanti = n > 1 ? n + " messaggi da leggere" : n ? "1 messaggio da leggere" : scritto && !invito ? "già letto" : "";
    /* 🔔 la chiamata a tutti: [quando, chi, frase]. Per un quarto d'ora, finché non è letta, resta lei in vista anche se intanto qualcuno risponde; vale quella nella busta o quella che
       questo telefono ricorda (chi risponde subito può non saperne ancora) */
    const chiamata = [d.c, s.c].map(c => Array.isArray(c) ? [ore([c[0]])[0] || 0, testo(c[1], 30), testo(c[2], 60)] : []).filter(c => c[1] && c[2] && nuovo(c[0])).sort((a, b) => b[0] - a[0])[0], chiama = chiamata && Date.now() - chiamata[0] < 15 * 60000;
    /* 📅 un invito (cena o festa) messo o spostato: e = "n" nuovo | "s" spostato, poi "c" cena | "f" festa, e "l" se è più lontano di due settimane; i = quali. Di un invito l'avviso dice chi e che
       cos'è, mai titolo, luogo o data. Di quelli che l'app non ha ancora visto, o non ancora così (j), si dice anche quando la busta parte per altro; nel numero entrano una volta sola, e solo se
       l'app li conta (quella di Marco no). Uno che l'app conosce già così com'è, e che non aspetta più una risposta, l'ha già avuta: la busta è arrivata tardi (risposto) */
    const ids = (v, al = 60) => Array.isArray(v) ? [...new Set(v.filter(k => typeof k === "string" && k && k.length <= 40))].slice(0, al) : [];
    const cosa = invito[1] === "f" ? "una festa" : "una cena", sa = Array.isArray(s.i), suoi = ids(s.i), noti = coppie(s.g), ignoto = ([k, o]) => !(noti.get(k) >= o);
    const qui = ids(d.i, 10).map(k => [k, ore([Array.isArray(d.o) ? d.o[d.i.indexOf(k)] : 0])[0] || 0]), primo = invito && qui[0], risposto = sa && !!primo && !ignoto(primo) && !suoi.includes(primo[0]);
    const suo = invito && !d.p && (!chiama || !risposto); /* di quell'invito si dice già per intero, nel titolo o dopo la frase della chiamata: più in là si contano solo gli altri */
    const j = sa ? [...coppie((Array.isArray(s.j) ? s.j : []).concat(qui))].filter(ignoto).slice(0, 60) : [], k = j.filter(([x]) => !suo || !primo || x !== primo[0]).length, inviti = k > 1 ? k + (suo ? " altri inviti" : " inviti") : k ? (suo ? "1 altro invito" : "1 invito") : "";
    /* lo stesso avviso può arrivare due volte (il servizio l'aveva consegnato, ma chi ha scritto non l'ha saputo e ha riprovato), o quando qui è già stato letto tutto. L'iPhone pretende che si
       mostri lo stesso: allora è muto. Suona se porta almeno un messaggio o un invito di cui qui non si è ancora dato l'avviso (degli inviti che l'app conosce già conta solo quello di cui la
       busta parla); la prova e una busta che non si legge suonano sempre */
    const voci = ore(d.m).filter(nuovo).map(String).concat(qui.filter((v, i) => ignoto(v) || invito && !i && suoi.includes(v[0])).map(v => v.join("@"))), detti = Array.isArray(gia) ? gia : [], muto = !d.p && (scritto || qui.length > 0) && voci.every(v => detti.includes(v));
    /* dove porta il tocco (vedi sotto): un invito nuovo si legge in Oggi, dove si risponde; uno spostato o lontano nel Calendario, che dice quando; tutto il resto nei Messaggi */
    const dove = d.p || chiama ? "" : invito ? (invito[0] === "n" && !invito[2] ? "oggi" : "calendario") : !n && j.length ? "oggi" : "";
    const titolo = d.p ? "🔔 Gli avvisi funzionano" : chiama ? "🔔 " + chiamata[1] + " chiama tutti" : invito ? (invito[0] === "n" ? (da ? da + " invita a " : "Invito a ") + cosa : da ? da + " ha spostato " + cosa : "Un invito ha cambiato data")
      : da && scritto ? da + " ha scritto" : n > 1 ? "Nuovi messaggi in famiglia" : "Nuovo messaggio in famiglia";
    const corpo = [d.p ? "È solo una prova" + (da ? " di " + da : "") : chiama ? chiamata[2] + (suo ? " · " + cosa + (invito[0] === "n" ? " nuova" : " spostata") : "") : risposto ? "Hai già risposto" : invito ? (invito[0] === "n" ? "Apri per rispondere" : "Apri per vedere quando") : "", chiama && !d.p && n < 2 ? "" : quanti, inviti].filter(Boolean).join(" · ");
    await prova(() => registration.showNotification(titolo, Object.assign({ lang: "it", body: corpo, data: dove }, muto && { silent: true })), 0, 5000);
    if (!d.p && !muto && gia !== undefined) await scrivi("campana-detti", JSON.stringify([...new Set(detti.concat(voci))].slice(-300)));
    prima.forEach(a => { if (!d.p || a.title === titolo) a.close(); }); /* una prova prende il posto solo di un'altra prova: l'avviso vero resta */
    /* già letto tutto e nessun invito che aspetti, o app davanti agli occhi (quello che è arrivato compare lì): l'avviso non resta. Una chiamata sì: la toglie l'app quando è letta */
    if (!d.p && !chiama && (!(n || j.length || invito && !risposto) || app.some(c => c.visibilityState === "visible"))) (await avvisi()).forEach(a => a.close());
    /* per ognuno il punto più avanti: l'app capisce se GitHub le sta dando una copia di prima */
    const w = new Map((Array.isArray(s.w) ? s.w : []).concat(d.p ? [] : [d.w]).filter(v => Array.isArray(v) && /^[a-z]$/.test(v[0]) && Number.isFinite(v[1])).sort((a, b) => a[1] - b[1]));
    const tot = n + x + (s.k ? j.filter(([k]) => !suoi.includes(k)).length : 0), sai = letto !== undefined; if (tot || sai) await prova(() => tot ? navigator.setAppBadge(tot) : navigator.clearAppBadge());
    if (sai) await scrivi("campana-stato", JSON.stringify(Object.assign({ f, v: visti, m, x, b: d.p ? ore([s.b])[0] || 0 : Date.now() }, chiamata && { c: chiamata }, sa && { i: suoi, k: s.k ? 1 : 0, g: [...noti] }, j.length && { j }, w.size && { w: [...w] })));
    if (!d.p) app.forEach(c => c.postMessage("campana")); /* la prova no: l'app aperta, aggiornandosi, toglierebbe l'avviso dopo un attimo, e non si capirebbe se funziona */
  };
  let fila = Promise.resolve(); /* una busta alla volta: due insieme leggerebbero lo stesso conto */
  addEventListener("push", e => { fila = fila.then(() => avvisa(e.data)).catch(() => {}); e.waitUntil(fila); });
  /* toccato l'avviso si va ai Messaggi, o dove si legge l'invito: l'app lo sa da «campana-tocco» (quando, e dove), perché l'iPhone può aprirla sulla sua pagina iniziale qualunque indirizzo gli si dia */
  addEventListener("notificationclick", e => { e.notification.close(); e.waitUntil((async () => {
    const dove = testo(e.notification.data, 20); await scrivi("campana-tocco", Date.now() + (dove ? " " + dove : ""));
    const app = await finestre(); if (!app.length) return prova(() => clients.openWindow("./"), 0, 10000); await prova(() => app[0].focus()); app.forEach(c => c.postMessage("campana")); })()); });
}
