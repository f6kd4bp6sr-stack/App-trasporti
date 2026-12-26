import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chat.py'), encoding='utf-8').read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'leggibile.py'), encoding='utf-8').read())
"""Messaggi: si legge bene ovunque. Si capisce chi scrive (nome una volta sola per gruppo, tondo con l'iniziale o la foto, colore leggibile), le scritte non sono
piccole né sbiadite al chiaro e al buio, e la casella sta sempre in fondo: telefoni piccoli e di traverso, testo molto grande, iPad, app di Marco."""
# una conversazione con tutti e sette, senza far entrare sette telefoni: i dati degli altri si mettono direttamente nella copia che questa app ha ricevuto
TUTTI = """soli => { const t = FM.tutti(), g = 864e5, ora = Date.now(), M = {
  r: [['r1', 2 * g + 9.6e6, 'Alle 13, porto la griglia'], ['r3', 5.4e5, 'Allora a dopo'], ['r4', 4.8e5, 'Se fa freddo mangiamo dentro']],
  a: [['a1', 2 * g + 9e6, 'Io porto il dolce'], ['a2', 3e6, 'Ho preso io il pane e la frutta, manca solo il dolce. Se qualcuno passa dal centro può fermarsi in pasticceria: chiude alle sette e mezza.']],
  b: [['b1', 2 * g + 1.1e7, 'Buongiorno a tutti ☀️'], ['b2', 2 * g + 1.08e7, 'Domenica veniamo da voi?'], ['b4', 3.1e6, 'Perfetto 👍']],
  c: [['c1', 2 * g + 1.02e7, 'Per me va bene, a che ora?'], ['c4', 2.9e6, "Sono in ritardo di un quarto d'ora, il 4 è fermo in piazza"]],
  d: [['d1', 2.8e6, 'Io ci sono']], e: [['e1', 2.7e6, 'Anche io']],
  f: [['f2', 2.6e6, 'Ok ti aspettiamo', 'c4'], ['f3', 7.2e5, 'Guardate qui: https://www.gtt.to.it/cms/avvisi-e-informazioni-di-servizio']] };
  if (soli) for (const k in M) M[k] = M[k].filter(x => soli.includes(x[0]));
  for (const k in M) { const v = M[k].map(([id, s, x, r]) => Object.assign({ id, t: ora - s, a: 'tutti', x }, r ? { r } : {})), d = k === FM.io() ? FM.mio() : (t[k] = Object.assign({}, t[k])); d.msgs = v; if (k !== FM.io() && k !== 'r') d.lett = { tutti: ora }; }
  FM.fissa(M.c.length > 1 ? 'c4' : ''); }"""
GEOM = """() => { const q = s => document.querySelector(s), r = e => e.getBoundingClientRect(), c = r(q('.compose2')), n = r(q('nav:not([hidden]), #fmTab')), z = parseFloat(document.body.style.zoom) || 1,
  vis = e => e.offsetWidth && e.offsetHeight, h = r(q(q('.thread').closest('#fmRegia') ? '#fmRegia .fh' : 'header')), t = q('.chat-t'), su = Math.max(h.bottom, t && getComputedStyle(t).position === 'sticky' ? r(t).bottom : 0),
  px = [...q('.chat, #main, #fmCorpo').querySelectorAll('*')].filter(e => vis(e) && [...e.childNodes].some(x => x.nodeType === 3 && x.nodeValue.trim())).map(e => [parseFloat(getComputedStyle(e).fontSize), (e.className || e.tagName) + ' «' + e.innerText.slice(0, 20) + '»']);
  return { sotto: Math.round(n.top - r(q('.compose2 .compose')).bottom), scopre: Math.round(n.top - c.bottom), spazio: Math.round(c.top - su) + (q('.ch-rete') || {}).offsetHeight, rete: (q('.ch-rete') || {}).offsetHeight, piccole: px.filter(x => x[0] < 13).map(x => x.join(' ')).slice(0, 5), testo: Math.min(...[...document.querySelectorAll('.thread .msg:not(.riga)')].map(m => parseFloat(getComputedStyle(m).fontSize))),
    larga: Math.max(...[...document.querySelectorAll('.thread .msg:not(.carta):not(.riga)')].map(m => m.offsetWidth)), tasti: [...document.querySelectorAll('.compose2 button, .chat-t button, .azz button')].filter(vis).filter(b => Math.round(r(b).height) < 44 || Math.round(r(b).width) < 44).map(b => (b.innerText || b.getAttribute('aria-label')).trim() + ' ' + Math.round(r(b).width) + '×' + Math.round(r(b).height)).slice(0, 6) }; }"""
SCORRI = "y => { const S = document.querySelector('.thread').closest('#fmRegia') || document.scrollingElement; S.scrollTop = y < 0 ? S.scrollHeight : y; return [S.scrollTop, S.scrollHeight - S.clientHeight]; }"
LUM = "c => { const v = c.match(/[\\d.]+/g).slice(0, 3).map(Number).map(x => { x /= /^color/.test(c) ? 1 : 255; return x <= .03928 ? x / 12.92 : Math.pow((x + .055) / 1.055, 2.4); }); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; }"
TONDI = "() => { const lum = " + LUM + "; return [...document.querySelectorAll('.thread .msg')].map(m => { const s = getComputedStyle(m, '::before'), c = s.content; if (!c || c === 'none' || c === 'normal' || parseFloat(s.width) < 20) return null; const a = lum(s.color), b = lum(s.backgroundColor); return { id: m.dataset.mid, x: c.replace(/\"/g, ''), w: parseFloat(s.width), foto: /^url\\(\"data:image/.test(s.backgroundImage), con: Math.round((Math.max(a, b) + .05) / (Math.min(a, b) + .05) * 10) / 10, sin: m.getBoundingClientRect().left + parseFloat(s.left) }; }).filter(Boolean); }"
NOMI_VISTI = "() => [...document.querySelectorAll('.thread .msg')].filter(m => !m.classList.contains('carta') && m.querySelector('b')).map(m => m.dataset.mid + ' ' + m.querySelector('b').innerText)"
FOTO_FINTA = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=='
MAI_LETTI = "() => { const t = FM.tutti(); FM.mio().lett = {}; t.r = Object.assign({}, t.r, { moduliT: {} }); Object.keys(localStorage).filter(k => /-(letti|vistiM)$/.test(k)).forEach(k => localStorage.removeItem(k)); }"
# una foto difficile come sfondo dell'app: macchie bianche e nere su colori accesi
FOTO_SFONDO = """() => { const c = document.createElement('canvas'), x = c.getContext('2d'); c.width = 400; c.height = 800; x.fillStyle = '#c0392b'; x.fillRect(0, 0, 400, 800);
  for (let i = 0; i < 160; i++) { x.fillStyle = i % 2 ? '#fff' : '#000'; x.fillRect((i % 8) * 50, Math.floor(i / 8) * 40, 50, 40); } L.set('sfondo', c.toDataURL('image/jpeg', .7)); L.set('tinta', 'foto'); applicaSfondo(); }"""
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); await R.evaluate("() => { 'acdef'.split('').forEach(k => FM.assegnaModuli(k, ['messaggi'])); return FM.sync(); }"); B, eB = await persona(b, R, 'b'); await allinea(B, R)
        # da qui in poi niente sincronizzazioni: le conversazioni sono messe a mano, e sono sempre le 15 (a cavallo della mezzanotte due messaggi vicini starebbero in due giorni)
        for P in (B, R): await P.clock.set_fixed_time(datetime.datetime.fromtimestamp(await P.evaluate("() => new Date().setHours(15, 0, 0, 0)") / 1000)); await P.route('https://api.github.com/**', lambda r: r.abort()); await P.evaluate("() => { FM.sync = () => Promise.resolve(); }"); await P.evaluate(TUTTI)

        # 1. chi scrive: il nome una volta sola per gruppo, col tondo; da capo se cambia persona o giorno; la foto al posto dell'iniziale
        await chat(B); n = await B.evaluate(NOMI_VISTI); print('nomi:', n); atteso(n == ['c1 Carlo', 'r1 Marco', 'a1 Anna', 'a2 Anna', 'c4 Carlo', 'd1 Dario', 'e1 Elena', 'f2 Franco', 'r3 Marco'], f'il nome una volta per gruppo: {n}')
        atteso('r4 Marco' not in n and 'f3 Franco' not in n, 'due messaggi di fila della stessa persona: il nome c\'è solo sul primo')
        t = await B.evaluate(TONDI); atteso([x['id'] for x in t] == [x.split(' ')[0] for x in n], f'ogni gruppo degli altri ha il suo tondo: {[x["id"] for x in t]}'); atteso(all(x['con'] >= 4.5 and x['w'] >= 28 and x['sin'] >= 0 for x in t) and len(t) > 5, f'l\'iniziale nel tondo si legge: {t}')
        atteso({x['x'] for x in t} == set('CMADEF'), f'iniziali: {sorted(x["x"] for x in t)}')
        await B.evaluate("f => { const t = FM.tutti(); t.c.prof = Object.assign({}, t.c.prof, { foto: f }); }", FOTO_FINTA); await chat(B); t = await B.evaluate(TONDI); atteso([x['foto'] for x in t if x['id'] in ('c1', 'c4')] == [True, True] and not any(x['foto'] for x in t if x['id'][0] != 'c'), 'chi ha messo una foto si vede con la foto')

        # 2. niente scritte sbiadite o sotto la soglia, al chiaro e al buio, in Family e nell'app di Marco (nomi di tutti, ore, spunte, giorni, citazioni, tasti aperti)
        for nome, P, radici in (('Family', B, ('#main',)), ('Muoviti', R, ('#fmRegia',))):
            for tema in ('light', 'dark'):
                await P.emulate_media(color_scheme=tema); await chat(P); await P.evaluate("() => { const m = [...document.querySelectorAll('.thread .msg.me')].pop(); m.click(); }"); await P.wait_for_timeout(350); mis, male = 0, []; f = (await P.evaluate(SCORRI, 0))[1]
                for y in range(0, int(f) + 401, 400): await P.evaluate(SCORRI, y); await P.wait_for_timeout(120); a, m = await leggibile(P, radici=radici); mis += a; male += m
                atteso(mis >= 40 and not male, f'{nome} {tema}: ogni scritta si legge (misurate {mis}): {male[:6]}')

        # 2b. con una foto come sfondo dell'app (qui a macchie bianche e nere, il caso peggiore): si legge tutto lo stesso, anche «Nuovi messaggi», e le due fasce della chat hanno gli angoli tondi
        await B.evaluate(FOTO_SFONDO)
        for tema in ('light', 'dark'):
            await B.emulate_media(color_scheme=tema); await altrove(B); await B.evaluate(MAI_LETTI); await chat(B); mis, male = 0, []; nuovi = await B.locator('.nuovi').count(); f = (await B.evaluate(SCORRI, 0))[1]
            for y in range(0, int(f) + 401, 400): await B.evaluate(SCORRI, y); await B.wait_for_timeout(120); a, m = await leggibile(B, radici=('#main',)); mis += a; male += m
            atteso(nuovi == 1 and mis >= 40 and not male, f'con una foto di sfondo, {tema}: ogni scritta si legge (misurate {mis}, «Nuovi messaggi» {nuovi}): {male[:6]}')
        q = await B.evaluate("() => ['.chat-t', '.compose2'].map(k => { const e = document.querySelector(k), t = document.querySelector('.thread').getBoundingClientRect(), r = e.getBoundingClientRect(); return [k, parseFloat(getComputedStyle(e).borderBottomLeftRadius), Math.round(t.left - r.left)]; })"); atteso(all(x[1] >= 12 and x[2] >= 6 for x in q), f'le due fasce hanno gli angoli tondi e sono un filo più larghe dei messaggi: {q}')
        await B.evaluate("() => { L.set('tinta', 'bianco'); L.set('sfondo', ''); applicaSfondo(); }"); await B.emulate_media(color_scheme='light')

        # 3. ogni schermo: niente esce di lato, testo grande abbastanza, tasti comodi, casella in fondo (qui la rete manca apposta: lo spazio si conta senza quella riga, che sul telefono sta in una riga sola)
        await B.emulate_media(color_scheme='light'); await R.emulate_media(color_scheme='light')
        for nome, P, w, h, zoom, spazio in (('telefono', B, 390, 844, 1, 480), ('piccolo', B, 320, 568, 1, 260), ('testo molto grande', B, 390, 844, 1.25, 420), ('piccolo e molto grande', B, 320, 568, 1.25, 180), ('di traverso', B, 844, 390, 1, 205), ('iPad', B, 834, 1210, 1, 800), ('iPad di traverso', B, 1210, 834, 1, 480), ('Marco iPhone', R, 402, 874, 1, 480), ('Marco iPad', R, 834, 1210, 1, 800), ('Marco iPad di traverso', R, 1210, 834, 1, 480)):
            await P.set_viewport_size({'width': w, 'height': h}); await P.evaluate("z => { document.body.style.zoom = String(z); }", zoom); await chat(P); await P.evaluate("() => { [...document.querySelectorAll('.thread .msg.me')].pop().click(); }"); await P.wait_for_timeout(350)
            g = await P.evaluate(GEOM); lato = await P.evaluate(CHK); print(f'{nome:24}', g, lato)
            atteso(not lato, f'{nome}: niente esce di lato: {lato}'); atteso(not g['piccole'], f'{nome}: niente scritte sotto i 13 punti: {g["piccole"]}'); atteso(g['testo'] >= (18 if w >= 744 and h >= 744 else 17), f'{nome}: testo dei messaggi: {g["testo"]}')
            atteso(g['larga'] <= 562, f'{nome}: righe non troppo lunghe: {g["larga"]}'); atteso(not g['tasti'], f'{nome}: tasti almeno 44 punti: {g["tasti"]}'); atteso(0 <= g['sotto'] <= 18 and g['scopre'] <= 0, f'{nome}: la casella sta sopra la barra, e tra le due non si vede la chat: {g["sotto"]} {g["scopre"]}'); atteso(zoom > 1 or w < 360 or 0 < g['rete'] <= 40, f'{nome}: «manca la rete» in una riga: {g["rete"]}'); atteso(g['spazio'] >= spazio, f'{nome}: spazio per i messaggi: {g["spazio"]} (almeno {spazio})')
        # 4. con pochi messaggi la casella sta in fondo lo stesso (prima galleggiava a metà schermo sull'iPad), e non si muove scorrendo
        for nome, P, w, h in (('telefono', B, 390, 844), ('iPad', B, 834, 1210), ('Marco iPad', R, 1032, 1376)):
            await P.set_viewport_size({'width': w, 'height': h}); await P.evaluate("() => { document.body.style.zoom = '1'; }"); await P.evaluate(TUTTI, ['b4', 'c4', 'r3', 'r4']); await chat(P); v = []
            for y in (0, -1): s = await P.evaluate(SCORRI, y); await P.wait_for_timeout(120); v.append((await P.evaluate(GEOM))['sotto'])
            atteso(all(0 <= x <= 18 for x in v) and abs(v[0] - v[1]) <= 1 and s[1] <= 2, f'{nome}, pochi messaggi: casella in fondo e pagina ferma: {v}, resta da scorrere {s[1]}')
        print('errori', [e for e in eR + eB if 'fetch' not in e]); await b.close()
asyncio.run(main())
