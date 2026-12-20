import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
"""Ripristino di Regia su un'app nuova (20/12/2026): il codice di riserva copiato da iPhone spesso perde «FM1:» (il doppio tocco si ferma
ai due punti) o porta spazi e a capo. Va accettato lo stesso; un codice sbagliato dà il messaggio sotto il tasto «Ripristina Regia»;
«Copia il codice intero» copia anche FM1:."""
async def nuova(b):
    X, e = await ctx(b); await X.goto('http://localhost:8766/muoviti/'); await X.wait_for_timeout(800)
    await X.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
    await X.click('#fmMenuBtn'); await X.click('#fmMenuV [data-k=collega]'); await X.wait_for_timeout(500); return X, e
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        R, eR = await nuova(b); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        await R.evaluate("document.querySelector('[data-a=riserva]').click()"); await R.wait_for_timeout(300)
        cod = await R.inner_text('#fmRis .code'); gid = await R.evaluate("FM.cfg().gist")
        atteso(cod.startswith('FM1:') and await R.locator('[data-a=copiaris]').count() == 1, 'il codice di riserva si vede, con il tasto «Copia il codice intero»')
        await R.context.grant_permissions(['clipboard-read', 'clipboard-write'], origin='http://localhost:8766')
        await R.evaluate("document.querySelector('[data-a=copiaris]').click()"); await R.wait_for_timeout(300)
        atteso(await R.evaluate("navigator.clipboard.readText()") == cod and 'Copiato' in await R.inner_text('[data-a=copiaris]'), 'il tasto copia il codice intero, FM1: compreso')
        for nomeprova, testo in (('sbagliato', 'abc'), ('senza FM1:', cod[4:]), ('con fm1: in minuscolo', 'fm1:' + cod[4:]), ('con spazi e a capo', 'FM1:' + cod[4:30] + '\n ' + cod[30:])):
            X, eX = await nuova(b)
            await X.fill('#fmRip', testo); await X.click('[data-a=ripristina]'); await X.wait_for_timeout(1500)
            if nomeprova == 'sbagliato':
                atteso('Non riuscito' in await X.inner_text('#fmRipEr') and await X.inner_text('#fmErr') == '', 'codice sbagliato: il messaggio compare sotto «Ripristina Regia», non nella scheda di sopra')
            else:
                c = await X.evaluate("FM.cfg()")
                atteso(c and c.get('me') == 'r' and c.get('gist') == gid and bool((c.get('firma') or {}).get('priv')), f'codice {nomeprova}: Regia ripristinata nello stesso spazio, con la sua firma')
            print('errori', eX)
        print('errori', eR)
asyncio.run(main())
