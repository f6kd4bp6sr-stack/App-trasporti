import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
"""Muoviti di Marco senza preimpostazioni (27/12/2026, chiesto da Marco): via le pagine già pronte di tre linee e tutto quello che ci girava attorno
(piano casa–ufficio, orari, giorni di lavoro, vacanze, popup di partenza col meteo, conto alla rovescia, corse registrate, frasi pronte per la chat).
Restano Cerca, Percorso, Metro e ⋯ Altro, vuote finché non si sceglie qualcosa.
1. nel codice pubblicato non c'è più nessuna fermata o linea già scelta, e il meteo non si chiede;
2. telefono nuovo, senza posizione: quattro pagine, niente di già pronto, nessuna richiesta a GTT per una fermata non scelta (la metro a parte);
3. un vecchio comando rapido («#andata») apre l'app e basta; oltre l'ultima pagina si arriva a Oggi; trascinando in basso si aggiorna ogni pagina;
4. telefono che usava la versione di prima: niente di salvato si perde, la pagina ricordata è quella giusta, le paline aggiunte a mano restano;
5. gli avvisi GTT si rinnovano in Cerca insieme agli orari (prima li rinnovava il tasto delle tre pagine tolte);
6. ogni pagina sta nello schermo, da 320 punti all'iPad, col tema chiaro e scuro."""
SITO = 'http://localhost:8766/muoviti/'
RICH = []; FILE = {'linee': []}
PAGINE = ['Cerca', 'Percorso', 'Metro', 'Altro']
TAB = "[...document.querySelectorAll('.pgt button')].map(b=>[b.innerText.replace(/\\s+/g,' ').trim().split(' ').pop(),b.dataset.p,b.dataset.g,b.getAttribute('aria-label')||''])"
SCELTA = "document.querySelector('.pgt [aria-selected=true]').dataset.p"
FINESTRE = "[...document.querySelectorAll('[role=dialog]')].filter(x=>x.getClientRects().length).map(x=>x.id)"
# le parole delle parti tolte: se una ricompare in una pagina di Muoviti, è tornato qualcosa di già pronto
PAROLE = ['da casa', 'ufficio', 'Andata', 'Ritorno', 'Salgo sul tram', 'Esci adesso', 'Il tuo piano', 'Coincidenze', 'I miei orari', 'Giorni di lavoro', 'Vacanze', 'statistica del tram']
async def avvisi_file(route): await route.fulfill(json={'ts': int(datetime.datetime.now().timestamp() * 1000), 'linee': FILE['linee']})
async def telefono(b, geo=False, largo=402, alto=874):
    p, e = await ctx3(b, geo=geo); await p.set_viewport_size({'width': largo, 'height': alto}); await p._c.unroute(SENZA_FEED); await p._c.route('**/avvisi-gtt.json*', avvisi_file)
    p.on('request', lambda r: RICH.append(r.url) if re.search(r'(palina|stop)=\w|open-meteo', r.url) else None); return p, e
async def muoviti(p):
    await p.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"); await p.evaluate("document.querySelector('#fmTab [data-t=muoviti]').click()"); await p.wait_for_timeout(700)
async def pagina(p, i): await p.evaluate("i=>document.querySelector(`.pgt [data-p=\"${i}\"]`).click()", i); await p.wait_for_timeout(700)
async def dito(p, x, y, dx, dy):
    """un trascinamento vero, col dito, da (x, y) di (dx, dy)"""
    c = await p._c.new_cdp_session(p); await c.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]})
    for k in range(1, 13): await c.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x + dx * k / 12, 'y': y + dy * k / 12}]})
    await c.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); await c.detach()
def fermate_chieste(): return sorted({m.group(2) for u in RICH if (m := re.search(r'(palina|stop)=(\w+)', u))})
def nel_codice():
    h = open(os.path.join(RADICE_PROVE, 'muoviti', 'index.html'), encoding='utf-8').read(); blocco = h.split('<script>{', 1)[1].split('}</script>', 1)[0]
    trovate = re.findall(r'palina=\d+', h) + re.findall(r'"\d{2,4}(?:\|\w+)?"', blocco)
    atteso(not trovate, f'1. nel codice di Muoviti nessuna fermata o linea già scritta: {trovate[:12]}'); atteso('open-meteo' not in h, '1. il meteo del popup non si chiede più: la pagina non ha nemmeno il permesso')
async def nuovo(b):
    P, e = await telefono(b); await P.goto(SITO); await P.wait_for_timeout(1300); atteso(await P.evaluate(FINESTRE) == [], '2. all\'apertura nessuna finestra davanti'); await muoviti(P); t = await P.evaluate(TAB)
    atteso([x[:3] for x in t] == [['Cerca', '0', 'v'], ['Percorso', '1', 'a'], ['Metro', '2', 'm'], ['Altro', '3', 'p']] and all(x[3] for x in t) and await P.locator('#pager .pg').count() == 4, '2. quattro pagine, ognuna col suo nome per VoiceOver: ' + str(t))
    atteso(await P.evaluate(SCELTA) == '0', '2. si apre su Cerca'); RICH.clear()
    for i, n in enumerate(PAGINE):
        await pagina(P, i); tx = await P.evaluate("i=>document.querySelectorAll('#pager .pg')[i].textContent", i); ci = [w for w in PAROLE if w.lower() in tx.lower()]
        atteso(await P.evaluate(SCELTA) == str(i) and len(tx) > 60 and not ci, f'2. {n}: niente di già pronto: {ci}')
        if i != 2: chieste = [x for x in fermate_chieste() if not re.match(r'82\d\d$', x)]; atteso(not chieste, f'2. {n}: nessuna richiesta a GTT per una fermata che nessuno ha scelto: {chieste}')
    atteso(await P.evaluate("document.querySelectorAll('#pop,#go,#stato,#due10,#plist,#days,#sCasa,#corsa,.sw,[data-aggora]').length") == 0 and not any('open-meteo' in u for u in RICH), '2. tolti anche popup, conto alla rovescia, orari, giorni, meteo')
    atteso(await P.evaluate("[typeof window.FM_RAPIDI,typeof window.MUOVITI_PROSSIMO]") == ['undefined', 'undefined'], '2. niente frasi pronte del tram in chat')
    a = await P.evaluate("[[...document.querySelectorAll('#pgA h2')].map(x=>x.textContent.trim()),document.getElementById('pals').textContent.trim(),document.getElementById('misure').textContent.slice(0,7),document.querySelector('#pgA .vers').textContent.slice(0,9),document.getElementById('clk').textContent]")
    atteso(a[0] == ['⚙️ Gestione', '🚏 Le mie paline', '🏢 Agenzie GTT'] and a[1].startswith('Nessuna palina') and a[2:4] == ['Misure:', 'Versione '] and re.match(r'\d\d:\d\d$', a[4]), '2. ⋯ Altro: Gestione, le mie paline (vuote, e lo dice), Agenzie, misure e versione; l\'ora in alto: ' + str(a))
    v = await P.evaluate("getComputedStyle(document.querySelector('#pals .tag').closest('.card')||document.querySelector('#pals .tag')).backgroundColor"); atteso(v != 'rgba(0, 0, 0, 0)', '2. «Nessuna palina salvata» sta in un riquadro, non sopra il disegno della città: sfondo ' + v)
    # 3. trascinare in basso, in ogni pagina, partendo dalla testata (nei campi e sulla mappa il gesto è della casella o della mappa)
    for i, n in enumerate(PAGINE):
        await pagina(P, i); await P.evaluate("scrollTo(0,0);document.getElementById('ptr').textContent=''"); await P.wait_for_timeout(300); await dito(P, 150, 50, 0, 150)
        try: await P.wait_for_function("()=>/^Aggiornato/.test(document.getElementById('ptr').textContent)", timeout=6000); s = ''
        except Exception: s = 'ancora «' + await P.evaluate("document.getElementById('ptr').textContent") + '»'
        atteso(not s, f'3. {n}: trascinando in basso la pagina si aggiorna: {s}'); await P.wait_for_timeout(950)
    await pagina(P, 3); await P.wait_for_timeout(500); await dito(P, 330, 420, -200, 4); await P.wait_for_timeout(700)
    atteso(await P.evaluate("!document.getElementById('fmRegia').hidden && document.querySelector('#fmTab .on').dataset.t") == 'oggi', '3. scorrendo oltre l\'ultima pagina si arriva a Oggi')
    Q, e2 = await telefono(b); await Q.goto(SITO + '#andata'); await Q.wait_for_timeout(1300); atteso(await Q.evaluate(FINESTRE) == [], '3. «#andata» (vecchio comando rapido): l\'app si apre e basta')
    atteso(not e and not e2, f'telefono nuovo: nessun errore {e[:2]} {e2[:2]}'); await P._c.close(); await Q._c.close()
# un telefono con le scelte della versione di prima (valori inventati)
PRIMA = {'pagina': '6', 'pagina-ordine': '2', 'casa': '06:10', 'out3': '13:20', 'walk': '9', 'home2': '7', 'giorni': '[0,1,2,3,4,5,6]', 'vac': '{"da":"2026-01-01","a":"2026-01-02"}', 'da3': '10:00', 'a3': '11:00', 'orariOk': '1',
    'corse': '[{"id":1,"g":"2026-01-02","w":5,"d":"A","s":500.5,"r":18}]', 'corsa': '{"d":"A","ms":1}', 'mine': '[{"t":"pal","p":"470","n":"Prova"},{"t":"ind","p":"via inventata","n":""},{"t":"bus","p":"94","n":""}]', 'tema': 'chiaro'}
async def vecchio(b):
    P, e = await telefono(b); await P.goto(SITO); await P.evaluate("o=>{for(const k in o)localStorage.setItem('mv-'+k,o[k])}", PRIMA); await P.reload(); await P.wait_for_timeout(1200)
    dopo = await P.evaluate("o=>Object.fromEntries(Object.keys(o).map(k=>[k,localStorage.getItem('mv-'+k)]))", PRIMA); cambiate = {k: dopo[k] for k in PRIMA if dopo[k] != PRIMA[k]}
    atteso(cambiate == {'pagina': '3', 'pagina-ordine': '3'}, '4. chi aveva la versione di prima: resta tutto quello che era salvato e «⋯ Altro» è ancora la pagina ricordata: ' + str(cambiate))
    lette = []
    for v in range(7): await P.evaluate("v=>{localStorage.setItem('mv-pagina',v);localStorage.setItem('mv-pagina-ordine','2')}", str(v)); await P.reload(); lette.append(await P.evaluate("localStorage.getItem('mv-pagina')")); await P.wait_for_timeout(250) # la pagina salva la sua posizione 80 ms dopo lo scorrimento: finisce prima di scriverne un'altra
    atteso(lette == ['0', '0', '0', '0', '1', '2', '3'], '4. ogni pagina ricordata si ritrova (le tre tolte e Cerca → Cerca, poi Percorso, Metro, Altro): ' + str(lette))
    await P.reload(); await P.wait_for_timeout(1000); atteso(await P.evaluate("localStorage.getItem('mv-pagina')") == '3', '4. la pagina ricordata si traduce una volta sola'); await muoviti(P); await pagina(P, 3)
    carte = "[...document.querySelectorAll('#pals .card')].map(c=>c.innerText.replace(/\\s+/g,' ').trim())"; c = await P.evaluate(carte)
    atteso(len(c) == 2 and c[0].startswith('470 Prova') and c[1].startswith('94 Bus 94') and 'Nessuna palina' not in await P.inner_text('#pals'), '4. le paline e le linee aggiunte a mano restano: ' + str(c))
    await P.evaluate("document.querySelector('#pgA details.nuova').open=true"); await P.fill('#pNum', '471'); await P.fill('#pName', 'Nuova'); await P.click('#addP button[type=submit]'); await P.wait_for_timeout(200); c = await P.evaluate(carte); atteso(len(c) == 3 and c[2].startswith('471 Nuova'), '4. se ne aggiungono altre: ' + str(c))
    for _ in range(2): await P.evaluate("[...document.querySelectorAll('#pals [data-del]')].pop().click()")
    atteso(json.loads(await P.evaluate("localStorage.getItem('mv-mine')")) == [x for x in json.loads(PRIMA['mine'])] and len(await P.evaluate(carte)) == 2, '4. e si tolgono, con due tocchi, senza toccare le altre')
    atteso(not e, f'telefono di prima: nessun errore {e[:2]}'); await P._c.close()
async def avvisi(b):
    P, e = await telefono(b, geo=True); await P.goto(SITO); await P.wait_for_timeout(1300); await muoviti(P); await P.wait_for_function("()=>document.querySelectorAll('#vic-fermate .vc-card').length>0", timeout=15000); await P.wait_for_timeout(900)
    n0 = await P.locator('#vic-fermate [data-avv]').count(); FILE['linee'] = [{'linee': ['*'], 'titolo': 'Sciopero di prova', 'quando': 'sciopero', 'url': 'https://www.gtt.to.it/cms/avvisi-e-informazioni-di-servizio/torino-e-cintura/1-prova', 'da': None, 'a': None}]
    await P.evaluate("(()=>{const v=JSON.parse(localStorage.getItem('fm-avvisi-gtt'));v.ts-=11*60000;localStorage.setItem('fm-avvisi-gtt',JSON.stringify(v))})()"); await P.evaluate("VICINO.aggiorna('cerca')"); await P.wait_for_timeout(900)
    atteso(n0 == 0 and await P.locator('#vic-fermate [data-avv]').count() > 0, f'5. un avviso GTT arrivato con gli orari compare subito sulle fermate di Cerca (prima {n0}, dopo {await P.locator("#vic-fermate [data-avv]").count()})')
    # trascinando in basso gli orari si rileggono davvero: in Cerca parte una richiesta, in Metro la lettura (qui invecchiata di 5 minuti) torna di adesso
    await P.evaluate("scrollTo(0,0)"); RICH.clear(); await dito(P, 150, 50, 0, 150)
    for _ in range(60):
        if fermate_chieste(): break
        await P.wait_for_timeout(100)
    atteso(fermate_chieste(), '5. Cerca: trascinando in basso gli orari si chiedono di nuovo a GTT'); await P.wait_for_timeout(1500)
    lettura = "Object.keys(localStorage).filter(k=>/metroRT$/.test(k)).map(k=>Date.now()-JSON.parse(localStorage[k]).ts)[0]"
    await pagina(P, 2); await P.wait_for_function("()=>{const s=document.querySelector('#metroBox .stato');return s&&/aggiornato alle/.test(s.textContent)}", timeout=8000)
    await P.evaluate("Object.keys(localStorage).filter(k=>/metroRT$/.test(k)).forEach(k=>{const o=JSON.parse(localStorage[k]);o.ts-=300000;localStorage[k]=JSON.stringify(o)})"); prima = await P.evaluate(lettura)
    await P.evaluate("scrollTo(0,0)"); await dito(P, 150, 50, 0, 150); await P.wait_for_timeout(2500); dopo = await P.evaluate(lettura)
    atteso(prima >= 300000 and dopo < 10000, f'5. Metro: trascinando in basso la lettura torna di adesso: {prima} ms fa, poi {dopo} ms fa')
    atteso(not e, f'avvisi: nessun errore {e[:2]}'); await P._c.close()
async def misure(b, largo, alto):
    P, e = await telefono(b, geo=True, largo=largo, alto=alto); await P.goto(SITO); await P.wait_for_timeout(1200); await muoviti(P)
    for tema in ('light', 'dark'):
        await P.emulate_media(color_scheme=tema)
        for i, n in enumerate(PAGINE):
            await pagina(P, i); r = await P.evaluate("(()=>{const b=[...document.querySelectorAll('.pgt button')].map(x=>x.getBoundingClientRect());return {righe:new Set(b.map(x=>Math.round(x.top))).size,dentro:b.every(x=>x.left>=0&&x.right<=innerWidth+.5&&x.width>=44&&x.height>=44)}})()"); male = await P.evaluate(CHK)
            atteso(r == {'righe': 1, 'dentro': True} and not male, f'6. {largo}×{alto} {tema} · {n}: linguette su una riga, larghe e alte almeno 44, e niente esce di lato: {r} {male}')
    atteso(not e, f'{largo}: nessun errore {e[:2]}'); await P._c.close()
async def main():
    nel_codice()
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); await nuovo(b); await vecchio(b); await avvisi(b)
        await asyncio.gather(*(misure(b, w, h) for w, h in ((320, 568), (402, 874), (834, 1210), (1376, 1032)))); await b.close()
asyncio.run(main())
if FALLITI: raise SystemExit(1)
print('muoviti_pulito_t: tutto a posto')
