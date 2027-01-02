"""Campanello · l'app di Marco con la memoria del telefono piena (2/1/2027). Avvisi veri del browser.
La copia di quello che hanno scritto gli altri non ci sta più: riaperta senza rete, l'app non sa chi ha un telefono da far suonare né che cosa c'è da leggere. Gli avvisi da mandare restano in attesa, numero e
avviso restano com'erano. Da solo nello spazio di famiglia, invece, Marco non resta bloccato: il numero si scrive e non aspetta niente."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
RIEMPI = "() => { let i = 0; for (const lungo of [200000, 20000, 2000, 200, 20, 2]) for (;;) { try { localStorage.setItem('zz' + i, 'x'.repeat(lungo)); i++; } catch (e) { break; } } return i; }"
CODA = "() => JSON.parse(localStorage['fm-r-suona'] || '{}')"
COPIA = "() => localStorage['fm-r-tutti'] !== undefined"
CENA = "() => { FM.nuovoEvento({ k: 'cena', q: FM.iso(new Date(Date.now() + 3 * 864e5)) + 'T20:00', n: '', per: 'tutti' }); return FM.sync(); }"
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(channel='chromium')
        # 1. Marco da solo: in famiglia non è ancora entrato nessuno
        R, eR = await regia(b); await altrove(R); await collega(b, R); await attiva(R); await allinea(R); await R.evaluate("() => { _pal.length = 0; FM.pallino(3); }"); await R.wait_for_timeout(400)
        atteso(3 in await R.evaluate("() => _pal"), f'da solo, il numero si scrive: {await R.evaluate("() => _pal")}'); await R.evaluate(CENA); await R.wait_for_timeout(500); atteso(await R.evaluate(CODA) == {}, f'e non resta niente ad aspettare: {await R.evaluate(CODA)}')
        B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c'); await allinea(R, B, C, R)
        for P in (B, C): await altrove(P)
        await attiva(B); await attiva(C); await C.evaluate("() => { FM.richiesta('Vorrei una pagina nuova'); return FM.sync(); }"); await B.evaluate("async () => { FM.invitiAperti().forEach(x => FM.rispondiCena(x.id, 'si', '')); await FM.sync(); }"); await allinea(C, R, B, C, R); M = await Telefono().prepara(R, 'muoviti/'); await suonate(); giu = {'v': False}
        async def rete(route):
            if giu['v']: return await route.abort('internetdisconnected')
            await route.fallback()
        await R.context.route('https://api.github.com/**', rete)

        # 2. il messaggio è arrivato nello spazio, la busta no (il servizio è spento). Riaperta senza rete, e messa via: aspetta ancora. Tornata la rete suona a tutti e due
        await R.evaluate(RIEMPI); CF['giù'] = True; await manda(R, 'Porto il pane'); await R.wait_for_timeout(700); await allinea(B); q = await R.evaluate(CODA)
        atteso(len(q) == 1 and not await R.evaluate(COPIA) and await B.evaluate("() => FM.messaggi().some(m => m.x === 'Porto il pane')"), f'il messaggio è arrivato, l\'avviso aspetta, la copia degli altri è andata (altrimenti questa prova non dice niente): {q} {await R.evaluate(COPIA)}')
        giu['v'] = True; await R.reload(); await finche(R, "() => window.FM && FM.stato.fase === 'errore'", None, 12000); await R.wait_for_timeout(500); atteso(list(await R.evaluate(CODA)) == list(q), f'riaperta senza rete aspetta ancora: {await R.evaluate(CODA)}')
        await R.evaluate(ESCE); await R.wait_for_timeout(300); atteso(list(await R.evaluate(CODA)) == list(q), f'e anche messa via: {await R.evaluate(CODA)}'); await suonate(); giu['v'] = CF['giù'] = False; await R.evaluate(RIENTRA); s = [[], []]
        for _ in range(16):
            await R.wait_for_timeout(500); s = [x + y for x, y in zip(s, await suonate(B, C))]
            if all(s): break
        atteso([[x['da'], x['n']] for x in s[0]] == [['Marco', 1]] and [[x['da'], x['n']] for x in s[1]] == [['Marco', 1]], f'tornata la rete suona a tutti e due, una volta: {s}'); await R.wait_for_timeout(300); atteso(await R.evaluate(CODA) == {}, 'e non resta niente da mandare')

        # 3. ad app chiusa il numero dice 2 (un messaggio e una richiesta). Aperta senza rete non scende, e l'avviso resta; tornata la rete lo conta l'app
        await allinea(C); await suonate(); await M.chiudi(); await manda(C, 'Ciao'); await C.wait_for_timeout(450); l, = await suonate(M.Q); await M.consegna(*l); a = await M.avvisi(); atteso(await M.numero() == 2 and len(a) == 1, f'ad app chiusa: {await M.numero()} {a}')
        giu['v'] = True; await M.apri(); await R.wait_for_timeout(700); p = await R.evaluate("() => _pal"); await R.evaluate(ESCE); await R.wait_for_timeout(400); d = await R.evaluate("() => _pal"); atteso(not await R.evaluate(COPIA) and [x for x in d if x != 2] == [] and await M.avvisi() == a, f'aperta senza rete, il numero sull\'icona resta 2 e l\'avviso c\'è ancora: {p} {d} {await M.avvisi()}')
        giu['v'] = False; await R.evaluate(RIENTRA); await R.wait_for_timeout(500); atteso(await R.evaluate("() => _pal.slice(-1)[0]") == 2 and await R.evaluate("() => FM.nonLetti()") == 1, f'tornata la rete lo conta l\'app: {await R.evaluate("() => _pal")}')
        print('errori', eR, eB, eC); await b.close()
asyncio.run(main())
