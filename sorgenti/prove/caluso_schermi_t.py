import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'caluso.py'), encoding='utf-8').read())
"""Caluso e Muoviti collegati (29/12/2026): il tasto «Mezzi a Porta Susa» e il risultato «Caluso» si leggono e stanno nello schermo, chiaro e scuro, dal telefono stretto all'iPad."""
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); (R, C, D), err = await telefoni(b, 'cd')
        for nome, P in (('app personale', C), ('Marco', R)):
            for w, h in ((402, 874), (390, 844), (320, 700), (834, 1210)):
                await P.set_viewport_size({'width': w, 'height': h}); await P.wait_for_timeout(150)
                for apre, radice in ((lambda: caluso(P), '#clLista'), (lambda: muoviti(P), '.vc-corpo')):
                    await apre()
                    if radice != '#clLista': await cerca(P, 'caluso')
                    else: await P.evaluate("() => { const x = document.querySelector('#clLista'), S = x.closest('#fmRegia') || document.scrollingElement; S.scrollTop += x.getBoundingClientRect().bottom - innerHeight + 100; }")
                    if radice == '#clLista': t = (await v(P))['tasti']; atteso(len(t) == 2 and all(x[1] >= 44 and x[2] == 1 for x in t) and (w == 320 or t[0][0] == t[1][0]), f"{nome}, {w} punti: i due tasti sono alti almeno 44, su una riga di testo e affiancati {t}")
                    for tema in ('light', 'dark'):
                        if w == 390: continue
                        await P.emulate_media(color_scheme=tema); await P.wait_for_timeout(150); await P.evaluate(FERMO); n, giu = await leggibile(P, radici=(radice,)); pr = await P.evaluate(CHK); atteso(n > 3 and not giu and not pr, f"{nome}, {w} punti, {tema}, {radice}: {n} scritte, {giu[:3]} {pr}")
            await P.emulate_media(color_scheme='light'); await schermo(P, *TELEFONI['telefono a'])
        for tema in ('light', 'dark'): # il numero della linea negli arrivi, col colore dell'ingresso «d»
            await D.emulate_media(color_scheme=tema); await muoviti(D); await cerca(D, 'porta susa'); await finche(D, "() => document.querySelectorAll('.vc-corpo .vc-l').length > 2", None, 4000); await D.evaluate(FERMO); n, giu = await leggibile(D, radici=('.vc-corpo',)); atteso(n > 9 and await D.locator('.vc-corpo .vc-l').count() > 2 and not giu, f"ingresso d, {tema}: gli arrivi si leggono ({n}): {giu[:3]}")
        print('errori', sum(err, [])); await b.close()
asyncio.run(main())
