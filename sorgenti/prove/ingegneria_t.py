import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio
"""«Ingegneria PoliTo» (25/12/2026): solo informazioni. Spento finché Regia non lo accende; prossimo TOLC-I, date che si spengono, schede prese dal modulo semestre che resta spento.
Pagina a riquadri con i disegni da toccare: percorso a tappe, date dei test, la prova nel tempo, conto dei punti con le soglie (bando, art. 3, 10 e 16),
posti a barre, conto delle tasse con l'ISEE (regolamento 2026/27: minimo e massimo dell'appendice). Niente viene salvato."""
VIA = "document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove());document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"
OROLOGIO = "{const D=Date,t0=D.now(),h=JSON.parse(sessionStorage.getItem('prova-ora')||'[2026,11,26,9,0,0]'),z=new D(...h).getTime();class X extends D{constructor(...a){a.length?super(...a):super(z+D.now()-t0)}static now(){return z+D.now()-t0}}window.Date=X}"
async def main():
    global ctx
    ctx = ctx3
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await ctx(b); await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate(VIA)
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        E, eE = await entra(b, R, 'c'); await E.set_viewport_size({'width': 393, 'height': 852}); await E.evaluate(VIA)
        atteso(not await E.evaluate("FM.moduliAttivi('c').includes('ingegneria')") and 'Ingegneria' not in await E.inner_text('body'), 'parte spento')
        await R.evaluate("FM.assegnaModuli('c',['ingegneria'])"); await R.evaluate("FM.sync()"); await R.wait_for_timeout(1000); await E.evaluate("FM.sync()"); await E.wait_for_timeout(1000)
        await E._c.route(re.compile(r'.*/muoviti/novita\.json.*'), lambda r: r.fulfill(json={'letto': '2026-12-26T06:30+01:00', 'voci': {'ingegneria': [{'d': '2026-12-24', 't': 'Prova di novità', 'u': 'https://www.polito.it/novita', 'f': 'Ente'}]}}))
        fuori = []; E.on('request', lambda r: fuori.append(r.url) if 'localhost' not in r.url and r.url.startswith('http') else None); await E.add_init_script(OROLOGIO)
        async def apri(ora=None):
            if ora: await E.evaluate("o=>sessionStorage.setItem('prova-ora',o)", ora)
            await E.reload(); await E.wait_for_timeout(1700); await E.evaluate(VIA); await E.evaluate("apriAmpliamento('mio','ingegneria')"); await E.wait_for_timeout(1000); return await E.inner_text('#sfTesta')
        t = await apri(); atteso('47' in t and '17 feb 2027' in t and "dell'11 feb" in t and 'Candidatura su Apply' in t and '53 giorni' in t, 'il 26 dicembre: 47 giorni per iscriversi al primo test: ' + t)
        atteso(not await E.evaluate("FM.moduliAttivi('c').includes('semestre')"), 'il modulo semestre resta spento')
        P = await E.evaluate("FM.moduli.ingegneria.prova.POSTI.map(x=>x[1])"); atteso(sum(P) == 4800 and len(P) == 22, f'i posti fanno il totale del bando: {sum(P)}')
        G = await E.evaluate("FM.moduli.ingegneria.prova.TOLC.map(x=>x.da.getDay())"); atteso(G == [3, 4, 2, 4, 5, 4, 5, 3, 2, 5, 2], f'i giorni della settimana sono quelli del bando: {G}')
        # ---- tutto quello che c'era c'è ancora (anche nei riquadri chiusi) ----
        tutto = await E.evaluate("document.querySelector('#fmMod').textContent")
        for x in ('TIL, non c\'è più', 'solo in presenza', '−0,25', 'Da 70 su 100', 'Da 30 a meno di 70', '14:00 del 14 maggio', '55 euro', '600–3.600 €', 'tra 53 giorni', '35 euro', '161 euro', 'cinque corsi', '14:00 del 21 luglio', 'Sessione estiva', '27 lug – 2 ago', 'Alpha Test',
                  '80 quesiti in 2 ore e 5 minuti', 'quarta superiore', 'Un solo TOLC-I al mese', 'codice 7679', 'Lista d\'attesa', '4.800 in tutto', 'Aerospaziale', 'ISPE', '4 dicembre', 'quattro appelli', 'Chi è in quinta', 'ogni mese da gennaio', '60, minimo sopra lo zero', 'l\'OFA', 'sette giorni lavorativi',
                  'da 60 a 70', 'chiude il test con il suo pulsante', '22,2 su 50', 'Progetto Orientamento Formativo', 'entro il 27 gennaio 2027', 'una penna', '10 minuti al massimo', 'laboratori informatici', 'prima della laurea', 'un\'altra università', 'solo con i ticket',
                  '140 tassa regionale, 16 bollo, 5 assicurazione', 'borsa di studio EDISU', '10% in meno', 'anche a chi è già immatricolato al 2027/28', 'PPS-I', 'MOOC', 'Salone dell\'Orientamento', 'colloquio di 30 minuti',
                  'Tecnologie per l\'industria manifatturiera', 'Tecniche per la digitalizzazione e la sostenibilità dell\'edilizia e del territorio'): atteso(x in tutto, 'c\'è: ' + x)
        lk = await E.evaluate("[...document.querySelectorAll('#fmMod a')].map(a=>a.href)"); atteso(len(lk) > 12 and all(re.match(r'https://(www\.polito\.it|didattica\.polito\.it|www\.cisiaonline\.it|testcisia\.it)/', x) for x in lk), f'solo collegamenti ufficiali: {lk}')
        a = await E.inner_text('#nv-ingegneria'); atteso('Novità' in a and 'Prova di novità' in a and 'Fonte: Ente' in a and '24 dicembre 2026' in a, 'le novità con data e fonte: ' + a)
        atteso(await E.evaluate("[...document.querySelectorAll('#fmMod .card')].every(x=>x.querySelector('a[href^=\"https\"]'))&&[...document.querySelectorAll('#fmMod [role=tabpanel]')].length===10&&[...document.querySelectorAll('#fmMod [role=tabpanel]')].every(x=>x.querySelector('.smf-fo a[href^=\"https\"]'))&&!!document.querySelector('#sfFare a[href^=\"https\"]')"), 'ogni scheda e ogni argomento hanno la fonte')
        # ---- argomenti e tappe ----
        VISTI = "()=>[...document.querySelectorAll('#fmMod [role=tabpanel]')].filter(x=>!x.hidden&&x.offsetHeight>0).map(x=>x.id)"
        SCELTI = "g=>[...document.querySelectorAll('#fmMod [data-g=\"'+g+'\"]')].filter(b=>b.getAttribute('aria-selected')==='true'||b.getAttribute('aria-pressed')==='true').map(b=>b.dataset.k)"
        METTI = "([c,v])=>{const i=document.querySelector('#fmMod input[data-c=\"'+c+'\"]');i.value=v;i.dispatchEvent(new Event('input',{bubbles:true}));return +i.value}"
        LEGGI = "k=>document.querySelector('#fmMod [data-o=\"'+k+'\"]').textContent.replace(/\\u00a0/g,' ')"
        QUI = "()=>[...document.querySelectorAll('#fmMod [data-f].qui')].map(x=>x.dataset.f).join()"
        atteso(await E.evaluate(VISTI) == ['smf-prova'] and await E.locator('#sfTemi [role=tab]').count() == 10, 'dieci argomenti, aperto «Il test»: ' + str(await E.evaluate(VISTI)))
        g = await E.inner_text('#smf-prova'); atteso('Matematica: 20 quesiti in 50 minuti' in g and 'Inglese: 30 quesiti' not in g, 'la prova nel tempo parte dalla matematica: ' + g[:200])
        await E.click('[data-g=parte][data-k=ing]'); g = await E.inner_text('#smf-prova'); atteso('Inglese: 30 quesiti in 15 minuti' in g and 'Non conta per la graduatoria' in g and 'Matematica: 20 quesiti' not in g, 'toccando una parte cambia la spiegazione: ' + g[:200])
        atteso(await E.locator('#sfTesta .smf-pe button').count() == 5 and await E.locator('#sfTesta ol[role=status]').is_visible() and await E.locator('#sfTolc').is_hidden(), 'cinque tappe e sotto le prossime scadenze')
        await E.click('[data-g=tappa][data-k=test]'); t = await E.inner_text('#sfTesta'); atteso(await E.locator('#sfTolc button').count() == 11 and await E.evaluate(SCELTI, 'tolc') == ['0'] and 'Mercoledì 17 febbraio' in t and "entro le 14:00 dell'11 feb" in t and 'mancano 47 giorni' in t and 'Ultimo TOLC-I valido' in t and 'Candidatura su Apply' not in t, 'la tappa dei test: undici date, scelta la prima aperta: ' + t[:400])
        await E.click('#sfTolc [data-k="10"]'); t = await E.inner_text('#sfTolc'); atteso('Martedì 20 luglio' in t and 'entro le 14:00 del 14 lug' in t and 'ultimo test valido' in t and '17 febbraio' not in t, 'toccando una data si vede la sua scadenza: ' + t)
        await E.click('[data-g=tappa][data-k=posti]'); t = await E.inner_text('#sfTesta'); atteso('Quarto scorrimento' in t and '27 lug – 2 ago' in t and await E.locator('#sfTolc').is_hidden(), 'la tappa dei posti: ' + t[:300])
        await E.click('[data-g=tappa][data-k=posti]'); atteso(await E.evaluate(SCELTI, 'tappa') == [] and await E.locator('#sfTesta ol[role=status]').is_visible(), 'un secondo tocco torna a «adesso»')
        # ---- il conto dei punti (bando, art. 3, 10 e 16) ----
        await E.click('#smf-t-punti'); atteso(await E.evaluate(LEGGI, 'tp') == '56' and await E.evaluate(QUI) in ('pb,cb', 'cb,pb') and 'In graduatoria' in await E.evaluate(LEGGI, 'te'), 'l\'esempio di partenza: 12 e 16 fanno 56 su 100')
        async def punti(m, al): await E.evaluate(METTI, ['tm', m]); await E.evaluate(METTI, ['ta', al]); return await E.evaluate(LEGGI, 'tp'), await E.evaluate(LEGGI, 'te'), (await E.evaluate(QUI)).replace(',cb', '').replace('cb,', '')
        for m, al, tot, dice, zona, ofa in ((20, 15, '70', 'Posto garantito', 'pa', False), (20, 14.75, '69,5', 'In graduatoria', 'pb', False), (5, 30, '70', 'Posto garantito', 'pa', True), (5.75, 9.25, '30', 'In graduatoria', 'pb', True), (6, 9, '30', 'In graduatoria', 'pb', False), (6, 8.75, '29,5', 'Non basta', 'pc', False), (0, 0, '0', 'Non basta', 'pc', False), (20, 30, '100', 'Posto garantito', 'pa', False)):
            r = await punti(m, al); atteso(r[0] == tot and dice in r[1] and r[2] == zona and ('OFA' in r[1]) == ofa, f'matematica {m} e il resto {al}: {tot} su 100, «{dice}», OFA {ofa}: {r}')
        await punti(12, 16)
        bn = await E.evaluate("(()=>{const b=document.querySelector('#smf-punti .smf-bn');return [b.querySelector('i').style.left,b.querySelector('i').style.width,b.querySelector('u').style.left,b.textContent]})()")
        atteso(bn == ['28.6%', '31.4%', '44.4%', 'Italia 2025'], f'sotto la barra il confronto con l\'Italia: da 14,3 a 30 su 50 e la media 22,2, raddoppiati: {bn}')
        INC = "()=>[...document.querySelectorAll('#smf-prepararsi .smf-o li')].map(l=>l.textContent)"
        r = await E.evaluate(INC); atteso(len(r) == 2 and '21 gen' in r[0] and 'tra 26 giorni' in r[0] and 'Poi: 28 gen, 11 feb.' in r[0] and '9–10 apr' in r[1] and 'tra 104 giorni' in r[1], f'gli incontri: il prossimo webinar con le date dopo, e il Salone: {r}')
        # ---- il conto delle tasse (regolamento 2026/27, tabella A e appendice) ----
        await E.click('#smf-t-costi'); T = await E.evaluate("[0,30000,30001,31000,40000,65000,100000,100001].map(FM.moduli.ingegneria.prova.tasse).map(x=>Math.round(x))")
        atteso(T == [0, 0, 600, 629, 904, 1846, 3600, 3600], f'la formula dà il minimo a 30.000 euro e il massimo a 100.000, come nell\'appendice: {T}')
        atteso(await E.evaluate(LEGGI, 'isee') == '40.000 €' and await E.evaluate(LEGGI, 'cc') == '904 €' and await E.evaluate(LEGGI, 'cq') == 'circa' and 'circa 1.065 €' in await E.evaluate(LEGGI, 'ce') and '452 €' in await E.evaluate(LEGGI, 'ce'), 'con 40.000 euro di ISEE: ' + await E.evaluate(LEGGI, 'ce'))
        for isee, zona, cc, dice in ((30000, 'ca', '0 €', 'solo la prima rata'), (20000, 'ca', '0 €', 'solo la prima rata'), (31000, 'cb', '629 €', 'In tutto circa 790 €'), (100000, 'cb', '3.600 €', 'In tutto circa 3.761 €'), (105000, 'cc', '3.600 €', 'In tutto 3.761 €: 161 € all\'iscrizione, poi 1.800 € a dicembre e 1.800 € ad aprile. Vale anche per chi non presenta l\'ISEE')):
            await E.evaluate(METTI, ['isee', isee]); r = await E.evaluate(LEGGI, 'cc'), await E.evaluate(LEGGI, 'ce'), (await E.evaluate(QUI)).replace('pb,', '').replace(',pb', ''); atteso(r[0] == cc and dice in r[1] and r[2] == zona, f'ISEE {isee}: {cc}, «{dice}»: {r}')
        atteso(await E.evaluate(LEGGI, 'isee') == 'oltre 100.000 €', 'oltre il massimo lo dice'); await E.evaluate(METTI, ['isee', 40000])
        # ---- gli altri riquadri con le scelte ----
        await E.click('#smf-t-iscriversi'); g = await E.inner_text('#smf-iscriversi'); atteso('35 euro' in g and 'Un solo TOLC-I al mese' not in g, 'iscriversi: prima come si prenota'); await E.click('[data-g=iscr][data-k=reg]'); g = await E.inner_text('#smf-iscriversi'); atteso('Un solo TOLC-I al mese' in g and '35 euro' not in g, 'poi le regole')
        await E.click('#smf-t-altri'); g = await E.inner_text('#smf-altri'); atteso(await E.locator('#smf-altri [data-g=cent]').count() == 5 and '65 quesiti' in g and '700 in entrambe' not in g, 'gli altri test: prima il CEnT-S con le sue cinque date'); await E.click('[data-g=altro][data-k=sat]'); g = await E.inner_text('#smf-altri'); atteso('700 in entrambe' in g and '65 quesiti' not in g, 'poi il SAT')
        await E.click('#smf-t-candidatura'); await E.click('[data-g=esito][data-k=pre]'); g = await E.inner_text('#smf-candidatura'); atteso('Prenotazione: il posto è garantito' in g and 'altrimenti si perde' not in g, 'i tre casi della graduatoria')
        await E.click('#smf-t-posti'); atteso(await E.locator('#smf-posti .smf-po li').count() == 22 and await E.evaluate("[...document.querySelectorAll('#smf-posti .smf-po li')].every(l=>{const n=+l.querySelector('b').textContent,w=parseFloat(l.querySelector('em').style.width);return Math.abs(w-n/6)<=.5})") and 'Meccanica' in await E.inner_text('#smf-posti'), 'i posti a barre: 22 corsi, la barra segue il numero')
        await E.click('#smf-t-esami'); g = await E.inner_text('#smf-esami'); atteso(await E.locator('#smf-esami .smf-an i').count() == 3 and 'Sessione invernale' in g and 'Sessione estiva' not in g, 'le sessioni: la prossima è già scelta'); await E.click('[data-g=sess][data-k="1"]'); atteso('Sessione estiva' in await E.inner_text('#smf-esami'), 'poi quella toccata')
        # ---- le scelte restano se la pagina viene riscritta, e non si salva niente ----
        await E.click('[data-g=tappa][data-k=domanda]'); await E.evaluate(METTI, ['tm', 18]); chiavi = await E.evaluate("Object.keys(localStorage).sort().join()")
        await E.evaluate("FM.moduli.ingegneria.pagina(document.querySelector('#fmMod'))"); await E.wait_for_timeout(700)
        atteso(await E.evaluate(VISTI) == ['smf-esami'] and await E.evaluate(SCELTI, 'tappa') == ['domanda'] and await E.evaluate(SCELTI, 'sess') == ['1'] and await E.evaluate(SCELTI, 'tolc') == ['10'] and await E.evaluate(LEGGI, 'tp') == '68' and await E.evaluate(LEGGI, 'cc') == '904 €', 'riscritta la pagina, scelte e cursori sono dov\'erano')
        atteso(await E.evaluate("Object.keys(localStorage).sort().join()") == chiavi and not await E.evaluate("Object.keys(localStorage).concat(Object.keys(sessionStorage)).some(k=>/smf|ingegneria/i.test(k))"), 'i conti da provare non salvano niente')
        await E.evaluate("document.querySelectorAll('#fmMod details').forEach(d=>d.open=true)")
        for tema in ('scuro', 'chiaro'): await E.evaluate("t=>{document.documentElement.dataset.tema=t}", tema); await E.wait_for_timeout(700); await E.screenshot(path=os.path.join(TMP, f'ingegneria-{tema}.png'), full_page=True)
        pr = await E.evaluate(CHK); atteso(not pr, f'impaginazione: {pr}')
        for z in ('tolc', 'punti', 'candidatura', 'date', 'novita'): await E.evaluate("a=>FM.moduli.ingegneria.azione(a)", z)
        atteso(await E.evaluate(VISTI) == ['smf-candidatura'] and await E.evaluate(SCELTI, 'tappa') == ['test'], 'i tasti della striscia aprono la tappa e l\'argomento giusti')
        await E.set_viewport_size({'width': 320, 'height': 640}); await E.wait_for_timeout(400)
        for k in ('iscriversi', 'punti', 'posti', 'costi', 'esami'): await E.click(f'#smf-t-{k}'); pr = await E.evaluate(CHK); atteso(not pr, f'schermo stretto, «{k}»: {pr}')
        await E.set_viewport_size({'width': 393, 'height': 852})
        await E.evaluate("apri('casa')"); await E.wait_for_timeout(1200); atteso('TOLC-I del 17 feb: 47 giorni per iscriversi' in await E.inner_text('#main'), 'in Oggi il prossimo test')
        # ---- il tempo passa ----
        TOLC = "()=>[...document.querySelectorAll('#sfTolc button')].map(b=>(b.querySelector('s')?'-':'')+b.textContent+(b.getAttribute('aria-pressed')==='true'?'*':'')).join(' ')"
        t = await apri('[2027,1,11,9,0,0]'); atteso('Oggi' in t and 'ultimo giorno' in t and '17 feb' in t, 'l\'ultimo giorno per iscriversi: ' + t)
        atteso('oggi è l\'ultimo giorno' in await E.evaluate("document.querySelector('#sfTolc').textContent"), 'lo dice anche la data del test')
        r = await E.evaluate(INC); atteso(len(r) == 2 and '11 feb' in r[0] and 'oggi' in r[0] and 'Poi' not in r[0], f'il giorno dell\'ultimo webinar: {r}')
        atteso(await E.evaluate("[...FM.moduli.ingegneria.prova.TOLC].every(x=>{const g=(x.da-x.chiude)/864e5;return g>5&&g<8})"), 'le chiusure delle iscrizioni sono la settimana prima')
        t = await apri('[2027,1,11,15,0,0]'); atteso('18 mar' in t and 'Iscrizioni già chiuse' in t and '29' in t, 'chiuso il primo, si conta per il secondo: ' + t)
        r = await E.evaluate(TOLC); x = await E.evaluate("document.querySelector('#sfTolc').textContent"); atteso(r.startswith('17 feb 18 mar* 23 mar') and "Iscrizioni chiuse l'11 feb" in x and 'test tra 6 giorni' in x, f'tra le date è scelta la prima ancora aperta, e quella chiusa lo dice: {r}')
        t = await apri('[2027,2,19,9,0,0]'); r = await E.evaluate(TOLC); atteso('8 apr' in t and 'Prossimo test: 23 mar' in t and 'Aperto: Candidatura' in t and r.startswith('-17 feb -18 mar 23 mar 8 apr* 9 apr'), 'dopo due test: ' + t + ' / ' + r)
        r = await E.evaluate(INC); atteso(len(r) == 1 and 'Salone' in r[0] and 'Webinar' not in r[0], f'finiti i webinar resta il Salone: {r}')
        await apri('[2027,3,9,10,0,0]'); r = await E.evaluate(INC); atteso(len(r) == 1 and 'Aperto: Salone' in r[0] and 'ancora 1 giorno' in r[0], f'il primo giorno del Salone: {r}')
        atteso(await E.evaluate("[...document.querySelectorAll('#sfTesta .smf-pe button')].map(b=>b.className).join()") == 'ora,ora,,,', 'le tappe in corso sono segnate')
        t = await apri('[2027,6,15,9,0,0]'); atteso('Iscrizioni ai test finite' in t and '16 lug' in t and await E.evaluate(VISTI) == ['smf-prova'], 'a metà luglio: ' + t)
        atteso(await E.evaluate(INC) == [] and 'Incontri per chi deve scegliere' not in await E.evaluate("document.querySelector('#smf-prepararsi').textContent") and await E.locator('#smf-prepararsi .smf-fo a').count() == 4, 'passati gli incontri, il titolo sparisce e le fonti restano')
        t = await apri('[2027,6,28,9,0,0]'); atteso('Test finiti' in t and 'Immatricolazione anticipata' in t and 'Aperto: Graduatoria' in t and await E.evaluate(VISTI) == ['smf-candidatura'] and await E.evaluate("[...document.querySelectorAll('#sfTesta .smf-pe button')].map(b=>b.className).join()") == 'fatto,fatto,ora,ora,', 'dopo l\'ultimo test, tutte le finestre aperte: ' + t)
        t = await apri('[2027,9,20,9,0,0]'); atteso('è finito' in t and await E.evaluate(VISTI) == [] and await E.evaluate("[...document.querySelectorAll('#sfTesta .smf-pe button')].every(b=>b.className==='fatto')"), 'a fine calendario lo dice: ' + t)
        atteso(not [u for u in fuori if 'polito' in u or 'cisia' in u], 'non chiama nessun sito da sola')
        # ---- Marco lo può verificare ----
        await R.click('#fmMenuBtn'); await R.wait_for_timeout(400); await R.click('#fmMenuV [data-k=prova-ingegneria]'); await R.wait_for_timeout(1500); atteso(await R.locator('#sfTesta').count() == 1, 'anteprima nell\'app di Marco')
        await R.click('#fmProva #smf-t-punti'); await R.evaluate("(()=>{const i=document.querySelector('#fmProva input[data-c=tm]');i.value=20;i.dispatchEvent(new Event('input',{bubbles:true}))})()"); atteso(await R.inner_text('#fmProva [data-o=tp]') == '72' and await R.locator('#fmProva #smf-punti').is_visible(), 'anche lì argomenti e conti rispondono')
        pr = await R.evaluate(CHK); atteso(not pr, f'impaginazione in Muoviti: {pr}')
        print('errori', eR + eE); atteso(not (eR + eE), f'nessun errore {eR + eE}'); await b.close()
asyncio.run(main())
