import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio
"""«Semestre filtro» (25/12/2026): solo informazioni. Spento finché Regia non lo accende; conto alla rovescia, date che si spengono, novità con data e fonte, senza rete l'ultima copia."""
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
        atteso(chieste and chieste[0].endswith('/muoviti/novita.json'), 'le novità si leggono dal proprio sito: ' + str(chieste[:1]))
        a = await E.inner_text('#nv-semestre'); atteso('Convocazione <img' in a and 'Nuova · 20 dicembre 2026' in a and 'Fonte: UPO' in a and '26 dicembre 2026' in a and 'Senza fonte' not in a and 'Altre novità (1)' in a and not await E.evaluate("window._x") and await E.locator('#nv-semestre a[href^="https"]').count() == 4 == await E.locator('#nv-semestre a').count(), 'le novità: data, fonte https, testo mai codice, senza fonte niente: ' + a)
        await E.evaluate("document.querySelectorAll('.smf-d').forEach(d=>d.open=true)"); tutto = await E.inner_text('#fmMod')
        for x in ('31 domande in 50 minuti', '18 su 30', '−0,1', '23:59 del 21 gennaio', '300 punti', 'entro i primi 5 minuti', 'via Passalacqua 15', '51%', 'tre volte', '16–20 feb', 'almeno una volta', 'esce dalla graduatoria', '250 euro', 'quattro etichette', 'una sola volta', 'tra 16 giorni'): atteso(x in tutto, 'c\'è: ' + x)
        for tema in ('scuro', 'chiaro'): await E.evaluate("t=>{document.documentElement.dataset.tema=t}", tema); await E.wait_for_timeout(700); await E.screenshot(path=os.path.join(TMP, f'semestre-{tema}.png'), full_page=True)
        pr = await E.evaluate(CHK); atteso(not pr, f'impaginazione: {pr}')
        for z in ('giorno', 'date', 'graduatoria', 'avvisi'): await E.evaluate("a=>FM.moduli.semestre.azione(a)", z)
        await E.evaluate("apri('casa')"); await E.wait_for_timeout(1200); atteso('test tra 16 giorni' in await E.inner_text('#main'), 'in Oggi il conto alla rovescia')
        # ---- il tempo passa ----
        t = await apri('[2027,0,10,20,0,0]'); atteso('1' in t and 'giorno a' in t.replace('\n', ' ') and await E.locator('#sfFare').count() == 0, 'la vigilia: ' + t)
        t = await apri('[2027,0,2,9,0,0]'); atteso('Aperto: Iscrizioni al secondo appello' in t and '6 giorni' in t, 'la finestra aperta resta in vista: ' + t)
        atteso(await E.evaluate("[...document.querySelectorAll('.smf-c,#sfDate')].every(x=>x.querySelector('a[href^=\"https\"]'))"), 'ogni scheda ha la fonte')
        t = await apri('[2027,0,11,7,0,0]'); atteso('Oggi' in t and '8:45' in t, 'il giorno del test: ' + t)
        t = await apri('[2027,0,21,10,0,0]'); atteso('Dopo il secondo appello' in t and 'Accettare o rifiutare' in t and 'oggi' in t, 'il 21 gennaio: ' + t); atteso(await E.locator('#sfDate li.via').count() == 4, 'le date passate si spengono')
        t = await apri('[2027,0,25,10,0,0]'); atteso('Immatricolazione' in t and '3 giorni' in t and 'Aperto' in t, 'finestra aperta: ' + t)
        t = await apri('[2027,3,1,10,0,0]'); atteso('è finito' in t, 'dopo marzo lo dice: ' + t)
        atteso('fermo' in await E.inner_text('#nv-semestre'), 'se il controllo è fermo da giorni lo dice')
        # ---- senza rete, file guasto, nessuna copia ----
        for q in ('giu', 'guasto'): v['v'] = q; await apri('[2026,11,26,9,0,0]'); a = await E.inner_text('#nv-semestre'); atteso('Convocazione' in a and 'ultime lette' in a, q + ': ultima copia: ' + a[:150])
        await E.evaluate("localStorage.setItem('fm-novita-v1','{\"voci\":3}')"); await apri(); a = await E.inner_text('#nv-semestre'); atteso('Non riesco' in a and await E.locator('#smf-prova').count() == 1, 'senza copia le regole restano')
        # ---- Marco lo può verificare ----
        await R.click('#fmMenuBtn'); await R.wait_for_timeout(400); await R.click('#fmMenuV [data-k=prova-semestre]'); await R.wait_for_timeout(1500); atteso(await R.locator('#sfTesta').count() == 1, 'anteprima nell\'app di Marco')
        pr = await R.evaluate(CHK); atteso(not pr, f'impaginazione in Muoviti: {pr}')
        print('errori', eR + eE); atteso(not (eR + eE), f'nessun errore {eR + eE}'); await b.close()
asyncio.run(main())
