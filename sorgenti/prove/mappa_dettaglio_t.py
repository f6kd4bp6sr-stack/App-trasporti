import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio, re, json
"""La mappa col dettaglio (23/12/2026): superfici (isolati, parchi coi buchi), e da vicino i riquadri di dettaglio da 1 km con gli edifici uno
per uno, gli alberi e i punti, e da vicinissimo i numeri civici. Regola di Marco: ogni cosa entra solo alla distanza a cui la mappa resta
leggibile, e si scarica solo quando serve. Qui la mappa è finta (pochi oggetti in posti noti, serviti al posto dei file veri): si controlla
che cosa viene chiesto alla rete a ogni distanza e di che colore sono i punti dove stanno gli oggetti."""
VIA = "document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove());document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"
ST = "document.querySelector('.fm-mappa')._mappa.stato()"
# ---- la mappa finta: unità da 2 m nei riquadri di base, da 1 m in quelli di dettaglio; chi guarda sta in (448, 122) metri (piazza Castello)
INDICE = {'v': 'prova-1', 'o': [45.07, 7.68], 'u': 2, 'km': 2, 'kd': 1, 'celle': ['0_0', '-1_0', '0_-1', '-1_-1'], 'luoghi': {}, 'zona': [-4000, -4000, 4000, 4000],
          'fonte': '© OpenStreetMap contributors (ODbL), prova', 'strati': {'d': ['0_0', '1_0', '0_1'], 'n': ['0_0']}}
BASE_00 = {'c': ['residential', 'isolato', 'parco', 'metro', 'noto'], 'n': ['', 'Via Prova'],
           's': [[0, 1, 0, 61, 1000, 0],                                              # una via dritta lungo y = 122 m
                 [1, 0, 150, 100, 50, 0, 0, 50, -50, 0, 0, -50],                      # un isolato: il quadrato (300..400, 200..300) m
                 [2, 0, 300, 100, 100, 0, 0, 100, -100, 0, 0, -100],                  # un parco: (600..800, 200..400) m, giro antiorario…
                 [2, 0, 325, 125, 0, 50, 50, 0, 0, -50, -50, 0],                      # …con un buco (650..750, 250..350) m, giro orario
                 [3, 0, 150, 225, 200, 0],                                            # il tracciato della metro: da (300, 450) a (700, 450) m
                 [4, 0, 80, 190, 40, 0, 0, 40, -40, 0, 0, -40]],                      # un edificio di riferimento grande: (160..240, 380..460) m, si vede già a media distanza
           'e': [[1, 250, 61, 0, 360]],
           'p': [['f', 'Farmacia Prova', 260, 20], ['c', 'Chiesa Prova', 200, 20], ['z', 'Piazza Prova', 190, -40], ['w', 'Fiume Prova', 270, -40], ['a', 'Statua Prova', 300, -30], ['r', 'Torre Prova', 100, 215]]}
VUOTO = {'c': [], 'n': [], 's': [], 'e': []}
DETT_00 = {'u': 1, 'ed': [[500, 150, 30, 0, 0, 30, -30, 0, 0, -30]], 'ea': [[540, 150, 20, 0, 0, 20, -20, 0, 0, -20]], 'et': [[570, 150, 20, 0, 0, 20, -20, 0, 0, -20]], 'en': [[600, 150, 20, 0, 0, 20, -20, 0, 0, -20]],  # un edificio, uno alto, una torre, uno di riferimento
           'bn': [[440, 132, 30, 0, 0, 6, -30, 0, 0, -6]], 'al': [520, 200, 10, 0, 10, 0], 'fi': [[400, 90, 50, 0]],                                                      # una banchina accanto alla via
           'pt': {'to': [480, 60], 'wc': [560, 60], 'st': [448, 100, 30, 0], 'sm': [400, 60]}}
DETT_10 = {'u': 1, 'ed': [[1500, 150, 30, 0, 0, 30, -30, 0, 0, -30]]}
CIV_00 = {'u': 1, 'n': [[505, 145, '12'], [20, 0, '14bis'], [-60, 0, '10']]}
FILE = {'indice.json': INDICE, '0_0.json': BASE_00, '-1_0.json': VUOTO, '0_-1.json': VUOTO, '-1_-1.json': VUOTO, 'citta.json': VUOTO, 'd/0_0.json': DETT_00, 'd/1_0.json': DETT_10, 'n/0_0.json': CIV_00}
RICH = []
async def finta(route):
    k = re.sub(r'^.*/mappa/', '', route.request.url).split('?')[0]; RICH.append(k)
    if k in FILE: await route.fulfill(json=FILE[k])
    else: await route.fulfill(status=404, body='non c\'è')  # d/0_1.json: l'indice dice che c'è ma non arriva
# il colore del punto della mappa che sta a (mx, my) metri, come [r, g, b]; e quello atteso per una voce delle tinte dell'app
PUNTO = """([mx,my])=>{const el=document.querySelector(SEL),m=el._mappa.stato(),c=el.querySelector('canvas'),k=c.width/m.w,x=Math.round((m.w/2+(mx-m.x)*m.s)*k),y=Math.round((m.h/2-(my-m.y)*m.s)*k);
  if(x<0||y<0||x>=c.width||y>=c.height)return null;const d=c.getContext('2d').getImageData(x,y,1,1).data;return [d[0],d[1],d[2]]}"""
TINTA = """n=>{const el=document.querySelector(SEL),t=FM_MAPPA.tinte[el._ultimo.scuro?'scuro':'chiaro'][n];return [parseInt(t.slice(1,3),16),parseInt(t.slice(3,5),16),parseInt(t.slice(5,7),16)]}"""
async def main():
    global ctx
    ctx = ctx3
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await ctx3(b)
        await R.route('**/muoviti/mappa/**', finta)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(900); await R.evaluate(VIA)
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500); await R.evaluate(VIA)
        await R.evaluate("(async()=>{await caches.delete('fm-mappa')})()")
        await R.evaluate("[...document.querySelectorAll('nav button')].find(x=>/Muoviti/.test(x.textContent)).click()"); await R.wait_for_timeout(600)
        await R.evaluate("[...document.querySelectorAll('.pgt button')].find(x=>/Cerca/.test(x.textContent)&&x.offsetHeight).click()")
        await R.wait_for_function("()=>{const m=document.querySelector('.fm-mappa');if(!m||!m._mappa)return false;const s=m._mappa.stato();return s.pronta&&s.servono.length&&s.servono.every(k=>s.riquadri.includes(k))}", timeout=15000); await R.wait_for_timeout(500)
        SEL = '.fm-mappa'; S = await R.evaluate("FM_MAPPA.soglie")
        px = lambda x, y: R.evaluate(PUNTO.replace('SEL', json.dumps(SEL)), [x, y]); tinta = lambda n: R.evaluate(TINTA.replace('SEL', json.dumps(SEL)), n)
        async def colore(punti, nome):
            """quanti dei punti dati hanno il colore di quella voce (una fermata, un mezzo o una scritta può coprirne uno: se ne guardano cinque)"""
            t = await tinta(nome); v = [await px(x, y) for x, y in punti]; return sum(1 for c in v if c == t), v
        async def tasto(k, volte=1):
            for _ in range(volte): await R.evaluate("k=>document.querySelector('.fm-mappa [data-mz=\"'+k+'\"]').click()", k); await R.wait_for_timeout(250)
            await R.wait_for_timeout(700); return await R.evaluate(ST)
        async def fino(cond, k, mass=8):
            s = await R.evaluate(ST)
            for _ in range(mass):
                if cond(s['s']): break
                s = await tasto(k)
            return s
        dett = lambda: [x for x in RICH if x.startswith('d/')]; civ = lambda: [x for x in RICH if x.startswith('n/')]
        # ---- 1. a media distanza: gli isolati e il parco col buco, nessun riquadro di dettaglio chiesto ----
        s = await fino(lambda v: S['isolati'] <= v < S['dettaglio'] and v <= 0.5, '-'); s = await fino(lambda v: v >= 0.3, '+')
        atteso(S['isolati'] <= s['s'] < S['dettaglio'], f"premessa: la mappa è a media distanza ({s['s']:.2f} punti per metro, tra {S['isolati']} e {S['dettaglio']})")
        atteso(not dett() and not civ(), f"a media distanza non si chiede nessun riquadro di dettaglio né di civici: {dett()} {civ()}")
        iso, fuori = await colore([(350, 250), (320, 220), (380, 220), (320, 280), (380, 280)], 'isolato'), await colore([(450, 320), (470, 340), (430, 340), (450, 360), (500, 330)], 'fondo')
        atteso(iso[0] >= 4 and fuori[0] >= 4, f"l'isolato è disegnato col suo colore ({iso}) e fuori c'è il fondo ({fuori})")
        par, buco = await colore([(620, 380), (780, 380), (620, 220), (780, 220), (700, 385)], 'parco'), await colore([(700, 300), (670, 270), (730, 270), (670, 330), (730, 330)], 'fondo')
        atteso(par[0] >= 4 and buco[0] >= 4, f"il parco è pieno ({par}) e il suo buco resta vuoto ({buco}): anello esterno e buco hanno versi opposti")
        atteso(s['ultimo']['edifici'] == 0 and s['ultimo']['alberi'] == 0 and s['ultimo']['civici'] == 0 and s['ultimo']['luoghi'] >= 1, f"niente edifici, alberi o civici a questa distanza; i luoghi sì: {s['ultimo']}")
        noto = await colore([(200, 420), (180, 400), (220, 400), (180, 445), (220, 445)], 'noto')
        atteso(noto[0] >= 4 and S['noti'] <= s['s'], f"l'edificio di riferimento grande si vede già a media distanza, col suo colore: {noto}")
        metro = await colore([(310 + 37 * k, 450) for k in range(10)], 'fondo'); sopra = await colore([(310 + 37 * k, 470) for k in range(10)], 'fondo')
        atteso(2 <= metro[0] <= 7 and sopra[0] >= 8, f"il tracciato della metro è disegnato, e tratteggiato davvero (su dieci punti lungo la linea {10 - metro[0]} sono colorati e {metro[0]} no; poco più in là c'è il fondo: {sopra[0]} su 10)")
        # ---- 2. da vicino: arriva il riquadro di dettaglio (uno solo: quello che si vede) e l'edificio è disegnato ----
        s = await fino(lambda v: v >= S['dettaglio'], '+'); await R.wait_for_function("()=>document.querySelector('.fm-mappa')._mappa.stato().dettaglio.includes('0_0')", timeout=8000); await R.wait_for_timeout(400); s = await R.evaluate(ST)
        atteso(dett() == ['d/0_0.json'] and not civ(), f"da vicino ({s['s']:.2f}) si chiede il solo riquadro di dettaglio che si vede, e nessun civico: {dett()} {civ()}")
        ed, vic = await colore([(515, 165), (505, 155), (525, 155), (505, 175), (525, 175)], 'edificio'), await colore([(515, 190), (540, 165), (490, 165), (515, 140)], 'edificio')
        atteso(ed[0] >= 4 and vic[0] == 0 and s['ultimo']['edifici'] == 4, f"l'edificio è disegnato al suo posto ({ed}) e non altrove ({vic}): {s['ultimo']}")
        alto, torre, ban = await colore([(550, 160), (545, 155), (555, 155), (545, 165), (555, 165)], 'edAlto'), await colore([(580, 160), (575, 155), (585, 155), (575, 165), (585, 165)], 'edTorre'), await colore([(455, 135), (445, 134), (465, 134), (450, 136), (460, 136)], 'banchina')
        rif = await colore([(610, 160), (605, 155), (615, 155), (605, 165), (615, 165)], 'noto')
        atteso(alto[0] >= 4 and torre[0] >= 4 and rif[0] >= 4 and len({tuple(await tinta(n)) for n in ('edificio', 'edAlto', 'edTorre', 'noto', 'isolato')}) == 5, f"l'edificio alto, la torre e quello di riferimento hanno ciascuno il suo colore: {alto} {torre} {rif}")
        atteso(ban[0] >= 3, f"la banchina è disegnata accanto alla via, sopra la strada: {ban}")
        # ---- 3. più vicino: alberi e punti; i civici solo da vicinissimo ----
        s = await fino(lambda v: v >= max(S['alberi'], 1.15), '+')
        atteso(s['ultimo']['alberi'] == 3 and s['ultimo']['punti'] >= 2 and (s['s'] >= S['civici'] or not civ()), f"a {s['s']:.2f}: i tre alberi e i punti (fontanella, bagni, attraversamenti) ci sono, i civici non ancora: {s['ultimo']} {civ()}")
        s = await fino(lambda v: v >= S['civici'], '+'); await R.wait_for_function("()=>document.querySelector('.fm-mappa')._mappa.stato().numeri.includes('0_0')", timeout=8000); await R.wait_for_timeout(400); s = await R.evaluate(ST)
        atteso(civ() == ['n/0_0.json'] and s['ultimo']['civici'] >= 2 and dett() == ['d/0_0.json'], f"da vicinissimo ({s['s']:.2f}) arrivano i civici, una volta sola: {civ()} {s['ultimo']}")
        atteso(s['ultimo']['ms'] < 60, f"il disegno resta svelto: {s['ultimo']['ms']:.1f} ms")
        # ---- 4. allontanandosi: niente più edifici, e niente richieste nuove (i riquadri già presi restano) ----
        s = await fino(lambda v: v < S['dettaglio'], '-'); atteso(s['ultimo']['edifici'] == 0 and s['ultimo']['civici'] == 0 and dett() == ['d/0_0.json'] and civ() == ['n/0_0.json'], f"tornando a media distanza gli edifici non si disegnano e non si chiede altro: {s['ultimo']} {dett()} {civ()}")
        # ---- 5. il dettaglio c'è ovunque, senza interruttori (deciso da Marco): anche lontano dal centro arriva quando ci si avvicina. Un riquadro che non arriva non si richiede a ogni disegno ----
        CREA = """async ([mx, my, id]) => { const d = document.createElement('div'); d.id = id; d.style.cssText = 'position:fixed;left:0;top:0;width:370px;height:400px;z-index:99999'; document.body.appendChild(d);
          const m = FM_MAPPA.crea({ base: 'mappa/' }); m.el.style.height = '400px'; d.appendChild(m.el); await m.pronto; m.vista(45.07 + my / 110540, 7.68 + mx / (111320 * Math.cos(45.07 * Math.PI / 180)), 150, true);
          for (let i = 0; i < 12; i++) { m.ridisegna(); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); } await new Promise(r => setTimeout(r, 700)); const s = m.stato(); return { s: s.s, dettaglio: s.dettaglio, ultimo: s.ultimo }; }"""
        n = len(RICH); c = await R.evaluate(CREA, [1515, 165, 'provaT'])
        atteso(c['s'] >= S['dettaglio'] and RICH[n:].count('d/1_0.json') == 1 and c['ultimo']['edifici'] == 1, f"guardando da vicino un posto lontano dal centro il suo dettaglio arriva e l'edificio si vede: {RICH[n:]} {c['ultimo']}")
        await R.evaluate("document.getElementById('provaT').remove()"); n = len(RICH); c = await R.evaluate(CREA, [500, 1500, 'provaK'])
        atteso(RICH[n:].count('d/0_1.json') == 1 and c['ultimo']['edifici'] == 0, f"un riquadro di dettaglio che non arriva si chiede una volta sola, non a ogni disegno (dodici disegni): {RICH[n:]}")
        await R.evaluate("document.getElementById('provaK').remove()")
        atteso(not [x for x in RICH if x not in FILE and x != 'd/0_1.json'] and await R.evaluate("localStorage.getItem('fm-mappa-scorta')") != 'prova-1', f"senza «scorta» nell'indice non si scarica niente da soli: {sorted(set(RICH))}")
        atteso(not eR, 'nessun errore nella pagina: ' + str(eR)); print('errori', eR)
        await b.close()
    print('PROBLEMI:', FALLITI or 'nessuno')
asyncio.run(main())
