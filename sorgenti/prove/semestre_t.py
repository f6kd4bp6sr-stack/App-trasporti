import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio
"""«Semestre filtro» (25/12/2026): solo informazioni. Spento finché Regia non lo accende; conto alla rovescia, date che si spengono, avvisi dal file dell'altra app, senza rete l'ultima copia."""
VIA = "document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove());document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"
OROLOGIO = "{const D=Date,t0=D.now(),h=JSON.parse(sessionStorage.getItem('prova-ora')||'[2026,11,26,9,0,0]'),z=new D(...h).getTime();class X extends D{constructor(...a){a.length?super(...a):super(z+D.now()-t0)}static now(){return z+D.now()-t0}}window.Date=X}"
AVVISI = {'updated': '2026-12-24T07:30+01:00', 'voci': [{'date': '2026-12-18', 'titolo': 'Convocazione <img src=x onerror=window._x=1>', 'dettaglio': 'Alle 8:45 <b>x</b>', 'stato': 'in corso', 'fonte': 'UPO', 'url': 'https://www.uniupo.it/x'},
    {'date': '2026-12-11', 'titolo': 'Avviso senza link', 'dettaglio': 'y', 'stato': 'in corso', 'fonte': 'UPO', 'url': 'javascript:alert(1)'}, {'date': '2026-12-09', 'titolo': 'Elenco per il 10 dicembre', 'dettaglio': 'w', 'stato': 'in corso', 'fonte': 'UPO', 'url': ''}, {'date': '2026-11-19', 'titolo': 'Vecchio', 'dettaglio': 'z', 'stato': 'superata', 'fonte': 'UPO', 'url': ''}]}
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
            if v['v'] == 'ok': await route.fulfill(json=AVVISI)
            elif v['v'] == 'guasto': await route.fulfill(json={'updated': 5, 'voci': [None]})
            else: await route.abort()
        await E._c.route(re.compile(r'.*/semestre/ufficiale\.json.*'), dati); await E.add_init_script(OROLOGIO)
        async def apri(ora=None):
            if ora: await E.evaluate("o=>sessionStorage.setItem('prova-ora',o)", ora)
            await E.reload(); await E.wait_for_timeout(1700); await E.evaluate(VIA); await E.evaluate("apriAmpliamento('mio','semestre')"); await E.wait_for_timeout(1000); return await E.inner_text('#sfTesta')
        t = await apri(); atteso('16' in t and 'lunedì 11 gennaio 2027' in t and 'Iscrizioni al secondo appello' in t and 'tra 3 giorni' in t, 'il 26 dicembre: 16 giorni e la prossima data: ' + t)
        atteso(chieste and chieste[0].endswith('/mie-app/semestre/ufficiale.json'), 'gli avvisi si leggono dall\'altra app: ' + str(chieste[:1]))
        a = await E.inner_text('#sfAvvisi'); atteso('Convocazione <img' in a and 'Vecchio' not in a and 'Elenco per il 10' not in a and 'Avviso senza link' in a and '24/12/2026' in a and not await E.evaluate("window._x") and await E.locator('#sfAvvisi a').count() == 1, 'gli avvisi: testo mai codice, link solo https, i superati no: ' + a)
        await E.evaluate("document.querySelectorAll('.sf-d').forEach(d=>d.open=true)"); tutto = await E.inner_text('#fmMod')
        for x in ('31 domande in 50 minuti', '18 su 30', '−0,1', '23:59 del 21 gennaio', '300 punti', 'entro i primi 5 minuti', 'via Passalacqua 15', '51%', 'tre volte', '16–20 feb'): atteso(x in tutto, 'c\'è: ' + x)
        for tema in ('scuro', 'chiaro'): await E.evaluate("t=>{document.documentElement.dataset.tema=t}", tema); await E.wait_for_timeout(700); await E.screenshot(path=os.path.join(TMP, f'semestre-{tema}.png'), full_page=True)
        pr = await E.evaluate(CHK); atteso(not pr, f'impaginazione: {pr}')
        for z in ('giorno', 'date', 'graduatoria', 'avvisi'): await E.evaluate("a=>FM.moduli.semestre.azione(a)", z)
        await E.evaluate("apri('casa')"); await E.wait_for_timeout(1200); atteso('test tra 16 giorni' in await E.inner_text('#main'), 'in Oggi il conto alla rovescia')
        # ---- il tempo passa ----
        t = await apri('[2027,0,10,20,0,0]'); atteso('1' in t and 'giorno a' in t.replace('\n', ' ') and await E.locator('#sfFare').count() == 0, 'la vigilia: ' + t)
        t = await apri('[2027,0,11,7,0,0]'); atteso('Oggi' in t and '8:45' in t, 'il giorno del test: ' + t)
        t = await apri('[2027,0,21,10,0,0]'); atteso('Dopo il secondo appello' in t and 'Accettare o rifiutare' in t and 'oggi' in t, 'il 21 gennaio: ' + t); atteso(await E.locator('#sfDate li.via').count() == 4, 'le date passate si spengono')
        t = await apri('[2027,0,25,10,0,0]'); atteso('Immatricolazione' in t and 'ancora 3 giorni' in t, 'finestra aperta: ' + t)
        t = await apri('[2027,3,1,10,0,0]'); atteso('è finito' in t, 'dopo marzo lo dice: ' + t)
        # ---- senza rete, file guasto, nessuna copia ----
        for q in ('giu', 'guasto'): v['v'] = q; await apri('[2026,11,26,9,0,0]'); a = await E.inner_text('#sfAvvisi'); atteso('Convocazione' in a and 'ultimi letti' in a, q + ': ultima copia: ' + a[:150])
        await E.evaluate("localStorage.setItem('fm-semestre-v1','{\"voci\":3}')"); await apri(); a = await E.inner_text('#sfAvvisi'); atteso('Non riesco' in a and await E.locator('#sf-prova').count() == 1, 'senza copia le regole restano')
        # ---- Marco lo può verificare ----
        await R.click('#fmMenuBtn'); await R.wait_for_timeout(400); await R.click('#fmMenuV [data-k=prova-semestre]'); await R.wait_for_timeout(1500); atteso(await R.locator('#sfTesta').count() == 1, 'anteprima nell\'app di Marco')
        pr = await R.evaluate(CHK); atteso(not pr, f'impaginazione in Muoviti: {pr}')
        print('errori', eR + eE); atteso(not (eR + eE), f'nessun errore {eR + eE}'); await b.close()
asyncio.run(main())
