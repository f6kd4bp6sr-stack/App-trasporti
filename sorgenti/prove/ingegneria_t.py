import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio
"""«Ingegneria PoliTo» (25/12/2026): solo informazioni. Spento finché Regia non lo accende; prossimo TOLC-I, date che si spengono, schede prese dal modulo semestre che resta spento."""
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
        fuori = []; E.on('request', lambda r: fuori.append(r.url) if 'localhost' not in r.url and r.url.startswith('http') else None); await E.add_init_script(OROLOGIO)
        async def apri(ora=None):
            if ora: await E.evaluate("o=>sessionStorage.setItem('prova-ora',o)", ora)
            await E.reload(); await E.wait_for_timeout(1700); await E.evaluate(VIA); await E.evaluate("apriAmpliamento('mio','ingegneria')"); await E.wait_for_timeout(1000); return await E.inner_text('#sfTesta')
        t = await apri(); atteso('53' in t and '17 feb 2027' in t and '11 feb' in t and 'Candidatura su Apply' in t, 'il 26 dicembre: 53 giorni al primo test: ' + t)
        atteso(not await E.evaluate("FM.moduliAttivi('c').includes('semestre')"), 'il modulo semestre resta spento')
        P = await E.evaluate("FM.moduli.ingegneria.prova.POSTI.map(x=>x[1])"); atteso(sum(P) == 4800 and len(P) == 22, f'i posti fanno il totale del bando: {sum(P)}')
        G = await E.evaluate("FM.moduli.ingegneria.prova.TOLC.map(x=>x.da.getDay())"); atteso(G == [3, 4, 2, 4, 5, 4, 5, 3, 2, 5, 2], f'i giorni della settimana sono quelli del bando: {G}')
        await E.evaluate("document.querySelectorAll('.sf-d').forEach(d=>d.open=true)"); tutto = await E.inner_text('#fmMod')
        for x in ('TIL, non c\'è più', 'solo in presenza', '−0,25', 'Da 70 su 100', 'Da 30 a 69', '35 euro', '161 euro', 'cinque corsi', '14:00 del 21 luglio', 'Sessione estiva', '27 lug – 2 ago', 'Alpha Test'): atteso(x in tutto, 'c\'è: ' + x)
        lk = await E.evaluate("[...document.querySelectorAll('#fmMod a')].map(a=>a.href)"); atteso(len(lk) > 12 and all(re.match(r'https://(www\.polito\.it|didattica\.polito\.it|www\.cisiaonline\.it|testcisia\.it)/', x) for x in lk), f'solo collegamenti ufficiali: {lk}')
        for tema in ('scuro', 'chiaro'): await E.evaluate("t=>{document.documentElement.dataset.tema=t}", tema); await E.wait_for_timeout(700); await E.screenshot(path=os.path.join(TMP, f'ingegneria-{tema}.png'), full_page=True)
        pr = await E.evaluate(CHK); atteso(not pr, f'impaginazione: {pr}')
        for z in ('tolc', 'punti', 'candidatura', 'date'): await E.evaluate("a=>FM.moduli.ingegneria.azione(a)", z)
        await E.evaluate("apri('casa')"); await E.wait_for_timeout(1200); atteso('TOLC-I tra 53 giorni' in await E.inner_text('#main'), 'in Oggi il prossimo test')
        # ---- il tempo passa ----
        t = await apri('[2027,1,17,8,0,0]'); atteso('Oggi' in t and 'In corso' in t and 'iscrizioni chiuse: 11 feb' in t and await E.evaluate("FM.moduli.ingegneria.prova.TOLC.every(x=>{const g=(x.da-x.chiude)/864e5;return g>5&&g<8})"), 'il giorno del primo test: ' + t)
        t = await apri('[2027,2,19,9,0,0]'); atteso('23 mar' in t and '17 mar' in t and await E.locator('#sfTolc li.via').count() == 2, 'dopo due test: ' + t)
        t = await apri('[2027,6,28,9,0,0]'); atteso('Test finiti' in t and 'ancora 1 giorno' in t, 'dopo l\'ultimo test: ' + t)
        t = await apri('[2027,9,20,9,0,0]'); atteso('è finito' in t, 'a fine calendario lo dice: ' + t)
        atteso(not [u for u in fuori if 'polito' in u or 'cisia' in u], 'non chiama nessun sito da sola')
        # ---- Marco lo può verificare ----
        await R.click('#fmMenuBtn'); await R.wait_for_timeout(400); await R.click('#fmMenuV [data-k=prova-ingegneria]'); await R.wait_for_timeout(1500); atteso(await R.locator('#sfTesta').count() == 1, 'anteprima nell\'app di Marco')
        pr = await R.evaluate(CHK); atteso(not pr, f'impaginazione in Muoviti: {pr}')
        print('errori', eR + eE); atteso(not (eR + eE), f'nessun errore {eR + eE}'); await b.close()
asyncio.run(main())
