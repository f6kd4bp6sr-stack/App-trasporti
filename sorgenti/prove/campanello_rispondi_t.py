"""Campanello · un invito cambiato dopo la risposta (2/1/2027), nelle app di famiglia e in quella di Marco.
- dove si risponde, nel Calendario e nei Messaggi, si legge che l'invito è cambiato e che cosa si era detto, e nessun tasto resta acceso: se no sembra già tutto a posto, e il numero sull'icona e la riga di Oggi
  non se ne vanno. Quello che si era scritto in «Porto io…» non si perde;
- in Oggi la risposta data viene prima del luogo, che può essere lungo: si legge sempre, anche su uno schermo piccolo;
- chi cambia una cena sa che a chi ha già risposto si chiede di nuovo."""
import os
for f in ('campana.py', 'leggibile.py'): exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f), encoding='utf-8').read())
FRA = "([g, o]) => FM.iso(new Date(Date.now() + g * 864e5)) + 'T' + o"
NUOVO = "async ([g, o, altro]) => { const d = new Date(Date.now() + g * 864e5), e = FM.nuovoEvento(Object.assign({ k: 'cena', q: FM.iso(d) + 'T' + o }, altro)); await FM.sync(); return e.id; }"
CAMBIA = "([k, altro]) => { const x = FM.mio().cene.find(x => x.id === k); FM.modificaEvento(k, Object.assign({}, x, altro)); return FM.sync(); }"
SCHEDA = """k => { const t = [...document.querySelectorAll('[data-rs=si]')].find(b => b.dataset.c === k && b.offsetHeight); if (!t) return null; const c = t.closest('.ev, .msg'), p = c.querySelector('[data-porto]');
  return { testo: c.innerText.replace(/\\s+/g, ' ').trim(), accesi: [...c.querySelectorAll('[data-rs].on')].map(x => x.innerText.trim()), porto: p ? p.value : null }; }"""
TOCCA_SI = "([k, s]) => [...document.querySelectorAll(`[data-rs=${s}]`)].find(b => b.dataset.c === k && b.offsetHeight).click()"
APERTI = "() => FM.invitiAperti().length"
NUMERO_APP = "() => window._pal.length ? window._pal[window._pal.length - 1] : null"
AVVISO = 'L\'invito è cambiato'
# la riga di Oggi: il pezzo di testo t sta tutto nelle righe che si vedono
LEGGIBILE = """([k, t]) => { const s = [...document.querySelectorAll('#fmArr .arr-r small')].find(x => x.textContent.includes(k)); if (!s) return null; const w = document.createTreeWalker(s, NodeFilter.SHOW_TEXT), R = s.getBoundingClientRect(); let n;
  while ((n = w.nextNode())) { const i = n.data.indexOf(t); if (i < 0) continue; const r = document.createRange(); r.setStart(n, i); r.setEnd(n, i + t.length); return [...r.getClientRects()].every(q => q.top >= R.top - 1 && q.bottom <= R.bottom + 1 && q.right <= R.right + 1); } return 'non c\\'è'; }"""
async def contrasto_vero(P, sel):
    """il contrasto di una scritta col fondo che ha davvero sotto, fotografato senza la scritta (i riquadri sono sfumati: il misuratore comune non ne vede il colore). Nascosta con una regola, che vale anche se intanto la pagina si ridisegna; per lo stesso motivo il riquadro del Calendario, che dentro non scorre, si rimette a posto"""
    r, c = await P.evaluate("s => { const e = document.querySelector(s); e.scrollIntoView({ block: 'center' }); const p = e.closest('.calp'); if (p) p.scrollTop = 0; const q = e.getBoundingClientRect(), c = getComputedStyle(e).color.match(/\\d+/g).map(Number), v = document.createElement('style'); v.id = '_via'; v.textContent = s + '{visibility:hidden!important}'; document.head.append(v); return [{ x: q.x, y: q.y, width: q.width, height: q.height }, c]; }", sel)
    im = _I.open(io.BytesIO(await P.screenshot(clip=r))).convert('RGB'); await P.evaluate("() => document.getElementById('_via').remove()"); return min(contrasto(c, x) for x in set(im.getdata()))
CHIARE = "() => +getComputedStyle(document.querySelector('.ev-tu, .pr-r.manca').closest('.fm')).color.match(/\\d+/)[0] > 128" # le scritte sono chiare: il tema scuro c'è davvero
async def calendario(P): await P.evaluate("() => { if (typeof apri === 'function') { apri('casa'); apri('calendario'); } else { document.querySelector('#fmTab [data-t=oggi]').click(); document.querySelector('#fmTab [data-t=calendario]').click(); } }"); await P.wait_for_timeout(350)
async def oggi(P): await P.evaluate("() => { if (typeof apri === 'function') { apri('imp'); apri('casa'); } else { document.querySelector('#fmTab [data-t=calendario]').click(); document.querySelector('#fmTab [data-t=oggi]').click(); } }"); await P.wait_for_timeout(350); await P.evaluate(TOGLI)
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c'); await allinea(R, B, C, R)
        for P in (R, B, C): await schermo(P, 402, 874, 62, 34); await altrove(P)
        await collega(b, R); await allinea(B, C); await attiva(B); await attiva(R); await allinea(R, B, C, R); DUE = (('Bice', B, 'si', 'Ci sono', 'Il dolce'), ('Marco', R, 'forse', 'Forse', ''))

        # 1. la cena è proposta dai Messaggi, così si risponde di qua e di là. Dopo la risposta il tasto è acceso e non c'è niente da ridire
        cena = await C.evaluate("async q => { const e = FM.proponi({ k: 'cena', q, d: 'da noi' }); await FM.sync(); return e.id; }", await C.evaluate(FRA, [5, '20:00'])); await allinea(B, R)
        for chi, P, s, detto, porto in DUE: await P.evaluate("([k, s, p]) => { FM.rispondiCena(k, s, p); return FM.sync(); }", [cena, s, porto])
        await allinea(C)
        for chi, P, s, detto, porto in DUE:
            for dove, va in (('Messaggi', chat), ('Calendario', calendario)): await va(P); v = await P.evaluate(SCHEDA, cena); atteso(v and [x[2:] for x in v['accesi']] == [detto] and AVVISO not in v['testo'], f'{chi}, {dove}, risposto: {v}')
        # cambia (qui solo la nota): si chiede di nuovo, e si vede
        for altro, dove, va in (({'x': 'Portate le sedie'}, 'Messaggi', chat), ({'q': await C.evaluate(FRA, [5, '21:00'])}, 'Calendario', calendario)):
            await C.evaluate(CAMBIA, [cena, altro]); await allinea(B, R)
            for chi, P, s, detto, porto in DUE:
                for dv, vv in (('Messaggi', chat), ('Calendario', calendario)):
                    await vv(P); v = await P.evaluate(SCHEDA, cena); atteso(v and v['accesi'] == [] and AVVISO in v['testo'] and f'avevi detto «{detto}»' in v['testo'], f'{chi}, {dv}, cambiata dopo la risposta: {v}'); atteso(dv == 'Messaggi' or s != 'si' or v['porto'] == porto, f'{chi}, {dv}: «Porto io…» è ancora scritto: {v}')
                    era = await P.evaluate("() => document.documentElement.getAttribute('data-tema')")
                    for tema, scelto in (('light', None), ('dark', None), ('light', 'scuro')) if dove == 'Messaggi' else (): # la riga che dice che cosa fare si legge anche al buio, sia col tema del telefono sia con quello scelto nell'app
                        await P.emulate_media(color_scheme=tema); await P.wait_for_timeout(100); await P.evaluate("t => t && document.documentElement.setAttribute('data-tema', t)", scelto); await P.wait_for_timeout(150); x = await contrasto_vero(P, '.pr-r.manca' if dv == 'Messaggi' else '.ev-tu'); come = f'{chi}, {dv}, telefono {tema}, scelto {scelto}'
                        atteso(await P.evaluate(CHIARE) is (tema == 'dark' or scelto == 'scuro'), f'{come}: il tema è quello giusto'); atteso(x >= 4.5, f'{come}: la riga si legge: {x:.2f}')
                    await P.emulate_media(color_scheme='light'); await P.evaluate("t => t ? document.documentElement.setAttribute('data-tema', t) : document.documentElement.removeAttribute('data-tema')", era)
                atteso(await P.evaluate(APERTI) == 1, f'{chi}: aspetta una risposta')
                # si risponde, una volta di qua e una di là: il tasto si accende, la frase se ne va, non aspetta più niente e quello che si porta resta
                await va(P); await P.evaluate(TOCCA_SI, [cena, s]); await P.wait_for_timeout(250); v = await P.evaluate(SCHEDA, cena); p = await P.evaluate("k => FM.mio().rsvp[k].p", cena)
                atteso(v and [x[2:] for x in v['accesi']] == [detto] and AVVISO not in v['testo'] and await P.evaluate(APERTI) == 0 and p == porto, f'{chi}, risposto di nuovo dai {dove}: {v} porta {p!r}'); await P.evaluate('() => FM.sync()')
            atteso(await B.evaluate(NUMERO_APP) in (0, 1) and await B.evaluate('() => FM.nonLetti()') == await B.evaluate(NUMERO_APP), f'nel numero resta solo quello che c\'è da leggere: {await B.evaluate(NUMERO_APP)}'); await allinea(C)
        # chi l'ha messa ha la sua risposta, e resta: a lui non si chiede niente
        for dove, va in (('Messaggi', chat), ('Calendario', calendario)): await va(C); v = await C.evaluate(SCHEDA, cena); atteso(v and [x[2:] for x in v['accesi']] == ['Ci sono'] and AVVISO not in v['testo'], f'chi l\'ha messa, {dove}: {v}')
        # una cena già cominciata non aspetta più risposte: resta scritto quello che si era detto
        await C.evaluate(CAMBIA, [cena, {'q': await C.evaluate("() => { const d = new Date(Date.now() - 40 * 6e4); return FM.iso(d) + 'T' + String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0'); }")}]); await allinea(B, R)
        for chi, P, s, detto, porto in DUE: await calendario(P); v = await P.evaluate(SCHEDA, cena); atteso(v and [x[2:] for x in v['accesi']] == [detto] and AVVISO not in v['testo'], f'{chi}, cominciata da mezz\'ora: {v}')

        # 2. in Oggi la risposta data si legge anche con un luogo lungo ottanta lettere
        luogo = 'Trattoria della Collina, via del Castello Vecchio 127, ingresso dal cortile, sala'; due = await C.evaluate(NUOVO, [6, '20:00', {'n': 'Cena di prova', 'd': luogo[:80], 'per': 'tutti'}]); await allinea(B, R)
        for chi, P, s, detto, porto in DUE: await P.evaluate("([k, s]) => { FM.rispondiCena(k, s, ''); return FM.sync(); }", [due, s])
        await allinea(C); await C.evaluate(CAMBIA, [due, {'x': 'Una nota in più'}]); await allinea(B, R)
        for chi, P, s, detto, porto in DUE:
            for m in ((402, 874, 62, 34), (390, 844, 47, 34), (320, 568, 20, 0)):
                await schermo(P, *m); await oggi(P); v = await P.evaluate(LEGGIBILE, ['cambiato', f'avevi detto «{detto}»']); q = await P.evaluate("g => FM.quandoBreve(FM.iso(new Date(Date.now() + g * 864e5)) + 'T20:00')", 6); w = await P.evaluate(LEGGIBILE, ['cambiato', q]); atteso(v is True and w is True, f'{chi}, {m[0]} punti: si leggono la data ({w}) e la risposta data ({v}): {await P.evaluate("() => document.querySelector(`#fmArr .arr-r small`).innerText")}')
            testo = await P.evaluate("() => [...document.querySelectorAll('#fmArr .arr-r small')].find(x => x.textContent.includes('cambiato')).textContent"); atteso('cambiato: ' not in testo and testo.index('avevi detto') < testo.index('Trattoria'), f'{chi}: cambiata la nota, non dice che è cambiata la data: {testo}'); await schermo(P, 402, 874, 62, 34)

        # 3. chi la cambia lo sa prima; per un appuntamento senza risposte non si promette niente
        visita = await C.evaluate(NUOVO, [7, '9:00'.zfill(5), {'n': 'Visita di prova', 'k': 'visita', 'per': 'tutti'}])
        for k, c_e in ((due, True), (visita, False)):
            await calendario(C); await C.evaluate("k => [...document.querySelectorAll('[data-modev]')].find(b => b.dataset.modev === k).click()", k); await C.wait_for_timeout(300); t = await C.evaluate("() => [...document.querySelectorAll('.calpg p.q')].map(x => x.innerText).find(x => x.includes('Stai cambiando'))"); atteso(t and ('si chiede di nuovo' in t) is c_e and ('risposte' in t) is c_e, f'{"cena" if c_e else "visita"}: {t}'); await C.evaluate("() => document.querySelector('[data-a=nomod]').click()")
        print('errori', eR, eB, eC); await b.close()
asyncio.run(main())
