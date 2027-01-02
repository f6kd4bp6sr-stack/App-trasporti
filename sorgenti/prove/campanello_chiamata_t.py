"""Campanello · la chiamata a tutti (decisa da Marco l'1/1/2027): nei Messaggi, con il campanello collegato, «🔔 Chiama tutti» fa scegliere una frase pronta e la manda a tutti.
È un messaggio della chat (l'unica), segnato come chiamata; sui telefoni l'avviso dice chi chiama e la frase, e resta in vista anche se intanto qualcuno risponde.
La frase è sempre una di quelle dell'app: quello che si scrive a mano non finisce mai sull'avviso. Gli avvisi qui sono quelli veri del browser."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
FRASI = "() => [...document.querySelectorAll('.prform [data-fch]')].map(b => b.innerText.trim())"
TASTO = "() => { const b = document.querySelector('.rapidi [data-a=formChiama]'); return !!b && b.offsetHeight >= 44; }"
MIE = "() => FM.messaggi().filter(m => m.da === FM.cfg().me).map(m => [m.x, m.ch || 0])"
async def metti_stato(T, s): await T.Q.evaluate("async ([k, s]) => (await caches.open('fm-campana')).put(k + 'campana-stato', new Response(JSON.stringify(s)))", [T.scope, s])
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(channel='chromium'); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c'); await allinea(R, B, C, R)
        for P in (R, B, C): await schermo(P, 402, 874, 62, 34)

        # 1. senza campanello il tasto non c'è (una chiamata che non suona a nessuno non è una chiamata); collegato, c'è per tutti quelli che hanno i Messaggi, uguale
        await chat(C); atteso(not await C.evaluate(TASTO), 'senza campanello niente «Chiama tutti»'); await altrove(C)
        await collega(b, R); await allinea(B, C); await attiva(B); await attiva(C); await allinea(R, B, C); T = await Telefono().prepara(B, 'family/b/')
        for P, chi in ((C, 'app personale'), (R, 'app di Marco')): await chat(P); atteso(await P.evaluate(TASTO), f'{chi}: il tasto «Chiama tutti» c\'è, alto almeno 44')
        await altrove(R)

        # 2. si sceglie una frase tra quelle pronte e si chiama: nella chat resta il messaggio, segnato come chiamata. Un doppio tocco chiama una volta sola e non manda altro
        await T.chiudi(); await suonate(); await C.click('.rapidi [data-a=formChiama]'); await C.wait_for_timeout(250); frasi = await C.evaluate(FRASI)
        atteso(len(frasi) >= 4 and len(set(frasi)) == len(frasi) and all(0 < len(x) <= 40 for x in frasi), f'le frasi pronte: {frasi}')
        atteso(await C.evaluate("() => [...document.querySelectorAll('.prform button')].every(b => b.offsetHeight >= 44) && !document.querySelector('.prform input, .prform textarea')"), 'tasti alti almeno 44 e niente da scrivere a mano')
        chi = await C.evaluate("() => (document.querySelector('.prform [role=status]') || {}).innerText || ''"); atteso('Bice' in chi and 'Marco' not in chi, f'dice chi la sente subito (chi ha gli avvisi attivi): {chi!r}')
        await C.click('.prform [data-fch="1"]'); await C.wait_for_timeout(150); atteso(await C.evaluate("() => document.querySelector('.prform [data-fch=\"1\"]').classList.contains('on')"), 'la frase scelta si vede')
        prima = await C.evaluate(MIE); await due_tocchi(C, '.prform [data-a=chiama]'); await C.wait_for_timeout(600); dopo = await C.evaluate(MIE)
        atteso(dopo == prima + [[frasi[1], 2]] and not await C.evaluate("() => !!document.querySelector('.prform')"), f'una chiamata sola, con la frase scelta, e il modulo si chiude: {dopo}')
        bolla = await C.evaluate("() => { const m = [...document.querySelectorAll('.thread .msg')].pop(); return m ? m.innerText : ''; }"); atteso('🔔' in bolla and frasi[1] in bolla, f'nella chat si vede che è una chiamata: {bolla!r}')
        await C.evaluate(TOCCA, frasi[1]); await C.wait_for_timeout(250); atteso(await C.evaluate("() => !!document.querySelector('.azz [data-a=elimina]') && !document.querySelector('.azz [data-a=modifica]')"), 'una chiamata si può eliminare ma non riscrivere')
        mid = await C.evaluate("() => FM.messaggi().filter(m => m.ch).pop().id"); atteso(await C.evaluate("mid => FM.modificaMsg(mid, 'Testo scritto a mano')", mid) is False and (await C.evaluate(MIE))[-1][0] == frasi[1], 'nemmeno da codice')
        await altrove(C)

        # 3. la busta: chi chiama, quando e quale frase (una di quelle dell'app). Il telefono di B, ad app chiusa: l'avviso della chiamata
        await C.evaluate("() => FM.sync()"); await C.wait_for_timeout(500); sb, = await suonate(T.Q); t = await C.evaluate("() => Math.floor(FM.messaggi().filter(m => m.ch).pop().t)")
        atteso(len(sb) == 1 and sb[0].get('c') == [t, 'Carlo', frasi[1]] and sb[0]['da'] == 'Carlo' and sb[0]['n'] == 1 and set(sb[0]) == {'f', 'm', 'n', 'da', 'c'}, f'nella busta la chiamata: {sb}')
        await T.consegna(*sb); atteso(await T.avvisi() == [['🔔 Carlo chiama tutti', frasi[1]]] and await T.numero() == 1, f'avviso della chiamata: {await T.avvisi()} {await T.numero()}')

        # 4. Marco risponde subito: la chiamata resta in vista, con il conto dei messaggi. Anche se la busta di chi risponde non sa ancora della chiamata
        await allinea(R); await manda(R, 'Arrivo'); await R.wait_for_timeout(500); sb2, = await suonate(T.Q); atteso(len(sb2) == 1 and sb2[0].get('c') == [t, 'Carlo', frasi[1]] and sb2[0]['da'] == 'Marco', f'chi risponde porta con sé la chiamata ancora da leggere: {sb2}')
        await T.consegna(*sb2); atteso(await T.avvisi() == [['🔔 Carlo chiama tutti', frasi[1] + ' · 2 messaggi da leggere']] and await T.numero() == 2, f'la chiamata resta in vista: {await T.avvisi()} {await T.numero()}')
        senza = {k: v for k, v in sb2[0].items() if k != 'c'}; senza['m'] = senza['m'] + [max(senza['m']) + 500]; senza['n'] = 3
        await T.consegna(senza); atteso(await T.avvisi() == [['🔔 Carlo chiama tutti', frasi[1] + ' · 3 messaggi da leggere']], f'il telefono se la ricorda: {await T.avvisi()}')

        # il telefono se la ricorda anche quando a dirglielo è stata l'app: aperta (ma non la chat), e poi chiusa
        await T.apri(); await allinea(B); await B.wait_for_timeout(300); s = await T.stato(); atteso(s.get('c') == [t, 'Carlo', frasi[1]], f'l\'app scrive la chiamata ancora da leggere: {s}'); await T.chiudi()
        poi = dict(senza); poi['m'] = senza['m'] + [max(senza['m']) + 500]; poi['n'] = 4; await T.consegna(poi); atteso(await T.avvisi() == [['🔔 Carlo chiama tutti', frasi[1] + ' · 4 messaggi da leggere']], f'dopo un\'apertura veloce: {await T.avvisi()}')

        # 5. una chiamata di più di un quarto d'ora fa non prende più il posto dei messaggi nuovi; una già letta non torna
        ora = await T.Q.evaluate("() => Date.now()"); vecchio = {'f': ora - 3600000, 'v': [], 'm': [], 'x': 0}
        await metti_stato(T, vecchio); await T.consegna({'f': ora - 3600000, 'm': [ora - 20 * 60000, ora - 1000], 'n': 2, 'da': 'Marco', 'c': [ora - 20 * 60000, 'Carlo', frasi[0]]}); atteso(await T.avvisi() == [['Marco ha scritto', '2 messaggi da leggere']], f'chiamata vecchia: {await T.avvisi()}')
        await metti_stato(T, vecchio); await T.consegna({'f': ora - 3600000, 'm': [ora - 5 * 60000, ora - 1000], 'n': 2, 'da': 'Marco', 'c': [ora - 5 * 60000, 'Carlo', frasi[0]]}); atteso(await T.avvisi() == [['🔔 Carlo chiama tutti', frasi[0] + ' · 2 messaggi da leggere']], f'chiamata di cinque minuti fa: {await T.avvisi()}')
        await metti_stato(T, vecchio); await T.consegna({'f': ora - 60000, 'm': [ora - 1000], 'n': 1, 'da': 'Marco', 'c': [ora - 5 * 60000, 'Carlo', frasi[0]]}); atteso(await T.avvisi() == [['Marco ha scritto', '1 messaggio da leggere']], f'chiamata già letta: {await T.avvisi()}')
        # due chiamate vicine: vale l'ultima, che la sappia la busta o il telefono
        una, due = [ora - 6 * 60000, 'Carlo', frasi[0]], [ora - 2 * 60000, 'Dario', frasi[1]]
        for sa, dice in ((una, due), (due, una)):
            await metti_stato(T, dict(vecchio, m=[sa[0]], c=sa)); await T.consegna({'f': ora - 3600000, 'm': [una[0], due[0]], 'n': 2, 'da': dice[1], 'c': dice}); atteso(await T.avvisi() == [['🔔 Dario chiama tutti', frasi[1] + ' · 2 messaggi da leggere']], f'due chiamate, il telefono sa {sa[1]}, la busta dice {dice[1]}: {await T.avvisi()}')

        # 6. una chiamata scritta male non ferma l'avviso e non mette niente di strano sullo schermo
        for c in ('x', [ora - 1000], [ora - 1000, 5, {}], [ora - 1000, '', frasi[0]], [ora - 1000, 'Carlo', ''], ['ieri', 'Carlo', frasi[0]], {'t': ora}, None):
            await metti_stato(T, vecchio); await T.consegna({'f': ora - 60000, 'm': [ora - 1000], 'n': 1, 'da': 'Marco', 'c': c}); atteso(await T.avvisi() == [['Marco ha scritto', '1 messaggio da leggere']], f'chiamata {c!r}: {await T.avvisi()}')
        await metti_stato(T, vecchio); await T.consegna({'f': ora - 60000, 'm': [ora - 1000], 'n': 1, 'da': 'Marco', 'c': [ora - 1000, 'C' * 80, 'x\n' * 200]}); a = await T.avvisi(); atteso(len(a) == 1 and len(a[0][0]) <= 50 and len(a[0][1]) <= 60 and '\n' not in a[0][1], f'nome e frase troppo lunghi si tagliano: {a}')

        # 7. letta la chiamata nell'app, avviso e numero se ne vanno; il messaggio dopo è un messaggio normale
        await T.dopo(); await T.apri(); await allinea(B); await chat(B); atteso(await finche(B, "() => FM.nonLetti() === 0"), 'letti'); await B.wait_for_timeout(400); atteso(await T.avvisi() == [], f'letta, via l\'avviso: {await T.avvisi()}')
        await altrove(B); await T.chiudi(); await suonate(); await manda(R, 'A dopo'); await R.wait_for_timeout(500); sb3, = await suonate(T.Q); atteso(len(sb3) == 1 and 'c' not in sb3[0], f'chiamata letta: non viaggia più: {sb3}')
        await T.consegna(*sb3); atteso(await T.avvisi() == [['Marco ha scritto', '1 messaggio da leggere']], f'un messaggio normale: {await T.avvisi()}')

        # 8. un messaggio con il segno di chiamata messo a mano e fuori dalle frasi dell'app non vale come chiamata, per nessuno
        await C.evaluate("() => { FM.mio().msgs.push({ id: 'finta1', t: Date.now(), a: 'tutti', x: 'Scritto a mano', ch: 99 }, { id: 'finta2', t: Date.now() + 1, a: 'tutti', x: 'Scritto a mano', ch: 'uno' }); FM.profilo({}); return FM.sync(); }"); await allinea(R)
        atteso(await R.evaluate("() => FM.messaggi().filter(m => /^finta/.test(m.id)).map(m => m.ch)") == [None, None], f'segno di chiamata non valido: tolto: {await R.evaluate("() => FM.messaggi().filter(m => /^finta/.test(m.id)).map(m => m.ch)")}')
        await suonate(); await manda(R, 'Ultimo'); await R.wait_for_timeout(500); sb4, = await suonate(T.Q); atteso(len(sb4) == 1 and 'c' not in sb4[0], f'e non finisce nell\'avviso: {sb4}')

        # 9. anche Marco chiama, dalla sua app; senza rete la chiamata aspetta come ogni messaggio
        await suonate(); await chat(R); await R.click('.rapidi [data-a=formChiama]'); await R.wait_for_timeout(250); await R.click('.prform [data-fch="0"]'); await R.click('.prform [data-a=chiama]'); await R.wait_for_timeout(300); await R.evaluate("() => FM.sync()"); await R.wait_for_timeout(500)
        sb5, sc5 = await suonate(T.Q, C); atteso(len(sb5) == 1 and len(sc5) == 1 and sb5[0]['c'][1:] == ['Marco', frasi[0]] and sc5[0]['c'][1:] == ['Marco', frasi[0]], f'Marco chiama: suona a tutti e due: {sb5} {sc5}')
        print('errori', eR, eB, eC); await b.close()
asyncio.run(main())
