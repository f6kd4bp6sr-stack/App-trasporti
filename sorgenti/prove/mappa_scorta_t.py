import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio, re, json
"""La scorta della mappa (23/12/2026, deciso da Marco): il centro e i quartieri attorno il telefono li scarica da solo, una volta per ogni
versione dei dati, fino ai numeri civici; il resto della città e i comuni vicini quando li si guarda. Qui la mappa è finta (pochi file, serviti
al posto di quelli veri): si controlla che cosa parte da solo, in che ordine, che non riparta, che dopo un intoppo riprenda da dove era
rimasta, e che senza rete quella parte ci sia davvero. Coi dati veri la stessa cosa la prova mappa_t (ultima parte)."""
VIA = "document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove());document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"
# la scorta è il quadrato (-2000..2000) m: i quattro riquadri di base intorno al centro, e i riquadri da 1 km che ci stanno dentro
INDICE = {'v': 'prova-1', 'o': [45.07, 7.68], 'u': 2, 'km': 2, 'kd': 1, 'celle': ['1_0', '0_0', '-1_0', '0_-1', '-1_-1'], 'luoghi': {}, 'zona': [-6000, -6000, 6000, 6000],
          'fonte': '© OpenStreetMap contributors (ODbL), prova', 'strati': {'d': ['2_0', '1_1', '0_0', '-1_0', '0_2'], 'n': ['3_3', '1_1', '0_0']}, 'scorta': [-2000, -2000, 2000, 2000]}
BASE = {'c': ['residential'], 'n': ['', 'Via Prova'], 's': [[0, 1, 0, 61, 1000, 0]], 'e': [[1, 250, 61, 0, 360]]}
DETT = {'u': 1, 'ed': [[500, 150, 30, 0, 0, 30, -30, 0, 0, -30]]}
CIV = {'u': 1, 'n': [[505, 145, '12'], [20, 0, '14bis'], [-60, 0, '10']]}
# nell'ordine atteso: prima la base, poi gli edifici, poi i civici, ogni volta dal centro verso fuori (a pari distanza, l'ordine dell'indice)
SCORTA = ['0_0.json', '-1_0.json', '0_-1.json', '-1_-1.json', 'd/0_0.json', 'd/-1_0.json', 'd/1_1.json', 'n/0_0.json', 'n/1_1.json']
FUORI = ['1_0.json', 'd/2_0.json', 'd/0_2.json', 'n/3_3.json']  # esistono, ma sono fuori dalla scorta: si scaricano solo guardandoli
RICH = []; ROTTO = set(); SPENTA = [False]
async def finta(route):
    k = re.sub(r'^.*/mappa/', '', route.request.url).split('?')[0]; RICH.append(k)
    if SPENTA[0]: await route.abort()
    elif k in ROTTO: await route.fulfill(status=503, body='riprova')
    elif k == 'indice.json': await route.fulfill(json=INDICE)
    elif k == 'citta.json' or re.fullmatch(r'-?\d+_-?\d+\.json', k): await route.fulfill(json=BASE)
    elif k.startswith('d/'): await route.fulfill(json=DETT)
    elif k.startswith('n/'): await route.fulfill(json=CIV)
    else: await route.fulfill(status=404, body='')
NEL_TELEFONO = "async([lista,v])=>{const c=await caches.open('fm-mappa');const out=[];for(const f of lista)if(await c.match('mappa/'+f+'?v='+v))out.push(f);return out}"
SEGNO = "localStorage.getItem('fm-mappa-scorta')"
async def main():
    global ctx
    ctx = ctx3
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await ctx3(b)
        await R.route('**/muoviti/mappa/**', finta)
        await R.add_init_script("if(!localStorage.getItem('mv-pagina')){localStorage.setItem('mv-pagina','2');localStorage.setItem('mv-pagina-ordine','3')}") # si parte con la Metro come ultima pagina: con «Cerca» (la prima, dal 27/12/2026) la mappa si prepara già all'avvio
        async def apri():
            await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(900); await R.evaluate(VIA)
            await R.evaluate("[...document.querySelectorAll('nav button')].find(x=>/Muoviti/.test(x.textContent)).click()"); await R.wait_for_timeout(600)
            await R.evaluate("[...document.querySelectorAll('.pgt button')].find(x=>/Cerca/.test(x.textContent)&&x.offsetHeight).click()")
            await R.wait_for_function("()=>{const m=document.querySelector('.fm-mappa');if(!m||!m._mappa)return false;const s=m._mappa.stato();return s.pronta&&s.servono.length&&s.servono.every(k=>s.riquadri.includes(k))}", timeout=15000)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(900); await R.evaluate(VIA)
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500); await R.evaluate(VIA)
        await R.evaluate("(async()=>{await caches.delete('fm-mappa')})()"); RICH.clear()
        # ---- 1. la prima volta: aperta la mappa, la scorta parte da sola, poco dopo, e arriva tutta ----
        await apri(); subito = list(RICH)
        atteso(not [x for x in subito if x.startswith(('d/', 'n/'))] and await R.evaluate(SEGNO) != 'prova-1', f"appena aperta la mappa si chiede solo quello che si guarda (la scorta aspetta un momento): {subito}")
        await R.wait_for_function("()=>localStorage.getItem('fm-mappa-scorta')==='prova-1'", timeout=15000)
        pacco = [x for x in RICH if x in SCORTA]
        atteso(sorted(pacco) == sorted(SCORTA), f"la scorta arriva tutta e ogni file una volta sola (anche quelli che la vista aveva già preso): {RICH}")
        atteso(not [x for x in RICH if x in FUORI[1:]] and RICH.count('1_0.json') <= 1, f"quello che sta fuori dalla scorta non si scarica da solo: {[x for x in RICH if x in FUORI]}")
        dopo = [x for x in RICH[len(subito):] if x in SCORTA]
        atteso(dopo == [x for x in SCORTA if x in dopo] and len(dopo) >= 5, f"in ordine: prima la base, poi gli edifici, poi i civici, dal centro verso fuori: {dopo}")
        atteso(await R.evaluate(NEL_TELEFONO, [SCORTA, 'prova-1']) == SCORTA, 'tutti i file della scorta sono nella memoria del telefono')
        # ---- 2. le volte dopo: non riparte (né riaprendo l'app, né tornandoci, né aprendo un'altra mappa) ----
        RICH.clear(); await apri(); await R.wait_for_timeout(3200)
        await R.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); ancora = await R.evaluate("FM_MAPPA.scorta()"); await R.wait_for_timeout(300)
        atteso(RICH == ['indice.json'] and ancora is True, f"fatta una volta, alla riapertura si chiede solo l'indice: {RICH}")
        # ---- 3. senza rete, da vicinissimo, in un punto della scorta mai guardato: edifici e civici vengono dal telefono ----
        SPENTA[0] = True; RICH.clear()
        await R.evaluate("document.querySelector('.fm-mappa')._mappa.vista(45.07+165/110540, 7.68+515/(111320*Math.cos(45.07*Math.PI/180)), 60, true)")
        await R.wait_for_function("()=>{const s=document.querySelector('.fm-mappa')._mappa.stato();return s.ultimo&&s.ultimo.edifici>0&&s.ultimo.civici>0}", timeout=10000); s = await R.evaluate("document.querySelector('.fm-mappa')._mappa.stato()")
        atteso(s['ultimo']['edifici'] == 1 and s['ultimo']['civici'] >= 2 and not RICH and not s['errore'], f"senza rete la scorta c'è, fino ai numeri civici, e niente viene chiesto: {s['ultimo']} {RICH} {s['errore']}")
        # ---- 4. esce una versione nuova dei dati e a metà un file non arriva: ci si ferma lì, senza segnare fatto; poi si riprende da dove si era ----
        SPENTA[0] = False; INDICE['v'] = 'prova-2'; ROTTO.add('d/-1_0.json'); RICH.clear(); await apri()
        for _ in range(60):
            await R.wait_for_timeout(200)
            if 'd/-1_0.json' in RICH: break
        await R.wait_for_timeout(600); presi = await R.evaluate(NEL_TELEFONO, [SCORTA, 'prova-2'])
        atteso(RICH.count('d/-1_0.json') == 1 and not [x for x in RICH if x in ('d/1_1.json', 'n/0_0.json', 'n/1_1.json')] and await R.evaluate(SEGNO) != 'prova-2' and presi == SCORTA[:5] and not await R.evaluate(NEL_TELEFONO, [SCORTA, 'prova-1']),
            f"versione nuova: la memoria di prima si svuota e la scorta riparte; al file che non arriva si ferma, senza insistere e senza segnare fatto: rete {RICH}, sul telefono {presi}")
        # senza rete non ci prova nemmeno; tornata la rete, al ritorno sull'app riprende dal file mancante (quelli già presi non si richiedono)
        ROTTO.clear(); RICH.clear(); await R._c.set_offline(True); await R.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); await R.wait_for_timeout(500)
        atteso(not RICH and await R.evaluate(SEGNO) != 'prova-2', f"senza rete la scorta non parte: {RICH}")
        await R._c.set_offline(False); await R.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); await R.wait_for_function("()=>localStorage.getItem('fm-mappa-scorta')==='prova-2'", timeout=15000)
        atteso(RICH == SCORTA[5:] and await R.evaluate(NEL_TELEFONO, [SCORTA, 'prova-2']) == SCORTA, f"tornando sull'app la scorta riprende da dove si era fermata e si completa: {RICH}")
        atteso(not eR, 'nessun errore nella pagina: ' + str(eR)); print('errori', eR)
        await b.close()
    print('PROBLEMI:', FALLITI or 'nessuno')
asyncio.run(main())
