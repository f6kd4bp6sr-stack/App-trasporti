import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
"""Stress dei moduli «Noi» (17/12/2026), le correzioni:
1. il testo che si sta scrivendo resta quando la pagina del modulo si ridisegna (una spunta);
2. doppio tocco sullo stesso ✕: si toglie una voce sola; due tocchi su tasti diversi contano tutti e due;
3. Lista: le voci di una lista messa da parte non spariscono con tante voci nuove (prima il tetto era 300);
4. i regali di Anna non restano sul telefono di Bice, che non fa parte dei Regali."""
VIA = "document.querySelectorAll('.benv,.fm-festa,.fm-busta,#pop').forEach(x=>x.hidden=true)"
async def tap2(p, sel, gap=120):
    bb = await p.locator(sel).first.bounding_box(); x, y = bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2
    await p.touchscreen.tap(x, y); await p.wait_for_timeout(gap); await p.touchscreen.tap(x, y); await p.wait_for_timeout(500)
voci = "[...document.querySelectorAll('#fmMod [data-v]')].map(c=>c.closest('.row').textContent.trim())"
async def main():
    global ctx
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await ctx(b)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(900); await R.evaluate(VIA)
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        for k, n in {'a': 'Anna', 'b': 'Bice'}.items(): await R.fill(f'[data-nome={k}]', n)
        await R.wait_for_timeout(800); await R.evaluate("FM.sync()"); await R.wait_for_timeout(1200)
        A, eA = await entra(b, R, 'a'); B, eB = await entra(b, R, 'b'); await A.evaluate(VIA)
        await A.evaluate("apriAmpliamento('noi','lista')"); await A.wait_for_timeout(900)
        for x in ('uno', 'due', 'tre', 'quattro'):
            await A.fill('#lsX', x); await A.evaluate("document.querySelector('[data-a=add]').click()"); await A.wait_for_timeout(250)
        atteso(await A.input_value('#lsX') == '', 'dopo «Aggiungi» il campo si svuota')
        # ---- 1. testo che resta ----
        await A.fill('#lsX', 'mozzarella'); await A.evaluate("document.querySelector('#fmMod [data-v]').click()"); await A.wait_for_timeout(400)
        atteso(await A.input_value('#lsX') == 'mozzarella', 'una spunta ridisegna la lista ma «mozzarella» resta nel campo: ' + await A.input_value('#lsX'))
        await A.fill('#lsX', ''); await A.evaluate("document.activeElement.blur()")
        # ---- 2. doppio tocco ----
        prima = await A.evaluate(voci); await tap2(A, '#fmMod [data-del]'); dopo = await A.evaluate(voci)
        atteso(len(dopo) == len(prima) - 1, f'doppio tocco su ✕: una voce sola in meno ({len(prima)} → {len(dopo)})')
        n0 = len(dopo); bb = await A.locator('#fmMod [data-del]').nth(0).bounding_box(); bb2 = await A.locator('#fmMod [data-del]').nth(1).bounding_box()
        atteso(bb and bb2 and abs(bb['y'] - bb2['y']) > 24, 'due ✕ in punti diversi')
        await A.touchscreen.tap(bb2['x'] + 5, bb2['y'] + 5); await A.wait_for_timeout(150)
        bb = await A.locator('#fmMod [data-del]').nth(0).bounding_box(); await A.touchscreen.tap(bb['x'] + 5, bb['y'] + bb['height'] - 5); await A.wait_for_timeout(500)
        atteso(len(await A.evaluate(voci)) == n0 - 2, 'due tocchi veloci su righe diverse: contano tutti e due')
        # ---- 3. lista messa da parte e tante voci nuove ----
        await A.evaluate("document.querySelector('[data-a=nuova]').click()"); await A.wait_for_timeout(200)
        await A.fill('#lsN', 'Natale'); await A.evaluate("document.querySelector('[data-a=crea]').click()"); await A.wait_for_timeout(300)
        for i in range(12): await A.fill('#lsX', f'dono{i}'); await A.evaluate("document.querySelector('[data-a=add]').click()"); await A.wait_for_timeout(60)
        await A.evaluate("document.querySelector('[data-a=parte]').click()"); await A.wait_for_timeout(300)
        await A.evaluate("""(()=>{ const m = Object.assign({}, FM.datiModulo('lista')); const l = (m.voci||[]).find(v=>/^uno|^due|^tre|^quattro/.test(v.x)) || {}; m.voci = (m.voci||[]).concat(Array.from({length:320},(_,i)=>({id:'z'+i,t:Date.now()+i,x:'cosa'+i,l:l.l}))); FM.salvaModulo('lista', m); })()""")
        await A.evaluate("document.querySelector('#fmMod [data-v]').click()"); await A.wait_for_timeout(500)  # un salvataggio della Lista
        natale = await A.evaluate("(FM.datiModulo('lista').voci||[]).filter(v=>/^dono/.test(v.x)).length")
        atteso(natale == 12, f'la lista «Natale» messa da parte tiene le sue 12 voci anche con 320 voci nuove ({natale})')
        # ---- 4. riservatezza ----
        await A.evaluate("FM.salvaModulo('regali', {voci:[{id:'q1',t:Date.now(),o:'Natale 2026',per:'Bice',x:'PATTINI-SEGRETI',da:'a',n:''}],st:{}})"); await A.evaluate("FM.sync()"); await A.wait_for_timeout(1500)
        await R.evaluate("FM.sync()"); await R.wait_for_timeout(1200); await B.evaluate("FM.sync()"); await B.wait_for_timeout(1500)
        atteso('PATTINI-SEGRETI' in json.dumps(await R.evaluate("FM.datiModuloTutti('regali')")), 'Regia vede il regalo di Anna')
        atteso('PATTINI-SEGRETI' not in await B.evaluate("JSON.stringify(localStorage)") and not await B.evaluate("Object.keys(FM.datiModuloTutti('regali')).length"), 'Bice non ha il regalo di Anna, né in memoria né salvato')
        for n, e in (('Regia', eR), ('Anna', eA), ('Bice', eB)): atteso(not e, f'{n}: nessun errore JS {e[:2]}')
        await b.close()
    print('FALLITI:', len(FALLITI))
asyncio.run(main())
