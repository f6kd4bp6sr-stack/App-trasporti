"""La cena di Natale che l'app di Marco metteva da sola in calendario (2/1/2027: non lo fa più, la data è passata). Su un suo dispositivo nuovo, se la cena era stata spostata, ne aggiungeva decine di copie nei dati. Il Calendario
ne mostrava una sola, quindi non si vedeva."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chat.py'), encoding='utf-8').read())
ICONA = "Object.defineProperty(navigator,'standalone',{get:()=>true,configurable:true})"
CENA = "() => FM.mio().cene.filter(x => x.id === 'natale26').map(x => x.q)"
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); await allinea(R, B, R); errori = [eR, eB]
        atteso(await R.evaluate("() => FM.mio().cene") == [], f'uno spazio nuovo parte senza una cena già passata: {await R.evaluate("() => FM.mio().cene")}')
        async def nuovo():
            """un altro dispositivo di Marco, collegato dall'icona come l'iPad"""
            I, e = await ctx(b); errori.append(e); await I.add_init_script(ICONA); await I.goto(await R.evaluate("() => FM.linkInstallazione('r')")); ok = await finche(I, "() => !!FM.cfg() && FM.stato.fase === 'ok'", ms=8000); await I.wait_for_timeout(400); atteso(ok, 'il dispositivo nuovo si collega'); return I
        # la cena com'è sul telefono di Marco da prima: messa dall'app, e poi spostata
        await R.evaluate("() => { localStorage.setItem('fm-r-natale26', '1'); if (!FM.mio().cene.length) FM.nuovoEvento({ id: 'natale26', k: 'cena', n: '🎄 Cena di Natale', q: '2026-12-24T19:00', per: 'tutti' }); FM.modificaEvento('natale26', { k: 'cena', n: '🎄 Cena di Natale', q: '2026-12-25T13:00', per: 'tutti' }); return FM.sync(); }"); await allinea(B)
        I = await nuovo(); v = await I.evaluate(CENA); atteso(v == ['2026-12-25T13:00'], f'sul dispositivo nuovo la cena è una sola, quella spostata: {len(v)} {v[:3]}')
        await allinea(I, R, B, I); v = [await P.evaluate(CENA) for P in (I, R)] + [await B.evaluate("() => FM.eventi().filter(x => x.id === 'natale26').map(x => x.q)")]; atteso(v == [['2026-12-25T13:00']] * 3, f'e resta una sola per tutti: {[len(x) for x in v]}')
        # chi aveva già le copie nei dati: alla prima apertura se ne vanno, da quel dispositivo e dallo spazio di famiglia, anche se l'altro non scrive niente
        await I.evaluate("() => { const m = FM.mio(), c = m.cene[0]; for (let i = 0; i < 40; i++) m.cene.push(Object.assign({}, c, { q: '2026-12-24T19:00', m: 0 })); FM.profilo({}); return FM.sync(); }"); v = await I.evaluate(CENA); atteso(len(v) == 41, f'le copie ci sono, come le lasciava la versione di prima: {len(v)}')
        await I.reload(); ok = await finche(I, "() => !!window.FM && FM.stato.fase === 'ok'", ms=8000); await I.wait_for_timeout(300); v = [await I.evaluate(CENA), await I.evaluate("() => JSON.parse(localStorage.getItem('fm-r-mio')).cene.filter(x => x.id === 'natale26').map(x => x.q)")]
        K = await nuovo(); v.append(await K.evaluate(CENA)); await allinea(R, I); v += [await P.evaluate(CENA) for P in (R, I)]; atteso(ok and v == [['2026-12-25T13:00']] * 5, f'riaperta l\'app le copie non ci sono più, e resta quella spostata: {[len(x) for x in v]} {[x[:1] for x in v]}')
        altri = await I.evaluate("() => { FM.nuovoEvento({ k: 'cena', n: 'Pizza', q: '2027-02-06T20:00', per: 'tutti' }); FM.nuovoEvento({ k: 'cena', n: 'Pizza', q: '2027-02-07T20:00', per: 'tutti' }); return FM.mio().cene.length; }"); await I.reload(); await finche(I, "() => !!window.FM && FM.stato.fase === 'ok'", ms=8000); v = await I.evaluate("() => FM.mio().cene.length"); atteso(altri == v == 3, f'due cene uguali messe a mano restano due: {altri} {v}')
        # tolta dal calendario: non torna
        await R.evaluate("() => { const m = FM.mio(); m.cene = m.cene.filter(x => x.id !== 'natale26'); m.via = (m.via || []).concat(['natale26']); FM.profilo({}); return FM.sync(); }"); J = await nuovo(); await allinea(I, J, R, B, J); v = [await P.evaluate("() => FM.eventi().filter(x => x.id === 'natale26').length") for P in (I, J, R, B)]; atteso(v == [0, 0, 0, 0], f'tolta, non la rimette nessuno: {v}')
        atteso(not any(errori), f'nessun errore del programma: {[x[:80] for e in errori for x in e][:3]}'); await b.close()
    print('fatta: cena di Natale, una sola')
asyncio.run(main())
