import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio,re,sys
"""Gli avvisi GTT in Muoviti e in un'app personale: una lettura al giorno, da sola, aprendo l'app o tornandoci; cambiare pagina non ne fa altre;
insieme agli orari si rinnovano, ma al massimo ogni 10 minuti. Se il sito GTT non risponde si passa al lettore di riserva."""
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
        chieste=lambda: sorted(set(RICH)&{'GTT-avvisi','lettore'}); TOCCA="document.querySelector('#vic-fermate [data-agg]').click()"; PRIMA="(m)=>{const v=JSON.parse(localStorage.getItem('fm-avvisi-gtt'));v.ts-=m*60000;localStorage.setItem('fm-avvisi-gtt',JSON.stringify(v))}"
        await p.goto('http://localhost:8766/muoviti/'); await p.wait_for_timeout(2500)
        atteso(RICH.count('GTT-avvisi')==1 and RICH.count('lettore')==1 and await p.evaluate("FM_AVVISI.dati().via")=='lettore', '1. aprendo l\'app gli avvisi si leggono da soli, una volta; con GTT bloccato passa al lettore: '+str(RICH))
        RICH.clear(); await p.click('#fmTab [data-t=muoviti]'); await p.wait_for_selector('#vic-fermate [data-agg]',state='attached'); await p.evaluate(APRI_FOGLIO); await p.wait_for_selector('#vic-fermate [data-agg]') # le fermate stanno nel foglio sotto la mappa
        for i in (1,2,3,0): await p.click(f'.pgt button[data-p="{i}"]'); await p.wait_for_timeout(600)
        atteso(not chieste() and await p.locator('#vic-fermate [data-avv]').count()>0, '2. aprendo Muoviti e cambiando pagina non si chiedono di nuovo; quelli letti si vedono sulle fermate di Cerca: '+str(chieste()))
        RICH.clear(); await p.evaluate(TOCCA); await p.wait_for_timeout(1500); atteso('orari' in RICH and not chieste(), '3. toccando la riga di stato si chiedono gli orari; gli avvisi no, sono di pochi minuti fa: '+str(RICH))
        await p.evaluate(PRIMA,11); RICH.clear(); await p.evaluate(TOCCA); await p.wait_for_timeout(1500); atteso('orari' in RICH and chieste()==['GTT-avvisi','lettore'], '4. dopo più di 10 minuti, con gli orari si rinnovano anche gli avvisi: '+str(RICH))
        RICH.clear(); await p.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); await p.wait_for_timeout(1000); atteso(not chieste(), '5. tornando nell\'app lo stesso giorno non si chiedono: '+str(chieste()))
        await p.evaluate(PRIMA,24*60); await p.click('.pgt button[data-p="1"]'); RICH.clear(); await p.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); await p.wait_for_timeout(1500)
        atteso(chieste()==['GTT-avvisi','lettore'], '6. tornando nell\'app il giorno dopo si leggono di nuovo, in qualunque pagina: '+str(chieste())); atteso(not errs, 'Muoviti: nessun errore '+str(errs[:2]))
        await p.screenshot(path=os.path.join(TMP, 'avv_m.png'))
        # app personale: linea 10 (membro e)
        R=p; await R.click('#mvMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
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
if FALLITI: sys.exit(1)
