import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio, json, time
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx3(b); await R.set_viewport_size({'width':393,'height':852})
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        print('menu Muoviti prima di Family: visibile =', await R.locator('#mvMenuBtn').is_visible())
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        await R.click('#fmTab [data-t=muoviti]'); await R.wait_for_timeout(500)
        print('menu nella pagina Muoviti: visibile =', await R.locator('#mvMenuBtn').is_visible(), '| problemi di larghezza:', await R.evaluate("document.documentElement.scrollWidth>innerWidth+1"))
        await R.screenshot(path=os.path.join(TMP, 'v_menu.png'))
        await R.click('#mvMenuBtn'); await R.wait_for_timeout(300); await R.click('#fmMenuV [data-k=richieste]'); await R.wait_for_timeout(500)
        print('da Muoviti → menu → Regia:', await R.inner_text('#fmTit'))
        # turni: pausa dai modelli e avvisi
        await R.evaluate("""(()=>{const L=(da,a)=>({tipo:'lavoro',da,a,p:0});const t={};['2026-12-14','2026-12-15'].forEach(k=>t[k]=L('08:00','16:00'));t['2026-12-16']=L('05:00','13:00');FM.salvaModulo('turni',{turni:t,eventi:[],imp:{da:'08:00',a:'14:00',p:20}});})()""")
        await R.click('#fmTab [data-k=turni]'); await R.wait_for_timeout(900); await R.evaluate("(document.querySelector('[data-chi=r]')||{click(){}}).click()"); await R.wait_for_timeout(300)
        await R.evaluate(AL_MESE, '2026-12-17'); await R.wait_for_timeout(300)
        print('celle con ⚠️:', await R.evaluate("[...document.querySelectorAll('.tu-pag [data-g]')].filter(b=>b.innerText.includes('⚠️')).map(b=>b.dataset.g.slice(8)).join(',')"), '(atteso: solo 16, riposo corto)')
        await R.click('[data-g="2026-12-17"]'); await R.click('[data-tipo=lavoro]'); await R.wait_for_timeout(300); await R.click('[data-mod="1"]'); await R.wait_for_timeout(400)
        print('modello Pomeriggio → pausa:', await R.evaluate("document.getElementById('tuP').value"), '| Giornata:', end=' ')
        await R.click('[data-mod="3"]'); await R.wait_for_timeout(400); print(await R.evaluate("document.getElementById('tuP').value"))
        await R.click('.tu-tabs [data-pag="1"]'); await R.wait_for_timeout(400)
        print('mese, avvisi:', await R.evaluate("[...document.querySelectorAll('.tu-pag .calpg')[1].querySelectorAll('.card')].pop().innerText.replace(/\\n/g,' | ').slice(0,330)"))
        # avvisi GTT vecchi nell'app personale
        E,eE=await entra(b,R,'e',linee=['10','60']); await E.wait_for_timeout(1500)
        ieri=int((time.time()-26*3600)*1000)
        await E.evaluate("document.querySelectorAll('.benv,.fm-festa').forEach(x=>x.remove()); localStorage.setItem('fm-avvisi-gtt', JSON.stringify({agg:'07/12 08:10',ts:%d,prova:Date.now(),linee:[]})); apri('trasporti')" % ieri); await E.wait_for_timeout(900)
        print('avvisi vecchi:', (await E.locator('[data-avv]').first.inner_text()).replace('\n',' | '))
        await E.evaluate("localStorage.setItem('fm-avvisi-gtt', JSON.stringify({agg:'08/12 08:10',ts:Date.now()-3600000,linee:[]})); apri('casa'); apri('trasporti')"); await E.wait_for_timeout(900)
        print('avvisi di oggi:', (await E.locator('[data-avv]').first.inner_text()).replace('\n',' | '))
        print('errori',eR,eE); await b.close()
asyncio.run(main())
