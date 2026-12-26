import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chat.py'), encoding='utf-8').read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'leggibile.py'), encoding='utf-8').read())
"""Messaggi, la pagina sugli iPhone di famiglia, coi bordi veri e con tutti e sette dentro: in alto una riga sola, i tondi di chi legge e il «?»; con la chat ancora vuota
un riquadro piccolo al centro e la casella, senza spiegazioni che si aprono da sole e senza niente che finisce sotto la casella."""
LUNGHI = {'a': 'Annamaria', 'b': 'Benedetta', 'c': 'Costantino', 'd': 'Domenico', 'e': 'Elisabetta', 'f': 'Francesco'}
FOTO = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=='
# gli altri ci sono già tutti (senza far entrare sette telefoni): ognuno col suo spazio ancora vuoto
CI_SONO = "() => { const t = FM.tutti(); FM.CODICI.forEach(k => { if (k !== FM.io()) t[k] = Object.assign({ msgs: [], lett: {} }, t[k]); }); }"
PAGINA = """() => { const q = s => document.querySelector(s), n = x => Math.round(x * 10) / 10, r = e => { if (!e || !e.offsetHeight) return null; const x = e.getBoundingClientRect(); return { su: n(x.top), giu: n(x.bottom), da: n(x.left), a: n(x.right) }; }, S = q('.chat').closest('#fmRegia') || document.scrollingElement;
  return { riga: r(q('.chat-t')), tondi: [...document.querySelectorAll('.ch-chi > *')].map(e => Object.assign({ x: e.innerText, foto: /url\\(/.test(getComputedStyle(e).backgroundImage), copre: (() => { const b = e.getBoundingClientRect(); return e.contains(document.elementFromPoint((b.left + b.right) / 2, (b.top + b.bottom) / 2)); })() }, r(e))),
    chi: (q('.ch-chi') || { getAttribute() {} }).getAttribute('aria-label') || '', usa: r(q('[data-a=usa]')), dice: q('[data-a=usa]').innerText.replace(/\\s+/g, ' ').trim(), largo: q('[data-a=usa] span') ? q('[data-a=usa] span').offsetWidth : 0, vuota: r(q('.ch-vuota')), testo: (q('.ch-vuota') || {}).innerText || '',
    disegno: !!q('.gd'), casella: r(q('.compose2')), campo: r(q('.compose2 .compose')), barra: r(q('nav:not([hidden]), #fmTab')), scorre: S.scrollHeight - S.clientHeight }; }"""
CONTRASTI = "() => { const lum = c => { const v = c.match(/[\\d.]+/g).slice(0, 3).map(Number).map(x => { x /= /^color/.test(c) ? 1 : 255; return x <= .03928 ? x / 12.92 : Math.pow((x + .055) / 1.055, 2.4); }); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; }; return [...document.querySelectorAll('.ch-chi > *')].map(e => { const s = getComputedStyle(e), a = lum(s.color), b = lum(s.backgroundColor); return Math.round((Math.max(a, b) + .05) / (Math.min(a, b) + .05) * 10) / 10; }); }"
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b, nomi=LUNGHI)
        # 1. dato il modulo, finché nessuno ha aperto la sua app: Marco è solo, e la pagina lo dice
        await R.evaluate("() => { 'abcdef'.split('').forEach(k => FM.assegnaModuli(k, ['messaggi'])); return FM.sync(); }"); await chat(R); t = await R.inner_text('.chat-t'); atteso('solo tu' in t, f'nessuno è ancora entrato: {t!r}')
        B, eB = await persona(b, R, 'b'); await allinea(B, R)
        for P in (B, R): await P.route('https://api.github.com/**', lambda r: r.abort()); await P.evaluate("() => { FM.sync = () => Promise.resolve(); }"); await P.evaluate(CI_SONO)

        # 2. chat vuota, su ogni telefono di famiglia coi suoi bordi, e sugli iPad
        IPAD = {'iPad': (834, 1210, 24, 20), 'iPad di traverso': (1210, 834, 24, 20)}
        for nome, P, m in [(k, B, v) for k, v in TELEFONI.items()] + [('Marco', R, TELEFONI['telefono a'])] + [('Marco ' + k, R, v) for k, v in IPAD.items()]:
            await schermo(P, *m); await chat(P); g = await P.evaluate(PAGINA); v, c, io = g['vuota'], g['casella'], 'b' if P is B else 'r'
            print(f"{nome:22} riga {g['riga']} · tondi {''.join(x['x'] for x in g['tondi'])} · ? {g['usa']} · vuota {v} · casella {c} · barra {g['barra']['su']}")
            atteso(not g['disegno'], f'{nome}: chat vuota, nessuna spiegazione si apre da sola')
            atteso(v and 'Ancora nessun messaggio' in g['testo'] and len(g['testo']) < 90 and v['giu'] - v['su'] <= 150, f'{nome}: il riquadro è piccolo: {v} {g["testo"]!r}')
            atteso(v and v['su'] >= g['riga']['giu'] and v['giu'] <= c['su'], f'{nome}: il riquadro non finisce sotto niente: {v}'); atteso(v and abs((v['su'] + v['giu']) - (g['riga']['giu'] + c['su'])) <= 40, f'{nome}: sta al centro: {v}')
            atteso(g['campo'] and 0 <= g['barra']['su'] - g['campo']['giu'] <= 18 and g['scorre'] <= 2, f'{nome}: casella sopra la barra e pagina ferma: {g["campo"]} {g["barra"]["su"]} {g["scorre"]}'); atteso(c['giu'] >= g['barra']['su'], f'{nome}: la fascia della casella arriva fino alla barra (in mezzo non spunta la chat): {c["giu"]} {g["barra"]["su"]}')
            t = g['tondi']; atteso(g['riga']['giu'] - g['riga']['su'] <= 54, f'{nome}: in alto una riga sola: {g["riga"]}')
            atteso(''.join(x['x'] for x in t) == ('MACDEF' if io == 'b' else 'ABCDEF'), f'{nome}: un tondo per ogni altra persona: {[x["x"] for x in t]}')
            atteso(all(x['a'] - x['da'] >= 30 and abs((x['a'] - x['da']) - (x['giu'] - x['su'])) <= .5 and x['copre'] for x in t) and all(p['a'] <= q['da'] + .5 for p, q in zip(t, t[1:])) and t and t[-1]['a'] <= g['usa']['da'], f'{nome}: i tondi si vedono interi: {t}')
            atteso(all((LUNGHI[k] in g['chi']) == (k != io) for k in LUNGHI) and ('Marco' in g['chi']) == (io == 'b'), f'{nome}: VoiceOver legge i nomi: {g["chi"]!r}')
            u = g['usa']; atteso(u['a'] - u['da'] >= 44 and u['giu'] - u['su'] >= 44 and u['a'] - u['da'] <= 52 and g['largo'] <= 1 and await P.get_by_role('button', name='Come si usa').count() == 1, f'{nome}: il tasto è solo «?», comodo, e VoiceOver lo legge: {u} {g["dice"]!r}')
        # telefono piccolo col testo molto grande: i tondi si stringono, ma restano nella riga e non finiscono sotto il «?»
        await schermo(B, 320, 568); await B.evaluate("() => { document.body.style.zoom = '1.25'; }"); await chat(B); g = await B.evaluate(PAGINA); t, lato = g['tondi'], await B.evaluate(CHK); atteso(len(t) == 6 and t[0]['da'] >= g['riga']['da'] and t[-1]['a'] <= g['usa']['da'] + 1, f'piccolo e molto grande: i tondi stanno tra il bordo e il «?»: {[(x["da"], x["a"]) for x in t]} {g["usa"]}'); atteso(not lato and g['vuota']['giu'] <= g['casella']['su'] + 1, f'piccolo e molto grande: niente esce di lato e niente è coperto: {lato} {g["vuota"]} {g["casella"]}'); await B.evaluate("() => { document.body.style.zoom = '1'; }")

        # 3. si legge tutto, al chiaro e al buio; chi ha messo una foto si vede con la foto
        for nome, P in (('Family', B), ('Marco', R)):
            await schermo(P, *TELEFONI['telefono a'])
            for tema in ('light', 'dark'):
                await P.emulate_media(color_scheme=tema); await chat(P); await P.wait_for_timeout(300); mis, male = await leggibile(P, radici=('.chat',)); atteso(mis >= 6 and not male, f'{nome} {tema}: ogni scritta si legge (misurate {mis}): {male[:4]}'); c = await P.evaluate(CONTRASTI); atteso(len(c) == 6 and min(c) >= 4.5, f'{nome} {tema}: le iniziali nei tondi si leggono: {c}')
            await P.emulate_media(color_scheme='light')
        await B.evaluate("f => { const t = FM.tutti(); t.c.prof = Object.assign({}, t.c.prof, { foto: f }); }", FOTO); await chat(B); t = (await B.evaluate(PAGINA))['tondi']; atteso([x['foto'] for x in t] == [False, False, True, False, False, False] and t[2]['x'] == '', f'la foto al posto dell\'iniziale: {t}')

        # 4. dal «?» si apre la spiegazione e si torna alla chat vuota; scritto il primo messaggio il riquadro lascia il posto alla chat
        await B.click('[data-a=usa]'); await B.wait_for_timeout(200); g = await B.evaluate(PAGINA); atteso(g['disegno'] and not g['casella'] and 'Torna ai messaggi' in g['dice'] and g['largo'] > 60, f'«?» apre la spiegazione al posto della chat: {g["dice"]!r}')
        await B.click('[data-a=usa]'); await B.wait_for_timeout(200); g = await B.evaluate(PAGINA); atteso(not g['disegno'] and g['vuota'] and g['casella'], 'e si torna alla chat vuota')
        await B.fill('#fmTxt', 'Eccomi'); await B.click('[data-a=invia]'); await B.wait_for_timeout(300); g = await B.evaluate(PAGINA); atteso(not g['vuota'] and 'Eccomi' in await B.inner_text('.thread'), 'scritto il primo messaggio il riquadro non c\'è più')
        # 5. «Proponi» con la chat vuota: il modulo ha tutto lo spazio che gli serve e non copre il riquadro
        await R.click('[data-a=formProp]'); await R.wait_for_timeout(200); g = await R.evaluate(PAGINA); atteso(await R.locator('#fmPq').is_visible() and (not g['vuota'] or g['vuota']['giu'] <= g['casella']['su'] + 1), f'«Proponi» con la chat vuota: {g["vuota"]} {g["casella"]}')
        print('errori', [e for e in eR + eB if 'fetch' not in e]); await b.close()
asyncio.run(main())
