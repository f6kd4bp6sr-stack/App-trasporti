"""Campanello · i tocchi che arrivano un attimo dopo (2/1/2027).
- «🔔 Chiama tutti» si vede tutto senza scorrere, su ogni telefono;
- col telefono di traverso i moduli dei Messaggi si aprono proprio sotto il dito: il secondo tocco di un doppio tocco non manda niente a nessuno;
- la fascia di una chiamata nasce sopra ☰: chi lo stava toccando apre il menu lo stesso, e la fascia resta; si vede anche nei Messaggi, se si è fermi più su o si sta leggendo «Come si usa»;
- senza rete il modulo non promette che gli altri la sentono subito; e con la tastiera non si perde il punto in cui si era.
Quello che si vede mentre si aspetta l'iPhone o Apple è in campanello_attese_t."""
import os, asyncio
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
MIE = "() => [FM.messaggi().filter(m => m.da === FM.cfg().me).length, (FM.mio().cene || []).length]"
APERTO = "() => { const f = document.querySelector('.ch-form .prform'); return f && f.offsetHeight ? f.querySelector('.q').innerText : ''; }"
FASCIA = "() => { const f = document.querySelector('.fm-fascia.su'); return f ? f.innerText.replace(/\\s+/g, ' ').trim() : null; }"
CHIAMA = "n => { FM.chiamaTutti(n); return FM.sync(); }"
SUBITO_OK = "() => new Promise(r => setTimeout(r, 720))" # il tempo in cui un secondo tocco nello stesso punto non conta
MENU = "() => [...document.querySelectorAll('#menu, #fmMenu')].some(m => m.classList.contains('aperto') || m.classList.contains('su'))"
async def di_traverso(P, w, h, giu=21, lati=62):
    await schermo(P, w, h, 0, giu); await _CDP[id(P)].send('Emulation.setSafeAreaInsetsOverride', {'insets': {'top': 0, 'topMax': 0, 'bottom': giu, 'bottomMax': giu, 'left': lati, 'leftMax': lati, 'right': lati, 'rightMax': lati}}); await P.wait_for_timeout(150)
async def tutto(P):
    """scorre tutta la chat dall'alto in fondo, come chi la legge per intero"""
    for y in range(0, await P.evaluate("() => (document.querySelector('.thread').closest('#fmRegia') || document.scrollingElement).scrollHeight"), 350): await P.evaluate(SCORRI, y); await P.wait_for_timeout(70)
    await P.evaluate(SCORRI, -1); atteso(await finche(P, '() => FM.nonLetti() === 0'), 'letti tutti')
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); T = {}
        for k in 'bc': T[k] = await persona(b, R, k)
        (B, eB), (C, eC) = (T[k] for k in 'bc'); await allinea(R, B, C, R)
        for P in (R, B, C): await pronto(P); await schermo(P, 402, 874, 62, 34)
        await scrive(C, [[f'p{i}', 200 - i, f'Messaggio di prova numero {i}'] for i in range(30)]); await allinea(B, R)

        # 1. «Chiama tutti» si vede intero senza scorrere
        await collega(b, R); await allinea(B, C); await attiva(B); await attiva(R); await allinea(R, B, C, R); await suonate()
        POSTO = "() => { const l = document.querySelector('.rapidi'), c = [...l.querySelectorAll('button')].find(x => x.innerText.includes('Chiama tutti')).getBoundingClientRect(), L = l.getBoundingClientRect(); return [l.scrollLeft, c.left >= L.left && c.right <= Math.min(L.right, innerWidth), c.height >= 44]; }"
        for m in ((402, 874, 62, 34), (390, 844, 47, 34), (393, 852, 59, 34)): await schermo(B, *m); await chat(B); v = await B.evaluate(POSTO); atteso(v == [0, True, True], f'{m[0]}×{m[1]}: «Chiama tutti» intero: {v}')
        await schermo(B, 402, 874, 62, 34)

        # 2. di traverso: due tocchi svelti nello stesso punto sul tasto che apre un modulo. Il modulo resta aperto e non parte niente; lo stesso chiudendolo
        finestre = []; [P.on('dialog', lambda d: finestre.append(d.message)) for P in (B, C, R)]
        async def doppi(P, chi, misure):
            for m in misure:
                await di_traverso(P, *m); await chat(P); prima = await P.evaluate(MIE)
                for a, titolo, ms in (('formChiama', 'Chiama tutti', 60), ('formChiama', 'Chiama tutti', 280), ('formProp', 'Proponi a tutta la famiglia', 130), ('formSond', 'Una domanda per tutti', 130)):
                    await due_tocchi(P, f'.rapidi [data-a={a}]', ms=ms); atteso(await P.evaluate(APERTO) == titolo and await P.evaluate(MIE) == prima and not finestre, f'{chi} {m[0]}×{m[1]}, due tocchi a {ms} ms su {a}: {await P.evaluate(APERTO)!r} {prima} {await P.evaluate(MIE)} {finestre}')
                    await P.evaluate(SUBITO_OK); await due_tocchi(P, '.prform [data-a=formChiudi]', ms=ms); atteso(await P.evaluate(APERTO) == '' and await P.evaluate(MIE) == prima, f'{chi} {m[0]}×{m[1]}, due tocchi a {ms} ms su Annulla: {await P.evaluate(APERTO)!r}'); await P.evaluate(SUBITO_OK)
        await asyncio.gather(doppi(B, 'app personale', ((844, 390, 21, 47), (874, 402, 21, 62))), doppi(C, 'app personale', ((667, 375, 0, 0),)), doppi(R, 'app di Marco', ((874, 402, 21, 62),)))
        # due tocchi più lenti (mezzo secondo), e «Annulla» toccato due volte sul bordo destro con qualcosa già scritto: lì sotto torna il tasto che manda
        await di_traverso(B, 844, 390, 21, 47); await chat(B); prima = await B.evaluate(MIE); await due_tocchi(B, '.rapidi [data-a=formChiama]', ms=480); atteso(await B.evaluate(APERTO) == 'Chiama tutti' and await B.evaluate(MIE) == prima, f'due tocchi a mezzo secondo: {await B.evaluate(APERTO)!r} {prima} {await B.evaluate(MIE)}'); await B.evaluate(SUBITO_OK); await B.tap('.prform [data-a=formChiudi]'); await B.evaluate(SUBITO_OK)
        await B.fill('#fmTxt', 'Una bozza'); await B.evaluate("() => document.activeElement.blur()"); await B.wait_for_timeout(100); await B.tap('.rapidi [data-a=formChiama]'); await B.evaluate(SUBITO_OK)
        for x in (.5, .97): await due_tocchi(B, '.prform [data-a=formChiudi]', x=x, ms=200); atteso(await B.evaluate(APERTO) == '' and await B.evaluate(MIE) == prima and await B.evaluate("() => document.querySelector('#fmTxt').value") == 'Una bozza', f'«Annulla» toccato due volte a {x}, con una bozza: {prima} {await B.evaluate(MIE)}'); await B.evaluate(SUBITO_OK); await B.tap('.rapidi [data-a=formChiama]'); await B.evaluate(SUBITO_OK)
        await B.tap('.prform [data-a=formChiudi]'); await B.evaluate(SUBITO_OK); await B.fill('#fmTxt', ''); await B.evaluate("() => document.activeElement.blur()")
        # chi sceglie davvero chiama: una volta passato l'attimo i tasti rispondono
        await B.locator('.rapidi [data-a=formChiama]').scroll_into_view_if_needed(); await B.tap('.rapidi [data-a=formChiama]'); await B.wait_for_timeout(750); prima = await B.evaluate(MIE); await B.tap('.prform [data-fch="2"]'); await B.tap('.prform [data-a=chiama]'); await B.wait_for_timeout(300)
        atteso((await B.evaluate(MIE))[0] == prima[0] + 1 and await B.evaluate("() => FM.messaggi().filter(m => m.ch).pop().ch") == 3, 'una scelta vera parte subito'); await B.evaluate("() => FM.sync()")
        for P in (B, C, R): await schermo(P, 402, 874, 62, 34); await chat(P); await P.evaluate(SCORRI, -1); await finche(P, "() => FM.nonLetti() === 0"); await altrove(P)

        # 3. la fascia nasce sopra ☰. Chi lo stava toccando apre il menu lo stesso, e la fascia resta finché non la si è letta; un attimo dopo la ✕ funziona
        for P, bot in ((B, '#menuBtn'), (R, '#fmRegia [data-a=menu], #fmMenuBtn')):
            await P.evaluate("""s => { const r = document.querySelector(s).getBoundingClientRect(); window._qui = [r.left + r.width / 2, r.top + r.height / 2]; window._preso = null;
              new MutationObserver((_, o) => { const f = document.querySelector('.fm-fascia'); if (!f) return; o.disconnect(); setTimeout(() => { const e = document.elementFromPoint(..._qui); _preso = !!e && !e.closest('.fm-fascia'); e.click(); }, 80); }).observe(document.body, { childList: true }); }""", bot)
            await C.evaluate(CHIAMA, 0); await allinea(P); atteso(await finche(P, "() => window._preso !== null") and await P.evaluate("() => _preso"), 'il tocco per ☰ passa'); await P.wait_for_timeout(500)
            atteso(await P.evaluate("() => !!document.elementFromPoint(..._qui).closest('.fm-fascia')"), 'la fascia copre ☰ (se no questa prova non dice niente)'); atteso(await P.evaluate(MENU) and 'È pronto in tavola!' in (await P.evaluate(FASCIA) or ''), f'il menu si è aperto, e la fascia è ancora lì: {await P.evaluate(MENU)} {await P.evaluate(FASCIA)}')
            await P.click('.fm-fascia [data-f=via]'); await P.wait_for_timeout(100); atteso(await P.evaluate(FASCIA) is None and await P.evaluate(MENU), 'la ✕ chiude la fascia, e solo quella'); await altrove(P)

        # 4. nei Messaggi. In fondo alla chat la chiamata la si legge lì: nessuna fascia, neanche per un momento
        await chat(B); await finche(B, "() => FM.nonLetti() === 0"); await B.evaluate("() => { window._viste = 0; new MutationObserver(l => l.forEach(x => x.addedNodes.forEach(n => { if (String(n.className).includes('fm-fascia')) _viste++; }))).observe(document.body, { childList: true }); }"); await C.evaluate(CHIAMA, 5); await allinea(B); atteso(await finche(B, "() => FM.nonLetti() === 0"), 'letta'); await B.wait_for_timeout(450); atteso(await B.evaluate("() => _viste") == 0, 'in fondo alla chat niente fascia')
        # se invece non la si ha davanti (fermi più su, o con «Come si usa» aperto) la fascia c'è, anche uscendo dai Messaggi. Un tocco porta alla chiamata
        await B.evaluate(SCORRI, 0); await B.wait_for_timeout(200); await C.evaluate(CHIAMA, 3); await allinea(B); atteso(await finche(B, FASCIA) and 'Venite un momento' in await B.evaluate(FASCIA), f'fermi più su nella chat la chiamata si vede: {await B.evaluate(FASCIA)}')
        await altrove(B); atteso('Venite un momento' in (await B.evaluate(FASCIA) or ''), 'e anche uscendo'); await B.wait_for_timeout(450); await B.click('.fm-fascia [data-f=apri]'); atteso(await finche(B, "() => FM.nonLetti() === 0 && !document.querySelector('.fm-fascia')") and bene(await B.evaluate(DOVE, 'Venite un momento')), f'un tocco porta alla chiamata: {await B.evaluate(DOVE, "Venite un momento")}')
        await B.evaluate(SCORRI, 0); await B.wait_for_timeout(200); await C.evaluate(CHIAMA, 4); await allinea(B); atteso(await finche(B, FASCIA), 'un\'altra chiamata, fermi più su'); await B.evaluate(SCORRI, -1); atteso(await finche(B, "() => FM.nonLetti() === 0 && !document.querySelector('.fm-fascia')"), 'arrivati a leggerla scorrendo, se ne va da sola')
        # la chiamata sta in mezzo a tanti messaggi ancora da leggere, prima e dopo: il tocco porta lì, non al primo da leggere
        await altrove(B); await manda(R, *[f'Prima {i}: un messaggio un po\' lungo, che nella chat prende due righe intere' for i in range(16)]); await allinea(R, C); await C.evaluate(CHIAMA, 2); frase, quale = await C.evaluate("() => { const m = FM.messaggi().filter(m => m.ch).pop(); return [m.x, `.thread .msg[data-mid='${m.id}']`]; }"); await allinea(R); await manda(R, *[f'Dopo {i}: un messaggio un po\' lungo, che nella chat prende due righe intere' for i in range(16)]); await allinea(R, B)
        atteso(await finche(B, FASCIA) and frase in await B.evaluate(FASCIA), f'tra tanti messaggi: {await B.evaluate(FASCIA)}'); await B.wait_for_timeout(450); await B.click('.fm-fascia [data-f=apri]'); await B.wait_for_timeout(500); atteso(await B.evaluate('() => FM.nonLetti()') > 0 and bene(await B.evaluate(DOVE, quale)), f'il tocco porta proprio alla chiamata: {await B.evaluate(DOVE, quale)}, da leggere {await B.evaluate("() => FM.nonLetti()")}')
        await B.wait_for_timeout(2800); await tutto(B)
        # arrivata, e uscendo subito, prima che la chat l'abbia fatta vedere: la fascia c'è già nell'altra pagina
        await B.evaluate(SCORRI, 0); await B.wait_for_timeout(200); await C.evaluate(CHIAMA, 0); ms = await B.evaluate("async () => { await FM.sync(); const t = performance.now(); (typeof apri === 'function' ? apri : vaiTab)('calendario'); return document.querySelector('.fm-fascia') ? performance.now() - t : -1; }"); atteso(0 <= ms < 250, f'uscendo subito dalla chat la fascia c\'è già: {ms}'); await chat(B); await B.evaluate(SCORRI, -1); await finche(B, "() => FM.nonLetti() === 0")
        await B.click('[data-a=usa]'); await B.wait_for_timeout(200); await C.evaluate(CHIAMA, 1); await allinea(B); atteso(await finche(B, FASCIA) and 'Si parte: tutti pronti!' in await B.evaluate(FASCIA), f'con «Come si usa» aperto si vede: {await B.evaluate(FASCIA)}')
        await B.wait_for_timeout(450); await B.click('.fm-fascia [data-f=apri]'); atteso(await finche(B, "() => FM.nonLetti() === 0 && !document.querySelector('.fm-fascia') && !document.querySelector('.chat').classList.contains('conguida')") and bene(await B.evaluate(DOVE, 'Si parte: tutti pronti!')), 'un tocco chiude la spiegazione e porta alla chiamata')

        # 5. senza rete il modulo dice quando parte; tornata la rete dice chi la sente subito. E chi non ha gli avvisi la trova aprendo l'app
        CHI = "() => document.querySelector('.prform [role=status]').innerText"
        await chat(C); await C.evaluate(SCORRI, -1); await C.click('.rapidi [data-a=formChiama]'); con = await C.evaluate(CHI); await C.wait_for_timeout(650); await C.click('.prform [data-a=formChiudi]'); await stacca(C); await C.evaluate("() => FM.sync()"); await C.wait_for_timeout(650); await C.click('.rapidi [data-a=formChiama]'); senza = await C.evaluate(CHI)
        atteso('sentono subito' in con and 'Bice' in con and 'Marco' in con and 'subito' not in senza and "quando torna la rete, con l'app aperta" in senza, f'con la rete: {con!r}; senza: {senza!r}'); await riattacca(C); await C.evaluate("() => FM.sync()"); await C.wait_for_timeout(200); atteso('sentono subito' in await C.evaluate(CHI), f'tornata la rete: {await C.evaluate(CHI)!r}')
        # con la tastiera: aperto il modulo e scelta una frase, il punto in cui si era non si perde
        await C.wait_for_timeout(650); await C.focus('.prform [data-fch="1"]'); await C.keyboard.press('Enter'); await C.wait_for_timeout(150); atteso(await C.evaluate("() => (document.activeElement.dataset || {}).fch") == '1', f'scelta con Invio, resta sulla frase: {await C.evaluate("() => document.activeElement.outerHTML.slice(0, 80)")}')
        await C.click('.prform [data-a=formChiudi]'); await C.wait_for_timeout(650); await C.focus('.rapidi [data-a=formChiama]'); await C.keyboard.press('Enter'); await C.wait_for_timeout(150); atteso(await C.evaluate("() => !!document.activeElement.closest('.prform')"), 'aperto con Invio, si è dentro il modulo')

        print('errori', eR, eB, eC); await b.close()
asyncio.run(main())
