"""Pezzi comuni delle prove dei mezzi in movimento (mezzi_mappa_t, mezzi_blindati_t, mappa_grande_t). Non è una prova (non finisce per _t).
Il server finto è fatto come quello vero di Muoversi a Torino (MQTT dentro un WebSocket). Va caricato dopo base.py."""
import asyncio, re, json, pathlib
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
def scritta(dove): return "(()=>{const e=document.querySelector('%s .vc-mezzi');return e?[!e.hidden&&e.offsetHeight>0&&getComputedStyle(e).visibility!=='hidden',e.textContent]:[false,'']})()"%dove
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
# l'elenco intero delle linee, come lo chiede l'app se il server non dà «tutte le linee» insieme: per nome, in ordine, trenta alla volta. È lo stesso per tutti
ELENCO=(lambda t:[t[i:i+30] for i in range(0,len(t),30)])(sorted({'/'+tema(l[0])+'/#' for l in DATI['linee'] if l[1]!='metro'}))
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
# un dito vero sullo schermo (gli eventi del tocco, come li manda il telefono): da x,y, spostandosi di dx,dy
_CDP = {}
async def cdp(P):
    if id(P) not in _CDP: _CDP[id(P)] = await P.context.new_cdp_session(P)
    return _CDP[id(P)]
async def dito(P, x, y, dx, dy, passi=8):
    s = await cdp(P); await s.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]})
    for k in range(1, passi + 1): await s.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x + dx * k / passi, 'y': y + dy * k / passi}]}); await P.wait_for_timeout(16)
    await s.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); await P.wait_for_timeout(500)
