"""Primo collegamento con la rete che manca (2/1/2027). Letto l'invito il telefono è già collegato: se la prima lettura dei dati non riesce il motore riprova da solo, ma la pagina restava su «Non riuscito»; l'invito, ormai
usato, non valeva più, e si entrava solo riaprendo l'app. Adesso la pagina segue il collegamento vero: aspetta la rete e poi entra da sola, anche se intanto l'app è stata chiusa. «Non riuscito» resta per i codici sbagliati,
e «Ricollega con un nuovo codice» non si chiude da sé per il collegamento che c'era già."""
import os, json, base64
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chat.py'), encoding='utf-8').read())
ICONA = "Object.defineProperty(navigator,'standalone',{get:()=>true,configurable:true})"
# tutto quello che la pagina del collegamento dice, in ordine
DETTO = """(() => { window._detto = []; const g = () => { const e = document.getElementById('err'), t = e ? e.textContent : ''; if (t && _detto[_detto.length - 1] !== t) _detto.push(t); }; new MutationObserver(g).observe(document, { subtree: true, childList: true, characterData: true }); })()"""
ASPETTA, GIU, MIO = 'Manca la rete: appena torna mi collego da sola.', 'GitHub non risponde (errore 502): tra poco riprovo da sola.', 'Mi collego…'
DENTRO = "() => { const n = document.getElementById('nav'); return !!n && !n.hidden && FM.stato.fase === 'ok' && !document.getElementById('cod'); }"
TORNA = "() => dispatchEvent(new Event('online'))"
SVELTO = "(() => { const st = window.setTimeout; window.setTimeout = (f, ms, ...a) => st(f, ms >= 12000 && ms < 60000 ? ms / 20 : ms, ...a); })()" # le attese lunghe (dodici secondi e più) passano venti volte più in fretta
INTERNET = 'Non riuscito: serve internet per collegarsi: riprova tra poco'
# si passa a un'altra app, e si torna dopo ms
VIA = "([v, ms]) => { Object.defineProperty(document, 'hidden', { get: () => v, configurable: true }); document.dispatchEvent(new Event('visibilitychange')); if (v) { const D = Date.now.bind(Date); Date.now = () => D() + ms; } }"
# la fotocamera finta: inquadra quello che c'è in _qr
CAMERA = "q => { navigator.mediaDevices.getUserMedia = async () => { const c = document.createElement('canvas'), x = c.getContext('2d'); c.width = c.height = 300; setInterval(() => x.fillRect(Math.random() * 90, 0, 9, 9), 50); return c.captureStream(20); }; window.jsQR = () => ({ data: q }); }"
NASCOSTA = "Object.defineProperty(document, 'hidden', { get: () => true, configurable: true })"
# la memoria dell'app non accetta più una certa voce
PIENA = "r => { const s = Storage.prototype.setItem, v = new RegExp(r); window._no = 0; Storage.prototype.setItem = function (k, x) { if (!window._libera && v.test(k + '=' + x)) { _no++; throw new DOMException('pieno', 'QuotaExceededError'); } return s.call(this, k, x); }; }"
def invito(link): return json.loads(base64.urlsafe_b64decode(link.split('FM2:')[1] + '==='))['g']
class Rete:
    """la rete di un telefono: conta le letture dell'invito e dello spazio, e quelle dello spazio (o tutto) le fa mancare"""
    def __init__(self, gid): self.gid, self.spazio, self.inviti, self.cade, self.tutto, self.stato, self.lento, self.male, self.appeso, self.ferme, self.letti = gid, 0, 0, 0, False, 0, 0, 0, False, [], []
    async def rotta(self, route):
        r = route.request; lettura = r.method == 'GET' and '/gists/' in r.url; qui = lettura and r.url.split('?')[0].endswith('/gists/' + self.gid); self.spazio += qui; self.inviti += lettura and not qui
        if lettura and not qui: self.letti.append(r.url.split('?')[0].split('/')[-1])
        if self.tutto or qui and self.cade > 0: self.cade -= qui; return await route.abort('internetdisconnected')
        if qui and self.stato: return await route.fulfill(status=self.stato, json={'message': 'API rate limit exceeded'} if self.stato == 429 else {})
        if lettura and not qui and self.male: return await route.fulfill(status=self.male, json={})
        if lettura and not qui and self.appeso: self.ferme.append(route); return # nessuna risposta, mai
        if lettura and not qui and self.lento: await asyncio.sleep(self.lento)
        await route.fallback()
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); gid = await R.evaluate("() => FM.cfg().gist"); errori = []
        for k in 'abcdef': await assegna(R, k)
        await allinea(R)
        async def telefono(k, icona=True, apri=True, prima=''):
            """un telefono nuovo col link di Regia, aperto dall'icona (si collega da solo) o nel browser (si incolla il codice)"""
            P, e = await ctx(b); errori.append(e); N = Rete(gid); await P.context.route('https://api.github.com/**', N.rotta); await P.add_init_script(DETTO + ';' + prima); link = await R.evaluate("k => FM.linkInstallazione(k)", k)
            if icona: await P.add_init_script(ICONA)
            await P.goto(link); await P.wait_for_timeout(500)
            if not icona: await P.click('[data-a=b]')
            if apri: await accetta(P)
            if not icona: await P.fill('#cod', link)
            return P, N, link
        async def inquadra_ora(P, x): await P.evaluate(CAMERA, x); await P.click('[data-a=scan]'); await finche(P, "() => !!document.querySelector('#cam video')"); await finche(P, "() => !document.querySelector('#cam video')")
        async def accetta(P): await P.click('[data-a=ok]'); await P.wait_for_timeout(100)
        async def entrato(P, chi, ms=6000):
            ok = await finche(P, DENTRO, ms=ms); d = await P.evaluate("() => _detto"); atteso(ok and not [x for x in d if 'Non riuscito' in x], f'{chi}: si entra da soli, senza «Non riuscito»: entrato {ok}, detto {d}')
            atteso(await P.evaluate("() => [localStorage[`fm-${FM.cfg().me}-codice`], localStorage[`fm-${FM.cfg().me}-passo`]]") in (['null', '4'], [None, '4']), f'{chi}: il codice usato non resta da parte'); return d
        async def dall_icona(): # ---- 1. dall'icona: la prima lettura non riesce, un attimo dopo sì ----
            P, N, _ = await telefono('a', apri=False); N.cade = 1; await accetta(P); atteso(await finche(P, "t => _detto.includes(t)", ASPETTA), f'dall\'icona: dice che manca la rete e che ci pensa da sola: {await P.evaluate("() => _detto")}')
            await P.evaluate(TORNA); await entrato(P, 'dall\'icona'); atteso(N.inviti == 1, f'dall\'icona: l\'invito si legge una volta sola: {N.inviti}')
        async def col_codice(): # ---- 2. col codice incollato, la rete manca più a lungo: un altro tocco sul tasto, poi l'app chiusa e riaperta ----
            P, N, _ = await telefono('b', icona=False); N.cade = 99; await P.click('[data-a=inc]'); atteso(await finche(P, "t => document.getElementById('err').textContent === t", ASPETTA), f'col codice: aspetta la rete: {await P.evaluate("() => _detto")}')
            N.tutto = True; await P.click('[data-a=inc]'); await P.wait_for_timeout(700); t = await P.inner_text('#err'); atteso(t == ASPETTA, f'col codice: un altro tocco senza rete non dice che è andata male: {t!r}')
            await P.reload(); await P.wait_for_timeout(900); t = await P.inner_text('#err'); atteso(t == ASPETTA, f'col codice: riaperta senza rete aspetta ancora: {t!r}')
            N.tutto, N.cade = False, 0; prima = N.inviti; await P.click('[data-a=inc]'); await entrato(P, 'col codice, riaperta: il tasto riprova subito, anche con la casella vuota', ms=2500); atteso(N.inviti == prima, f'col codice: riaperta non usa di nuovo l\'invito: {N.inviti - prima}')
        async def icona_riaperta(): # ---- 3. come sopra ma dall'icona, dove il codice è da parte e si usava di nuovo da sé ----
            P, N, link = await telefono('c', apri=False); N.cade = 99; await accetta(P); atteso(await finche(P, "t => _detto.includes(t)", ASPETTA), 'icona riaperta: aspetta la rete'); await P.goto('about:blank'); await P.goto(link); await P.wait_for_timeout(900); d = await P.evaluate("() => _detto")
            atteso(d and d[-1] == ASPETTA and N.inviti == 1, f'icona riaperta: aspetta ancora, senza usare di nuovo l\'invito: {d}, letture dell\'invito {N.inviti}'); N.cade = 0; await P.evaluate(TORNA); await entrato(P, 'icona riaperta'); atteso(N.inviti == 1, f'icona riaperta: l\'invito si è letto una volta sola: {N.inviti}')
        async def github_giu(): # ---- 4. GitHub in errore: passa da solo anche quello. Lo spazio che non c'è più no: lì serve un link nuovo ----
            P, N, _ = await telefono('d', icona=False); N.stato = 502; await P.click('[data-a=inc]'); atteso(await finche(P, "t => document.getElementById('err').textContent === t", GIU), f'GitHub in errore: lo dice, con la causa: {await P.evaluate("() => _detto")}')
            N.stato = 429; await P.evaluate(TORNA); atteso(await finche(P, "() => /^GitHub chiede una pausa: riprovo alle \\d\\d:\\d\\d$/.test(document.getElementById('err').textContent)"), f'GitHub chiede una pausa: dice fino a quando: {await P.evaluate("() => _detto")}'); await P.evaluate("() => { const D = Date.now.bind(Date); Date.now = () => D() + 61000; }") # è passato il minuto di pausa
            N.stato = 401; await P.evaluate(TORNA); atteso(await finche(P, "() => document.getElementById('err').textContent === 'Non riuscito: chiave GitHub non valida'"), f'chiave non valida: non fa aspettare per niente: {await P.evaluate("() => _detto")}')
            N.stato = 404; await P.evaluate(TORNA); atteso(await finche(P, "() => document.getElementById('err').textContent === 'Non riuscito: spazio di famiglia non trovato'"), f'spazio sparito: non fa aspettare per niente: {await P.evaluate("() => _detto")}')
            await P.fill('#cod', 'FM2:abc'); await P.click('[data-a=inc]'); await P.wait_for_timeout(300); t = await P.inner_text('#err'); atteso(t == 'Non riuscito: codice incompleto', f'spazio sparito: di un altro codice dice che cosa non va: {t!r}')
            N.stato = 0; await P.fill('#cod', await R.evaluate("() => FM.linkInstallazione('d')")); await P.click('[data-a=inc]'); atteso(await finche(P, DENTRO, ms=6000), 'spazio sparito: con un link nuovo si entra')
        async def sbagliato(): # ---- 5. codici che non vanno: niente è collegato, la pagina resta e si riprova ----
            P, N, link = await telefono('e', icona=False); await P.fill('#cod', 'ciao'); await P.click('[data-a=inc]'); await P.wait_for_timeout(300); t = await P.inner_text('#err'); atteso(t.startswith('Non riuscito: codice non riconosciuto'), f'codice sbagliato: lo dice: {t!r}')
            N.tutto = True; await P.fill('#cod', link); await P.click('[data-a=inc]'); await P.wait_for_timeout(500); t = await P.inner_text('#err'); atteso(t == 'Non riuscito: serve internet per collegarsi: riprova tra poco' and await P.evaluate("() => !FM.cfg()"), f'senza rete dall\'inizio: non è collegato, e lo dice: {t!r}')
            await P.evaluate("() => FM.sync()"); await P.wait_for_timeout(300); atteso(await P.input_value('#cod') == link, 'e il codice resta scritto'); await P.evaluate("() => render()"); await P.wait_for_timeout(200); atteso(await P.input_value('#cod') == link and await P.inner_text('#err') == INTERNET, 'anche se la pagina si ridisegna'); N.tutto = False; await P.click('[data-a=inc]'); atteso(await finche(P, DENTRO, ms=6000), 'tornata la rete, un altro tocco e si entra')
        async def ridisegno(): # ---- 6. la pagina si ridisegna a metà (arriva l'elenco dei moduli): il collegamento in corso resta uno, e la pagina lo segue ----
            P, N, _ = await telefono('f', apri=False); N.lento = 1.5; await accetta(P); await P.wait_for_timeout(200); await P.evaluate("() => render()"); await P.wait_for_timeout(200); t = await P.inner_text('#err'); atteso(t == MIO, f'ridisegnata a metà: dice ancora che si collega: {t!r}'); t = await P.input_value('#cod'); atteso(t == '', f'ridisegnata a metà: il codice dell\'icona non si scrive nella casella: {t[:12]!r}')
            await P.click('[data-a=inc]'); await P.wait_for_timeout(200); t = await P.inner_text('#err'); atteso(t == MIO, f'mentre si collega un altro tocco sul tasto non conta: {t!r}')
            await entrato(P, 'ridisegnata a metà'); atteso(N.inviti == 1, f'ridisegnata a metà: l\'invito si usa una volta sola: {N.inviti}')
        async def ipad(): # ---- l'iPad di Marco: la pagina è un'altra, la frase la stessa ----
            P, e = await ctx(b); errori.append(e); N = Rete(gid); N.cade, N.appeso = 99, True; await P.context.route('https://api.github.com/**', N.rotta); await P.add_init_script(ICONA + ';' + SVELTO); await P.goto(await R.evaluate("() => FM.linkInstallazione('r')")); DICE = "() => (document.querySelector('#fmCorpo [role=status]') || {}).textContent"
            atteso(await finche(P, "t => (document.querySelector('#fmCorpo [role=status]') || {}).textContent === t", INTERNET), f'iPad: l\'invito non risponde mai: dopo un po\' lo dice, col tasto per riprovare: {await P.evaluate(DICE)!r}'); ALTRO = "() => !!document.querySelector('#fmCorpo [data-a=altro]')"; atteso(await P.evaluate(ALTRO), 'iPad: e anche quello per incollarne un altro'); N.appeso = False; await P.click('#fmCorpo [data-a=riprova]')
            atteso(await finche(P, "t => (document.querySelector('#fmCorpo [role=status]') || {}).textContent === t", ASPETTA), f'iPad: aspetta la rete: {await P.evaluate(DICE)!r}'); atteso(not await P.evaluate(ALTRO), 'iPad: mentre aspetta non offre di incollarne un altro: lì non c\'è una casella'); N.tutto = True; await P.click('#fmCorpo [data-a=riprova]'); await P.wait_for_timeout(700); t = await P.evaluate(DICE)
            atteso(t == ASPETTA, f'iPad: «Riprova» senza rete non dice che è andata male: {t!r}'); N.tutto, N.cade, N.stato = False, 0, 502; await P.evaluate(TORNA); atteso(await finche(P, "t => (document.querySelector('#fmCorpo [role=status]') || {}).textContent === t", GIU), f'iPad: se intanto cambia la causa, la frase cambia: {await P.evaluate(DICE)!r}'); N.stato = 0; await P.evaluate(TORNA); atteso(await finche(P, "() => /Muoviti è collegata/.test(document.querySelector('#fmCorpo').innerText)", ms=6000), 'iPad: tornata la rete si collega da sola')
        async def ipad_via(): # ---- l'iPad lasciato prima che la pagina fosse pronta: il motore non l'ha vista nascondersi, e tornando la richiesta si tronca. Si rifà lo stesso ----
            P, e = await ctx(b); errori.append(e); N = Rete(gid); N.appeso = True; await P.context.route('https://api.github.com/**', N.rotta); await P.add_init_script(ICONA + ';' + NASCOSTA); await P.goto(await R.evaluate("() => FM.linkInstallazione('r')")); await P.wait_for_timeout(900); atteso(len(N.ferme) == 1, f'iPad lasciato subito: intanto legge l\'invito: {len(N.ferme)}')
            N.appeso = False; await P.evaluate(VIA, [False, 0]); N.cade = 99; await N.ferme[0].abort('connectionreset'); DICE = "() => (document.querySelector('#fmCorpo [role=status]') || {}).textContent"; atteso(await finche(P, "t => (document.querySelector('#fmCorpo [role=status]') || {}).textContent === t", ASPETTA), f'iPad lasciato subito: tornando rilegge l\'invito da solo: {await P.evaluate(DICE)!r}')
            await R.evaluate("() => FM.linkInstallazione('r')"); prima = N.inviti; N.cade = 0
            if await P.query_selector('#fmCorpo [data-a=riprova]'): await P.click('#fmCorpo [data-a=riprova]')
            atteso(await finche(P, "() => /Muoviti è collegata/.test(document.querySelector('#fmCorpo').innerText)", ms=2500) and N.inviti == prima, f'iPad: «Riprova» rilegge i dati, non l\'invito (che intanto è stato sostituito): {N.inviti - prima} {await P.evaluate(DICE)!r}')
        async def ipad_pieno(): # ---- la memoria dell'iPad non accetta il collegamento: lo dice, coi due tasti, e liberata la memoria si riprova ----
            P, e = await ctx(b); errori.append(e); N = Rete(gid); await P.context.route('https://api.github.com/**', N.rotta); await P.add_init_script(ICONA + ';(' + PIENA + ")('^fm-r-cfg=')"); await P.goto(await R.evaluate("() => FM.linkInstallazione('r')")); await finche(P, "() => _no > 0"); await P.wait_for_timeout(900)
            x = await P.evaluate("() => [document.querySelector('#fmCorpo [role=status]').textContent, ...[...document.querySelectorAll('#fmCorpo button')].map(b => b.innerText.trim())]"); atteso(x == ['Non riuscito: il dispositivo non riesce a salvare il collegamento', 'Riprova', 'Incolla un altro collegamento'], f'iPad con la memoria piena: lo dice: {x}')
            await P.evaluate("() => { _libera = true; }"); await P.click('#fmCorpo [data-a=riprova]'); atteso(await finche(P, "() => /Muoviti è collegata/.test(document.querySelector('#fmCorpo').innerText)", ms=4000), f'iPad, liberata la memoria «Riprova» collega: {await P.inner_text("#fmCorpo")!r}')
        async def qr(): # ---- 6h. l'icona porta un link sostituito e si inquadra il QR di quello nuovo, ma la rete manca: il tasto poi riprova quello del QR (la casella resta vuota) ----
            P, N, _ = await telefono('e', apri=False); nuovo = await R.evaluate("() => FM.linkInstallazione('e')"); N.appeso = True; await accetta(P); await finche(P, "t => document.getElementById('err').textContent === t", MIO); await inquadra_ora(P, nuovo)
            await P.click('[data-a=inc]'); await P.wait_for_timeout(150); N.appeso, N.tutto = False, True; await N.ferme[0].fulfill(status=404, json={}) # col riquadro vuoto il tocco vuol dire «riprova»: mentre sta già provando non conta, e non toglie il posto al QR
            atteso(await finche(P, "t => document.getElementById('err').textContent === t", INTERNET), f'QR senza rete: lo dice: {await P.evaluate("() => _detto")}'); atteso(N.letti[-1] == invito(nuovo), 'inquadrato mentre provava il codice dell\'icona, e toccato il tasto a vuoto: il QR si prova lo stesso'); N.tutto, N.male = False, 500; await P.evaluate("() => render()") # la pagina si ridisegna da sola quando arriva l'elenco dei moduli
            atteso(await finche(P, "() => document.getElementById('err').textContent === 'Non riuscito: errore 500'") and N.letti[-1] == invito(nuovo), f'ridisegnata, la pagina riprova il QR e non il codice dell\'icona; se GitHub risponde male lo dice: {await P.evaluate("() => _detto")}'); N.male, N.cade = 0, 99; prima = N.inviti; await P.click('[data-a=inc]'); atteso(await finche(P, "t => document.getElementById('err').textContent === t", ASPETTA) and N.inviti == prima + 1 and N.letti[-1] == invito(nuovo), f'QR senza rete: tornata la rete il tasto riprova quello: {N.inviti - prima} {await P.evaluate("() => _detto")}')
            N.cade = 0; await P.evaluate("() => { const b = document.querySelector('[data-a=inc]'); if (b) b.click(); }") # se il motore ha riprovato da solo un istante prima, il tasto non c'è già più
            atteso(await finche(P, DENTRO, ms=2500) and N.inviti == prima + 1, f'QR letto, mancano i dati: il tasto rilegge quelli e non il codice dell\'icona: {N.inviti - prima} {await P.evaluate("() => _detto")}')
        async def appeso(): # ---- 6a. l'invito non risponde mai: la pagina non resta ferma, e il tasto riprova ----
            P, N, _ = await telefono('a', apri=False, prima=SVELTO); N.appeso = True; await accetta(P); ok = await finche(P, "t => document.getElementById('err').textContent === t", INTERNET); atteso(ok and N.inviti == 1, f'invito appeso: dopo un po\' lo dice, senza aspettare un altro giro: {N.inviti} {await P.evaluate("() => _detto")}')
            await P.fill('#cod', 'ciao'); await P.click('[data-a=inc]'); await P.wait_for_timeout(300); t = await P.inner_text('#err'); atteso(t.startswith('Non riuscito: codice non riconosciuto'), f'invito appeso: un codice sbagliato scritto a mano si rifiuta: {t!r}'); await P.fill('#cod', '')
            N.appeso = False; await P.click('[data-a=inc]'); atteso(await finche(P, DENTRO, ms=3000), f'invito appeso: tolto quello, un altro tocco riprova il codice dell\'icona e si entra: {await P.evaluate("() => _detto")}')
        async def secondo_codice(): # ---- 6b. l'icona porta un invito sostituito; mentre lo prova si incolla quello nuovo: vale quello ----
            P, N, _ = await telefono('b', apri=False); nuovo = await R.evaluate("() => FM.linkInstallazione('b')"); N.lento = 1.5; await accetta(P); await P.wait_for_timeout(200); await P.fill('#cod', nuovo); await P.click('[data-a=inc]'); await P.wait_for_timeout(300)
            t = await P.inner_text('#err'); atteso(t == MIO, f'secondo codice: si collega: {t!r}'); await entrato(P, 'secondo codice'); atteso(N.inviti == 2, f'secondo codice: un invito per volta: {N.inviti}')
        async def annullata(): # ---- 6c. riaperta l'app, «Annulla, resto collegato» mentre aspetta, e più tardi «Ricollega»: il codice dell'icona, ormai usato, non torna ----
            P, N, link = await telefono('c', apri=False); N.cade = 99; await accetta(P); await finche(P, "t => _detto.includes(t)", ASPETTA); await P.reload(); await P.wait_for_timeout(900); await P.click('[data-a=annulla]'); await P.wait_for_timeout(300); x = await P.evaluate("() => localStorage['fm-c-codice']"); atteso(x in ('null', None), f'annullata: il codice dell\'icona non resta da parte: {str(x)[:12]}')
            await P.evaluate("c => { localStorage['fm-c-codice'] = JSON.stringify(c); apri('imp'); }", link) # un telefono che ce l'ha ancora dalla versione di prima
            await P.wait_for_timeout(300); prima = N.inviti; await P.click('[data-a=ricollega]'); await P.wait_for_timeout(700)
            t = [await P.input_value('#cod'), await P.inner_text('#err')]; atteso(t == ['', ''] and N.inviti == prima, f'annullata: «Ricollega» parte da una pagina vuota: {t} {N.inviti - prima}')
            # un codice in prova, un altro dato intanto, e «Annulla»: il secondo non si prova più
            dal = await P.evaluate("() => FM.cfg().dal"); nuovo = await R.evaluate("() => FM.linkInstallazione('c')"); N.lento = .8; await P.fill('#cod', link); await P.click('[data-a=inc]'); await P.fill('#cod', nuovo); await P.click('[data-a=inc]'); await P.click('[data-a=annulla]'); await P.wait_for_timeout(2200)
            atteso(N.inviti == prima + 1 and await P.evaluate("() => FM.cfg().dal") == dal, f'annullata: il codice che aspettava il suo turno non si prova: {N.inviti - prima}'); N.lento = 0; await P.evaluate("() => apri('imp')"); await P.wait_for_timeout(300); await P.click('[data-a=ricollega]'); await P.wait_for_timeout(300)
            # riuscito subito, si torna nelle Impostazioni: lì la riga dell'esito è quella di Face ID, e del collegamento non dice niente
            N.cade = 0; await P.fill('#cod', await R.evaluate("() => FM.linkInstallazione('c')")); await P.click('[data-a=inc]'); atteso(await finche(P, DENTRO, ms=6000), 'annullata: col link nuovo si entra'); await P.wait_for_timeout(300); t = await P.evaluate("() => document.getElementById('main').innerText"); atteso('Ricevi' in t or 'Face ID' in t, 'e si torna nelle Impostazioni'); atteso(MIO not in t and 'Non riuscito' not in t, 'ricollegato: nelle Impostazioni non resta scritto che si sta collegando')
        async def rovinato(): # ---- 6d. il proprio file nello spazio di famiglia non si legge: da solo non passa, e non si promette di riprovare ----
            P, N, _ = await telefono('d', icona=False); f = G[gid]['d.fm']; buono = f['content']; f['content'] = 'FM1.rovinato'; await P.click('[data-a=inc]'); ok = await finche(P, "() => /^Non riuscito: il tuo file di famiglia non si legge/.test(document.getElementById('err').textContent)"); atteso(ok, f'file rovinato: lo dice: {await P.evaluate("() => _detto")}')
            f['content'] = buono; await P.click('[data-a=inc]'); atteso(await finche(P, DENTRO, ms=3000), f'file tornato a posto: lo stesso tocco, e si entra: {await P.evaluate("() => _detto")}'); atteso(N.inviti == 1, f'senza rileggere l\'invito, che non vale più: {N.inviti}')
        async def piena(): # ---- 6e. la memoria dell'app non accetta il collegamento, o il passo fatto: lo dice, e non si pianta ----
            P, N, _ = await telefono('e', icona=False); await P.evaluate(PIENA, '-cfg='); await P.click('[data-a=inc]'); await finche(P, "() => _no > 0"); await P.wait_for_timeout(900); t = await P.inner_text('#err'); atteso(t == 'Non riuscito: il telefono non riesce a salvare il collegamento', f'memoria piena: lo dice: {t!r} {await P.evaluate("() => _detto")}')
            Q, M, _ = await telefono('f', icona=False); await Q.evaluate(PIENA, '-passo=4'); await Q.click('[data-a=inc]'); await finche(Q, "() => FM.stato.fase === 'ok'"); await Q.wait_for_timeout(600); n = await Q.evaluate("() => _no"); atteso(0 < n < 5 and await Q.evaluate("() => !!document.getElementById('cod')"), f'memoria piena: la pagina non chiama sé stessa senza fine: {n}')
        await asyncio.gather(dall_icona(), col_codice(), icona_riaperta(), github_giu(), sbagliato(), ridisegno(), ipad())
        async def usato(): # ---- 6f. il link dell'icona è stato sostituito: la pagina chiede un link nuovo, e quello incollato nella casella si legge al primo tocco. Anche dopo averne incollato a mano uno vecchio ----
            P, N, vecchio = await telefono('a', apri=False); nuovo = await R.evaluate("() => FM.linkInstallazione('a')"); await accetta(P); CHIEDE = "() => /^Non riuscito: questo link è già stato usato/.test(document.getElementById('err').textContent)"; atteso(await finche(P, CHIEDE), f'link sostituito: lo dice: {await P.evaluate("() => _detto")}')
            async def incolla(x): r = await P.locator('#cod').bounding_box(); await P.mouse.click(r['x'] + r['width'] / 2, r['y'] + r['height'] / 2); await P.keyboard.insert_text(x); await P.click('[data-a=inc]'); await P.wait_for_timeout(600)
            await incolla(vecchio); t = await P.input_value('#cod'); atteso(await P.evaluate(CHIEDE) and not t, f'link sostituito: incollato a mano, quello vecchio non resta nella casella: {t[:12]!r} {await P.evaluate("() => _detto")}')
            # quello vecchio incollato è ancora in prova (linea lenta) quando si inquadra il QR di quello nuovo, e si tocca il tasto con la casella piena: vale il QR, e quello vecchio se ne va
            N.appeso = True; await incolla(vecchio); await inquadra_ora(P, nuovo); await P.click('[data-a=inc]'); await P.wait_for_timeout(150); N.appeso, N.tutto = False, True; await N.ferme[0].fulfill(status=404, json={})
            x = [await finche(P, "t => document.getElementById('err').textContent === t", INTERNET), N.letti[-1] == invito(nuovo), await P.input_value('#cod')]; N.tutto = False; atteso(x == [True, True, ''], f'incollato quello vecchio, inquadrato il QR e toccato il tasto: si prova il QR, e la casella si svuota: {x} {await P.evaluate("() => _detto")}'); await P.fill('#cod', '')
            # inquadrati tutti e due, prima quello vecchio, e toccato il tasto con la casella vuota: mentre sta provando il tocco non conta, e si prova il nuovo
            N.appeso = True; await inquadra_ora(P, vecchio); await inquadra_ora(P, nuovo); await P.click('[data-a=inc]'); await P.wait_for_timeout(150); N.appeso, N.tutto = False, True; await N.ferme[-1].fulfill(status=404, json={})
            ok = await finche(P, "t => document.getElementById('err').textContent === t", INTERNET); N.tutto = False; atteso(ok and N.letti[-1] == invito(nuovo), f'inquadrati il QR vecchio e quello nuovo, e toccato il tasto a vuoto: si prova il nuovo: {await P.evaluate("() => _detto.slice(-3)")}')
            # il codice buono è in prova, se ne dà uno sbagliato e poi di nuovo quello buono: vale l'ultimo, e se la rete lo fa cadere si dice quello. Incollandolo o inquadrandolo
            async def scrivi(x): await P.fill('#cod', x); await P.click('[data-a=inc]'); await P.wait_for_timeout(100)
            for (come, dai) in (('incollato', scrivi), ('inquadrato', lambda x: inquadra_ora(P, x))):
                N.appeso = True; await dai(nuovo); await scrivi('ciao'); await dai(nuovo); N.appeso = False; await N.ferme[-1].abort('internetdisconnected'); ok = await finche(P, "t => document.getElementById('err').textContent === t", INTERNET, 1500); atteso(ok, f'dato il codice buono, uno sbagliato e di nuovo quello buono ({come}), vale l\'ultimo: {await P.evaluate("() => _detto.slice(-3)")}'); await P.fill('#cod', '')
            await incolla(nuovo); atteso(await finche(P, DENTRO), f'link sostituito: quello nuovo incollato si legge al primo tocco: {await P.evaluate("() => _detto")}')
        async def messa_via(k, ms, come, volte=1): # ---- 6g. mentre si legge l'invito si passa a un'altra app: la richiesta rimasta a metà, o troncata dal telefono, si rifà da sola tornando. Anche più volte di fila ----
            P, N, _ = await telefono(k, apri=False); N.appeso = True; await accetta(P); await P.wait_for_timeout(300)
            for _ in range(volte - 1): await P.evaluate(VIA, [True, ms]); await P.evaluate(VIA, [False, 0]); await P.wait_for_timeout(300)
            await P.evaluate(VIA, [True, ms]); N.appeso = False
            if come == 'troncata': N.lento = .6; await N.ferme[0].abort('connectionreset'); await P.wait_for_timeout(250)
            await P.evaluate(VIA, [False, 0]); await entrato(P, f'app messa via e ripresa, richiesta {come}', ms=3000); atteso(N.inviti == volte + 1, f'app messa via e ripresa {volte} volte, richiesta {come}: l\'invito si richiede una volta per uscita: {N.inviti}')
        await asyncio.gather(appeso(), secondo_codice(), annullata(), rovinato(), piena(), ipad_pieno()); await asyncio.gather(usato(), messa_via('b', 7000, 'rimasta a metà'), messa_via('c', 1000, 'troncata'), messa_via('d', 7000, 'troncata'), messa_via('f', 7000, 'rimasta a metà', 3), qr(), ipad_via())
        # ---- 7. «Ricollega con un nuovo codice»: il collegamento di prima continua a funzionare e non chiude la pagina; quello nuovo sì, anche se la rete manca un attimo ----
        P, e = await persona(b, R, 'b'); errori.append(e); N = Rete(gid); await P.context.route('https://api.github.com/**', N.rotta); await P.evaluate("() => document.querySelectorAll('.benv,.fm-festa').forEach(x => x.remove())")
        async def ricollega(): # il tasto c'è quando Family non riesce a sincronizzarsi; poi la rete torna
            N.tutto = True; await P.evaluate("() => FM.sync()"); await P.evaluate("() => apri('imp')"); await P.wait_for_timeout(300); await P.click('[data-a=ricollega]'); N.tutto = False; await P.wait_for_timeout(200)
        QUI = "() => !!document.getElementById('cod') && document.getElementById('nav').hidden"
        for giro in (1, 2): # due volte: «Annulla» e di nuovo «Ricollega»
            await ricollega(); await P.evaluate("() => FM.sync()"); await P.wait_for_timeout(500); atteso(await P.evaluate(QUI), f'ricollega ({giro}): la pagina resta aperta mentre il collegamento di prima si aggiorna')
            await P.reload(); await P.wait_for_timeout(1200); atteso(await P.evaluate(QUI) and not await P.inner_text('#err'), f'ricollega ({giro}): e anche chiudendo e riaprendo l\'app (si va a copiare il codice)')
            if giro == 1: await P.click('[data-a=annulla]'); await P.wait_for_timeout(300); atteso(await P.evaluate(DENTRO), 'ricollega: «Annulla, resto collegato» torna nell\'app')
        await P.fill('#cod', 'ciao'); await P.click('[data-a=inc]'); await P.wait_for_timeout(300); await P.evaluate("() => FM.sync()"); await P.wait_for_timeout(500); atteso(await P.evaluate(QUI) and (await P.inner_text('#err')).startswith('Non riuscito: codice non'), 'ricollega: con un codice sbagliato la pagina resta, e dice che cosa non va')
        await P.click('[data-a=annulla]'); await P.wait_for_timeout(300); await ricollega(); t = await P.inner_text('#err'); atteso(not t, f'ricollega: riaprendola non c\'è più il rifiuto del codice di prima: {t!r}')
        # il QR inquadrato senza rete, e «Annulla»: quel codice non si prova più. Inquadrato di nuovo, il tasto riprova quello
        await P.evaluate(CAMERA, await R.evaluate("() => FM.linkInstallazione('b')"))
        async def inquadra(): N.tutto = True; await P.click('[data-a=scan]'); ok = await finche(P, "t => document.getElementById('err').textContent === t", INTERNET); N.tutto = False; atteso(ok, f'ricollega: QR senza rete, lo dice: {await P.inner_text("#err")!r}')
        await inquadra(); await P.click('[data-a=annulla]'); await P.wait_for_timeout(300); await ricollega(); prima = N.inviti; await P.click('[data-a=inc]'); await P.wait_for_timeout(500); atteso(N.inviti == prima and await P.evaluate(QUI), f'ricollega: annullato, il codice del QR non si prova più: {N.inviti - prima}')
        await inquadra(); N.cade = 99; await P.click('[data-a=inc]'); atteso(await finche(P, "t => document.getElementById('err').textContent === t", ASPETTA), f'ricollega: la rete manca un attimo, lo dice: {await P.evaluate("() => (document.getElementById(`err`) || {}).textContent")!r}')
        N.cade = 0; await P.evaluate(TORNA); atteso(await finche(P, DENTRO, ms=6000), 'ricollega: tornata la rete si rientra da soli')
        # ---- 8. il sistema ha svuotato la memoria dell'app: resta la seconda copia del collegamento. Dopo il benvenuto si rientra da soli, senza un codice nuovo e senza «Annulla, resto collegato» ----
        await P.add_init_script(ICONA); await P.evaluate("() => localStorage.clear()"); await P.reload(); await P.wait_for_timeout(900); atteso(await P.evaluate("() => !!FM.cfg()"), 'memoria svuotata: è ancora collegata'); await accetta(P); atteso(await finche(P, DENTRO, ms=6000), 'memoria svuotata: dopo il benvenuto si rientra da soli')
        atteso(not eR and not any(errori), f'nessun errore: {eR} {errori}'); await b.close()
    print('fatta: primo collegamento con la rete che manca')
asyncio.run(main())
