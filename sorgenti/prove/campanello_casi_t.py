"""Campanello · i casi che capitano davvero: due apparecchi di Marco, un modulo tolto e ridato, l'iscrizione che l'iPhone butta via, il telefono sostituito, «Riparti da zero», un iPad con la
versione di prima, dati rovinati, lo spazio di famiglia rinnovato. Suona chi deve, una volta; a chi non c'entra più non arriva niente."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
SPAZIO = "k => Object.values((FM.io() === k ? FM.mio() : FM.tutti()[k] || {}).push || {}).filter(x => x.e).map(x => x.e)" # le iscrizioni di una persona, viste da questo telefono
TORNA = "async () => { document.dispatchEvent(new Event('visibilitychange')); await FM.sync(); }"
async def pronto(P): await P.evaluate("async () => { if (!(await navigator.serviceWorker.getRegistration())) await navigator.serviceWorker.register('sw.js'); await navigator.serviceWorker.ready; }")
async def pagina(R, k): await R.evaluate("k => { document.querySelector('#fmMenuBtn').click(); document.querySelector(`#fmMenuV [data-k=${k}]`).click(); }", k); await R.wait_for_timeout(500)
async def quanti(P, *chi, x='Ci siete?'):
    """P scrive un messaggio: quanti avvisi arrivano a ognuno, e quanti in tutto"""
    await suonate(); await manda(P, x); await finche(P, "() => !Object.keys(JSON.parse(localStorage['fm-' + FM.io() + '-suona'] || '{}')).length", None, 4000); await P.wait_for_timeout(150); v = [len(y) for y in await suonate(*chi)]; return v + [len(suonate.tutte)]
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c'); await allinea(R, B, C, R); await collega(b, R); await allinea(B, C)
        for P in (R, B, C): await altrove(P)
        for P in (B, C): await attiva(P)
        await allinea(R)

        # 1. Marco ha due apparecchi: si attivano uno per uno e suonano tutti e due; spento sull'iPad, l'iPhone suona ancora. Chi scrive da uno non fa suonare l'altro
        I, eI = await regia(b, cfg=await R.evaluate("() => { const k = Object.keys(localStorage).find(x => x.endsWith('cfg') && /fm-r/.test(x)); return [k, localStorage.getItem(k)]; }")); await altrove(I); await allinea(I)
        atteso(await I.evaluate("() => [FM.campanello.possibile(), FM.campanello.acceso()]") == [True, False], 'sull\'iPad il campanello c\'è, ma si attiva a parte'); await attiva(R); await allinea(I); await attiva(I); await allinea(R, B, C)
        atteso(await quanti(B, R, I, C) == [1, 1, 1, 3], 'iPhone e iPad di Marco suonano tutti e due'); await allinea(R, I); v = await quanti(R, I, B, C); atteso(v == [0, 1, 1, 2], f'Marco scrive dall\'iPhone: il suo iPad non suona: {v}')
        await I.evaluate("() => FM.campanello.spegni()"); await allinea(I, B, R, B); v = await quanti(B, R, I); atteso(v == [1, 0, 2], f'spento sull\'iPad, l\'iPhone resta acceso: {v}'); atteso(await R.evaluate("() => FM.campanello.acceso()"), 'e lo sa')
        # da fermi nessuno dei due riscrive il file all'altro, nemmeno se i campi sono in un altro ordine (il file è passato da una versione di prima) o se i dispositivi nella storia sono tanti
        n = {'R': 0, 'I': 0}
        def conta(k): return lambda r: n.__setitem__(k, n[k] + (r.method == 'PATCH' and 'api.github' in r.url))
        R.on('request', conta('R')); I.on('request', conta('I'))
        async def fermi(che):
            await I.evaluate("() => { FM.profilo({}); return FM.sync(); }"); await allinea(R, I); n.update(R=0, I=0)
            for _ in range(3): await allinea(R, I)
            atteso(n == {'R': 0, 'I': 0}, f'{che}: nessuno riscrive: {n}')
        for P in (R, I): await P.evaluate("() => { const { u, k, d, t } = FM.mio().campanello; FM.mio().campanello = { k, d, u, t }; }")
        await fermi('campi in un altro ordine'); await R.evaluate("() => { for (let i = 0; i < 14; i++) FM.mio().push['spento-' + i] = { t: Date.now() - 1e9 + i }; FM.profilo({}); return FM.sync(); }"); await allinea(I); await fermi('tanti dispositivi')
        # l'icona tolta e rimessa quattro volte sull'iPhone: nessuno può sapere che quelle iscrizioni non valgono più, ma iPhone e iPad suonano ancora (con Carlo fanno sette buste)
        FINTE = "([quante, accese]) => { const P = FM.mio().push, x = Object.values(P).find(y => y.e); for (let i = 0; i < quante; i++) P['di prima ' + i] = accese ? { ...x, e: x.e + i, t: Date.now() + i } : { t: Date.now() + i }; FM.profilo({}); return FM.sync(); }"
        await attiva(I); await I.evaluate(FINTE, [4, True]); await allinea(R, B); v = await quanti(B, R, I); atteso(v == [1, 1, 7], f'tolta e rimessa l\'icona, suonano tutti e due: {v}')
        # il servizio accetta venti buste in tutto: di Marco suonano al più dieci apparecchi, i più recenti. Uno vero rimasto fuori si rimette da solo riaprendo l'app lì
        await I.evaluate(FINTE, [14, True]); await allinea(R, B); v = await quanti(B, R, I); atteso(v == [0, 0, 11], f'al più dieci: {v}'); await R.evaluate(TORNA); await R.wait_for_timeout(400); await allinea(R, B); v = await quanti(B, R); atteso(v == [1, 11], f'riaperta l\'app, di nuovo dentro: {v}')
        await allinea(I); await I.evaluate(FINTE, [14, False]); await I.evaluate("() => FM.campanello.spegni()"); await allinea(R); await R.evaluate(TORNA); await R.wait_for_timeout(400); await allinea(R, I, B); v = await quanti(B, R); atteso(v == [1, 2], f'e poi solo i due buoni: {v}')

        # 2. l'iPad ha ancora la versione di prima, che del campanello non sa niente, e riscrive il file di Regia: il collegamento non si perde
        await I.evaluate("async () => { delete FM.mio().campanello; delete FM.mio().push; FM.profilo({}); await FM.sync(); }"); await allinea(R, R, B)
        atteso(await R.evaluate("() => [FM.campanello.collegato(), FM.campanello.acceso()]") == [True, True], 'sull\'iPhone resta tutto'); v = await quanti(B, R, C); atteso(v == [1, 1, 2], f'e suona ancora: {v}'); await allinea(R, C); v = await quanti(C, B, R); atteso(v[0] == 1, f'anche fra gli altri: {v}')

        # 3. tolti i Messaggi a una persona non le arriva più niente; ridati, riparte senza riattivare
        await pagina(R, 'ampliamenti'); await R.click('#fmCorpo [data-mod=messaggi][data-per=c]')
        await allinea(R, B, C); atteso(not await C.evaluate("() => FM.chatAttiva()"), 'tolto il modulo'); v = await quanti(B, C, R); atteso(v == [0, 1, 1], f'a chi non ha più i Messaggi non arriva niente: {v}'); atteso(not await C.evaluate("() => FM.campanello.possibile()"), 'e non lo si propone')
        await R.click('#fmCorpo [data-mod=messaggi][data-per=c]'); await allinea(R, B, C); v = await quanti(B, C); atteso(v[0] == 1 and await C.evaluate("() => _push.iscritte") == 1, f'ridato il modulo riparte da solo: {v}'); await altrove(R)

        # 4. l'iPhone butta via l'iscrizione: tornando all'app se ne fa una nuova, senza chiedere niente, e la vecchia non si usa più
        prima = (await telefono(C))['e']; await C.evaluate("() => { delete localStorage._push; }"); await C.evaluate(TORNA); await C.wait_for_timeout(400); dopo = (await telefono(C) or {}).get('e'); await allinea(C, B)
        atteso(dopo and dopo != prima and await B.evaluate(SPAZIO, 'c') == [dopo] and await C.evaluate("() => _push.chieste") == 1, f'iscrizione rifatta da sola: {dopo != prima}'); v = await quanti(B, C); atteso(v[0] == 1, f'e suona: {v}')

        # 5. il telefono di Bice è stato sostituito. Finché Marco non lo accetta vale quello di prima; poi quello di prima smette, e il nuovo suona quando lo attiva lei
        B2, eB2 = await persona(b, R, 'b'); await altrove(B2); await allinea(B2, R, B, C); v = await quanti(R, B, B2, C); atteso(v == [1, 0, 1, 2], f'telefono non ancora accettato: suona quello di prima: {v}')
        await manda(B2, 'Ho cambiato telefono'); await B2.wait_for_timeout(300); atteso(await suonate(R, C) == [[], []], 'quello che si scrive dal telefono non accettato gli altri non lo vedono: non suona')
        await pagina(R, 'collega'); await R.evaluate("() => document.querySelector('#fmCorpo [data-accchiave=b]').click()"); await R.wait_for_timeout(300); await allinea(R, B2, B, R, C); atteso(await R.evaluate(SPAZIO, 'b') == [], 'accettato il telefono nuovo, l\'iscrizione di quello di prima è tolta'); v = [len(x) for x in await suonate(R, C)]; atteso(v == [1, 1], f'e quello che aveva scritto suona adesso: {v}'); v = await quanti(R, B, B2, C); atteso(v == [0, 0, 1, 1], f'non suona nessuno dei due: {v}')
        await pronto(B2); await attiva(B2); await B.evaluate(TORNA); await allinea(B, R); v = await quanti(R, B, B2); atteso(v[:2] == [0, 1], f'suona solo il nuovo, anche se quello di prima è ancora aperto: {v}')

        # 6. dati rovinati nel file di una persona (Marco, l'unico che può avere più apparecchi): gli altri suonano lo stesso, e non si chiama nessun altro indirizzo
        buona = await C.evaluate("() => JSON.stringify(FM.mio().push)"); CF['viste'].clear(); sua = await R.evaluate("() => JSON.stringify(FM.mio().push)")
        await R.evaluate("""async () => { const P = FM.mio().push, b = { ...Object.values(P).find(x => x.e) }; Object.assign(P, { uno: { ...b, e: 'https://male.example/x' }, due: { ...b, e: 'http://web.push.apple.com/x' }, tre: { ...b, e: 'https://web.push.apple.com.male.example/x' }, quattro: { ...b, p: 'corta' }, cinque: null, sei: 7, sette: 'x', otto: { e: 5, t: 'mai' }, nove: { ...b, e: b.e + '\\n<b>' } }); FM.profilo({}); await FM.sync(); }""")
        await allinea(B2); v = await quanti(B2, R, C); atteso(v == [1, 1, 2], f'suonano i telefoni buoni, e solo quelli: {v}'); atteso(all(re.match(r'^https://web\.push\.apple\.com/Q', x[0]) for q in CF['viste'] for x in json.loads(q['corpo'])['b']), 'nessun altro indirizzo')
        # una chiave scritta bene ma che non è una chiave: quel telefono si salta, gli altri no
        await R.evaluate("""async x => { const P = FM.mio().push = JSON.parse(x), b = Object.values(P).find(y => y.e); P.dieci = { ...b, e: b.e + 'x', p: 'B' + 'x'.repeat(86), t: b.t + 9 }; FM.profilo({}); await FM.sync(); }""", sua); await allinea(B2); v = await quanti(B2, R, C); atteso(v == [1, 1, 2], f'una chiave impossibile non zittisce la famiglia: {v}'); await R.evaluate("x => { FM.mio().push = JSON.parse(x); FM.profilo({}); return FM.sync(); }", sua)
        for brutto in ('[]', '"x"', '7'): await C.evaluate("async x => { FM.mio().push = JSON.parse(x); FM.profilo({}); await FM.sync(); }", brutto); await allinea(R); atteso(await R.evaluate("() => FM.stato.fase") == 'ok' and await R.evaluate(SPAZIO, 'c') == [], f'un campo fatto male ({brutto}) non ferma niente')
        await C.evaluate("async x => { FM.mio().push = JSON.parse(x); FM.profilo({}); await FM.sync(); }", buona)

        # 7. «Riparti da zero» per Carlo: il suo telefono non riceve più, nemmeno se l'app di prima resta aperta; riconsegnata l'app, decide di nuovo
        await allinea(C, R); await R.evaluate("() => FM.azzeraIngresso('c')"); await allinea(R, C, B2); atteso(await R.evaluate(SPAZIO, 'c') == [] and await telefono(C) is None, 'ripartito da zero: niente iscrizione, né nello spazio né sul telefono'); v = await quanti(R, B2, C); atteso(v == [1, 0, 1], f'non suona: {v}')

        # 8. lo spazio di famiglia rinnovato (telefono perso): chi ha il telefono di prima non può più suonare nessuno, perché la chiave cambia. L'indirizzo del servizio resta: Marco non deve
        #    fare niente, e chi si ricollega ricomincia senza che gli si chieda di nuovo il permesso
        chiave = await R.evaluate("() => FM.mio().campanello.k"); await suonate(); CF['viste'].clear(); await pagina(R, 'collega'); g0 = await R.evaluate("() => FM.cfg().gist")
        await R.evaluate("() => { window.confirm = () => true; window.prompt = () => 'ghp_test'; document.querySelector('#fmCorpo [data-a=rinnova]').click(); }"); atteso(await finche(R, "g => FM.cfg().gist !== g", g0, 8000), 'spazio rinnovato'); await R.wait_for_timeout(500)
        nuova, casa = await R.evaluate("() => [FM.mio().campanello.k, FM.campanello.indirizzo()]"); atteso(nuova != chiave and casa == CAMPANA and await R.evaluate("() => FM.campanello.collegato()"), f'chiave nuova, stesso indirizzo: {nuova != chiave} {casa}')
        chi = dict(await R.evaluate("() => FM.campanello.chi()")); atteso(chi['b'] == 0 and chi['r'] <= 1, f'in Regia nessuno risulta attivo finché non si ricollega: {chi}')
        atteso(await finche(R, "k => FM.campanello.acceso() && JSON.parse(localStorage._push).k === k", nuova, 6000) and await R.evaluate("() => _push.chieste") == 1, 'il telefono di Marco si iscrive di nuovo da solo, con la chiave nuova'); await manda(R, 'Spazio nuovo'); await R.wait_for_timeout(300); atteso(await suonate(B2, C) == [[], []], 'con la chiave nuova le iscrizioni di prima non valgono: a chi non si è ancora ricollegato non arriva niente')
        await B2.evaluate("c => FM.collega(c, 'b')", await R.evaluate("() => FM.linkInstallazione('b')")); await B2.wait_for_timeout(600); await allinea(B2, R, B2); atteso(await finche(B2, "k => FM.campanello.acceso() && JSON.parse(localStorage._push).k === k", nuova, 6000) and await B2.evaluate("() => _push.chieste") == 1, f'e anche quello di Bice, appena ricollegato: {await B2.evaluate("() => [FM.campanello.possibile(), FM.campanello.acceso(), _push]")}')
        await allinea(R, B2, R); chi = dict(await R.evaluate("() => FM.campanello.chi()")); atteso(chi['b'] == 1 and chi['r'] == 1, f'ricollegato, risulta attivo: {chi}'); v = await quanti(R, B2); atteso(v == [1, 1], f'suona con la firma nuova: {v}'); atteso([x['k'] == nuova for x in (json.loads(CF['viste'][-1]['corpo']),)] == [True], 'e con la chiave nuova')
        # rinnovato mentre il campanello è scollegato: ricollegandolo la chiave è nuova lo stesso
        await R.evaluate("() => FM.campanello.scollega()"); await allinea(R); g0 = await R.evaluate("() => FM.cfg().gist"); await R.evaluate("() => document.querySelector('#fmCorpo [data-a=rinnova]').click()"); atteso(await finche(R, "g => FM.cfg().gist !== g", g0, 8000) and not await R.evaluate("() => FM.campanello.collegato()"), 'rinnovato da scollegato: resta scollegato')
        await R.wait_for_timeout(500); await collega(b, R); terza = await R.evaluate("() => FM.mio().campanello.k"); atteso(terza not in (nuova, chiave), 'e la chiave di prima non torna')
        print('errori', eR, eB, eC, eI, eB2); await b.close()
asyncio.run(main())
