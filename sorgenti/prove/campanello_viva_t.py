"""Campanello · l'app messa via ma ancora viva, e la pagina che il service worker non trova (2/1/2027). Avvisi veri del browser.
- messa via, l'app può rileggere lo spazio di famiglia da sola (è arrivata una busta, parte il segno «letto», parte un messaggio): un invito che nessuno ha visto non diventa «già noto», e l'avviso del
  messaggio dopo ne parla ancora, come con l'app chiusa; il numero resta giusto;
- una chiamata eliminata subito non resta nel conto né tra gli avvisi, anche se l'app l'ha saputo prima di accorgersi della busta."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campana.py'), encoding='utf-8').read())
NUOVO = "async ([g, o]) => { const d = new Date(Date.now() + g * 864e5), e = FM.nuovoEvento({ k: 'cena', q: FM.iso(d) + 'T' + o, n: '', per: 'tutti' }); await FM.sync(); return e.id; }"
SPOSTA = "async ([id, o]) => { const v = FM.mio().cene.find(x => x.id === id); FM.modificaEvento(id, { k: v.k, n: v.n, d: v.d, x: v.x, per: v.per, q: v.q.slice(0, 11) + o }); await FM.sync(); }"
# il service worker trova la pagina, ma nascosta come sull'iPhone quando l'app è stata appena messa via
NASCOSTE = "() => { self._cerca = self._cerca || clients.matchAll.bind(clients); clients.matchAll = async o => (await self._cerca(o)).map(c => ({ url: c.url, id: c.id, visibilityState: 'hidden', focused: false, postMessage: m => c.postMessage(m), focus: () => c.focus() })); }"
CIECO = "() => { self._cerca = self._cerca || clients.matchAll.bind(clients); clients.matchAll = async () => []; }"
VEDE = "() => { clients.matchAll = self._cerca; }"
RISPONDE = "async () => { FM.invitiAperti().forEach(x => FM.rispondiCena(x.id, 'si', '')); await FM.sync(); }"
HA = "i => FM.eventi().some(e => e.id === i)"
API = '**/api.github.com/gists/**'
async def arriva(X, da, P):
    """quello che è partito per P arriva al suo telefono"""
    await da.wait_for_timeout(450); l, = await suonate(P); await X.consegna(*l); await da.wait_for_timeout(700); return l
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(channel='chromium'); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c'); await allinea(R, B, C, R)
        for P in (R, B, C): await altrove(P)
        await collega(b, R); await allinea(B, C); await attiva(B); await attiva(R); await allinea(R, B, C, R); T = await Telefono().prepara(B, 'family/b/'); M = await Telefono().prepara(R, 'muoviti/'); await suonate()
        # 1. la busta fa rileggere lo spazio all'app messa via: un invito nuovo, poi spostato, e ogni volta dopo un messaggio di un altro
        for k, (chi, X, P, altro, conta) in enumerate((('Bice', T, B, R, 1), ('Marco', M, R, B, 0))):
            await chat(P); await finche(P, "() => FM.nonLetti() === 0"); await P.evaluate(RISPONDE); await altrove(P); await allinea(C, altro); await suonate(); await X.W.evaluate(NASCOSTE); await P.evaluate(ESCE); await P.wait_for_timeout(300)
            i = await C.evaluate(NUOVO, [5 + k, '20:00']); await arriva(X, C, P); atteso(await finche(P, HA, i), f'{chi}: l\'app messa via ha riletto lo spazio (altrimenti questa prova non dice niente)'); atteso(await X.avvisi() == [['Carlo invita a una cena', 'Apri per rispondere']], f'{chi}: l\'invito: {await X.avvisi()}')
            await allinea(altro); await suonate(); await manda(altro, 'Chi porta il pane?'); await arriva(X, altro, P); a = await X.avvisi(); atteso(len(a) == 1 and a[0][1] == '1 messaggio da leggere · 1 invito' and await X.numero() == 1 + conta, f'{chi}: l\'avviso del messaggio nomina anche l\'invito mai visto: {a} numero {await X.numero()}')
            await C.evaluate(SPOSTA, [i, '20:30']); await arriva(X, C, P); await allinea(altro); await suonate(); await manda(altro, 'E il vino?'); await arriva(X, altro, P); a = await X.avvisi(); atteso(len(a) == 1 and a[0][1] == '2 messaggi da leggere · 1 invito' and await X.numero() == 2 + conta, f'{chi}: e quello spostato: {a} numero {await X.numero()}')
            # tornata davanti il conto è quello dell'app; da lì in poi l'invito è noto, e la busta dopo non lo ripete
            await X.W.evaluate(VEDE); await P.evaluate(RIENTRA); await P.wait_for_timeout(400); atteso(await P.evaluate("() => _pal.slice(-1)[0]") == 2 + conta, f'{chi}: tornata davanti, il numero: {await P.evaluate("() => _pal.slice(-1)[0]")}')
            await X.chiudi(); await allinea(altro); await suonate(); await manda(altro, 'Basta così'); await arriva(X, altro, X.Q); a = await X.avvisi(); atteso(len(a) == 1 and a[0][1] == '3 messaggi da leggere', f'{chi}: visto nell\'app, dell\'invito non si dice più: {a}'); await X.apri(); await allinea(P)

        # 2. uscendo parte un messaggio appena scritto, e con lui la rilettura: l'invito messo un attimo prima non l'ha visto nessuno
        await chat(B); await finche(B, "() => FM.nonLetti() === 0"); await B.evaluate(RISPONDE); await altrove(B); await allinea(R, C); await suonate(); parti = asyncio.Event() # le richieste di Bice aspettano: se no un controllo suo, per caso proprio adesso, le farebbe vedere l'invito prima di uscire
        async def aspetta(route): await parti.wait(); await route.fallback()
        await B.route(API, aspetta); i = await C.evaluate(NUOVO, [9, '20:00']); await C.wait_for_timeout(450)
        prima = await B.evaluate(HA, i); await B.evaluate("() => { FM.invia('Arrivo'); }"); await B.evaluate(ESCE); parti.set(); atteso(not prima and await finche(B, HA, i, 6000), 'uscendo l\'app si rilegge da sola, e l\'invito prima non c\'era'); await B.wait_for_timeout(500)
        await T.chiudi(); l, = await suonate(T.Q); await T.consegna(*l); a = (await T.avvisi())[-1:]; await allinea(R); await suonate(); await manda(R, 'Bene'); await arriva(T, R, T.Q); atteso(a == [['Carlo invita a una cena', 'Apri per rispondere']] and (await T.avvisi())[-1][1] == '1 messaggio da leggere · 1 invito' and await T.numero() == 2, f'l\'invito suona, e l\'avviso dopo lo nomina: {a} {await T.avvisi()} numero {await T.numero()}'); await T.apri(); await allinea(B)

        # 3. il service worker non trova l'app, che è lì davanti. Una chiamata fatta per sbaglio ed eliminata subito: l'app la sa già tolta quando si accorge della busta, e mette a posto conto e avvisi
        await chat(B); await finche(B, "() => FM.nonLetti() === 0"); await B.evaluate(RISPONDE); await altrove(B); await allinea(B, C); await T.W.evaluate(CIECO); await suonate(); i = await C.evaluate("async () => { FM.chiamaTutti(0); const i = FM.mio().msgs.slice(-1)[0].id; await FM.sync(); return i; }"); await C.wait_for_timeout(400); l, = await suonate(T.Q)
        await C.evaluate("i => { FM.eliminaMsg(i); return FM.sync(); }", i); await suonate(); await T.consegna(*l); s = await T.stato(); atteso(len(s.get('m', [])) == 1 and len(await T.avvisi()) == 1, f'la busta della chiamata già eliminata arriva lo stesso: {s.get("m")} {await T.avvisi()}')
        await B.evaluate("() => FM.sync()"); ok = False
        for _ in range(28):
            await B.wait_for_timeout(500); s = await T.stato()
            if not s.get('m') and not s.get('c') and not await T.avvisi(): ok = True; break
        atteso(ok and await B.evaluate("() => _pal.slice(-1)[0]") == 0, f'entro una dozzina di secondi non ce n\'è più traccia: {s.get("m")} {s.get("c")} {await T.avvisi()} numero {await B.evaluate("() => _pal.slice(-1)[0]")}')
        print('errori', eR, eB, eC); await b.close()
asyncio.run(main())
