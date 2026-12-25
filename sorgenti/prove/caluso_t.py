import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio
"""Modulo «Caluso» (25/12/2026): treni (orario Trenitalia nel modulo) e bus GTT (muoviti/caluso.json). Spento per tutti finché Regia non lo accende;
giorni giusti (lavorativi, sabato, festivi), coincidenze, giorni senza orario, senza rete, file guasto. L'ora è fissata: martedì 12 gennaio 2027, 07:00."""
VIA = "document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove());document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"
GIORNI = {'2027-01-12': 1, '2027-01-16': 2, '2027-01-17': 3}
def bus():  # un file finto con date fisse: la prova non dipende dalla settimana in cui gira
    da = datetime.date(2027, 1, 10); segni = lambda f: ''.join('1' if f(da + datetime.timedelta(n)) else '0' for n in range(60))
    sc = segni(lambda g: g.weekday() < 5 and g.year == 2027); sab = segni(lambda g: g.weekday() == 5)
    return {'da': da.isoformat(), 'giorni': 60, 'fonte': 'GTT', 'corse': [
        ['4108', 'x', [['Ivrea, Movicentro', 450, 0], ['Caluso, piazza Mazzini', 479, 1], ['Caluso, via Montello', 480, 1], ['Chivasso, via Po', 505, 0]], sc],
        ['3321', 'x', [['Caluso, via Montello', 1025, 1], ['Montanaro, <img src=x onerror=window._x=1>', 1040, 0], ['Chivasso, Movicentro', 1054, 0]], sc],
        ['4108', 'x', [['Vische, piazza Amione', 429, 0], ['Caluso, via Montello', 449, 1], ['Castellamonte, Ex Stazione', 474, 0]], sab]]}
async def main():
    global ctx
    ctx = ctx3
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await ctx(b); await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate(VIA)
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        E, eE = await entra(b, R, 'c'); await E.set_viewport_size({'width': 393, 'height': 852}); await E.evaluate(VIA)
        atteso(not await E.evaluate("FM.moduliAttivi('c').includes('caluso')") and 'Caluso' not in await E.inner_text('body'), 'il modulo parte spento: nessuna traccia nell\'app')
        await R.evaluate("FM.assegnaModuli('c',['caluso'])"); await R.evaluate("FM.sync()"); await R.wait_for_timeout(1000); await E.evaluate("FM.sync()"); await E.wait_for_timeout(1000)
        cosa = {'v': 'ok'}
        await E._c.route(re.compile(r'.*/muoviti/novita\.json.*'), lambda r: r.fulfill(json={'letto': '2026-12-26T06:30+01:00', 'voci': {'caluso': [{'d': '2026-12-24', 't': 'Prova di novità', 'u': 'https://example.org/', 'f': 'Ente'}]}, 'mute': {'caluso': [{'f': 'Extra.To', 'u': 'https://www.extrato.it/', 'da': '2026-12-25'}, {'f': 'Altra', 'u': 'https://www.extrato.it/', 'da': ''}, {'f': 'Falsa', 'u': 'javascript:1', 'da': ''}]}}))
        async def dati(route):
            if cosa['v'] == 'ok': await route.fulfill(json=bus())
            elif cosa['v'] == 'guasto': await route.fulfill(json={'da': 'boh', 'corse': [1]})
            else: await route.abort()
        await E._c.route(re.compile(r'.*/muoviti/caluso\.json.*'), dati)
        await E.add_init_script("{const D=Date,t0=D.now(),z=new D(2027,0,12,7,0,30).getTime();class X extends D{constructor(...a){a.length?super(...a):super(z+D.now()-t0)}static now(){return z+D.now()-t0}}window.Date=X}")
        await E.reload(); await E.wait_for_timeout(1500); await E.evaluate(VIA)
        async def apri():
            await E.evaluate("apri('mio')"); await E.wait_for_timeout(900)
            if await E.locator('[data-sezmod=caluso]').count(): await E.click('[data-sezmod=caluso]'); await E.wait_for_timeout(900)
        await apri(); L = lambda: E.inner_text('#clLista')
        t = await L(); righe = await E.evaluate("[...document.querySelectorAll('.cl-v')].map(d=>d.dataset.o)")
        atteso(righe[:3] == ['07:09→08:11', '08:19→09:11', '09:19→10:11'], 'martedì alle 7: verso Torino i primi tre treni con la coincidenza: ' + str(righe)); atteso('tra 9 min' in t and '16 min\ncambio a Chivasso' in t, 'dice fra quanto e il cambio: ' + t[:160])
        await E.click('.cl-v >> nth=0 >> summary'); f = await E.inner_text('.cl-v[open] .cl-f'); atteso(all(x in f for x in ('Rodallo', 'cambio treno a Chivasso', '07:42', 'Torino Porta Susa', '07:54')), 'toccando la corsa: tutte le fermate e il cambio')
        pr = await E.evaluate(CHK); atteso(not pr, f'impaginazione: {pr}'); await E.evaluate("document.documentElement.dataset.tema='scuro'"); await E.screenshot(path=os.path.join(TMP, 'caluso-scuro.png'), full_page=True); await E.evaluate("document.documentElement.dataset.tema='chiaro'"); await E.screenshot(path=os.path.join(TMP, 'caluso.png'), full_page=True)
        # ---- il viaggio disegnato: orari, mezzi e cambio non si toccano, anche sul telefono più stretto e con i bus ----
        await E.click('.cl-v >> nth=0 >> summary')
        for n, w, d in (('torino', 393, 'torino'), ('torino-stretto', 320, 'torino'), ('chivasso', 393, 'chivasso'), ('bus-stretto', 320, 'bus')):
            await E.set_viewport_size({'width': w, 'height': 852}); await E.click(f'[data-dove={d}]'); await E.wait_for_timeout(250); pr = await E.evaluate(CHK)
            so = await E.evaluate("(()=>{const X=[...document.querySelectorAll('.cl-via .cl-n b,.cl-via svg')].map(e=>{const g=document.createRange();g.selectNodeContents(e);return e.tagName==='B'?g.getBoundingClientRect():e.getBoundingClientRect()}),c=document.querySelector('#clLista').getBoundingClientRect();return X.length>2&&X.every((r,i)=>r.left>=c.left&&r.right<=c.right&&(!i||r.left>=X[i-1].right-1))?[]:X.map(r=>[r.left,r.right].map(Math.round))})()")
            atteso(not pr and not so, f'il viaggio disegnato, {n}: {pr} {so}'); await E.screenshot(path=os.path.join(TMP, f'caluso-{n}.png'), full_page=True)
        await E.set_viewport_size({'width': 393, 'height': 852}); await E.click('[data-dove=torino]')
        # ---- giorni: scolastico, sabato, domenica ----
        N = "([s,v,d])=>FM.moduli.caluso.prova.corse(s,v,d).map(c=>c.num+'@'+c.p)"
        async def c(*a): return await E.evaluate(N, list(a))
        atteso(len(await c('2027-01-12', 'da', 'torino')) == 14 and len(await c('2027-01-16', 'da', 'torino')) == 9 and len(await c('2027-01-17', 'da', 'torino')) == 6, 'da Caluso a Torino: 14 treni nei feriali, 9 il sabato, 6 la domenica: ' + str([len(await c(g, 'da', 'torino')) for g in GIORNI]))
        atteso(len(await c('2027-01-12', 'a', 'ivrea')) == 15 and len(await c('2027-01-12', 'da', 'ivrea')) == 14, 'Ivrea nei due versi')
        atteso(await c('2027-01-06', 'da', 'torino') == await c('2027-01-17', 'da', 'torino') and await c('2027-03-29', 'da', 'torino') == await c('2027-01-17', 'da', 'torino'), 'Epifania e Pasquetta valgono come una domenica')
        atteso('94256@1095' in await c('2027-02-07', 'da', 'torino') and '94256@1095' not in await c('2027-02-14', 'da', 'torino') and '11362@1279' not in await c('2027-05-01', 'da', 'torino') and '11382@1279' in await c('2027-05-01', 'da', 'torino'), 'il treno del solo 7 febbraio e il sabato 1° maggio')
        atteso('11351@325' in await c('2027-01-12', 'a', 'chivasso') and not [x for x in await c('2027-01-12', 'a', 'torino') if x.startswith('11351')], 'il primo treno da Chivasso non ha coincidenza da Torino: non compare per Torino')
        a = await E.inner_text('#nv-caluso'); atteso('Novità' in a and 'Prova di novità' in a and 'Fonte: Ente' in a and '24 dicembre 2026' in a, 'le novità con data e fonte: ' + a); atteso('Extra.To: ultima lettura riuscita il 25 dicembre 2026' in a and 'Altra: non ancora letta' in a and 'Falsa' not in a, 'le fonti non lette si vedono: ' + a)
        f = await c('2027-01-17', 'a', 'torino'); atteso(len(f) == 5 and '11373@894' in f and '11380@1134' in f and '11373@905' in await c('2027-01-16', 'a', 'torino'), 'la domenica cinque ritorni da Torino, con le partenze dei festivi: ' + str(f))
        tt = [await c(g, 'a', 'chivasso') for g in GIORNI]; atteso(all(len([x for x in l if x.startswith('113' + n)]) == 1 for l in tt for n in ('73', '80')), 'i treni divisi in due righe non compaiono doppi')
        t = await E.inner_text('#clCorpo'); atteso(all(x in t for x in ('ancora 151 giorni', '5,40 €', '107 €', 'vale 4 ore', 'Treni garantiti')) and '265' not in t, 'scadenze, prezzi e regole: ' + t[-900:])
        atteso(len(await c('2027-06-12', 'da', 'torino')) == 9 and await c('2027-06-13', 'da', 'torino') == [], 'dopo il 12 giugno 2027 nessun treno inventato')
        atteso([x for x in await c('2027-01-12', 'da', 'bus')] == ['4108@479', '3321@1025'] and await c('2027-01-16', 'da', 'bus') == ['4108@449'] and await c('2027-01-17', 'da', 'bus') == [] and await c('2027-01-12', 'a', 'bus') == ['4108@450'], 'bus: scolastici, del sabato, nessuno la domenica, e nel verso giusto')
        # ---- l'uso: Chivasso con treni e bus insieme, tutti i bus, inverti, domani ----
        await E.click('[data-dove=chivasso]'); t = await L(); atteso('GTT 4108' in t and '🚆 1' in t and 'Caluso, piazza Mazzini → Chivasso, via Po' in t, 'Chivasso: treni e bus nello stesso elenco')
        await E.click('[data-dove=bus]'); await E.click('[data-a=tutte]') if await E.locator('[data-a=tutte]').count() else None; atteso('per Chivasso' in await L() and not await E.evaluate("window._x"), 'tutti i bus, con i paesi; il testo dei dati non diventa codice')
        await E.click('[data-verso=a]'); atteso('Bus per Caluso' in await L(), 'il verso si inverte'); await E.click('[data-dove=torino]'); t = await L(); atteso('07:25' in t and '08:43' in t, 'da Torino a Caluso: ' + t[:120])
        for _ in range(5): await E.click('[data-a=dopo]')
        await E.click('[data-dove=bus]'); t = await E.inner_text('#fmMod'); atteso('domenica 17 gennaio' in t.lower() and 'Nessun bus GTT' in t, 'la domenica lo dice')
        await E.evaluate("FM.moduli.caluso.azione('domani')"); atteso('domani, mercoledì 13 gennaio' in (await E.inner_text('#fmMod')).lower(), 'tasto «domani»')
        atteso(await E.locator('a[href="tel:800913291"]').count() == 1, 'il numero di Provibus si tocca')
        # ---- senza rete e file guasto: resta l'ultima copia; senza copia lo dice e i treni restano ----
        for v in ('giu', 'guasto'):
            cosa['v'] = v; await E.reload(); await E.wait_for_timeout(1500); await E.evaluate(VIA); await apri(); atteso(await c('2027-01-16', 'da', 'bus') == ['4108@449'], f'{v}: resta l\'ultima copia')
        await E.evaluate("localStorage.removeItem('fm-caluso-v1')"); await E.reload(); await E.wait_for_timeout(1500); await E.evaluate(VIA); await apri()
        atteso('07:09' in await L(), 'senza bus i treni ci sono'); await E.click('[data-dove=bus]'); atteso('Non riesco a leggere gli orari dei bus' in await L(), 'senza copia lo dice')
        # ---- il file vero è leggibile ----
        cosa['v'] = 'ok'; vero = json.load(open(os.path.join(RADICE_PROVE, 'muoviti', 'caluso.json'), encoding='utf-8')); atteso(vero['corse'] and all(len(x[3]) == vero['giorni'] and any(f[2] for f in x[2]) for x in vero['corse']), 'muoviti/caluso.json è a posto')
        await R.evaluate("const m=FM.mio();m.moduli.c=Object.assign({},m.moduli.c,{caluso:false});m.moduliT.c=Object.assign({},m.moduliT.c,{caluso:Date.now()})"); await R.evaluate("FM.sync()"); await R.wait_for_timeout(1200); await E.evaluate("FM.sync()"); await E.wait_for_timeout(1500); atteso(not await E.evaluate("FM.moduliAttivi('c').includes('caluso')"), 'Regia lo spegne')
        print('errori', eR + eE); atteso(not (eR + eE), 'nessun errore'); await b.close()
asyncio.run(main())
