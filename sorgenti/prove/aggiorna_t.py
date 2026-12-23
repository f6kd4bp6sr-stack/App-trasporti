import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
CON_MESSAGGI = True # la prova usa la chat: Regia dà il modulo «Messaggi»
"""Tendine e trascina-per-aggiornare: «Prima di cominciare» delle Carte mostra le 5 buone abitudini e resta aperta (o chiusa)
quando la pagina si ridisegna, anche dopo la chat; un tocco fuori dai tasti non cambia il numero dei giocatori; il tavolo si apre senza errori;
trascinando in basso (ingresso e parte Family della Regia) si controllano insieme versione, dati e modulo: «Aggiornato ✓», e con una versione nuova la pagina si ricarica."""
VIA = "document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove())"
ST = "(()=>{const d=document.querySelector('details.cr-prima');return d?[d.open,d.querySelectorAll('p').length]:'manca'})()"
async def trascina(p):
    cdp = await p.context.new_cdp_session(p)
    await cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': 200, 'y': 300}]})
    for y in range(300, 460, 10): await cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': 200, 'y': y}]})
    await cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await ctx3(b)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        E, eE = await entra(b, R, 'c'); await E.set_viewport_size({'width': 393, 'height': 852})
        # prima la chat (lascia i suoi segni sul contenitore della pagina), poi le Carte
        await E.evaluate(VIA); await E.evaluate("apri('messaggi')"); await E.wait_for_timeout(600)
        atteso(await E.evaluate("!!document.querySelector('.thread')"), 'la chat si apre')
        await E.evaluate(VIA); await E.evaluate("apriAmpliamento('mio','carte')"); await E.wait_for_timeout(1200); await E.evaluate(VIA)
        await E.click('details.cr-prima summary'); await E.wait_for_timeout(250)
        atteso(await E.evaluate(ST) == [True, 6], '«Prima di cominciare» si apre con le 5 buone abitudini: ' + str(await E.evaluate(ST)))
        await E.evaluate("render()"); await E.wait_for_timeout(500)
        atteso(await E.evaluate(ST) == [True, 6], 'dopo un nuovo disegno della pagina resta aperta')
        await E.click('details.cr-prima summary'); await E.wait_for_timeout(200); await E.evaluate("render()"); await E.wait_for_timeout(500)
        atteso(await E.evaluate(ST) == [False, 6], 'chiusa a mano: resta chiusa dopo un nuovo disegno')
        n = await E.evaluate("[...document.querySelectorAll('.cr-num [data-n]')].map(b=>b.getAttribute('aria-pressed')).join()")
        await E.click('.cr-intro' if await E.evaluate("!!document.querySelector('.cr-intro')") else 'details.cr-prima'); await E.wait_for_timeout(200)
        atteso(await E.evaluate("[...document.querySelectorAll('.cr-num [data-n]')].map(b=>b.getAttribute('aria-pressed')).join()") == n and 'true' in n, 'un tocco fuori dai tasti non cambia il numero dei giocatori')
        k = len(eE); await E.click('[data-a=inizia]'); await E.wait_for_timeout(700)
        atteso(await E.evaluate("document.querySelectorAll('.cg-p').length") >= 2 and len(eE) == k, 'il tavolo si apre senza errori')
        await E.evaluate("document.querySelector('.cg [data-cg=menu]').click()"); await E.wait_for_timeout(150)
        await E.evaluate("document.querySelector('.cg [data-cg=butta]').click()"); await E.wait_for_timeout(300)
        # trascina in basso nell'ingresso: versione, dati e modulo insieme; la tendina riaperta resta aperta
        await E.evaluate(VIA); await E.evaluate("apriAmpliamento('mio','carte')"); await E.wait_for_timeout(600); await E.evaluate(VIA)
        await E.click('details.cr-prima summary'); await E.wait_for_timeout(200)
        t0 = await E.evaluate("FM.stato.ts"); await E.evaluate("window.scrollTo(0,0)"); await trascina(E); await E.wait_for_timeout(2500)
        atteso('Aggiornato' in await E.inner_text('#ptr'), 'ingresso, trascina in basso: «Aggiornato ✓» (' + await E.inner_text('#ptr') + ')')
        atteso(await E.evaluate("FM.stato.ts") > t0 and await E.evaluate(ST) == [True, 6], 'dati sincronizzati di nuovo, tendina ancora aperta')
        # Regia, parte Family
        await R.click('#fmMenuBtn'); await R.wait_for_timeout(300); await R.click('#fmMenuV [data-k=oggi]'); await R.wait_for_timeout(800)
        t0 = await R.evaluate("FM.stato.ts"); await R.evaluate("document.getElementById('fmRegia').scrollTop=0"); await trascina(R); await R.wait_for_timeout(2500)
        atteso('Aggiornato' in await R.inner_text('#ptr') and await R.evaluate("FM.stato.ts") > t0, 'Regia, parte Family: trascina in basso aggiorna (' + await R.inner_text('#ptr') + ')')
        # versione nuova pubblicata: la pagina si ricarica da sola
        await E.route('**/family/c/version.json*', lambda r: r.fulfill(json={'v': 'zzzz'}))
        await E.evaluate("window.__prima=1"); await E.evaluate("window.scrollTo(0,0)"); await trascina(E); await E.wait_for_timeout(3000)
        atteso(await E.evaluate("window.__prima===undefined"), 'con una versione nuova la pagina si ricarica')
        print('errori', eR + eE)
        await b.close()
asyncio.run(main())
if FALLITI: raise SystemExit(1)
