# Uso: python3 sorgenti/prove/analisi_regia.py   (con il server delle prove acceso: python3 -m http.server 8766 dalla radice)
# Non è una prova (non finisce in _t.py): è uno strumento per cercare difetti, come analisi.py ma per la Regia (Family dentro Muoviti).
# Crea una famiglia finta con dati veri (messaggi, check-in, idee, appuntamenti), poi apre ogni voce del menu ☰ e ogni linguetta
# di Regia a quattro larghezze, in chiaro e in scuro, e raccoglie: errori in pagina e in console, richieste fallite, CSP,
# impaginazione, testo tagliato, tasti piccoli o senza nome, immagini rotte, id doppi, poco contrasto, tempi lenti. Non cambia niente.
import os, sys, asyncio, json, re, pathlib, collections, time
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
CON_MESSAGGI = True # la prova usa la chat: Regia dà il modulo «Messaggi»
VIA="document.querySelectorAll('.benv,.fm-festa,.fm-busta,#pop').forEach(x=>x.hidden=true)"
NOMI={'a':'Anna','b':'Bice','c':'Carlo','d':'Dario','e':'Elena','f':'Franco'}
ZONA="#fmRegia *,#fmMenu .pann *"
CHKR=CHK.replace("'main *,#fmDis,nav *,header *'","'"+ZONA+",nav *'")
PICCOLI="""(()=>{const out=[];document.querySelectorAll('#fmRegia button,#fmRegia a,#fmRegia input:not([type=hidden]),#fmRegia select,#fmTab button,#fmMenu .pann button').forEach(e=>{const r=e.getBoundingClientRect();if(r.width<=0||r.height<=0||e.closest('[hidden]'))return;
 if(e.closest('p,li,small,label,.mut')&&e.tagName==='A')return; if(r.height<30||r.width<30)out.push(e.tagName.toLowerCase()+(e.id?'#'+e.id:'')+'.'+String(e.className||'').split(' ')[0]+' '+Math.round(r.width)+'x'+Math.round(r.height)+' «'+(e.innerText||e.value||e.getAttribute('aria-label')||'').replace(/\\s+/g,' ').trim().slice(0,30)+'»')});return out})()"""
SENZA_NOME="""(()=>[...document.querySelectorAll('#fmRegia button,#fmTab button,#fmMenu .pann button,#fmRegia a')].filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&!(e.innerText||'').trim()&&!e.getAttribute('aria-label')&&!e.getAttribute('title')}).map(e=>e.outerHTML.slice(0,90)))()"""
IMG="""(()=>[...document.images].filter(i=>i.complete&&i.naturalWidth===0&&i.getBoundingClientRect().width>0).map(i=>(i.currentSrc||i.src).slice(0,80)))()"""
IDS="""(()=>{const c={};document.querySelectorAll('[id]').forEach(e=>{c[e.id]=(c[e.id]||0)+1});return Object.keys(c).filter(k=>c[k]>1&&k)})()"""
CONTRASTO="""(()=>{const rgb=c=>(c.match(/[\\d.]+/g)||[0,0,0]).map(Number);const L=c=>{const m=rgb(c).slice(0,3).map(v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)});return .2126*m[0]+.7152*m[1]+.0722*m[2]};
 const fondo=e=>{for(let p=e;p;p=p.parentElement){const s=getComputedStyle(p);const a=rgb(s.backgroundColor);if(s.backgroundImage!=='none')return null;if(a.length<4||a[3]>.6)return s.backgroundColor}return document.documentElement.classList.contains('scuro')?'rgb(0,0,0)':'rgb(255,255,255)'};
 const out=[];document.querySelectorAll('#fmRegia p,#fmRegia h2,#fmRegia h3,#fmRegia b,#fmRegia small,#fmRegia button,#fmRegia span,#fmRegia label,#fmTab button').forEach(e=>{const r=e.getBoundingClientRect();if(r.width<=0||r.height<=0||!(e.innerText||'').trim()||e.closest('[hidden]'))return;
  if([...e.childNodes].every(n=>n.nodeType!==3||!n.textContent.trim()))return;const s=getComputedStyle(e);if(+s.opacity<.5)return;const f=fondo(e);if(!f)return;const a=L(s.color),b=L(f),k=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);
  const grande=parseFloat(s.fontSize)>=18.5||(parseFloat(s.fontSize)>=14&&+s.fontWeight>=700);if(k<(grande?3:4.5))out.push(e.tagName.toLowerCase()+'.'+String(e.className||'').split(' ')[0]+' '+k.toFixed(1)+':1 «'+e.innerText.replace(/\\s+/g,' ').trim().slice(0,28)+'»')});return out.slice(0,12)})()"""
TROVATI=collections.defaultdict(list)
def nota(dove, cosa, det=''): TROVATI[(cosa, str(det)[:200])].append(dove)
async def guarda(X, dove, larghezze=(320,375,393,430)):
    for w in larghezze:
        await X.set_viewport_size({'width':w,'height':760}); await X.wait_for_timeout(200); await X.evaluate(VIA)
        for x in await X.evaluate(CHKR): nota(f'{dove}@{w}', 'impaginazione', x)
    await X.set_viewport_size({'width':390,'height':844}); await X.wait_for_timeout(150)
    for x in await X.evaluate(PICCOLI): nota(dove, 'tasto piccolo', x)
    for x in await X.evaluate(SENZA_NOME): nota(dove, 'tasto senza nome', x)
    for x in await X.evaluate(IMG): nota(dove, 'immagine rotta', x)
    for x in await X.evaluate(IDS): nota(dove, 'id doppio', x)
    for x in await X.evaluate(CONTRASTO): nota(dove, 'poco contrasto', re.sub(r'«[^»]*»','',x))
async def menu(R):
    if await R.evaluate("document.getElementById('fmRegia').hidden"): await R.evaluate("document.querySelector('#fmTab button[data-t=oggi]').click()"); await R.wait_for_timeout(500)
    await R.evaluate("document.getElementById('fmMenuBtn').click()")
async def voci(R):
    await menu(R); await R.wait_for_timeout(300)
    v=await R.evaluate("[...document.querySelectorAll('#fmMenuV button[data-t]')].map(b=>[b.dataset.t,b.dataset.k||'',b.dataset.mod||'',b.innerText.replace(/\\s+/g,' ').trim()])")
    await R.evaluate("document.querySelector('#fmMenu .mchiudi').click()"); await R.wait_for_timeout(250); return v
async def vai(R, t, k, mod=''):
    await menu(R); await R.wait_for_timeout(250)
    sel=f'#fmMenuV button[data-t="{t}"][data-k="{k}"]'+(f'[data-mod="{mod}"]' if mod else '')
    t0=time.time(); await R.evaluate("(s)=>document.querySelector(s).click()", sel); await R.wait_for_timeout(1300); await R.evaluate(VIA)
    return time.time()-t0
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch()
        R,eR=await ctx3(b)
        cons=[]; R.on('console', lambda m: cons.append((m.type, m.text[:220])) if m.type in ('error','warning') else None)
        R.on('requestfailed', lambda r: nota('rete','richiesta fallita', r.url.split('?')[0][-70:]) if 'localhost' in r.url else None)
        R.on('response', lambda r: nota('rete',f'risposta {r.status}', r.url.split('?')[0][-70:]) if r.status>=400 and 'localhost' in r.url else None)
        await R.add_init_script("window._csp=[];document.addEventListener('securitypolicyviolation',e=>window._csp.push((e.blockedURI||'')+' | '+e.violatedDirective+' | '+(e.sourceFile||'').slice(-40)+':'+e.lineNumber))")
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(900); await R.evaluate(VIA)
        # Regia prima di creare lo spazio
        for t,k,mod,lab in await voci(R):
            try: await vai(R,t,k,mod); await guarda(R, 'senza spazio/'+lab, (320,393))
            except Exception as ex: nota('senza spazio/'+lab, 'la pagina non si apre', str(ex).split('\n')[0][:160])
        await menu(R); await R.wait_for_timeout(300); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        for k,n in NOMI.items(): await R.fill(f'[data-nome={k}]',n)
        await R.wait_for_timeout(1200); await R.evaluate("FM.sync()"); await R.wait_for_timeout(1500)
        # tre membri con un po' di vita: messaggi, check-in, idee, un appuntamento
        global ctx
        ctx=ctx3
        for k in 'adb':
            X,e=await entra(b,R,k)
            await X.evaluate(f"FM.invia('Ciao da {NOMI[k]}, ci vediamo a cena? Porto il pane e qualcosa di dolce per tutti quanti 🍰')")
            await X.wait_for_timeout(5200)
            await X.evaluate(f"FM.richiesta('Vorrei una pagina con le ricette della nonna, con le foto e la lista della spesa che si riempie da sola ({NOMI[k]})')")
            await X.evaluate("FM.sync()"); await X.wait_for_timeout(1500)
            for x in e: nota('membro '+k,'errore in pagina (membro)', x)
            await X.close()
        await R.evaluate("FM.invia('Ciao a tutti, stasera pizza!')"); await R.evaluate("FM.sync()"); await R.wait_for_timeout(2500)
        await R.reload(); await R.wait_for_timeout(2500); await R.evaluate(VIA)
        V=await voci(R); print('voci del menu:', [x[3] for x in V], flush=True)
        lenti=[]
        for tema in ('chiaro','scuro'):
            await R.evaluate("(t)=>{mvTema.imposta(t)}", tema); await R.wait_for_timeout(400)
            for t,k,mod,lab in V:
                dove=f'{lab}' + ('' if tema=='chiaro' else ' (scuro)')
                try:
                    s=await vai(R,t,k,mod)
                    if t=='muoviti': await guarda(R, dove, (320,393)); continue
                    await guarda(R, dove, (320,375,393,430) if tema=='chiaro' else (393,))
                    # le linguette della pagina (in Regia: Bacheca, Calendario di tutti, Richieste…)
                    ch=await R.evaluate("[...document.querySelectorAll('#fmChips button')].map(b=>[b.dataset.k,b.innerText.replace(/\\s+/g,' ').trim()])")
                    for ck,cl in ch:
                        if ck==k: continue
                        t0=time.time(); await R.evaluate("(k)=>document.querySelector('#fmChips button[data-k=\"'+k+'\"]').click()", ck); await R.wait_for_timeout(1300); await R.evaluate(VIA)
                        if tema=='chiaro':
                            n=await R.evaluate("document.querySelectorAll('#fmCorpo *').length"); lenti.append((lab+' › '+cl, n))
                        await guarda(R, f'{lab} › {cl}' + ('' if tema=='chiaro' else ' (scuro)'), (320,393) if tema=='chiaro' else (393,))
                        # tutti i riquadri «apri e chiudi» aperti
                        nd=await R.evaluate("(()=>{const d=[...document.querySelectorAll('#fmRegia details:not([open])')];d.forEach(x=>x.open=true);return d.length})()")
                        if nd and tema=='chiaro': await R.wait_for_timeout(250); await guarda(R, f'{lab} › {cl} + aperti', (320,))
                        if not await R.evaluate("document.querySelector('#fmCorpo') && document.querySelector('#fmCorpo').innerText.trim().length>0"): nota(f'{lab} › {cl}','pagina vuota')
                except Exception as ex:
                    nota(dove, 'la pagina non si apre', str(ex).split('\n')[0][:160])
        await R.evaluate("mvTema.imposta('')")
        for t,x in cons: nota('console', 'console '+t, x)
        for x in eR: nota('pagina','errore in pagina', x)
        for x in await R.evaluate("window._csp||[]"): nota('csp','violazione CSP', x)
        print('\nelementi per pagina (le più pesanti):', sorted(lenti, key=lambda x:-x[1])[:6])
        await b.close()
    print('\n==== TROVATO ====')
    per=collections.defaultdict(list)
    for (cosa,det),dove in TROVATI.items(): per[cosa].append((det,dove))
    for cosa,l in sorted(per.items()):
        print(f'\n## {cosa}: {len(l)} voci')
        for det,dove in sorted(l, key=lambda x:-len(x[1]))[:30]: print(f'  - {det}  [{len(dove)}× es. {", ".join(sorted(set(dove))[:4])}]')
    if not TROVATI: print('niente')
asyncio.run(main())
