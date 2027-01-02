"""Campanello · orologi sbagliati (2/1/2027).
- Chi scrive ha l'orologio avanti di due ore e poi lo rimette a posto: i messaggi di dopo hanno l'ora giusta, letti una volta restano letti, e le buste contano giusto. (Quello scritto con l'orologio avanti torna
  «da leggere» finché non arriva la sua ora: è un limite, scritto nel README.)
- Un invito nato con l'orologio avanti, di chiunque o dall'iPad di Marco, e poi spostato: suona, e la risposta di prima non vale più."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
# un orologio che si può spostare in ogni momento: localStorage._avanti = millisecondi
AVANTI = "(() => { if (window._vero) return; const ora = Date.now.bind(Date), N = Date, d = () => +(localStorage._avanti || 0); window._vero = ora; window.Date = new Proxy(N, { construct: (t, a) => a.length ? new t(...a) : new t(ora() + d()), get: (t, k) => k === 'now' ? () => ora() + d() : t[k] }); })()"
async def con_orologio(P): await P.context.add_init_script(AVANTI); await P.reload(); await finche(P, "() => window.FM && FM.stato.fase === 'ok'", None, 12000); await P.evaluate(TOGLI); await altrove(P)
async def sposta(P, minuti): await P.evaluate("m => { localStorage._avanti = m * 60000; }", minuti)
ORE = "() => Object.fromEntries(FM.messaggi().map(m => [m.x, Math.round((m.t - Date.now()) / 60000)]))"
NUOVA = "g => FM.nuovoEvento({ k: 'cena', q: FM.iso(new Date(Date.now() + g * 864e5)) + 'T20:00', n: '', per: 'tutti' }).id"
SPOSTA = "([k, g]) => { const e = FM.mio().cene.find(x => x.id === k); FM.modificaEvento(k, Object.assign({}, e, { q: FM.iso(new Date(Date.now() + g * 864e5)) + 'T20:00' })); }"
APERTO = "k => FM.invitiAperti().some(x => x.id === k)"
SI = "async k => { FM.rispondiCena(k, 'si', ''); await FM.sync(); }"
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c'); await allinea(R, B, C, R)
        for P in (R, B, C): await altrove(P)
        await collega(b, R); await allinea(B, C)
        for P in (R, B, C): await attiva(P)
        await allinea(R, B, C, R); await con_orologio(C); await suonate()
        # 1. «Uno» con l'orologio avanti di due ore, poi a posto: «Due» e «Tre»
        await sposta(C, 120); await manda(C, 'Uno'); await C.wait_for_timeout(450); await sposta(C, 0); await C.wait_for_timeout(300); await manda(C, 'Due'); await C.wait_for_timeout(450); await manda(C, 'Tre'); await C.wait_for_timeout(450); await allinea(B, C); o, mie = await B.evaluate(ORE), await C.evaluate(ORE)
        atteso(all(abs(x[k]) <= 1 for x in (o, mie) for k in ('Due', 'Tre')) and mie['Uno'] > 100, f'i messaggi scritti con l\'orologio a posto hanno l\'ora giusta (minuti da adesso): da Bice {o}, da Carlo {mie}'); s, = await suonate(B); atteso([x['n'] for x in s] == [1, 2, 3], f'e le buste contano giusto: {[x["n"] for x in s]}')
        await chat(B); await finche(B, "() => FM.nonLetti() === 0"); await B.wait_for_timeout(500); await altrove(B); dopo = []
        for _ in range(3): await allinea(B, C); dopo.append(await B.evaluate('() => FM.nonLetti()')); await B.wait_for_timeout(300)
        atteso(max(dopo) <= 1, f'letti una volta restano letti (al più torna quello nato avanti): {dopo}'); await suonate(); await manda(C, 'Quattro'); await C.wait_for_timeout(450); s, = await suonate(B); atteso(len(s) == 1 and s[0]['n'] <= 2, f'la busta dopo non riconta quelli già letti: {[x["n"] for x in s]}')
        await manda(R, 'Rispondo'); await allinea(B); o = await B.evaluate("() => FM.messaggi().map(m => m.x).filter(x => x !== 'Uno')"); atteso(o == ['Due', 'Tre', 'Quattro', 'Rispondo'], f'e l\'ordine nella chat è quello vero: {o}')

        # 2. l'invito nasce con l'orologio avanti, Bice risponde, l'orologio torna a posto e la cena cambia giorno
        for minuti in (0, 30, 120):
            await sposta(C, minuti); k = await C.evaluate(NUOVA, 4); await allinea(C); await C.wait_for_timeout(450); await allinea(B); await suonate(); atteso(await B.evaluate(APERTO, k), f'orologio avanti di {minuti} minuti: l\'invito'); await B.evaluate(SI, k); await allinea(C); atteso(not await B.evaluate(APERTO, k), 'risposto')
            await sposta(C, 0); await C.evaluate(SPOSTA, [k, 6]); await allinea(C); await C.wait_for_timeout(450); s, = await suonate(B); await allinea(B); atteso([x.get('e') for x in s] == ['sc'] and await B.evaluate(APERTO, k), f'nato avanti di {minuti} minuti e poi spostato: suona e si chiede di nuovo: {[x.get("e") for x in s]} {await B.evaluate(APERTO, k)}'); await B.evaluate(SI, k); await allinea(C, B)
        # lo stesso tra i due apparecchi di Marco: l'iPad va avanti di tre minuti, l'iPhone è giusto
        I, eI = await regia(b, await R.evaluate("() => ['fm-r-cfg', localStorage['fm-r-cfg']]")); await altrove(I); await con_orologio(I); await allinea(I, R, I); await sposta(I, 3); k = await I.evaluate(NUOVA, 4); await allinea(I); await I.wait_for_timeout(450); await allinea(B); await suonate(); await B.evaluate(SI, k); await allinea(R)
        await R.evaluate(SPOSTA, [k, 6]); await allinea(R); await R.wait_for_timeout(450); s, = await suonate(B); await allinea(B); atteso([x.get('e') for x in s] == ['sc'] and await B.evaluate(APERTO, k), f'nato sull\'iPad e spostato dall\'iPhone: {[x.get("e") for x in s]} {await B.evaluate(APERTO, k)}')
        await allinea(I, R, I, R); q = [await P.evaluate("k => FM.mio().cene.find(x => x.id === k).q.slice(0, 10)", k) for P in (I, R)]; atteso(q[0] == q[1], f'e i due apparecchi di Marco restano d\'accordo: {q}')
        print('errori', eR, eB, eC, eI); await b.close()
asyncio.run(main())
