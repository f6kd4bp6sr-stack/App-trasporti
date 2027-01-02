"""Campanello · «Chiama tutti» col telefono di traverso (2/1/2027): sugli iPhone di famiglia, con ogni grandezza delle scritte, le sei frasi e i due tasti si vedono e si toccano senza scorrere; in piedi restano a due a due."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
TESTO = "t => { FM.profilo({ pref: Object.assign({}, ((FM.mio().prof || {}).pref) || {}, { testo: t }) }); apri('casa'); }"
# di ogni tasto: quanta parte si vede davvero (dall'alto in basso, al centro), quanto è alto e largo, se la scritta ci sta tutta
VEDE = """() => { const f = document.querySelector('.prform'); if (!f) return null; const V = b => { const q = b.getBoundingClientRect(); let n = 0, t = 0; for (let y = 2; y < q.height - 1; y += 3) { t++; const e = document.elementFromPoint(q.left + q.width / 2, q.top + y); if (e && b.contains(e)) n++; } return [Math.round(n / t * 100), Math.round(q.height), b.scrollWidth <= b.clientWidth + 1 && b.scrollHeight <= b.clientHeight + 1, Math.round(q.top)]; };
  return { frasi: [...f.querySelectorAll('.ch-fr button')].map(V), tasti: [...f.querySelectorAll('.pr-b button')].map(V), y: Math.round(scrollY), testata: Math.round(document.querySelector('header').getBoundingClientRect().bottom) }; }"""
APRI_LO = "() => document.querySelector('.rapidi [data-a=formChiama]').click()"
CHIUDI_LO = "() => { const a = document.querySelector('.prform [data-a=formChiudi]'); if (a) a.click(); }"
async def di_traverso(P, w, h, giu=21, lati=62):
    await schermo(P, w, h, 0, giu); await _CDP[id(P)].send('Emulation.setSafeAreaInsetsOverride', {'insets': {'top': 0, 'topMax': 0, 'bottom': giu, 'bottomMax': giu, 'left': lati, 'leftMax': lati, 'right': lati, 'rightMax': lati}}); await P.wait_for_timeout(150)
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c'); await allinea(R, B, C, R); await collega(b, R); await allinea(B, C)
        for P in (B, C, R): await attiva(P)
        await C.evaluate("() => { for (let i = 0; i < 14; i++) FM.invia('Messaggio di prova numero ' + (i + 1)); return FM.sync(); }"); await allinea(B, R)
        for chi, P, scritte in (('Bice', B, ('normale', 'grande', 'molto grande')), ('Marco', R, ('normale',))):
            for testo in scritte:
                if chi == 'Bice': await P.evaluate(TESTO, testo)
                for w, h, lati in ((844, 390, 47), (852, 393, 59), (874, 402, 62)):
                    await di_traverso(P, w, h, 21, lati); await altrove(P); await chat(P); await P.wait_for_timeout(300); await P.evaluate(APRI_LO); await P.wait_for_timeout(450); v = await P.evaluate(VEDE)
                    atteso(v and len(v['frasi']) == 6 and len(v['tasti']) == 2 and all(f[0] >= 88 and f[1] >= 40 and f[2] for f in v['frasi']) and all(t[0] >= 97 and t[1] >= 40 and t[2] for t in v['tasti']), f'{chi}, {w}×{h}, scritte «{testo}»: {v}'); await P.evaluate(CHIUDI_LO); await P.wait_for_timeout(100)
            # in piedi com'era: due colonne
            await schermo(P, 402, 874, 62, 34); await altrove(P); await chat(P); await P.wait_for_timeout(300); await P.evaluate(APRI_LO); await P.wait_for_timeout(450); v = await P.evaluate(VEDE); atteso(v and len({f[3] for f in v['frasi']}) == 3 and all(x[0] >= 97 for x in v['frasi'] + v['tasti']), f'{chi}, in piedi, due per riga: {v}'); await P.evaluate(CHIUDI_LO)
        print('errori', eR, eB, eC); await b.close()
asyncio.run(main())
