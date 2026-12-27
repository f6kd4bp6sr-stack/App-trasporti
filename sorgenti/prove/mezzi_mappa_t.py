import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio, re, json, pathlib
"""I mezzi in movimento sulla mappa di «Cerca» (23/12/2026): nell'app di Marco e, se l'interruttore MEZZI_VIVI è acceso, nelle app personali.
Il server è finto ma fatto come quello vero di Muoversi a Torino (MQTT dentro un WebSocket; controllato sul codice di BusTO e sulla prova vera
del 23/12): ricorda l'ultima posizione di ogni mezzo e la manda «in memoria» a chi si iscrive; le posizioni nuove vanno solo a chi è iscritto.
Si controlla: nessun collegamento finché la mappa non è sullo schermo; ci si iscrive sempre e solo a «tutte le linee» (al server non arriva mai
il nome di una linea: direbbe la zona); si disegnano solo i mezzi delle linee delle fermate in elenco, col nome scritto come lo scriviamo noi;
compaiono sbiaditi (ricordati), diventano pieni e si spostano con le posizioni nuove, spariscono se tacciono o se escono; cambiando zona si
vedono subito quelli di lì, sullo stesso collegamento; uscendo dalla mappa (altra pagina, Oggi, app in secondo piano, sblocco, mappa chiusa,
ricerca, pagina scorsa fin sotto la mappa) il collegamento si chiude davvero e tornando si riapre; se cade i mezzi sbiadiscono subito; se il
server non risponde si riprova sempre più di rado; la fonte e il consumo sono scritti nell'app."""
RAD=pathlib.Path(__file__).resolve().parents[2]
DATI=json.load(open(RAD/'muoviti'/'fermate.json',encoding='utf-8'))
VIA="document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove());document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"
TAB="document.querySelector('#fmTab [data-t=%s]').click()"
SALTO="(ms=>{window.__D0=window.__D0||Date.now.bind(Date);window.__salto=(window.__salto||0)+ms;Date.now=()=>window.__D0()+window.__salto})(%d)" # per l'app sono passati tot millisecondi
NASCOSTA="Object.defineProperty(document,'hidden',{get:()=>true,configurable:true});document.dispatchEvent(new Event('visibilitychange'))" # l'app va in secondo piano…
TORNATA="delete document.hidden;document.dispatchEvent(new Event('visibilitychange'))" # …e torna davanti
MV='#vic-fermate'; FA='[data-vic=fermate]' # dove sta «Cerca»: nell'app di Marco e nelle app personali
# una spia sui collegamenti che la pagina apre davvero: per controllare che «chiuso» voglia dire chiuso (0 in apertura, 1 aperto, 2-3 chiuso)
SPIA_WS="(()=>{const V=window.WebSocket;window.__ws=[];window.WebSocket=class extends V{constructor(...a){super(...a);window.__ws.push(this)}}})()"
SOCK="(window.__ws||[]).map(w=>w.readyState)"
def stato(dove): return "(()=>{const m=document.querySelector('%s .fm-mappa');return m&&m._mappa?m._mappa.stato():null})()"%dove
def vicine(dove): return "()=>{const m=document.querySelector('%s .fm-mappa');return !!(m&&m._mappa&&m._mappa.stato().pronta&&m._mappa.stato().segni.length>=2)}"%dove
def mezzi(dove,cond): return "()=>{const e=document.querySelector('%s .fm-mappa'),m=e&&e._mappa?e._mappa.stato().mezzi:[],id=m.map(g=>g.id),di=k=>m.find(g=>g.id===k);return !!(%s)}"%(dove,cond)
def ora(dove,cond): return "("+mezzi(dove,cond)+")()"
def scritta(dove): return "(()=>{const e=document.querySelector('%s .vc-mezzi');return e?[!e.hidden&&e.offsetHeight>0,e.textContent]:[false,'']})()"%dove
# la spia (23/12/2026): il pallino sulla mappa di Marco, [segno, colore, spiegazione]; e il diario dei giorni che tiene il telefono
def spia(dove): return "(()=>{const e=document.querySelector('%s [data-mezzi-spia]');return e?[e.textContent,e.dataset.c,e.title]:null})()"%dove
def spia_e(dove,segno): return "()=>{const e=document.querySelector('%s [data-mezzi-spia]');return !!e&&e.textContent==='%s'}"%(dove,segno)
GIORNI="JSON.parse(localStorage.getItem('fm-mezzi-giorni')||'{}')"
# l'avviso sulla mappa «Nessun dato di posizione ora per la linea…» (23/12/2026): [nascosto, testo] e i nomi delle linee che elenca
def senza(dove): return "(()=>{const e=document.querySelector('%s .fm-mappa [data-mezzi-senza]');return e?[e.hidden,e.textContent]:null})()"%dove
def linee_senza(av): return [x for x in re.split(r', | e altre \d+',re.sub(r'^Nessun dato di posizione ora per l[ae] line[ae] ','',av[1])) if x] if av and not av[0] else []
def tema(n): return re.sub(r'[/+]$','B',re.sub(r'^STAR','ST',re.sub(r'\s+','',n),flags=re.I))
def nomi(codici):
    """le linee (non la metro) delle fermate in elenco, nell'ordine dell'elenco, come le scriviamo noi"""
    per={str(f[0]):f for f in DATI['fermate']}; out=[]
    for c in codici:
        for i in per[str(c)][4]:
            l=DATI['linee'][i]
            if l[1]!='metro' and l[0] not in out: out.append(l[0])
    return out
def attese(codici): return [tema(n) for n in nomi(codici)] # col nome che usa il server
def pac(t,c):
    l=[];n=len(c)
    while True:
        x=n%128;n//=128
        l.append(x|128 if n else x)
        if not n: break
    return bytes([t,*l])+c
def spacchetta(d):
    n=0;k=1;molt=1
    while True:
        x=d[k];k+=1;n+=(x&127)*molt;molt*=128
        if x<128: break
    return d[0],d[k:k+n]
def msg(tema,j,flag=0):
    a=tema.encode(); return pac(0x30|flag,len(a).to_bytes(2,'big')+a+(b'' if j is None else json.dumps(j).encode()))
class Finto:
    """il server finto. mem: l'ultima posizione di ogni mezzo; ev: che cosa ha visto, in ordine; modo: 'ok', 'muto' (non risponde ai «ci sei?»),
    'chiude' (chiude appena aperto, come un server giù); rifiuta: le linee che non lascia ascoltare"""
    def __init__(self): self.mem={}; self.coll=[]; self.ev=[]; self.modo='ok'; self.rifiuta=set(); self.grezzi=[] # modo 'dati-chiude': manda le posizioni ricordate e poi chiude; grezzi: tutto quello che arriva dai telefoni, byte per byte
    def n(self,cosa): return sum(1 for e in self.ev if e[0]==cosa)
    def di(self,cosa): return [e[1] for e in self.ev if e[0]==cosa]
    def aperti(self): return sum(1 for c in self.coll if c['vivo'])
    @staticmethod
    def va(f,tema): return f=='#' or (f.endswith('/#') and tema.startswith(f[:-1]))
    def su(self,ws):
        c={'ws':ws,'filtri':set(),'vivo':True}; self.coll.append(c); self.ev.append(('APRE',))
        if self.modo=='chiude': c['vivo']=False; asyncio.ensure_future(ws.close()); return
        # l'app saluta sempre prima di chiudere: il collegamento si conta chiuso da lì (Playwright 1.63 inciampa su on_close quando la pagina chiude senza codice)
        def m(d):
            d=d if isinstance(d,bytes) else d.encode('latin1'); self.grezzi.append(bytes(d)); t,corpo=spacchetta(d)
            if t==0x10: self.ev.append(('CONNECT',)); ws.send(pac(0x20,bytes([0,0])))
            elif t==0x82:
                k=2; temi=[]
                while k<len(corpo): n=int.from_bytes(corpo[k:k+2],'big'); temi.append(corpo[k+2:k+2+n].decode()); k+=2+n+1
                self.ev.append(('ISCRIVE',temi)); ws.send(pac(0x90,corpo[:2]+bytes(0x80 if x in self.rifiuta else 0 for x in temi)))
                buoni=[x for x in temi if x not in self.rifiuta]; c['filtri'].update(buoni)
                b=b''.join(msg(x,j,1) for x,j in self.mem.items() if any(self.va(f,x) for f in buoni))
                if b: ws.send(b[:len(b)//2]); ws.send(b[len(b)//2:]) # in due pezzi, tagliati a caso: i messaggi possono arrivare spezzati
                if self.modo=='dati-chiude': c['vivo']=False; asyncio.ensure_future(ws.close())
            elif t==0xA2:
                k=2; temi=[]
                while k<len(corpo): n=int.from_bytes(corpo[k:k+2],'big'); temi.append(corpo[k+2:k+2+n].decode()); k+=2+n
                self.ev.append(('LASCIA',temi)); c['filtri'].difference_update(temi); ws.send(pac(0xB0,corpo[:2]))
            elif t==0xC0:
                self.ev.append(('PING',))
                if self.modo!='muto': ws.send(bytes([0xD0,0]))
            elif t==0xE0: self.ev.append(('SALUTA',)); c['vivo']=False
        ws.on_message(m)
    def pubblica(self,tema,j):
        """una posizione nuova (None: il mezzo è uscito): la ricevono solo i collegamenti iscritti a quella linea"""
        if j is None: self.mem.pop(tema,None)
        else: self.mem[tema]=j
        for c in self.coll:
            if c['vivo'] and any(self.va(f,tema) for f in c['filtri']): c['ws'].send(msg(tema,j))
    def cade(self):
        """il collegamento cade dalla parte del server, senza saluti (galleria, rete che va e viene)"""
        for c in self.coll:
            if c['vivo']: c['vivo']=False; asyncio.ensure_future(c['ws'].close())
    def enorme(self):
        """l'inizio di un pacchetto che si dichiara di 200 KB: non è una posizione, chi ascolta deve chiudere senza scaricarlo"""
        for c in self.coll:
            if c['vivo']: c['vivo']=False; c['ws'].send(bytes([0x30,0xC0,0x9A,0x0C])+b'x'*300)
async def finche(p,js,ms=4000):
    try: await p.wait_for_function(js,timeout=ms); return True
    except Exception: return False
async def aspetta(p,cond,ms=4000):
    for _ in range(ms//100):
        if cond(): return True
        await p.wait_for_timeout(100)
    return cond()
def statico():
    """le pagine costruite: l'app di Marco e le app personali possono collegarsi a Muoversi a Torino e hanno mezzi.js tra i file tenuti sul telefono;
    il feed ufficiale GTT (serve solo alla prova in Regia) resta permesso solo nell'app di Marco"""
    csp=lambda h: re.search(r'<meta http-equiv="Content-Security-Policy" content="([^"]+)"',h).group(1)
    mv=(RAD/'muoviti'/'index.html').read_text(encoding='utf-8'); fa=(RAD/'family'/'a'/'index.html').read_text(encoding='utf-8')
    atteso('wss://mapi.5t.torino.it' in csp(mv) and "'./mezzi.js'" in (RAD/'muoviti'/'sw.js').read_text(encoding='utf-8') and (RAD/'muoviti'/'mezzi.js').exists(), 'app di Marco: la pagina può collegarsi a Muoversi a Torino e mezzi.js è tra i file tenuti sul telefono')
    atteso('wss://mapi.5t.torino.it' in csp(fa) and 'percorsieorari' not in csp(fa) and 'mezzi.js?v=' in fa and "'./mezzi.js'" in (RAD/'family'/'a'/'sw.js').read_text(encoding='utf-8') and all((RAD/'family'/k/'mezzi.js').exists() for k in 'abcdef'),
        'app personali: possono collegarsi a Muoversi a Torino (non al feed GTT) e mezzi.js c\'è in ogni cartella e tra i file tenuti sul telefono')
    r=(RAD/'REGOLE.md').read_text(encoding='utf-8'); atteso('Dati esterni: solo quelli che servono alla pagina' in r and 'i mezzi in movimento sulla mappa' in r, 'REGOLE.md: l\'eccezione alla regola dei dati a richiesta è scritta')
async def main():
    global ctx
    ctx=ctx3; statico()
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx3(b); F=Finto(); await R.route_web_socket(MEZZI_FINTI,F.su)
        await R.route('https://percorsieorari.gtt.to.it/**',lambda x:x.abort()) # il feed ufficiale GTT, che la prova in Regia guarda: qui è giù
        await R.add_init_script(SPIA_WS)
        # il server ricorda: tre mezzi di linee che passano in piazza Castello, due di un'altra zona (messaggi veri del 23/12/2026), uno di una linea che non esiste
        F.mem.update({'/15/2801':[45.0716,7.6861,45,20,1,0,5],'/13B/2851':[45.0722,7.6842,270,10,1,1,5],'/56/12':[45.0719,7.6880,None,None,1,1,5],'/99/1':[45.0712,7.6850,0,0,1,0,5],
            '/20/9075':[45.12027,7.71072,261,None,28693059,0,1541],'/SE1/9118':[45.12019,7.71079,354,None,28699600,1,1364]})
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(900); await R.evaluate(VIA)
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1800); await R.evaluate(VIA)
        await R.evaluate("FM_MEZZI.assesto=1200") # quanto si aspetta, dopo il collegamento, prima di dire che una linea non manda posizioni (nell'app 8 secondi)
        atteso(await R.evaluate("['63/','13+','16 CD','STAR 2','10N','SE1','58/','4'].map(FM_MEZZI.temaDi)")==['63B','13B','16CD','ST2','10N','SE1','58B','4'], 'il nome della linea come lo usa il server: barrato e «più» diventano B, niente spazi, STAR n diventa STn')
        # ---- 1. da Oggi (la mappa non è in vista) non parte nessun collegamento ----
        await R.wait_for_timeout(1500)
        atteso(F.ev==[] and await R.evaluate(SOCK)==[], f'avvio su Oggi: nessun collegamento finché la mappa non è in vista ({F.ev})')
        atteso(await R.evaluate(GIORNI)=={} and await R.evaluate("FM_MEZZI.spia().colore")=='grigio', 'la spia dei mezzi: finché nessuno li chiede il diario è vuoto e il pallino è grigio')
        # ---- 2. «Muoviti»: la mappa con le fermate vicine; un collegamento, «tutte le linee», e si disegnano solo i mezzi delle linee di quelle fermate ----
        await R.evaluate(TAB%'muoviti'); await R.wait_for_function(vicine(MV),timeout=15000); await R.evaluate(VIA)
        ok=await aspetta(R,lambda:F.n('ISCRIVE')==1) and await finche(R,mezzi(MV,"m.length===3"))
        s=await R.evaluate(stato(MV)); noi=nomi([g['id'] for g in s['segni']]); att=attese([g['id'] for g in s['segni']])
        strani=[x for x in noi if tema(x)!=x]; come={tema(x):x for x in noi} # le linee di qui che il server chiama in un altro modo (oggi 13+, 58/, STAR 2)
        atteso({'15','13B','56','55'}<=set(att) and strani and not {'20','SE1','99'}&set(att), f'premessa della prova: in piazza Castello passano 15, 13+, 55 e 56 e non 20 e SE1, e c\'è almeno una linea col nome da tradurre (se GTT cambia le linee, vanno cambiati i mezzi finti): {noi}')
        sk=await R.evaluate(SOCK); atteso(ok and F.n('APRE')==1 and F.n('CONNECT')==1 and F.di('ISCRIVE')==[['#']] and sk==[1], f'un collegamento solo, aperto, e una sola richiesta: «tutte le linee» ({F.ev[:4]}, {sk})')
        m={g['id']:g for g in s['mezzi']}; tutti=await R.evaluate("FM_MEZZI.stato().mezzi")
        atteso(set(m)=={'/15/2801','/13B/2851','/56/12'} and tutti==6 and not any(g['vivo'] for g in m.values()) and m['/13B/2851']['testo']==come.get('13B')!='13B' and all(0<g['x']<s['w'] and 0<g['y']<s['h'] for g in m.values()),
            f'dei {tutti} mezzi che il server ricorda si disegnano, sbiaditi, solo i tre delle linee delle fermate in elenco, col nome della linea come lo scriviamo noi: {m}')
        sc=await R.evaluate(scritta(MV)); atteso(sc[0] and 'bus e tram in movimento (fonte: Muoversi a Torino)' in sc[1], f'sotto la mappa c\'è scritto che cosa sono le targhette e da dove vengono le posizioni: {sc}')
        sp=await R.evaluate(spia(MV)); g=list((await R.evaluate(GIORNI)).values())
        atteso(sp is not None and sp[0]=='🟢' and sp[1]=='verde' and re.search(r"oggi arrivano \(l'ultima volta alle \d\d:\d\d\)",sp[2]) is not None and len(g)==1 and g[0].get('ok') and 3<=g[0].get('n',0)<=6 and not g[0].get('ko') and '🟢' not in sc[1],
            f'la spia: arrivate le posizioni, il pallino sulla mappa è verde e il diario segna oggi, con quanti mezzi: {sp} {g}')
        dove=await R.evaluate("(()=>{const p=document.querySelector('%s .fm-mappa [data-mezzi-spia]'),m=document.querySelector('%s .fm-mappa');if(!p||!m)return null;const a=p.getBoundingClientRect(),b=m.getBoundingClientRect(),e=document.elementFromPoint(a.left+a.width/2,a.top+a.height/2);return [a.width,a.height,b.right-a.right,b.bottom-a.bottom,a.bottom<=innerHeight,!!e&&(e===p||e.closest('.fm-mappa')===m)]})()"%(MV,MV))
        atteso(dove is not None and 14<=dove[0]<=30 and 14<=dove[1]<=30 and 4<=dove[2]<=20 and 4<=dove[3]<=20 and dove[4] and dove[5], f'la spia sta sulla mappa, in basso a destra, e si vede senza scorrere: {dove}')
        await R.wait_for_timeout(2300); av=await R.evaluate(senza(MV)); atteso(av is not None and av[0] and av[1]=='', f"senza una fermata scelta nessun avviso di linee senza posizioni: {av}")
        # ---- 3. posizioni nuove: il mezzo diventa pieno e si sposta; ne arriva uno nuovo; quelli delle altre linee arrivano ma non si disegnano ----
        p0=m.get('/15/2801',{'x':0,'y':0}); F.pubblica('/15/2801',[45.0719,7.6866,45,20,1,0,5]); F.pubblica('/55/901',[45.0707,7.6872,0,10,1,1,5]); F.pubblica('/99/1',[45.0712,7.6851,0,0,1,0,5])
        ok=await finche(R,mezzi(MV,"di('/15/2801')&&di('/15/2801').vivo&&di('/55/901')&&di('/55/901').vivo")); await R.wait_for_timeout(300)
        s=await R.evaluate(stato(MV)); m={g['id']:g for g in s['mezzi']}; p1=m.get('/15/2801',p0)
        atteso(ok and (abs(p1['x']-p0['x'])>3 or abs(p1['y']-p0['y'])>3) and '/99/1' not in m and not m['/13B/2851']['vivo'] and await R.evaluate("FM_MEZZI.stato().mezzi")==7, f'con le posizioni nuove il mezzo diventa pieno e si sposta ({p0["x"]:.0f},{p0["y"]:.0f} → {p1["x"]:.0f},{p1["y"]:.0f}); la linea che qui non passa non si disegna')
        await R.evaluate("document.querySelector('%s .fm-mappa').scrollIntoView({block:'center',behavior:'instant'})"%MV); await R.wait_for_timeout(300); await R.screenshot(path=TMP+'/mezzi-mappa.png')
        # ---- 3b. (23/12/2026, chiesto da Marco: «che ci siano tutte le linee») anche i mezzi delle linee che non passano dalle fermate in elenco si vedono, finché la mappa non è troppo lontana ----
        DENTRO=lambda s,lista: sum(1 for g in lista if -30<g['x']<s['w']+30 and -20<g['y']<s['h']+20)
        F.pubblica('/ZZ9/1',[45.0710,7.6858,0,0,1,0,5]); await R.wait_for_timeout(1300) # una linea che l'app non conosce: il suo mezzo non si disegna
        s=await R.evaluate(stato(MV)); altri={g['id'] for g in s['altri']}
        atteso(altri=={'/20/9075','/SE1/9118','/99/1'} and not any(g['id']=='/ZZ9/1' for g in s['mezzi']) and await R.evaluate("FM_MEZZI.stato().mezzi")==8, f'alla mappa arrivano anche i mezzi delle altre linee che l\'app conosce (due lontani e il 99 qui vicino), non quello di una linea che non conosce: {altri}')
        F.pubblica('/20/777',[45.0709,7.6855,90,10,1,0,5]); ok=await finche(R,"()=>{const e=document.querySelector('%s .fm-mappa'),s=e._mappa.stato(),g=s.altri.find(g=>g.id==='/20/777');return !!g&&g.x>0&&g.x<s.w&&g.y>0&&g.y<s.h&&g.testo==='20'&&g.vivo}"%MV); await R.wait_for_timeout(300)
        s=await R.evaluate(stato(MV)); SG=await R.evaluate("FM_MAPPA.soglie")
        atteso(ok and s['s']>=SG['mezzi'] and DENTRO(s,s['altri'])>=2 and s['ultimo']['mezzi']==DENTRO(s,s['mezzi'])+DENTRO(s,s['altri']) and not any(g['id']=='/20/777' for g in s['mezzi']), f"i mezzi delle altre linee che stanno nella parte di mappa che si guarda sono disegnati anche loro, col numero della loro linea: {s['ultimo']['mezzi']} disegnati, {DENTRO(s,s['mezzi'])} delle linee in elenco e {DENTRO(s,s['altri'])} delle altre")
        passi=0
        while (await R.evaluate(stato(MV)))['s']>=SG['mezzi'] and passi<8: await R.evaluate("document.querySelector('%s .fm-mappa [data-mz=\"-\"]').click()"%MV); await R.wait_for_timeout(350); passi+=1
        await R.wait_for_timeout(700); s=await R.evaluate(stato(MV))
        atteso(s['s']<SG['mezzi'] and DENTRO(s,s['altri'])>=1 and s['ultimo']['mezzi']==DENTRO(s,s['mezzi'])>=2, f"da lontano ({s['s']:.2f} punti per metro) restano solo i mezzi delle linee delle fermate in elenco: {s['ultimo']['mezzi']} disegnati, {DENTRO(s,s['altri'])} di altre linee in vista e non disegnati")
        for _ in range(passi): await R.evaluate("document.querySelector('%s .fm-mappa [data-mz=\"+\"]').click()"%MV); await R.wait_for_timeout(350)
        F.pubblica('/ZZ9/1',None); F.pubblica('/20/777',None); via=await finche(R,"()=>{const s=document.querySelector('%s .fm-mappa')._mappa.stato();return !s.altri.some(g=>g.id==='/20/777')}"%MV)
        atteso(via and (await R.evaluate(stato(MV)))['s']>=SG['mezzi'], 'uscito il mezzo dell\'altra linea, e la mappa è tornata vicina come prima')
        # ---- 4. quelli solo ricordati, mai sentiti, spariscono dopo un quarto di minuto ----
        await R.evaluate(SALTO%16000); ok=await finche(R,mezzi(MV,"!id.includes('/13B/2851')&&!id.includes('/56/12')"))
        atteso(ok and await R.evaluate(ora(MV,"id.includes('/15/2801')&&id.includes('/55/901')")) and await R.evaluate("FM_MEZZI.stato().mezzi")==3, 'i mezzi solo ricordati spariscono dopo 15 secondi (anche dalla memoria); quelli che si sono fatti sentire restano')
        # ---- 5. un mezzo che tace per un minuto e mezzo sparisce; intanto il collegamento resta quello e ogni tanto si chiede al server «ci sei?» ----
        for i in range(4): await R.evaluate(SALTO%25000); F.pubblica('/55/901',[45.0707+i*0.0001,7.6872,0,10,1,1,5]); await R.wait_for_timeout(1300)
        atteso(await R.evaluate(ora(MV,"!id.includes('/15/2801')&&id.includes('/55/901')")) and F.n('PING')>=2 and F.n('APRE')==1, f'un mezzo che tace da più di 90 secondi sparisce, l\'altro resta; «ci sei?» mandati: {F.n("PING")}, collegamenti: {F.n("APRE")}')
        atteso(await R.evaluate("FM_MEZZI.stato().attesa")==0, 'il server ha risposto al «ci sei?»: il collegamento regge, se cadesse si riproverebbe subito')
        # ---- 6. un messaggio vuoto: il mezzo è uscito ----
        F.pubblica('/55/901',None); ok=await finche(R,mezzi(MV,"m.length===0")); await R.wait_for_timeout(200)
        atteso(ok and (await R.evaluate(scritta(MV)))[0], 'messaggio vuoto: il mezzo esce dalla mappa (la riga con la fonte resta: la pagina non si sposta)')
        # ---- 7. il server smette di rispondere: dopo 75 secondi di silenzio l'app richiude e riapre da sola ----
        F.modo='muto'; await R.evaluate(SALTO%40000); await R.wait_for_timeout(1300); await R.evaluate(SALTO%40000)
        ok=await aspetta(R,lambda:F.n('APRE')==2 and F.n('ISCRIVE')==2 and F.aperti()==1,6000); F.modo='ok'
        atteso(ok and F.n('SALUTA')==1 and F.di('ISCRIVE')[-1]==['#'] and await finche(R,mezzi(MV,"id.includes('/15/2801')")), f'server muto: l\'app saluta, riapre e chiede di nuovo tutte le linee ({F.n("APRE")} collegamenti, {F.aperti()} aperti)')
        # ---- 7b. il collegamento cade da solo (rete che va e viene): i mezzi sbiadiscono subito, e senza collegamento spariscono in pochi secondi ----
        F.pubblica('/15/2801',[45.0717,7.6863,45,20,1,0,5]); vivo=await finche(R,mezzi(MV,"di('/15/2801')&&di('/15/2801').vivo"))
        F.modo='chiude'; F.cade(); sbiadito=await finche(R,mezzi(MV,"di('/15/2801')&&!di('/15/2801').vivo"),2500)
        await R.evaluate(SALTO%16000); via=await finche(R,mezzi(MV,"m.length===0"),2500)
        atteso(vivo and sbiadito and via, f'collegamento caduto: il mezzo che era pieno sbiadisce subito ({sbiadito}) e dopo 15 secondi senza collegamento sparisce ({via}): non resta sulla mappa come se stesse arrivando')
        # la spia: finché il vuoto dura poco il pallino resta verde; dopo mezzo minuto di mappa aperta senza posizioni diventa rosso, e torna verde quando ripartono
        prima=await R.evaluate(spia(MV)); await R.evaluate(SALTO%20000); rosso=await finche(R,spia_e(MV,'🔴'),3000); sp=await R.evaluate(spia(MV)); g=list((await R.evaluate(GIORNI)).values())[-1]
        atteso(prima and prima[0]=='🟢' and rosso and sp[1]=='rosso' and re.search(r"oggi non arrivano \(chiesti alle \d\d:\d\d\)",sp[2]) is not None and g.get('ko',0)>g.get('ok',0)>0, f'la spia: server giù da più di mezzo minuto con la mappa aperta, il pallino diventa rosso: prima {prima}, poi {sp} {g}')
        F.modo='ok'; await R.evaluate(NASCOSTA); await R.wait_for_timeout(200); await R.evaluate(TORNATA); atteso(await finche(R,mezzi(MV,"id.includes('/15/2801')")), 'tornato il server, i mezzi ricompaiono')
        atteso(await finche(R,spia_e(MV,'🟢'),3000), f'la spia: tornate le posizioni, il pallino torna verde: {await R.evaluate(spia(MV))}')
        # ---- 7c. un pacchetto enorme (non è una posizione): non lo si scarica, si chiude e si riprova ----
        await R.wait_for_timeout(3200); n=F.n('APRE'); F.enorme(); ok=await aspetta(R,lambda:F.n('APRE')==n+1 and F.aperti()==1,6000); sk=await R.evaluate(SOCK)
        atteso(ok and sum(1 for x in sk if x<2)==1 and not eR and await finche(R,mezzi(MV,"id.includes('/15/2801')")), f'pacchetto da 200 KB: il collegamento viene chiuso e riaperto, senza errori ({sk[-3:]})')
        # ---- 8. uscire dalla mappa e tornare: il collegamento si chiude e si riapre ----
        async def va_e_torna(cosa,via,torna,ms=2500):
            n=F.n('APRE'); await via(); chiuso=await aspetta(R,lambda:F.aperti()==0,ms); vuoto=await R.evaluate("FM_MEZZI.stato().mezzi===0&&!FM_MEZZI.stato().aperto"); sk=await R.evaluate(SOCK); davvero=len(sk)==F.n('APRE') and all(x>=2 for x in sk)
            await R.wait_for_timeout(1300); fermo=F.n('APRE')==n # finché si è fuori non si riprova
            await torna(); riaperto=await aspetta(R,lambda:F.n('APRE')==n+1 and F.aperti()==1,ms) and await finche(R,mezzi(MV,"id.includes('/15/2801')")); sk=await R.evaluate(SOCK); uno=sum(1 for x in sk if x<2)==1
            atteso(chiuso and vuoto and davvero and fermo and riaperto and uno, f'{cosa}: il collegamento si chiude ({chiuso}, elenco vuoto {vuoto}, chiuso davvero nella pagina {davvero}, nessun tentativo da fuori {fermo}) e tornando si riapre coi mezzi ({riaperto}, uno solo aperto {uno})')
        ev=lambda js: (lambda: R.evaluate(js))
        await va_e_torna('un\'altra pagina di Muoviti',ev("document.querySelector('.pgt [data-p=\"0\"]').click()"),ev("document.querySelector('.pgt [data-p=\"3\"]').click()"))
        await va_e_torna('Oggi',ev(TAB%'oggi'),ev(TAB%'muoviti'))
        await va_e_torna('app in secondo piano (subito, senza aspettare il secondo)',ev(NASCOSTA),ev(TORNATA),400)
        await va_e_torna('schermata di sblocco davanti',ev("document.documentElement.classList.add('locked')"),ev("document.documentElement.classList.remove('locked')"))
        await va_e_torna('mappa chiusa col suo tasto',ev("document.querySelector('%s [data-a=mappa]').click()"%MV),ev("document.querySelector('%s [data-a=mappa]').click()"%MV))
        await va_e_torna('ricerca scritta nella casella (la mappa lascia il posto ai risultati)',lambda:R.fill(MV+' #vcQ','castello'),lambda:R.fill(MV+' #vcQ',''))
        await va_e_torna('menu aperto sopra la mappa',lambda:R.click('#mvMenuBtn'),lambda:R.click('#fmMenu .mchiudi'))
        # il riquadro «Si parte» (intorno all'ora di uscita si apre anche da solo) copre la mappa: finché è aperto non si ascolta
        await va_e_torna('riquadro «Si parte» davanti alla mappa',ev("document.getElementById('stato').click()"),ev("document.getElementById('popX').click()"))
        atteso(await R.evaluate("document.getElementById('pop').hidden"), 'il riquadro «Si parte» è di nuovo chiuso')
        await R.evaluate("document.activeElement&&document.activeElement.blur()")
        # la pagina scorsa fin sotto la mappa (si leggono gli orari delle fermate): la mappa non è più sullo schermo e non si ascolta; tornando su, sì
        await R.set_viewport_size({'width':390,'height':520}); await R.wait_for_timeout(400)
        RETT="(()=>{const r=document.querySelector('%s .fm-mappa').getBoundingClientRect();return [Math.round(r.top),Math.round(r.bottom),innerHeight]})()"%MV
        async def giu(): await R.evaluate("[...document.querySelectorAll('%s .vc-card')].pop().scrollIntoView({block:'end',behavior:'instant'})"%MV)
        async def su(): await R.evaluate("document.querySelector('%s .fm-mappa').scrollIntoView({block:'center',behavior:'instant'})"%MV)
        await su(); await R.wait_for_timeout(1300); await giu(); await R.wait_for_timeout(200); rt=await R.evaluate(RETT); atteso(rt[1]<=0, f'premessa: scorrendo in fondo la mappa esce dallo schermo: {rt}'); await su(); await R.wait_for_timeout(1300)
        await va_e_torna('pagina scorsa fin sotto la mappa',giu,su)
        await R.set_viewport_size({'width':390,'height':844}); await R.wait_for_timeout(400)
        # l'app di Marco lasciata sulla mappa e ripresa dopo più di cinque minuti torna a Oggi: lì la mappa non è in vista e non ci si collega nemmeno per un attimo
        n=F.n('APRE'); await R.evaluate(NASCOSTA); await R.evaluate(SALTO%360000); await R.evaluate(TORNATA); await R.wait_for_timeout(1500); sk=await R.evaluate(SOCK)
        atteso(not await R.evaluate("mvTabMuoviti()") and F.n('APRE')==n and all(x>=2 for x in sk), f'ripresa dopo sei minuti: l\'app torna a Oggi e non parte nessun collegamento ({F.n("APRE")-n})')
        await R.evaluate(TAB%'muoviti'); await R.wait_for_function(vicine(MV),timeout=15000); atteso(await aspetta(R,lambda:F.n('APRE')==n+1 and F.aperti()==1,2500) and await finche(R,mezzi(MV,"id.includes('/15/2801')")), 'tornando su «Muoviti» la mappa si ricollega')
        # ---- 9. un'altra zona: si vedono subito i mezzi di lì, sullo stesso collegamento e senza dire niente al server ----
        n=F.n('APRE'); i0=F.n('ISCRIVE'); F.pubblica('/20/9075',[45.12027,7.71072,261,None,28693059,0,1541]); F.pubblica('/SE1/9118',[45.12019,7.71079,354,None,28699600,1,1364]); F.pubblica('/15/2801',[45.0718,7.6864,45,20,1,0,5]); await R.wait_for_timeout(1300)
        prima=await R.evaluate(ora(MV,"id.includes('/15/2801')&&!id.includes('/20/9075')&&!id.includes('/SE1/9118')")); e0=len(F.ev)
        await R._c.set_geolocation({'latitude':45.1203,'longitude':7.7107}); await R.evaluate("document.querySelector('%s .vc-dove').click()"%MV)
        ok=await finche(R,mezzi(MV,"id.includes('/20/9075')&&id.includes('/SE1/9118')&&!id.includes('/15/2801')"),8000); await R.wait_for_timeout(1300)
        s=await R.evaluate(stato(MV)); dopo=set(attese([g['id'] for g in s['segni']])); m={g['id']:g for g in s['mezzi']}
        detti=[e for e in F.ev[e0:] if e[0]!='PING'] # il «ci sei?» di ogni mezzo minuto non dice niente
        atteso(prima and ok and {'20','SE1'}<=dopo and '15' not in dopo and F.n('APRE')==n and F.n('ISCRIVE')==i0 and F.n('LASCIA')==0 and not detti and set(m)=={'/20/9075','/SE1/9118'} and m['/SE1/9118']['testo']=='SE1' and all(g['vivo'] for g in m.values()),
            f'altra zona: i mezzi di lì si vedono subito (erano già noti), quelli di prima non si disegnano più; stesso collegamento e nessun messaggio al server ({detti})')
        # ---- 10. il server non lascia ascoltare; poi il server giù: si riprova sempre più di rado, e tornando sulla mappa subito ----
        F.rifiuta={'#'}; await R.evaluate(NASCOSTA); await R.wait_for_timeout(200); i0=F.n('ISCRIVE'); await R.evaluate(TORNATA)
        ok=await aspetta(R,lambda:F.n('ISCRIVE')==i0+1,2500); await R.wait_for_timeout(2500); d=await R.evaluate("FM_MEZZI.stato()")
        atteso(ok and d['diario']['rifiuti']==1 and d['mezzi']==0 and F.n('ISCRIVE')==i0+1 and all(t==['#'] for t in F.di('ISCRIVE')), f'il server rifiuta «tutte le linee»: niente mezzi, il rifiuto resta nel diario e non si ripiega sulle singole linee (direbbero la zona): {d["diario"]}')
        F.rifiuta=set(); F.modo='chiude'; await R.evaluate(NASCOSTA); await R.wait_for_timeout(200); n=F.n('APRE'); await R.evaluate(TORNATA); await R.wait_for_timeout(7000); k=F.n('APRE')-n
        atteso(k==2 and await R.evaluate("FM_MEZZI.stato().attesa")>=6000, f'server giù: in 7 secondi due tentativi (subito e dopo 3 secondi), il prossimo ancora più in là: {k}')
        # un server che accetta, manda le posizioni e poi chiude ogni volta: anche lì si riprova sempre più di rado (non ogni tre secondi)
        F.modo='dati-chiude'; await R.evaluate(NASCOSTA); await R.wait_for_timeout(200); n=F.n('APRE'); i0=F.n('ISCRIVE'); await R.evaluate(TORNATA); await R.wait_for_timeout(7000); k=F.n('APRE')-n
        atteso(k==2 and F.n('ISCRIVE')==i0+2 and await R.evaluate("FM_MEZZI.stato().attesa")>=6000, f'server che manda i dati e chiude: in 7 secondi due tentativi, il prossimo più in là: {k}')
        F.modo='ok'; await R.evaluate(NASCOSTA); await R.wait_for_timeout(200); await R.evaluate(TORNATA)
        atteso(await finche(R,mezzi(MV,"id.includes('/20/9075')&&id.includes('/SE1/9118')"),2500), 'server di nuovo su: uscendo e tornando sulla mappa i mezzi ricompaiono subito')
        # ---- 11. tutta la città insieme: 400 mezzi su 80 linee che si muovono tutti, cinque giri di fila ----
        F.pubblica('/20/9075',[45.12027,7.71072,261,None,28693059,0,1541]); F.pubblica('/SE1/9118',[45.12019,7.71079,354,None,28699600,1,1364])
        e0=len(eR); t0=await R.evaluate("performance.now()")
        for giro in range(5):
            for i in range(400): F.pubblica('/%s/%d'%(['20','SE1'][i%2] if i<40 else 'L%d'%(i%78), 7000+i),[45.118+(i%20)*0.0002+giro*0.00003,7.708+(i//20)*0.0003,(i*7)%360,10,1,0,5])
            await R.wait_for_timeout(350)
        ok=await finche(R,mezzi(MV,"m.length===42&&m.every(g=>g.vivo)"),4000); d=await R.evaluate("FM_MEZZI.stato()"); t1=await R.evaluate("performance.now()")
        atteso(ok and 402<=d['mezzi']<=406 and len(eR)==e0 and F.n('LASCIA')==0, f'2000 posizioni di fila ({t1-t0:.0f} ms): la pagina regge, ricorda {d["mezzi"]} mezzi e ne disegna 42, tutti pieni: quelli delle linee di qui')
        await R.evaluate("document.querySelector('%s .fm-mappa').scrollIntoView({block:'center',behavior:'instant'})"%MV); await R.wait_for_timeout(300); await R.screenshot(path=TMP+'/mezzi-tanti.png')
        # ---- 12. la fonte e il consumo sono scritti in Gestione; in Regia la prova dei mezzi dice com'è andata sulla mappa ----
        await R.evaluate("document.querySelector('.pgt [data-p=\"6\"]').click()"); await R.wait_for_timeout(700); t=await R.inner_text('#vic-gestione')
        atteso('ascolta da Muoversi a Torino le posizioni di tutte le linee della città: a quel server non arrivano né la tua posizione né le linee o la zona che guardi (vede solo, come ogni sito, l\'indirizzo internet del telefono). Consuma da 0,3 a 1 MB circa al minuto' in t and 'Posizioni dei mezzi sulla mappa: Muoversi a Torino' in t and await R.evaluate("!!document.querySelector('#vic-gestione a[href=\"https://www.muoversiatorino.it\"]')"), 'Gestione: che cosa arriva al server dei mezzi (niente posizione, niente linee), quanto consuma, e la fonte col collegamento')
        await R.click('#mvMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.wait_for_selector('[data-mezzi=prova]'); await R.wait_for_timeout(1300)
        atteso(F.aperti()==0, f'in Regia la mappa non è in vista: nessun collegamento aperto ({F.aperti()})')
        SALUTO=re.compile(rb'\x10.\x00\x04MQTT\x04\x02\x00\x3c\x00.web[0-9a-f]{0,10}',re.S); LECITI={b'\x82\x06\x00\x01\x00\x01#\x00',b'\xc0\x00',b'\xe0\x00'}
        strani_b=[x.hex() for x in F.grezzi if x not in LECITI and not SALUTO.fullmatch(x)]
        atteso(len(F.grezzi)>20 and not strani_b and all(t==['#'] for t in F.di('ISCRIVE')) and F.n('LASCIA')==0, f'dalla mappa al server sono arrivati solo quattro tipi di messaggio, sempre uguali (saluto con un nome a caso, «tutte le linee», «ci sei?», arrivederci): {len(F.grezzi)} in tutto, diversi {strani_b[:2]}')
        await R.evaluate("FM_MEZZI.durata=3000"); n=F.n('APRE'); await R.evaluate("document.querySelector('[data-mezzi=prova]').scrollIntoView()"); await R.click('[data-mezzi=prova]')
        await R.wait_for_function("()=>!document.querySelector('[data-mezzi=prova]').disabled&&!!document.querySelector('[data-esito]')",timeout=30000); t=await R.inner_text('[data-mezzi-esito]')
        atteso(re.search(r"Mezzi sulla mappa, da quando l'app è aperta: collegato \d+ volte su \d+; l'ultima volta, alle \d\d:\d\d, \d+ mezzi ascoltati in città, 42 sulle linee delle fermate in elenco; \d+ posizioni ricevute; il server ha rifiutato l'ascolto\.",t) is not None and F.n('APRE')==n+1,
            f'la prova in Regia riporta anche il diario dei mezzi sulla mappa: {t[-330:]!r}')
        atteso(re.search(r"Linea per linea: (\d+ linee su \d+ hanno almeno un mezzo; senza nessun dato di posizione adesso \d+: \S|tutte le \d+ linee che l'app conosce hanno almeno un mezzo)",t) is not None, f'la prova in Regia dice anche, linea per linea, quante linee mandano posizioni e quali no: {t[-420:]!r}')
        gg=await R.inner_text('[data-mezzi-giorni]'); scheda=await R.inner_text('[data-mezzi-scheda]')
        atteso(gg.startswith('🟢 oggi · ') and gg.count(' · ')==6 and sum(gg.count(x) for x in '🟢🔴⚪')==7 and 'Giorno per giorno' in scheda and '🟢 arrivano · 🔴 non arrivano · ⚪ mappa non aperta quel giorno' in scheda,
            f'in Regia la scheda dei mezzi dice giorno per giorno se le posizioni sono arrivate (sette giorni, oggi verde): {gg!r}')
        atteso(not eR, f'app di Marco: nessun errore: {eR[:3]}')
        # ---- 13. app personali: l'interruttore MEZZI_VIVI (sorgenti/family/app.html) dice se hanno già i mezzi sulla mappa ----
        P,eP=await entra(b,R,'a'); F2=Finto(); F2.mem.update({'/15/2801':[45.0716,7.6861,45,20,1,0,5],'/99/1':[45.0712,7.6850,0,0,1,0,5]}); await P.route_web_socket(MEZZI_FINTI,F2.su); await P.add_init_script(SPIA_WS)
        await P.reload(); await P.wait_for_timeout(1500); await P.evaluate(VIA); await P.evaluate("FM_MEZZI.assesto=1200"); await P.evaluate("apri('casa')"); await P.wait_for_timeout(600)
        accesi=await P.evaluate("MEZZI_VIVI"); print('app personali, mezzi sulla mappa:', 'accesi' if accesi else 'spenti')
        atteso(await P.evaluate("typeof FM_MEZZI==='object'&&typeof FM_MEZZI.segui==='function'") and F2.ev==[], 'app personali: mezzi.js è caricato e da Oggi non parte nessun collegamento')
        await P.evaluate("document.querySelector('#nav [data-k=trasporti]').click()"); await P.wait_for_function(vicine(FA),timeout=15000); await P.evaluate(VIA)
        if not accesi: # spenti: la mappa resta com'era, senza collegamenti
            await P.wait_for_timeout(2500); s=await P.evaluate(stato(FA))
            atteso(F2.ev==[] and s['mezzi']==[] and not (await P.evaluate(scritta(FA)))[0] and await P.evaluate("FM_MEZZI.stato()") is None and 'Muoversi a Torino' not in await P.inner_text('#main') and await P.evaluate(SOCK)==[], f'Family (spenti): mappa aperta con le fermate vicine, nessun collegamento e nessun mezzo ({F2.ev})')
            await P.evaluate("document.querySelector('.pgt [data-g=p]').click()"); await P.wait_for_timeout(700); t=await P.inner_text('[data-vic=gestione]')
            atteso('GTT S.p.A.' in t and 'Muoversi a Torino' not in t and F2.ev==[], 'Family (spenti): in Gestione non si parla dei mezzi sulla mappa')
        else: # accesi: come nell'app di Marco
            ok=await aspetta(P,lambda:F2.n('ISCRIVE')==1) and await finche(P,mezzi(FA,"m.length===1&&id[0]==='/15/2801'"))
            sc=await P.evaluate(scritta(FA))
            atteso(ok and F2.n('APRE')==1 and F2.di('ISCRIVE')==[['#']] and await P.evaluate(SOCK)==[1] and sc[0] and 'Muoversi a Torino' in sc[1], f'Family (accesi): un collegamento, «tutte le linee», sulla mappa il mezzo della linea di qui e la fonte scritta sotto ({F2.ev[:3]})')
            F2.pubblica('/15/2801',[45.0719,7.6866,45,20,1,0,5]); atteso(await finche(P,mezzi(FA,"di('/15/2801').vivo")), 'Family (accesi): con la posizione nuova il mezzo diventa pieno')
            atteso(await P.evaluate("document.querySelector('[data-mezzi-spia]')") is None and '🟢' not in sc[1], 'Family: il pallino della spia c\'è solo nell\'app di Marco')
            # l'avviso «nessun dato di posizione»: solo per le linee della fermata scelta che di solito girano (niente notturne, scolastiche, sostitutivi)
            DE={l[0]:l[2] or '' for l in DATI['linee']}; gira=lambda c:[l for l in nomi([c]) if l!='15' and not re.search('notturna|scolastico|speciale|sostitutivo',DE[l],re.I)]
            await P.wait_for_timeout(2300); av=await P.evaluate(senza(FA)); s=await P.evaluate(stato(FA)); buone=[x for x in s['segni'] if gira(x['id']) and 20<x['x']<s['w']-70 and 30<x['y']<s['h']-40]
            g=next((x for x in buone if len(gira(x['id']))<len([l for l in nomi([x['id']]) if l!='15'])),buone[0] if buone else None)
            atteso(av is not None and av[0] and g is not None, f"Family (accesi): senza una fermata scelta nessun avviso: {av}")
            if g:
                rc=await P.evaluate("(()=>{const r=document.querySelector('%s .fm-mappa canvas').getBoundingClientRect();return [r.left,r.top]})()"%FA); await P.touchscreen.tap(rc[0]+g['x'],rc[1]+g['y']); await P.wait_for_timeout(1700)
                scelta=await P.evaluate("(()=>{const c=document.querySelector('.vc-card.sel');return c?c.dataset.cod:null})()"); av=await P.evaluate(senza(FA)); sue=gira(scelta) if scelta else []
                atteso(bool(sue) and linee_senza(av)==sue[:5], f"Family (accesi): scelta la fermata {scelta} ({nomi([scelta]) if scelta else ''}), l'avviso dice le sue linee senza posizioni: {av}")
                if sue:
                    F2.pubblica('/%s/901'%tema(sue[0]),[45.0719,7.6860,0,10,1,1,5]); await P.wait_for_timeout(1500); av=await P.evaluate(senza(FA))
                    atteso(sue[0] not in linee_senza(av) and av[0]==(len(sue)==1), f"arrivata la posizione di un {sue[0]}, esce dall'avviso: {av}"); F2.pubblica('/%s/901'%tema(sue[0]),None)
                await P.evaluate("window.scrollTo(0,0)"); await P.wait_for_timeout(400)
            await P.evaluate("apri('casa')"); chiuso=await aspetta(P,lambda:F2.aperti()==0,2500); await P.wait_for_timeout(1300); n=F2.n('APRE')
            await P.evaluate("document.querySelector('#nav [data-k=trasporti]').click()"); await P.wait_for_function(vicine(FA),timeout=15000)
            atteso(chiuso and n==1 and await aspetta(P,lambda:F2.n('APRE')==2 and F2.aperti()==1,4000) and await finche(P,mezzi(FA,"id.includes('/15/2801')")), 'Family (accesi): uscendo da Trasporti il collegamento si chiude, rientrando si riapre')
            n=F2.n('APRE'); await P.evaluate("document.querySelector('.pgt [data-g=m]').click()"); chiuso=await aspetta(P,lambda:F2.aperti()==0,2500); sk=await P.evaluate(SOCK); await P.wait_for_timeout(1300); fermo=F2.n('APRE')==n
            await P.evaluate("document.querySelector('.pgt [data-g=v]').click()"); riaperto=await aspetta(P,lambda:F2.n('APRE')==n+1 and F2.aperti()==1,4000) and await finche(P,mezzi(FA,"id.includes('/15/2801')"))
            atteso(chiuso and len(sk)==n and all(x>=2 for x in sk) and fermo and riaperto, f'Family (accesi): sulla scheda Metro il collegamento si chiude davvero ({chiuso}, {sk}), tornando su «Cerca» si riapre ({riaperto})')
            # la mappa scorsa fin sotto la testata, che nelle app personali resta in alto: non si vede più, non si ascolta
            n=F2.n('APRE'); await P.evaluate("(()=>{const r=document.querySelector('%s .fm-mappa').getBoundingClientRect();window.scrollBy(0,r.bottom-40)})()"%FA); await P.wait_for_timeout(200)
            pos=await P.evaluate("[Math.round(document.querySelector('%s .fm-mappa').getBoundingClientRect().bottom),Math.round(document.querySelector('header').getBoundingClientRect().bottom)]"%FA)
            chiuso=await aspetta(P,lambda:F2.aperti()==0,2500); await P.evaluate("window.scrollTo(0,0)"); riaperto=await aspetta(P,lambda:F2.n('APRE')==n+1 and F2.aperti()==1,4000)
            atteso(0<pos[0]<pos[1] and chiuso and riaperto, f'Family (accesi): la mappa finita sotto la testata (il suo bordo a {pos[0]} px, la testata arriva a {pos[1]}) non si vede: collegamento chiuso ({chiuso}); tornando su si riapre ({riaperto})')
            n=F2.n('APRE'); await P.click('#menuBtn'); chiuso=await aspetta(P,lambda:F2.aperti()==0,2500); await P.click('#menu .mchiudi'); riaperto=await aspetta(P,lambda:F2.n('APRE')==n+1 and F2.aperti()==1,4000)
            atteso(chiuso and riaperto, f'Family (accesi): col menu aperto sopra la mappa il collegamento si chiude ({chiuso}), chiuso il menu si riapre ({riaperto})')
            await P.evaluate(NASCOSTA); atteso(await aspetta(P,lambda:F2.aperti()==0,400), 'Family (accesi): app in secondo piano, collegamento chiuso subito'); await P.evaluate(TORNATA); await P.wait_for_timeout(300)
            await P.evaluate("document.querySelector('.pgt [data-g=p]').click()"); await P.wait_for_timeout(700); t=await P.inner_text('[data-vic=gestione]')
            atteso('a quel server non arrivano né la tua posizione né le linee o la zona che guardi (vede solo, come ogni sito, l\'indirizzo internet del telefono). Consuma da 0,3 a 1 MB circa al minuto' in t and 'Posizioni dei mezzi sulla mappa: Muoversi a Torino' in t and await aspetta(P,lambda:F2.aperti()==0,2500), 'Family (accesi): in Gestione c\'è scritto che cosa arriva al server dei mezzi, il consumo e la fonte; lì il collegamento è chiuso')
            atteso(all(t==['#'] for t in F2.di('ISCRIVE')) and F2.n('LASCIA')==0, 'Family (accesi): al server non è mai arrivato il nome di una linea')
        atteso(not eP, f'app personale: nessun errore: {eP[:3]}')
        await b.close()
    print('errori',eR,eP); print('PROBLEMI:', FALLITI if FALLITI else 'nessuno')
asyncio.run(main())
