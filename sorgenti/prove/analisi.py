# Uso: python3 sorgenti/prove/analisi.py [lettere, es. abcdef]   (con il server delle prove acceso: python3 -m http.server 8766 dalla radice)
# Non è una prova (non finisce in _t.py): è uno strumento per cercare difetti.
# Analisi delle cinque app personali (a…e): errori in pagina e in console, richieste fallite, CSP, impaginazione a quattro larghezze,
# tema scuro, tasti piccoli, immagini rotte, id doppi, file mancanti. Non cambia niente: stampa quello che trova.
import os, sys, asyncio, json, re, pathlib, collections
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
RAD=pathlib.Path(__file__).resolve().parents[2]
VIA="document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove())"
NOMI={'a':'Anna','b':'Bice','c':'Carlo','d':'Dario','e':'Elena','f':'Franco'}
PICCOLI="""(()=>{const out=[];document.querySelectorAll('main button,main a,main input:not([type=hidden]),main select,nav button,header button').forEach(e=>{const r=e.getBoundingClientRect();if(r.width<=0||r.height<=0||e.closest('[hidden]'))return;const s=getComputedStyle(e);if(s.visibility==='hidden'||s.display==='none')return;
 if(e.closest('p,li,small,label,.mut')&&e.tagName==='A')return; if(r.height<30||r.width<30)out.push(e.tagName.toLowerCase()+(e.id?'#'+e.id:'')+'.'+String(e.className||'').split(' ')[0]+' '+Math.round(r.width)+'x'+Math.round(r.height)+' «'+(e.innerText||e.getAttribute('aria-label')||e.value||'').trim().slice(0,22)+'»')});return [...new Set(out)].slice(0,12)})()"""
SENZA_NOME="""(()=>[...document.querySelectorAll('main button,nav button,header button,main a')].filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&!(e.innerText||'').trim()&&!e.getAttribute('aria-label')&&!e.getAttribute('title')&&!e.querySelector('img[alt]:not([alt=""])')}).map(e=>e.outerHTML.slice(0,90)).slice(0,8))()"""
IMG="""(()=>[...document.images].filter(i=>i.complete&&i.naturalWidth===0&&i.getBoundingClientRect().width>0).map(i=>(i.currentSrc||i.src).slice(0,80)))()"""
IDS="""(()=>{const c={};document.querySelectorAll('[id]').forEach(e=>{c[e.id]=(c[e.id]||0)+1});return Object.keys(c).filter(k=>c[k]>1&&k)})()"""
TROVATI=collections.defaultdict(list)
def nota(app, dove, cosa, det=''):
    TROVATI[(cosa, str(det)[:200])].append(app+':'+dove)
async def guarda(X, app, dove, larghezze=(320,375,393,430)):
    for w in larghezze:
        await X.set_viewport_size({'width':w,'height':760}); await X.wait_for_timeout(180); await X.evaluate(VIA)
        p=await X.evaluate(CHK)
        for x in p: nota(app, f'{dove}@{w}', 'impaginazione', x)
    await X.set_viewport_size({'width':390,'height':844}); await X.wait_for_timeout(120)
    for x in await X.evaluate(PICCOLI): nota(app, dove, 'tasto piccolo', x)
    for x in await X.evaluate(SENZA_NOME): nota(app, dove, 'tasto senza nome', x)
    for x in await X.evaluate(IMG): nota(app, dove, 'immagine rotta', x)
    for x in await X.evaluate(IDS): nota(app, dove, 'id doppio', x)
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch()
        R,eR=await ctx3(b); await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        for k,n in NOMI.items(): await R.fill(f'[data-nome={k}]',n)
        await R.wait_for_timeout(1200); await R.evaluate("FM.sync()"); await R.wait_for_timeout(1500)
        global ctx
        ctx=ctx3
        for k in (sys.argv[1] if len(sys.argv)>1 else 'abcdef'):
            X,e=await entra(b,R,k)
            cons=[]; X.on('console', lambda m, cons=cons: cons.append((m.type, m.text[:220])) if m.type in ('error','warning') else None)
            X.on('requestfailed', lambda r, k=k: nota(k,'rete','richiesta fallita', r.url.split('?')[0][-70:]) if 'localhost' in r.url else None)
            X.on('response', lambda r, k=k: nota(k,'rete',f'risposta {r.status}', r.url.split('?')[0][-70:]) if r.status>=400 and 'localhost' in r.url else None)
            await X.add_init_script("window._csp=[];document.addEventListener('securitypolicyviolation',e=>window._csp.push((e.blockedURI||'')+' | '+e.violatedDirective+' | '+(e.sourceFile||'').slice(-40)+':'+e.lineNumber))")
            await X.reload(); await X.wait_for_timeout(2500); await X.evaluate(VIA)
            chiavi=await X.evaluate("[...new Set(Object.keys(PAGINE).concat(Object.keys(vociMenu())))]")
            print(k, 'pagine:', chiavi, flush=True)
            for pg in chiavi:
                try:
                    await X.evaluate("(k)=>apri(k)", pg); await X.wait_for_timeout(1100); await X.evaluate(VIA)
                    ora=await X.evaluate("pagina")
                    await guarda(X, k, pg)
                    # ogni scheda dei mezzi
                    if pg=='trasporti':
                        n=await X.locator('.pgt button').count()
                        for i in range(n):
                            et=await X.evaluate("(i)=>{const b=document.querySelectorAll('.pgt button')[i];b.click();return b.innerText.replace(/\\s+/g,' ').trim()}", i); await X.wait_for_timeout(900)
                            await guarda(X, k, 'trasporti/'+et, (320,393))
                    # ogni ampliamento della sezione
                    ids=await X.evaluate("(k)=>{try{return (FM.SEZIONI&&FM.SEZIONI[k])?FM.idsSezione(k):[]}catch(e){return []}}", pg)
                    for idm in ids:
                        await X.evaluate("([k,i])=>apriAmpliamento(k,i)", [pg,idm]); await X.wait_for_timeout(1400); await X.evaluate(VIA)
                        await guarda(X, k, f'{pg}/{idm}', (320,393))
                        await X.evaluate("FM.chiudiSezione&&FM.chiudiSezione()")
                    # i riquadri «apri e chiudi» della pagina, tutti aperti
                    await X.evaluate("(k)=>apri(k)", pg); await X.wait_for_timeout(500)
                    nd=await X.evaluate("(()=>{const d=[...document.querySelectorAll('main details:not([open])')];d.forEach(x=>x.open=true);return d.length})()")
                    if nd: await X.wait_for_timeout(250); await guarda(X, k, pg+'+aperti', (320,))
                except Exception as ex:
                    nota(k, pg, 'la pagina non si apre', str(ex).split('\n')[0][:160])
            # tema scuro
            await X.emulate_media(color_scheme='dark')
            for pg in chiavi[:6]:
                await X.evaluate("(k)=>apri(k)", pg); await X.wait_for_timeout(600); await X.evaluate(VIA)
                for x in await X.evaluate(CHK): nota(k, pg+'@scuro', 'impaginazione', x)
                # testo scuro su fondo scuro: il colore del testo principale deve staccare dal fondo
                c=await X.evaluate("(()=>{const lum=c=>{const m=c.match(/[\\d.]+/g).map(Number);return (0.2126*m[0]+0.7152*m[1]+0.0722*m[2])/255};const out=[];document.querySelectorAll('main p,main h3,main b,main button,main span').forEach(e=>{const r=e.getBoundingClientRect();if(r.width<=0||!(e.innerText||'').trim())return;const s=getComputedStyle(e);let bg=null,p=e;while(p&&p!==document.documentElement){const b=getComputedStyle(p).backgroundColor;if(b&&!/rgba\\(0, 0, 0, 0\\)|transparent/.test(b)&&!/color-mix|gradient/.test(b)){bg=b;break}p=p.parentElement}if(!bg)return;if(/rgba\\(.*, 0?\\.\\d+\\)/.test(bg))return;const d=Math.abs(lum(s.color)-lum(bg));if(d<0.22)out.push((e.className||e.tagName)+' «'+e.innerText.trim().slice(0,18)+'» '+s.color+' su '+bg)});return [...new Set(out)].slice(0,6)})()")
                for x in c: nota(k, pg+'@scuro', 'poco contrasto', re.sub(r'«[^»]*»','',x))
            await X.emulate_media(color_scheme='light')
            for t,x in cons: nota(k,'console', 'console '+t, x)
            for x in e: nota(k,'pagina','errore in pagina', x)
            for x in await X.evaluate("window._csp||[]"): nota(k,'csp','violazione CSP', x)
            await X.close()
        await b.close()
    # ---- controlli sui file pubblicati ----
    for k in 'abcdef':
        d=RAD/'family'/k
        sw=(d/'sw.js').read_text(encoding='utf-8'); m=re.search(r"const FILES = \[(.*?)\];", sw, re.S)
        for f in re.findall(r"'([^']+)'", m.group(1)) if m else []:
            if f in('./',): continue
            if not (d/f).resolve().exists(): nota(k,'sw.js','file della cache che manca', f)
        h=(d/'index.html').read_text(encoding='utf-8')
        for f in re.findall(r'<script src="([^"?]+)', h)+re.findall(r'<link[^>]+href="([^"?]+)', h):
            if f.startswith('http'): continue
            if not (d/f).resolve().exists(): nota(k,'index.html','file collegato che manca', f)
    print('\n==== TROVATO ====')
    per=collections.defaultdict(list)
    for (cosa,det),dove in TROVATI.items(): per[cosa].append((det,dove))
    for cosa,l in sorted(per.items()):
        print(f'\n## {cosa}: {len(l)} voci')
        for det,dove in sorted(l, key=lambda x:-len(x[1]))[:25]: print(f'  - {det}  [{len(dove)}× es. {", ".join(sorted(set(dove))[:4])}]')
    if not TROVATI: print('niente')
asyncio.run(main())
