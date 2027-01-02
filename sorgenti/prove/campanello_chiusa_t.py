"""Campanello · la fascia di una chiamata, quando la si chiude (2/1/2027).
- un doppio tocco sulla ✕ non arriva a quello che c'è sotto (il menu ☰), in nessuna delle due app, e dopo un attimo lì si tocca di nuovo;
- una chiamata chiusa con la ✕ resta chiusa anche se l'app si chiude e si riapre; una nuova si vede, e se poi viene eliminata quella chiusa non torna."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
SU = "() => !!document.querySelector('.fm-fascia.su')"
DICE = "() => { const f = document.querySelector('.fm-fascia.su'); return f ? f.querySelector('span').innerText : ''; }"
MENU = "() => !!document.querySelector('#menu.aperto,#fmMenu.aperto')"
DOVE_E = "() => typeof pagina === 'string' ? pagina : FM_TAB()"
# il punto della ✕ che sta sopra il tasto del menu (al centro delle due aree insieme); larga e alta: quanto ce n'è
SOPRA = "() => { const q = s => document.querySelector(s).getBoundingClientRect(), v = q('.fm-fascia [data-f=via]'), m = q('#menuBtn,#fmMenuBtn'), x = [Math.max(v.left, m.left), Math.min(v.right, m.right)], y = [Math.max(v.top, m.top), Math.min(v.bottom, m.bottom)]; return { x: (x[0] + x[1]) / 2, y: (y[0] + y[1]) / 2, larga: x[1] - x[0], alta: y[1] - y[0] }; }"
SOTTO = "([x, y]) => { const e = document.elementFromPoint(x, y); return !!(e && e.closest('#menuBtn,#fmMenuBtn')); }"
CHIAMA = "async n => { const m = FM.chiamaTutti(n); await FM.sync(); return m && m.id || FM.mio().msgs.slice(-1)[0].id; }"
async def legge(P): await chat(P); await finche(P, "() => FM.nonLetti() === 0"); await altrove(P); await P.wait_for_timeout(200)
async def chiama(C, P, n):
    """Carlo chiama, e qui la fascia è comparsa e ascolta i tocchi"""
    i = await C.evaluate(CHIAMA, n); await allinea(P); s = await finche(P, SU); await P.wait_for_timeout(550); return i if s else None
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c'); await allinea(R, B, C, R)
        await schermo(B, 390, 844, 47, 34); await schermo(R, 402, 874, 62, 34); await schermo(C, 402, 874, 62, 34)
        for P in (R, B, C): await altrove(P)
        await collega(b, R); await allinea(B, C)
        for P, k in ((B, 'b'), (R, 'r')): await P.evaluate("k => localStorage.setItem('fm-' + k + '-noCampana', '1')", k) # qui la finestra «Attiva» non c'entra: riaprendo l'app coprirebbe la fascia
        for chi, P, menu in (('Bice', B, '#menuBtn'), ('Marco', R, '#fmMenuBtn')):
            await legge(P) # quello che si è accumulato nel giro prima
            # 1. due tocchi veri nello stesso punto, a distanze diverse: la ✕ vale una volta, e sotto non succede niente
            for ms in (60, 130, 250, 350):
                if not await chiama(C, P, 3): atteso(False, f'{chi}: la fascia non è comparsa'); continue
                p = await P.evaluate(SOPRA); dove = await P.evaluate(DOVE_E); atteso(p['larga'] > 8 and p['alta'] > 8, f'{chi}: la ✕ copre un pezzo del tasto del menu (altrimenti questa prova non dice niente): {p}')
                await P.touchscreen.tap(p['x'], p['y']); await P.wait_for_timeout(ms); await P.touchscreen.tap(p['x'], p['y']); await P.wait_for_timeout(250)
                atteso(not await P.evaluate(MENU) and await P.evaluate(DOVE_E) == dove and not await P.evaluate(SU) and await P.evaluate("() => FM.nonLetti()") == 1, f'{chi}: doppio tocco sulla ✕ a {ms} ms: menu aperto {await P.evaluate(MENU)}, pagina {await P.evaluate(DOVE_E)}, fascia {await P.evaluate(SU)}, da leggere {await P.evaluate("() => FM.nonLetti()")}')
                await P.wait_for_timeout(500); atteso(await P.evaluate("() => !document.querySelector('[class*=fm-fascia]')") and await P.evaluate(SOTTO, [p['x'], p['y']]), f'{chi}: dopo un attimo lì sotto si tocca di nuovo'); await legge(P)
            await P.touchscreen.tap(p['x'], p['y']); atteso(await finche(P, MENU, None, 1500), f'{chi}: un tocco solo, senza fascia, apre il menu'); await P.evaluate("s => document.querySelector(s).click()", menu); await P.wait_for_timeout(400); await allinea(C)
            # 2. chiusa resta chiusa, anche riaprendo l'app; una nuova si vede; eliminata la nuova, quella chiusa non torna
            await chiama(C, P, 0); await P.click('.fm-fascia [data-f=via]'); await riaperta(P); await P.evaluate(TOGLI); atteso(not await P.evaluate(SU) and await P.evaluate("() => FM.nonLetti()") == 1, f'{chi}: chiusa con la ✕, riaprendo l\'app non torna: «{await P.evaluate(DICE)}»')
            await altrove(P); due = await chiama(C, P, 1); atteso(await P.evaluate(DICE) == 'Si parte: tutti pronti!', f'{chi}: una chiamata nuova si vede: «{await P.evaluate(DICE)}»')
            await C.evaluate("i => { FM.eliminaMsg(i); return FM.sync(); }", due); await allinea(P); await P.wait_for_timeout(300); atteso(not await P.evaluate(SU) and await P.evaluate("() => FM.nonLetti()") == 1, f'{chi}: eliminata la nuova, quella già chiusa non torna: «{await P.evaluate(DICE)}»')
            tre = await chiama(C, P, 2); await P.click('.fm-fascia [data-f=via]'); await P.wait_for_timeout(200); await C.evaluate("i => { FM.eliminaMsg(i); return FM.sync(); }", tre); await allinea(P); await P.wait_for_timeout(300); atteso(not await P.evaluate(SU), f'{chi}: chiuse tutte e due, eliminata l\'ultima la prima non torna: «{await P.evaluate(DICE)}»')
            await legge(P); await allinea(C)
        print('errori', eR, eB, eC); await b.close()
asyncio.run(main())
