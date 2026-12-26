import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chat.py'), encoding='utf-8').read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'leggibile.py'), encoding='utf-8').read())
"""Messaggi, «Come si usa»: il telefono disegnato si vede bene ovunque. Seguendo la manina in tutti gli argomenti: tasti comodi, scritte leggibili e mai tagliate, niente
una sopra l'altra, telefono sempre alto uguale; sugli iPhone di famiglia, coi loro bordi veri, sta tutto in una schermata e la frase è di due righe al massimo. Con «Riduci movimento» non si muove niente."""
ARG = ['scrivi', 'spunte', 'tocca', 'decidi', 'nuovi', 'limiti']
ASPETTO = """() => { const g = document.querySelector('.gd'), T = g.querySelector('.gd-tel'), r = e => e.getBoundingClientRect(), t = r(T), n = Math.round, vis = e => e.offsetWidth && e.offsetHeight, qual = e => (e.className || e.tagName) + ' «' + (e.innerText || e.getAttribute('aria-label') || '').replace(/\\s+/g, ' ').trim().slice(0, 24) + '»', v = [...g.querySelectorAll('*')].filter(vis), f = [...T.children];
  const nav = document.querySelector('nav:not([hidden]), #fmTab'), male = [
    ...v.filter(e => e.tagName === 'BUTTON' && (n(r(e).width) < 44 || n(r(e).height) < 44)).map(e => 'tasto piccolo ' + qual(e) + ' ' + n(r(e).width) + '×' + n(r(e).height)),
    ...v.filter(e => [...e.childNodes].some(x => x.nodeType === 3 && x.nodeValue.trim()) && parseFloat(getComputedStyle(e).fontSize) < 13).map(e => 'scritta piccola ' + qual(e)),
    ...v.filter(e => e.matches('button,.gd-b,.gd-cr,.gd-le span,.gd-na span,.gd-di') && !e.matches('.gd-tx') && !e.querySelector('.gd-qui') && !e.matches('.gd-qui,.rz') && (e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1)).map(e => 'non ci sta ' + qual(e) + ' ' + e.scrollWidth + '/' + e.clientWidth + ' ' + e.scrollHeight + '/' + e.clientHeight),
    ...[...T.querySelectorAll('*')].filter(e => vis(e) && (r(e).left < t.left - 1 || r(e).right > t.right + 1 || r(e).top < t.top - 1 || r(e).bottom > t.bottom + 1)).map(e => 'fuori dal telefono ' + qual(e)),
    ...f.slice(1).filter((e, i) => r(e).top < r(f[i]).bottom - 1 - (e.matches('.gd-na') ? 1 : 0)).map(e => 'sopra a quello prima ' + qual(e)) ];
  return { male, qui: !!g.querySelector('.gd-qui'), dice: g.querySelector('.gd-di').innerText, righe: n(r(g.querySelector('.gd-di span')).height / parseFloat(getComputedStyle(g.querySelector('.gd-di')).lineHeight)), alto: n(t.height * 10) / 10, largo: n(t.width), fine: n(r(g.closest('.card') || g).bottom), barra: nav ? n(r(nav).top) : 0 }; }"""
CAMBIA = "d => !!document.querySelector('.gd-qui') || document.querySelector('.gd-di').innerText !== d"
VISTA = "() => { const q = document.querySelector('.gd-qui'); if (!q) return true; const a = q.getBoundingClientRect(), n = document.querySelector('nav:not([hidden]), #fmTab'); return a.top >= 60 && a.bottom <= n.getBoundingClientRect().top; }"
async def giro(P, k, aspetta=True):
    """un argomento da capo in fondo, guardando com'è fatto a ogni passo; si tocca con un clic diretto: se la manina è fuori dallo schermo la prova se ne accorge"""
    await P.evaluate("k => document.querySelector(`.gd [data-gt=${k}]`).click()", k); v = []
    for _ in range(14):
        vista = await finche(P, VISTA, None, 900); v.append(await P.evaluate(ASPETTO))
        if not vista: v[-1]['male'].append('manina fuori vista: ' + v[-1]['dice'])
        if v[-1]['qui']: await P.evaluate("() => document.querySelector('.gd .gd-qui').click()")
        elif not aspetta or not await finche(P, CAMBIA, v[-1]['dice'], 1500): break
    return v
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); await scrive(B, [['m1', 5, 'Ciao a tutti']]); await allinea(R, B); apri = "() => { if (!document.querySelector('.gd')) document.querySelector('[data-a=usa]').click(); }"

        # 1. ogni schermo, ogni argomento, ogni passo
        async def schermi(P, quali):
            for nome, w, h, su, giu, testo in quali:
                await schermo(P, w, h, su, giu)
                if testo is not None: await P.evaluate("t => { FM.profilo({ pref: Object.assign({}, (FM.mio().prof || {}).pref, { testo: t }) }); return FM.sync(); }", testo); await finche(P, "z => document.body.style.zoom === z", '1.25' if testo else '1')
                await chat(P); await P.evaluate(apri); await P.wait_for_timeout(150); v = []
                for k in ARG: v += await giro(P, k)
                male = sorted({m for x in v for m in x['male']}); alti = {x['alto'] for x in v}; lato = await P.evaluate(CHK); print(f'{nome:26} {len(v)} passi, telefono {v[0]["largo"]}×{sorted(alti)}, fine {max(x["fine"] for x in v)} barra {v[0]["barra"]}')
                atteso(not male, f'{nome}: {male[:6]}'); atteso(not lato, f'{nome}: niente esce di lato: {lato}'); atteso(len(alti) == 1, f'{nome}: il telefono non cambia altezza: {sorted(alti)}')
                if su: atteso(max(x['fine'] for x in v) <= v[0]['barra'], f'{nome}: sta tutto in una schermata: {max(x["fine"] for x in v)} su {v[0]["barra"]}'); atteso(max(x['righe'] for x in v) <= 2, f'{nome}: frasi di due righe al massimo: {[x["dice"] for x in v if x["righe"] > 2]}')
        await asyncio.gather(schermi(B, (*((k, *v, '') for k, v in TELEFONI.items()), ('piccolo', 320, 568, 0, 0, ''), ('testo molto grande', 390, 844, 0, 0, 'molto grande'), ('piccolo e molto grande', 320, 568, 0, 0, 'molto grande'))),
                             schermi(R, (('Marco iPhone', *TELEFONI['telefono a'], None), ('Marco iPad', 834, 1210, 24, 20, None), ('Marco iPad di traverso', 1210, 834, 24, 20, None), ('di traverso', 844, 390, 0, 21, None))))

        # 2. ogni scritta si legge, al chiaro e al buio, anche col colore personale più difficile
        async def contrasto(P, radici, colori):
            await schermo(P, *TELEFONI['telefono a'])
            if P is B: await P.evaluate("() => { FM.profilo({ pref: Object.assign({}, (FM.mio().prof || {}).pref, { testo: '' }) }); return FM.sync(); }"); await finche(P, "() => document.body.style.zoom === '1'")
            for tema in ('light', 'dark'):
                for c in colori:
                    if c: await P.evaluate("c => { FM.profilo({ pref: Object.assign({}, (FM.mio().prof || {}).pref, { colore: c }) }); return FM.sync(); }", c); atteso(await finche(P, "c => document.documentElement.style.getPropertyValue('--fm-acc') === c", c), f'colore {c} non arrivato')
                    await P.emulate_media(color_scheme=tema); await chat(P); await P.evaluate(apri); await P.wait_for_timeout(350); mis, male = 0, []
                    for k in ARG:
                        await P.click(f'.gd [data-gt={k}]')
                        for _ in range(7):
                            await finche(P, "() => !document.getAnimations().some(a => a.transitionProperty)"); a, m = await leggibile(P, radici=radici); mis += a; male += m
                            if not await P.locator('.gd-qui').count(): break
                            await P.click('.gd .gd-qui')
                    atteso(mis > 150 and not male, f'{tema} {c or ""}: ogni scritta si legge (misurate {mis}): {sorted(set(map(str, male)))[:5]}')
        await asyncio.gather(contrasto(B, ('.ch-guida',), ('#1f6cb0', '#e0b400')), contrasto(R, ('.ch-guida',), ('',)))

        # 3. movimento: la manina fa pochi saltelli e si ferma; con «Riduci movimento» sta ferma da subito
        MOTI = "() => document.querySelector('.gd').getAnimations({ subtree: true }).filter(a => a.animationName).map(a => [a.animationName, a.effect.getTiming().iterations, a.effect.getComputedTiming().activeDuration])"
        await B.emulate_media(color_scheme='light'); await chat(B); await B.evaluate(apri); await B.click('.gd [data-gt=scrivi]'); m = await B.evaluate(MOTI); atteso(len(m) == 1 and all(x[2] and x[2] <= 5000 for x in m), f'un solo movimento, e finisce: {m}')
        await B.emulate_media(color_scheme='light', reduced_motion='reduce'); await B.click('.gd [data-gt=tocca]'); m = await B.evaluate(MOTI); atteso(not m and await B.locator('.gd-qui').count() == 1, f'«Riduci movimento»: la manina c\'è ma sta ferma: {m}')

        # 4. dentro la scheda di Regia → Moduli
        await R.emulate_media(color_scheme='light'); await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=ampliamenti]'); await R.wait_for_timeout(700); await R.click('#fmCorpo [data-usa]'); await R.wait_for_timeout(200); v = []
        for k in ARG: v += await giro(R, k, False)
        male = sorted({m for x in v for m in x['male']}); atteso(not male and not await R.evaluate(CHK), f'in Moduli: {male[:6]} {await R.evaluate(CHK)}')
        print('errori', [e for e in eR + eB if 'fetch' not in e]); await b.close()
asyncio.run(main())
