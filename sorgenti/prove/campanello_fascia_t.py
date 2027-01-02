"""Campanello · la chiamata con l'app aperta e gli inviti nella busta (2/1/2027). Avvisi veri del browser.
- una chiamata a tutti si vede anche con l'app aperta, su qualunque pagina: una fascia in alto, che con un tocco apre i Messaggi; letta, chiusa o passato un quarto d'ora se ne va;
- scritta senza rete e partita ore dopo è un messaggio come gli altri;
- durante una chiamata un invito si dice sotto; un invito riservato viaggia nella busta di chi lo riceve anche se a scrivere è uno che non lo vede."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
NUOVO = "async ([g, o, altro]) => { const d = new Date(Date.now() + g * 864e5), e = FM.nuovoEvento(Object.assign({ k: 'cena', q: FM.iso(d) + 'T' + o }, altro)); await FM.sync(); return e.id; }"
FASCIA = "() => { const f = document.querySelector('.fm-fascia'); if (!f) return null; const r = f.getBoundingClientRect(), su = document.elementFromPoint(r.left + 60, r.top + r.height / 2); return { testo: f.innerText.replace(/\\s+/g, ' ').trim(), sopra: !!su && f.contains(su), top: Math.round(r.top), sx: Math.round(r.left), dx: Math.round(innerWidth - r.right), larga: Math.round(r.width), tasti: [...f.querySelectorAll('button')].map(b => { const q = b.getBoundingClientRect(); return [Math.round(q.width), Math.round(q.height)]; }) }; }"
SU = "() => !!document.querySelector('.fm-fascia.su')"
CHIAMA = "n => { FM.chiamaTutti(n); return FM.sync(); }"
async def legge(P): await chat(P); await finche(P, "() => FM.nonLetti() === 0"); await altrove(P); await P.wait_for_timeout(200)
def buona(f, frase): return bool(f) and f['testo'].startswith('🔔 Carlo chiama tutti ' + frase) and f['sopra'] and f['top'] >= 62 and f['sx'] >= 8 and f['dx'] >= 8 and f['larga'] <= 480 and len(f['tasti']) == 2 and all(w >= 44 and h >= 44 for w, h in f['tasti'])
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(channel='chromium'); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c'); await allinea(R, B, C, R)
        for P in (R, B, C): await schermo(P, 402, 874, 62, 34); await altrove(P)
        await collega(b, R); await allinea(B, C)
        for P in (B, R): await attiva(P)
        await allinea(R, B, C, R); T = await Telefono().prepara(B, 'family/b/'); await suonate()

        # 1. app aperta, su ogni pagina: l'avviso resta e la frase si vede in alto. Un tocco apre i Messaggi, e letta se ne va insieme all'avviso
        for pag in ('casa', 'calendario', 'trasporti'):
            await B.evaluate("p => apri(p)", pag); await B.wait_for_timeout(250); await C.evaluate(CHIAMA, 2); await C.wait_for_timeout(400); await T.consegna(*(await suonate(T.Q))[0]); await finche(B, SU); await B.wait_for_timeout(300); f = await B.evaluate(FASCIA)
            atteso(buona(f, 'Sono qui sotto, scendete'), f'app aperta su «{pag}»: {f}'); atteso(len(await T.avvisi()) == 1, f'e l\'avviso resta: {await T.avvisi()}')
            if pag == 'calendario': # la ✕ la toglie e basta: il messaggio resta da leggere, e non torna al controllo dopo
                await B.click('.fm-fascia [data-f=via]'); await allinea(B); await B.wait_for_timeout(200); atteso(await B.evaluate(FASCIA) is None and await B.evaluate('() => FM.nonLetti()') == 1 and await B.evaluate('() => pagina') == 'calendario', 'la ✕ la toglie e basta'); await chat(B)
            else: await B.click('.fm-fascia [data-f=apri]')
            atteso(await finche(B, "() => pagina === 'messaggi' && FM.nonLetti() === 0 && !document.querySelector('.fm-fascia')"), f'un tocco apre i Messaggi: {await B.evaluate("() => pagina")}'); await B.wait_for_timeout(300); atteso(await T.avvisi() == [], f'letta: via anche l\'avviso: {await T.avvisi()}'); await altrove(B); await allinea(B, C)
        # con la chat aperta la fascia non serve
        await chat(B); await B.evaluate("() => { const g = document.querySelector('.chat'); window._viste = 0; new MutationObserver(l => l.forEach(x => x.addedNodes.forEach(n => { if (n.className && String(n.className).includes('fm-fascia')) _viste++; }))).observe(document.body, { childList: true }); }"); await C.evaluate(CHIAMA, 5); await allinea(B); await finche(B, "() => FM.nonLetti() === 0"); atteso(await B.evaluate('() => _viste') == 0, 'con la chat aperta niente fascia'); await altrove(B)
        # chi non ha attivato gli avvisi la vede lo stesso (Carlo: a chiamare è Bice), e chi chiama non vede la sua
        await B.evaluate(CHIAMA, 4); await allinea(C); atteso('Bice chiama tutti Mi serve una mano' in ((await C.evaluate(FASCIA)) or {}).get('testo', '') and await B.evaluate(FASCIA) is None, f'senza avvisi attivi: {await C.evaluate(FASCIA)}'); await legge(C); await legge(R)

        # 2. nell'app di Marco, anche sulla pagina dei mezzi e sull'iPad (al centro, non larga quanto lo schermo)
        await R.evaluate("() => document.querySelector('#fmTab [data-t=muoviti]').click()"); await R.wait_for_timeout(300); await C.evaluate(CHIAMA, 0); await allinea(R); await finche(R, SU); await R.wait_for_timeout(300); f = await R.evaluate(FASCIA); atteso(buona(f, 'È pronto in tavola!'), f'Marco sulla pagina dei mezzi: {f}')
        await schermo(R, 1032, 1376, 24, 20); await R.wait_for_timeout(200); f = await R.evaluate(FASCIA); atteso(f and f['larga'] == 480 and abs(f['sx'] - f['dx']) <= 1 and f['sopra'], f'iPad: {f}'); await schermo(R, 402, 874, 62, 34)
        await R.click('.fm-fascia [data-f=apri]'); atteso(await finche(R, "() => FM_TAB() === 'messaggi' && FM.nonLetti() === 0 && !document.querySelector('.fm-fascia')"), f'Marco: un tocco apre i Messaggi: {await R.evaluate("() => FM_TAB()")}'); await altrove(R)
        # si vede anche sopra il tavolo delle Carte, con una partita vera aperta: il tocco mette via il tavolo, e la partita resta dov'era
        TAVOLO = "() => { const p = FM.moduli.carte.prova.partita(); return [!!document.querySelector('.cg'), !!p && p.g.length]; }"; TASTO = "s => { const e = [...document.querySelectorAll(s)].find(x => x.offsetWidth); e.click(); }"
        await R.evaluate("() => { FM.assegnaModuli('b', ['messaggi', 'carte']); return FM.sync(); }"); await allinea(B); await legge(B); await B.evaluate("() => apriAmpliamento('mio', 'carte')"); await finche(B, "() => [...document.querySelectorAll('[data-modo=classica]')].some(x => x.offsetWidth)"); await B.evaluate(TASTO, '[data-modo=classica]'); await B.wait_for_timeout(200); await B.evaluate(TASTO, '[data-a=inizia]'); await finche(B, "() => !!document.querySelector('.cg')"); inizio = await B.evaluate(TAVOLO)
        await C.evaluate(CHIAMA, 1); await allinea(B); await finche(B, SU); await B.wait_for_timeout(300); f = await B.evaluate(FASCIA); atteso(inizio[0] and inizio[1] >= 2 and buona(f, 'Si parte: tutti pronti!'), f'sopra il tavolo: {inizio} {f}')
        await B.click('.fm-fascia [data-f=apri]'); atteso(await finche(B, "() => pagina === 'messaggi' && !document.querySelector('.cg') && FM.nonLetti() === 0") and await B.evaluate(TAVOLO) == [False, inizio[1]], f'il tocco porta ai Messaggi, la partita resta salvata: {await B.evaluate(TAVOLO)}')
        # lo stesso toccando l'avviso dell'iPhone
        await B.evaluate("() => apriAmpliamento('mio', 'carte')"); await finche(B, "() => [...document.querySelectorAll('[data-a=riprendi]')].some(x => x.offsetWidth)"); await B.evaluate(TASTO, '[data-a=riprendi]'); await finche(B, "() => !!document.querySelector('.cg')"); await T.Q.evaluate("async k => (await caches.open('fm-campana')).put(k + 'campana-tocco', new Response(String(Date.now())))", T.scope)
        await B.evaluate("() => navigator.serviceWorker.dispatchEvent(new MessageEvent('message', { data: 'campana' }))"); atteso(await finche(B, "() => pagina === 'messaggi' && !document.querySelector('.cg')") and await B.evaluate(TAVOLO) == [False, inizio[1]], f'toccato l\'avviso con il tavolo aperto: {await B.evaluate(TAVOLO)}')
        # dopo un quarto d'ora non c'è più
        await altrove(B); await allinea(B, C); await C.evaluate(CHIAMA, 1); await allinea(B); atteso(await finche(B, SU), 'una chiamata nuova')
        await B.evaluate("() => { window._o = Date.now.bind(Date); Date.now = () => _o() + 15.1 * 60000; dispatchEvent(new Event('fm-sync')); }"); await B.wait_for_timeout(100); atteso(await B.evaluate(FASCIA) is None, 'passato il quarto d\'ora se ne va'); await B.evaluate("() => { Date.now = _o; }")
        # bloccata l'app, o alla prima configurazione, non compare niente
        await B.evaluate("() => { dispatchEvent(new Event('fm-sync')); document.documentElement.classList.add('locked'); }"); atteso(await B.evaluate("() => { const f = document.querySelector('.fm-fascia'); return !!f && getComputedStyle(f).visibility === 'hidden'; }"), 'con il blocco la fascia non si vede'); await B.evaluate("() => { document.documentElement.classList.remove('locked'); document.querySelector('#nav').hidden = true; dispatchEvent(new Event('fm-sync')); }"); atteso(await B.evaluate(FASCIA) is None, 'prima che l\'app abbia le sue pagine niente fascia'); await B.evaluate("() => { document.querySelector('#nav').hidden = false; }")

        # 3. scritta senza rete e partita due ore dopo: è un messaggio come gli altri, sull'avviso e nell'app. Partita dopo dieci minuti chiama ancora
        for minuti, titolo, c_e in ((120, 'Carlo ha scritto', False), (10, '🔔 Carlo chiama tutti', True)):
            await legge(B); await allinea(B, C); await T.chiudi(); await suonate(); await stacca(C); await C.evaluate("() => { FM.chiamaTutti(0); }"); await C.wait_for_timeout(300)
            await C.evaluate("n => { const m = FM.mio().msgs.slice(-1)[0]; m.t -= n * 6e4; const a = JSON.parse(localStorage['fm-c-attesa']); a[m.id] -= n * 6e4; localStorage['fm-c-attesa'] = JSON.stringify(a); FM.profilo({}); }", minuti); await riattacca(C); await allinea(C); await C.wait_for_timeout(500); await T.consegna(*(await suonate(T.Q))[0])
            av = await T.avvisi(); atteso(len(av) == 1 and av[0][0] == titolo, f'partita {minuti} minuti dopo: {av}'); await T.apri(); await allinea(B); await B.wait_for_timeout(300); atteso((await B.evaluate(FASCIA) is not None) is c_e and await B.evaluate('() => FM.nonLetti()') == 1, f'e con l\'app aperta: {await B.evaluate(FASCIA)}')

        # 4. durante una chiamata arriva un invito: il titolo resta la chiamata, e sotto l'invito si dice
        await legge(B); await allinea(C, R); await legge(R); await T.chiudi(); await suonate(); await C.evaluate(CHIAMA, 3); await C.wait_for_timeout(400); await T.consegna(*(await suonate(T.Q))[0])
        await allinea(R); await suonate(); cena = await R.evaluate(NUOVO, [2, '20:00', {'n': 'Cena con tutti', 'per': 'tutti'}]); await R.wait_for_timeout(500); sb, = await suonate(T.Q); await T.consegna(*sb); atteso(await T.avvisi() == [['🔔 Carlo chiama tutti', 'Venite un momento · una cena nuova']] and sb[0].get('i') == [cena] and len(sb[0].get('o', [])) == 1, f'chiamata e invito: {await T.avvisi()} {sb}')
        # un invito per la sola Bice: Carlo non lo vede, ma se è lui a scrivere la sua busta lo porta (quella di Marco può essersi persa: di più buste Apple tiene l'ultima)
        solo = await R.evaluate(NUOVO, [3, '20:00', {'n': 'Per la sola Bice', 'per': ['b']}]); await R.wait_for_timeout(400); await suonate(); await allinea(C); await manda(C, 'Ciao'); await C.wait_for_timeout(500); sb, = await suonate(T.Q); atteso(solo in sb[0].get('i', []) and not await C.evaluate("k => FM.eventi().some(x => x.id === k)", solo) and await C.evaluate("k => !document.body.innerText.includes('Per la sola Bice')", solo), f'l\'invito riservato viaggia nella busta di chi lo riceve: {sb}')
        # la chiamata è ancora in vista e la busta parte per altro: sotto si contano anche gli inviti che aspettano
        await T.consegna(*sb); atteso(await T.avvisi() == [['🔔 Carlo chiama tutti', 'Venite un momento · 2 messaggi da leggere · 2 inviti']], f'durante la chiamata si contano anche gli inviti: {await T.avvisi()}')
        print('errori', eR, eB, eC); await b.close()
asyncio.run(main())
