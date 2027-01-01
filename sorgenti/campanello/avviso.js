/* ---------- 🔔 campanello: l'avviso e il numero ad app chiusa (1/1/2027) ----------
   Questo pezzo finisce nel service worker delle app di famiglia e di Muoviti (lo aggiungono i due pubblica.py). Lo sveglia l'iPhone quando arriva una busta, già aperta: dentro ci
   sono ore, { f: fin dove questo telefono ha letto, m: messaggi da leggere, n: quanti sono }, e il nome di chi ha scritto (da); { p: 1 } è la prova di Regia. Il testo dei messaggi non c'è mai.
   Se tra i messaggi da leggere c'è una chiamata a tutti, c = [quando, chi, frase]: la frase è sempre una di quelle dell'app.
   Per un invito (cena o festa) messo o spostato: e = che cosa è successo e a che cosa, i = quali inviti. Titolo, luogo e data non ci sono mai.
   L'app tiene aggiornata in «fm-campana» (memoria che resta quando l'app si aggiorna) la sua parte: campana-stato = { f, v: visti più avanti di f, m: da leggere, x: altre novità, c: l'ultima chiamata
   da leggere, i: gli inviti già contati in x }; qui si aggiunge j = gli inviti annunciati da una busta che l'app non ha ancora contato.
   L'iPhone pretende un avviso per ogni busta, e a chi non lo mostra toglie l'iscrizione: niente di quello che può andare storto deve fermarlo. Per questo ogni passo sta in «prova»:
   se non riesce, o dopo un secondo non ha ancora risposto, si va avanti senza. */
{
  const testo = (v, lungo) => typeof v === "string" ? v.replace(/\s+/g, " ").trim().slice(0, lungo) : ""; /* una riga sola, e corta: nel titolo l'iPhone ne mostra una trentina */
  const ore = v => Array.isArray(v) ? v.filter(Number.isFinite) : [], prova = (f, se, ms = 1000) => Promise.race([(async () => f())().catch(() => se), new Promise(ok => setTimeout(ok, ms, se))]);
  const memoria = () => caches.open("fm-campana"), scrivi = (dove, x) => prova(async () => (await memoria()).put(dove, new Response(x))), avvisi = () => prova(() => registration.getNotifications(), []);
  const finestre = () => prova(async () => (await clients.matchAll({ type: "window", includeUncontrolled: true })).filter(c => c.url.startsWith(registration.scope)), []);
  const avvisa = async busta => {
    let d = {}; try { d = busta.json() || {}; } catch (e) {}
    const [letto, prima, app] = await Promise.all([prova(async () => (await (await memoria()).match("campana-stato")).json()), avvisi(), finestre()]), s = letto || {};
    /* da leggere: quelli che sapeva l'app e quelli nella busta, tolti quelli già letti; chi scrive può non sapere ancora di un messaggio appena partito da un altro */
    const f = Math.max(ore([s.f])[0] || 0, ore([d.f])[0] || 0), visti = ore(s.v), nuovo = t => t > f && !visti.includes(t), m = [...new Set(ore(s.m).concat(ore(d.m)))].filter(nuovo), x = ore([s.x])[0] || 0;
    const n = Math.max(m.length, ore(d.m).length && ore(d.m).every(nuovo) && ore([d.n])[0] || 0);
    /* chi ha scritto (dall'1/1/2027, deciso da Marco: il nome sì, il testo mai). Una busta della versione di prima non lo porta: per quella l'avviso resta senza nome */
    const da = testo(d.da, 30), quanti = n > 1 ? n + " messaggi da leggere" : n ? "1 messaggio da leggere" : "";
    /* 🔔 la chiamata a tutti: [quando, chi, frase]. Per un quarto d'ora, finché non è letta, resta lei in vista anche se intanto qualcuno risponde; vale quella nella busta o quella che
       questo telefono ricorda (chi risponde subito può non saperne ancora) */
    const chiamata = [d.c, s.c].map(c => Array.isArray(c) ? [ore([c[0]])[0] || 0, testo(c[1], 30), testo(c[2], 60)] : []).filter(c => c[1] && c[2] && nuovo(c[0])).sort((a, b) => b[0] - a[0])[0], chiama = chiamata && Date.now() - chiamata[0] < 15 * 60000;
    /* 📅 un invito (cena o festa) messo o spostato: e = "n" nuovo | "s" spostato, poi "c" cena | "f" festa; i = quali. Di un invito l'avviso dice chi e che cos'è, mai titolo, luogo o data.
       Nel numero entra una volta sola, e solo se l'app non lo aveva già contato (s.i: gli inviti che l'app conosce; chi non li conta nel numero, come l'app di Marco, non lo scrive) */
    const ids = v => Array.isArray(v) ? [...new Set(v.filter(k => typeof k === "string" && k && k.length <= 40))].slice(0, 20) : [];
    const invito = typeof d.e === "string" && /^[ns][cf]$/.test(d.e) ? d.e : "", cosa = invito[1] === "f" ? "una festa" : "una cena", conta = Array.isArray(s.i), suoi = conta ? ids(s.i) : [];
    const j = conta ? ids(ids(s.j).concat(invito ? ids(d.i) : [])).filter(k => !suoi.includes(k)) : [];
    const titolo = d.p ? "🔔 Il campanello funziona" : chiama ? "🔔 " + chiamata[1] + " chiama tutti" : invito ? (invito[0] === "n" ? (da ? da + " invita a " : "Invito a ") + cosa : da ? da + " ha spostato " + cosa : "Un invito ha cambiato data")
      : da && n ? da + " ha scritto" : n > 1 ? "Nuovi messaggi in famiglia" : "Nuovo messaggio in famiglia";
    const corpo = d.p ? "È solo una prova" + (da ? " di " + da : "") + "." : chiama ? chiamata[2] + (n > 1 ? " · " + quanti : "") : invito ? (invito[0] === "n" ? "Apri per rispondere" : "Apri per vedere quando") + (n ? " · " + quanti : "") : quanti;
    await prova(() => registration.showNotification(titolo, { lang: "it", body: corpo }), 0, 5000);
    prima.forEach(a => a.close());
    /* già letto tutto e nessun invito, o app davanti agli occhi (quello che è arrivato compare lì): l'avviso non resta */
    if (!d.p && (!(n || invito) || app.some(c => c.visibilityState === "visible"))) (await avvisi()).forEach(a => a.close());
    const tot = n + x + j.length; await prova(() => tot ? navigator.setAppBadge(tot) : navigator.clearAppBadge());
    await scrivi("campana-stato", JSON.stringify(Object.assign({ f, v: visti, m, x }, chiamata && { c: chiamata }, conta && { i: suoi }, j.length && { j })));
    if (!d.p) app.forEach(c => c.postMessage("campana")); /* una prova non porta niente da leggere: l'app aperta non ha niente da fare, e l'avviso resta in vista */
  };
  let fila = Promise.resolve(); /* una busta alla volta: due insieme leggerebbero lo stesso conto */
  addEventListener("push", e => { fila = fila.then(() => avvisa(e.data)).catch(() => {}); e.waitUntil(fila); });
  /* toccato l'avviso si va ai Messaggi: l'app lo legge da «campana-tocco», perché l'iPhone può aprirla sulla sua pagina iniziale qualunque indirizzo gli si dia */
  addEventListener("notificationclick", e => { e.notification.close(); e.waitUntil((async () => {
    await scrivi("campana-tocco", String(Date.now()));
    const app = await finestre(); if (!app.length) return clients.openWindow("./"); await prova(() => app[0].focus()); app.forEach(c => c.postMessage("campana")); })()); });
}
