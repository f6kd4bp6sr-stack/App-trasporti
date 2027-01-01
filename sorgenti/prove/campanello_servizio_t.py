"""Campanello · il codice che sta su Cloudflare (sorgenti/campanello/servizio.js): passa le buste ad Apple e solo ad Apple, con la chiave pubblica che gli arriva insieme, non
segue rinvii, non salva e non annota niente. È uguale per chiunque: non c'è niente da riempire, e da solo non dice di chi è."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
CHIAVE = 'B' + 'c' * 86; A = 'https://web.push.apple.com/'
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); O = await officina(b); errori = []; O.on('pageerror', lambda e: errori.append(str(e))); righe = []; O.on('console', lambda m: righe.append(m.text))
        # chi riceve, per le prove che vengono dopo: apre l'esempio ufficiale
        r = await O.evaluate("x => apriBusta(x.busta, x.pub, x.priv, x.auth)", RFC); atteso(r['testo'] == RFC['testo'] and r['rs'] == 4096, f'chi riceve nelle prove non apre l\'esempio della RFC 8291: {r}')
        atteso('__' not in SERVIZIO and not re.search(r'[\w-]{40,}', SERVIZIO), 'nel codice del servizio non c\'è niente da riempire, e nessuna chiave'); await monta(O)
        # una busta: arriva ad Apple com'è, con le intestazioni giuste
        busta = await O.evaluate("() => btoa(String.fromCharCode(...Array.from({ length: 300 }, (_, i) => i % 256)))")
        st, t, chi = await chiedi(O, {'k': CHIAVE, 'b': [[A + 'uno', 'firma.uno.x', busta], [A + 'due', 'firma.due.x', busta]]}); V = await O.evaluate('VERSO')
        atteso(st == 200 and json.loads(t) == [201, 201] and chi == '*', f'due buste consegnate: {st} {t} {chi}')
        atteso([x['u'] for x in V] == [A + 'uno', A + 'due'] and all(x['metodo'] == 'POST' and x['redirect'] == 'manual' for x in V), f'le buste vanno agli indirizzi dati, senza seguire rinvii: {V}')
        atteso([x['h'].get('authorization') for x in V] == [f'vapid t=firma.{n}.x, k={CHIAVE}' for n in ('uno', 'due')], f'ognuna con la sua firma: {[x["h"].get("authorization") for x in V]}')
        h = V[0]['h']; atteso(h.get('content-encoding') == 'aes128gcm' and h.get('content-type') == 'application/octet-stream' and h.get('urgency') == 'high' and int(h.get('ttl', 0)) == 7 * 86400 and re.fullmatch(r'[A-Za-z0-9_-]{1,32}', h.get('topic', '')) is not None, f'intestazioni per Apple: {h}')
        atteso(set(h) == {'authorization', 'content-encoding', 'content-type', 'ttl', 'urgency', 'topic'}, f'ad Apple non va nient\'altro: {sorted(h)}')
        atteso(await O.evaluate("x => da64(x).length === 300 && da64(x).every((v, i) => v === i % 256)", V[0]['corpo']), 'la busta arriva identica')
        # la chiave è quella che arriva: se la famiglia la cambia il servizio resta com'è
        await O.evaluate('VERSO.length = 0'); ALTRA = 'B' + 'd' * 86; st, t, chi = await chiedi(O, {'k': ALTRA, 'b': [[A + 'uno', 'firma.uno.x', busta]]}); atteso(st == 200 and await O.evaluate("VERSO.map(x => x.h.authorization)") == [f'vapid t=firma.uno.x, k={ALTRA}'], f'una chiave nuova: {st} {t}')
        # «ci sei?»: nessuna busta, nessuna richiesta ad Apple
        await O.evaluate('VERSO.length = 0'); st, t, chi = await chiedi(O, {'k': CHIAVE, 'b': []}); atteso((st, t, chi) == (200, '[]', '*') and await O.evaluate('VERSO.length') == 0, f'«ci sei?»: {st} {t}')
        # richieste fatte male: niente parte
        una = [[A + 'x', 'f', busta]]
        for nome, corpo, metodo, atteso_st in (('chiave corta', {'k': CHIAVE[:-1], 'b': una}, 'POST', 400), ('chiave con un a capo', {'k': CHIAVE[:-1] + '\n', 'b': una}, 'POST', 400), ('chiave che non è un testo', {'k': 5, 'b': una}, 'POST', 400), ('senza chiave', {'b': una}, 'POST', 400), ('troppe buste', {'k': CHIAVE, 'b': una * 21}, 'POST', 400),
                ('buste che non sono un elenco', {'k': CHIAVE, 'b': 'x'}, 'POST', 400), ('niente', 'null', 'POST', 400), ('non leggibile', 'ciao', 'POST', 400), ('troppo lunga', json.dumps({'k': CHIAVE, 'b': [], 'z': 'x' * 200000}), 'POST', 400), ('una visita col browser', '', 'GET', 405)):
            st, t, chi = await chiedi(O, corpo, metodo); atteso(st == atteso_st and chi == '*' and await O.evaluate('VERSO.length') == 0, f'{nome}: {st} {t[:60]} {await O.evaluate("VERSO.length")}'); atteso(CHIAVE not in t, f'{nome}: la risposta ripete la chiave')
        # solo ad Apple, una per una: un indirizzo sbagliato non ferma gli altri
        cattivi = ['https://evil.example/x', 'http://web.push.apple.com/x', 'https://push.apple.com.evil.example/x', 'https://evilpush.apple.com/x', 'non un indirizzo', 'https://web.push.apple.com@evil.example/x', None]
        st, t, _ = await chiedi(O, {'k': CHIAVE, 'b': [[x, 'f', busta] for x in cattivi] + [[A + 'buono', 'f', busta], [A + 'rotta', 'f', '***'], 'x', None]}); V = await O.evaluate('VERSO.map(x => x.u)')
        atteso(st == 200 and json.loads(t) == [0] * 7 + [201, 0, 0, 0] and V == [A + 'buono'], f'solo ad Apple: {t} {V}')
        # Apple dice no, o non risponde: torna il suo numero, oppure 0
        await O.evaluate("() => { VERSO.length = 0; RISPOSTA = u => u.endsWith('via') ? 410 : 403; }"); st, t, _ = await chiedi(O, {'k': CHIAVE, 'b': [[A + 'via', 'f', busta], [A + 'x', 'f', busta]]}); atteso((st, t) == (200, '[410,403]'), f'gli esiti di Apple tornano: {st} {t}')
        await O.evaluate("RISPOSTA = 'giù'"); st, t, _ = await chiedi(O, {'k': CHIAVE, 'b': [[A + 'via', 'f', busta]]}); atteso((st, t) == (200, '[0]'), f'Apple non risponde: {st} {t}')
        atteso(not righe and not re.search(r'console\.|\bcaches\b|\bkv\b|waitUntil|\benv\b', SERVIZIO, re.I), f'il servizio non annota e non salva niente: {righe}')
        atteso(len(SERVIZIO) < 2200, f'il codice da incollare resta corto: {len(SERVIZIO)}')
        print('errori', errori); await b.close()
asyncio.run(main())
