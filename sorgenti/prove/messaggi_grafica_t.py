import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chat.py'), encoding='utf-8').read())
"""Messaggi, la grafica della pagina (26/12/2026). In alto si legge a chi si scrive: «A tutti» accanto ai tondi, sulla stessa riga. I fumetti si staccano dal foglio
(ombra leggera al chiaro, filo chiaro al buio) e il primo di ogni gruppo ha l'angolo stretto verso chi scrive. La riga dei tasti rapidi sfuma sul bordo destro invece
di tagliare un tasto a metà, e in fondo alla riga l'ultimo tasto si vede intero. Il tasto per tornare in fondo è colorato solo quando sotto ci sono messaggi nuovi.
La fascia della casella arriva fino alla barra in basso: in mezzo non passa più una striscia di chat."""
LUNGHI = {'a': 'Annamaria', 'b': 'Benedetta', 'c': 'Costantino', 'd': 'Domenico', 'e': 'Elisabetta', 'f': 'Francesco'}
# gli altri ci sono già tutti (senza far entrare sette telefoni), e hanno già scritto: due gruppi degli altri e uno mio
CI_SONO = "() => { const t = FM.tutti(); FM.CODICI.forEach(k => { if (k !== FM.io()) t[k] = Object.assign({ msgs: [], lett: {} }, t[k]); }); }"
CONV = """() => { const t = FM.tutti(), ora = Date.now(), io = FM.io(), M = { [io === 'r' ? 'd' : 'r']: [['g-1', 50, 'Alle 13, porto la griglia'], ['g-2', 49, 'Se fa freddo mangiamo dentro']],
  c: [['g-3', 40, 'Per me va bene'], ['g-4', 39, 'A che ora?'], ['g-5', 38, 'Porto il dolce']], [io]: [['g-6', 30, 'Perfetto'], ['g-7', 29, 'A dopo']] };
  for (const k in M) { const v = M[k].map(([id, min, x]) => ({ id, t: ora - min * 60000, a: 'tutti', x })), d = k === io ? FM.mio() : (t[k] = Object.assign({ lett: {} }, t[k])); d.msgs = v; } }"""
TESTATA = """() => { const q = s => document.querySelector(s), r = e => { if (!e || !e.offsetWidth) return null; const b = e.getBoundingClientRect(); return { su: b.top, giu: b.bottom, da: b.left, a: b.right }; }, a = q('.chat-h .ch-a');
  return { a: r(a), dice: a ? a.innerText.trim() : '', px: a ? parseFloat(getComputedStyle(a).fontSize) : 0, tondi: [...document.querySelectorAll('.ch-chi > *')].map(r), usa: r(q('[data-a=usa]')), voce: (q('.ch-chi') || { getAttribute() {} }).getAttribute('aria-label') || '', riga: r(q('.chat-t')), testo: q('.chat-t').innerText }; }"""
FUMETTI = """() => [...document.querySelectorAll('.thread .msg')].map(m => { const s = getComputedStyle(m), px = k => Math.round(parseFloat(s[k]) * 10) / 10; return { id: m.dataset.mid, mio: m.classList.contains('me'), capo: m.classList.contains('capo'),
  speciale: m.classList.contains('riga') || m.classList.contains('carta'), ss: px('borderTopLeftRadius'), sd: px('borderTopRightRadius'), gs: px('borderBottomLeftRadius'), gd: px('borderBottomRightRadius'), ombra: s.boxShadow, filo: s.borderTopColor }; })"""
RIGA = """fine => { const e = document.querySelector('.rapidi'); if (fine) e.scrollLeft = 1e5; const s = getComputedStyle(e), r = e.getBoundingClientRect(), bb = [...e.querySelectorAll('button')].map(b => { const x = b.getBoundingClientRect(); return [Math.round(x.left - r.left), Math.round(r.right - x.right)]; });
  return { maschera: s.maskImage && s.maskImage !== 'none' ? s.maskImage : s.webkitMaskImage || '', scorre: e.scrollWidth - e.clientWidth, tasti: bb }; }"""
# una chat lunga di un altro, tutta da leggere
LUNGA = """() => { const t = FM.tutti(), ora = Date.now(); t.c = Object.assign({ lett: {} }, t.c); t.c.msgs = Array.from({ length: 60 }, (_, i) => ({ id: 'g-l' + i, t: ora - (70 - i) * 60000, a: 'tutti', x: 'Messaggio numero ' + (i + 1) }));
  FM.mio().msgs = [{ id: 'g-mio', t: ora - 80 * 60000, a: 'tutti', x: 'Ci sono' }]; FM.mio().lett = {}; if (FM.io() !== 'r') t.r = Object.assign({}, t.r, { moduliT: {} }); /* «da leggere» si conta da quando Regia ha dato i Messaggi: qui da sempre */ Object.keys(localStorage).filter(k => /-(letti|vistiM)$/.test(k)).forEach(k => localStorage.removeItem(k)); }"""
TASTO_GIU = """() => { const lum = c => { const v = c.match(/[\\d.]+/g).slice(0, 3).map(Number).map(x => { x /= /^color/.test(c) ? 1 : 255; return x <= .03928 ? x / 12.92 : Math.pow((x + .055) / 1.055, 2.4); }); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
  const g = document.querySelector('.ch-giu [data-a=giu]'), me = document.querySelector('.thread .msg.me'); if (!g || !g.offsetHeight) return null; const s = getComputedStyle(g), r = g.getBoundingClientRect(), a = lum(s.color), b = lum(s.backgroundColor);
  return { dice: g.innerText.replace(/\\s+/g, ' ').trim(), fondo: s.backgroundColor, disegno: s.backgroundImage, mio: me ? getComputedStyle(me).backgroundColor : '', w: Math.round(r.width), h: Math.round(r.height), con: Math.round((Math.max(a, b) + .05) / (Math.min(a, b) + .05) * 10) / 10, ombra: s.boxShadow }; }"""
SU = "() => { const S = document.querySelector('.thread').closest('#fmRegia') || document.scrollingElement; S.scrollTop = 0; }"
FONDO = "() => { const S = document.querySelector('.thread').closest('#fmRegia') || document.scrollingElement; S.scrollTop = S.scrollHeight; }" # scorsa fino in fondo, tutta la chat risulta letta
# che cosa c'è, punto per punto, nella striscia tra i comandi (casella e tasto) e la barra in basso: deve essere la fascia della casella o la barra, mai la chat
STRISCIA = """() => { const r = e => e.getBoundingClientRect(), k = r(document.querySelector('.compose2 .compose')), n = r(document.querySelector('nav:not([hidden]), #fmTab')), t = r(document.querySelector('.thread')), fuori = new Set(); let punti = 0;
  for (let y = Math.ceil(k.bottom) + 1; y < n.top - .5; y += 1) for (let x = t.left + 2; x < t.right - 2; x += 12) { /* nella colonna dei messaggi: sull'iPad ai lati non c'è niente da coprire */ punti++; const e = document.elementFromPoint(x, y); if (!e || !e.closest('.compose2, nav, #fmTab')) fuori.add(e ? (e.className || e.tagName).toString().slice(0, 24) : 'niente'); }
  return { alta: Math.round(n.top - k.bottom), punti, fuori: [...fuori] }; }"""
def sfuma(m):
    """quanti pixel prende la sfumatura sul bordo destro (0 se non c'è)"""
    x = re.search(r'calc\(100% - (\d+(?:\.\d+)?)px\)', m or ''); return float(x.group(1)) if x and 'gradient' in m else 0
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b, nomi=LUNGHI)
        # 0. finché nessuno è entrato Marco è solo: la pagina lo dice, e non c'è scritto «A tutti»
        await R.evaluate("() => { 'abcdef'.split('').forEach(k => FM.assegnaModuli(k, ['messaggi'])); return FM.sync(); }"); await chat(R); g = await R.evaluate(TESTATA); atteso('solo tu' in g['testo'] and not g['a'], f'da soli niente «A tutti»: {g["testo"]!r} {g["a"]}')
        B, eB = await persona(b, R, 'b'); await allinea(B, R)
        # da qui in poi niente sincronizzazioni, e sono sempre le 15 (a cavallo della mezzanotte due messaggi vicini starebbero in due giorni, cioè in due gruppi)
        for P in (B, R): await P.clock.set_fixed_time(datetime.datetime.fromtimestamp(await P.evaluate("() => new Date().setHours(15, 0, 0, 0)") / 1000)); await P.route('https://api.github.com/**', lambda r: r.abort()); await P.evaluate("() => { FM.sync = () => Promise.resolve(); }"); await P.evaluate(CI_SONO)

        # 1. la testata: «A tutti» accanto ai tondi, sulla stessa riga, su ogni telefono di famiglia coi suoi bordi e sugli iPad
        IPAD = {'iPad': (834, 1210, 24, 20), 'iPad di traverso': (1210, 834, 24, 20)}
        for nome, P, m in [(k, B, v) for k, v in TELEFONI.items()] + [('Marco', R, TELEFONI['telefono a'])] + [('Marco ' + k, R, v) for k, v in IPAD.items()]:
            await schermo(P, *m); await chat(P); g = await P.evaluate(TESTATA); a, t, io = g['a'], g['tondi'], 'b' if P is B else 'r'
            print(f"{nome:22} «{g['dice']}» {a and [round(a['da']), round(a['a'])]} · tondi {[round(x['da']) for x in t if x]} · ? {g['usa'] and round(g['usa']['da'])} · riga {round(g['riga']['giu'] - g['riga']['su'], 1)}")
            atteso(a and g['dice'] == 'A tutti' and g['px'] >= 14, f'{nome}: in alto c\'è scritto a chi si scrive: {g["dice"]!r} {g["px"]}')
            atteso(a and len(t) == 6 and all(t) and 4 <= t[0]['da'] - a['a'] <= 14 and abs((a['su'] + a['giu']) - (t[0]['su'] + t[0]['giu'])) <= 4, f'{nome}: «A tutti» sta subito prima dei tondi, alla stessa altezza: {a} {t[:1]}')
            atteso(len(t) == 6 and all(t) and all(x['a'] - x['da'] >= 30 for x in t) and all(p['a'] <= q['da'] + .5 for p, q in zip(t, t[1:])) and t[-1]['a'] <= g['usa']['da'], f'{nome}: i tondi restano interi e prima del «?»: {t}')
            atteso(g['riga']['giu'] - g['riga']['su'] <= 54, f'{nome}: sempre una riga sola: {g["riga"]}')
            atteso(g['voce'].startswith('Scrivi a tutti: ') and all((LUNGHI[k] in g['voce']) == (k != io) for k in LUNGHI) and ('Marco' in g['voce']) == (io == 'b'), f'{nome}: VoiceOver legge a chi si scrive: {g["voce"]!r}')
        # telefono piccolo: non c'è posto, restano i tondi come prima; lo stesso con la spiegazione aperta, dove serve posto per «Torna ai messaggi»
        await schermo(B, 320, 568); await chat(B); g = await B.evaluate(TESTATA); atteso(not g['a'] and len(g['tondi']) == 6 and g['tondi'][-1]['a'] <= g['usa']['da'] + 1, f'telefono piccolo: solo i tondi, interi nella riga: {g["a"]} {g["tondi"][-1:]} {g["usa"]}')
        await schermo(B, *TELEFONI['telefono b']); await chat(B); await B.click('[data-a=usa]'); await B.wait_for_timeout(250); g = await B.evaluate(TESTATA); atteso(not g['a'] and 'Torna ai messaggi' in g['testo'], f'con la spiegazione aperta «A tutti» lascia il posto: {g["a"]} {g["testo"]!r}'); await B.click('[data-a=usa]'); await B.wait_for_timeout(200)

        # 2. i fumetti: il primo di ogni gruppo ha l'angolo stretto verso chi scrive, gli altri no; al chiaro un'ombra leggera, al buio un filo chiaro
        for nome, P in (('Family', B), ('Marco', R)):
            await schermo(P, *TELEFONI['telefono a']); await P.evaluate(CONV)
            for tema in ('light', 'dark'):
                await P.emulate_media(color_scheme=tema); await chat(P); await P.wait_for_timeout(250); f = [x for x in await P.evaluate(FUMETTI) if not x['speciale']]; capi = [x for x in f if x['capo']]; resto = [x for x in f if not x['capo']]
                if tema == 'light': print(f"{nome:8} fumetti {[(x['id'], x['ss'], x['sd']) for x in f]}")
                atteso(len(capi) == 3 and len(resto) == 4, f'{nome} {tema}: tre gruppi, sette fumetti: {[x["id"] for x in capi]} {[x["id"] for x in resto]}')
                atteso(all((x['sd'] if x['mio'] else x['ss']) <= 6 and (x['ss'] if x['mio'] else x['sd']) >= 12 and x['gs'] >= 12 and x['gd'] >= 12 for x in capi), f'{nome} {tema}: il primo del gruppo ha l\'angolo stretto verso chi scrive: {[(x["id"], x["ss"], x["sd"], x["gs"], x["gd"]) for x in capi]}')
                atteso(all(x['ss'] == x['sd'] == x['gs'] == x['gd'] >= 12 for x in resto), f'{nome} {tema}: gli altri fumetti hanno gli angoli tutti uguali: {[(x["id"], x["ss"], x["sd"], x["gs"], x["gd"]) for x in resto]}')
                if tema == 'light': atteso(all(x['ombra'] != 'none' for x in f), f'{nome}: al chiaro ogni fumetto ha la sua ombra: {[(x["id"], x["ombra"]) for x in f if x["ombra"] == "none"]}')
                else: atteso(all(not re.search(r'rgba\([^)]*, 0\)$', x['filo']) for x in f if not x['mio']), f'{nome}: al buio i fumetti degli altri hanno un filo chiaro: {[(x["id"], x["filo"]) for x in f if not x["mio"]]}')
            await P.emulate_media(color_scheme='light'); await chat(P)
        # toccato un fumetto, il bordo che lo segna si vede ancora (non lo copre l'ombra nuova)
        await B.locator('.thread .msg[data-mid]').first.click(position={'x': 20, 'y': 8}); await B.wait_for_timeout(300); f = await B.evaluate(FUMETTI); s = [x for x in f if x['ombra'] != f[-1]['ombra']]
        atteso(len(s) == 1 and ' 0px 0px 0px 2px' in ' ' + s[0]['ombra'], f'il fumetto toccato resta segnato: {[(x["id"], x["ombra"]) for x in s]}'); await B.locator('.thread .msg[data-mid]').first.click(position={'x': 20, 'y': 8}); await B.wait_for_timeout(200)

        # 3. la riga dei tasti rapidi: sfuma a destra, il primo tasto si vede intero; scorsa fino in fondo, l'ultimo tasto si vede intero, fuori dalla sfumatura
        for nome, P, m in [(k, B, v) for k, v in TELEFONI.items()] + [('Marco', R, TELEFONI['telefono a'])] + [('Marco iPad', R, IPAD['iPad'])]:
            await schermo(P, *m); await chat(P); g = await P.evaluate(RIGA, False); n = sfuma(g['maschera']); print(f"{nome:22} sfuma {n} px · scorre {g['scorre']} · tasti {len(g['tasti'])}")
            atteso(12 <= n <= 32, f'{nome}: la riga sfuma sul bordo destro, per poco: {g["maschera"]!r}'); atteso(g['tasti'] and g['tasti'][0][0] >= 0, f'{nome}: il primo tasto si vede intero: {g["tasti"][:1]}')
            if 'iPad' not in nome: atteso(g['scorre'] > 0 and g['tasti'][-1][1] < 0, f'{nome}: sul telefono la riga scorre: {g["scorre"]} {g["tasti"][-1:]}')
            g = await P.evaluate(RIGA, True); atteso(n and g['tasti'][-1][1] >= n, f'{nome}: in fondo alla riga l\'ultimo tasto è fuori dalla sfumatura: {g["tasti"][-1:]} (sfuma {n})')

        # 4. il tasto per tornare in fondo: con messaggi nuovi sotto è colorato e li conta; senza novità è chiaro, discreto, e la freccia si legge
        for nome, P in (('Family', B), ('Marco', R)):
            await schermo(P, *TELEFONI['telefono a'])
            for tema in ('light', 'dark'):
                await P.emulate_media(color_scheme=tema); await P.evaluate(LUNGA); await chat(P); await P.wait_for_timeout(400); n = await P.evaluate(TASTO_GIU)
                atteso(n and 'nuov' in n['dice'] and n['w'] >= 44 and n['h'] >= 44, f'{nome} {tema}: sotto ci sono messaggi nuovi, il tasto li conta: {n}')
                for _ in range(4): # se proprio in quell'attimo finisce un controllo, la pagina si ridisegna e torna ai nuovi: si scorre di nuovo, come farebbe chi legge
                    await P.evaluate(FONDO)
                    if await finche(P, "() => FM.nonLetti() === 0", None, 1200): break
                await P.evaluate(SU); await P.wait_for_timeout(500); g = await P.evaluate(TASTO_GIU); print(f"{nome:8} {tema:5} nuovi {n and (n['fondo'], n['con'])} · senza {g and (g['dice'], g['fondo'], g['con'])}")
                atteso(g and g['dice'] == '↓' and g['w'] >= 44 and g['h'] >= 44, f'{nome} {tema}: letto tutto e tornati su, resta il tasto per andare in fondo: {g}')
                atteso(g and n and g['fondo'] != n['fondo'] and g['fondo'] != g['mio'] and g['disegno'] == 'none' and g['con'] >= 4.5 and g['ombra'] != 'none', f'{nome} {tema}: senza novità il tasto è chiaro e discreto, e la freccia si legge: {g}')
            await P.emulate_media(color_scheme='light')

        # 5. coi bordi veri dell'iPhone, tra la casella e la barra in basso non spunta la chat (prima passava una striscia di messaggi), e i comandi restano dov'erano
        for nome, P, m in [(k, B, v) for k, v in TELEFONI.items()] + [('Marco', R, TELEFONI['telefono a'])] + [('Marco ' + k, R, v) for k, v in IPAD.items()]:
            await schermo(P, *m); await chat(P); await P.evaluate(SU); await P.wait_for_timeout(300); g = await P.evaluate(STRISCIA); print(f"{nome:22} tra i comandi e la barra {g['alta']} px · punti {g['punti']} · fuori {g['fuori']}")
            atteso(not g['fuori'] and 0 <= g['alta'] <= 18, f'{nome}: tra la casella e la barra non si vede la chat: {g}')
        print('errori', [e for e in eR + eB if 'fetch' not in e]); await b.close()
asyncio.run(main())
