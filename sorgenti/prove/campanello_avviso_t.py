"""Campanello · il telefono che riceve (campanello/avviso.js nel service worker, motore.js nella pagina): ad app chiusa arriva un avviso col nome di chi ha scritto, mai col testo, e il numero sull'icona
è quello dei messaggi da leggere; ne resta uno solo; letti i messaggi spariscono; toccandolo si aprono i Messaggi; niente che vada storto può impedire l'avviso (l'iPhone, dopo
qualche notifica muta, toglie l'iscrizione). Gli avvisi qui sono quelli veri del browser."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
UNO, TANTI = 'Nuovo messaggio in famiglia', 'Nuovi messaggi in famiglia' # così una busta senza nome, come le manda la versione di prima
MARCO, CARLO, BICE = 'Marco ha scritto', 'Carlo ha scritto', 'Bice ha scritto'
DOVE_SONO = "() => typeof pagina !== 'undefined' ? pagina : (document.querySelector('#fmTab [aria-selected=true], #fmTab .on') || {dataset: {}}).dataset.t"
ULTIMO = "() => window._pal.length ? window._pal[window._pal.length - 1] : null"
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(channel='chromium'); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c'); await allinea(R, B, C, R)
        for P in (R, B, C): await altrove(P)
        await collega(b, R); await allinea(B, C); await attiva(B); await allinea(R, C); T = await Telefono().prepara(B, 'family/b/')

        # 1. app chiusa: arriva un messaggio, poi un altro da un'altra persona. Un avviso solo, col conto giusto, e il numero sull'icona
        await T.chiudi(); await manda(R, 'Stasera pizza da Bice?'); await R.wait_for_timeout(300); d, = await suonate(T.Q); atteso(len(d) == 1, f'una busta per B: {d}'); await T.consegna(*d)
        atteso(await T.avvisi() == [[MARCO, '1 messaggio da leggere']] and await T.numero() == 1, f'app chiusa: avviso e numero: {await T.avvisi()} {await T.numero()}')
        await allinea(C); await manda(C, 'Io porto il dolce'); await C.wait_for_timeout(300); d2, = await suonate(T.Q); await T.consegna(*d2)
        atteso(await T.avvisi() == [[CARLO, '2 messaggi da leggere']] and await T.numero() == 2, f'il secondo prende il posto del primo: {await T.avvisi()} {await T.numero()}')

        # 2. si apre l'app con la rete che non va: i messaggi nuovi non ci sono ancora, ma numero e avviso restano com'erano, anche mettendola via e riprendendola. Tornata la rete, il conto è quello
        guasta = [True]
        async def rete(r): await (r.abort('internetdisconnected') if guasta[0] else r.fallback())
        await B.route('https://api.github.com/**', rete); await T.apri(); await B.evaluate("() => { for (let i = 0; i < 2; i++) document.dispatchEvent(new Event('visibilitychange')); dispatchEvent(new Event('fm-sync')); }"); await B.wait_for_timeout(300)
        atteso(await B.evaluate("() => [FM.stato.fase, FM.nonLetti(), window._pal]") == ['errore', 0, []] and len(await T.avvisi()) == 1, f'senza rete numero e avviso non si toccano: {await B.evaluate("() => [FM.stato.fase, FM.nonLetti(), window._pal]")} {await T.avvisi()}')
        guasta[0] = False; await allinea(B); await B.unroute('https://api.github.com/**')
        # il numero è quello; letti i messaggi spariscono avviso e numero, e il telefono sa fin dove si è letto
        atteso(await B.evaluate("() => FM.nonLetti()") == 2 and await B.evaluate(ULTIMO) == 2 and len(await T.avvisi()) == 1, f'aperta: due da leggere, l\'avviso resta finché non si leggono: {await B.evaluate(ULTIMO)} {await T.avvisi()}')
        await chat(B); atteso(await finche(B, "() => FM.nonLetti() === 0"), 'letti'); await B.wait_for_timeout(300); s = await T.stato()
        atteso(await T.avvisi() == [] and await B.evaluate(ULTIMO) == 0 and s and s['m'] == [] and s['f'] == max(d2[0]['m']), f'letti i messaggi, via l\'avviso e il numero: {await T.avvisi()} {await B.evaluate(ULTIMO)} {s}')

        # 3. una busta in ritardo su cose già lette: l'avviso si mostra (l'iPhone lo vuole) e si toglie subito, e il numero non torna su
        await altrove(B); await T.chiudi(); n = len(await T.W.evaluate('_mostrati')); await T.consegna(*d2); atteso(len(await T.W.evaluate('_mostrati')) == n + 1 and await T.avvisi() == [] and await T.numero() == 0, f'già letti: {await T.avvisi()} {await T.numero()}')

        # 4. due persone scrivono insieme, e nessuna delle due sa dell'altra: il conto le somma, e non conta due volte lo stesso messaggio
        f = s['f']; await T.W.evaluate("() => { const a = caches.open; self._apri = a; caches.open = async (...x) => { await new Promise(r => setTimeout(r, 150)); return a.apply(caches, x); }; }") # memoria lenta: le due buste si accavallano davvero
        await T.consegna({'f': f, 'm': [f + 1000], 'n': 1}, {'f': f, 'm': [f + 2000], 'n': 1}, insieme=True); await T.Q.wait_for_timeout(500); await T.W.evaluate("() => { caches.open = self._apri.bind(caches); }"); atteso(await T.numero() == 2 and await T.avvisi() == [[TANTI, '2 messaggi da leggere']], f'arrivate nello stesso momento: {await T.numero()} {await T.avvisi()}')
        await T.consegna({'f': f, 'm': [f + 1000, f + 2000], 'n': 2}); atteso(await T.numero() == 2 and await T.avvisi() == [[TANTI, '2 messaggi da leggere']], f'due insieme: {await T.numero()} {await T.avvisi()}')
        # letti sull'altro dispositivo (chi manda lo sa): il numero scende; più di sessanta da leggere: vale quanti sono, non quanti ne stanno nella busta
        await T.consegna({'f': f + 2000, 'm': [f + 3000], 'n': 1}); atteso(await T.numero() == 1, f'letti altrove: {await T.numero()}'); await T.consegna({'f': f + 2000, 'm': [f + 3000 + i for i in range(60)], 'n': 75}); atteso(await T.numero() == 75, f'settantacinque: {await T.numero()}')

        # 5. niente può impedire l'avviso: busta vuota, rovinata o strana, memoria o icona che non rispondono
        for x in ('', 'ciao', 'null', '[]', '{"m":"x","f":{},"n":-3}', {'m': [None, 'a', f + 3000], 'f': 'x', 'n': 'y'}): await T.consegna(x)
        atteso((await T.W.evaluate('_mostrati'))[-1][0] in (UNO, TANTI), f'anche con una busta rovinata: {(await T.W.evaluate("_mostrati"))[-1]}')
        await T.W.evaluate("() => { self._vere = [caches.open, navigator.setAppBadge]; caches.open = () => new Promise(() => {}); navigator.setAppBadge = () => { throw new Error('no'); }; }"); await T.consegna({'f': f, 'm': [f + 9000], 'n': 1}); atteso((await T.avvisi())[-1][0] == UNO, f'memoria ferma e icona che non risponde: l\'avviso c\'è lo stesso: {await T.avvisi()}')
        await T.W.evaluate("() => { caches.open = self._vere[0].bind(caches); navigator.setAppBadge = self._vere[1]; }"); await T.Q.wait_for_timeout(300); await T.consegna({'f': f + 9000, 'm': [f + 9500], 'n': 1}); atteso(await T.numero() == 1, f'e dopo riprende: {await T.numero()}')
        # qualcosa che non risponde più, né sì né no: non ferma questo avviso, né quello dopo, né il tocco
        FERMA = "nomi => { self._rimetti = nomi.map(n => { const v = n.split('.'), k = v.pop(), o = v.reduce((a, x) => a[x], self), era = o[k]; o[k] = () => new Promise(() => {}); return () => { o[k] = era; }; }); }"
        for i, fermi in enumerate((['Cache.prototype.match', 'ServiceWorkerRegistration.prototype.getNotifications', 'Clients.prototype.matchAll'], ['navigator.setAppBadge', 'Cache.prototype.put'])):
            await T.W.evaluate(FERMA, fermi); await T.consegna({'f': f + 9500, 'm': [f + 9600 + i], 'n': 1}, {'f': f + 9500, 'm': [f + 9600 + i], 'n': 1})
            if i: await T.tocca(); await T.Q.wait_for_timeout(1000); atteso(await T.W.evaluate('_aperte.splice(0).length') == 1, 'il tocco apre l\'app lo stesso')
            await T.W.evaluate("() => _rimetti.forEach(f => f())"); await T.Q.wait_for_timeout(1500)
        await T.consegna({'p': 1}); atteso('funziona' in str((await T.avvisi())[-1:]), f'la prova si riconosce: {await T.avvisi()}')

        # 6. il numero è quello dell'app: messaggi da leggere e altre novità (un invito senza risposta)
        await T.dopo(); await T.apri(); await chat(B); await B.wait_for_timeout(500); await altrove(B); await B.wait_for_timeout(300); await R.evaluate("() => { const d = new Date(Date.now() + 3 * 864e5); FM.nuovoEvento({ k: 'cena', q: FM.iso(d) + 'T20:00', d: 'da noi' }); return FM.sync(); }"); await allinea(B); await B.wait_for_timeout(300); atteso(await B.evaluate(ULTIMO) == 1, f'un invito: {await B.evaluate(ULTIMO)}')
        await T.chiudi(); await suonate(); await manda(R, 'Rispondete!'); await R.wait_for_timeout(300); d, = await suonate(T.Q); await T.consegna(*d); atteso(await T.numero() == 2 and await T.avvisi() == [[MARCO, '1 messaggio da leggere']], f'un messaggio e un invito: {await T.numero()} {await T.avvisi()}')

        # 7. si tocca l'avviso ad app chiusa: si apre l'app, sui Messaggi. Un tocco di molto prima non c'entra più
        await T.tocca(); atteso(await T.W.evaluate('_aperte') == [T.scope] and await T.avvisi() == [], f'il tocco apre l\'app: {await T.W.evaluate("_aperte")}'); await T.apri(); atteso(await B.evaluate(DOVE_SONO) == 'messaggi', f'aperta dall\'avviso: sui Messaggi: {await B.evaluate(DOVE_SONO)}')
        await altrove(B); await B.reload(); await B.wait_for_timeout(1300); atteso(await B.evaluate(DOVE_SONO) == 'casa', f'riaperta dall\'icona: su Oggi: {await B.evaluate(DOVE_SONO)}')
        await B.evaluate("async () => (await caches.open('fm-campana')).put('campana-tocco', new Response(String(Date.now() - 120000)))"); await B.reload(); await B.wait_for_timeout(1300); atteso(await B.evaluate(DOVE_SONO) == 'casa', 'un tocco di due minuti fa non conta')

        # 8. app aperta: il messaggio compare subito, senza aspettare il controllo a tempo, e l'avviso non resta; toccandolo si va ai Messaggi
        await B.evaluate("() => { window._giri = 0; const g = window.fetch; window.fetch = (...a) => { if (/api\\.github/.test(a[0])) _giri++; return g(...a); }; }"); await suonate(); await manda(R, 'Ci siete?'); await R.wait_for_timeout(300); d, = await suonate(T.Q); await T.consegna(*d)
        atteso(await finche(B, "() => FM.messaggi().some(m => m.x === 'Ci siete?')") and await T.avvisi() == [], f'app davanti agli occhi: il messaggio c\'è già e l\'avviso non resta: {await T.avvisi()}')
        await T.W.evaluate("() => Object.defineProperty(WindowClient.prototype, 'visibilityState', { configurable: true, get: () => 'hidden' })"); await manda(R, 'Allora?'); await R.wait_for_timeout(300); d, = await suonate(T.Q); await T.consegna(*d); atteso(len(await T.avvisi()) == 1, 'app aperta ma messa via: l\'avviso resta')
        await T.tocca(); atteso(await finche(B, "() => pagina === 'messaggi'") and len(await T.W.evaluate('_aperte')) == 1, 'toccato con l\'app già aperta: si va ai Messaggi, senza aprirne un\'altra')
        # GitHub lento: finché il messaggio non c'è, l'app non rimette il numero di prima al posto di quello arrivato con l'avviso. Letto senza rete, avviso e numero si sistemano quando la rete torna
        via = asyncio.Event()
        async def lenta(r): await via.wait(); await r.fallback()
        await altrove(B); await allinea(B); await B.wait_for_timeout(300); await B.route('https://api.github.com/**', lenta); await suonate(); await manda(R, 'Chi viene?'); await R.wait_for_timeout(300); d, = await suonate(T.Q); await B.evaluate("() => { window._pal.length = 0; }"); n = await T.numero(); await T.consegna(*d); await B.evaluate("() => { dispatchEvent(new Event('fm-sync')); }"); await B.wait_for_timeout(300); v = await B.evaluate("() => [window._pal, FM.messaggi().some(m => m.x === 'Chi viene?')]"); atteso(v == [[], False] and len(await T.avvisi()) == 1, f'GitHub lento: il numero non torna indietro: {v} {n} {await T.numero()} {await T.avvisi()}')
        via.set(); atteso(await finche(B, "() => FM.messaggi().some(m => m.x === 'Chi viene?') && window._pal.length", None, 6000) and await B.evaluate(ULTIMO) == await T.numero(), f'arrivato, il numero è lo stesso: {await B.evaluate("() => window._pal")} {await T.numero()}'); await B.unroute('https://api.github.com/**')
        await stacca(B); await B.evaluate("() => { window._pal.length = 0; document.dispatchEvent(new Event('visibilitychange')); }"); await B.wait_for_timeout(200); atteso(await B.evaluate("() => window._pal") == [], f'ripresa in mano senza rete: il numero resta quello dell\'icona: {await B.evaluate("() => window._pal")}');
        # si legge senza rete: numero e avviso se ne vanno subito, e il messaggio dopo conta per uno anche se chi scrive non sa ancora che gli altri sono letti
        await chat(B); atteso(await finche(B, "() => FM.nonLetti() === 0"), 'letto senza rete'); ok = await finche(B, "() => window._pal[window._pal.length - 1] === novita()"); altre = await B.evaluate("() => novita()"); atteso(ok and await T.avvisi() == [], f'letto senza rete, numero e avviso se ne vanno subito: {await B.evaluate("() => window._pal")} {altre} {await T.avvisi()}')
        await altrove(B); await suonate(); await manda(R, 'E il vino?'); await R.wait_for_timeout(300); d, = await suonate(T.Q); await T.consegna(*d); atteso(len(d[0]['m']) == 2 and await T.numero() == 1 + altre and await T.avvisi() == [[MARCO, '1 messaggio da leggere']], f'quello dopo conta per uno: {d} {await T.numero()} {await T.avvisi()}')
        # uno scaricato e uno che per ora conosce solo l'avviso: letto il primo, il secondo resta nel conto e l'avviso non sparisce
        await riattacca(B); await allinea(B); await B.wait_for_timeout(300); await stacca(B); await suonate(); await manda(R, 'E il pane?'); await R.wait_for_timeout(300); d, = await suonate(T.Q); await T.consegna(*d); atteso(await T.numero() == 2 + altre, f'due da leggere: {await T.numero()}'); await chat(B); atteso(await finche(B, "() => FM.nonLetti() === 0"), 'letto il primo')
        ok = await finche(B, "n => window._pal[window._pal.length - 1] === n", 1 + altre); s = await T.stato(); atteso(ok and len(await T.avvisi()) == 1 and len(s['m']) == 1, f'quello non ancora scaricato resta nel conto: {await B.evaluate("() => window._pal")} {altre} {await T.avvisi()} {s}')
        await riattacca(B); await allinea(B); atteso(await finche(B, "() => FM.messaggi().some(m => m.x === 'E il pane?') && FM.nonLetti() === 0 && window._pal[window._pal.length - 1] === novita()", None, 6000), f'tornata la rete: {await B.evaluate("() => [window._pal, novita(), FM.nonLetti()]")}'); await B.wait_for_timeout(200); atteso(await T.avvisi() == [], f'e l\'avviso se ne va: {await T.avvisi()}')

        # 9. una versione nuova dell'app non fa dimenticare niente; l'app di Marco fa lo stesso
        s = await T.stato(); await T.W.evaluate("async () => { const e = new ExtendableEvent('activate'); self.dispatchEvent(e); await new Promise(r => setTimeout(r, 300)); }"); atteso(s and await T.stato() == s, 'aggiornata l\'app, resta quello che si è letto')
        await attiva(R); await allinea(B); M = await Telefono().prepara(R, 'muoviti/'); await suonate(); await M.chiudi(); await manda(B, 'Arrivo'); await B.wait_for_timeout(300); d, = await suonate(M.Q); await M.consegna(*d); atteso((await M.avvisi())[0][0] == BICE and await M.numero() == len(d[0]['m']), f'Marco: avviso e numero: {await M.avvisi()} {await M.numero()} {d}')
        await M.tocca(); await M.apri(); atteso(await finche(R, "() => !!document.querySelector('#fmRegia .thread')"), 'Marco: toccato l\'avviso, si aprono i Messaggi')

        # 10. spenti gli avvisi, o fatto ripartire da zero il telefono, non resta niente: né iscrizione, né ore dei messaggi, né numero
        await B.evaluate("() => FM.campanello.spegni()"); await B.wait_for_timeout(300); await B.evaluate("() => window.dispatchEvent(new Event('fm-sync'))"); await B.wait_for_timeout(300); atteso(await T.stato() is None, f'spenti gli avvisi, via le ore dei messaggi: {await T.stato()}')
        await attiva(B); await B.wait_for_timeout(300); atteso(await T.stato() is not None, 'riattivati, si ricomincia a tenerle'); await allinea(B, R); await R.evaluate("async () => { await FM.azzeraIngresso('b'); await FM.sync(); }"); await allinea(B); await B.wait_for_timeout(1500)
        atteso(await T.stato() is None and await B.evaluate("() => !localStorage.getItem('_push') && (window._pal.length === 0 || window._pal[window._pal.length - 1] === 0)"), f'ripartito da zero: {await T.stato()} {await B.evaluate("() => [localStorage.getItem(\'_push\'), window._pal]")}')
        print('errori', eR, eB, eC); await b.close()
asyncio.run(main())
