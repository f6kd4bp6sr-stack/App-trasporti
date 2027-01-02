"""Pezzi comuni delle prove del campanello (campanello_*_t). Non è una prova (non finisce per _t).
Niente esce dal computer: Cloudflare è il codice vero di sorgenti/campanello/servizio.js fatto girare in una pagina, Apple è finta (apre le buste con la chiave
del telefono e risponde come Apple), e l'avviso arriva al service worker vero dell'app con lo strumento di prova del browser."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chat.py'), encoding='utf-8').read())
# quando una pagina si chiude con una richiesta in volo (keepalive) il browser la porta avanti da solo, fuori dalla prova: con un proxy che non c'è non va da nessuna parte
from playwright.async_api import BrowserType as _Tipo
if not getattr(_Tipo, '_senza_rete', False):
    _prima_di_me = _Tipo.launch
    async def _isolato(self, *a, **k):
        k['args'] = list(k.get('args') or []) + ['--proxy-server=http://127.0.0.1:9']; return await _prima_di_me(self, *a, **k)
    _Tipo.launch, _Tipo._senza_rete = _isolato, True
SERVIZIO = open(os.path.join(QUI, '..', 'campanello', 'servizio.js'), encoding='utf-8').read() if os.path.exists(os.path.join(QUI, '..', 'campanello', 'servizio.js')) else ''
# chi riceve: apre una busta «aes128gcm» come fa il telefono (RFC 8291), scritto a parte dal motore per non ripeterne gli errori. Lo controlla l'esempio ufficiale della RFC
APRI = """window.b64 = b => btoa(String.fromCharCode(...new Uint8Array(b))).replace(/\\+/g, '-').replace(/\\//g, '_').replace(/=+$/, '');
window.da64 = s => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/').padEnd(Math.ceil(s.length / 4) * 4, '=')), c => c.charCodeAt(0));
window.apriBusta = async (busta, pub, priv, auth) => { const B = da64(busta), sale = B.slice(0, 16), rs = new DataView(B.buffer).getUint32(16), n = B[20], loro = B.slice(21, 21 + n), ct = B.slice(21 + n), mia = da64(pub);
  const hmac = async (k, d) => new Uint8Array(await crypto.subtle.sign('HMAC', await crypto.subtle.importKey('raw', k, { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']), d)), cat = (...a) => new Uint8Array(a.flatMap(x => [...x])), t = s => new TextEncoder().encode(s);
  const C = { name: 'ECDH', namedCurve: 'P-256' }, k = await crypto.subtle.importKey('jwk', { kty: 'EC', crv: 'P-256', x: b64(mia.slice(1, 33)), y: b64(mia.slice(33)), d: priv }, C, false, ['deriveBits']);
  const z = new Uint8Array(await crypto.subtle.deriveBits({ name: 'ECDH', public: await crypto.subtle.importKey('raw', loro, C, false, []) }, k, 256));
  const ikm = await hmac(await hmac(da64(auth), z), cat(t('WebPush: info'), [0], mia, loro, [1])), prk = await hmac(sale, ikm);
  const cek = (await hmac(prk, cat(t('Content-Encoding: aes128gcm'), [0], [1]))).slice(0, 16), iv = (await hmac(prk, cat(t('Content-Encoding: nonce'), [0], [1]))).slice(0, 12);
  const o = new Uint8Array(await crypto.subtle.decrypt({ name: 'AES-GCM', iv }, await crypto.subtle.importKey('raw', cek, 'AES-GCM', false, ['decrypt']), ct)); let f = o.length - 1; while (f >= 0 && o[f] === 0) f--;
  if (o[f] !== 2) throw new Error('chiusura della busta sbagliata'); return { testo: new TextDecoder().decode(o.slice(0, f)), rs, lunga: B.length }; };"""
# l'esempio della RFC 8291 (paragrafo 5 e appendice A)
RFC = {'busta': 'DGv6ra1nlYgDCS1FRnbzlwAAEABBBP4z9KsN6nGRTbVYI_c7VJSPQTBtkgcy27mlmlMoZIIgDll6e3vCYLocInmYWAmS6TlzAC8wEqKK6PBru3jl7A_yl95bQpu6cVPTpK4Mqgkf1CXztLVBSt2Ks3oZwbuwXPXLWyouBWLVWGNWQexSgSxsj_Qulcy4a-fN',
       'pub': 'BCVxsr7N_eNgVRqvHtD0zTZsEc6-VV-JvLexhqUzORcxaOzi6-AYWXvTBHm4bjyPjs7Vd8pZGH6SRpkNtoIAiw4', 'priv': 'q1dXpw3UpT5VOmu_cf_v6ih07Aems3njxI-JWgLcM94', 'auth': 'BTBZMqHH6r4Tts7J_aSIgg', 'testo': 'When I grow up, I want to be a watermelon'}
async def officina(b):
    """una pagina a parte dove girano il codice di Cloudflare e Apple finta"""
    c = await b.new_context(); p = await c.new_page(); await p.route('**/*', lambda r: r.fulfill(status=200, content_type='text/html', body='<!doctype html><title>officina</title>')); await p.goto('http://localhost:8766/officina'); await p.evaluate('() => {' + APRI + '}')
    await p.evaluate("""() => { window.VERSO = []; window.RISPOSTA = 201; window.fetch = async (u, o) => { const h = new Headers(o.headers), corpo = new Uint8Array(await new Response(o.body).arrayBuffer());
      VERSO.push({ u: String(u), metodo: o.method, redirect: o.redirect, h: Object.fromEntries(h), corpo: b64(corpo) }); if (RISPOSTA === 'giù') throw new TypeError('rete'); return new Response(null, { status: typeof RISPOSTA === 'function' ? RISPOSTA(String(u)) : RISPOSTA }); }; }""")
    return p
async def monta(O, codice=SERVIZIO):
    """mette in rete il codice del servizio, così com'è"""
    await O.evaluate("async t => { const u = URL.createObjectURL(new Blob([t], { type: 'text/javascript' })); window.SERVIZIO = (await import(u)).default; }", codice)
async def chiedi(O, corpo, metodo='POST'):
    """una richiesta al servizio: [stato, testo, chi può leggere la risposta]"""
    return await O.evaluate("async ([c, m]) => { const r = await SERVIZIO.fetch(new Request('https://campana.prova.workers.dev/', m === 'POST' ? { method: m, body: c } : { method: m })); return [r.status, m === 'HEAD' ? '' : await r.text(), r.headers.get('access-control-allow-origin')]; }", [corpo if isinstance(corpo, str) else json.dumps(corpo), metodo])

# ---------- telefoni che possono ricevere avvisi ----------
# un iPhone con l'app sulla Home: il permesso si chiede una volta, con un tocco; l'iscrizione la dà Apple, resta sul telefono e vale per una chiave sola. Sul telefono (localStorage):
# _permesso = la risposta data, _rispondi = che cosa si risponderà, _push = l'iscrizione con la sua chiave segreta, _noApple = Apple non risponde, _serveTocco = per iscriversi vuole un tocco appena dato, anche col permesso,
# _appeso = non risponde mai («permesso», «iscrizione» o «via»: togliere l'iscrizione), finché non si chiama _sblocca()
TELEFONO = "(() => {" + APRI + """ const L = localStorage, ecdh = { name: 'ECDH', namedCurve: 'P-256' };
  window._push = { chieste: 0, colTocco: 0, iscritte: 0, tolte: 0 }; window._pal = []; let tocco = false, toccato = 0; addEventListener('click', () => { tocco = true; toccato = Date.now(); setTimeout(() => { tocco = false; }, 0); }, true);
  const appeso = k => L._appeso === k ? new Promise(ok => { window._sblocca = ok; }) : 0;
  const N = function () {}; Object.defineProperty(N, 'permission', { get: () => L._permesso || 'default' }); window.Notification = N;
  N.requestPermission = async () => { _push.chieste++; if (tocco) _push.colTocco++; await appeso('permesso'); if (!L._permesso) L._permesso = L._rispondi || 'granted'; return L._permesso; };
  Object.defineProperty(navigator, 'setAppBadge', { configurable: true, value: async n => { _pal.push(n); } }); Object.defineProperty(navigator, 'clearAppBadge', { configurable: true, value: async () => { _pal.push(0); } });
  const fatta = o => o && { endpoint: o.e, options: { userVisibleOnly: true, applicationServerKey: da64(o.k).buffer }, getKey: n => da64(n === 'auth' ? o.a : o.p).buffer, unsubscribe: async () => { await appeso('via'); delete L._push; _push.tolte++; return true; } }, mia = () => fatta(JSON.parse(L._push || 'null'));
  PushManager.prototype.getSubscription = async () => mia();
  PushManager.prototype.subscribe = async o => { const no = (n, t) => { throw new DOMException(t, n); }, k = new Uint8Array(o.applicationServerKey); if (L._permesso !== 'granted') no('NotAllowedError', 'permesso'); if (o.userVisibleOnly !== true) no('NotAllowedError', 'visibile'); if (k.length !== 65 || k[0] !== 4) no('InvalidAccessError', 'chiave');
    await appeso('iscrizione'); if (L._noApple) no('AbortError', 'servizio'); if (L._serveTocco && Date.now() - toccato > 3000) no('NotAllowedError', 'serve un tocco'); if (L._push) { if (JSON.parse(L._push).k !== b64(k)) no('InvalidStateError', 'altra chiave'); return mia(); }
    const p = await crypto.subtle.generateKey(ecdh, true, ['deriveBits']), r = n => b64(crypto.getRandomValues(new Uint8Array(n)));
    L._push = JSON.stringify({ e: 'https://web.push.apple.com/Q' + r(60), k: b64(k), p: b64(await crypto.subtle.exportKey('raw', p.publicKey)), d: (await crypto.subtle.exportKey('jwk', p.privateKey)).d, a: r(16) }); _push.iscritte++; return mia(); };
})();"""
CAMPANA = 'https://campana.prova.workers.dev'
CF = {'O': None, 'viste': [], 'giù': False} # Cloudflare: la pagina dove gira il codice, le richieste arrivate, se è spento
async def cloudflare(route):
    r = route.request; CF['viste'].append({'u': r.url, 'metodo': r.method, 'h': await r.all_headers(), 'corpo': r.post_data})
    if CF['giù'] or not CF['O'] or not r.url.startswith(CAMPANA): return await route.abort()
    st, t, chi = await chiedi(CF['O'], r.post_data or '', r.method); await route.fulfill(status=st, headers={**({'Access-Control-Allow-Origin': chi} if chi else {}), 'Content-Type': 'text/plain'}, body=t)
_ctx3 = ctx3
async def ctx3(b, geo=True):
    P, e = await _ctx3(b, geo); await P.context.add_init_script(TELEFONO); await P.context.route(re.compile(r'^https://[^/]*(workers\.dev|push\.apple\.com)'), cloudflare); return P, e
async def collega(b, R):
    """il servizio è in rete; Marco, in Regia, ne incolla l'indirizzo"""
    CF['O'] = CF['O'] or await officina(b); await monta(CF['O'])
    await R.evaluate("u => FM.campanello.collega(u)", CAMPANA); await R.evaluate("() => FM.sync()"); CF['viste'].clear()
async def attiva(P):
    """la persona attiva il pallino sul suo telefono (come col tasto). Il service worker dell'app di Marco si registra da solo solo in https"""
    await P.evaluate("async () => { if (!(await navigator.serviceWorker.getRegistration())) await navigator.serviceWorker.register('sw.js'); await FM.attivaPallino(); await FM.sync(); }")
async def telefono(P): return json.loads(await P.evaluate("() => localStorage._push || 'null'") or 'null')
async def riaperta(P):
    """chiude e riapre l'app, e aspetta che il primo controllo sia finito (col computer carico tarda), poi ancora un attimo: chi deve suonare suona, e se suonasse due volte si vede"""
    await P.reload(); await finche(P, "() => window.FM && FM.stato.fase === 'ok'", None, 12000); await P.wait_for_timeout(700)
# ---------- la finestra con cui il campanello si propone da sé (campanello_da_se_t, campanello_da_se_gia_t) ----------
FOGLIO = """([su, giu]) => { const o = document.querySelector('.fm-camp'); if (!o) return null; const d = o.querySelector('[role=dialog]'), q = e => e.getBoundingClientRect(), r = q(d), h = d.querySelector('h2'), p = document.elementFromPoint(innerWidth / 2, su + 3);
  return { t: o.dataset.t, titolo: h.innerText.trim(), testo: d.innerText.replace(/\\s+/g, ' ').trim(), tasti: [...d.querySelectorAll('button')].map(b => [b.innerText.trim(), b.dataset.camp, Math.round(q(b).width), Math.round(q(b).height)]),
    dentro: r.top >= su - 1 && r.bottom <= innerHeight - giu + 1 && r.left >= 0 && r.right <= innerWidth, intero: d.scrollHeight <= d.clientHeight + 1, modale: d.getAttribute('aria-modal') === 'true' && !!h.id && d.getAttribute('aria-labelledby') === h.id, sopra: !!p && o.contains(p), pagina: document.documentElement.scrollWidth <= innerWidth, larga: Math.round(r.width) }; }"""
async def foglio(P, su=0, giu=0): return await P.evaluate(FOGLIO, [su, giu])
async def compare(P, ms=6000):
    """la finestra è comparsa e ha passato il mezzo secondo in cui non ascolta i tocchi (chi stava per toccare altro non risponde per sbaglio)"""
    return await finche(P, "() => { const o = document.querySelector('.fm-camp.su'); return !!o && performance.now() - o.dataset.da > 550; }", None, ms)
async def niente(P, ms=1300):
    await P.wait_for_timeout(ms); return await P.evaluate("() => !document.querySelector('.fm-camp')")
async def chiusa(P): return await finche(P, "() => !document.querySelector('.fm-camp')", None, 2500)
async def fuori(P):
    """un tocco sul velo, fuori dalla finestra"""
    await P.mouse.click(6, 300); return await chiusa(P)
TORNA = "async () => { document.dispatchEvent(new Event('visibilitychange')); await FM.sync(); }"
# si esce dall'app (la pagina non si vede più) e ci si rientra: subito è ancora la visita di prima, dopo più di cinque minuti è una visita nuova (assente)
ESCE = "() => { Object.defineProperty(document, 'hidden', { configurable: true, get: () => true }); document.dispatchEvent(new Event('visibilitychange')); }"
RIENTRA = "async () => { delete document.hidden; document.dispatchEvent(new Event('visibilitychange')); await FM.sync(); }"
async def assente(P, minuti=6):
    """si esce dall'app, e ci si torna dopo un po'"""
    await P.evaluate("m => { const ora = Date.now; Date.now = () => ora() - m * 60000; try { (" + ESCE + ")(); } finally { Date.now = ora; } }", minuti); await P.evaluate(RIENTRA)
async def tira(P, y=70):
    """un dito che tira giù partendo dal velo, sopra la finestra: torna True se l'app non si è aggiornata (il gesto non è arrivato alla pagina sotto)"""
    t0 = await P.evaluate("() => FM.stato.ts"); cdp = await P.context.new_cdp_session(P); x = await P.evaluate("() => innerWidth / 2")
    await cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]})
    for k in range(1, 17): await cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x, 'y': y + 10 * k}]}); await P.wait_for_timeout(12)
    await cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); await P.wait_for_timeout(1300)
    return await P.evaluate("t => FM.stato.ts === t && !/Aggiorn/.test((document.getElementById('ptr') || {}).innerText || '')", t0)
# quando la finestra cambia faccia, un tocco nello stesso istante sul tasto nuovo (chi tocca due volte): si mette prima del tocco che la fa cambiare
SUBITO = "([t, a]) => { const o = document.querySelector('.fm-camp'); window._subito = 0; new MutationObserver((_, m) => { if (o.dataset.t !== t) return; m.disconnect(); window._subito = 1; o.querySelector(`[data-camp=${a}]`).click(); }).observe(o, { attributes: true }); }"
async def domani(P, k):
    """il giorno dopo: la richiesta lasciata senza risposta può tornare"""
    await P.evaluate("k => { localStorage['fm-' + k + '-campanaVista'] = JSON.stringify(FM.iso(new Date(Date.now() - 864e5))); }", k)
async def pronto(P): await P.evaluate("async () => { if (!(await navigator.serviceWorker.getRegistration())) await navigator.serviceWorker.register('sw.js'); await navigator.serviceWorker.ready; }")
PERMESSO = "() => [_push.chieste, _push.colTocco, _push.iscritte, _push.tolte]"
async def suonate(*pp):
    """che cosa Apple ha portato a ognuno da quando è stato chiesto l'ultima volta: [[quello che c'è nella busta, …], …]. Apple porta solo le buste con la chiave a cui il telefono si è iscritto"""
    V = await CF['O'].evaluate("() => VERSO.splice(0)"); out = []
    for P in pp:
        t = await telefono(P); out.append([json.loads((await CF['O'].evaluate("([v, t]) => apriBusta(v.corpo, t.p, t.d, t.a)", [v, t]))['testo']) for v in V if t and v['u'] == t['e'] and v['h']['authorization'].endswith(', k=' + t['k'])])
    suonate.tutte = V; return out

# ---------- gli avvisi veri ----------
# Con pw.chromium.launch(channel='chromium') gli avvisi del browser sono veri: il service worker dell'app riceve la notifica, la mostra e la chiude davvero. Di finto ci sono solo
# l'icona sulla Home (si segna il numero chiesto) e l'apertura dell'app da un avviso
SPIA = """() => { if (self._pal) return; self._pal = []; self._mostrati = []; self._aperte = []; const d = (o, k, value) => Object.defineProperty(o, k, { configurable: true, writable: true, value });
  d(navigator, 'setAppBadge', async n => { _pal.push(n); }); d(navigator, 'clearAppBadge', async () => { _pal.push(0); }); d(clients, 'openWindow', async u => { _aperte.push(new URL(u, location).href); return null; });
  const m = ServiceWorkerRegistration.prototype.showNotification; ServiceWorkerRegistration.prototype.showNotification = function (t, o) { const x = o || {}; _mostrati.push([t, x.body, !!x.silent, x.data === undefined ? null : x.data]); return m.call(this, t, o); }; }"""
class Telefono:
    """il telefono su cui gira l'app P, anche quando l'app è chiusa"""
    async def prepara(t, P, dove):
        t.P, t.scope, c = P, 'http://localhost:8766/' + dove, P.context; await c.grant_permissions(['geolocation', 'notifications'], origin='http://localhost:8766'); t.reg = {}
        t.Q = await c.new_page(); await t.Q.goto('http://localhost:8766/strumenti/vuota.html'); t.cdp = await c.new_cdp_session(t.Q); t.cdp.on('ServiceWorker.workerRegistrationUpdated', lambda e: [t.reg.__setitem__(r['scopeURL'], r['registrationId']) for r in e['registrations'] if not r.get('isDeleted')])
        await t.cdp.send('ServiceWorker.enable'); await t.Q.wait_for_timeout(300); await t.P.bring_to_front(); t.W = next(w for w in c.service_workers if w.url.startswith(t.scope)); await t.W.evaluate(SPIA); return t
    async def consegna(t, *buste, insieme=False):
        """Apple porta al telefono quello che c'è nelle buste (un testo, oppure un oggetto), una dopo l'altra oppure tutte insieme"""
        for g in ([buste] if insieme else [[x] for x in buste]):
            n = len(await t.W.evaluate('_mostrati')) + len(g); await asyncio.gather(*[t.cdp.send('ServiceWorker.deliverPushMessage', {'origin': 'http://localhost:8766', 'registrationId': t.reg[t.scope], 'data': x if isinstance(x, str) else json.dumps(x)}) for x in g])
            for _ in range(60):
                if len(await t.W.evaluate('_mostrati')) >= n: break
                await t.Q.wait_for_timeout(50)
            else: atteso(False, f'busta senza avviso: {g}')
        await t.Q.wait_for_timeout(250)
    async def avvisi(t): return await t.Q.evaluate("async s => { const r = (await navigator.serviceWorker.getRegistrations()).find(x => x.scope === s); return (await r.getNotifications()).map(n => [n.title, n.body]); }", t.scope)
    async def numero(t): return await t.W.evaluate("() => _pal.length ? _pal[_pal.length - 1] : null")
    async def stato(t): return await t.Q.evaluate("async s => { const c = await caches.open('fm-campana'), r = await c.match(s + 'campana-stato'); return r ? r.json() : null; }", t.scope)
    async def dopo(t):
        """passano più di tre minuti dall'ultima busta: da lì per l'app vale quello che trova nello spazio. Prima, un avviso di cui non trova traccia vuol dire che GitHub è indietro (campanello_telefono_t):
        serve dopo le buste inventate, che parlano di messaggi che non esistono"""
        await t.Q.evaluate("async s => { const c = await caches.open('fm-campana'), r = await c.match(s + 'campana-stato'); if (r) await c.put(s + 'campana-stato', new Response(JSON.stringify(Object.assign(await r.json(), { b: Date.now() - 200000 })))); }", t.scope)
    async def tocca(t):
        """un tocco sull'avviso"""
        await t.W.evaluate("async () => { const [n] = await registration.getNotifications(); self.dispatchEvent(new NotificationEvent('notificationclick', { notification: n })); }"); await t.Q.wait_for_timeout(400)
    async def chiudi(t): await t.P.goto('http://localhost:8766/strumenti/vuota.html'); await t.Q.wait_for_timeout(150)
    async def apri(t): await t.P.goto(t.scope); await t.P.wait_for_timeout(1300); await t.P.evaluate(TOGLI)
