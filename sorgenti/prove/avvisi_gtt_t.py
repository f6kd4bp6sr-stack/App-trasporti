import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio,re,sys
MDTXT=open(os.path.join(QUI,'avvisi_esempio.txt'),encoding='utf-8').read().replace('{B}','https://www.gtt.to.it/cms/avvisi-e-informazioni-di-servizio/torino-e-cintura/').replace('{B[:-1]}','https://www.gtt.to.it/cms').replace('(  https','(https')
MDTXT=MDTXT.replace('Tram 3 deviato in via Po','Tram 10 deviato in via Po').replace('il tram 3 devia','il tram 10 devia').replace('Linee 3 e 13','Linee 10 e 13')
MODO={'gtt':'blocca'}; RICH=[]
async def rotte(route):
    u=route.request.url
    if 'avvisi-e-informazioni-di-servizio' in u and 'r.jina.ai' not in u:
        RICH.append('GTT-avvisi')
        if MODO['gtt']=='blocca': return await route.abort()
        return await route.fulfill(body='<html><body><div><h2><a href="/cms/avvisi-e-informazioni-di-servizio/torino-e-cintura/12940-sciopero">Sciopero nazionale di venerdì 12 dicembre</a></h2><p>Servizio non garantito.</p><dd>05 Dicembre 2026</dd></div></body></html>',content_type='text/html',headers={'Access-Control-Allow-Origin':'*'})
    if 'r.jina.ai' in u:
        RICH.append('lettore')
        if MODO.get('lettore')=='blocca': return await route.abort()
        return await route.fulfill(body=MDTXT,content_type='text/plain',headers={'Access-Control-Allow-Origin':'*'})
    if 'palina=' in u or 'stop=' in u: RICH.append('orari')
    return await gtt3(route)
async def nuovo(b):
    p,errs=await ctx3(b); await p._c.unroute(re.compile(r'https://(www\.gtt|gpa\.madbob|api\.open-meteo).*'))
    await p._c.route(re.compile(r'https://(www\.gtt|gpa\.madbob|api\.open-meteo|r\.jina\.ai).*'),rotte); await p.set_viewport_size({'width':393,'height':852}); return p,errs
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch()
        p,errs=await nuovo(b)
        await p.goto('http://localhost:8766/muoviti/'); await p.wait_for_timeout(2500); await p.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await p.click('#fmTab [data-t=muoviti]'); await p.wait_for_timeout(500); await p.click('.pgt button[data-p="0"]'); await p.wait_for_timeout(600)
        print('1. apertura Muoviti (GTT bloccato) → richieste:', RICH, '| stato:', await p.inner_text('#stato'))
        RICH.clear(); await p.wait_for_timeout(1500); await p.click('.pgt button[data-p="1"]'); await p.wait_for_timeout(800); await p.click('.pgt button[data-p="0"]'); await p.wait_for_timeout(800)
        print('2. cambio pagina, nessun tocco → richieste:', RICH or 'nessuna')
        print('   riga stato orari:', await p.inner_text('#rtSt'))
        RICH.clear(); await p.click('#rtSt [data-aggora]'); await p.wait_for_timeout(2000)
        print('3. tocco «Aggiorna» → richieste:', RICH, '| stato:', await p.inner_text('#stato'))
        RICH.clear(); await p.click('#rtSt [data-aggora]'); await p.wait_for_timeout(1500)
        print('4. secondo tocco subito dopo → richieste:', RICH, '(avvisi non richiesti di nuovo entro 10 minuti)')
        RICH.clear(); await p.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); await p.wait_for_timeout(1000)
        print('5. ritorno nell\'app lo stesso giorno → richieste:', RICH or 'nessuna')
        await p.evaluate("(()=>{const v=JSON.parse(localStorage.getItem('fm-avvisi-gtt'));v.ts-=864e5;localStorage.setItem('fm-avvisi-gtt',JSON.stringify(v))})()")
        RICH.clear(); await p.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); await p.wait_for_timeout(1500)
        print('6. ritorno il giorno dopo → richieste:', RICH)
        await p.click('#stato'); await p.wait_for_timeout(500); print('   popup avvisi:', (await p.inner_text('#popA'))[:200].replace('\n',' | '))
        await p.screenshot(path=os.path.join(TMP, 'avv_m.png')); print('   errori', errs)
        # app personale: linea 10 (membro e)
        R=p; await R.evaluate("document.querySelectorAll('#pop,#popA').forEach(x=>x.hidden=true)"); await R.click('#mvMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        MODO['gtt']='ok'; RICH.clear()
        global ctx3
        E,eE=await entra(b,R,'e',linee=['10','60']); await E.context.unroute(re.compile(r'https://(www\.gtt|gpa\.madbob|api\.open-meteo).*')); await E.context.route(re.compile(r'https://(www\.gtt|gpa\.madbob|api\.open-meteo|r\.jina\.ai).*'),rotte)
        await E.set_viewport_size({'width':393,'height':852}); await E.evaluate("localStorage.removeItem('fm-avvisi-gtt')"); RICH.clear(); await E.reload(); await E.wait_for_timeout(3000)
        print('7. apertura app personale (GTT diretto ok) → richieste:', RICH, '| via:', await E.evaluate("FM_AVVISI.dati().via"))
        await E.evaluate("document.querySelectorAll('.benv,.fm-festa').forEach(x=>x.remove()); apri('trasporti')"); await E.wait_for_timeout(600); await E.click('.pgt button[data-p="0"]'); await E.wait_for_timeout(600)
        print('   linea 10, avvisi:', (await E.inner_text('[data-avv]')).replace('\n',' | '))
        await E.screenshot(path=os.path.join(TMP, 'avv_e.png')); print('   errori', eE)
        await b.close()
asyncio.run(main())
