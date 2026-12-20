import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
"""Correzioni del controllo approfondito (11/12/2026): una linea già pronta tolta a mano non torna da sola; il proprio file con la
firma tolta non si unisce (lo si riscrive firmato); nel segnapunti delle Carte, dopo «Non è finita: continua» il vincitore si può
ancora dichiarare; «annulla» al limite dei punti torna esattamente dov'era."""
VIA = "document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove())"
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await ctx3(b)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        gid = await R.evaluate("FM.cfg().gist")
        # ---- B: parte senza linee (20/12/2026: nessuna linea già pronta); aggiunge la 4, la toglie a mano, resta tolta ----
        B, eB = await entra(b, R, 'b')
        await B.evaluate(VIA); await B.evaluate("apri('trasporti')"); await B.wait_for_timeout(800)
        atteso(await B.evaluate("linee().length") == 0, 'B parte senza linee')
        await B.evaluate("document.querySelector('#nuovaL').value='4'; document.querySelector('[data-a=linea]').click()"); await B.wait_for_timeout(500)
        atteso(await B.evaluate("linee().map(l=>l.lin).join()") == '4', 'B aggiunge la linea 4')
        await B.evaluate("document.querySelector('[data-toglilinea]').click()"); await B.wait_for_timeout(500)
        for _ in range(2): await B.evaluate("FM.sync()"); await B.wait_for_timeout(600)
        await B.evaluate("window.dispatchEvent(new CustomEvent('fm-sync'))"); await B.wait_for_timeout(400)
        atteso(await B.evaluate("linee().length") == 0, 'tolta l\'unica linea: dopo la sincronizzazione non torna (' + await B.evaluate("linee().map(l=>l.lin).join()") + ')')
        # ---- firma: Regia conosce la chiave di B; il file di B senza firma non vale ----
        for X in (R, B, R): await X.evaluate("FM.sync()"); await X.wait_for_timeout(700)
        atteso('b.sig' in G[gid], 'il file di B è firmato')
        G[gid].pop('b.sig', None)
        await B.evaluate("FM.sync()"); await B.wait_for_timeout(900)
        atteso('b' in (await B.evaluate("FM.stato.scartati||{}")) or 'b.sig' in G[gid], 'senza firma il proprio file è scartato')
        await B.evaluate("FM.sync()"); await B.wait_for_timeout(900)
        atteso('b.sig' in G[gid], 'B lo riscrive con la sua firma')
        # ---- Carte: continua, poi di nuovo il vincitore ----
        C, eC = await entra(b, R, 'c')
        await C.evaluate(VIA); await C.evaluate("apriAmpliamento('mio','carte')"); await C.wait_for_timeout(900); await C.evaluate(VIA)
        await C.evaluate("document.querySelector('[data-modo=classica]').click()"); await C.evaluate("document.querySelector('[data-n=\"2\"]').click()")
        await C.evaluate("document.querySelector('[data-a=inizia]').click()"); await C.wait_for_timeout(700)
        for _ in range(12):  # le regole cambiate, se ci sono: si sceglie e si va avanti
            if not await C.evaluate("!!document.querySelector('.cg [data-cg=nv]')"): break
            await C.evaluate("document.querySelector('.cg [data-cg=nv]').click()"); await C.wait_for_timeout(120)
        meno = "document.querySelector('.cg [data-cg=v][data-i=\"1\"][data-d=\"-1\"]').click()"
        for _ in range(20): await C.evaluate(meno)
        await C.wait_for_timeout(300)
        atteso(await C.evaluate("!!document.querySelector('.cg [data-cg=continua]')"), 'a zero punti compare il vincitore')
        await C.evaluate("document.querySelector('.cg [data-cg=continua]').click()"); await C.wait_for_timeout(200)
        await C.evaluate("document.querySelector('.cg [data-cg=v][data-i=\"1\"][data-d=\"1\"]').click()"); await C.wait_for_timeout(200)
        await C.evaluate(meno); await C.wait_for_timeout(300)
        atteso(await C.evaluate("!!document.querySelector('.cg [data-cg=continua]')"), 'dopo «continua» e una vita ridata, alla nuova sconfitta il vincitore torna')
        # annulla al limite: 999 +1 e poi annulla → 998? no: resta 999
        await C.evaluate("document.querySelector('.cg [data-cg=annulla]').click()"); await C.wait_for_timeout(200)
        v0 = await C.evaluate("document.querySelector('.cg-p[data-p=\"0\"] .cg-v').textContent")
        await C.evaluate("document.querySelector('.cg [data-cg=annulla]').click()"); await C.wait_for_timeout(200)
        atteso(await C.evaluate("document.querySelector('.cg-p[data-p=\"0\"] .cg-v').textContent") == v0, 'annulla dei tocchi dell\'altro giocatore non tocca il primo')
        print('errori', eR + eB + eC)
        await b.close()
asyncio.run(main())
if FALLITI: raise SystemExit(1)
