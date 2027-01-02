"""Campanello · il controllo da Regia (deciso da Marco l'1/1/2027): in «Chi lo riceve» c'è «Prova» su ogni persona, e si vede se un telefono non riceve più.
Che un telefono non è più iscritto lo dice Apple (404 o 410) a chi gli manda qualcosa: chi lo viene a sapere lo scrive nel suo file, gli altri smettono di provarci, Regia lo mostra, e
il telefono, la prossima volta che lì si apre l'app, si iscrive da capo da solo (una volta per visita). Gli avvisi qui sono quelli veri del browser."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
async def pagina(P, k='campanello'):
    await P.evaluate("k => { const b = document.getElementById('fmMenuBtn'); (b.offsetParent ? b : document.getElementById('mvMenuBtn')).click(); document.querySelector(`#fmMenuV [data-t=regia][data-k=${k}]`).click(); }", k); await P.wait_for_timeout(350)
async def rivista(P): await pagina(P, 'collegamenti'); await pagina(P)
RIGHE = "() => Object.fromEntries([...document.querySelectorAll('#fmCorpo .row')].map(r => { const b = r.querySelector('[data-a=provachi]'); return [r.querySelector('.t').innerText.trim(), [(r.querySelector('.tag') || {}).innerText || '', b ? b.offsetHeight : 0]]; }))"
DETTO = "() => (document.querySelector('#fmCorpo [data-st=chi]') || {}).textContent || ''"
STRETTA = "() => document.documentElement.scrollWidth <= innerWidth + 1 && [...document.querySelectorAll('#fmCorpo .row')].every(x => x.scrollWidth <= x.clientWidth + 1)"
async def dice(P, pezzo, che):
    ok = await finche(P, "x => ((document.querySelector('#fmCorpo [data-st=chi]') || {}).textContent || '').includes(x)", pezzo, 6000); atteso(ok, f'{che}: {await P.evaluate(DETTO)!r}')
async def apple(*no):
    """per Apple questi telefoni non sono più iscritti (410); agli altri l'avviso arriva"""
    await CF['O'].evaluate("no => { window.RISPOSTA = u => no.includes(u) ? 410 : 201; }", list(no))
async def rifatta(P, prima):
    """aspetta che il telefono si sia iscritto da capo, e che l'abbia scritto nello spazio di famiglia"""
    ok = await finche(P, "e => { try { const x = JSON.parse(localStorage._push || 'null'); return !!x && x.e !== e && Object.values(FM.mio().push).some(y => y.e === x.e); } catch (z) { return false; } }", prima, 6000); await P.evaluate("() => FM.sync()"); await P.wait_for_timeout(300); return ok
def verso(u): return sum(1 for v in suonate.tutte if v['u'] == u)
CHI, MUTI, MIEI = "() => Object.fromEntries(FM.campanello.chi())", "() => FM.campanello.muti()", "() => Object.keys(FM.mio().muti || {}).sort()"
PROVA = "k => FM.campanello.prova(k).then(() => 'ok', e => e.message)"
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(channel='chromium'); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c'); D, eD = await persona(b, R, 'd'); await allinea(R, B, C, D, R)
        await schermo(R, 402, 874, 62, 34); await collega(b, R); await allinea(B, C, D); await attiva(R); await attiva(B); await attiva(C); await allinea(R, B, C, D, R); T = await Telefono().prepara(B, 'family/b/')
        tB, tC = await telefono(B), await telefono(C); devB, devC = [await P.evaluate("() => Object.keys(FM.mio().push)[0]") for P in (B, C)]

        # 1. «Chi lo riceve»: «Prova» accanto a chi ha attivato gli avvisi (non a sé: per il proprio telefono c'è il tasto sopra; non a chi deve ancora attivarli)
        await pagina(R); r = await R.evaluate(RIGHE); atteso(set(r) == {'Marco (tu)', 'Bice', 'Carlo', 'Dario'}, f'le persone: {r}')
        atteso(r['Bice'][0].startswith('✓ attivo') and r['Bice'][1] >= 44 and r['Carlo'][1] >= 44 and r['Marco (tu)'][1] == 0 and r['Dario'] == ['da attivare', 0], f'«Prova» dove serve, alto almeno 44: {r}')
        atteso(await R.evaluate(STRETTA), 'la riga col tasto sta nello schermo')
        atteso(await R.evaluate("() => [...document.querySelectorAll('#fmCorpo [data-a=provachi]')].every(x => /Prova/.test(x.textContent) && /Bice|Carlo/.test(x.getAttribute('aria-label') || ''))"), 'il tasto dice di chi è la prova anche a chi non vede')

        # 2. «Prova» su Bice: una busta sola, al suo telefono, che dice di chi è la prova. Ad app chiusa l'avviso arriva
        await T.chiudi(); await suonate(); CF['viste'].clear(); await R.click('#fmCorpo [data-a=provachi][data-k=b]'); await dice(R, 'Mandato', 'la prova a Bice'); atteso('Bice' in await R.evaluate(DETTO), f'dice a chi: {await R.evaluate(DETTO)}')
        sb, sc, sr = await suonate(T.Q, C, R); atteso(len(sb) == 1 and sb[0].get('p') == 1 and sb[0]['da'] == 'Marco' and sb[0]['m'] == [] and sb[0]['n'] == 0 and set(sb[0]) == {'f', 'm', 'n', 'da', 'p', 'w'} and sc == [] and sr == [] and len(CF['viste']) == 1, f'una busta sola, a Bice: {sb} {sc} {sr} {len(CF["viste"])}')
        await T.consegna(*sb); atteso(await T.avvisi() == [['🔔 Il campanello funziona', 'È solo una prova di Marco']], f'sul telefono di Bice: {await T.avvisi()}'); atteso(await R.evaluate(MIEI) == [], 'niente da segnalare')
        # con l'app aperta e davanti agli occhi l'avviso della prova resta: se sparisse dopo un attimo non si capirebbe se funziona
        await T.apri(); await allinea(B); await B.wait_for_timeout(500); atteso(await T.avvisi() == [], 'aprendo l\'app l\'avviso di prima va via'); await T.consegna({'p': 1, 'da': 'Marco'}); await B.wait_for_timeout(2500)
        atteso(await T.avvisi() == [['🔔 Il campanello funziona', 'È solo una prova di Marco']], f'app aperta: la prova resta in vista: {await T.avvisi()}')
        # solo Regia prova i telefoni degli altri; chi non ha attivato gli avvisi non si può provare; servizio spento: lo dice
        atteso(await B.evaluate(PROVA, 'c') == 'solo Regia' and 'non ha' in await R.evaluate(PROVA, 'd'), f'chi e a chi: {await B.evaluate(PROVA, "c")!r} {await R.evaluate(PROVA, "d")!r}')
        CF['giù'] = True; await R.click('#fmCorpo [data-a=provachi][data-k=c]'); await dice(R, 'non risponde', 'servizio spento'); CF['giù'] = False; atteso(await R.evaluate(MIEI) == [] and (await R.evaluate(CHI))['c'] == 1, 'e Carlo resta attivo: non è colpa del suo telefono')

        # 3. per Apple il telefono di Bice non è più iscritto: la prova lo dice, la riga lo mostra, e resta scritto nel file di chi l'ha saputo
        await apple(tB['e']); await R.click('#fmCorpo [data-a=provachi][data-k=b]'); await dice(R, 'non è più iscritto', 'Apple dice di no'); await R.wait_for_timeout(300); r = await R.evaluate(RIGHE)
        atteso('non riceve più' in r['Bice'][0] and r['Bice'][1] >= 44 and r['Carlo'][0].startswith('✓ attivo'), f'la riga di Bice: {r}'); atteso('apre l\'app' in await R.evaluate(DETTO), f'dice che si sistema da solo: {await R.evaluate(DETTO)}')
        atteso(await R.evaluate(MIEI) == ['b.' + devB] and (await R.evaluate(CHI))['b'] == 0 and await R.evaluate(MUTI) == {'b': 1}, f'segnato: {await R.evaluate(MIEI)} {await R.evaluate(CHI)} {await R.evaluate(MUTI)}')
        atteso(await R.evaluate(STRETTA), 'anche con «non riceve più» la riga sta nello schermo')
        # «Chiama tutti» non promette chi non riceve; e a quel telefono non si manda più niente
        await chat(R); await R.click('.rapidi [data-a=formChiama]'); await R.wait_for_timeout(250); chi = await R.evaluate("() => (document.querySelector('.prform [role=status]') || {}).innerText || ''")
        atteso('Carlo' in chi and 'Bice' not in chi, f'«Chiama tutti» dice chi la sente davvero: {chi!r}'); await R.click('.prform [data-a=formChiudi]'); await suonate(); await manda(R, 'Ci siete?'); await R.wait_for_timeout(600)
        atteso([len(x) for x in await suonate(T.Q, C)] == [0, 1], 'a un telefono che per Apple non c\'è più non si riprova'); await altrove(R)

        # 4. Bice riapre l'app: si iscrive da capo da sola, senza che le venga chiesto niente. Regia la rivede attiva, la segnalazione si butta, e il campanello le arriva di nuovo
        await riaperta(B); atteso(await rifatta(B, tB['e']), 'si iscrive da capo'); p, nB = await B.evaluate("() => window._push"), await telefono(B)
        atteso(p == {'chieste': 0, 'colTocco': 0, 'iscritte': 1, 'tolte': 1} and nB['e'] != tB['e'], f'iscrizione nuova, senza domande: {p}')
        await allinea(R, B, R); atteso((await R.evaluate(CHI))['b'] == 1 and await R.evaluate(MUTI) == {} and await R.evaluate(MIEI) == [], f'Regia la rivede attiva: {await R.evaluate(CHI)} {await R.evaluate(MUTI)} {await R.evaluate(MIEI)}')
        await suonate(); await manda(R, 'Eccomi'); await R.wait_for_timeout(600); sb, = await suonate(B); atteso(len(sb) == 1 and sb[0]['da'] == 'Marco', f'e suona di nuovo: {sb}')
        await pagina(R); atteso((await R.evaluate(RIGHE))['Bice'][0].startswith('✓ attivo'), f'la riga torna com\'era: {await R.evaluate(RIGHE)}'); await altrove(R)

        # 5. lo stesso quando se ne accorge un altro, scrivendo: Bice manda un messaggio e per Apple il telefono di Carlo non c'è più. Regia lo vede senza fare niente
        await apple(tB['e'], tC['e']); await allinea(B); await suonate(); await manda(B, 'Chi viene?'); await B.wait_for_timeout(600); await B.evaluate("() => FM.sync()"); await B.wait_for_timeout(400)
        atteso(len((await suonate(C))[0]) == 1 and await B.evaluate(MIEI) == ['c.' + devC], f'se ne accorge chi scrive: {await B.evaluate(MIEI)}'); await allinea(R); await pagina(R); r = await R.evaluate(RIGHE)
        atteso('non riceve più' in r['Carlo'][0] and r['Carlo'][1] >= 44 and r['Bice'][0].startswith('✓ attivo'), f'Regia vede Carlo: {r}'); await altrove(R)
        await manda(B, 'Allora?'); await B.wait_for_timeout(600); await B.evaluate("() => FM.sync()"); await B.wait_for_timeout(300); atteso((await suonate(C))[0] == [], 'e a Carlo non si riprova a ogni messaggio')

        # 6. una volta per visita: se Apple dice di no anche all'iscrizione nuova, l'app aperta non ci riprova in continuazione. Alla visita dopo sì
        await riaperta(C); atteso(await rifatta(C, tC['e']), 'Carlo si iscrive da capo'); nC = await telefono(C); await allinea(R, B); atteso((await R.evaluate(CHI))['c'] == 1 and await B.evaluate(MIEI) == [], f'attivo di nuovo: {await R.evaluate(CHI)} {await B.evaluate(MIEI)}')
        await apple(tB['e'], tC['e'], nC['e']); await manda(R, 'E adesso?'); await R.wait_for_timeout(600); await R.evaluate("() => FM.sync()"); await R.wait_for_timeout(300); await allinea(C); await C.wait_for_timeout(500); await allinea(C, R)
        atteso((await R.evaluate(CHI))['c'] == 0 and (await C.evaluate("() => window._push"))['iscritte'] == 1, f'nella stessa visita non si ripete: {await R.evaluate(CHI)} {await C.evaluate("() => window._push")}')
        await apple(tB['e'], tC['e']); await C.evaluate("() => document.dispatchEvent(new Event('visibilitychange'))"); await C.evaluate("() => FM.sync()"); atteso(await rifatta(C, nC['e']), 'alla visita dopo si iscrive da capo')
        atteso((await C.evaluate("() => window._push"))['iscritte'] == 2, f'una volta sola: {await C.evaluate("() => window._push")}'); await allinea(R, C, R); atteso((await R.evaluate(CHI))['c'] == 1 and await R.evaluate(MIEI) == [], f'e torna attivo: {await R.evaluate(CHI)}')

        # 7. un vecchio apparecchio di Marco che per Apple non c'è più (icona tolta e rimessa): chi scrive lo viene a sapere, non conta più e non gli si manda più niente. Quello buono resta
        vecchio = 'https://web.push.apple.com/Q' + 'z' * 60
        await R.evaluate("e => { const m = FM.mio(), mia = Object.values(m.push).find(x => x.e); m.push.vecchio1 = { e, p: mia.p, a: mia.a, t: Date.now() - 1000 }; FM.profilo({}); return FM.sync(); }", vecchio)
        await allinea(C, R); atteso((await R.evaluate(CHI))['r'] == 2, f'due apparecchi: {await R.evaluate(CHI)}'); await apple(tB['e'], tC['e'], vecchio); await suonate(); await manda(C, 'Uno'); await C.wait_for_timeout(600); await C.evaluate("() => FM.sync()"); await C.wait_for_timeout(300)
        sr, = await suonate(R); atteso(len(sr) == 1 and verso(vecchio) == 1, f'la prima volta si prova con tutti e due: {len(sr)} {verso(vecchio)}')
        await allinea(R, C); atteso((await R.evaluate(CHI))['r'] == 1 and await R.evaluate("() => !!FM.campanello.acceso()") and (await R.evaluate("() => window._push"))['tolte'] == 0, f'il vecchio non conta più, il buono resta com\'è: {await R.evaluate(CHI)}')
        await manda(C, 'Due'); await C.wait_for_timeout(600); sr, = await suonate(R); atteso(len(sr) == 1 and verso(vecchio) == 0, f'al buono sì, al vecchio più niente: {len(sr)} {verso(vecchio)}')

        # 8. iPhone e iPad di Marco segnalano insieme due telefoni diversi: non si perde niente; e quando i due si sono iscritti da capo le segnalazioni spariscono da tutti e due, senza rimbalzare
        I, eI = await regia(b, cfg=await R.evaluate("() => { const k = Object.keys(localStorage).find(x => x.endsWith('cfg') && /fm-r/.test(x)); return [k, localStorage.getItem(k)]; }")); await altrove(I); await allinea(I, R, B, C)
        nB, nC = await telefono(B), await telefono(C); await apple(nB['e'], nC['e'], vecchio); ri, rr = await asyncio.gather(I.evaluate(PROVA, 'c'), R.evaluate(PROVA, 'b')); atteso('non è più iscritto' in ri and 'non è più iscritto' in rr, f'{ri!r} {rr!r}')
        await allinea(R, I, R, I); due = sorted(['b.' + devB, 'c.' + devC]); atteso(await R.evaluate(MIEI) == due and await I.evaluate(MIEI) == due and await I.evaluate(MUTI) == {'b': 1, 'c': 1, 'r': 1}, f'tutte e due, su tutti e due: {await R.evaluate(MIEI)} {await I.evaluate(MIEI)} {await I.evaluate(MUTI)}')
        await apple(vecchio); await riaperta(B); await rifatta(B, nB['e']); await riaperta(C); await rifatta(C, nC['e']); await allinea(R, I, R, I)
        atteso(await R.evaluate(MIEI) == [] and await I.evaluate(MIEI) == [] and await I.evaluate(MUTI) == {'r': 1} and (await R.evaluate(CHI))['b'] == 1, f'pulito su tutti e due: {await R.evaluate(MIEI)} {await I.evaluate(MIEI)} {await I.evaluate(MUTI)}')
        n = {'R': 0, 'I': 0}
        def conta(k): return lambda r: n.__setitem__(k, n[k] + (r.method == 'PATCH' and 'api.github' in r.url))
        R.on('request', conta('R')); I.on('request', conta('I')); await allinea(R, I); n.update(R=0, I=0)
        for _ in range(3): await allinea(R, I)
        atteso(n == {'R': 0, 'I': 0}, f'da fermi i due non si riscrivono: {n}')

        # 9. un telefono con una versione guasta scrive segnalazioni senza capo né coda: chi le legge tiene solo quelle fatte bene (poche), e nessuna conta
        prima = await R.evaluate(CHI)
        await C.evaluate("""dev => { const g = new Proxy(Object.assign({}, FM.mio().muti, { 'b.nessuno': 'x', zz: 'x', 'b.': 'y', 'q.q': 'z', ['b.' + dev]: 12345, 'c.ogg': { a: 1 }, 'r.lunga': 'x'.repeat(200), ['a.' + 'k'.repeat(60)]: 'x' }), { deleteProperty: () => true }); for (let i = 0; i < 80; i++) g['a.finto' + i] = 'v' + i;
          Object.defineProperty(FM.mio(), 'muti', { enumerable: true, configurable: true, get: () => g, set: () => {} }); FM.profilo({}); return FM.sync(); }""", devB)
        await allinea(R); await R.wait_for_timeout(300); v = await R.evaluate("() => FM.tutti().c.muti"); atteso(await R.evaluate(CHI) == prima and await R.evaluate(MUTI) == {'r': 1}, f'non contano: {await R.evaluate(CHI)} {await R.evaluate(MUTI)}')
        atteso(isinstance(v, dict) and 0 < len(v) <= 40 and all(re.match(r'^[a-fr]\.[\w-]{1,40}$', k) and isinstance(x, str) and len(x) <= 40 for k, x in v.items()) and 'b.nessuno' in v and 'r.vecchio1' in v and 'b.' + devB not in v, f'resta solo la forma giusta: {len(v) if isinstance(v, dict) else v}')
        print('errori', eR, eB, eC, eD, eI); await b.close()
asyncio.run(main())
