import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
CON_MESSAGGI = True # la prova usa la chat: Regia dà il modulo «Messaggi»
import asyncio, re
"""Testi scritti dalle persone mostrati come testo, mai come codice (19/12/2026). Chi scrive in chat, nelle idee, nel profilo,
in una cena o in un sondaggio un pezzo di HTML con dentro un comando non deve poter far eseguire niente sugli altri telefoni:
il testo si vede tale e quale. Si scrive dall'app di B e si guarda in B, in E e in Regia."""
VIA="document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove())"
X='<img src=x onerror="window.__xss=(window.__xss||0)+1"><svg onload="window.__xss=(window.__xss||0)+1">'
CONTA="(()=>({x:window.__xss||0,img:document.querySelectorAll('img[src=x],svg[onload]').length}))()"
async def guarda(p, chi, pagine):
    for k in pagine:
        await p.evaluate(f"(k)=>{{try{{apri(k)}}catch(e){{}}}}", k); await p.wait_for_timeout(700); await p.evaluate(VIA)
        r=await p.evaluate(CONTA); atteso(r=={'x':0,'img':0}, f'{chi}, pagina {k}: niente eseguito, niente elementi creati dal testo: {r}')
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx3(b)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        B,eB=await entra(b,R,'b'); E,eE=await entra(b,R,'e')
        await B.evaluate("""(X)=>{const d=new Date(Date.now()+3*864e5);d.setHours(20,0,0,0);
          FM.invia('ciao '+X); FM.richiesta('idea '+X); FM.profilo({stato:'st '+X, x:X});
          FM.proponi({k:'cena', q:d.toISOString().slice(0,16), d:'dove '+X, n:'nota '+X}); FM.sondaggio('domanda '+X, ['uno '+X,'due']);}""", X)
        await B.wait_for_timeout(500); await B.evaluate("FM.sync && FM.sync()"); await B.wait_for_timeout(2500)
        t=await B.evaluate("JSON.stringify(FM.mio())"); atteso('onerror' in t, 'i testi sono stati salvati com\'erano (il controllo è su come si mostrano)')
        await guarda(B, 'B', ['casa','messaggi','calendario','idee','impostazioni'])
        await E.evaluate("FM.sync && FM.sync()"); await E.wait_for_timeout(2500)
        await guarda(E, 'E', ['casa','messaggi','calendario'])
        vede=await E.evaluate("document.body.innerText.includes('onerror')") or await E.evaluate("(async()=>{apri('messaggi');await new Promise(r=>setTimeout(r,800));return document.body.innerText.includes('onerror')})()")
        atteso(vede, 'in E il messaggio di B si legge come testo, con i segni < e > visibili')
        await R.evaluate("FM.sync && FM.sync()"); await R.wait_for_timeout(2500)
        for sel in ['[data-k=richieste]','[data-k=messaggi]','[data-k=bacheca]','[data-k=calendario]']:
            try: await R.evaluate(f"(()=>{{const b=document.querySelector('#fmMenuBtn');b&&b.click();const v=document.querySelector('#fmMenuV {sel}');v&&v.click()}})()"); await R.wait_for_timeout(900)
            except Exception: pass
            r=await R.evaluate(CONTA); atteso(r=={'x':0,'img':0}, f'Regia, {sel}: niente eseguito: {r}')
        atteso(not eB and not eE and not eR, f'nessun errore: {eB} {eE} {eR}')
        await b.close()
asyncio.run(main())
