"""Campanello · gli inviti del calendario (deciso da Marco l'1/1/2027): il campanello suona anche per una cena o una festa messa nel calendario, e quando cambia giorno o ora.
Suona solo agli invitati che devono ancora rispondere (o che avevano risposto prima del cambio), mai a chi l'ha messa. L'avviso dice chi invita e se è una cena o una festa:
titolo, luogo e data restano nell'app. Non suona per un impegno, per un invito già passato, per un cambio di solo luogo, per una risposta. Gli avvisi qui sono quelli veri del browser."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
ULTIMO = "() => window._pal.length ? window._pal[window._pal.length - 1] : null" # il numero messo dall'app aperta (T.numero() è quello messo ad app chiusa)
FRA = "([g, o]) => { const d = new Date(Date.now() + g * 864e5); return FM.iso(d) + 'T' + o; }"
NUOVO = "async ([g, o, altro]) => { const d = new Date(Date.now() + g * 864e5), e = FM.nuovoEvento(Object.assign({ k: 'cena', q: FM.iso(d) + 'T' + o }, altro)); await FM.sync(); return e.id; }"
SPOSTA = "async ([id, g, o, altro]) => { const v = FM.eventi().find(x => x.id === id), d = new Date(Date.now() + g * 864e5); FM.modificaEvento(id, Object.assign({ k: v.k, n: v.n, d: v.d, x: v.x, per: v.per, q: g === null ? v.q : FM.iso(d) + 'T' + o }, altro)); await FM.sync(); }"
async def metti_stato(T, s): await T.Q.evaluate("async ([k, s]) => (await caches.open('fm-campana')).put(k + 'campana-stato', new Response(JSON.stringify(s)))", [T.scope, s])
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(channel='chromium'); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c'); await allinea(R, B, C, R)
        await collega(b, R); await allinea(B, C); await attiva(R); await attiva(B); await attiva(C); await allinea(R, B, C, R); T = await Telefono().prepara(B, 'family/b/'); M = await Telefono().prepara(R, 'muoviti/')

        # 1. C mette una cena nel calendario, per tutti: suona a B e a Marco, non a C. Nella busta: chi invita, che è una cena nuova, quale. Non il titolo, non il luogo, non la data
        await T.chiudi(); await M.chiudi(); await suonate(); CF['viste'].clear(); cena = await C.evaluate(NUOVO, [3, '20:00', {'n': 'Polenta dalla nonna', 'd': 'in collina'}]); await C.wait_for_timeout(500)
        sb, sm, sc = await suonate(T.Q, M.Q, C); atteso(len(sb) == 1 and len(sm) == 1 and sc == [], f'suona agli invitati, non a chi invita: {sb} {sm} {sc}')
        atteso(sb and sb[0].get('e') == 'nc' and sb[0].get('i') == [cena] and sb[0]['da'] == 'Carlo' and sb[0]['n'] == 0 and sb[0]['m'] == [] and set(sb[0]) == {'f', 'm', 'n', 'da', 'e', 'i', 'o', 'w'} and len(sb[0]['o']) == 1 and sb[0]['o'][0] == await C.evaluate("k => { const x = FM.eventi().find(x => x.id === k); return Math.floor(x.m || x.t); }", cena), f'nella busta: {sb}')
        atteso(not any(x in json.dumps(sb) for x in ('Polenta', 'collina', '20:00')), f'niente titolo, luogo o ora: {sb}')
        await T.consegna(*sb); atteso(await T.avvisi() == [['Carlo invita a una cena', 'Apri per rispondere']] and await T.numero() == 1, f'B: avviso e numero: {await T.avvisi()} {await T.numero()}')
        # l'app di Marco: l'avviso arriva; il suo numero conta messaggi e richieste, come prima
        await M.consegna(*sm); atteso(await M.avvisi() == [['Carlo invita a una cena', 'Apri per rispondere']] and not await M.numero(), f'Marco: avviso: {await M.avvisi()} {await M.numero()}')

        # 2. ai controlli dopo non suona più; aperta l'app il numero resta (l'invito aspetta una risposta) e l'avviso va via
        await C.evaluate("() => FM.sync()"); await C.wait_for_timeout(400); atteso(await suonate(T.Q, M.Q) == [[], []], 'una volta sola')
        await T.apri(); await allinea(B); await B.wait_for_timeout(400); atteso(await T.avvisi() == [] and await B.evaluate(ULTIMO) == 1, f'app aperta: via l\'avviso, il numero resta: {await T.avvisi()} {await B.evaluate(ULTIMO)}')

        # 3. C cambia giorno: suona di nuovo, «ha spostato». B non aveva ancora risposto: il numero resta 1
        await T.chiudi(); await suonate(); await C.evaluate(SPOSTA, [cena, 4, '20:30', {}]); await C.wait_for_timeout(500); sb, = await suonate(T.Q)
        atteso(len(sb) == 1 and sb[0].get('e') == 'sc' and sb[0].get('i') == [cena], f'spostata: {sb}'); await T.consegna(*sb)
        atteso(await T.avvisi() == [['Carlo ha spostato una cena', 'Apri per vedere quando']] and await T.numero() == 1, f'spostata: avviso, e il numero non raddoppia: {await T.avvisi()} {await T.numero()}')

        # 4. B risponde «Ci sono»: il numero va a zero e per la risposta non suona nessuno. C cambia solo il luogo: non suona. C cambia l'ora: suona, e l'invito torna da vedere
        await T.apri(); await allinea(B); await suonate(); await B.evaluate("id => { FM.rispondiCena(id, 'si'); return FM.sync(); }", cena); await B.wait_for_timeout(500)
        atteso(await suonate(C, M.Q) == [[], []] and await B.evaluate(ULTIMO) == 0, f'una risposta non suona, e il numero scende: {await B.evaluate(ULTIMO)}')
        await T.chiudi(); await allinea(C); await C.evaluate(SPOSTA, [cena, None, '', {'d': 'in pianura'}]); await C.wait_for_timeout(500); atteso(await suonate(T.Q, M.Q) == [[], []], 'cambia solo il luogo: non suona')
        await C.evaluate(SPOSTA, [cena, 4, '21:00', {}]); await C.wait_for_timeout(500); sb, = await suonate(T.Q); atteso(len(sb) == 1 and sb[0].get('e') == 'sc', f'cambia l\'ora: suona anche a chi aveva risposto: {sb}')
        await T.consegna(*sb); atteso(await T.avvisi() == [['Carlo ha spostato una cena', 'Apri per vedere quando']] and await T.numero() == 1, f'l\'invito torna da vedere: {await T.avvisi()} {await T.numero()}')
        await T.apri(); await allinea(B); await B.wait_for_timeout(300); atteso(await B.evaluate(ULTIMO) == 1, f'e aperta l\'app il conto è lo stesso: {await B.evaluate(ULTIMO)}'); await B.evaluate("id => { FM.rispondiCena(id, 'si'); return FM.sync(); }", cena); await M.apri(); await allinea(R); await R.evaluate("id => { FM.rispondiCena(id, 'si'); return FM.sync(); }", cena)

        # 5. non suona: un impegno, una cena già passata, un invito tolto prima di partire
        await T.chiudi(); await M.chiudi(); await allinea(C); await suonate()
        await C.evaluate(NUOVO, [2, '09:00', {'k': 'impegno', 'n': 'Dentista'}]); await C.evaluate(NUOVO, [-1, '20:00', {}]); await C.wait_for_timeout(500); atteso(await suonate(T.Q, M.Q) == [[], []], 'impegno e cena passata: non suonano')
        CF['giù'] = True; tolta = await C.evaluate(NUOVO, [5, '20:00', {}]); await C.wait_for_timeout(400); await C.evaluate("id => { const m = FM.mio(); m.cene = m.cene.filter(x => x.id !== id); m.via = (m.via || []).concat([id]); FM.profilo({}); return FM.sync(); }", tolta); CF['giù'] = False; await C.evaluate("() => FM.sync()"); await C.wait_for_timeout(500)
        atteso(await suonate(T.Q, M.Q) == [[], []], 'invito tolto prima che il campanello partisse: non suona')

        # 6. il servizio non risponde: l'invito suona al controllo dopo, una volta sola
        CF['giù'] = True; festa = await C.evaluate(NUOVO, [6, '17:00', {'k': 'festa'}]); await C.wait_for_timeout(400); atteso(await suonate(T.Q) == [[]], 'servizio spento')
        CF['giù'] = False; await C.evaluate("() => FM.sync()"); ok = False
        for _ in range(30):
            sb, = await suonate(T.Q)
            if sb: ok = True; break
            await C.evaluate("() => FM.sync()"); await C.wait_for_timeout(300)
        atteso(ok and len(sb) == 1 and sb[0].get('e') == 'nf' and sb[0].get('i') == [festa], f'riprova e arriva: {sb}'); await T.consegna(*sb)
        atteso(await T.avvisi() == [['Carlo invita a una festa', 'Apri per rispondere']] and await T.numero() == 1, f'una festa: {await T.avvisi()} {await T.numero()}')
        await C.evaluate("() => FM.sync()"); await C.wait_for_timeout(400); atteso(await suonate(T.Q) == [[]], 'e poi basta')

        # 7. un invito per una persona sola suona solo a lei
        await suonate(); solo = await C.evaluate(NUOVO, [7, '20:00', {'per': ['r']}]); await C.wait_for_timeout(500); sb, sm = await suonate(T.Q, M.Q); atteso(sb == [] and len(sm) == 1 and sm[0].get('i') == [solo, festa], f'solo all\'invitato; nella busta prima l\'invito che la fa partire, poi quello che aspettava già una risposta: {sb} {sm}')

        # 8. proposta dai Messaggi (un messaggio e un invito insieme): un avviso solo, che dice tutte e due le cose. Il numero: l'invito di prima, questo e il messaggio
        await suonate(); await C.evaluate("async q => { FM.proponi({ k: 'cena', q, d: 'da noi' }); await FM.sync(); }", await C.evaluate(FRA, [8, '20:00'])); await C.wait_for_timeout(500); sb, = await suonate(T.Q)
        atteso(len(sb) == 1 and sb[0].get('e') == 'nc' and sb[0]['n'] == 1 and len(sb[0]['i']) == 2 and sb[0]['i'][1] == festa, f'proposta: una busta sola: {sb}'); await T.consegna(*sb)
        atteso(await T.avvisi() == [['Carlo invita a una cena', 'Apri per rispondere · 1 messaggio da leggere · 1 altro invito']] and await T.numero() == 3, f'proposta: {await T.avvisi()} {await T.numero()}')
        # poi Marco scrive: l'avviso è il suo, e nel numero gli inviti restano
        await M.apri(); await allinea(R); await suonate(); await manda(R, 'Io ci sono'); await R.wait_for_timeout(500); sb, = await suonate(T.Q); atteso(len(sb) == 1 and 'e' not in sb[0], f'un messaggio normale: {sb}'); await T.consegna(*sb)
        atteso(await T.avvisi() == [['Marco ha scritto', '2 messaggi da leggere · 2 inviti']] and await T.numero() == 4, f'messaggio dopo gli inviti: {await T.avvisi()} {await T.numero()}')
        await T.apri(); await allinea(B); await B.wait_for_timeout(400); n = await B.evaluate(ULTIMO); await chat(B); atteso(await finche(B, "() => FM.nonLetti() === 0"), 'letti'); await B.wait_for_timeout(400)
        atteso(n == 4 and await B.evaluate(ULTIMO) == 2, f'aperta l\'app il conto è lo stesso, e letti i messaggi restano i due inviti: {n} {await B.evaluate(ULTIMO)}'); await altrove(B)

        # 9. app aperta ma messa via (non in vista): l'avviso dell'invito resta, anche se l'app intanto si aggiorna; quando torna davanti va via
        await T.W.evaluate("() => Object.defineProperty(WindowClient.prototype, 'visibilityState', { configurable: true, get: () => 'hidden' })"); await B.evaluate("() => Object.defineProperty(document, 'hidden', { configurable: true, get: () => true })")
        await suonate(); await C.evaluate(NUOVO, [9, '20:00', {}]); await C.wait_for_timeout(500); sb, = await suonate(T.Q); await T.consegna(*sb); await B.wait_for_timeout(1500)
        atteso(await T.avvisi() == [['Carlo invita a una cena', 'Apri per rispondere']] and await B.evaluate(ULTIMO) == 3, f'app messa via: l\'avviso resta e il numero sale: {await T.avvisi()} {await B.evaluate(ULTIMO)}')
        await B.evaluate("() => { delete document.hidden; document.dispatchEvent(new Event('visibilitychange')); }"); await B.wait_for_timeout(500); atteso(await T.avvisi() == [], f'tornata davanti: via l\'avviso: {await T.avvisi()}')
        await T.W.evaluate("() => { delete WindowClient.prototype.visibilityState; }")

        # 10. buste scritte male: un avviso c'è sempre, uno solo, e niente di strano sullo schermo
        await T.chiudi(); ora = await T.Q.evaluate("() => Date.now()"); pulito = {'f': ora, 'v': [], 'm': [], 'x': 0, 'i': [], 'k': 1}
        for e, i, t in (('nc', ['a1'], 'Carlo invita a una cena'), ('sf', ['a1'], 'Carlo ha spostato una festa'), ('nc', 'a1', 'Carlo invita a una cena'), ('nc', [{}, 5, 'x' * 200], 'Carlo invita a una cena')):
            await metti_stato(T, pulito); await T.consegna({'f': ora, 'm': [], 'n': 0, 'da': 'Carlo', 'e': e, 'i': i}); a = await T.avvisi(); atteso(len(a) == 1 and a[0][0] == t, f'busta {e!r} {i!r}: {a}')
        for e in ('zz', 5, ['n', 'c'], {'n': 1}, '', None):
            await metti_stato(T, pulito); await T.consegna({'f': ora, 'm': [ora + 5], 'n': 1, 'da': 'Carlo', 'e': e, 'i': ['a1']}); a = await T.avvisi(); atteso(a == [['Carlo ha scritto', '1 messaggio da leggere · 1 invito']] and await T.numero() == 2, f'invito scritto male {e!r}: resta il messaggio, e che c\'è un invito: {a} {await T.numero()}')
        await metti_stato(T, pulito); await T.consegna({'f': ora, 'm': [], 'n': 0, 'e': 'nf', 'i': ['a1']}); atteso(await T.avvisi() == [['Invito a una festa', 'Apri per rispondere']], f'senza nome: {await T.avvisi()}')
        await metti_stato(T, pulito); await T.consegna({'f': ora, 'm': [], 'n': 0, 'da': 'Carlo', 'e': 'nc', 'i': ['a%d' % k for k in range(90)]}); atteso(await T.numero() == 10, f'il numero non impazzisce: {await T.numero()}')
        # più inviti di quanti una busta ne porti: quelli che l'app conosce già non si contano due volte
        tanti = dict(pulito, i=['b%d' % k for k in range(30)], x=30); await metti_stato(T, tanti); await T.consegna({'f': ora, 'm': [], 'n': 0, 'da': 'Carlo', 'e': 'nc', 'i': ['a1'] + ['b%d' % k for k in range(20, 29)]}); atteso(await T.numero() == 31, f'trenta inviti che l\'app conosce e uno nuovo: {await T.numero()}')
        # lo stesso invito annunciato due volte conta una volta; uno che l'app conosceva già non si conta di nuovo
        await metti_stato(T, pulito); await T.consegna({'f': ora, 'm': [], 'n': 0, 'da': 'Carlo', 'e': 'nc', 'i': ['a1']}, {'f': ora, 'm': [], 'n': 0, 'da': 'Carlo', 'e': 'sc', 'i': ['a1']}); atteso(await T.numero() == 1, f'due buste, un invito: {await T.numero()}')
        await metti_stato(T, {**pulito, 'x': 1, 'i': ['a1']}); await T.consegna({'f': ora, 'm': [], 'n': 0, 'da': 'Carlo', 'e': 'sc', 'i': ['a1']}); atteso(await T.numero() == 1, f'già contato dall\'app: {await T.numero()}')
        # chi scrive subito dopo può non sapere ancora dell'invito (o avere la versione di prima): il telefono se lo ricorda
        await metti_stato(T, pulito); await T.consegna({'f': ora, 'm': [], 'n': 0, 'da': 'Carlo', 'e': 'nc', 'i': ['a1']}); await T.consegna({'f': ora, 'm': [ora + 5], 'n': 1, 'da': 'Anna'})
        atteso(await T.avvisi() == [['Anna ha scritto', '1 messaggio da leggere · 1 invito']] and await T.numero() == 2, f'un messaggio di chi non sa dell\'invito: {await T.avvisi()} {await T.numero()}')
        # il telefono con la memoria di prima dell'aggiornamento (senza gli inviti): l'avviso dice dell'invito che la fa partire, e il numero conta quello che sa contare
        await metti_stato(T, {'f': ora, 'v': [], 'm': [], 'x': 1}); await T.consegna({'f': ora, 'm': [ora + 5], 'n': 1, 'da': 'Carlo', 'e': 'nc', 'i': ['a1', 'a2']}); atteso(await T.avvisi() == [['Carlo invita a una cena', 'Apri per rispondere · 1 messaggio da leggere']] and await T.numero() == 2, f'memoria di prima: {await T.avvisi()} {await T.numero()}')
        print('errori', eR, eB, eC); await b.close()
asyncio.run(main())
