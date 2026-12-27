import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio, re, sys, json, pathlib
"""Trasporti si apre sulla mappa della zona e cerca subito la posizione (22/12/2026), in Family e nell'app di Marco; in Regia «Prova posizioni mezzi».
Il telefono qui è finto: la posizione la dà la prova (riuscita, negata, spostata) e ogni richiesta viene contata. Il permesso del browser resta
«da chiedere», così Oggi non la rileva per conto suo: ogni richiesta contata è quella nuova (apertura, ritorno nell'app) o un tasto.
Si controlla: all'avvio da Oggi non si chiede; entrando da fuori si riparte sempre dalla mappa con le fermate vicine (anche con una ricerca, un
percorso o «Preferiti» lasciati aperti); i riquadri di Oggi aprono ancora il loro mezzo; negata, non si richiede più da sola nemmeno riaprendo l'app;
la posizione esatta non si salva, la zona arrotondata sì e «Dimentica» la toglie. Il server dei mezzi è finto (MQTT vero, messaggi inventati)."""
RAD=pathlib.Path(__file__).resolve().parents[2]
VIA="document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove());document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"
MAPPA="(()=>{const m=[...document.querySelectorAll('.fm-mappa')].find(x=>x.offsetHeight);return m&&m._mappa?m._mappa.stato():null})()"
PRONTA="()=>{const m=[...document.querySelectorAll('.fm-mappa')].find(x=>x.offsetHeight);return !!(m&&m._mappa&&m._mappa.stato().pronta)}"
VICINE="()=>{const m=[...document.querySelectorAll('.fm-mappa')].find(x=>x.offsetHeight);return !!(m&&m._mappa&&m._mappa.stato().pronta&&m._mappa.stato().segni.length>=2)}"
FOGLIO="(()=>{const c=[...document.querySelectorAll('.vc-campo')].find(x=>x.offsetHeight);return c?c.dataset.foglio:''})()" # il foglio delle fermate: chiuso, mezzo, intero (dal 27/12/2026 la mappa riempie la pagina e le fermate stanno lì sotto)
SI_VEDE="(()=>{const m=[...document.querySelectorAll('.fm-mappa')].find(x=>x.offsetHeight),r=m&&m.getBoundingClientRect();return !!r&&m.contains(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2))})()" # il centro della mappa è scoperto
LIBERO="([x,y])=>{const e=document.elementFromPoint(x,y);return !!e&&!!e.closest('.fm-mappa')&&!e.closest('button')}" # lì si tocca la mappa, non i tasti o il foglio
TELA="(()=>{const m=[...document.querySelectorAll('.fm-mappa')].find(x=>x.offsetHeight);m.scrollIntoView({block:'center',behavior:'instant'});const c=m.querySelector('canvas').getBoundingClientRect();return [c.left,c.top,c.width,c.height]})()"
SPIA="(()=>{Object.getPrototypeOf(navigator.geolocation).getCurrentPosition=function(ok,no){window.provaGeoChiesta();window.provaGeo().then(x=>{const g=JSON.parse(x);setTimeout(()=>g.m==='no'?(no&&no({code:1,message:'negata'})):g.m==='tempo'?(no&&no({code:3,message:'tempo scaduto'})):ok({coords:{latitude:g.ll[0],longitude:g.ll[1],accuracy:10},timestamp:Date.now()}),60)})}})()"
PIU3="(()=>{window.__D0=window.__D0||Date.now.bind(Date);window.__salto=(window.__salto||0)+3*60000;Date.now=()=>window.__D0()+window.__salto})()" # per l'app sono passati tre minuti
TAB="document.querySelector('#fmTab [data-t=%s]').click()"
NASCOSTA="Object.defineProperty(document,'hidden',{get:()=>true,configurable:true});document.dispatchEvent(new Event('visibilitychange'))" # l'app va in secondo piano…
TORNATA="delete document.hidden;document.dispatchEvent(new Event('visibilitychange'))" # …e torna davanti
PAG="localStorage.getItem('mv-pagina')"
async def si_vede(p): # il foglio si chiude con un movimento breve (0,28 s): si aspetta che la mappa sia scoperta
    try: await p.wait_for_function('()=>'+SI_VEDE,timeout=1500); return True
    except Exception: return False
async def telefono(p,T):
    """T={'m':'ok'|'no'|'tempo','ll':[lat,lon],'n':0}: che cosa risponde il telefono quando gli si chiede la posizione, e quante volte gli è stata chiesta"""
    def chiesta(): T['n']+=1
    await p.expose_function('provaGeoChiesta',chiesta); await p.expose_function('provaGeo',lambda: json.dumps({'m':T['m'],'ll':T['ll']})); await p.add_init_script(SPIA)
def pac(t,c):
    l=[];n=len(c)
    while True:
        x=n%128;n//=128
        l.append(x|128 if n else x)
        if not n: break
    return bytes([t,*l])+c
def msg(tema,j,flag=0):
    a=tema.encode(); return pac(0x30|flag,len(a).to_bytes(2,'big')+a+(b'' if j is None else json.dumps(j).encode()))
async def broker(p,M):
    """un server MQTT finto fatto come quello vero (controllato sul codice di BusTO): all'iscrizione manda le ultime posizioni «in memoria» (bit 0),
    poi quelle nuove; un messaggio vuoto dice che il mezzo è uscito; le linee non hanno lettere in coda"""
    visti=[]
    def su(ws):
        def m(d):
            d=d if isinstance(d,bytes) else d.encode('latin1')
            if d[0]==0x10: visti.append('CONNECT'); ws.send(pac(0x20,bytes([0,5 if M['modo']=='rifiuta' else 0])))
            elif d[0]==0x82:
                k=4; temi=[]
                while k<len(d): n=int.from_bytes(d[k:k+2],'big'); temi.append(d[k+2:k+2+n].decode()); k+=2+n+1
                visti.extend(temi); no=M['modo']=='alcune' and temi==['#']
                ws.send(pac(0x90,d[2:4]+bytes([0x80 if no else 0]*len(temi))))
                if M['modo']=='vuoto' or no: return
                b=b''.join(msg(t,[la,7.68,90,20,1,0,5],1) for t,la in [('/10/800',45.07),('/10/801',45.071),('/4/2801',45.06),('/15/900',45.05),('/99/1',0)])
                if M['modo']!='memoria': b+=msg('/10/800',[45.08,7.69,0,0,1,0,5])+msg('/2/700',[45.05,7.66,None,None,28513318,1,159])+msg('/15/900',None)+pac(0x32,(5).to_bytes(2,'big')+b'/3/55'+(7).to_bytes(2,'big')+b'[45.06,7.67,null,null,9,0,3]') # l'ultimo con ricevuta (QoS 1)
                ws.send(b[:41]); ws.send(b[41:]) # un messaggio spezzato a metà
        ws.on_message(m)
    await p.route_web_socket(re.compile('mapi.5t'),su); return visti
async def feed(route,G):
    """il feed ufficiale GTT: giù, raggiungibile ma non leggibile da una pagina web (senza permesso CORS), oppure leggibile"""
    if G['modo']=='giu': return await route.abort()
    await route.fulfill(status=200,content_type='application/octet-stream',body=b'x'*5000,headers={'access-control-allow-origin':'*' if G['modo']=='cors' else 'https://un-altro-sito.invalid'}) # senza un'intestazione Playwright metterebbe da solo il permesso
def statico():
    """le pagine costruite: i due indirizzi dei mezzi sono permessi nell'app di Marco (dove c'è Regia); le app personali hanno solo quello di
    Muoversi a Torino, per i mezzi sulla mappa (mezzi_mappa_t), e non il feed GTT che serve alla prova in Regia.
    (il server finto prende il posto di WebSocket nella pagina, quindi il permesso della pagina va guardato qui)"""
    csp=lambda h: re.search(r'<meta http-equiv="Content-Security-Policy" content="([^"]+)"',h).group(1)
    mv=(RAD/'muoviti'/'index.html').read_text(encoding='utf-8'); fa=(RAD/'family'/'a'/'index.html').read_text(encoding='utf-8')
    atteso('wss://mapi.5t.torino.it' in csp(mv) and 'https://percorsieorari.gtt.to.it' in csp(mv) and "'./mezzi.js'" in (RAD/'muoviti'/'sw.js').read_text(encoding='utf-8') and (RAD/'muoviti'/'mezzi.js').exists(), 'app di Marco: la pagina può collegarsi ai due servizi dei mezzi e mezzi.js è tra i file tenuti sul telefono')
    atteso('wss://mapi.5t.torino.it' in csp(fa) and 'percorsieorari' not in csp(fa) and 'ui.collegamenti' not in (RAD/'family'/'a'/'app.js').read_text(encoding='utf-8') and 'ui.collegamenti' in mv,
        "app personali: permesso solo l'indirizzo di Muoversi a Torino (mezzi sulla mappa), non il feed GTT; la pagina Collegamenti con la prova c'è solo nell'app di Marco")
async def main():
    global ctx
    async def senza_permesso(b): return await ctx3(b, geo=False)
    ctx=senza_permesso; statico()
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx(b); T={'m':'ok','ll':[45.0711,7.6857],'n':0}; await telefono(R,T)
        M={'modo':'ok'}; G={'modo':'giu'}; v=await broker(R,M); await R.route('https://percorsieorari.gtt.to.it/**',lambda x:feed(x,G))
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(900); await R.evaluate(VIA)
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        atteso(await R.evaluate("navigator.permissions.query({name:'geolocation'}).then(r=>r.state)")!='granted', 'il permesso del browser non è già dato: Oggi non rileva la posizione per conto suo')
        # ---- 1. avvio: si parte da Oggi; anche se l'ultima pagina di Muoviti era «Cerca» la posizione non si chiede ----
        await R.evaluate("localStorage.setItem('mv-pagina','0')"); await R.reload(); await R.wait_for_timeout(2500); await R.evaluate(VIA)
        atteso(T['n']==0, f"avvio con «Cerca» ricordata: da Oggi la posizione non si chiede (richieste: {T['n']})")
        # ---- 2. «Muoviti» dalla barra: la mappa, la posizione chiesta da sola (una volta), le fermate vicine ----
        await R.evaluate(TAB%'muoviti'); await R.wait_for_function(VICINE,timeout=15000); await R.evaluate(VIA); s=await R.evaluate(MAPPA)
        atteso('Cerca' in await R.evaluate("document.querySelector('.pgt [aria-selected=true]').textContent") and T['n']==1 and s['io'] and re.search(r'\d+ fermate vicine',await R.inner_text('#vic-fermate .vc-striscia')), f"app di Marco: «Muoviti» si apre sulla mappa, la posizione si chiede da sola una volta sola e compaiono le fermate vicine (richieste {T['n']}, fermate {len(s['segni'])})")
        atteso(await R.evaluate("Object.keys(localStorage).filter(k=>/45\\.071|7\\.685/.test(localStorage[k])).length")==0 and await R.evaluate("localStorage.getItem('fm-r-vicino-zona')")=='[45.07,7.69]', 'non si salva la posizione esatta, solo la zona arrotondata')
        await R.screenshot(path=TMP+'/mp-marco.png')
        # ---- 3. chi è già dentro resta dov'è (qui: la metro); tornando da Oggi si riapre sulla mappa senza richiedere (posizione fresca) ----
        await R.evaluate("document.querySelector('.pgt [data-g=m]').click()"); await R.wait_for_timeout(700); await R.evaluate(TAB%'muoviti'); await R.wait_for_timeout(300)
        atteso(await R.evaluate(PAG)=='2', 'chi è già in Muoviti resta sulla pagina scelta')
        await R.evaluate(TAB%'oggi'); await R.wait_for_timeout(400); await R.evaluate(TAB%'muoviti'); await R.wait_for_function(VICINE)
        atteso(await R.evaluate(PAG)=='0' and T['n']==1, f"tornando da Oggi si riapre sulla mappa; la posizione di un attimo fa non si richiede ({T['n']})")
        # ---- 4. dal menu ☰ la mappa (partendo dalla metro ricordata); da Oggi una fermata vicina apre ancora la sua carta (si guarda al punto 9) ----
        await R.evaluate("document.querySelector('.pgt [data-g=m]').click()"); await R.wait_for_timeout(500)
        await R.evaluate(TAB%'oggi'); await R.wait_for_timeout(400); await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-t=muoviti]'); await R.wait_for_function(VICINE)
        atteso(await R.evaluate(PAG)=='0', 'dal menu ☰ «Muoviti» si apre sulla mappa')
        # ---- 5. scrivere nella casella (nella testata) e cancellare: i risultati coprono la mappa, poi torna, la stessa (e la casella resta la stessa) ----
        Q='header #vcQ'; await R.evaluate("document.querySelector('#vic-fermate .fm-mappa')._prova=1")
        await R.click(Q); await R.keyboard.type('castello'); await R.wait_for_timeout(500)
        atteso(await R.evaluate(FOGLIO)=='intero' and not await R.evaluate(SI_VEDE) and await R.locator('#vic-fermate .vc-card').count()>=1, 'scrivendo nella casella i risultati riempiono la pagina, sopra la mappa')
        for _ in range(8): await R.keyboard.press('Backspace')
        await R.wait_for_timeout(500)
        atteso(await R.evaluate(FOGLIO)=='chiuso' and await R.evaluate(SI_VEDE) and await R.evaluate("document.querySelector('#vic-fermate .fm-mappa')._prova===1") and await R.evaluate("document.activeElement.id")=='vcQ', 'cancellato il testo la mappa torna (la stessa), senza perdere la casella')
        # ---- 6. una ricerca, il percorso di una linea o «Preferiti» lasciati aperti: rientrando da Oggi si riparte dalla mappa con le fermate vicine ----
        await R.fill(Q,'castello'); await R.wait_for_timeout(400); await R.evaluate(TAB%'oggi'); await R.wait_for_timeout(300); await R.evaluate(TAB%'muoviti'); await R.wait_for_function(VICINE)
        atteso(await R.input_value(Q)=='' and await R.evaluate(FOGLIO)=='chiuso' and await si_vede(R), 'una ricerca lasciata aperta: rientrando c\'è la mappa')
        await R.fill(Q,'10'); await R.wait_for_timeout(500); await R.evaluate("document.querySelector('#vic-fermate [data-linea]').click()"); await R.wait_for_timeout(500); dentro=not await R.evaluate(PRONTA)
        await R.evaluate(TAB%'oggi'); await R.wait_for_timeout(300); await R.evaluate(TAB%'muoviti'); await R.wait_for_function(VICINE)
        atteso(dentro and await R.input_value(Q)=='' and await si_vede(R), 'il percorso di una linea lasciato aperto: rientrando c\'è la mappa')
        await R.evaluate("document.querySelector('#vic-fermate [data-modo=preferiti]').click()"); await R.wait_for_timeout(300); await R.evaluate(TAB%'oggi'); await R.wait_for_timeout(300); await R.evaluate(TAB%'muoviti'); await R.wait_for_function(VICINE)
        atteso(await R.evaluate("document.querySelector('#vic-fermate [data-modo=vicine]').classList.contains('on')") and await R.evaluate(FOGLIO)=='chiuso' and T['n']==1, f"«Preferiti» lasciato aperto: rientrando si riparte da «Vicine» ({T['n']})")
        # ---- 7. la mappa e la posizione che cambia ----
        # tornando nell'app dopo più di due minuti la posizione si controlla di nuovo; la mappa che sto trascinando non viene strappata via; il tasto la riporta su di sé
        c=await R.evaluate(TELA); s0=await R.evaluate(MAPPA); x,y=c[0]+c[2]/2,c[1]+c[3]/2
        await R.mouse.move(x,y); await R.mouse.down(); await R.mouse.move(x-90,y-40,steps=6); await R.mouse.up(); await R.wait_for_timeout(200); s1=await R.evaluate(MAPPA)
        T['ll']=[45.0751,7.6857]; await R.evaluate(PIU3); await R.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); await R.wait_for_timeout(900); s2=await R.evaluate(MAPPA)
        atteso(abs(s1['x']-s0['x'])>20 and T['n']==2 and abs(s2['x']-s1['x'])<1 and abs(s2['y']-s1['y'])<1, f"ritorno nell'app dopo tre minuti: posizione chiesta di nuovo ({T['n']}); la mappa che stavo trascinando resta dov'è")
        await R.evaluate("document.querySelector('#vic-fermate .vc-dove').click()"); await R.wait_for_timeout(900); s3=await R.evaluate(MAPPA)
        atteso(T['n']==3 and (abs(s3['x']-s1['x'])>20 or abs(s3['y']-s1['y'])>20), 'il tasto «rileva di nuovo» riporta la mappa sulla posizione')
        # la schermata di sblocco davanti all'app: si aspetta che sia tolta
        await R.evaluate(PIU3); await R.evaluate("document.documentElement.classList.add('locked');document.dispatchEvent(new Event('visibilitychange'))"); await R.wait_for_timeout(500); fermo=T['n']
        await R.evaluate("document.documentElement.classList.remove('locked')"); await R.wait_for_timeout(700)
        atteso(fermo==3 and T['n']==4, f"con lo sblocco davanti la posizione non si chiede ({fermo}); tolto lo sblocco sì ({T['n']})")
        # mappa trascinata, poi si esce e si rientra da un'altra parte della città: la mappa riparte dalla posizione nuova, con le fermate vicine in vista
        c=await R.evaluate(TELA); x,y=c[0]+c[2]/2,c[1]+c[3]/2; await R.mouse.move(x,y); await R.mouse.down(); await R.mouse.move(x+100,y+60,steps=6); await R.mouse.up(); await R.wait_for_timeout(200)
        await R.evaluate(TAB%'oggi'); await R.wait_for_timeout(300); T['ll']=[45.0611,7.6790]; n=T['n']; await R.evaluate(PIU3); await R.evaluate(TAB%'muoviti'); await R.wait_for_function(VICINE); await R.wait_for_timeout(900); s=await R.evaluate(MAPPA)
        vista=[g for g in s['segni'] if 0<=g['x']<=s['w'] and 0<=g['y']<=s['h']]
        atteso(T['n']==n+1 and len(vista)>=max(2,len(s['segni'])//2), f"mappa trascinata, uscita e rientro un chilometro più in là: la mappa riparte dalla posizione nuova ({len(vista)} fermate vicine su {len(s['segni'])} in vista)")
        # l'app di Marco lasciata su «Cerca» e ripresa dopo più di cinque minuti torna a Oggi: lì la posizione non si chiede
        n=T['n']; await R.evaluate(NASCOSTA); await R.evaluate(PIU3); await R.evaluate(PIU3); await R.evaluate(TORNATA); await R.wait_for_timeout(700)
        atteso(not await R.evaluate("mvTabMuoviti()") and T['n']==n, f"lasciata su «Cerca» e ripresa dopo sei minuti: l'app di Marco torna a Oggi e la posizione non si chiede ({T['n']-n})")
        # la rotella dell'ora aperta mentre arriva la posizione: non viene chiusa; chiusa la rotella, la pagina si aggiorna
        await R.evaluate(TAB%'muoviti'); await R.wait_for_function(VICINE); await R.wait_for_timeout(700)
        await R.evaluate("[...document.querySelectorAll('#vic-fermate [data-a=adesso]')].find(x=>x.offsetHeight).click()"); await R.wait_for_timeout(300)
        prima=await R.evaluate("(()=>{const i=document.querySelector('#vic-fermate #vcDalle');i.focus();i._prova=1;return document.querySelector('#vic-fermate .vc-card').dataset.cod})()")
        T['ll']=[45.0711,7.6857]; n=T['n']; await R.evaluate(NASCOSTA); await R.evaluate(PIU3); await R.evaluate(TORNATA); await R.wait_for_timeout(800) # tre minuti in secondo piano: si resta su «Cerca»
        durante=await R.evaluate("(()=>{const i=document.querySelector('#vic-fermate #vcDalle');return [!!i&&i._prova===1&&document.activeElement===i,document.querySelector('#vic-fermate .vc-card').dataset.cod]})()")
        await R.evaluate("document.querySelector('#vic-fermate #vcDalle').blur()"); await R.wait_for_timeout(500); dopo=await R.evaluate("document.querySelector('#vic-fermate .vc-card').dataset.cod")
        atteso(T['n']==n+1 and durante==[True,prima] and dopo!=prima, f"rotella dell'ora aperta mentre arriva la posizione: resta aperta e la pagina aspetta ({durante}); chiusa, la pagina si aggiorna ({prima} → {dopo})")
        await R.evaluate("[...document.querySelectorAll('#vic-fermate [data-a=oraadesso]')].find(x=>x.offsetHeight).click()"); await R.wait_for_timeout(300)
        # la posizione che non arriva in tempo non è un rifiuto: alla prossima occasione si riprova da soli
        T['m']='tempo'; n=T['n']; await R.evaluate(TAB%'oggi'); await R.wait_for_timeout(300); await R.evaluate(PIU3); await R.evaluate(TAB%'muoviti'); await R.wait_for_timeout(900); una=T['n']-n
        await R.evaluate(TAB%'oggi'); await R.wait_for_timeout(300); await R.evaluate(PIU3); await R.evaluate(TAB%'muoviti'); await R.wait_for_timeout(900)
        atteso(una==1 and T['n']==n+2 and await R.evaluate("localStorage.getItem('fm-r-vicino-no')") is None, f"posizione non arrivata in tempo: non vale come rifiuto, al rientro si riprova ({T['n']-n})"); T['m']='ok'
        # ---- 8. posizione negata: il messaggio e il tasto, la mappa sull'ultima zona con le sue fermate; non si richiede più da sola, nemmeno riaprendo l'app ----
        T['m']='no'; await R.reload(); await R.wait_for_timeout(1500); await R.evaluate(VIA); n=T['n']
        await R.evaluate(TAB%'muoviti'); await R.wait_for_function(PRONTA); await R.wait_for_function("()=>/non consentita/.test(document.querySelector('#vic-fermate').innerText)"); tx=await R.inner_text('#vic-fermate'); c=await R.evaluate(TELA); await R.wait_for_timeout(600); s=await R.evaluate(MAPPA)
        atteso(T['n']==n+1 and 'Trova le fermate vicine' in tx and "L'ultima zona vista" in tx and s['ultimo']['altre']>=3, f"negata: una richiesta sola ({T['n']-n}), il messaggio, il tasto e la mappa sull'ultima zona con le sue fermate ({s['ultimo']['altre']})")
        await R.screenshot(path=TMP+'/mp-negata.png')
        g=[x for x in s['altre'] if await R.evaluate(LIBERO,[c[0]+x['x'],c[1]+x['y']])][0]; await R.mouse.click(c[0]+g['x'],c[1]+g['y']); await R.wait_for_timeout(800); s=await R.evaluate(MAPPA) # una fermata che non sta sotto i tasti, il messaggio o la striscia
        atteso(await R.evaluate(f"!!document.querySelector('#vic-fermate .vc-card.sel[data-cod=\"{g['id']}\"]')") and any(str(z['id'])==str(g['id']) for z in s['segni']), f"senza posizione: la fermata {g['id']} toccata sulla mappa mostra la sua carta ed è segnata sulla mappa")
        await R.evaluate(TAB%'oggi'); await R.wait_for_timeout(300); await R.evaluate(PIU3); await R.evaluate(TAB%'muoviti'); await R.wait_for_timeout(800)
        atteso(T['n']==n+1 and not await R.evaluate("!!document.querySelector('#vic-fermate .vc-card.sel')"), f"negata: rientrando tre minuti dopo non si richiede da sola ({T['n']-n}); la fermata toccata prima non resta scelta")
        await R.reload(); await R.wait_for_timeout(1500); await R.evaluate(VIA); await R.evaluate(TAB%'muoviti'); await R.wait_for_function(PRONTA); await R.wait_for_timeout(800); tx=await R.inner_text('#vic-fermate')
        atteso(T['n']==n+1 and 'Trova le fermate vicine' in tx and 'non consentita' not in tx, f"negata: nemmeno dopo aver chiuso e riaperto l'app ({T['n']-n}); resta il tasto")
        T['m']='ok'; T['ll']=[45.0711,7.6857]; await R.evaluate("[...document.querySelectorAll('#vic-fermate [data-a=trova]')].find(x=>x.offsetHeight).click()"); await R.wait_for_function(VICINE)
        await R.reload(); await R.wait_for_timeout(1500); await R.evaluate(VIA); await R.evaluate(TAB%'muoviti'); await R.wait_for_function(VICINE)
        atteso(T['n']==n+3, f"col tasto la posizione si chiede; riuscita una volta, alla riapertura si torna a chiederla da soli ({T['n']-n})")
        # ---- 9. «Dimentica la posizione»: via anche la zona; la posizione non si cerca più da sola finché non si tocca il tasto ----
        await R.evaluate("document.querySelector('.pgt [data-g=p]').click()"); await R.wait_for_timeout(600); prima=await R.evaluate("localStorage.getItem('fm-r-vicino-zona')")
        await R.evaluate("document.querySelector('#vic-gestione [data-a=dimentica]').click()"); await R.wait_for_timeout(300); tx=await R.inner_text('#vic-gestione')
        atteso(prima is not None and await R.evaluate("localStorage.getItem('fm-r-vicino-zona')") is None and 'Nessuna posizione in memoria' in tx and 'non la cerca da sola' in tx, '«Dimentica la posizione» toglie anche la zona scritta sul telefono e lo dice')
        n=T['n']; await R.evaluate(TAB%'oggi'); await R.wait_for_timeout(300); await R.evaluate(PIU3); await R.evaluate(TAB%'muoviti'); await R.wait_for_function(PRONTA); await R.wait_for_timeout(800); tx=await R.inner_text('#vic-fermate')
        atteso(T['n']==n and 'Trova le fermate vicine' in tx and 'Il centro di Torino' in tx, f"dopo «Dimentica»: rientrando la posizione non si cerca da sola ({T['n']-n}); la mappa è sul centro di Torino e c'è il tasto")
        await R.reload(); await R.wait_for_timeout(1500); await R.evaluate(VIA); await R.evaluate(TAB%'muoviti'); await R.wait_for_function(PRONTA); await R.wait_for_timeout(800); ferma=T['n']-n
        await R.evaluate("[...document.querySelectorAll('#vic-fermate [data-a=trova]')].find(x=>x.offsetHeight).click()"); await R.wait_for_function(VICINE)
        atteso(ferma==0 and T['n']==n+1 and await R.evaluate("localStorage.getItem('fm-r-vicino-no')") is None, f"dopo «Dimentica»: nemmeno riaprendo l'app ({ferma}); col tasto si ricomincia ({T['n']-n})")
        # ---- 10. Regia → Collegamenti: prova posizioni mezzi ----
        await R.click('#mvMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.wait_for_selector('[data-mezzi=prova]')
        atteso(await R.evaluate("(()=>{const m=document.querySelector('#fmMzProva'),h=m.previousElementSibling;if(h.tagName!=='H2')return false;const p=[...document.querySelectorAll('#fmCorpo h2')].find(x=>/Prova la consegna/.test(x.textContent));p.click();const ok=m.offsetHeight>0;p.click();return ok})()"), 'la scheda dei mezzi ha il suo titolo: chiudendo «Prova la consegna» resta in vista')
        FATTA="()=>!document.querySelector('[data-mezzi=prova]').disabled&&!!document.querySelector('[data-esito]')"
        await R.evaluate("FM_MEZZI.durata=4000") # la prova vera ascolta 20 secondi: qui ne bastano quattro
        for modo,gtt,cls,vuole,altro,feedv in (
            ('ok','senza','ok',r'Funziona: 3 mezzi di 3 linee in \d+ second[oi]',r"ricorda l'ultima posizione di 2 altri mezzi",'il server risponde, ma una pagina web non lo può leggere'),
            ('memoria','giu','mem',r'Il collegamento funziona, ma in \d+ second[oi] nessun mezzo',r"ricorda l'ultima posizione di 4 mezzi",'non raggiungibile adesso'),
            ('alcune','cors','ok',r'Funziona: 3 mezzi di 3 linee',r'non lascia ascoltare tutte le linee insieme: ascoltate solo 2, 3, 4, 10, 15','leggibile dal telefono (5 KB)'),
            ('rifiuta','giu','ko',r'Non arrivano posizioni: collegamento rifiutato','',''),
            ('vuoto','giu','ko',r'Non arrivano posizioni: collegato, ma nessun mezzo',r'aggiunte 2, 3, 4, 10, 15','')):
            M['modo']=modo; G['modo']=gtt; del v[:]; await R.evaluate("document.querySelector('[data-mezzi=prova]').scrollIntoView()"); await R.click('[data-mezzi=prova]')
            if modo=='ok': # a prova in corso arriva una sincronizzazione (Regia aggiorna la pagina sul posto, preparandone una copia fuori pagina) e poi un ridisegno intero: la prova continua nella scheda in vista
                await R.evaluate("window.dispatchEvent(new Event('fm-sync'))"); await R.wait_for_timeout(300); await R.evaluate("mvFamRidisegna()"); await R.wait_for_timeout(300); await R.evaluate("window.dispatchEvent(new Event('fm-sync'))"); await R.wait_for_timeout(200)
                atteso(await R.evaluate("(()=>{const b=document.querySelector('[data-mezzi=prova]');return b.disabled&&/Ascolto/.test(b.textContent)&&/finora/.test(document.querySelector('[data-mezzi-esito]').textContent)})()"), 'sincronizzazione e ridisegno a prova in corso: il tasto resta «Ascolto…» e si vede l\'avanzamento')
            await R.wait_for_function(FATTA,timeout=30000)
            t=await R.inner_text('[data-mezzi-esito]'); e=await R.evaluate("document.querySelector('[data-esito]').dataset.esito")
            atteso(e==cls and re.search(vuole,t) is not None and (not altro or re.search(altro,t) is not None) and (not feedv or 'Feed ufficiale GTT: '+feedv in t), f'prova mezzi, server «{modo}», feed «{gtt}»: {t[:260]!r}')
            atteso(v.count('CONNECT')==1 and v[1:]==(['#'] if modo in('ok','memoria') else [] if modo=='rifiuta' else ['#','/2/#','/3/#','/4/#','/10/#','/15/#']), f'«{modo}»: un collegamento solo, iscrizioni giuste (linee senza lettere in coda): {v}')
            if modo=='ok':
                await R.evaluate("document.querySelector('[data-mezzi-esito]').scrollIntoView({block:'center'})"); await R.wait_for_timeout(200); await R.screenshot(path=TMP+'/mp-mezzi.png')
                await R.evaluate("mvFamRidisegna()"); await R.wait_for_timeout(300); atteso(re.search(vuole,await R.inner_text('[data-mezzi-esito]')) is not None and 'Prova di nuovo' in await R.inner_text('[data-mezzi=prova]'), 'dopo che la pagina si ridisegna il risultato è ancora lì')
        atteso(not eR, f'app di Marco: nessun errore: {eR[:3]}')
        # ---- 11. Family. L'interruttore MAPPA_PRIMA (sorgenti/family/app.html) dice se le app personali hanno già la mappa all'apertura ----
        P,eP=await entra(b,R,'a',linee=[{'lin':'4','pal':paline_di('4')}]); TP={'m':'ok','ll':[45.0711,7.6857],'n':0}; await telefono(P,TP)
        await P.reload(); await P.wait_for_timeout(1500); await P.evaluate(VIA); await P.evaluate("apri('casa')"); await P.wait_for_timeout(600); n=TP['n']
        accesa=await P.evaluate("MAPPA_PRIMA"); print('app personali, mappa all\'apertura:', 'accesa' if accesa else 'spenta')
        if not accesa: # spenta: tutto come prima. Trasporti si riapre dov'era, la posizione si chiede solo col tasto, la mappa solo col suo tasto
            await P.evaluate("apri('trasporti')"); await P.wait_for_timeout(600); await P.evaluate("document.querySelector('.pgt [data-p=\"0\"]').click()"); await P.wait_for_timeout(600); await P.evaluate("apri('casa')"); await P.wait_for_timeout(400)
            await P.evaluate("document.querySelector('#nav [data-k=trasporti]').click()"); await P.wait_for_timeout(1500); await P.evaluate(VIA)
            atteso(await P.evaluate("pagina==='trasporti'&&pgT===0") and TP['n']==n, f"Family (spenta): dalla barra Trasporti si riapre sulla mia linea, la posizione non si chiede ({TP['n']-n})")
            await P.evaluate("document.querySelector('.pgt [data-g=v]').click()"); await P.wait_for_timeout(1500); tx=await P.inner_text('#main')
            atteso(TP['n']==n and 'Trova le fermate vicine' in tx and not await P.evaluate(PRONTA), f"Family (spenta): in «Cerca» c'è il tasto, niente richiesta da sola e niente mappa finché non la si apre ({TP['n']-n})")
            await P.evaluate("[...document.querySelectorAll('[data-vic=fermate] [data-a=trova]')].find(x=>x.offsetHeight).click()"); await P.wait_for_function("()=>document.querySelectorAll('[data-vic=fermate] .vc-card').length>=2")
            await P.evaluate("[...document.querySelectorAll('[data-vic=fermate] [data-a=mappa]')].find(x=>x.offsetHeight).click()"); await P.wait_for_function(VICINE)
            QF='header #vcQ'; await P.click(QF); await P.keyboard.type('po'); await P.wait_for_timeout(400); via=not await P.evaluate(SI_VEDE)
            await P.keyboard.press('Backspace'); await P.keyboard.press('Backspace'); await P.wait_for_timeout(500)
            atteso(TP['n']==n+1 and via and await P.evaluate(SI_VEDE), f"Family (spenta): col tasto la posizione e le fermate; con la mappa aperta, scrivere e cancellare la fa tornare ({TP['n']-n})")
            await P.evaluate("document.querySelector('#nav [data-k=casa]').click()"); await P.wait_for_timeout(300); await P.evaluate(PIU3); await P.evaluate("document.querySelector('#nav [data-k=trasporti]').click()"); await P.wait_for_timeout(900)
            atteso(await P.evaluate("pgT===linee().length") and TP['n']==n+1 and await P.evaluate("localStorage.getItem('fm-a-vicino-zona')") is None, f"Family (spenta): rientrando si ritrova «Cerca» com'era, senza nuove richieste e senza zona scritta ({TP['n']-n})")
            await P.screenshot(path=TMP+'/mp-family.png')
        else:
            await P.evaluate("document.querySelector('#nav [data-k=trasporti]').click()"); await P.wait_for_function(VICINE,timeout=15000); await P.evaluate(VIA)
            atteso(await P.evaluate("pgT===linee().length") and TP['n']==n+1, f"Family: dalla barra Trasporti si apre sulla mappa con le fermate vicine; la posizione si chiede da sola una volta ({TP['n']-n})")
            await P.screenshot(path=TMP+'/mp-family.png')
            await P.evaluate("apri('casa')"); await P.wait_for_selector('[data-mezzo]'); await P.evaluate("document.querySelector('[data-mezzo]').click()"); await P.wait_for_timeout(700)
            atteso(await P.evaluate("pagina==='trasporti'&&pgT===0"), 'Family: da Oggi il mio mezzo apre la pagina della sua linea, non la mappa')
            await P.evaluate("apri('guida')"); await P.wait_for_timeout(500); await P.evaluate("document.querySelector('.g-voce[data-g=trasporti]').click()"); await P.wait_for_function(VICINE)
            atteso(await P.evaluate("pgT===linee().length"), 'Family: da «Come funziona» Trasporti si apre sulla mappa')
            QF='header #vcQ'; await P.fill(QF,'castello'); await P.wait_for_timeout(400); await P.evaluate("document.querySelector('#nav [data-k=casa]').click()"); await P.wait_for_timeout(300); await P.evaluate("document.querySelector('#nav [data-k=trasporti]').click()"); await P.wait_for_function(VICINE)
            atteso(await P.input_value(QF)=='' and await P.evaluate(FOGLIO)=='chiuso' and await si_vede(P) and TP['n']==n+1, f"Family: una ricerca lasciata aperta, rientrando c'è la mappa ({TP['n']-n})")
            await P.evaluate("[...document.querySelectorAll('[data-a=mappa]')].find(x=>x.offsetHeight).click()"); await P.wait_for_timeout(300); await P.reload(); await P.wait_for_timeout(1800); await P.evaluate(VIA)
            atteso(await P.evaluate("pagina==='trasporti'") and not await P.evaluate(PRONTA) and TP['n']==n+2, f"Family: chiusa la mappa resta chiusa anche riaprendo l'app; riaperta su Trasporti la posizione si controlla ({TP['n']-n})")
            await P.evaluate("[...document.querySelectorAll('[data-a=mappa]')].find(x=>x.offsetHeight).click()"); await P.wait_for_function(VICINE)
            TP['m']='no'; n=TP['n']; await P.reload(); await P.wait_for_function("()=>/non consentita/.test(document.querySelector('#main').innerText)",timeout=10000); await P.evaluate(VIA); await P.wait_for_function(PRONTA); tx=await P.inner_text('#main')
            atteso(TP['n']==n+1 and "L'ultima zona vista" in tx and 'Trova le fermate vicine' in tx, f"Family, negata: la mappa sull'ultima zona, il messaggio e il tasto ({TP['n']-n})")
            await P.reload(); await P.wait_for_timeout(1800); await P.evaluate(VIA)
            atteso(TP['n']==n+1 and await P.evaluate("Object.keys(localStorage).filter(k=>/45\\.071|7\\.685/.test(localStorage[k])).length")==0, f"Family, negata: riaprendo l'app non si richiede ({TP['n']-n}); la posizione esatta non è scritta da nessuna parte")
        atteso(not eP, f'Family: nessun errore: {eP[:3]}'); await b.close()
asyncio.run(main())
if FALLITI: sys.exit(1)
