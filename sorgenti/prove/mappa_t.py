import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio, re, sys, json, pathlib
"""La mappa di «📍 Vicine» (18/12/2026): tutte le vie con i nomi, a riquadri di 2 km presi dal nostro sito (muoviti/mappa/). Si scarica solo il pezzo
che si guarda; spostandosi arrivano i riquadri nuovi; un riquadro già scaricato non si richiede più, nemmeno dopo aver ricaricato la pagina;
da lontano basta un file solo (citta.json). Un tocco su una fermata la sceglie. Se i dati non arrivano resta la mappa tonda di prima."""
RAD=pathlib.Path(__file__).resolve().parents[2]
VIA="document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove())"
ST="document.querySelector('.fm-mappa')._mappa.stato()"
def dati():
    M=RAD/'muoviti'/'mappa'; I=json.load(open(M/'indice.json',encoding='utf-8'))
    atteso(I['km']==2 and len(I['celle'])>300 and 'OpenStreetMap' in I['fonte'] and all((M/(c+'.json')).exists() for c in I['celle']) and (M/'citta.json').exists(), f"l'indice elenca i riquadri e ci sono tutti: {len(I['celle'])}")
    import gzip
    pesi=sorted(len(gzip.compress((M/(c+'.json')).read_bytes())) for c in I['celle']); tot=sum(pesi)+len(gzip.compress((M/'citta.json').read_bytes()))
    atteso(pesi[-1]<32000 and tot<2200000, f'nessun riquadro pesa più di 32 kB compresso e tutta la mappa (prima cintura e fascia fino a Caluso) sta sotto 2,2 MB: il più grande {pesi[-1]}, tutto {tot}')
    c=json.load(open(M/'0_0.json',encoding='utf-8')); atteso('Via Roma' in c['n'] and 'Via Po' in c['n'] and len(c['e'])>50 and 'residential' in c['c'] and 'sent' in c['c'] and 'serv' in c['c'], 'il riquadro del centro ha le vie piccole, i vialetti, le strade di servizio, i nomi (via Roma, via Po) e le scritte')
    P=[p for k in I['celle'] for p in json.load(open(M/(k+'.json'),encoding='utf-8')).get('p',[])]; T={p[1] for p in P if p[0]=='T'}; C={p[1] for p in P if p[0]=='C'}
    atteso({'Porta Nuova','Porta Susa','Settimo Torinese','Chivasso','Montanaro','Rodallo','Caluso'}<=T and {'Torino','Rivoli','Collegno','Moncalieri','Venaria Reale','Settimo Torinese','Chivasso','Caluso'}<=C and any(p[0]=='H' and 'Molinette' in p[1] for p in P) and sum(1 for p in P if p[0]=='M')>=20 and sum(1 for p in P if p[0]=='Q')>=60, f'i luoghi: le stazioni fino a Caluso, i comuni della cintura, la metro, gli ospedali, i quartieri: {len(P)}')
    cc=json.load(open(M/'citta.json',encoding='utf-8')); atteso(any(p[1]=='Caluso' for p in cc.get('p',[])) and any(p[1]=='Torino' for p in cc['p']), 'la vista da lontano porta i nomi dei comuni')
async def apri_mappa(p, family):
    if family: await p.evaluate("apri('trasporti')"); await p.wait_for_timeout(1500); await p.evaluate(VIA)
    else: await p.evaluate("[...document.querySelectorAll('nav button')].find(x=>/Muoviti/.test(x.textContent)).click()"); await p.wait_for_timeout(600)
    await p.evaluate("[...document.querySelectorAll('.pgt button')].find(x=>/Cerca/.test(x.textContent)&&x.offsetHeight).click()"); await p.wait_for_timeout(2200)
    await p.evaluate("[...document.querySelectorAll('.fm-mappa,.vc-mappa')].some(x=>x.getBoundingClientRect().height)||[...document.querySelectorAll('[data-a=mappa]')].find(x=>x.offsetHeight).click()") # dal 22/12/2026 è già aperta
    await p.wait_for_function("()=>{const m=document.querySelector('.fm-mappa');if(!m||!m._mappa)return false;const s=m._mappa.stato();return s.pronta&&s.servono.length&&s.servono.every(k=>s.riquadri.includes(k))}", timeout=15000); await p.wait_for_timeout(400)
async def colori(p):
    return await p.evaluate("(()=>{const c=document.querySelector('.fm-mappa canvas'),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data,s=new Set();for(let i=0;i<d.length;i+=4*37)s.add(d[i]>>4<<8|d[i+1]>>4<<4|d[i+2]>>4);return s.size})()")
async def main():
    global ctx
    ctx=ctx3; dati()
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx(b); RICH=[]
        R.on('request', lambda r: RICH.append(re.sub(r'^.*/mappa/','',r.url)) if '/muoviti/mappa/' in r.url else None)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(900); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"); await R.evaluate(VIA)
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        await R.evaluate("(async()=>{await caches.delete('fm-mappa')})()")
        # ---- 1. Muoviti: la mappa si apre, disegnata, con il solo pezzo che serve ----
        await apri_mappa(R, False); s=await R.evaluate(ST)
        riq=[x for x in RICH if re.match(r'-?\d+_-?\d+\.json',x)]
        atteso(RICH[0]=='indice.json' and 1<=len(riq)<=4 and not any('citta' in x for x in RICH), f'si chiedono l\'indice e solo i riquadri che si vedono (da 1 a 4 su 238), non la città intera: {RICH}')
        atteso(await colori(R)>=6 and s['ultimo']['scritte']>=3 and not s['ultimo']['lontano'], f"la mappa è disegnata (strade, parchi, fermate) e porta i nomi delle vie: {s['ultimo']}")
        atteso(s['ultimo']['altre']>=3 and s['ultimo']['luoghi']>=1 and len(s['altre'])>=1 and not ({g['id'] for g in s['altre']}&{g['id'] for g in s['segni']}), f"si vedono anche le altre fermate GTT della zona (pallini piccoli) e i luoghi: {s['ultimo']}")
        atteso(len(s['segni'])>=2 and all(0<=g['x']<=s['w'] and 0<=g['y']<=s['h'] for g in s['segni'][:2]) and 300<s['x']<600 and 0<s['y']<300, f"la mappa è centrata su di me e le fermate più vicine si vedono: {s['segni'][:2]}")
        atteso('OpenStreetMap' in await R.inner_text('.fm-mappa') and not await R.query_selector('#vic-fermate svg.vc-mappa'), 'c\'è scritto da dove vengono i dati; la mappa tonda di prima non c\'è più')
        # ---- 2. un tocco su una fermata la sceglie (e la mappa resta la stessa, dov'era) ----
        g=s['segni'][1]; r=await R.evaluate("(()=>{const r=document.querySelector('.fm-mappa canvas').getBoundingClientRect();return [r.left,r.top]})()")
        await R.evaluate("document.querySelector('.fm-mappa')._prova=1"); await R.mouse.click(r[0]+g['x'], r[1]+g['y']); await R.wait_for_timeout(500)
        atteso(await R.evaluate(f"!!document.querySelector('#vic-fermate .vc-card.sel[data-cod=\"{g['id']}\"]')") and await R.evaluate("document.querySelector('.fm-mappa')._prova===1"), f"un tocco sulla fermata {g['id']} la sceglie nell'elenco; la mappa non viene rifatta")
        # una fermata che non è nell'elenco: toccata sulla mappa, la sua carta compare in cima con gli orari
        await R.evaluate("document.querySelector('.fm-mappa').scrollIntoView({block:'center',behavior:'instant'})"); await R.wait_for_timeout(900)
        s=await R.evaluate(ST); ids=set(await R.evaluate("[...document.querySelectorAll('#vic-fermate .vc-card')].map(c=>c.dataset.cod)")); L=[g for g in s['altre'] if g['id'] not in ids and all(abs(g['x']-h['x'])+abs(g['y']-h['y'])>50 for h in s['segni'])]
        if L:
            g=L[0]; r=await R.evaluate("(()=>{const r=document.querySelector('.fm-mappa canvas').getBoundingClientRect();return [r.left,r.top]})()"); await R.mouse.click(r[0]+g['x'], r[1]+g['y']); await R.wait_for_timeout(700)
            atteso(await R.evaluate(f"document.querySelector('#vic-fermate .vc-card').dataset.cod==='{g['id']}' && document.querySelector('#vic-fermate .vc-card').classList.contains('sel')") and await R.evaluate("document.querySelector('.fm-mappa')._prova===1"), f"una fermata fuori elenco ({g['id']}) toccata sulla mappa compare in cima all'elenco")
        else: atteso(False, 'nessuna fermata fuori elenco da toccare: '+str(s['altre'][:5]))
        # ---- 3. trascinare: arrivano i riquadri nuovi, quelli già presi non si richiedono ----
        await R.evaluate("document.querySelector('.fm-mappa').scrollIntoView({block:'center'})"); await R.wait_for_timeout(200)
        r=await R.evaluate("(()=>{const r=document.querySelector('.fm-mappa canvas').getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})()"); prima=len(RICH); s0=await R.evaluate(ST); y0=await R.evaluate('scrollY')
        for k in range(8):
            await R.mouse.move(r[0]+120,r[1]); await R.mouse.down(); await R.mouse.move(r[0]-120,r[1],steps=6); await R.mouse.up()
        await R.wait_for_timeout(1500); s=await R.evaluate(ST); nuovi=RICH[prima:]
        atteso(s['x']-s0['x']>1500 and len(nuovi)>=1 and len(set(RICH))==len(RICH) and all(k in s['riquadri'] for k in s['servono']), f"trascinando verso est la mappa si sposta ({round(s['x']-s0['x'])} m) e arrivano solo i riquadri nuovi: {nuovi}")
        atteso(await R.evaluate('scrollY')==y0 and 'Cerca' in await R.evaluate("[...document.querySelectorAll('.pgt button')].find(x=>x.classList.contains('on')||x.getAttribute('aria-selected')==='true')?.textContent||'Cerca'"), 'mentre si trascina la mappa la pagina sotto non si muove')
        # ---- 4. i tasti: − allontana (da lontano basta la città, un file solo), ◎ riporta su di me, + avvicina (i nomi restano) ----
        # dal 23/12/2026 la finestra della mappa è più alta: al primo passo indietro possono servire fino a 8 riquadri prima che basti la città
        # (a seconda di quanto in fretta arrivano i tocchi: 1 richiesta oppure 9). Il limite dice solo «pochi riquadri, non una griglia intera»
        prima=len(RICH)
        for k in range(9): await R.evaluate("document.querySelector('.fm-mappa [data-mz=\"-\"]').click()")
        await R.wait_for_timeout(1800); s=await R.evaluate(ST)
        atteso(s['ultimo']['lontano'] and s['citta'] and [x for x in RICH[prima:] if 'citta' in x] and len(RICH)-prima<=12 and await colori(R)>=4 and s['ultimo']['luoghi']>=5, f"da lontano si disegna la città intera da un file solo, con i nomi dei comuni: {RICH[prima:]} {s['ultimo']}")
        await R.evaluate("document.querySelector('.fm-mappa [data-mz=\"c\"]').click()"); await R.wait_for_timeout(1200); s=await R.evaluate(ST)
        atteso(abs(s['x']-s0['x'])<5 and abs(s['s']-s0['s'])<.001 and not s['ultimo']['lontano'], '◎ riporta la mappa su di me, com\'era all\'inizio')
        for k in range(3): await R.evaluate("document.querySelector('.fm-mappa [data-mz=\"+\"]').click()")
        await R.wait_for_timeout(700); s=await R.evaluate(ST)
        atteso(s['s']>s0['s']*3 and s['ultimo']['scritte']>=1, f"avvicinando molto i nomi delle vie restano, sul tratto che si vede: {s['ultimo']}")
        # ---- 5. dopo aver ricaricato la pagina i riquadri vengono dal telefono: alla rete si chiede solo l'indice ----
        RICH.clear(); await R.reload(); await R.wait_for_timeout(900); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"); await R.evaluate(VIA)
        await apri_mappa(R, False); s=await R.evaluate(ST)
        atteso(RICH==['indice.json'] and s['daMemoria']>=1 and s['scaricati']==0 and await colori(R)>=6, f"alla riapertura i riquadri già scaricati non si richiedono: rete {RICH}, dal telefono {s['daMemoria']}")
        # senza rete: la parte già scaricata si vede lo stesso
        await R._c.route(re.compile(r'.*/muoviti/mappa/.*'), lambda route: route.abort()); await R.reload(); await R.wait_for_timeout(900); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"); await R.evaluate(VIA)
        await apri_mappa(R, False); s=await R.evaluate(ST)
        atteso(s['pronta'] and await colori(R)>=6 and s['scaricati']==0, 'senza rete la parte di mappa già scaricata si vede lo stesso')
        atteso(not eR, 'Muoviti: nessun errore: '+str(eR))
        # ---- 6. se i dati della mappa non ci sono (telefono nuovo senza rete) resta la mappa tonda di prima ----
        N,eN=await ctx(b); await N._c.route(re.compile(r'.*/muoviti/mappa/.*'), lambda route: route.fulfill(status=404, body=''))
        await N.goto('http://localhost:8766/muoviti/'); await N.wait_for_timeout(900); await N.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"); await N.evaluate(VIA)
        await N.evaluate("[...document.querySelectorAll('nav button')].find(x=>/Muoviti/.test(x.textContent)).click()"); await N.wait_for_timeout(600)
        await N.evaluate("[...document.querySelectorAll('.pgt button')].find(x=>/Cerca/.test(x.textContent)&&x.offsetHeight).click()"); await N.wait_for_timeout(2200)
        await N.evaluate("[...document.querySelectorAll('.fm-mappa,.vc-mappa')].some(x=>x.getBoundingClientRect().height)||[...document.querySelectorAll('[data-a=mappa]')].find(x=>x.offsetHeight).click()"); await N.wait_for_timeout(2500)
        atteso(not await N.query_selector('.fm-mappa') and await N.evaluate("!!document.querySelector('#vic-fermate svg.vc-mappa')") and not eN, 'senza i dati della mappa nuova si vede la mappa tonda di prima, senza errori: '+str(eN))
        await N._c.close()
        # ---- 7. app personale: la stessa mappa, dagli stessi file (../../muoviti/mappa/) ----
        await R._c.unroute(re.compile(r'.*/muoviti/mappa/.*'))
        E,eE=await entra(b,R,'b',linee=['4']); RE=[]; E.on('request', lambda r: RE.append(re.sub(r'^https?://[^/]+','',r.url)) if '/mappa/' in r.url else None)
        await apri_mappa(E, True); s=await E.evaluate(ST)
        atteso(RE and all(x.startswith('/muoviti/mappa/') for x in RE) and await colori(E)>=6 and s['ultimo']['scritte']>=3 and len(s['segni'])>=2, f"nell'app personale la mappa si apre con gli stessi file: {RE[:3]}, {s['ultimo']}")
        g=s['segni'][0]; r=await E.evaluate("(()=>{const r=document.querySelector('.fm-mappa canvas').getBoundingClientRect();return [r.left,r.top]})()")
        await E.touchscreen.tap(r[0]+g['x'], r[1]+g['y']); await E.wait_for_timeout(500)
        atteso(await E.evaluate(f"!!document.querySelector('.vc-card.sel[data-cod=\"{g['id']}\"]')"), f"anche qui un tocco sulla fermata {g['id']} la sceglie")
        atteso(not eE, 'app personale: nessun errore: '+str(eE))
        await b.close()
asyncio.run(main())
