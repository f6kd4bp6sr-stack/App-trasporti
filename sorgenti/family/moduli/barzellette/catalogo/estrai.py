"""Barzellette: estrae le voci dai PDF delle raccolte (17/12/2026) in grezzo.json, una lista per raccolta: {n, t testo, s spiegazione, sez sezione}."""
import pdfplumber, re, json, sys
# uso: python3 estrai.py <cartella con i PDF> [chiavi…] → grezzo.json (qui accanto). I PDF non stanno nel repository.
# I file di testo con l'indice (pdftotext -layout) si creano da soli nella stessa cartella dei PDF.
import os, subprocess
UP=os.path.abspath(sys.argv[1])+'/' if len(sys.argv)>1 else './'
TX=UP
QUI=os.path.dirname(os.path.abspath(__file__))+'/'
def indice(txtfile):
    if not os.path.exists(TX+txtfile): subprocess.run(['pdftotext','-layout',UP+txtfile[:-4]+'.pdf',TX+txtfile],check=True)
    S=[]
    for r in open(TX+txtfile, encoding='utf-8'):
        m=re.match(r'^\s*(.+?)\s+—\s+n\.\s+(\d+)[–-](\d+)\s*$',r) or re.match(r'^\s*(\S.+?)\s{2,}\d+\s{2,}(\d+)[–-](\d+)\s*$',r)
        if m: S.append((m.group(1).strip(),int(m.group(2)),int(m.group(3))))
        m=re.match(r'^\s*(\S.+?)\s+—\s+(\d+) testi\s*$',r)
        if m: S.append((m.group(1).strip(),0,0))
    return S
def sezDi(S,n):
    for nome,a,b in S:
        if a<=n<=b: return nome
    return None
def righe(page):
    ws=sorted(page.extract_words(x_tolerance=1.5), key=lambda w:(w['top'],w['x0'])); out=[]; cur=[]; t0=None
    for w in ws:
        if t0 is None or w['top']-t0>3: 
            if cur: out.append(sorted(cur,key=lambda w:w['x0']))
            cur=[w]; t0=w['top']
        else: cur.append(w)
    if cur: out.append(sorted(cur,key=lambda w:w['x0']))
    return out
def tabella(path, S):
    nomi={s[0] for s in S}
    voci=[]; cur=None; atteso=1; conf=None
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            for ws in righe(page):
                txt=' '.join(w['text'] for w in ws).strip()
                if any(w['text']=='Spiegazione' for w in ws) and any(w['text'] in ('Barzelletta','Battuta') for w in ws): conf=[w for w in ws if w['text']=='Spiegazione'][0]['x0']-4; continue
                if conf is None: continue
                if txt in nomi or re.match(r'^Pagina \d+$',txt) or re.match(r'^(2\.000|1\.000|200) (barzellette|battute)|^Comici italiani contemporanei|^Barzellette, colmi e freddure',txt): continue
                left=[w for w in ws if w['x0']<conf]; right=[w for w in ws if w['x0']>=conf]
                lt=' '.join(w['text'] for w in left).strip(); rt=' '.join(w['text'] for w in right).strip()
                m=re.match(r'^(\d+)\.?(?:\s+(.*))?$',lt)
                if m and atteso<=int(m.group(1))<=atteso+3 and (m.group(2) or (left and left[0]['x0']<conf*0.2)):
                    n=int(m.group(1)); cur={'n':n,'t':m.group(2) or '','s':rt,'sez':sezDi(S,n)}; voci.append(cur); atteso=n+1; continue
                if cur is None: continue
                if lt: cur['t']+=' '+lt
                if rt: cur['s']+=' '+rt
    return voci
PIEDI=re.compile(r'(Antologia ripulita · testi distinti|(Antologia\s+)?(italiana\s+·\s+)?(2\.000\s+)?(testi\s+con\s+)?spiegazione\s+Pagina\s+\d+|Grande Antologia dell.Umorismo Italiano\s+Page \d+ of \d+|Antologia ripulita · testi distinti\s+Pagina \d+)\s*$')
def lista(path, S, spieg=None, libero=False):
    nomi={s[0] for s in S}
    voci=[]; cur=None; atteso=1; sez=None; inS=False
    with pdfplumber.open(path) as pdf:
        testo='\n'.join((p.extract_text() or '') for p in pdf.pages)
    for riga in testo.split('\n'):
        r=PIEDI.sub('',riga.strip()).strip()
        if not r or re.match(r'^Pagina \d+$',r): continue
        if r in nomi: sez=r; inS=False; continue
        mh=re.match(r'^\d\.\s+([A-ZÀ-Ü][A-ZÀ-Ü ,&\'’]+)$',r)
        if mh: sez=mh.group(1).title(); inS=False; continue
        m=re.match(r'^0?(\d+)\.\s+(.*)$',r)
        if m and (libero or atteso<=int(m.group(1))<=atteso+3) and m.group(2)[:1].isupper() or (m and m.group(2)[:1] in '«"“'):
            n=int(m.group(1)); cur={'n':len(voci)+1 if libero else n,'t':m.group(2),'s':'','sez':sez}; voci.append(cur); atteso=n+1; inS=False; continue
        if spieg and r.startswith(spieg):
            if cur: cur['s']=r[len(spieg):].strip(); inS=True
            continue
        if cur is None: continue
        if inS: cur['s']+=' '+r
        else: cur['t']+=' '+r
    return voci
F={'colmi1':('30461f78-Barzellette_colmi_e_freddure','T'),'colmi2':('f3a2c8c5-Barzellette_colmi_e_freddure_-_Volume_2','T'),
   'b2000':('1fb9a68b-barzellette-2000-con-spiegazioni','T'),'attori':('0b71c60b-barzellette-attori-comici-2000','T'),
   'contA':('e2e57ffa-comici-contemporanei-A-2000','T'),'contB':('b9105cb8-comici-contemporanei-B-1000','T'),
   'coll':('825504b3-Collezione_Barzellette_Italiane_Uniche_2','L'),'grande':('ed838ec7-Grande_Antologia_dell_Umorismo_Italiano','L'),
   'anto':('96739399-antologia_barzellette_verificata_senza_doppioni','L'),
   'proietti':('2c3727c5-200_battute_nello_stile_di_Gigi_Proietti','T')}
try: ris=json.load(open(QUI+'grezzo.json'))
except Exception: ris={}
for k,(f,t) in F.items():
    if len(sys.argv)>2 and k not in sys.argv[2:]: continue
    S=indice(f+'.txt')
    v=tabella(UP+f+'.pdf',S) if t=='T' else lista(UP+f+'.pdf',S,'Perché funziona:' if k=='anto' else None, libero=(k=='grande'))
    for x in v: x['t']=re.sub(r'\s+',' ',x['t']).strip(); x['s']=re.sub(r'\s+',' ',x['s']).strip()
    ris[k]=v; print(k,len(v),'sezioni',len(S),'ultimo',v[-1]['n'] if v else None, file=sys.stderr)
json.dump(ris,open(QUI+'grezzo.json','w'),ensure_ascii=False,indent=0)
