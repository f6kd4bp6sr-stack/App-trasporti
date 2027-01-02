"""Campanello · l'orologio di chi scrive è indietro, di tanto (2/1/2027). Il telefono se ne accorge dall'ora dell'ultima scrittura, che GitHub dice con ogni lettura.
- Dieci e venti minuti indietro, dopo che tutti hanno letto tutto: quello che scrive è nuovo, suona e si conta, senza un «scritto alle» che non c'entra; una chiamata a tutti è ancora una chiamata. Quello che riceve, letto una volta, resta letto.
- L'iPad di Marco indietro di dieci minuti, appena dopo un messaggio del suo iPhone: lo stesso.
- Con l'orologio giusto l'ora dei messaggi resta quella vera; se GitHub non dice l'ora, i messaggi partono lo stesso."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
AVANTI = "(() => { if (window._vero) return; const ora = Date.now.bind(Date), N = Date, d = () => +(localStorage._avanti || 0); window._vero = ora; window.Date = new Proxy(N, { construct: (t, a) => a.length ? new t(...a) : new t(ora() + d()), get: (t, k) => k === 'now' ? () => ora() + d() : t[k] }); })()"
async def con_orologio(P): await P.context.add_init_script(AVANTI); await P.reload(); await finche(P, "() => window.FM && FM.stato.fase === 'ok'", None, 12000); await P.evaluate(TOGLI); await altrove(P)
async def sposta(P, minuti): await P.evaluate("m => { localStorage._avanti = m * 60000; }", minuti)
NL = '() => FM.nonLetti()'
ULTIMO = "() => { const m = FM.messaggi().slice(-1)[0]; return [m.x, Math.round((m.t - Date.now()) / 1000), !!m.s]; }"
async def legge(P, *altri): await chat(P); await finche(P, '() => FM.nonLetti() === 0'); await P.wait_for_timeout(600); await allinea(P); await altrove(P); await allinea(P, *altri); await suonate()
async def nuovo(P, B, testo, chi):
    await P.wait_for_timeout(700); s, = await suonate(B); await allinea(B); n, u = await B.evaluate(NL), await B.evaluate(ULTIMO)
    atteso([x['n'] for x in s] == [1] and n == 1, f'{chi}: suona e si conta: buste {[x["n"] for x in s]}, da leggere {n}'); atteso(u[0] == testo and abs(u[1]) <= 5 and not u[2], f'{chi}: con l\'ora vera, senza «scritto alle»: {u}'); return s
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c'); await allinea(R, B, C, R)
        for P in (R, B, C): await altrove(P)
        await collega(b, R); await allinea(B, C)
        for P in (R, B, C): await attiva(P)
        await allinea(R, B, C, R); await con_orologio(C); await suonate()
        # 0. l'orologio giusto
        await manda(C, 'Giusto'); await nuovo(C, B, 'Giusto', 'orologio giusto'); await legge(B, C)
        # 1. Carlo indietro di dieci e di venti minuti: risponde a un messaggio che Bice ha già letto, poi chiama tutti
        for m in (10, 20):
            await sposta(C, -m); await manda(R, f'Regia {m}'); await allinea(B, C); await legge(B, C); await manda(C, f'Carlo {m}'); await nuovo(C, B, f'Carlo {m}', f'indietro di {m} minuti'); await legge(B, C)
            await C.evaluate("() => { FM.chiamaTutti(0); return FM.sync(); }"); s = await nuovo(C, B, 'È pronto in tavola!', f'indietro di {m} minuti, chiama tutti'); atteso([(x.get('c') or ['', '', ''])[2] for x in s] == ['È pronto in tavola!'], f'ed è una chiamata: {s}')
            atteso(await finche(B, "() => (document.querySelector('.fm-fascia') || {}).textContent?.includes('È pronto in tavola!')"), 'con l\'app aperta c\'è la fascia'); await legge(B, C)
            # e chi riceve: un messaggio di adesso, letto una volta, resta letto
            await legge(C); await manda(R, f'A Carlo {m}'); await allinea(C); n = await C.evaluate(NL); await chat(C); await finche(C, '() => FM.nonLetti() === 0'); await C.wait_for_timeout(600); await altrove(C); dopo = []
            for _ in range(3): await C.wait_for_timeout(400); await allinea(C); dopo.append(await C.evaluate(NL))
            atteso(n == 1 and dopo == [0, 0, 0], f'indietro di {m} minuti, riceve: {n} da leggere, e una volta letto resta letto: {dopo}'); await allinea(B); await legge(B, C)
        await sposta(C, 0)
        # 2. i due apparecchi di Marco: scrive dall'iPhone, Bice legge, poi scrive dall'iPad che è indietro di dieci minuti
        I, eI = await regia(b, await R.evaluate("() => ['fm-r-cfg', localStorage['fm-r-cfg']]")); await altrove(I); await con_orologio(I); await allinea(I, R, I, B, C); await legge(B, R, I); await sposta(I, -10)
        await manda(R, 'Dal telefono'); await allinea(B); await legge(B, R, I); await manda(I, "Dall'iPad"); await nuovo(I, B, "Dall'iPad", 'iPad di Marco indietro')
        # 3. GitHub non dice l'ora: con l'orologio giusto non cambia niente
        global SCRITTO; SCRITTO = None; await legge(B, C); await manda(C, 'Senza ora'); await nuovo(C, B, 'Senza ora', "GitHub non dice l'ora")
        print('errori', eR, eB, eC, eI); await b.close()
asyncio.run(main())
