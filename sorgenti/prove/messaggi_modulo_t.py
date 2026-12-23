import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio
"""I Messaggi sono un modulo (23/12/2026, deciso da Marco): spenti per tutti. In Regia → Moduli c'è la voce «Messaggi»: chi la riceve trova la chat
(barra, menu, Oggi, guida), gli altri no, e Marco la vede solo se qualcuno ce l'ha. Togliendola la chat sparisce e quello che era scritto torna quando si rimette."""
TASTO = "!document.querySelector('#fmTab [data-t=messaggi]').hidden && document.querySelector('#fmTab [data-t=messaggi]').offsetWidth>0"
async def main():
    global ctx
    ctx = ctx3
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await ctx(b); await R.set_viewport_size({'width': 402, 'height': 874})
        VIA = "document.querySelectorAll('#pop').forEach(x=>x.hidden=true);document.querySelectorAll('.benv,.fm-festa').forEach(x=>x.remove())"
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate(VIA)
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        await R.evaluate("FM.impostaNome('b','Bice'); FM.impostaNome('c','Carlo'); FM.impostaNome('e','Elsa'); FM.sync()"); await R.wait_for_timeout(1300)
        app = {}
        for k in 'bce': app[k], e = await entra(b, R, k); app[k].err = e; await app[k].evaluate(VIA)
        async def allinea():
            for X in (R, *app.values(), R, *app.values()): await X.evaluate("FM.sync()"); await X.wait_for_timeout(700)
        async def vede(X): # barra, menu, Oggi, guida, pagina
            await X.evaluate("apri('casa')"); await X.wait_for_timeout(300); v = [await X.locator('#nav [data-k=messaggi]').count(), await X.locator('#main [data-go=messaggi]').count()]
            await X.evaluate("apri('guida')"); await X.wait_for_timeout(200); v.append(await X.locator('[data-g=messaggi]').count())
            await X.click('#menuBtn'); await X.wait_for_timeout(300); v.append(await X.locator('#menuV [data-k=messaggi]').count())
            await X.evaluate("apri('messaggi')"); await X.wait_for_timeout(500); v.append(await X.locator('#fmTxt').count()); return v
        async def marco():
            await R.click('#fmTab [data-t=oggi]'); await R.wait_for_timeout(500); v = [await R.evaluate(TASTO), await R.locator('#fmCorpo [data-go=messaggi]').count()]
            await R.click('#fmMenuBtn'); await R.wait_for_timeout(300); v.append(await R.locator('#fmMenuV [data-t=messaggi]').count()); await R.click('#fmMenu .mchiudi'); return v
        # ---- 1. di partenza: per nessuno ----
        for k, X in app.items(): v = await vede(X); atteso(v == [0] * 5 and await X.evaluate("pagina") == 'casa', f'{k}: di partenza niente Messaggi da nessuna parte: {v}')
        atteso(await marco() == [False, 0, 0], 'Marco: niente Messaggi nella barra, in Oggi e nel menu')
        await R.screenshot(path=os.path.join(TMP, 'senza_messaggi_marco.png')); await app['b'].evaluate("apri('casa')"); await app['b'].wait_for_timeout(500); await app['b'].screenshot(path=os.path.join(TMP, 'senza_messaggi_b.png'))
        await app['b'].evaluate("FM.invia('non deve partire')"); atteso(await app['b'].evaluate("FM.mio().msgs.length") == 0, 'da spento non si può scrivere')
        # ---- 2. Regia lo dà a b e c, col tasto in «Moduli» ----
        async def tocca(*kk):
            await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=ampliamenti]'); await R.wait_for_timeout(700)
            for k in kk: await R.click(f'#fmCorpo [data-mod=messaggi][data-per={k}]'); await R.wait_for_timeout(300)
        await tocca('b', 'c'); await R.locator('#fmCorpo [data-mod=messaggi]').first.scroll_into_view_if_needed(); await R.screenshot(path=os.path.join(TMP, 'moduli_messaggi.png'))
        await allinea()
        for k in 'bc': v = await vede(app[k]); atteso(v == [1] * 5, f'{k}: con il modulo c\'è la chat, nella barra, in Oggi, nella guida, nel menu: {v}')
        v = await vede(app['e']); atteso(v == [0] * 5, f'e: senza il modulo continua a non vederla: {v}')
        atteso(await marco() == [True, 1, 1], 'Marco: la chat c\'è, perché qualcuno ce l\'ha')
        await app['b'].evaluate("apri('messaggi')"); await app['b'].fill('#fmTxt', 'Ciao a chi legge'); await app['b'].click('[data-a=invia]'); await allinea()
        atteso(await app['c'].evaluate("FM.nonLetti()") + await R.evaluate("FM.nonLetti()") >= 1 and [m['x'] for m in await app['c'].evaluate("FM.messaggi()")] == ['Ciao a chi legge'] == [m['x'] for m in await R.evaluate("FM.messaggi()")], 'il messaggio di b arriva a c e a Marco')
        atteso(await app['e'].evaluate("FM.messaggi().length+FM.nonLetti()") == 0, 'e non lo vede e non ha numeri')
        # ---- 3. Regia lo toglie (con la chat aperta): sparisce, e rimesso torna con quello che c'era ----
        await app['b'].evaluate("apri('messaggi')"); await tocca('b', 'c'); await allinea()
        atteso(await app['b'].evaluate("pagina") == 'casa' and await vede(app['b']) == [0] * 5 and await marco() == [False, 0, 0], 'tolto: la chat aperta si chiude su Oggi e non c\'è più per nessuno')
        await tocca('b'); await allinea(); atteso([m['x'] for m in await app['b'].evaluate("FM.messaggi()")] == ['Ciao a chi legge'], 'rimesso: quello che era scritto c\'è ancora')
        print('errori', eR + sum([X.err for X in app.values()], []))
        await b.close()
asyncio.run(main())
