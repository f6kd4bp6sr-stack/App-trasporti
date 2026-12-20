import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
"""Stress dei moduli (17/12/2026): un modulo che non arriva o arriva rotto non lascia la pagina bloccata.
1. modulo che non risponde: subito «Carico…», dopo 8 secondi la scheda «Non riesco a caricarlo» con «Riprova»;
2. «Riprova» con la rete tornata: il modulo compare e si apre;
3. un catalogo vuoto o un errore del sito non cancellano la copia buona del catalogo;
4. un modulo aperto che Regia spegne si chiude alla sincronizzazione."""
VIA = "document.querySelectorAll('.benv,.fm-festa,.fm-busta,#pop').forEach(x=>x.hidden=true)"
async def main():
    global ctx
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await ctx(b)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(900); await R.evaluate(VIA)
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        await R.fill('[data-nome=b]', 'Bice'); await R.wait_for_timeout(800); await R.evaluate("FM.sync()"); await R.wait_for_timeout(1200)
        B, eB = await entra(b, R, 'b'); await B.evaluate(VIA)
        # ---- 1. modulo che non arriva ----
        appeso = []
        async def blocca(route): appeso.append(route)  # non risponde mai
        await B.context.route(re.compile(r'.*/family/moduli/barzellette\.js.*'), blocca)
        await B.reload(wait_until="domcontentloaded"); await B.wait_for_timeout(1200); await B.evaluate(VIA)
        await B.evaluate("apri('angolo')"); await B.wait_for_timeout(300)
        t = await B.inner_text('#main')
        atteso('Carico' in t, 'modulo che non arriva: subito «Carico…» al posto della pagina vecchia: ' + t[:80])
        await B.wait_for_timeout(8600)
        t = await B.inner_text('#main')
        atteso('Non riesco a caricarlo' in t and await B.locator('#main [data-riprova]').count() == 1, 'dopo 8 secondi: la scheda dice che non arriva e offre «Riprova»: ' + t[:160])
        atteso(await B.locator('#main [data-sezmod=settimana]').count() == 1, 'gli altri moduli della sezione restano utilizzabili')
        # ---- 2. Riprova ----
        await B.context.unroute(re.compile(r'.*/family/moduli/barzellette\.js.*'))
        for r in appeso:
            try: await r.abort()
            except Exception: pass
        await B.evaluate("(document.querySelector('#main [data-riprova]')||{click(){}}).click()"); await B.wait_for_timeout(1500)  # se un ridisegno l'ha già ricaricato da solo, il tasto non c'è più
        atteso(await B.locator('#main [data-sezmod=barzellette]').count() == 1, '«Riprova» con la rete tornata: il modulo compare')
        await B.click('#main [data-sezmod=barzellette]'); await B.wait_for_timeout(900)
        atteso(await B.evaluate("FM.sezioneAperta()") == 'barzellette', 'e si apre')
        # ---- 3. catalogo vuoto ----
        prima = await B.evaluate("JSON.parse(localStorage.getItem(Object.keys(localStorage).find(k=>k.endsWith('catalogo'))||'[]')).length")
        async def vuoto(route): await route.fulfill(json=[])
        await B.context.route(re.compile(r'.*/family/moduli/catalogo\.json.*'), vuoto)
        await B.reload(); await B.wait_for_timeout(1800)
        dopo = await B.evaluate("JSON.parse(localStorage.getItem(Object.keys(localStorage).find(k=>k.endsWith('catalogo'))||'[]')).length")
        atteso(prima > 3 and dopo == prima, f'un catalogo vuoto non cancella la copia buona ({prima} → {dopo})')
        await B.context.unroute(re.compile(r'.*/family/moduli/catalogo\.json.*'))
        async def rotto(route): await route.fulfill(status=500, body='errore')
        await B.context.route(re.compile(r'.*/family/moduli/catalogo\.json.*'), rotto)
        await B.reload(); await B.wait_for_timeout(1800)
        dopo = await B.evaluate("JSON.parse(localStorage.getItem(Object.keys(localStorage).find(k=>k.endsWith('catalogo'))||'[]')).length")
        atteso(dopo == prima, f'un errore del sito sul catalogo non cancella la copia buona ({prima} → {dopo})')
        await B.context.unroute(re.compile(r'.*/family/moduli/catalogo\.json.*'))
        # ---- 4. Regia spegne il modulo aperto ----
        await B.reload(); await B.wait_for_timeout(1500); await B.evaluate(VIA)
        await B.evaluate("apri('angolo')"); await B.wait_for_timeout(900)
        await B.click('#main [data-sezmod=settimana]'); await B.wait_for_timeout(900)
        atteso(await B.evaluate("FM.sezioneAperta()") == 'settimana', 'Bice apre «La mia settimana»')
        if await R.evaluate("document.getElementById('fmRegia').hidden"): await R.evaluate("document.querySelector('#fmTab button[data-t=oggi]').click()"); await R.wait_for_timeout(400)
        await R.evaluate("document.getElementById('fmMenuBtn').click()"); await R.wait_for_timeout(300)
        await R.evaluate("document.querySelector('#fmMenuV button[data-k=ampliamenti]').click()"); await R.wait_for_timeout(1500)
        await R.click('[data-mod=settimana][data-per=b]'); await R.wait_for_timeout(500); await R.evaluate("FM.sync()"); await R.wait_for_timeout(1500)
        await B.evaluate("FM.sync()"); await B.wait_for_timeout(1800)
        atteso(await B.evaluate("FM.sezioneAperta()") != 'settimana' and await B.locator('#fmMod').count() == 0, 'Regia spegne «La mia settimana» mentre Bice la usa: alla sincronizzazione si chiude')
        for n, e in (('Regia', eR), ('Bice', eB)): atteso(not e, f'{n}: nessun errore JS {e[:2]}')
        await b.close()
    print('FALLITI:', len(FALLITI))
asyncio.run(main())
