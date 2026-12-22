import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio, re, sys, json
"""Trasporti si apre sulla mappa della zona e cerca subito la posizione (22/12/2026), in Family e nell'app di Marco; in Regia «Prova posizioni mezzi».
La posizione esatta non si salva; resta solo la zona arrotondata. Il server dei mezzi qui è finto (MQTT vero, messaggi inventati)."""
VIA="document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove());document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"
MAPPA="(()=>{const m=[...document.querySelectorAll('.fm-mappa')].find(x=>x.offsetHeight);return m&&m._mappa?m._mappa.stato():null})()"
SPIA="""window.__geo=0;const g=navigator.geolocation.getCurrentPosition.bind(navigator.geolocation);Object.getPrototypeOf(navigator.geolocation).getCurrentPosition=function(a,b,c){window.__geo++;if(window.__nega)return setTimeout(()=>b({code:1}),50);return g(a,b,c)}"""
def pac(t,c):
    l=[];n=len(c)
    while True:
        x=n%128;n//=128
        l.append(x|128 if n else x)
        if not n: break
    return bytes([t,*l])+c
def msg(tema,j):
    a=tema.encode(); return pac(0x30,len(a).to_bytes(2,'big')+a+json.dumps(j).encode())
async def broker(p,M):
    visti=[]
    def su(ws):
        def m(d):
            d=d if isinstance(d,bytes) else d.encode('latin1'); visti.append(d[0])
            if d[0]==0x10:
                ws.send(pac(0x20,bytes([0,5 if M['modo']=='rifiuta' else 0])))
            elif d[0]==0x82:
                ws.send(pac(0x90,d[2:4]+b'\x00'))
                if M['modo']=='vuoto': return
                b=b''.join(msg(f'/{l}/{v}',[45.07+v/1e5,7.68,90,20,'x',0]) for l,v in [('10U',800),('10U',801),('4U',2801),('METRO',1)])+msg('/10U/800',[45.08,7.69,0,0])
                ws.send(b[:37]); ws.send(b[37:]) # un messaggio spezzato a metà
        ws.on_message(m)
    await p.route_web_socket(re.compile('mapi.5t'),su); return visti
async def main():
    global ctx
    ctx=ctx3
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx3(b); await R.add_init_script(SPIA); M={'modo':'ok'}; v=await broker(R,M); await R.route('https://percorsieorari.gtt.to.it/**',lambda x:x.abort())
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(900); await R.evaluate(VIA)
        NAV="[...document.querySelectorAll('nav button')].find(x=>/%s/.test(x.textContent)).click()"
        await R.evaluate(NAV%'Oggi'); await R.wait_for_timeout(500)
        await R.evaluate(NAV%'Muoviti'); await R.wait_for_timeout(3500); await R.evaluate(VIA)
        s=await R.evaluate(MAPPA)
        atteso(s and s['pronta'] and await R.evaluate("document.querySelector('.pgt[aria-selected=true],.pgt [aria-selected=true]')?.textContent.includes('Cerca')"), 'app di Marco: «Muoviti» si apre sulla mappa')
        atteso(await R.evaluate('__geo')==1 and s['segni'], f"la posizione si chiede da sola, una volta sola, e compaiono le fermate vicine ({len(s['segni']) if s else 0})")
        atteso(await R.evaluate("Object.keys(localStorage).filter(k=>/45\\.071\\d|7\\.685\\d/.test(localStorage[k])).length")==0 and await R.evaluate("Object.keys(localStorage).some(k=>/vicino-zona/.test(k)&&localStorage[k]==='[45.07,7.69]')"), 'non si salva la posizione esatta, solo la zona arrotondata')
        await R.screenshot(path=TMP+'/mp-marco.png')
        # la linea resta a un tocco e tornare su Muoviti già aperto non sposta
        await R.evaluate("document.querySelectorAll('.pgt button,button.pgt')[0].click()"); await R.wait_for_timeout(900); await R.evaluate(NAV%'Muoviti'); await R.wait_for_timeout(500)
        atteso(await R.evaluate("localStorage.getItem('mv-pagina')??[...Object.keys(localStorage)].filter(k=>/pagina$/.test(k)).map(k=>localStorage[k])[0]")=='0', 'chi è già in Muoviti resta sulla linea scelta')
        await R.click('#fmMenuBtn') if await R.is_visible('#fmMenuBtn') else await R.click('#mvMenuBtn')
        await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        # ---- prova posizioni mezzi ----
        for modo,vuole in (('ok',r'Funziona: 4 mezzi di 3 linee'),('rifiuta',r'Non arrivano posizioni: collegamento rifiutato'),('vuoto',r'Non arrivano posizioni')):
            M['modo']=modo; await R.evaluate("document.querySelector('[data-mezzi=prova]').scrollIntoView()"); await R.click('[data-mezzi=prova]')
            await R.wait_for_function("v=>new RegExp(v).test(document.querySelector('[data-esito]')?.textContent||'')",arg=vuole,timeout=30000)
            t=await R.inner_text('[data-mezzi-esito]'); atteso(re.search(vuole,t) is not None and v[0]==0x10, f'prova mezzi, server «{modo}»: {t[:90]!r}')
            if modo=='ok': await R.screenshot(path=TMP+'/mp-mezzi.png')
        # ---- Family ----
        P,eP=await entra(b,R,'a'); await P.add_init_script(SPIA); await P.reload(); await P.wait_for_timeout(1500); await P.evaluate(VIA); await P.evaluate("apri('casa')")
        await P.evaluate("document.querySelector('#nav [data-k=trasporti]').click()"); await P.wait_for_timeout(3500); await P.evaluate(VIA); s=await P.evaluate(MAPPA)
        atteso(s and s['pronta'] and s['segni'] and await P.evaluate('__geo')>=1, 'Family: Trasporti si apre sulla mappa con le fermate vicine')
        await P.screenshot(path=TMP+'/mp-family.png')
        await P.evaluate("[...document.querySelectorAll('[data-a=mappa]')].find(x=>x.offsetHeight).click()"); await P.wait_for_timeout(300); await P.reload(); await P.wait_for_timeout(1500); await P.evaluate(VIA)
        atteso(await P.evaluate(MAPPA) is None, 'se chiudo la mappa resta chiusa'); await P.evaluate("[...document.querySelectorAll('[data-a=mappa]')].find(x=>x.offsetHeight)?.click()")
        # ---- posizione negata: ultima zona, messaggio, nessuna richiesta a ripetizione ----
        await P.add_init_script("window.__nega=true"); await P.reload(); await P.wait_for_timeout(800); await P.evaluate(VIA)
        await P.evaluate("document.querySelector('#nav [data-k=casa]').click()"); await P.wait_for_timeout(300); await P.evaluate("document.querySelector('#nav [data-k=trasporti]').click()"); await P.wait_for_timeout(2000)
        n=await P.evaluate('__geo')
        for _ in range(2): await P.evaluate("document.querySelector('#nav [data-k=casa]').click()"); await P.wait_for_timeout(200); await P.evaluate("document.querySelector('#nav [data-k=trasporti]').click()"); await P.wait_for_timeout(700)
        tx=await P.evaluate("document.querySelector('#vic-fermate,.pager,main')?document.body.innerText:''"); s=await P.evaluate(MAPPA)
        atteso(s and s['pronta'] and s['ultimo']['altre']>=3 and "ultima zona vista" in tx and 'Trova le fermate vicine' in tx and await P.evaluate('__geo')==n, f'posizione negata: mappa sull\'ultima zona con le sue fermate, il tasto resta, non si richiede da sola ({n})')
        await P.screenshot(path=TMP+'/mp-negata.png')
        atteso(not eR and not eP, f'nessun errore: {eR[:2]} {eP[:2]}'); await b.close()
asyncio.run(main())
if FALLITI: sys.exit(1)
