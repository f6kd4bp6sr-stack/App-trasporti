import os
QUI = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(QUI, 'base.py'), encoding='utf-8').read())
import asyncio, datetime, json
"""Calcio, le schede della squadra del cuore (23/12/2026): sotto le informazioni sulla partita due file da scorrere col dito (scelta di Marco: la «B»). Sopra le
notizie utili prese dai dati già letti (classifica con chi sta davanti e dietro, ultime partite, chi segna,
chi manca, i numeri); sotto, «Lo sapevi?», le curiosità sulla squadra, ognuna con la fonte. Si controlla: che ogni scheda dica quello che dicono i dati e non compaia quando il dato
manca; che le curiosità siano quelle del file (venti squadre vere, almeno tre a testa, fonte e indirizzo), tre per volta e a rotazione;
che scorrendo cambino pallini e frecce senza trascinarsi dietro la pagina delle squadre; che passando da una scheda all'altra si chieda
l'aggiornamento normale col suo limite (5 minuti, 1 se si gioca) e niente di più; che un aggiornamento arrivato mentre la striscia scorre
aspetti che sia ferma; che le due file scorrano ognuna per conto suo; l'impaginazione a 402, 393 e 320 punti; l'app di Marco. Il servizio dei risultati è finto (gli stessi dati inventati di calcio_t) fin dall'apertura dell'app."""
_c = open(os.path.join(QUI, 'calcio_t.py'), encoding='utf-8').read().split('\n'); exec('\n'.join(_c[2:_c.index('async def main():')]))  # i dati finti del calcio (espn, CLASS, calendario, rosa…)
# le venti squadre della Serie A 2026-27 con il loro numero ESPN (elenco di espn.com/soccer/teams/_/league/ITA.1 e della voce «2026–27 Serie A» di Wikipedia, letti il 23/12/2026)
VERE = {'103': 'Milan', '104': 'Roma', '105': 'Atalanta', '107': 'Bologna', '2925': 'Cagliari', '2572': 'Como', '109': 'Fiorentina', '4057': 'Frosinone', '3263': 'Genoa', '110': 'Inter',
        '111': 'Juventus', '112': 'Lazio', '113': 'Lecce', '4007': 'Monza', '114': 'Napoli', '115': 'Parma', '3997': 'Sassuolo', '239': 'Torino', '118': 'Udinese', '17530': 'Venezia'}
ESPN_RE = re.compile(r'https://(site\.api\.espn\.com|a\.espncdn\.com)/.*')
TOGLI = {'rosa': False, 'prossime': False, 'stadio': False, 'classifica': ''}
def senza_stadio(j):
    for e in j.get('events', []):
        for c in e.get('competitions', []): c.pop('venue', None)
    return j
async def espn2(route):
    """il servizio finto di calcio_t, con in più i casi in cui un dato manca"""
    u = route.request.url; H = {'access-control-allow-origin': '*'}
    if 'espncdn' in u: return await espn(route)
    if TOGLI['rosa'] and '/roster' in u: CH.append('rosa: non risponde'); return await route.fulfill(status=503, json={}, headers=H)
    if TOGLI['prossime'] and 'fixture=true' in u: CH.append('prossime: nessuna'); return await route.fulfill(json={'events': []}, headers=H)
    if TOGLI['classifica'] and '/standings' in u:
        CH.append('classifica senza la squadra'); j = json.loads(json.dumps(CLASS)); e = j['children'][0]['standings']['entries']; j['children'][0]['standings']['entries'] = [x for x in e if x['team']['id'] != TOGLI['classifica']]
        return await route.fulfill(json=j, headers=H)
    if TOGLI['stadio'] and not GIU[0]:
        m = re.search(r'/teams/(\d+)/schedule', u)
        if m: CH.append('calendario senza stadio'); return await route.fulfill(json=senza_stadio(calendario(m.group(1), 'fixture=true' in u)), headers=H)
        if '/scoreboard' in u: CH.append('giornata senza stadio'); return await route.fulfill(json=senza_stadio(tabellone()), headers=H)
    return await espn(route)
async def ctx_calcio(b):
    """come ctx3, ma il servizio dei risultati è finto già prima che l'app si apra (all'apertura il Calcio si aggiorna da solo)"""
    p, e = await ctx3(b); await p._c.route(ESPN_RE, espn2); return p, e
P0 = "document.querySelectorAll('.ca-pag .calpg')[0]"
# le schede delle due file: quante, l'opacità più bassa dello sfondo, il contrasto più basso delle scritte, la luminosità dello sfondo (i colori passano da un canvas: vanno bene anche color-mix)
PIENE = """(()=>{const g=Object.assign(document.createElement('canvas'),{width:1,height:1}).getContext('2d',{willReadFrequently:true}),rgba=c=>{g.clearRect(0,0,1,1);g.fillStyle=c;g.fillRect(0,0,1,1);const d=g.getImageData(0,0,1,1).data;return [d[0],d[1],d[2],d[3]/255]},
  L=c=>{const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])};let alfa=1,min=99,luce=0,n=0;
  document.querySelectorAll('.ca-sk').forEach(k=>{n++;const s=getComputedStyle(k),b=rgba(s.backgroundColor);alfa=Math.min(alfa,s.backgroundImage==='none'?b[3]:0);luce=L(b);k.querySelectorAll('p,b,a,span').forEach(x=>{if(!x.textContent.trim())return;const t=L(rgba(getComputedStyle(x).color)),q=(Math.max(t,luce)+.05)/(Math.min(t,luce)+.05);min=Math.min(min,q)})});return {n,alfa:+alfa.toFixed(2),min:+min.toFixed(1),luce:+luce.toFixed(2)}})()"""
TIPI = "[..." + P0 + ".querySelectorAll('.ca-str')].map(s=>[...s.children].map(c=>c.dataset.k))"
TESTI = "k=>[..." + P0 + ".querySelectorAll('.ca-sk')].filter(c=>c.dataset.k===k).map(c=>[...c.children].map(x=>x.textContent.replace(/\\s+/g,' ').trim()).join(' | '))"
DOVE = "(()=>{const b=" + P0 + ".querySelector('.ca-strb'),f=b.querySelectorAll('[data-strv]');return [b.querySelector('.ca-strq').textContent,[...b.querySelectorAll('.ca-pal i')].findIndex(i=>i.classList.contains('on')),f[0].getAttribute('aria-disabled')==='true',f[1].getAttribute('aria-disabled')==='true']})()"  # [conto, pallino acceso, freccia «precedente» spenta, freccia «successiva» spenta]
FILA_C = "document.querySelector('.ca-str[data-str$=\":c\"]').parentElement"  # la seconda fila, quella delle curiosità (la prima che si trova, '.ca-str', è quella delle notizie)
DOVEC = "(()=>{const b=" + FILA_C + ",f=b.querySelectorAll('[data-strv]');return [b.querySelector('.ca-strq').textContent,[...b.querySelectorAll('.ca-pal i')].findIndex(i=>i.classList.contains('on')),f[0].getAttribute('aria-disabled')==='true',f[1].getAttribute('aria-disabled')==='true']})()"
AVANTI_C = FILA_C + ".querySelector('.ca-fr[data-strv=\"1\"]').click()"  # la freccia «successiva» delle curiosità
FRASE = lambda t: t if isinstance(t, str) else (t.get('t') if isinstance(t, dict) else None)  # una curiosità è una frase, oppure {t, fonte, u} se ha una fonte sua
VISTA = "(()=>{const s=document.querySelector('.ca-str'),c=[...s.children];let i=0,d=1e9;c.forEach((x,k)=>{const v=Math.abs(x.offsetLeft-(s.clientWidth-x.offsetWidth)/2-s.scrollLeft);if(v<d){d=v;i=k}});return i})()"  # la scheda che si vede davvero: la più vicina al centro della striscia
SEGNO = "document.querySelector('.ca-str')._segno"  # un segno sulla striscia: se la pagina viene ridisegnata la striscia è nuova e il segno non c'è più
RICH = lambda: sum(1 for x in CH if not str(x).isdigit())  # solo le richieste del calcio: le paline GTT finiscono nello stesso elenco (base.py)
async def scorri(E, dx, sel='.ca-str'):
    """un dito che trascina la striscia di lato (dx negativo: verso la scheda dopo): tocchi veri, uno dopo l'altro, così scorre il browser e non la prova"""
    r = await E.evaluate("s=>{document.querySelector(s).scrollIntoView({block:'center',behavior:'instant'});const r=document.querySelector(s).getBoundingClientRect();return [r.left,r.top,r.width,r.height]}", sel)
    x = r[0] + r[2] * (.8 if dx < 0 else .2); y = r[1] + r[3] / 2; n = max(6, abs(dx) // 20); cdp = await E._c.new_cdp_session(E)
    await cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]})
    for k in range(1, n + 1): await cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x + dx * k / n, 'y': y}]}); await E.wait_for_timeout(16)
    await cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); await cdp.detach(); await E.wait_for_timeout(900)
def statico():
    src = json.load(open(os.path.join(RADICE_PROVE, 'sorgenti', 'family', 'moduli', 'calcio', 'testi.json'), encoding='utf-8')); pub = json.load(open(os.path.join(RADICE_PROVE, 'family', 'moduli', 'calcio-testi.json'), encoding='utf-8'))
    atteso(src == pub, 'le curiosità pubblicate accanto al modulo (calcio-testi.json) sono quelle dei sorgenti'); sq = src['squadre']
    atteso(set(sq) == set(VERE) and all(sq[k]['nome'] == VERE[k] for k in VERE if k in sq), f"curiosità per tutte e venti le squadre della Serie A 2026-27, ognuna col suo numero e il suo nome: mancano {sorted(set(VERE) - set(sq))}, in più {sorted(set(sq) - set(VERE))}")
    frase = FRASE
    male = [(v['nome'], len(v['c'])) for v in sq.values() if len(v['c']) < 3 or len({str(frase(t)) for t in v['c']}) != len(v['c'])]; atteso(not male, f'almeno tre curiosità per squadra, senza doppioni: {male}')
    male = [(v['nome'], str(frase(t))[:30]) for v in sq.values() for t in v['c'] if not isinstance(frase(t), str) or not (40 <= len(frase(t)) <= 220) or '<' in frase(t)]; atteso(not male, f'ogni curiosità è una frase breve (da 40 a 220 caratteri): {male}')
    male = [(v['nome'], str(frase(t))[:30]) for v in sq.values() for t in v['c'] if isinstance(t, dict) and not (t.get('fonte') and str(t.get('u', '')).startswith('https://'))]; atteso(not male, f'una curiosità con una fonte sua la scrive, con il suo indirizzo: {male}')
    male = [v['nome'] for v in sq.values() if not v.get('fonte') or not str(v.get('u', '')).startswith('https://it.wikipedia.org/wiki/')]; atteso(not male, f'ogni squadra ha la fonte scritta e il suo indirizzo: {male}')
    return sq
async def main():
    global ctx
    ctx = ctx_calcio; CUR = statico()
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await ctx(b)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        E, eE = await entra(b, R, 'd'); await E.set_viewport_size({'width': 402, 'height': 874})
        await apri_calcio(E); await E.wait_for_timeout(1500); await E.click('[data-tifo="111"]'); await E.wait_for_timeout(2500)
        # ---- 1. sotto la testata due file: sopra le notizie, sotto le curiosità; ogni scheda dice quello che dicono i dati ----
        tipi = await E.evaluate(TIPI); tit = await E.evaluate("[..." + P0 + ".querySelectorAll('.ca-strt')].map(x=>x.textContent)"); print('schede:', tipi, tit)
        atteso(tipi == [['classifica', 'forma', 'gol', 'fuori', 'numeri'], ['cur', 'cur', 'cur']] and tit == ['Notizie', '💡 Lo sapevi?'], f'squadra del cuore: due file di schede, ognuna col suo titolo: sopra le notizie (la prima è la classifica: la partita sta nella scheda grande subito sopra), sotto le curiosità: {tipi} {tit}')
        atteso(await E.evaluate("(()=>{const p=" + P0 + ",e=p.querySelector('.ca-eroe'),s=[...p.querySelectorAll('.ca-strb')],g=[...p.querySelectorAll('.ca-big')],b=x=>x.getBoundingClientRect();return s.length===2&&b(e).bottom<=b(g[0]).top+1&&g.every(x=>b(x).bottom<=b(s[0]).top+1)&&b(s[0]).bottom<=b(s[1]).top+1&&[...p.querySelectorAll('.card')].filter(x=>!x.closest('.ca-strb')&&/Ultime partite|Classifica|Giocatori/.test((x.querySelector('h3')||{}).textContent||'')).every(x=>b(s[1]).bottom<=b(x).top+1)})()"), 'le due file stanno sotto la testata della squadra, una sopra l\'altra, e sopra la scheda della partita')
        t = await E.evaluate(P0 + ".querySelector('.ca-big').innerText.replace(/\\s+/g,' ')"); atteso('PROSSIMA PARTITA' in t.upper() and 'Juventus' in t and 'Atalanta' in t and 'Stadio di prova' in t and 'DAZN' in t, 'la prossima partita sta nella scheda grande, sopra le due file, e non si ripete tra le notizie: ' + t)
        # leggibilità (dal telefono di Marco: verde su verde con le righe del campo sotto il testo): schede piene e testo ben staccato, al chiaro e allo scuro
        for tema in ('chiaro', 'scuro'):
            v0 = await E.evaluate("document.documentElement.dataset.tema||''"); await E.evaluate("t=>{document.documentElement.dataset.tema=t}", tema); await E.wait_for_timeout(400); q = await E.evaluate(PIENE); await E.evaluate("t=>{if(t)document.documentElement.dataset.tema=t;else delete document.documentElement.dataset.tema}", v0)
            atteso(q['n'] >= 8 and q['alfa'] == 1 and q['min'] >= 9 and (q['luce'] > .75 if tema == 'chiaro' else q['luce'] < .1), f'tema {tema}: le schede delle due file sono piene (niente campo sotto il testo) e ogni scritta ha contrasto di almeno 9 a 1: {q}')
        await E.wait_for_timeout(300)
        t = (await E.evaluate(TESTI, 'classifica'))[0]; print('classifica:', t)
        atteso('3ª con 36 punti' in t and 'Davanti: Inter, 2 punti sopra' in t and 'Dietro: Napoli, 2 punti sotto' in t and 'In zona Champions' in t, 'classifica: posizione e punti, chi sta davanti e chi dietro con la distanza, la zona')
        t = (await E.evaluate(TESTI, 'forma'))[0]; print('ultime:', t)
        atteso('PVNVP' in t.replace(' ', '') and 'Nelle ultime 5: 2 vinte, 1 pareggiata, 2 perse' in t and 'Gol: 7 fatti, 7 subiti' in t and 'di fila' not in t, 'ultime partite: i cinque esiti (a destra la più recente), il conto e i gol; nessuna striscia inventata')
        t = (await E.evaluate(TESTI, 'gol'))[0]; print('chi segna:', t)
        atteso('Attaccante Uno · 9 gol' in t and '2 assist' in t and 'Mediano Buono · 2 gol' in t and '<img src=x onerror=window._x=1> · 1 gol' in t and not await E.evaluate("!!window._x||!!document.querySelector('.ca-sk img')"), 'chi segna: i primi tre della rosa; un nome scritto male nei dati resta testo')
        t = (await E.evaluate(TESTI, 'fuori'))[0]; atteso('Difensore Rotto · infortunato · dal 01/12/2026' in t, 'chi manca: nome, motivo e da quando: ' + t)
        t = (await E.evaluate(TESTI, 'numeri'))[0]; atteso('13 partite: 10 V · 2 N · 1 P' in t and 'Gol: 28 fatti, 12 subiti (+16)' in t and 'Media: 2,77 punti a partita' in t, 'i numeri della stagione: ' + t)
        cu = await E.evaluate(TESTI, 'cur'); J = CUR['111']; print('curiosità:', [c[:60] for c in cu])
        m = len(J['c']); atteso(m >= 3, f'premessa: la squadra della prova ha almeno tre curiosità ({m})')
        atteso(len(cu) == 3 and all(FRASE(J['c'][i]) in cu[i] and 'Lo sapevi?' not in cu[i] and ('Fonte: ' + J['fonte']) in cu[i] for i in range(3)), 'tre curiosità, le prime del file per quella squadra, ognuna con la fonte scritta sotto; il titolo sta sopra la fila e le schede non lo ripetono')
        lk = await E.evaluate("[..." + P0 + ".querySelectorAll('.ca-sk[data-k=cur] .fo a')].map(a=>[a.href,a.target,a.rel,Math.round(a.getBoundingClientRect().height)])")
        atteso(len(lk) == 3 and all(x[0] == J['u'] and x[1] == '_blank' and x[2] == 'noopener' and x[3] >= 44 for x in lk), f'la fonte si può aprire (pagina a parte, tocco da 44 punti): {lk[:1]}')
        acc = await E.evaluate("[..." + P0 + ".querySelectorAll('.ca-strb')].map(b=>{const s=b.querySelector('.ca-str'),c=s.children[0],f=[...b.querySelectorAll('.ca-fr')].map(x=>{const r=x.getBoundingClientRect();return [Math.round(r.width),Math.round(r.height),x.getAttribute('aria-label')]});return [s.getAttribute('role'),s.getAttribute('aria-roledescription'),s.getAttribute('aria-label'),s.tabIndex,c.getAttribute('aria-label'),f,b.querySelectorAll('.ca-pal i').length,b.querySelector('.ca-strq').getAttribute('role'),getComputedStyle(s).overscrollBehaviorX,getComputedStyle(s).scrollSnapType]})"); print('accessibilità:', acc)
        FR = [[44, 44, 'Scheda precedente'], [44, 44, 'Scheda successiva']]
        atteso(len(acc) == 2 and acc[0][:5] == ['group', 'carosello', 'Notizie: Juventus: 5 schede, si scorrono di lato', 0, '1 di 5'] and acc[1][:5] == ['group', 'carosello', 'Curiosità: Juventus: 3 schede, si scorrono di lato', 0, '1 di 3'] and [a[6] for a in acc] == [5, 3] and all(a[5] == FR and a[7] == 'status' and a[8] == 'contain' and 'x mandatory' in a[9] for a in acc),
            'ogni fila ha nome e ruolo, un pallino per scheda, due frecce da 44 punti con la loro etichetta, la posizione detta a chi non vede')
        pr = await E.evaluate(CHK); atteso(not pr, f'impaginazione a 402 punti: {pr}'); await E.screenshot(path=os.path.join(TMP, 'calcio_schede_1.png'))
        # ---- 2. si scorre: con le frecce e col dito; pallini, conto e frecce seguono; la pagina delle squadre non si muove ----
        atteso(await E.evaluate(DOVE) == ['1 di 5', 0, True, False], 'all\'inizio: prima scheda, freccia «precedente» spenta')
        atteso(await E.evaluate("(()=>{const b=document.querySelector('.ca-fr[data-strv=\"-1\"]');b.focus();const r=[document.activeElement===b,b.disabled];b.click();return r})()") == [True, False] and await E.evaluate(DOVE) == ['1 di 5', 0, True, False], 'la freccia spenta resta un tasto (chi usa la tastiera non perde il posto) e toccarla non fa niente')
        await E.click('.ca-fr[data-strv="1"]'); await E.wait_for_timeout(900); atteso(await E.evaluate(DOVE) == ['2 di 5', 1, False, False], 'freccia «successiva»: seconda scheda, pallino e conto la seguono: ' + str(await E.evaluate(DOVE)))
        await scorri(E, -300); d = await E.evaluate(DOVE); atteso(d[1] == 2 and d[0] == '3 di 5', f'trascinando col dito si passa alla scheda dopo: {d}')
        await scorri(E, 300); d = await E.evaluate(DOVE); atteso(d[1] == 1, f'e trascinando all\'indietro si torna a quella prima: {d}')
        await E.evaluate("(()=>{const s=document.querySelector('.ca-str');s.scrollTo({left:s.scrollWidth,behavior:'instant'})})()"); await E.wait_for_timeout(500); atteso(await E.evaluate(DOVE) == ['5 di 5', 4, False, True], 'in fondo: ultima scheda, freccia «successiva» spenta: ' + str(await E.evaluate(DOVE)))
        await scorri(E, -320); await scorri(E, -320)
        atteso(await E.evaluate("[Math.round(document.querySelector('.ca-pag').scrollLeft),document.querySelector('.ca-tabs .on').textContent.trim()]") == [0, 'Juventus'], 'tirando ancora dall\'ultima scheda la pagina delle squadre resta ferma (non si finisce sulla Serie A)')
        await E.evaluate("(()=>{const s=document.querySelector('.ca-str');s.scrollTo({left:0,behavior:'instant'})})()"); await E.wait_for_timeout(500)
        # le due file scorrono ognuna per conto suo: la freccia delle curiosità porta alla seconda curiosità, le notizie restano dov'erano
        atteso(await E.evaluate(DOVEC) == ['1 di 3', 0, True, False], 'curiosità, all\'inizio: prima scheda'); await E.evaluate(AVANTI_C); await E.wait_for_timeout(900)
        atteso(await E.evaluate(DOVEC) == ['2 di 3', 1, False, False] and await E.evaluate(DOVE) == ['1 di 5', 0, True, False], f'la fila delle curiosità scorre per conto suo: {await E.evaluate(DOVEC)}, notizie {await E.evaluate(DOVE)}')
        # ---- 3. passando da una scheda all'altra si chiede il normale aggiornamento, col suo limite: niente richieste in più ----
        PV = "FM.moduli.calcio.prova"
        await E.evaluate(PV + ".memoria().t.tutto=Date.now()"); n = RICH(); s0 = await E.evaluate(PV + ".stato().slide|0")
        for _ in range(3): await E.click('.ca-fr[data-strv="1"]'); await E.wait_for_timeout(650)
        atteso(await E.evaluate(PV + ".stato().slide") == s0 + 3 and RICH() == n, f'dati appena letti: tre passaggi di scheda, nessuna richiesta al servizio ({RICH() - n})')
        await E.evaluate(PV + ".memoria().t.tutto=Date.now()-4*60000"); await E.click('.ca-fr[data-strv="-1"]'); await E.wait_for_timeout(900); atteso(RICH() == n, f'dati di quattro minuti fa (non si gioca): ancora nessuna richiesta ({RICH() - n})')
        await E.evaluate(PV + ".memoria().t.tutto=Date.now()-6*60000"); await E.click('.ca-fr[data-strv="-1"]'); await E.wait_for_timeout(1500); k = RICH() - n
        atteso(4 <= k <= 6, f'dati di sei minuti fa: al passaggio di scheda parte un aggiornamento solo, quello di sempre (classifica, giornata, due del calendario): {k} richieste {CH[-k:] if k else ""}')
        d = await E.evaluate(DOVE); atteso(d[1] == 1, f'dopo l\'aggiornamento la striscia resta sulla scheda dov\'era: {d}')
        n = RICH(); await E.click('.ca-fr[data-strv="1"]'); await E.wait_for_timeout(900); atteso(RICH() == n, 'e subito dopo, scorrendo ancora, non si richiede di nuovo')
        # ---- 3b. un aggiornamento che arriva mentre la striscia scorre (freccia o dito) aspetta che sia ferma: la scheda scelta non si perde ----
        d0 = await E.evaluate(DOVE); await E.evaluate(SEGNO + "=1")
        await E.evaluate("document.querySelector('.ca-fr[data-strv=\"-1\"]').click();void FM.moduli.calcio.aggiorna(true)"); await E.wait_for_timeout(1800); d = await E.evaluate(DOVE)
        atteso(d0[1] == 2 and d[1] == 1 and await E.evaluate(VISTA) == 1 and await E.evaluate(SEGNO) != 1, f'freccia e aggiornamento nello stesso momento: la pagina si ridisegna a scorrimento finito e si resta sulla scheda scelta: da {d0[0]} a {d[0]}')
        await E.evaluate(SEGNO + "=2"); r = await E.evaluate("(()=>{document.querySelector('.ca-str').scrollIntoView({block:'center',behavior:'instant'});const r=document.querySelector('.ca-str').getBoundingClientRect();return [r.left+r.width*.7,r.top+r.height/2]})()"); cdp = await E._c.new_cdp_session(E)
        await cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': r[0], 'y': r[1]}]}); await E.evaluate("void FM.moduli.calcio.aggiorna(true)")
        for k in range(1, 31): await cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': r[0] - 3 * k, 'y': r[1]}]}); await E.wait_for_timeout(30)
        sotto = await E.evaluate(SEGNO); await cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); await cdp.detach(); await E.wait_for_timeout(1500); d = await E.evaluate(DOVE)
        atteso(sotto == 2 and await E.evaluate(SEGNO) != 2 and d[1] in (1, 2) and await E.evaluate(VISTA) == d[1], f'col dito sulla striscia un aggiornamento non la ridisegna sotto; alzato il dito sì, e pallini e conto dicono la scheda che si vede: {sotto} {d}')
        # ---- 3c. con la tastiera: il fuoco resta sulla freccia anche quando la pagina si ridisegna (aggiornamento), e la freccia continua a funzionare ----
        d0 = await E.evaluate(DOVE); await E.evaluate(PV + ".memoria().t.tutto=Date.now()-6*60000"); await E.focus('.ca-fr[data-strv="1"]'); await E.evaluate(SEGNO + "=3"); await E.keyboard.press('Enter'); await E.wait_for_timeout(1800)
        fu = await E.evaluate("[document.activeElement.className,document.activeElement.dataset.strv||'',document.activeElement.isConnected]"); rifatta = await E.evaluate(SEGNO) != 3; await E.keyboard.press('Enter'); await E.wait_for_timeout(900); d = await E.evaluate(DOVE)
        atteso(rifatta and fu == ['ca-fr', '1', True] and d[1] == d0[1] + 2, f'tastiera: dopo il ridisegno il fuoco è ancora sulla freccia «successiva», e un altro Invio porta alla scheda dopo: {fu} da {d0[0]} a {d[0]}')
        # ---- 4. le curiosità girano: lette le prime due, alla visita dopo si riparte dalla terza; finite, si ricomincia. Una visita nuova = pagina chiusa da più di un minuto ----
        atteso(await E.evaluate(PV + ".memoria().cur['111']") == 2, 'sul telefono resta scritto da quale curiosità ripartire (lette la prima e la seconda): ' + str(await E.evaluate(PV + ".memoria().cur")))
        cu = await E.evaluate(TESTI, 'cur'); atteso(len(cu) == 3 and all(FRASE(J['c'][i]) in cu[i] for i in range(3)), 'finché la pagina resta aperta le tre curiosità sono sempre quelle, anche dopo gli aggiornamenti: non cambiano sotto gli occhi')
        d0 = await E.evaluate(DOVE); await E.evaluate("apri('casa')"); await E.wait_for_timeout(500); await apri_calcio(E); await E.wait_for_timeout(1200); cu = await E.evaluate(TESTI, 'cur'); d = await E.evaluate(DOVE)
        atteso(d0[1] > 0 and d[:2] == d0[:2] and await E.evaluate(VISTA) == d[1] and (await E.evaluate(DOVEC))[:2] == ['2 di 3', 1] and len(cu) == 3 and all(FRASE(J['c'][i]) in cu[i] for i in range(3)), f'uscendo dalla pagina e tornando subito si ritrovano le due file dov\'erano, con le stesse curiosità: {d0[0]} → {d[0]}')
        await E.evaluate("apri('casa')"); await E.wait_for_timeout(500); await E.evaluate(PV + ".stato().vista=Date.now()-2*60000"); await apri_calcio(E); await E.wait_for_timeout(1200)  # come se la pagina fosse rimasta chiusa due minuti
        cu = await E.evaluate(TESTI, 'cur'); atteso(len(cu) == 3 and all(FRASE(J['c'][(2 + i) % m]) in cu[i] for i in range(3)) and (await E.evaluate(DOVE))[0] == '1 di 5' and (await E.evaluate(DOVEC))[0] == '1 di 3', 'tornando dopo più di un minuto è una visita nuova: si parte dalla prima scheda delle due file e le curiosità sono le tre che vengono dopo')
        for _ in range(2): await E.evaluate(AVANTI_C); await E.wait_for_timeout(700)
        atteso(await E.evaluate(PV + ".memoria().cur['111']") == 5 % m, f'lette anche queste tre, si riparte da quella dopo (finite le {m}, il giro ricomincia dalla prima): ' + str(await E.evaluate(PV + ".memoria().cur")))
        await E.reload(); await E.wait_for_timeout(2500); await apri_calcio(E); await E.wait_for_timeout(1500); cu = await E.evaluate(TESTI, 'cur'); atteso(len(cu) == 3 and FRASE(J['c'][5 % m]) in cu[0], 'anche dopo aver richiuso e riaperto l\'app')
        # ---- 5. solo la squadra del cuore ha le schede; con poco movimento le frecce non animano ----
        await E.click('[data-a=altra]'); await E.wait_for_timeout(500); await E.click('[data-tifo="103"]'); await E.wait_for_timeout(2200)
        atteso(await E.evaluate("[...document.querySelectorAll('.ca-pag .calpg')].map(p=>p.querySelectorAll('.ca-str').length)") == [2, 0, 0], 'la squadra seguita in più e la Serie A restano com\'erano: le due file di schede sono solo nella pagina della squadra del cuore')
        await E.click('.ca-tabs [data-pag="0"]'); await E.wait_for_timeout(700); await E.emulate_media(reduced_motion='reduce')
        await E.evaluate("document.querySelector('.ca-fr[data-strv=\"1\"]').click()"); x = await E.evaluate("document.querySelector('.ca-str').scrollLeft"); await E.wait_for_timeout(700)
        atteso(x > 200 and abs(x - await E.evaluate("document.querySelector('.ca-str').scrollLeft")) < 2, f'con «Riduci movimento» la scheda cambia subito, senza scorrimento animato ({round(x)})'); await E.emulate_media(reduced_motion='no-preference')
        # ---- 6. l'impaginazione regge a 402, 393 e 320 punti, anche sull'ultima scheda di ognuna delle due file ----
        for W, H in [(402, 874), (393, 852), (320, 568)]:
            await E.set_viewport_size({'width': W, 'height': H}); await E.wait_for_timeout(500); pr = await E.evaluate(CHK); atteso(not pr, f'impaginazione a {W} punti: {pr}')
            for _ in range(6): await E.evaluate("document.querySelector('.ca-fr[data-strv=\"1\"]').click()"); await E.wait_for_timeout(120)
            for _ in range(3): await E.evaluate(AVANTI_C); await E.wait_for_timeout(120)
            await E.wait_for_timeout(600); pr = await E.evaluate(CHK); atteso(not pr and (await E.evaluate(DOVE))[0] == '5 di 5' and (await E.evaluate(DOVEC))[0] == '3 di 3', f'e sull\'ultima scheda delle due file, a {W} punti: {pr} {await E.evaluate(DOVE)} {await E.evaluate(DOVEC)}')
            if W == 402: await E.screenshot(path=os.path.join(TMP, 'calcio_schede_B.png'))
            await E.evaluate("document.querySelectorAll('.ca-str').forEach(s=>s.scrollTo({left:0,behavior:'instant'}))"); await E.wait_for_timeout(400)
        await E.set_viewport_size({'width': 402, 'height': 874})
        # ---- 7. si gioca: la partita in corso sta nella scheda grande, non tra le notizie; il limite dell'aggiornamento scende a un minuto ----
        F, eF = await entra(b, R, 'e'); await F.set_viewport_size({'width': 402, 'height': 874}); await apri_calcio(F); await F.wait_for_timeout(1500); await F.click('[data-tifo="110"]'); await F.wait_for_timeout(2500)
        tipi = await F.evaluate(TIPI); t = await F.evaluate(P0 + ".querySelector('.ca-big').innerText.replace(/\\s+/g,' ')"); print('si gioca:', tipi, t)
        atteso(len(tipi) == 2 and tipi[0][0] == 'classifica' and 'viva' not in tipi[0] and 'prossima' not in tipi[0] and tipi[1] == ['cur', 'cur', 'cur'] and "IN CORSO · 62'" in t.upper() and '1–1' in t and 'Milan' in t and 'Inter' in t, f'partita in corso: minuto e risultato stanno nella scheda grande, sopra le due file, e non si ripetono tra le notizie; le curiosità restano nella loro fila: {tipi}')
        await F.evaluate(PV + ".memoria().t.tutto=Date.now()-30000"); n = RICH(); await F.click('.ca-fr[data-strv="1"]'); await F.wait_for_timeout(900); atteso(RICH() == n, 'si gioca, dati di mezzo minuto fa: scorrendo non si richiede')
        await F.evaluate(PV + ".memoria().t.tutto=Date.now()-2*60000"); await F.click('.ca-fr[data-strv="1"]'); await F.wait_for_timeout(1500); atteso(RICH() - n >= 4, f'si gioca, dati di due minuti fa: scorrendo si aggiorna ({RICH() - n} richieste)')
        # ---- 8. quando un dato manca la scheda non c'è: niente è inventato ----
        TOGLI.update(rosa=True, prossime=True, stadio=True, classifica='109')
        G, eG = await entra(b, R, 'f'); await G.set_viewport_size({'width': 402, 'height': 874}); await apri_calcio(G); await G.wait_for_timeout(1500)
        atteso(await G.locator('.ca-venti [data-tifo]').count() == 19, 'premessa: la classifica arrivata non ha la Fiorentina'); TOGLI['classifica'] = ''
        await G.evaluate("FM.moduli.calcio.aggiorna(true)"); await G.wait_for_timeout(1500); await G.click('[data-tifo="109"]'); await G.wait_for_timeout(600); TOGLI['classifica'] = '109'; await G.wait_for_timeout(2200)
        await G.evaluate("FM.moduli.calcio.aggiorna(true)"); await G.wait_for_timeout(1800)
        tipi = await G.evaluate(TIPI); tt = ' | '.join(sum([await G.evaluate(TESTI, k) for k in ('forma', 'cur')], [])); print('dati che mancano:', tipi, '·', await G.evaluate("document.querySelector('.ca-eroe small').textContent"))
        atteso(tipi == [['forma'], ['cur', 'cur', 'cur']], f'senza classifica della squadra, senza prossime partite e senza rosa: tra le notizie restano solo le ultime partite; le curiosità ci sono: {tipi}')
        atteso('🏟️' not in await G.evaluate("[...document.querySelectorAll('.ca-sk')].map(c=>c.textContent).join(' ')") and 'Fonte: ' + CUR['109']['fonte'] in tt, 'nessuno stadio inventato; le curiosità ci sono anche senza classifica')
        TOGLI.update(rosa=False, prossime=False, stadio=False, classifica='')
        await G.evaluate(PV + ".curiosita()['109'].fonte='';" + PV + ".curiosita()['109'].u='';" + PV + ".ridisegna()"); await G.wait_for_timeout(500)
        cu = await G.evaluate(TESTI, 'cur'); atteso(len(cu) == 3 and all('Fonte: non indicata' in c for c in cu), 'se la fonte manca, la scheda lo dice: ' + (cu[0][-40:] if cu else ''))
        await G.evaluate("(()=>{const c=" + PV + ".curiosita()['109'].c;c[0]={t:'Frase di prova con una fonte sua',fonte:'Fonte di prova',u:'https://example.org/fonte'};c[1]={t:'Frase di prova con un indirizzo che non va',fonte:'Altra fonte',u:'javascript:window._y=1'};" + PV + ".ridisegna()})()"); await G.wait_for_timeout(500)
        cu = await G.evaluate(TESTI, 'cur'); lk = await G.evaluate("[..." + P0 + ".querySelectorAll('.ca-sk[data-k=cur]')].map(c=>{const a=c.querySelector('.fo a');return a?a.getAttribute('href'):''})")
        atteso(len(cu) == 3 and 'Fonte: Fonte di prova' in cu[0] and lk[:2] == ['https://example.org/fonte', ''] and 'Fonte: Altra fonte' in cu[1] and 'Fonte: non indicata' in cu[2], f'una curiosità può avere una fonte sua; un indirizzo che non comincia per https resta testo, non diventa un collegamento: {lk}')
        await G.evaluate("FM.moduli.calcio.aggiorna(true)"); await G.wait_for_timeout(1800); await G.evaluate(PV + ".curiosita()['109'].nome='Un\\'altra squadra';" + PV + ".ridisegna()"); await G.wait_for_timeout(500)
        tipi = await G.evaluate(TIPI); tit = await G.evaluate("[..." + P0 + ".querySelectorAll('.ca-strt')].map(x=>x.textContent)")
        atteso(len(tipi) == 1 and 'cur' not in tipi[0] and 'classifica' in tipi[0] and tit == ['Notizie'], f'se il numero della squadra non corrisponde più al nome scritto nel file, le sue curiosità non si mostrano (e la loro fila, col titolo, non c\'è): {tipi} {tit}')
        # ---- 9. nell'app di Marco (il Calcio tra le sue app): stesse schede, dentro il pannello ----
        await R.set_viewport_size({'width': 402, 'height': 874}); await R.evaluate("document.getElementById('fmMenuBtn').click()"); await R.wait_for_timeout(300); await R.evaluate("document.querySelector('#fmMenuV [data-k=\"prova-calcio\"]').click()"); await R.wait_for_timeout(2500)
        if await R.locator('.ca-venti [data-tifo="239"]').count(): await R.click('.ca-venti [data-tifo="239"]'); await R.wait_for_timeout(2800)
        tipi = await R.evaluate(TIPI); cu = await R.evaluate(TESTI, 'cur'); print('app di Marco:', tipi)
        atteso(len(tipi) == 2 and tipi[0][0] == 'classifica' and tipi[1] == ['cur', 'cur', 'cur'] and len(cu) == 3 and FRASE(CUR['239']['c'][0]) in cu[0], f'app di Marco: le stesse due file, con le curiosità della sua squadra: {tipi}')
        await R.evaluate("document.querySelector('.ca-fr[data-strv=\"1\"]').click()"); await R.wait_for_timeout(900); d = await R.evaluate(DOVE)
        atteso(d[1] == 1 and not await R.evaluate("document.documentElement.scrollWidth>innerWidth+1") and await R.evaluate("(()=>{const s=document.querySelector('.ca-str').getBoundingClientRect();return s.left>=0&&s.right<=innerWidth+1})()"), f'app di Marco: si scorre e niente esce di lato: {d}')
        # nell'app di Marco ogni sincronizzazione ricrea la pagina del modulo aperto: la striscia deve restare sulla scheda dov'era, con le stesse curiosità
        await R.evaluate("window._pag=document.querySelector('.ca-pag')"); await R.evaluate("window.dispatchEvent(new CustomEvent('fm-sync'))"); await R.wait_for_timeout(1500)
        rifatta = await R.evaluate("window._pag!==document.querySelector('.ca-pag')"); d2 = await R.evaluate(DOVE); cu2 = await R.evaluate(TESTI, 'cur')
        atteso(rifatta and d2 == d and await R.evaluate(VISTA) == 1 and cu2 == cu, f'app di Marco: la pagina viene ricreata a ogni sincronizzazione ({rifatta}), ma la striscia resta dov\'era con le stesse curiosità: {d} → {d2}')
        await R.screenshot(path=os.path.join(TMP, 'calcio_schede_marco.png'))
        print('errori', eR, eE, eF, eG); await b.close()
asyncio.run(main())
