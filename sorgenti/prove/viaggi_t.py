import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio
"""«I miei viaggi» (25/12/2026): andata e ritorno scelti dalla persona, sopra la pagina di Caluso, con «Percorso» per dentro Torino.
Spento per tutti finché Regia non lo accende. L'ora è fissata: martedì 12 gennaio 2027, 07:00 (o quella scritta in ORA)."""
VIA = "document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove());document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"
OROLOGIO = "{const D=Date,t0=D.now(),h=JSON.parse(sessionStorage.getItem('prova-ora')||'[2027,0,12,7,0,30]'),z=new D(...h).getTime();class X extends D{constructor(...a){a.length?super(...a):super(z+D.now()-t0)}static now(){return z+D.now()-t0}}window.Date=X}"
async def main():
    global ctx
    ctx = ctx3
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await ctx(b); await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate(VIA)
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        # una persona con «Percorso» e Calcio e Carte accesi (d non ha Carte: si aggiunge) e una senza «Percorso»
        apps = {}
        for k in ('d', 'c'):
            E, eE = await entra(b, R, k); await E.set_viewport_size({'width': 393, 'height': 852}); await E.evaluate(VIA)
            atteso(not await E.evaluate("FM.moduliAttivi('%s').includes('viaggi')" % k) and 'viaggi' not in (await E.inner_text('body')).lower(), k + ': parte spento'); apps[k] = (E, eE)
        await R.evaluate("FM.assegnaModuli('d',['viaggi','calcio','carte']);FM.assegnaModuli('c',['viaggi'])"); await R.evaluate("FM.sync()"); await R.wait_for_timeout(1000)
        for E, _ in apps.values(): await E.evaluate("FM.sync()"); await E.wait_for_timeout(1000); await E.add_init_script(OROLOGIO); await E.reload(); await E.wait_for_timeout(2000); await E.evaluate(VIA)
        E, eE = apps['d']
        nav = await E.inner_text('#nav'); atteso('Viaggi' in nav and 'Calcio' not in nav and 'Carte' not in nav, 'il quinto tasto in basso è Viaggi: ' + nav.replace('\n', ' '))
        await E.evaluate("apri('casa')"); await E.wait_for_timeout(1200); t = await E.inner_text('#main'); atteso('I miei viaggi' in t and 'andata 07:09 → 08:40' in t and 'Calcio' in t and 'Carte' in t, 'in Oggi il prossimo viaggio, e Calcio e Carte restano: ' + t[:300])
        await E.click('#nav [data-m="mio:viaggi"]'); await E.wait_for_timeout(1500); c = lambda: E.inner_text('#vgCarta')
        t = await c(); atteso(all(x in t for x in ('Da Caluso a Torino', '07:09', '08:40', 'tra 9 min', 'cambio a Chivasso (48 min)', 'Poi 08:19 e 09:19')), 'il prossimo viaggio: ' + t)
        atteso(await E.locator('#clLista').count() == 1 and await E.locator('#clChiama').count() == 1 and await E.locator('#clPrima').count() == 1, 'sotto: Caluso, Provibus e «Prima di partire»')
        for tema in ('scuro', 'chiaro'):
            await E.evaluate("t=>{document.documentElement.dataset.tema=t}", tema); await E.wait_for_timeout(700); await E.screenshot(path=os.path.join(TMP, f'viaggi-{tema}.png'), full_page=True)
        pr = await E.evaluate(CHK); atteso(not pr, f'impaginazione: {pr}')
        # ---- ritorno, e il tragitto cambiato: resta anche riaprendo; non va nei dati di famiglia ----
        await E.click('[data-v=ritorno]'); t = await c(); atteso('Da Torino a Caluso' in t and '07:25' in t and '08:43' in t and 'Da Torino a Caluso' in await E.inner_text('#clLista'), 'il ritorno, e la lista sotto lo segue: ' + t)
        await E.click('[data-camb]'); await E.fill('#vgOre', '17:00'); await E.dispatch_event('#vgOre', 'change'); await E.wait_for_timeout(300); t = await c(); atteso('dalle 17:00' in t and '17:35' in t, 'non prima delle 17: ' + t)
        await E.select_option('#vgTrag', label='Da Chivasso a Caluso'); await E.wait_for_timeout(300); t = await c(); atteso('Da Chivasso a Caluso' in t and '17:23' in t, 'tragitto cambiato: ' + t); atteso(await E.locator('#vgTorino').count() == 0, 'senza Torino niente «Dentro Torino»')
        pr = await E.evaluate(CHK); atteso(not pr, f'impaginazione mentre si sceglie: {pr}')
        await E.reload(); await E.wait_for_timeout(1800); await E.evaluate(VIA); await E.evaluate("apriAmpliamento('mio','viaggi')"); await E.wait_for_timeout(1200); t = await c(); atteso('Da Chivasso a Caluso' in t and 'dalle 17:00' in t, 'le scelte restano: ' + t)
        await E.evaluate("FM.sync()"); await E.wait_for_timeout(900); atteso(not await R.evaluate("FM.sync().then(()=>/viaggi-v1|vgTrag|\"dove\"/.test(JSON.stringify(FM.tutti())))"), 'i tragitti non arrivano a Regia')
        # ---- dentro Torino: «Percorso» con la stazione e l'ora già messe; la meta scelta resta e al ritorno si scambia ----
        await E.click('[data-v=andata]'); await E.wait_for_timeout(300); await E.click('#vgTorino [data-to="Porta Susa"]'); await E.wait_for_timeout(2500)
        S = "(()=>{const s=PERCORSO.prova.S;return [s.da&&s.da.k,s.a&&s.a.k,s.quando,s.campo]})()"
        atteso(await E.evaluate("pagina") == 'trasporti' and await E.evaluate(S) == ['PORTA SUSA', None, '08:30', 'a'], 'Percorso da Porta Susa alle 08:30, manca solo la meta: ' + str(await E.evaluate(S)))
        vis = await E.evaluate("(()=>{const r=document.querySelector('#pcScelta').getBoundingClientRect();return r.left>=0&&r.right<=innerWidth+1})()"); atteso(vis, 'si vede proprio la pagina Percorso')
        await E.fill('#pcCerca', 'bengasi'); await E.wait_for_timeout(400); await E.click('#pcRis [data-pc=luogo] >> nth=0'); await E.wait_for_timeout(2500); meta = (await E.evaluate(S))[1]; atteso(meta and await E.evaluate("PERCORSO.prova.S.ris&&PERCORSO.prova.S.ris.length>0"), 'il percorso si calcola')
        await E.evaluate("apriAmpliamento('mio','viaggi')"); await E.wait_for_timeout(900); await E.click('[data-v=ritorno]'); await E.click('[data-camb]'); await E.select_option('#vgTrag', label='Da Torino a Caluso'); await E.wait_for_timeout(300)
        await E.click('#vgTorino [data-to="Porta Nuova"]'); await E.wait_for_timeout(2500); atteso(await E.evaluate(S) == [meta, 'PORTA NUOVA', '', ''], 'al ritorno si scambia: ' + str(await E.evaluate(S)))
        # ---- a fine giornata il viaggio di domani; dopo il 12 giugno 2027 nessuna corsa inventata ----
        await E.evaluate("localStorage.removeItem('fm-viaggi-v1');sessionStorage.setItem('prova-ora','[2027,0,12,23,30,0]')"); await E.reload(); await E.wait_for_timeout(1800); await E.evaluate(VIA); await E.evaluate("apriAmpliamento('mio','viaggi')"); await E.wait_for_timeout(1200); t = await c(); atteso('domani' in t and '07:09' in t or 'domani' in t and '06:31' in t, 'la sera si vede il primo di domani: ' + t)
        await E.evaluate("localStorage.setItem('fm-viaggi-v1','{\"andata\":{\"verso\":\"<b>\",\"dove\":9},\"scelto\":7}');sessionStorage.setItem('prova-ora','[2027,6,20,8,0,0]')"); await E.reload(); await E.wait_for_timeout(1800); await E.evaluate(VIA); await E.evaluate("apriAmpliamento('mio','viaggi')"); await E.wait_for_timeout(1200); t = await c(); atteso('non trovo corse' in t and 'vale fino al 12 giugno 2027' in await E.inner_text('#main') and 'Da Caluso a Torino' in t, 'orario scaduto e memoria rovinata: ' + t)
        await E.evaluate("sessionStorage.removeItem('prova-ora')")
        # ---- chi non ha «Percorso»: tutto il resto c'è, senza tasti morti ----
        C, eC = apps['c']; await C.evaluate("apriAmpliamento('mio','viaggi')"); await C.wait_for_timeout(1200); atteso('07:09' in await C.inner_text('#vgCarta') and await C.locator('#vgTorino').count() == 0, 'senza «Percorso» niente «Dentro Torino»')
        for a in ('inverti', 'su', 'torino', 'domani', 'chiama'): await C.evaluate("a=>FM.moduli.viaggi.azione(a)", a)
        # ---- nell'app di Marco si può verificare ----
        await R.evaluate(VIA); await R.click('#fmMenuBtn'); await R.wait_for_timeout(400); await R.click('#fmMenuV [data-k=prova-viaggi]'); await R.wait_for_timeout(1500); atteso(await R.locator('#vgCarta').count() == 1 and await R.locator('#clLista').count() == 1, 'l\'anteprima nell\'app di Marco')
        await R.evaluate("const m=FM.mio();m.moduli.d=Object.assign({},m.moduli.d,{viaggi:false});m.moduliT.d=Object.assign({},m.moduliT.d,{viaggi:Date.now()})"); await R.evaluate("FM.sync()"); await R.wait_for_timeout(1200)
        await E.reload(); await E.wait_for_timeout(1800); await E.evaluate("FM.sync()"); await E.wait_for_timeout(1500); nav = await E.inner_text('#nav'); atteso('Viaggi' not in nav and 'Calcio' in nav, 'Regia lo spegne e torna Calcio: ' + nav.replace('\n', ' '))
        err = eR + eE + eC; print('errori', err); atteso(not err, f'nessun errore: {err}'); await b.close()
asyncio.run(main())
