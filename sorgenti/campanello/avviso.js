/* ---------- 🔔 campanello: l'avviso e il numero ad app chiusa (1/1/2027) ----------
   Questo pezzo finisce nel service worker delle app di famiglia e di Muoviti (lo aggiungono i due pubblica.py). Lo sveglia l'iPhone quando arriva una busta, già aperta: dentro ci
   sono solo ore, { f: fin dove questo telefono ha letto, m: messaggi da leggere, n: quanti sono }, oppure { p: 1 } per la prova di Regia.
   L'app tiene aggiornata in «fm-campana» (memoria che resta quando l'app si aggiorna) la sua parte: campana-stato = { f, v: visti più avanti di f, m: da leggere, x: altre novità }.
   L'iPhone pretende un avviso per ogni busta, e a chi non lo mostra toglie l'iscrizione: niente di quello che può andare storto deve fermarlo. */
{
  const ore = v => Array.isArray(v) ? v.filter(Number.isFinite) : [], entro = (p, ms) => Promise.race([p, new Promise((_, no) => setTimeout(no, ms))]);
  const memoria = () => entro(caches.open("fm-campana"), 1000), finestre = async () => (await clients.matchAll({ type: "window", includeUncontrolled: true })).filter(c => c.url.startsWith(registration.scope));
  const avvisa = async busta => {
    let d = {}, s = {}, prima = [], app = []; try { d = busta.json() || {}; } catch (e) {}
    try { s = await entro((await (await memoria()).match("campana-stato")).json(), 1000) || {}; } catch (e) {}
    try { prima = await registration.getNotifications(); app = await finestre(); } catch (e) {}
    /* da leggere: quelli che sapeva l'app e quelli nella busta, tolti quelli già letti; chi scrive può non sapere ancora di un messaggio appena partito da un altro */
    const f = Math.max(ore([s.f])[0] || 0, ore([d.f])[0] || 0), visti = ore(s.v), nuovo = t => t > f && !visti.includes(t), m = [...new Set(ore(s.m).concat(ore(d.m)))].filter(nuovo), x = ore([s.x])[0] || 0;
    const n = Math.max(m.length, ore(d.m).length && ore(d.m).every(nuovo) && ore([d.n])[0] || 0);
    await registration.showNotification(d.p ? "🔔 Il campanello funziona" : n > 1 ? "Nuovi messaggi in famiglia" : "Nuovo messaggio in famiglia", { lang: "it", body: d.p ? "È solo una prova." : n > 1 ? n + " messaggi da leggere" : n ? "1 messaggio da leggere" : "" });
    prima.forEach(a => a.close());
    /* già letto tutto, o app davanti agli occhi (il messaggio compare lì): l'avviso non resta */
    if (!d.p && (!n || app.some(c => c.visibilityState === "visible"))) (await registration.getNotifications()).forEach(a => a.close());
    try { await (n + x ? navigator.setAppBadge(n + x) : navigator.clearAppBadge()); } catch (e) {}
    try { await (await memoria()).put("campana-stato", new Response(JSON.stringify({ f, v: visti, m, x }))); } catch (e) {}
    app.forEach(c => c.postMessage("campana"));
  };
  let fila = Promise.resolve(); /* una busta alla volta: due insieme leggerebbero lo stesso conto */
  addEventListener("push", e => { fila = fila.then(() => avvisa(e.data)).catch(() => {}); e.waitUntil(fila); });
  /* toccato l'avviso si va ai Messaggi: l'app lo legge da «campana-tocco», perché l'iPhone può aprirla sulla sua pagina iniziale qualunque indirizzo gli si dia */
  addEventListener("notificationclick", e => { e.notification.close(); e.waitUntil((async () => {
    try { await (await memoria()).put("campana-tocco", new Response(String(Date.now()))); } catch (x) {}
    const app = await finestre(); if (!app.length) return clients.openWindow("./"); try { await app[0].focus(); } catch (x) {} app.forEach(c => c.postMessage("campana")); })()); });
}
