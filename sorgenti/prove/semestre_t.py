import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio
"""«Semestre filtro» (25/12/2026): solo informazioni. Spento finché Regia non lo accende; conto alla rovescia, date che si spengono, novità con data e fonte, senza rete l'ultima copia.
Pagina a riquadri con i disegni da toccare: percorso a tappe, argomenti uno alla volta, conto dei punti (D.M. 941/2026 art. 8), riga del modulo risposte (linee guida, figure 1-5),
fasce della graduatoria (art. 10). I conti si confrontano con gli esempi dei documenti ufficiali; niente viene salvato.
Dalle pagine UPO (25/12/2026): la piantina dei due ingressi, come arrivare, l'ISEE da chiedere entro il 31 dicembre (poi sparisce), la chiusura fino al 6 gennaio (poi sparisce),
la stima del contributo di Medicina con gli scaglioni del regolamento contribuzione (art. 4.1 e 4.2), le tasse UPO un argomento alla volta."""
VIA = "document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove());document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"
OROLOGIO = "{const D=Date,t0=D.now(),h=JSON.parse(sessionStorage.getItem('prova-ora')||'[2026,11,26,9,0,0]'),z=new D(...h).getTime();class X extends D{constructor(...a){a.length?super(...a):super(z+D.now()-t0)}static now(){return z+D.now()-t0}}window.Date=X}"
NOVITA = {'letto': '2026-12-26T06:30+01:00', 'voci': {'semestre': [{'d': '2026-12-20', 't': 'Convocazione <img src=x onerror=window._x=1>', 'x': 'Alle 8:45 <b>x</b>', 'u': 'https://www.uniupo.it/x', 'f': 'UPO', 's': 'avvisi'}, {'d': '2026-12-20', 't': 'Senza fonte', 'u': 'javascript:alert(1)', 'f': 'UPO'},
    *[{'d': f'2026-10-0{n}', 't': f'Notizia {n}', 'u': 'https://www.mur.gov.it/x', 'f': 'Ministero', 's': 'm'} for n in (4, 3, 2)]]}}
async def main():
    global ctx
    ctx = ctx3
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await ctx(b); await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate(VIA)
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        E, eE = await entra(b, R, 'c'); await E.set_viewport_size({'width': 393, 'height': 852}); await E.evaluate(VIA)
        atteso(not await E.evaluate("FM.moduliAttivi('c').includes('semestre')") and 'Semestre' not in await E.inner_text('body'), 'parte spento')
        await R.evaluate("FM.assegnaModuli('c',['semestre'])"); await R.evaluate("FM.sync()"); await R.wait_for_timeout(1000); await E.evaluate("FM.sync()"); await E.wait_for_timeout(1000)
        v = {'v': 'ok'}; chieste = []
        async def dati(route):
            chieste.append(route.request.url)
            if v['v'] == 'ok': await route.fulfill(json=NOVITA)
            elif v['v'] == 'guasto': await route.fulfill(json={'letto': 5, 'voci': [None]})
            else: await route.abort()
        await E._c.route(re.compile(r'.*/muoviti/novita\.json.*'), dati); await E.add_init_script(OROLOGIO)
        async def apri(ora=None):
            if ora: await E.evaluate("o=>sessionStorage.setItem('prova-ora',o)", ora)
            await E.reload(); await E.wait_for_timeout(1700); await E.evaluate(VIA); await E.evaluate("apriAmpliamento('mio','semestre')"); await E.wait_for_timeout(1000); return await E.inner_text('#sfTesta')
        t = await apri(); atteso('16' in t and 'lunedì 11 gennaio 2027' in t and 'Iscrizioni al secondo appello' in t and '3 giorni' in t, 'il 26 dicembre: 16 giorni e la prossima data: ' + t)
        f = await E.evaluate("document.querySelector('#sfFare').textContent"); atteso('ISEE 2026 per l\'università' in t and '5 giorni' in t and '5 cose' in f and 'Entro il 31 dicembre: ISEE 2026' in f and 'chiuso fino al 6 gennaio' in f and 'numero di matricola' in f, 'fino al 31 dicembre l\'ISEE è tra le scadenze e tra le cose da fare: ' + f[:120])
        atteso(chieste and chieste[0].endswith('/muoviti/novita.json'), 'le novità si leggono dal proprio sito: ' + str(chieste[:1]))
        a = await E.inner_text('#nv-semestre'); atteso('Convocazione <img' in a and 'Nuova · 20 dicembre 2026' in a and 'Fonte: UPO' in a and '26 dicembre 2026' in a and 'Senza fonte' not in a and 'Altre novità (1)' in a and not await E.evaluate("window._x") and await E.locator('#nv-semestre a[href^="https"]').count() == 4 == await E.locator('#nv-semestre a').count(), 'le novità: data, fonte https, testo mai codice, senza fonte niente: ' + a)
        # ---- tutto quello che c'era c'è ancora (anche nei riquadri chiusi) ----
        tutto = await E.evaluate("document.querySelector('#fmMod').textContent")
        for x in ('31 domande in 50 minuti', '18 su 30', '−0,1', '23:59 del 21 gennaio', '300 punti', 'entro i primi 5 minuti', 'via Passalacqua 15', '51%', 'tre volte', '16–20 feb', 'almeno una volta', 'esce dalla graduatoria', '250 euro', 'quattro etichette', 'una sola volta', 'tra 16 giorni',
                  'Campus Perrone', '12:20', '13:40', '14:30', '158 posti', '150 posti', 'Educazione professionale', 'semestrefiltro@uniupo.it', '66%', 'due prove di recupero', 'Controllare di risultare tra gli iscritti',
                  'Percorso 2, rosso', 'edificio C', '1,1 km, 13 minuti', 'linea 1', 'parcheggio a pagamento', 'tempo aggiuntivo', 'Vai ai risultati', 'immagini del proprio compito', 'non contarli nella media', 'per il recupero', 'entro il 12 marzo', 'gravi motivi documentati',
                  'non è ancora pubblicata', 'festa del patrono', '1° marzo all\'11 giugno', 'sovrannumero', 'pieno riconoscimento', '0321 375270', 'dalle 10 alle 12', '29 gennaio', 'borsa di studio EDISU', 'invalidità dal 66%', '140 ore di videolezioni', 'compiti del 10 dicembre', '972–2.622 €', 'ISPE'): atteso(x in tutto, 'c\'è: ' + x)
        atteso(await E.evaluate("[...document.querySelectorAll('#fmMod .card')].every(x=>x.querySelector('a[href^=\"https\"]'))&&[...document.querySelectorAll('#fmMod [role=tabpanel]')].length===8&&[...document.querySelectorAll('#fmMod [role=tabpanel]')].every(x=>x.querySelector('.smf-fo a[href^=\"https\"]'))"), 'ogni scheda e ogni argomento hanno la fonte')
        lk = await E.evaluate("[...document.querySelectorAll('#fmMod a')].map(a=>a.href)"); atteso(len(lk) > 20 and all(re.match(r'(https://(www\.uniupo\.it|scuolamed\.uniupo\.it|www\.mur\.gov\.it|www\.universitaly\.it|www\.semestreaperto-medodovet\.it|maps\.apple\.com)/|mailto:[a-z]+@(uniupo\.it|mur\.gov\.it)$|tel:\+390321375270$)', x) for x in lk), f'solo collegamenti ufficiali: {[x for x in lk if not re.match(r"https://(www\.uniupo\.it|scuolamed\.uniupo\.it|www\.mur\.gov\.it|www\.universitaly\.it|www\.semestreaperto-medodovet\.it|maps\.apple\.com)/|mailto:|tel:", x)]}')
        # ---- argomenti: uno alla volta, quello che serve adesso è già aperto ----
        VISTI = "()=>[...document.querySelectorAll('#fmMod [role=tabpanel]')].filter(x=>!x.hidden&&x.offsetHeight>0).map(x=>x.id)"
        SCELTI = "g=>[...document.querySelectorAll('#fmMod [data-g=\"'+g+'\"]')].filter(b=>b.getAttribute('aria-selected')==='true'||b.getAttribute('aria-pressed')==='true').map(b=>b.dataset.k)"
        atteso(await E.evaluate(VISTI) == ['smf-giorno'] and await E.evaluate(SCELTI, 'tema') == ['giorno'], 'prima del test è aperto «Il giorno»: ' + str(await E.evaluate(VISTI)))
        atteso(await E.locator('#sfTemi [role=tab]').count() == 8, 'otto argomenti')
        await E.click('#smf-t-prova'); atteso(await E.evaluate(VISTI) == ['smf-prova'], 'se ne vede uno alla volta')
        await E.click('#smf-t-prova'); atteso(await E.evaluate(VISTI) == [], 'un secondo tocco lo richiude')
        # la giornata disegnata
        await E.click('#smf-t-giorno'); g = await E.inner_text('#smf-giorno'); atteso('8:45' in g and 'Convocazione' in g and 'Documento' in g and 'Telefono' not in g, 'la giornata parte dall\'arrivo e da che cosa portare: ' + g[:200])
        await E.click('[data-g=ora][data-k=fis]'); await E.click('[data-g=porta][data-k=dep]'); g = await E.inner_text('#smf-giorno'); atteso('12:20 · Fisica' in g and 'Convocazione al' not in g and 'Telefono' in g and 'Calcolatrice' in g, 'toccando una parte della giornata cambia la spiegazione: ' + g[:300])
        # i due ingressi disegnati e come arrivare (piantina UPO del 10 dicembre, pagina «Dove siamo» della Scuola di Medicina)
        PIANTA = "()=>[...document.querySelectorAll('#smf-giorno svg.smf-pi')].filter(x=>x.getBoundingClientRect().height>0).map(x=>x.getAttribute('aria-label')+'|'+[...x.querySelectorAll('g.su')].map(g=>g.getAttribute('class')).join()+'|'+x.querySelectorAll('.e.qui').length)"
        p = await E.evaluate(PIANTA); atteso(len(p) == 1 and 'Percorso 1, nero: da via Perrone 18 all\'edificio A' in p[0] and '|r1 su|1' in p[0], f'la piantina parte dal percorso 1, con l\'edificio A in evidenza: {p}')
        await E.click('[data-g=via][data-k="2"]'); p = await E.evaluate(PIANTA); g = await E.inner_text('#smf-giorno'); atteso(len(p) == 1 and 'Percorso 2, rosso: da via Passalacqua 15 all\'edificio C' in p[0] and '|r2 su|1' in p[0] and 'si arriva all\'edificio C' in g and 'si arriva all\'edificio A' not in g, f'toccando il percorso 2 cambia il disegno: {p}')
        atteso('1,1 km, 13 minuti' in g and 'linea 1' not in g, 'come arrivare: prima a piedi'); await E.click('[data-g=arrivo][data-k=bus]'); g = await E.inner_text('#smf-giorno'); atteso('linea 1' in g and '1,1 km' not in g, 'poi in autobus')
        # ---- il conto dei punti (D.M. 941/2026, art. 8) ----
        METTI = "([c,v])=>{const i=document.querySelector('#fmMod input[data-c=\"'+c+'\"]');i.value=v;i.dispatchEvent(new Event('input',{bubbles:true}));return +i.value}"
        LEGGI = "k=>document.querySelector('#fmMod [data-o=\"'+k+'\"]').textContent.replace(/\\u00a0/g,' ')"
        await E.click('#smf-t-prova')
        async def conto(g, sb): await E.evaluate(METTI, ['pg', g]); await E.evaluate(METTI, ['ps', sb]); return await E.evaluate(LEGGI, 'pp'), await E.evaluate(LEGGI, 'pe'), await E.evaluate(LEGGI, 'pb')
        atteso(await E.evaluate(LEGGI, 'pp') == '23,5' and 'Superato' in await E.evaluate(LEGGI, 'pe'), 'l\'esempio di partenza: 24 giuste e 5 sbagliate fanno 23,5')
        for g, sb, punti, dice, bianche in ((24, 5, '23,5', 'Sul libretto: 24 (23,5 arrotondato)', '2'), (19, 5, '18,5', 'Sul libretto: 19 ', '7'), (20, 6, '19,4', 'Sul libretto: 19 ', '5'), (21, 5, '20,5', 'Sul libretto: 21 ', '5'), (18, 0, '18', 'Sul libretto: 18.', '13'), (19, 12, '17,8', 'Non basta', '0'), (18, 3, '17,7', 'Non basta', '10'), (31, 0, '31', '30 e lode', '0'), (0, 31, '−3,1', 'Non basta', '0'), (0, 0, '0', 'Non basta', '31')):
            r = await conto(g, sb); atteso(r[0] == punti and dice in r[1] and r[2] == bianche, f'{g} giuste e {sb} sbagliate: {punti} punti, «{dice}»: {r}')
        await E.evaluate(METTI, ['pg', 20]); await E.evaluate(METTI, ['ps', 5]); await E.evaluate(METTI, ['pg', 30]); sb = await E.evaluate("document.querySelector('#fmMod input[data-c=ps]').value")
        atteso(sb == '1' and await E.evaluate(LEGGI, 'pb') == '0', f'giuste più sbagliate non passano 31: con 30 giuste le sbagliate scendono a {sb}')
        await E.evaluate(METTI, ['pg', 24]); await E.evaluate(METTI, ['ps', 5])
        # ---- il modulo risposte da provare (linee guida, figure 1-5) ----
        await E.click('#smf-t-modulo'); RIGA = "()=>[...document.querySelectorAll('#fmMod .smf-mr [data-m]')].map(b=>b.dataset.m+(b.classList.contains('x')?'x':b.classList.contains('n')?'n':'')).join(' ')"
        async def tocca(k): await E.click(f'#fmMod .smf-mr [data-m={k}]'); return await E.evaluate(RIGA), await E.evaluate(LEGGI, 'mr')
        atteso('Tocca una casella' in await E.evaluate(LEGGI, 'mr'), 'la riga parte vuota')
        r = await tocca('A'); atteso(r[0] == 'o Ax B C D E' and 'vale A' in r[1], f'una croce: {r}')
        r = await tocca('C'); atteso(r[0] == 'o An B Cx D E' and 'A annerita, croce su C: vale C' in r[1], f'correzione: la prima si annerisce: {r}')
        r = await tocca('D'); atteso(r[0] == 'o An B Cx D E' and 'Una sola correzione' in r[1] and 'resta C' in r[1], f'una sola correzione: {r}')
        r = await tocca('o'); atteso(r[0] == 'ox An B Cx D E' and 'nessuna risposta' in r[1], f'il cerchietto annulla: {r}')
        r = await tocca('B'); atteso(r[0] == 'ox An B Cx D E' and 'non si cambia più' in r[1], f'dopo il cerchietto non si cambia: {r}')
        await E.click('#fmMod [data-m=via]'); atteso(await E.evaluate(RIGA) == 'o A B C D E' and 'Tocca una casella' in await E.evaluate(LEGGI, 'mr'), 'Ricomincia')
        await tocca('B'); r = await tocca('B'); atteso(r[0] == 'o A Bn C D E' and '⚠️' in r[1] and 'senza una nuova croce' in r[1] and 'decreto' in r[1], f'due tocchi veloci sulla stessa casella contano tutti e due, e la casella solo annerita è segnalata: {r}')
        r = await tocca('B'); atteso(r[0] == 'o A Bn C D E', f'sulla casella annerita non si rimette la croce: {r}')
        r = await tocca('E'); atteso(r[0] == 'o A Bn C D Ex' and 'vale E' in r[1], f'poi la croce nuova: {r}')
        atteso('ESEMPIO' in await E.inner_text('#smf-modulo') and 'CORRETTO' not in await E.inner_text('#smf-modulo'), 'completamento: prima la risposta'); await E.click('[data-g=compl][data-k=b]'); atteso('Vale CORRETTO' in await E.inner_text('#smf-modulo'), 'poi la correzione')
        # ---- la graduatoria (D.M. 941/2026, art. 10) ----
        await E.click('#smf-t-graduatoria'); QUI = "()=>[...document.querySelectorAll('#fmMod [data-f].qui')].map(x=>x.dataset.f).join()"
        async def voti(c, f, bi): await E.evaluate(METTI, ['vc', c]); await E.evaluate(METTI, ['vf', f]); await E.evaluate(METTI, ['vb', bi]); return await E.evaluate(LEGGI, 've'), await E.evaluate(QUI)
        r = await E.evaluate(LEGGI, 've'), await E.evaluate(QUI); atteso('300 + 66 = 366 punti' in r[0] and r[1] == '3', f'tre voti da 18 in su: 300 più la somma: {r}')
        for c, f, bi, dice, fascia in ((25, 22, 17.5, 'Due esami: 200 + 47 = 247 punti. Un esame da recuperare', '2'), (18, 17.5, 10, 'Un esame: 100 + 18 = 118 punti. Due esami da recuperare', '1'), (17.5, 17.5, 0, 'Nessun esame valido', ''), (31, 31, 31, 'Tre esami: 300 + 93 = 393 punti.', '3'), (18, 18, 18, '300 + 54 = 354', '3'), (31, 31, 0, '200 + 62 = 262', '2'), (18.5, 0, 0, '100 + 18,5 = 118,5', '1')):
            r = await voti(c, f, bi); atteso(dice in r[0] and r[1] == fascia, f'voti {c}, {f}, {bi}: «{dice}»: {r}')
        atteso(await E.evaluate(LEGGI, 'vc') == '18,5' and await E.evaluate("document.querySelector('#fmMod [data-m=rvf]').disabled&&!document.querySelector('#fmMod [data-m=rvc]').disabled"), 'un voto sotto 18 non si può rifiutare')
        await voti(25, 22, 19); await E.click('#fmMod [data-m=rvf]'); r = await E.evaluate(LEGGI, 've'), await E.evaluate(QUI), await E.evaluate(LEGGI, 'vf'); atteso('Due esami: 200 + 44 = 244 punti' in r[0] and r[1] == '2' and 'rifiutato' in r[2], f'un voto rifiutato esce dal conto e fa scendere di fascia: {r}')
        await E.click('#fmMod [data-m=rvf]'); atteso('366' in await E.evaluate(LEGGI, 've'), 'tolto il rifiuto torna come prima')
        await E.evaluate(METTI, ['vc', 31]); atteso(await E.evaluate(LEGGI, 'vc') == '30 e lode', 'il 31 si legge 30 e lode'); await E.evaluate(METTI, ['vc', 25])
        # ---- le sedi e i costi ----
        await E.click('#smf-t-novara'); atteso('Biotecnologie' in await E.inner_text('#smf-novara') and 'Educazione professionale' not in await E.inner_text('#smf-novara'), 'corsi affini: prima Novara')
        await E.click('[data-g=citta][data-k=al]'); atteso('Educazione professionale' in await E.inner_text('#smf-novara') and 'Biotecnologie' not in await E.inner_text('#smf-novara'), 'poi la città scelta')
        # la stima del contributo di Medicina all'UPO (regolamento contribuzione, art. 4.1 e 4.2): niente fino a 30.000 di ISEE, poi 342 più la quota a scaglioni, al massimo 2.622
        await E.click('#smf-t-costi'); ZONA = "()=>[...document.querySelectorAll('#fmMod [data-z].qui')].map(x=>x.dataset.z).join()"
        atteso('prova con l\'ISEE' in await E.inner_text('#smf-costi') and await E.evaluate(LEGGI, 'ui') == '40.000 €' and await E.evaluate(LEGGI, 'uc') == '1.204 €' and 'restano circa 954 €' in await E.evaluate(LEGGI, 'ue') and await E.evaluate(ZONA) == 'ub', 'la stima parte da 40.000 euro di ISEE: ' + await E.evaluate(LEGGI, 'ue'))
        for isee, zona, importo, dice in ((0, 'ua', '0 €', 'solo la prima rata'), (30000, 'ua', '0 €', 'ricalcola anche i 250 euro'), (31000, 'ub', '995 €', 'restano circa 745 €'), (35000, 'ub', '1.088 €', 'restano circa 838 €'), (45000, 'ub', '1.349 €', 'circa 1.099 €'), (60000, 'ub', '1.836 €', 'circa 1.586 €'), (65000, 'ub', '1.935 €', 'circa 1.685 €'),
                                         (85000, 'ub', '2.328 €', 'circa 2.078 €'), (100000, 'ub', '2.432 €', 'circa 2.182 €'), (120000, 'ub', '2.622 €', 'circa 2.372 €'), (125000, 'uc', '2.622 €', 'restano 2.372 €, più la prima rata di 156 €. Vale anche per chi non presenta l\'ISEE')):
            await E.evaluate(METTI, ['ui', isee]); r = await E.evaluate(LEGGI, 'uc'), await E.evaluate(LEGGI, 'ue'), await E.evaluate(ZONA); atteso(r[0] == importo and dice in r[1] and r[2] == zona, f'ISEE {isee}: {importo}, «{dice}», fascia {zona}: {r}')
        atteso(await E.evaluate(LEGGI, 'ui') == 'oltre 120.000 €' and await E.evaluate("[30000,30001,40000,40001,120000,120001].map(x=>Math.round(FM.moduli.semestre.prova.coa(x)*100)/100).join()") == '0,972.02,1204,1200.03,2622,2622', 'gli scaglioni del regolamento, con i salti a 30.000 e a 40.000')
        await E.evaluate(METTI, ['ui', 40000]); await E.click('[data-g=dopo][data-k=aff]'); atteso(not await E.locator('#smf-costi .smf-si').is_visible() and 'solo secondo semestre' in await E.inner_text('#smf-costi'), 'per un corso affine la stima di Medicina non si vede'); await E.click('[data-g=dopo][data-k=med]')
        c = await E.inner_text('#smf-costi'); atteso(await E.locator('#smf-costi .smf-si').is_visible() and 'entro il 31 dicembre 2026' in c and 'senza nominare il semestre: nel dubbio conviene farlo' in c and '29 gennaio' not in c, 'tasse UPO: prima l\'ISEE, detto che la regola è generale'); await E.click('[data-g=tassa][data-k=rate]'); c = await E.inner_text('#smf-costi'); atteso('29 gennaio' in c and 'entro il 31 dicembre 2026' not in c, 'poi le rate')
        # ---- il percorso a tappe ----
        atteso(await E.locator('#sfTesta .smf-pe button').count() == 5 and await E.locator('#sfTesta .smf-pe button.fatto, #sfTesta .smf-pe button.ora').count() == 0 and await E.locator('#sfTesta ol[role=status]').is_visible(), 'cinque tappe, tutte da venire, e sotto le prossime scadenze')
        await E.click('[data-g=tappa][data-k=posto]'); t = await E.inner_text('#sfTesta'); atteso('Graduatoria nazionale' in t and 'Nuove preferenze di sede' in t and 'Iscrizioni al secondo appello' not in t and await E.evaluate(SCELTI, 'tappa') == ['posto'], 'una tappa mostra le sue date: ' + t[:300])
        await E.click('[data-g=tappa][data-k=posto]'); t = await E.inner_text('#sfTesta'); atteso('Iscrizioni al secondo appello' in t and 'Nuove preferenze' not in t and await E.evaluate(SCELTI, 'tappa') == [], 'un secondo tocco torna a «adesso»')
        await E.click('[data-g=tappa][data-k=affini]'); atteso('sovrannumero' in await E.inner_text('#sfTesta'), 'accanto alle date dei corsi affini c\'è il sovrannumero')
        # ---- le scelte restano se la pagina viene riscritta, e non si salva niente ----
        await E.click('[data-g=tappa][data-k=voti]'); await E.click('#smf-t-graduatoria'); await E.evaluate(METTI, ['vb', 30]); chiavi = await E.evaluate("Object.keys(localStorage).sort().join()")
        await E.evaluate("FM.moduli.semestre.pagina(document.querySelector('#fmMod'))"); await E.wait_for_timeout(600)
        atteso(await E.evaluate(VISTI) == ['smf-graduatoria'] and await E.evaluate(SCELTI, 'tappa') == ['voti'] and await E.evaluate(LEGGI, 'vb') == '30' and await E.evaluate("document.querySelector('#fmMod input[data-c=vb]').value") == '30' and await E.evaluate(RIGA) == 'o A Bn C D Ex' and await E.evaluate(SCELTI, 'citta') == ['al'] and await E.evaluate(SCELTI, 'via') == ['2'] and await E.evaluate(SCELTI, 'tassa') == ['rate'] and await E.evaluate(LEGGI, 'uc') == '1.204 €', 'riscritta la pagina, scelte e cursori sono dov\'erano')
        atteso(await E.evaluate("Object.keys(localStorage).sort().join()") == chiavi and not await E.evaluate("Object.keys(localStorage).concat(Object.keys(sessionStorage)).some(k=>/smf|semestre/i.test(k))"), 'i conti da provare non salvano niente')
        await E.evaluate("document.querySelectorAll('#fmMod details').forEach(d=>d.open=true)")
        for tema in ('scuro', 'chiaro'): await E.evaluate("t=>{document.documentElement.dataset.tema=t}", tema); await E.wait_for_timeout(700); await E.screenshot(path=os.path.join(TMP, f'semestre-{tema}.png'), full_page=True)
        pr = await E.evaluate(CHK); atteso(not pr, f'impaginazione: {pr}')
        for z in ('giorno', 'date', 'graduatoria', 'avvisi'): await E.evaluate("a=>FM.moduli.semestre.azione(a)", z)
        atteso(await E.evaluate(VISTI) == ['smf-graduatoria'], 'i tasti della striscia aprono l\'argomento giusto'); await E.evaluate("FM.moduli.semestre.azione('giorno')"); atteso(await E.evaluate(VISTI) == ['smf-giorno'], 'anche «il test»')
        await E.set_viewport_size({'width': 320, 'height': 640}); await E.wait_for_timeout(400)
        for k in ('modulo', 'graduatoria', 'novara', 'giorno'): await E.evaluate("k=>FM.moduli.semestre.azione(k)", k) if k in ('giorno', 'graduatoria') else await E.click(f'#smf-t-{k}'); pr = await E.evaluate(CHK); atteso(not pr, f'schermo stretto, «{k}»: {pr}')
        await E.set_viewport_size({'width': 393, 'height': 852})
        await E.evaluate("apri('casa')"); await E.wait_for_timeout(1200); atteso('test tra 16 giorni' in await E.inner_text('#main'), 'in Oggi il conto alla rovescia')
        # ---- il tempo passa ----
        t = await apri('[2027,0,10,20,0,0]'); atteso('1' in t and 'giorno a' in t.replace('\n', ' ') and await E.locator('#sfFare').count() == 0, 'la vigilia: ' + t)
        t = await apri('[2027,0,2,9,0,0]'); atteso('Aperto: Iscrizioni al secondo appello' in t and '6 giorni' in t and await E.locator('#sfFare').count() == 1, 'la finestra aperta resta in vista: ' + t)
        f = await E.evaluate("document.querySelector('#sfFare').textContent"); tutto = await E.evaluate("document.querySelector('#fmMod').textContent")
        atteso('ISEE' not in t and 'ISEE' not in f and '4 cose' in f and 'chiuso fino al 6 gennaio' in f and 'andava chiesto entro il 31 dicembre 2026' in tutto and await E.evaluate(SCELTI, 'tassa') == ['rate'], 'passato il 31 dicembre l\'ISEE esce dalle cose da fare e le tasse partono dalle rate: ' + f[:160])
        await apri('[2027,0,8,9,0,0]'); f = await E.evaluate("document.querySelector('#sfFare').textContent"); tutto = await E.evaluate("document.querySelector('#fmMod').textContent")
        atteso('4 cose' in f and 'chiuso' not in f and 'Al telefono da lunedì a giovedì' in tutto and 'chiuso fino al 6 gennaio' not in tutto, 'riaperti gli uffici, la chiusura non si legge più: ' + f[:160])
        atteso(await E.evaluate("[...document.querySelectorAll('#sfTesta .smf-pe button')].map(b=>b.className).join()") == 'ora,,,,', 'la tappa in corso è segnata')
        t = await apri('[2027,0,11,7,0,0]'); atteso('Oggi' in t and '8:45' in t and await E.evaluate(VISTI) == ['smf-giorno'], 'il giorno del test: ' + t)
        t = await apri('[2027,0,21,10,0,0]'); atteso('Dopo il secondo appello' in t and 'Accettare o rifiutare' in t and 'oggi' in t, 'il 21 gennaio: ' + t)
        atteso(await E.locator('#sfTesta li.via').count() == 4 and await E.evaluate("[...document.querySelectorAll('#sfTesta .smf-pe button')].map(b=>b.className).join()") == 'fatto,fatto,ora,,' and await E.evaluate(VISTI) == ['smf-voti'], 'le date passate si spengono, le tappe fatte sono piene e si apre «I voti»')
        t = await apri('[2027,0,25,10,0,0]'); atteso('Immatricolazione' in t and '3 giorni' in t and 'Aperto' in t and await E.evaluate(VISTI) == ['smf-graduatoria'], 'finestra aperta: ' + t)
        t = await apri('[2027,3,1,10,0,0]'); atteso('è finito' in t and await E.evaluate(VISTI) == [] and await E.evaluate("[...document.querySelectorAll('#sfTesta .smf-pe button')].every(b=>b.className==='fatto')"), 'dopo marzo lo dice: ' + t)
        atteso('fermo' in await E.inner_text('#nv-semestre'), 'se il controllo è fermo da giorni lo dice')
        # ---- senza rete, file guasto, nessuna copia ----
        for q in ('giu', 'guasto'): v['v'] = q; await apri('[2026,11,26,9,0,0]'); a = await E.inner_text('#nv-semestre'); atteso('Convocazione' in a and 'ultime lette' in a, q + ': ultima copia: ' + a[:150])
        await E.evaluate("localStorage.setItem('fm-novita-v1','{\"voci\":3}')"); await apri(); a = await E.inner_text('#nv-semestre'); atteso('Non riesco' in a and await E.locator('#smf-prova').count() == 1, 'senza copia le regole restano')
        # ---- Marco lo può verificare ----
        await R.click('#fmMenuBtn'); await R.wait_for_timeout(400); await R.click('#fmMenuV [data-k=prova-semestre]'); await R.wait_for_timeout(1500); atteso(await R.locator('#sfTesta').count() == 1, 'anteprima nell\'app di Marco')
        await R.click('#fmProva #smf-t-prova'); await R.evaluate("(()=>{const i=document.querySelector('#fmProva input[data-c=pg]');i.value=19;i.dispatchEvent(new Event('input',{bubbles:true}))})()"); atteso(await R.inner_text('#fmProva [data-o=pp]') == '18,5' and await R.locator('#fmProva #smf-prova').is_visible(), 'anche lì argomenti e conti rispondono')
        pr = await R.evaluate(CHK); atteso(not pr, f'impaginazione in Muoviti: {pr}')
        print('errori', eR + eE); atteso(not (eR + eE), f'nessun errore {eR + eE}'); await b.close()
asyncio.run(main())
