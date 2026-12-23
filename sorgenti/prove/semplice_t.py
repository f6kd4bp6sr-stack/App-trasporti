import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
"""Trasporti e Oggi più semplici (12/12/2026): in Oggi «I miei mezzi» con i minuti letti da soli e ogni cosa una volta sola; niente striscia di
tasti disegnati su Oggi, Calendario e Messaggi; in Muoviti una sola riga di linguette (le linee col solo numero, Cerca, Metro, ⋯), una sola
casella di ricerca sempre in vista (fermata per nome o numero, via, linea; anche con un refuso), una riga di stato al posto di «Aggiorna orario»
(rossa senza rete o se GTT non risponde) e la fermata di andata e ritorno scelta per nome da un elenco.
In fondo, lo stesso per Muoviti di Marco: una riga di linguette a 320, il primo orario del 10 nella prima schermata, la riga di stato rossa senza
rete e di nuovo verde riprovando, la casella «Cerca» che trova una fermata e una linea, il popup con il tram del piano, «Turni» una volta nel menu."""
VIA = "document.querySelectorAll('.benv,.fm-festa,.fm-busta,.foglio').forEach(x=>x.remove())"
GIU = [False]; RETE = []
P10, P60 = paline_di('10'), paline_di('60')  # fermate qualsiasi delle due linee (le app partono vuote: le linee si aggiungono qui)
async def gtt_e(route):
    u = route.request.url; m = re.search(r'(?:palina|stop)=(\w+)', u)
    if not m or GIU[0]: return await route.abort()
    RETE.append(m.group(1))
    if 'gtt.to.it' not in u: return await route.abort()
    return await route.fulfill(json=[{'Linea': '10', 'Direzione': 'CENTRO, PIAZZA STATUTO', 'Passaggi': hm(4) + ';' + hm(12) + ';' + hm(31) + ';', 'PassaggiRT': [hm(4)]},
        {'Linea': '60', 'Direzione': 'PORTA SUSA, CORSO INGHILTERRA', 'Passaggi': hm(7) + ';' + hm(22) + ';', 'PassaggiRT': []},
        {'Linea': 'METRO', 'Direzione': 'BENGASI', 'Passaggi': hm(3) + ';' + hm(9) + ';', 'PassaggiRT': []}, {'Linea': 'METRO', 'Direzione': 'FERMI', 'Passaggi': hm(5) + ';' + hm(11) + ';', 'PassaggiRT': []}])
STRISCIA = "(()=>{const d=document.getElementById('fmDis');return [d.querySelectorAll('[data-vai]').length, Math.round(d.getBoundingClientRect().height)]})()"
TABS = "[...document.querySelectorAll('.pgt button')].map(b=>{const r=b.getBoundingClientRect();return [b.innerText.replace(/\\s+/g,' ').trim().split(' ').pop(),Math.round(r.top),Math.round(r.height),Math.round(r.left),Math.round(r.right)]})"
BOX = "document.querySelector('[data-vic=fermate]')"
CARTE = "[...document.querySelectorAll('[data-vic=fermate] .vc-card .vc-t b')].map(x=>x.innerText)"
async def cerca(E, q, attesa=600):
    await E.fill('#vcQ', q); await E.wait_for_timeout(attesa); return await E.evaluate(CARTE)
async def main():
    global ctx
    ctx = ctx3
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await ctx3(b)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.evaluate("localStorage.setItem('fm-r-natale26','1')") # la cena di Natale che Regia mette da sola in calendario qui non serve: il 23 dicembre sarebbe una seconda cena «di domani»
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        # una cena per domani sera, proposta da Regia: in Oggi di E deve comparire una volta sola
        await R.evaluate("(()=>{const d=new Date(Date.now()+864e5),p=n=>String(n).padStart(2,'0');return !!FM.proponi({k:'cena',q:d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate())+'T20:30',d:'da noi'})})()")
        await R.evaluate("FM.sync()"); await R.wait_for_timeout(1200)
        E, eE = await entra(b, R, 'e', linee=[{'lin': '10', 'pal': P10}, {'lin': '60', 'pal': P60}]); await E._c.route(re.compile(r'https://(www\.gtt|gpa\.madbob).*'), gtt_e); await E.set_viewport_size({'width': 393, 'height': 852})
        RETE.clear(); await E.evaluate("FM.orari.dimentica(); Object.keys(RTS).forEach(k=>delete RTS[k])"); await E.evaluate("FM.sync()"); await E.wait_for_timeout(900); await E.evaluate(VIA)

        # ---- 1. Oggi: «I miei mezzi» con i minuti, senza toccare niente ----
        await E.evaluate("apri('casa')"); await E.wait_for_timeout(2500); await E.evaluate(VIA)
        righe = await E.evaluate("[...document.querySelectorAll('#fmMezzi .mz-r')].map(x=>x.innerText.replace(/\\s+/g,' ').trim())"); testa = await E.inner_text('#fmMezzi .mz-h')
        print('I miei mezzi:', testa.replace('\n', ' '), righe)
        atteso(len(righe) == 2 and 'I miei mezzi' in testa and righe[0].startswith('10 ') and righe[1].startswith('60 '), 'in cima a Oggi di E c\'è «I miei mezzi», una riga per linea: ' + str(righe))
        atteso(bool(re.search(r'andata ●?[34]′ · 1[12]′', righe[0])) and bool(re.search(r'ritorno ●?[34]′', righe[0])) and '●' in righe[0] and bool(re.search(r'andata [67]′ · 2[12]′', righe[1])), 'i minuti dei prossimi passaggi di andata e ritorno (● se reali), letti da soli: ' + str(righe))
        atteso(set(RETE) >= set(P10 + P60) and '●' in testa and await E.locator('#fmMezzi button:not(.mz-r)').count() == 0, 'le quattro paline sono state chieste da sole all\'apertura, e nel riquadro non ci sono tasti per aggiornare: ' + str(sorted(set(RETE))))
        r = await E.evaluate("(()=>{const m=document.querySelector('#fmMezzi').getBoundingClientRect(),c=document.querySelector('.ciao').getBoundingClientRect(),g=document.querySelector('.griglia-oggi').getBoundingClientRect();return [m.top>=c.bottom-1,m.bottom<=g.top+1,m.top<innerHeight/2]})()")
        atteso(r == [True, True, True], 'il riquadro sta in cima, dopo il saluto e prima degli altri riquadri: ' + str(r))
        t = await E.inner_text('#main')
        atteso(await E.evaluate(STRISCIA) == [0, 0] and t.count('Fermate vicine') == 1 and 'Aggiorna orario' not in t, 'Oggi: niente striscia di tasti disegnati, «Fermate vicine» una volta sola, nessun tasto «Aggiorna orario»')
        # la cena di domani: una volta sola (il promemoria con i tre tasti in cima; un solo riquadro del calendario, senza gli stessi tasti)
        ids = await E.evaluate("[...document.querySelectorAll('#main [data-prs=si]')].map(x=>x.dataset.c)")
        atteso(await E.locator('#main [data-go=calendario]').count() == 1 and len(ids) >= 1 and len(ids) == len(set(ids)) and await E.locator('#main .fm-prom').count() == 1 and '🍝 Cena' not in [x.strip() for x in await E.evaluate("[...document.querySelectorAll('#main .tile h3')].map(x=>x.innerText)")],
               'la cena compare una volta sola: un riquadro per l\'appuntamento più vicino e i tasti «Ci sono / Forse / No» in un posto solo: ' + str(ids))
        await E.evaluate("document.querySelector('#main .fm-prom [data-prs=si]').click()"); await E.wait_for_timeout(700)
        atteso(await E.locator('#main .fm-prom').count() == 0 and await E.locator('#main [data-go=calendario]').count() == 1 and await E.evaluate(f"((FM.mio().rsvp||{{}})['{ids[0]}']||{{}}).s") == 'si', 'risposto «Ci sono» da lì: il promemoria sparisce, resta il riquadro del calendario')
        pr = await E.evaluate(CHK); atteso(not pr, 'Oggi a 393: impaginazione: ' + str(pr))
        # un tocco sulla riga apre quella linea in Muoviti
        await E.evaluate("document.querySelector('#fmMezzi [data-mezzo=\"1\"]').click()"); await E.wait_for_timeout(900)
        atteso(await E.evaluate("pagina") == 'trasporti' and await E.evaluate("pgT") == 1 and await E.evaluate("document.querySelector('.pgt button[aria-selected=true]').getAttribute('aria-label')") == 'Linea 60', 'un tocco sulla riga del 60 apre la linea 60 in Muoviti')

        # ---- 2. la striscia non c'è più nemmeno su Calendario e Messaggi ----
        for pg in ('calendario',): # i Messaggi (modulo spento) li guarda messaggi_modulo_t
            await E.evaluate(f"apri('{pg}')"); await E.wait_for_timeout(700); atteso(await E.evaluate(STRISCIA) == [0, 0], f'{pg}: niente striscia di tasti disegnati in cima')

        # ---- 3. Muoviti: una sola riga di linguette ----
        await E.evaluate("pgT=0; L.set('pgT',0); apri('trasporti')"); await E.wait_for_timeout(1500); await E.evaluate(VIA)
        tb = await E.evaluate(TABS); print('linguette:', tb)
        atteso([x[0] for x in tb] == ['10', '60', 'Cerca', 'Metro', 'Altro'] and len({x[1] for x in tb}) == 1 and all(x[2] >= 40 for x in tb) and tb[0][3] >= 0 and tb[-1][4] <= 393, 'una sola riga di linguette, tutte in vista a 393: le linee col solo numero, Cerca, Metro, ⋯: ' + str(tb))
        t = await E.inner_text('#main')
        atteso(await E.evaluate("document.querySelectorAll('#pager .dis').length") == 0 and 'Aggiorna orario' not in t and 'Controlla con GTT' not in t, 'niente disegni con i tasti in cima alle pagine e nessun tasto «Aggiorna orario» / «Controlla con GTT»')
        # ---- la riga di stato della linea: sottile, verde con l'ora; rossa senza rete; un tocco riprova ----
        ST = "(()=>{const b=document.querySelector('#pager [data-gtt=\"0\"]'),r=b.getBoundingClientRect(),c=getComputedStyle(b).color.match(/\\d+/g).map(Number);return {cls:b.className,t:b.innerText,h:Math.round(r.height),top:Math.round(r.top),rosso:c[0]>c[1]+60&&c[0]>c[2]+60,verde:c[1]>c[0]+40}})()"
        s = await E.evaluate(ST); print('stato:', s)
        atteso('ok' in s['cls'] and bool(re.search(r'aggiornato alle \d\d:\d\d', s['t'])) and s['verde'] and 40 <= s['h'] <= 56 and s['top'] < 200, 'in cima alla linea la riga di stato, verde, con l\'ora dell\'ultima lettura (gli orari arrivano da soli): ' + str(s))
        atteso(await E.evaluate("document.querySelector('#pager .pg-andata .prossimo')!==null"), 'i passaggi dell\'andata sono già nella pagina, senza toccare niente')
        nome = await E.evaluate("document.querySelector('#pager .pg-andata .t small').innerText"); atteso(nome.startswith('palina ' + P10[0] + ' · ') and len(nome) > 16, 'la palina salvata porta anche il nome della fermata: ' + nome)
        await E._c.set_offline(True); GIU[0] = True; await E.evaluate("document.querySelector('#pager [data-gtt=\"0\"]').click()"); await E.wait_for_timeout(1500); s = await E.evaluate(ST); print('senza rete:', s)
        atteso('ko' in s['cls'] and 'rete' in s['t'].lower() and 'riprovare' in s['t'] and s['rosso'], 'senza rete la riga di stato diventa rossa e dice «manca la rete · tocca per riprovare»: ' + str(s))
        await E._c.set_offline(False); await E.evaluate("document.querySelector('#pager [data-gtt=\"0\"]').click()"); await E.wait_for_timeout(1500); s = await E.evaluate(ST)
        atteso('ko' in s['cls'] and 'GTT non risponde' in s['t'] and s['rosso'], 'con la rete ma senza GTT: rossa, «GTT non risponde · tocca per riprovare»: ' + str(s))
        GIU[0] = False; await E.evaluate("document.querySelector('#pager [data-gtt=\"0\"]').click()"); await E.wait_for_timeout(1500); s = await E.evaluate(ST)
        atteso('ok' in s['cls'] and s['verde'], 'tornato GTT, un tocco sulla riga e torna verde: ' + str(s))

        # ---- 4. scegliendo la fermata dall'elenco si salva la palina giusta ----
        await E.evaluate("document.querySelector('[data-cambia=\"0-0\"]').click()"); await E.wait_for_timeout(600)
        op = await E.evaluate("(()=>{const s=document.querySelector('[data-palsel=\"0-0\"]');if(!s)return null;const g=[...s.querySelectorAll('optgroup')];return {gruppi:g.map(x=>x.label),scelta:s.value,voci:g.map(x=>[...x.querySelectorAll('option')].map(o=>[o.value,o.textContent]))}})()")
        atteso(bool(op) and len(op['gruppi']) == 2 and all(x.startswith('verso ') for x in op['gruppi']) and all(len(v) > 8 for v in op['voci']) and op['scelta'] == P10[0], 'con «Cambia» c\'è l\'elenco «Scegli la fermata» con le fermate della linea 10 divise per direzione, sulla fermata di adesso: ' + str(op and op['gruppi']))
        atteso(await E.locator('[data-pal="0-0"]').count() == 1 and await E.evaluate("linee()[0].pal[0]") == P10[0], 'resta il numero della palina come ripiego, e la palina di prima c\'è ancora')
        cod, voce = op['voci'][1][4]; await E.select_option('[data-palsel="0-0"]', cod); await E.wait_for_timeout(1500)
        nome = await E.evaluate("document.querySelector('#pager .pg-andata .t small').innerText")
        atteso(await E.evaluate("linee()[0].pal[0]") == cod and await E.evaluate("(FM.mio().prof.linee||[])[0].pal[0]") == cod and nome == 'palina ' + cod + ' · ' + voce.split(' · ')[0], f'scelta «{voce}» dall\'elenco: salvata la palina {cod}, con il suo nome: ' + nome)
        atteso(cod in RETE and await E.evaluate("document.querySelector('#pager .pg-andata .prossimo')!==null"), 'e gli orari della fermata nuova arrivano da soli')
        # una linea nuova, senza paline: lo stesso elenco; e in ⋯ c'è tutto il resto
        await E.evaluate("document.querySelector('.pgt button[aria-label^=Altro]').click()"); await E.wait_for_timeout(900); t = await E.evaluate("document.querySelector('#pager .pg:last-child').innerText")
        atteso('Aggiungi una linea' in t and 'GESTIONE' in t.upper() and 'AGENZIE' in t.upper() and 'Raggio' in t and 'Numero verde' in t, 'la pagina ⋯ ha «Aggiungi una linea», Gestione e Agenzie')
        await E.fill('#nuovaL', '15'); await E.evaluate("document.querySelector('[data-a=linea]').click()"); await E.wait_for_timeout(900)
        n = await E.evaluate("document.querySelectorAll('[data-palsel=\"2-0\"] optgroup, [data-palsel=\"2-1\"] optgroup').length"); tb = await E.evaluate(TABS)
        atteso(await E.evaluate("pgT") == 2 and n == 4 and [x[0] for x in tb] == ['10', '60', '15', 'Cerca', 'Metro', 'Altro'] and len({x[1] for x in tb}) == 1, 'aggiunta la linea 15: il suo gettone, la sua pagina e l\'elenco delle fermate per andata e ritorno; le linguette restano su una riga: ' + str(tb))
        await E.evaluate("document.querySelector('[data-toglilinea=\"2\"]').click()"); await E.wait_for_timeout(700)

        # ---- 5. «Cerca»: una sola casella, sempre in vista ----
        await E.evaluate("document.querySelector('.pgt button[data-p=\"2\"]').click()"); await E.wait_for_timeout(2500)
        v = await E.evaluate("(()=>{const q=document.querySelectorAll('#main input[placeholder*=erca], #main input#vcQ, #main input#vcLq'),r=document.querySelector('#vcQ').getBoundingClientRect();return [q.length,r.width>250,r.top>0&&r.bottom<300,document.querySelector('[data-vic=fermate] [data-a=cerca]')===null]})()")
        atteso(v == [1, True, True, True], 'nella pagina «Cerca» c\'è una sola casella di ricerca, in cima e già aperta (niente lente): ' + str(v))
        c = await E.evaluate(CARTE); t = await E.evaluate(BOX + ".innerText")
        atteso(len(c) >= 2 and 'aggiornato alle' in t and 'Vicine' in t and 'Preferiti' in t, 'senza testo: le fermate vicine, con gli orari chiesti da soli: ' + str(c[:2]))
        c = await cerca(E, 'castello'); atteso(len(c) >= 2 and c[0].endswith('- CASTELLO') and await E.evaluate(BOX + ".querySelector('.vc-via')===null"), 'una fermata per nome («castello»): prima quella che si chiama proprio così, senza il riquadro delle vie: ' + str(c[:3]))
        c = await cerca(E, 'castelo'); atteso(len(c) >= 1 and 'CASTELLO' in c[0], 'un refuso leggero («castelo») trova lo stesso: ' + str(c[:3]))
        c = await cerca(E, '472'); atteso(len(c) >= 1 and c[0].startswith('Fermata 472 '), 'una fermata per numero di palina: ' + str(c[:2]))
        c = await cerca(E, 'via nizza 230'); atteso(len(c) >= 5 and 'via Nizza' in await E.evaluate(BOX + ".querySelector('.vc-via')?.innerText||''"), 'una via con il civico: le fermate lungo la via: ' + str(c[:2]))
        await cerca(E, '10'); g = await E.evaluate("[...document.querySelectorAll('[data-vic=fermate] .vc-ltro [data-linea]')].map(x=>[x.innerText.trim().split(' ').pop(),Math.round(x.getBoundingClientRect().height)])")
        atteso(len(g) >= 1 and g[0][0] == '10' and all(x[1] >= 40 for x in g) and await E.evaluate("document.activeElement.id") == 'vcQ', 'una linea per numero: prima dei risultati i gettoni delle linee trovate (il 10 per primo), e il cursore resta nella casella: ' + str(g))
        await E.evaluate("document.querySelector('[data-vic=fermate] .vc-ltro [data-linea]').click()"); await E.wait_for_timeout(1500); t = await E.evaluate(BOX + ".innerText")
        atteso('Linea 10' in t and 'Salgo a' in t and '‹ Cerca' in t and 'Aggiorna orario' not in t and await E.locator('[data-vic=fermate] [data-agg].stato').count() == 1, 'un tocco sul gettone apre il percorso della linea 10, con la riga di stato al posto del tasto: ' + t.replace('\n', ' | ')[:120])
        await E.evaluate("document.querySelector('[data-vic=fermate] [data-a=linee]').click()"); await E.wait_for_timeout(500); atteso(await E.input_value('#vcQ') == '10', 'tornando indietro la ricerca è ancora lì')
        c = await cerca(E, 'statuto'); g = await E.evaluate("[...document.querySelectorAll('[data-vic=fermate] .vc-ltro [data-linea]')].map(x=>x.innerText.trim().split(' ').pop())")
        atteso('13+' in g and len(c) >= 1 and 'STATUTO' in c[0], 'una linea per nome (un capolinea: «statuto», dove parte il 13+): i gettoni delle linee e sotto le fermate: ' + str(g) + ' ' + str(c[:2]))
        await cerca(E, 'zzqq'); atteso('Nessuna fermata e nessuna via' in await E.evaluate(BOX + ".innerText"), 'niente trovato: lo dice')
        # senza rete la riga di stato di una fermata diventa rossa
        await cerca(E, ''); await E.wait_for_timeout(600); await E._c.set_offline(True); GIU[0] = True
        X = await E.evaluate("document.querySelector('[data-vic=fermate] [data-agg]').dataset.agg"); await E.evaluate(f"document.querySelector('[data-vic=fermate] [data-agg=\"{X}\"]').click()"); await E.wait_for_timeout(1500)
        s = await E.evaluate(f"(()=>{{const b=document.querySelector('[data-vic=fermate] [data-agg=\"{X}\"]'),c=getComputedStyle(b).color.match(/\\d+/g).map(Number);return [b.className,b.innerText,c[0]>c[1]+60,Math.round(b.getBoundingClientRect().height)]}})()")
        atteso('ko' in s[0] and 'rete' in s[1].lower() and 'riprovare' in s[1] and s[2] and s[3] >= 40, 'Cerca, senza rete: la riga di stato della fermata è rossa e si tocca per riprovare: ' + str(s))
        await E._c.set_offline(False); GIU[0] = False; await E.evaluate(f"document.querySelector('[data-vic=fermate] [data-agg=\"{X}\"]').click()"); await E.wait_for_timeout(1500)
        atteso(await E.evaluate(f"document.querySelector('[data-vic=fermate] [data-agg=\"{X}\"]').className") == 'stato ok', 'tornata la rete, un tocco e torna verde')
        # ---- la metro: una riga di stato sola ----
        await E.evaluate("[...document.querySelectorAll('.pgt button')].find(b=>/Metro/.test(b.innerText)).click()"); await E.wait_for_timeout(1800)
        m = await E.evaluate("(()=>{const b=document.querySelectorAll('#metroBox [data-a=aggiorna]');return [b.length,b[0].className,b[0].innerText]})()")
        atteso(m[0] == 1 and m[1].startswith('stato') and 'Aggiorna' not in m[2] and 'Controlla' not in m[2], 'metro: una riga di stato sola al posto di «Aggiorna orario» / «Controlla con GTT»: ' + str(m))
        # ---- a 320 e al buio: la riga resta una, niente esce di lato ----
        await E.set_viewport_size({'width': 320, 'height': 568}); await E.evaluate("document.documentElement.setAttribute('data-tema','scuro')"); await E.wait_for_timeout(500)
        for i in range(await E.locator('.pgt button').count()):
            await E.evaluate(f"document.querySelector('.pgt button[data-p=\"{i}\"]').click()"); await E.wait_for_timeout(900); tb = await E.evaluate(TABS); pr = await E.evaluate(CHK)
            atteso(len({x[1] for x in tb}) == 1 and not pr and await E.evaluate("document.documentElement.scrollWidth") <= 321, f'a 320, pagina {i + 1} dei mezzi: linguette su una riga, niente scorrimento di lato: {pr}')
        await E.evaluate("document.querySelector('.pgt button[data-p=\"0\"]').click()"); await E.wait_for_timeout(900)
        v = await E.evaluate("(()=>{const p=document.querySelector('#pager .pg-andata .prossimo, #pager .pg-andata .anello');if(!p)return null;const r=p.getBoundingClientRect(),n=document.querySelector('nav').getBoundingClientRect();return r.top>0&&r.top<n.top-40})()")
        atteso(v is True, 'a 320×568 il primo dato della linea («tra quanto passa») è nella prima schermata')
        await E.evaluate("apri('casa')"); await E.wait_for_timeout(1200); pr = await E.evaluate(CHK)
        atteso(not pr and await E.locator('#fmMezzi .mz-r').count() == 2 and await E.evaluate("document.querySelector('#fmMezzi').getBoundingClientRect().bottom") < 568, 'a 320 «I miei mezzi» sta tutto nella prima schermata di Oggi: ' + str(pr))
        # ---- Muoviti di Marco (12/12/2026), con lo stesso linguaggio: una riga di linguette, il dato subito, una riga di stato, una casella sola ----
        M, eM = await ctx3(b); await M._c.route(re.compile(r'https://(www\.gtt|gpa\.madbob).*'), gtt_e); await M.set_viewport_size({'width': 320, 'height': 568}); GIU[0] = False
        await M.goto('http://localhost:8766/muoviti/'); await M.wait_for_timeout(900); await M.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await M.evaluate("document.querySelector('#fmTab [data-t=muoviti]').click()"); await M.wait_for_timeout(700); await M.evaluate("document.querySelectorAll('.pgt button')[0].click()"); await M.wait_for_timeout(2200) # si apre sulla mappa: la linea è a un tocco
        tb = await M.evaluate(TABS); nomi = [x[0] for x in tb]
        atteso(nomi == ['10', '60+10', '3', 'Cerca', 'Percorso', 'Metro', 'Altro'] and len({x[1] for x in tb}) == 1 and all(x[2] >= 40 and x[4] - x[3] >= 40 for x in tb), 'Muoviti a 320: sette linguette su una riga sola (i mezzi col solo numero, Cerca, Percorso, Metro, ⋯), alte e larghe almeno 40: ' + str(tb))
        ST = "(i)=>{const b=document.querySelector('#rtSt'+i+' [data-aggora]'),r=b.getBoundingClientRect();return [b.className,b.innerText.trim(),Math.round(r.height),Math.round(r.top)]}"
        s1 = await M.evaluate(ST, ''); v = await M.evaluate("(()=>{const p=document.querySelector('#due10 .p10 .tra'),r=p.getBoundingClientRect(),n=document.querySelector('#fmTab').getBoundingClientRect();return [r.top>0&&r.bottom<n.top,p.innerText.replace(/\\s+/g,' ').trim()]})()")
        atteso(v[0] and (hm(4) in v[1] or hm(3) in v[1]) and '4 min' in v[1], 'Muoviti a 320×568: il primo orario del tram 10 (chiesto da solo all\'apertura) è nella prima schermata: ' + str(v))
        atteso(s1[0] == 'ok' and 'reali, aggiornati alle' in s1[1] and s1[2] >= 40 and s1[3] < 200, 'Muoviti: in cima alla pagina la riga di stato, verde con l\'ora: ' + str(s1))
        atteso(await M.locator('#pager .dis').count() == 0 and await M.locator('#pager [data-aggora]').count() == 3 and '🔄' not in await M.evaluate("document.getElementById('pager').innerText") and await M.locator('.pgt button').count() == await M.locator('#pager .pg').count(),
               'Muoviti: niente disegni in cima alle pagine e niente tasti «🔄 Aggiorna»: una riga di stato per ognuna delle tre pagine dei mezzi; tante pagine quante linguette')
        await M._c.set_offline(True); GIU[0] = True; await M.evaluate("document.querySelector('#rtSt [data-aggora]').click()"); await M.wait_for_timeout(1500); s1 = await M.evaluate(ST, ''); s2 = await M.evaluate(ST, '2')
        atteso(s1[0] == 'ko' and 'rete' in s1[1] and 'riprovare' in s1[1] and s1[2] >= 40 and s2[0] == 'ko', 'Muoviti, senza rete: la riga di stato è rossa («manca la rete»), si tocca per riprovare, e lo dice anche la pagina del 60: ' + str(s1) + str(s2))
        await M._c.set_offline(False); GIU[0] = False; await M.evaluate("document.querySelector('#rtSt [data-aggora]').click()"); await M.wait_for_timeout(1800); s1 = await M.evaluate(ST, ''); s2 = await M.evaluate(ST, '2'); s3 = await M.evaluate(ST, '3')
        atteso(s1[0] == 'ok' and 'reali' in s1[1] and s2[0] == 'ok' and s3[0] == 'ok', 'Muoviti, tornata la rete: un tocco e torna verde, in tutte le pagine dei mezzi (un solo aggiornamento): ' + str(s1) + str(s2) + str(s3))
        # il piano e il popup di partenza parlano dello stesso tram
        await M.evaluate("popup('A')"); await M.wait_for_timeout(500); pp = await M.evaluate("[document.getElementById('popS').innerText,[...document.querySelectorAll('#popL a.mio b')].map(x=>x.innerText)]"); await M.evaluate("document.getElementById('pop').hidden=true")
        atteso(len(pp[1]) == 1 and 'tram 10 delle ' + pp[1][0] in pp[0], 'popup di partenza: il tram evidenziato è quello indicato dal piano: ' + str(pp))
        # Cerca: una casella sola, per fermata e per linea
        await M.evaluate("document.querySelector('.pgt [data-g=v]').click()"); await M.wait_for_timeout(2500)
        BM = "document.getElementById('vic-fermate')"; CM = "[...document.querySelectorAll('#vic-fermate .vc-card .vc-t b')].map(x=>x.innerText)"
        atteso(await M.locator('#pager #vcQ').count() == 1 and await M.locator('#vcLq').count() == 0 and await M.evaluate("(()=>{const r=document.getElementById('vcQ').getBoundingClientRect();return r.top>0&&r.bottom<300&&r.height>=40})()") and 'Aggiorna orario' not in await M.evaluate(BM + ".innerText"), 'Muoviti · Cerca: una sola casella, subito in vista, e nessun «Aggiorna orario»')
        await M.fill('#vcQ', 'castello'); await M.wait_for_timeout(700); c = await M.evaluate(CM)
        atteso(len(c) >= 2 and c[0].endswith('- CASTELLO'), 'Muoviti · Cerca: una fermata per nome («castello»): ' + str(c[:3]))
        await M.fill('#vcQ', '10'); await M.wait_for_timeout(700); g = await M.evaluate("[...document.querySelectorAll('#vic-fermate .vc-ltro [data-linea]')].map(x=>[x.innerText.trim().split(' ').pop(),Math.round(x.getBoundingClientRect().height)])")
        atteso(len(g) >= 1 and g[0][0] == '10' and all(x[1] >= 40 for x in g), 'Muoviti · Cerca: una linea per numero, come gettone sopra le fermate: ' + str(g))
        await M.evaluate("document.querySelector('#vic-fermate .vc-ltro [data-linea]').click()"); await M.wait_for_timeout(1500); t = await M.evaluate(BM + ".innerText")
        atteso('STATUTO' in t.upper() and await M.evaluate("localStorage.getItem('mv-pagina')") == '3', 'Muoviti · Cerca: il gettone apre il percorso della linea 10, restando in Cerca')
        await M.fill('#vcQ', '') if await M.locator('#vcQ').count() else None
        for i in range(7):
            await M.evaluate(f"document.querySelector('.pgt button[data-p=\"{i}\"]').click()"); await M.wait_for_timeout(900); tb = await M.evaluate(TABS); pr = await M.evaluate(CHK)
            atteso(len({x[1] for x in tb}) == 1 and not pr and await M.evaluate("document.documentElement.scrollWidth") <= 321, f'Muoviti a 320, pagina {i + 1}: linguette su una riga, niente esce di lato: {pr}')
        s = await M.evaluate("(()=>{const a=[...document.querySelectorAll('#plist a')].map(x=>x.getBoundingClientRect()),h=document.querySelector('#pgA .h2a:nth-of-type(3)')||[...document.querySelectorAll('#pgA h2')].find(x=>/paline/.test(x.innerText)),t=h.getBoundingClientRect();return [a.length,a.every(r=>r.left>=10&&r.height>=44),a[0].top>=t.bottom]})()")
        atteso(s[0] == 5 and s[1] and s[2], '⋯ · «Le mie paline»: le righe stanno sotto il titolo (non sopra) e staccate dal bordo: ' + str(s))
        # il menu ☰: «Turni» una volta sola, e riaperto riparte dall'alto
        await M.set_viewport_size({'width': 393, 'height': 568}); await M.evaluate("document.getElementById('mvMenuBtn').click()"); await M.wait_for_timeout(400)
        tu = await M.evaluate("[...document.querySelectorAll('#fmMenuV button')].filter(b=>/Turni/.test(b.innerText)).map(b=>b.dataset.t+'/'+b.dataset.k)")
        atteso(tu == ['regia/turni'], 'menu ☰ di Marco: «Turni» c\'è una volta sola, ed è quello del quinto tasto in basso: ' + str(tu))
        await M.evaluate("document.querySelector('#fmMenu .pann').scrollTop=400"); y1 = await M.evaluate("document.querySelector('#fmMenu .pann').scrollTop"); await M.evaluate("document.querySelector('#fmMenu .velo').click()"); await M.wait_for_timeout(200)
        await M.evaluate("document.getElementById('mvMenuBtn').click()"); await M.wait_for_timeout(400); atteso(y1 > 0 and await M.evaluate("document.querySelector('#fmMenu .pann').scrollTop") == 0, 'menu ☰: riaperto, riparte dall\'alto')
        await M.evaluate("document.querySelector('#fmMenu .velo').click()")
        eE = eE + eM
        print('errori', eR + eE)
        atteso(not (eR + eE), 'nessun errore di pagina')
        await b.close()
asyncio.run(main())
if FALLITI: raise SystemExit(1)
