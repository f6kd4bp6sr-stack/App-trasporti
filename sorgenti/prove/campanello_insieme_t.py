"""Campanello · una chiamata in vista e un invito, nello stesso avviso (2/1/2027). Avvisi veri del browser.
Per un quarto d'ora la chiamata resta il titolo. Se intanto un invito nasce o cambia giorno, sotto si dice quale delle due cose è successa: mai due volte di fila la stessa frase con il suono.
Di un invito a cui si è già risposto non si parla; lo stesso avviso arrivato due volte è muto."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
NUOVO = "async ([g, o, k]) => { const d = new Date(Date.now() + g * 864e5), e = FM.nuovoEvento({ k: k || 'cena', q: FM.iso(d) + 'T' + o, n: '', per: 'tutti' }); await FM.sync(); return e.id; }"
SPOSTA = "async ([id, o]) => { const v = FM.mio().cene.find(x => x.id === id); FM.modificaEvento(id, { k: v.k, n: v.n, d: v.d, x: v.x, per: v.per, q: v.q.slice(0, 11) + o }); await FM.sync(); }"
CHIAMA = "async n => { FM.chiamaTutti(n); await FM.sync(); }"
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(channel='chromium'); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c'); await allinea(R, B, C, R)
        for P in (R, B, C): await altrove(P)
        await collega(b, R); await allinea(B, C); await attiva(B); await attiva(R); await allinea(R, B, C, R); T = await Telefono().prepara(B, 'family/b/'); await suonate()
        async def arriva(da):
            """l'ultimo avviso mostrato da quello che «da» ha appena mandato: [titolo, testo, muto]"""
            await da.wait_for_timeout(450); l, = await suonate(T.Q); await T.consegna(*l); arriva.buste = l; return (await T.W.evaluate('() => _mostrati'))[-1][:3]
        async def pulito():
            """Bice apre, legge tutto, risponde agli inviti e chiude"""
            await T.apri(); await allinea(B); await chat(B); await finche(B, "() => FM.nonLetti() === 0"); await B.evaluate("async () => { FM.invitiAperti().forEach(x => FM.rispondiCena(x.id, 'si', '')); await FM.sync(); }"); await altrove(B); await allinea(R, C); await T.chiudi(); await suonate()
        # 1. l'invito Bice lo sa solo dall'avviso (non ha aperto l'app), o l'ha visto senza rispondere: chiamano, e poi la cena cambia giorno
        for visto, chi, nome_ in ((False, R, 'Marco'), (False, C, 'Carlo'), (True, R, 'Marco')):
            await pulito(); i = await R.evaluate(NUOVO, [5, '20:00']); uno = await arriva(R); atteso(uno == ['Marco invita a una cena', 'Apri per rispondere', False], f'l\'invito: {uno}')
            if visto: await T.apri(); await allinea(B); await altrove(B); await T.chiudi()
            await allinea(chi); await chi.evaluate(CHIAMA, 3); due = await arriva(chi); atteso(due == [f'🔔 {nome_} chiama tutti', 'Venite un momento' + ('' if visto else ' · 1 invito'), False], f'la chiamata, con l\'invito {"visto" if visto else "mai visto"}: {due}')
            await allinea(R); await suonate(); await R.evaluate(SPOSTA, [i, '19:30']); tre = await arriva(R); atteso(tre == [f'🔔 {nome_} chiama tutti', 'Venite un momento · una cena spostata', False] and await T.numero() == 2, f'la cena spostata durante la chiamata, con l\'invito {"visto" if visto else "mai visto"}: {tre} numero {await T.numero()}')
            # la stessa busta un'altra volta (il servizio l'aveva già consegnata): si vede ma è muta
            await T.consegna(*arriva.buste); q = (await T.W.evaluate('() => _mostrati'))[-1][:3]; atteso(q == tre[:2] + [True], f'la stessa di nuovo: {q}')
        # 2. una festa nuova mentre c'è una chiamata, con un'altra cena già annunciata e un messaggio in più
        festa = await R.evaluate(NUOVO, [6, '21:00', 'festa']); q = await arriva(R); atteso(q == ['🔔 Marco chiama tutti', 'Venite un momento · una festa nuova · 1 altro invito', False] or q == ['🔔 Marco chiama tutti', 'Venite un momento · una festa nuova', False], f'una festa nuova: {q}')
        await manda(R, 'Dai che si fredda'); q = await arriva(R); atteso(q[0] == '🔔 Marco chiama tutti' and q[1].startswith('Venite un momento · 2 messaggi da leggere') and 'festa' not in q[1] and not q[2], f'poi un messaggio: dell\'invito si dice solo quanti: {q}')
        # 3. la busta arriva quando l'app ha già letto l'invito dallo spazio (aperta e richiusa un attimo prima). Ancora da rispondere: si dice. Già risposto: no
        for risposta in (False, True):
            await pulito(); await R.evaluate(CHIAMA, 4); uno = await arriva(R); atteso(uno[:2] == ['🔔 Marco chiama tutti', 'Mi serve una mano'], f'la chiamata: {uno}'); await R.evaluate(NUOVO, [7, '20:00']); await R.wait_for_timeout(450); l, = await suonate(T.Q); await T.apri(); await allinea(B); await finche(B, "() => FM.invitiAperti().length === 1")
            if risposta: await B.evaluate("async () => { FM.invitiAperti().forEach(x => FM.rispondiCena(x.id, 'no', '')); await FM.sync(); }")
            await B.wait_for_timeout(300); await T.chiudi(); await T.consegna(*l); q = (await T.W.evaluate('() => _mostrati'))[-1][:3]
            if risposta: atteso(q[:2] == ['🔔 Marco chiama tutti', 'Mi serve una mano'] and q[2], f'già risposto: non si nomina, ed è muto: {q}')
            else: atteso(q == ['🔔 Marco chiama tutti', 'Mi serve una mano · una cena nuova', False], f'già nell\'app ma senza risposta: {q}')
        print('errori', eR, eB, eC); await b.close()
asyncio.run(main())
