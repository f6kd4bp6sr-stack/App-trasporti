"""Campanello · si propone da sé, per chi il permesso l'ha già dato (1/1/2027, scelto da Marco). Chi aveva attivato il numero semplice sull'icona ha già detto di sì all'iPhone: alla
prima apertura il telefono si iscrive da solo, senza toccare niente, e una finestra glielo dice, con il tasto per spegnere. Se Apple in quel momento non risponde si riprova alla
visita dopo, in silenzio; se l'iPhone vuole comunque un tocco, lo si chiede. Vale anche nell'app di Marco, sul telefono e sull'iPad.
(Chi il permesso non l'ha mai dato: campanello_da_se_t.)"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
exec(open(os.path.join(QUI, 'leggibile.py'), encoding='utf-8').read())
SUO = "() => { const k = Object.keys(localStorage).find(x => x.endsWith('cfg') && /fm-r/.test(x)); return [k, localStorage.getItem(k)]; }"
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); T = {}
        for k in 'cde': T[k] = await persona(b, R, k)
        (C, eC), (D, eD), (E, eE) = (T[k] for k in 'cde'); I, eI = await regia(b, cfg=await R.evaluate(SUO)); await allinea(R, C, D, E, I, R)
        for P in (R, I, C, D, E): await pronto(P)
        async def riapre(P): await riaperta(P); await P.evaluate(TOGLI)
        # il numero semplice, attivato quando il campanello non c'era: il permesso dell'iPhone c'è, l'iscrizione no. Sull'iPad di Marco il permesso c'è già
        for P in (C, D, E): await P.evaluate("() => FM.attivaPallino()")
        await I.evaluate("() => { localStorage._permesso = 'granted'; }"); atteso([await P.evaluate("() => [FM.badgeOk(), _push.iscritte]") for P in (C, D, E)] == [[True, 0]] * 3, 'numero semplice: permesso sì, iscrizione no')

        # 1. Marco collega il campanello: a metà visita non succede niente
        await collega(b, R); await allinea(C, D, E, I); atteso(await niente(D, 900) and [await P.evaluate("() => _push.iscritte") for P in (C, D, E, I)] == [0] * 4, 'a metà visita nessuno viene iscritto e non compare niente')

        # 2. alla prossima apertura il telefono si iscrive da solo, senza tocchi e senza chiedere niente all'iPhone, e lo dice: «Va bene» oppure «Spegni»
        await riapre(D); atteso(await finche(D, "() => FM.campanello.acceso()", None, 6000) and await compare(D), f'iscritto da solo, e lo dice: {await foglio(D)}')
        f = await foglio(D, 47, 34); atteso(await D.evaluate(PERMESSO) == [0, 0, 1, 0] and f['t'] == 'attivo' and [t[:2] for t in f['tasti']] == [['Va bene', 'ok'], ['Spegni', 'spegni']] and 'Avvisi attivi' in f['titolo'] and all(x in f['testo'] for x in ('Il permesso l\'avevi già dato', 'chi scrive', 'non il messaggio', 'la frase scelta', 'numero rosso', 'app chiusa', 'Per spegnere gli avvisi', 'Impostazioni → «🔔 Avvisi e numero sull\'icona»')) and f['modale'] and f['sopra'], f'nessuna domanda dell\'iPhone; dice che cosa arriva e come si spegne: {await D.evaluate(PERMESSO)} {f}')
        for nome, m in list(TELEFONI.items()) + [('stretto', (320, 568, 20, 0))]:
            await schermo(D, *m); await D.wait_for_timeout(150); f = await foglio(D, m[2], m[3]); atteso(f['dentro'] and f['intero'] and f['pagina'] and all(h >= 44 and w >= 200 for _, _, w, h in f['tasti']), f'{nome}: sta nello schermo, intera, coi tasti da dito: {f}')
        await schermo(D, *TELEFONI['telefono b'])
        for tema in ('light', 'dark'):
            await D.emulate_media(color_scheme=tema); await D.wait_for_timeout(150); n, male = await leggibile(D, radici=('.fm-camp',)); atteso(n >= 4 and not male, f'{tema}: si legge ({n}): {male}')
        await D.emulate_media(color_scheme='light')
        await allinea(D, R); await suonate(); await manda(R, 'Buongiorno'); await R.wait_for_timeout(400); atteso(len((await suonate(D))[0]) == 1, 'suona già, anche prima di «Va bene»')
        await D.click('.fm-camp [data-camp=ok]'); atteso(await chiusa(D) and await D.evaluate("() => FM.campanello.acceso() && !localStorage['fm-d-noCampana']"), '«Va bene»: resta attivo'); await riapre(D); atteso(await niente(D, 900) and await D.evaluate(PERMESSO) == [0, 0, 0, 0], 'e non lo ridice più')
        atteso((await R.evaluate("() => Object.fromEntries(FM.campanello.chi())"))['d'] == 1, 'Regia lo vede attivo')

        # 3. Apple in quel momento non risponde: niente finestre e niente errori in faccia; si riprova alla visita dopo
        await E.evaluate("() => { localStorage._noApple = 1; }"); await riapre(E); atteso(await niente(E, 1200) and await E.evaluate("() => !FM.campanello.acceso() && _push.iscritte === 0"), 'Apple non risponde: non si dice niente')
        await E.evaluate("() => { delete localStorage._noApple; }"); await E.evaluate(TORNA); atteso(await finche(E, "() => FM.campanello.acceso()", None, 6000) and await compare(E) and (await foglio(E))['t'] == 'attivo', 'alla visita dopo si iscrive e lo dice')
        # chi esce dall'app con la finestra aperta forse non l'ha letta: al ritorno c'è di nuovo
        await E.evaluate(ESCE); atteso(await chiusa(E), 'uscendo dall\'app la finestra va via'); await assente(E); atteso(await compare(E) and (await foglio(E))['t'] == 'attivo', 'al ritorno lo ridice')
        # chi la chiude con un tocco fuori l'ha vista: non torna
        atteso(await fuori(E), 'un tocco fuori la chiude'); await riapre(E); atteso(await niente(E, 900) and await E.evaluate("() => FM.campanello.acceso()"), 'vista una volta, non torna; gli avvisi restano attivi')

        # 4. «Spegni»: l'iscrizione si toglie, non si chiede più, e il numero semplice resta com'era
        await riapre(C); atteso(await compare(C) and (await foglio(C))['t'] == 'attivo', 'anche qui iscritto da solo'); await allinea(C, R); await C.click('.fm-camp [data-camp=spegni]')
        atteso(await chiusa(C) and await finche(C, "() => !FM.campanello.acceso() && !localStorage._push", None, 4000) and await C.evaluate("() => FM.badgeOk() && JSON.parse(localStorage['fm-c-noCampana']) === 1") and (await C.evaluate(PERMESSO))[3] == 1, f'spento: niente più iscrizione, il numero semplice resta: {await C.evaluate(PERMESSO)}')
        await allinea(C, R); await suonate(); await manda(R, 'Chi viene?'); await R.wait_for_timeout(400); v = await suonate(C, D); atteso(not v[0] and len(v[1]) == 1, f'a chi ha spento non arriva niente, agli altri sì: {[len(x) for x in v]}')
        await riapre(C); atteso(await niente(C, 900) and await C.evaluate(PERMESSO) == [0, 0, 0, 0], 'e non viene più iscritto né avvisato da solo')

        # 5. l'app di Marco: la stessa finestra. Sul telefono, dove il permesso non c'è, chiede; si legge in chiaro e in scuro
        await schermo(R, 402, 874, 62, 34); await riapre(R); atteso(await compare(R), 'nell\'app di Marco la richiesta compare alla prossima apertura'); f = await foglio(R, 62, 34)
        atteso(f['t'] == 'chiedi' and f['dentro'] and f['intero'] and f['modale'] and f['sopra'] and f['pagina'] and [t[:2] for t in f['tasti']] == [['Attiva', 'si'], ['No, grazie', 'no']] and all(h >= 44 for _, _, w, h in f['tasti']), f'app di Marco: {f}')
        for tema in ('chiaro', 'scuro'):
            await R.evaluate("t => document.documentElement.setAttribute('data-tema', t)", tema); await R.wait_for_timeout(150); n, male = await leggibile(R, radici=('.fm-camp',)); atteso(n >= 4 and not male, f'app di Marco, {tema}: si legge ({n}): {male}')
        atteso(await tira(R) and (await foglio(R))['t'] == 'chiedi', 'app di Marco: tirare giù col dito sopra la finestra non aggiorna la pagina sotto')
        # col menu aperto aspetta
        MENU = "() => { const b = document.getElementById('fmMenuBtn'); (b.offsetParent ? b : document.getElementById('mvMenuBtn')).click(); }"
        atteso(await fuori(R), 'chiusa'); await domani(R, 'r'); await R.evaluate(MENU); await R.wait_for_timeout(300); atteso(await R.evaluate("() => !!document.querySelector('#fmMenu.aperto, #mvMenu.aperto')"), 'menu aperto'); await R.evaluate(TORNA); atteso(await niente(R, 1400), 'app di Marco, menu aperto: la finestra aspetta')
        await R.evaluate(MENU); atteso(await compare(R, 4000), 'chiuso il menu, compare')
        # anche qui la festa del giorno viene prima (e la prova della festa accesa da Regia): la richiesta aspetta
        atteso(await fuori(R) and await R.evaluate("() => FM_OCCUPATA()") is False, 'app di Marco libera'); await R.evaluate("() => { localStorage['fm-r-festa-prova'] = JSON.stringify({ on: true }); }"); atteso(await R.evaluate("() => FM_OCCUPATA()") is True, 'con la prova della festa accesa la richiesta aspetta'); await R.evaluate("() => { localStorage.removeItem('fm-r-festa-prova'); }")
        await domani(R, 'r'); await R.evaluate("() => { window._festa = [FM_FESTA.oggi, FM_FESTA.mostra]; FM_FESTA.oggi = () => ({ k: 'di-prova' }); FM_FESTA.mostra = () => {}; }"); await R.evaluate(TORNA); atteso(await niente(R, 1400), 'app di Marco, festa del giorno da vedere: la finestra aspetta')
        await R.evaluate("() => { [FM_FESTA.oggi, FM_FESTA.mostra] = window._festa; }"); atteso(await compare(R, 4000), 'vista la festa, compare')
        await R.click('.fm-camp [data-camp=si]'); atteso(await finche(R, "() => FM.campanello.acceso() && (document.querySelector('.fm-camp') || {}).dataset?.t === 'attivo'", None, 6000) and await R.evaluate(PERMESSO) == [1, 1, 1, 0], f'Marco attiva dalla finestra: {await R.evaluate(PERMESSO)}')
        f = await foglio(R, 62, 34); atteso([t[:2] for t in f['tasti']] == [['Va bene', 'ok']] and await compare(R), f'chi ha appena detto di sì non si vede proporre di spegnere: {f}'); await R.click('.fm-camp [data-camp=ok]'); atteso(await chiusa(R), 'chiusa')

        # 6. l'iPad di Marco, dove il permesso c'è già: si iscrive da solo; la finestra sta in mezzo, non a tutta larghezza. «Spegni» spegne solo l'iPad
        await schermo(I, 834, 1210, 24, 20); await riapre(I); atteso(await finche(I, "() => FM.campanello.acceso()", None, 6000) and await compare(I), 'l\'iPad si iscrive da solo e lo dice'); f = await foglio(I, 24, 20)
        atteso(f['t'] == 'attivo' and f['dentro'] and f['intero'] and f['larga'] <= 420 and await I.evaluate(PERMESSO) == [0, 0, 1, 0], f'iPad: {f} {await I.evaluate(PERMESSO)}'); await allinea(I, R)
        atteso((await R.evaluate("() => Object.fromEntries(FM.campanello.chi())"))['r'] == 2, 'Regia conta i due apparecchi di Marco'); await I.click('.fm-camp [data-camp=spegni]'); atteso(await chiusa(I) and await finche(I, "() => !FM.campanello.acceso()", None, 4000), 'spento sull\'iPad')
        await allinea(I, R); atteso((await R.evaluate("() => Object.fromEntries(FM.campanello.chi())"))['r'] == 1 and await R.evaluate("() => FM.campanello.acceso()"), 'il telefono di Marco resta attivo')

        # 7. un iPhone che per iscriversi vuole comunque un tocco: allora lo si chiede, e «Attiva» basta (l'iPhone non fa altre domande)
        await E.evaluate("() => FM.campanello.spegni()"); await E.evaluate("() => { localStorage.removeItem('fm-e-noCampana'); localStorage.removeItem('fm-e-campanaDaDire'); localStorage._serveTocco = 1; }"); await allinea(E); await riapre(E)
        atteso(await compare(E) and (await foglio(E))['t'] == 'chiedi' and await E.evaluate("() => !FM.campanello.acceso() && _push.iscritte === 0"), f'serve un tocco: l\'app lo chiede: {await foglio(E)}')
        await E.click('.fm-camp [data-camp=si]'); atteso(await finche(E, "() => FM.campanello.acceso() && (document.querySelector('.fm-camp') || {}).dataset?.t === 'attivo'", None, 6000) and (await E.evaluate(PERMESSO))[2] == 1, f'col tocco si iscrive: {await E.evaluate(PERMESSO)}')
        print('errori', eR, eI, eC, eD, eE); await b.close()
asyncio.run(main())
