import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
CON_MESSAGGI = True # la prova usa la chat: Regia dà il modulo «Messaggi»
import asyncio, re, sys, json, pathlib, subprocess, shutil, threading, http.server
"""Passaggio di versione (23/12/2026): i telefoni hanno la versione pubblicata, con i loro dati, e ricevono quella nuova da soli.
Qui si costruisce la versione pubblicata (origin/main) in una cartella a parte e la si usa come su un telefono vero: lo spazio di famiglia,
una linea con le sue fermate, una fermata preferita, un messaggio, la pagina dei mezzi ricordata. Poi il sito passa alla versione nuova:
l'app personale, rimasta aperta, deve accorgersene e ricaricarsi da sola; quella di Marco si riapre. Si controlla che non ci siano errori,
che nessun dato salvato sul telefono sparisca, che Trasporti funzioni, e che l'app personale si apra anche senza rete, chiusa e riaperta.
L'app di Marco in locale non ha la copia per l'uso senza rete (si registra solo in https): lì si prova la riapertura con la rete.
Se la versione pubblicata non si può costruire (manca git, o origin/main) la prova lo dice e non controlla niente.
Per partire da un'altra versione (per esempio quella di due pubblicazioni fa, per chi non ha aperto l'app nel frattempo): PROVA_DA=<commit>."""
RAD=pathlib.Path(__file__).resolve().parents[2]; VECCHIA=pathlib.Path(TMP)/'vecchia'; PORTA=8767; U=f'http://localhost:{PORTA}'
VIA="document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove());document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"
SNAP="Object.fromEntries(Object.keys(localStorage).map(k=>[k,localStorage.getItem(k)]))"
VICINE="()=>document.querySelectorAll('.vc-card').length>=2"
class Sito(http.server.SimpleHTTPRequestHandler):
    """lo stesso indirizzo serve prima la versione pubblicata, poi quella nuova: come GitHub dopo una pubblicazione"""
    dove='.'
    def translate_path(self, path): self.directory=Sito.dove; return super().translate_path(path)
    def log_message(self, *a): pass
def costruisci_pubblicata():
    g=subprocess.run(['git','-C',str(RAD),'rev-parse','--verify','-q',(os.environ.get('PROVA_DA') or 'origin/main')+'^{commit}'],capture_output=True,text=True)
    base=g.stdout.strip()
    if g.returncode or not base: return None
    shutil.rmtree(VECCHIA,ignore_errors=True); VECCHIA.mkdir(parents=True)
    a=subprocess.Popen(['git','-C',str(RAD),'archive',base],stdout=subprocess.PIPE); t=subprocess.run(['tar','-x','-C',str(VECCHIA)],stdin=a.stdout); a.wait()
    if t.returncode or a.returncode: return None
    nm=RAD/'sorgenti'/'node_modules'
    if nm.exists(): os.symlink(nm, VECCHIA/'sorgenti'/'node_modules')
    for x in ('family','muoviti'):
        r=subprocess.run([sys.executable,str(VECCHIA/'sorgenti'/x/'pubblica.py')],capture_output=True,text=True,cwd=str(VECCHIA))
        if r.returncode: print('costruzione della versione pubblicata non riuscita:',(r.stdout+r.stderr)[-400:]); return None
    return base
def ver(radice,app): return json.load(open(pathlib.Path(radice)/app/'version.json',encoding='utf-8'))['v']
async def main():
    global ctx
    ctx=ctx3
    base=costruisci_pubblicata()
    if not base: print('SALTATA: qui la versione pubblicata (origin/main) non si può costruire'); return
    vA,nA,vM,nM=ver(VECCHIA,'family/a'),ver(RAD,'family/a'),ver(VECCHIA,'muoviti'),ver(RAD,'muoviti'); print('pubblicata',base[:7],'app personale',vA,'→',nA,'· app di Marco',vM,'→',nM)
    Sito.dove=str(VECCHIA); srv=http.server.ThreadingHTTPServer(('127.0.0.1',PORTA),Sito); threading.Thread(target=srv.serve_forever,daemon=True).start()
    async with async_playwright() as pw:
        b=await pw.chromium.launch()
        # ---- 1. la versione pubblicata, usata: Marco crea lo spazio, sceglie una pagina dei mezzi, mette una fermata tra le preferite ----
        R,eR=await ctx(b); await R.goto(U+'/muoviti/'); await R.wait_for_timeout(900); await R.evaluate(VIA)
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        await R.evaluate("document.querySelector('#fmTab [data-t=muoviti]').click()"); await R.wait_for_timeout(600)
        await R.evaluate("document.querySelector('.pgt [data-g=v]').click()"); await R.wait_for_timeout(1200)
        await R.evaluate("[...document.querySelectorAll('#vic-fermate [data-a=trova]')].find(x=>x.offsetHeight).click()"); await R.wait_for_function(VICINE,timeout=15000)
        await R.evaluate("document.querySelector('#vic-fermate [data-star]').click()"); await R.wait_for_timeout(300)
        await R.evaluate("document.querySelector('.pgt [data-g=m]').click()"); await R.wait_for_timeout(600)
        atteso(await R.evaluate("FM_VER")==vM and await R.evaluate("localStorage.getItem('mv-pagina')") in ('5','2') and len(json.loads(await R.evaluate("localStorage.getItem('fm-r-preferite')") or '[]'))==1, 'app di Marco, versione pubblicata: spazio creato, la metro come pagina ricordata (la sesta fino al 27/12/2026, poi la terza), una fermata preferita')
        # l'app personale: installata dal link di Regia, con una linea, una preferita e un messaggio
        P,eP=await entra(b,R,'a',linee=[{'lin':'4','pal':paline_di('4')}])
        await P.evaluate("apri('trasporti')"); await P.wait_for_timeout(700); await P.evaluate("document.querySelector('.pgt [data-g=v]').click()"); await P.wait_for_timeout(1200)
        await P.evaluate("[...document.querySelectorAll('[data-vic=fermate] [data-a=trova]')].find(x=>x.offsetHeight).click()"); await P.wait_for_function(VICINE,timeout=15000)
        await P.evaluate("document.querySelector('[data-vic=fermate] [data-star]').click()"); await P.wait_for_timeout(300)
        await P.evaluate("apri('messaggi')"); await P.wait_for_timeout(700); await P.fill('#fmTxt','Prova prima del passaggio'); await P.click('[data-a=invia]'); await P.wait_for_timeout(900)
        await P.evaluate("apri('casa')"); await P.wait_for_timeout(500)
        await P.evaluate("navigator.serviceWorker.ready.then(()=>1)"); await P.wait_for_timeout(600)
        atteso(await P.evaluate("FM_VER")==vA and await P.evaluate("linee().length")==1 and len(json.loads(await P.evaluate("localStorage.getItem('fm-a-preferite')") or '[]'))==1, 'app personale, versione pubblicata: installata, una linea, una fermata preferita, un messaggio; la copia per l\'uso senza rete è pronta')
        primaP=await P.evaluate(SNAP); primaR=await R.evaluate(SNAP)
        # ---- 2. il sito passa alla versione nuova. L'app personale è rimasta aperta: tornandoci si accorge della versione nuova e si ricarica da sola ----
        Sito.dove=str(RAD)
        await P.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
        if vA!=nA: await P.wait_for_function("v=>window.FM_VER===v",arg=nA,timeout=20000)
        await P.wait_for_timeout(1500); await P.evaluate(VIA); dopoP=await P.evaluate(SNAP)
        persi=[k for k in primaP if k not in dopoP]; cambiati=sorted(k for k in primaP if k in dopoP and primaP[k]!=dopoP[k]); print('app personale, voci cambiate:',cambiati,'· nuove:',sorted(k for k in dopoP if k not in primaP))
        atteso(await P.evaluate("FM_VER")==nA and not persi and not eP, f"app personale: passata da sola alla versione nuova ({nA}), senza errori ({eP[:2]}) e senza perdere niente di salvato ({persi})")
        atteso(await P.evaluate("FM.stato.fase")=='ok' and await P.evaluate("linee().length")==1 and await P.evaluate("linee()[0].pal.filter(Boolean).length")==2 and dopoP.get('fm-a-preferite')==primaP.get('fm-a-preferite'), 'app personale: ancora collegata alla famiglia, con la sua linea, le sue fermate e la preferita')
        await P.evaluate("apri('messaggi')"); await P.wait_for_timeout(900)
        atteso('Prova prima del passaggio' in await P.inner_text('#main'), 'app personale: il messaggio scritto prima c\'è ancora')
        # Trasporti nella versione nuova: dalla barra, poi «Cerca» con le fermate vicine (con la mappa all'apertura accesa ci si arriva direttamente)
        await P.evaluate("apri('casa')"); await P.wait_for_timeout(400); await P.evaluate("document.querySelector('#nav [data-k=trasporti]').click()"); await P.wait_for_timeout(1200); await P.evaluate(VIA); accesa=await P.evaluate("typeof MAPPA_PRIMA!=='undefined'&&MAPPA_PRIMA")
        if not accesa:
            await P.evaluate("document.querySelector('.pgt [data-g=v]').click()"); await P.wait_for_timeout(1000)
            if await P.evaluate("![...document.querySelectorAll('[data-vic=fermate] .vc-card')].length"): await P.evaluate("[...document.querySelectorAll('[data-vic=fermate] [data-a=trova]')].find(x=>x.offsetHeight).click()")
        await P.wait_for_function(VICINE,timeout=15000)
        atteso(await P.evaluate("pgT===linee().length") and await P.locator('[data-vic=fermate] [data-star][aria-label="Togli dai preferiti"]').count()==1, f"app personale, versione nuova: Trasporti e «Cerca» con le fermate vicine funzionano, la preferita di prima è segnata (mappa all'apertura {'accesa' if accesa else 'spenta'})")
        # ---- 3. senza rete, chiusa e riaperta: l'app personale si apre dalla sua copia, con i suoi dati; «Cerca» ritrova l'elenco delle fermate ----
        await P._c.set_offline(True); await P.reload(); await P.wait_for_timeout(2500); await P.evaluate(VIA)
        rete=await P.evaluate("fetch('version.json?t='+Date.now(),{cache:'no-store'}).then(()=>true,()=>false)")
        atteso(not rete and await P.evaluate("FM_VER")==nA and await P.evaluate("!!document.querySelector('#nav')") and await P.evaluate("linee().length")==1, f"senza rete davvero (il sito non risponde: {not rete}), riaperta: l'app personale si apre nella versione nuova con i suoi dati")
        await P.evaluate("apri('trasporti')"); await P.wait_for_timeout(700); await P.evaluate("document.querySelector('.pgt [data-g=v]').click()"); await P.wait_for_timeout(1500)
        if await P.evaluate("![...document.querySelectorAll('[data-vic=fermate] .vc-card')].length"): await P.evaluate("([...document.querySelectorAll('[data-vic=fermate] [data-a=trova]')].find(x=>x.offsetHeight)||{click(){}}).click()")
        await P.wait_for_function(VICINE,timeout=15000)
        atteso(not eP, f"senza rete: «Cerca» mostra le fermate vicine dall'elenco tenuto sul telefono, senza errori ({eP[:2]})")
        await P._c.set_offline(False)
        # ---- 4. l'app di Marco si riapre nella versione nuova: spazio, preferita e pagina ricordata ci sono; «Muoviti» ora si apre sulla mappa; in Regia c'è la prova dei mezzi ----
        await R.reload(); await R.wait_for_timeout(2000); await R.evaluate(VIA); dopoR=await R.evaluate(SNAP); persi=[k for k in primaR if k not in dopoR]
        atteso(await R.evaluate("FM_VER")==nM and not persi and await R.evaluate("!!FM.cfg()") and dopoR.get('fm-r-preferite')==primaR.get('fm-r-preferite') and dopoR.get('mv-pagina')=='2', f"app di Marco: riaperta nella versione nuova ({nM}) con lo spazio, la preferita e la metro ancora come pagina ricordata; niente di salvato è sparito ({persi})")
        await R.evaluate("document.querySelector('#fmTab [data-t=muoviti]').click()"); await R.wait_for_function("()=>{const m=[...document.querySelectorAll('.fm-mappa')].find(x=>x.offsetHeight);return !!(m&&m._mappa&&m._mappa.stato().pronta&&m._mappa.stato().segni.length>=2)}",timeout=15000)
        atteso(await R.evaluate("localStorage.getItem('mv-pagina')")=='0', 'app di Marco, versione nuova: «Muoviti» si apre sulla mappa con le fermate vicine')
        await R.click('#mvMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.wait_for_selector('[data-mezzi=prova]')
        atteso(await R.locator('[data-qr]').count()>=1 and not eR, f"app di Marco, versione nuova: Regia → Collegamenti con i collegamenti di prima e la prova dei mezzi, senza errori ({eR[:2]})")
        await b.close()
    srv.shutdown()
asyncio.run(main())
if FALLITI: sys.exit(1)
