import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx3(b); await R.set_viewport_size({'width':393,'height':852})
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        E,eE=await entra(b,R,'d')
        for W,H in [(393,852),(375,667),(320,568)]:
            await E.set_viewport_size({'width':W,'height':H})
            await E.evaluate("document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove())")
            sez=await E.evaluate("sezioniAttive()"); 
            await E.evaluate(f"apri('{sez[0]}')"); await E.wait_for_timeout(900)
            if await E.locator('[data-sezmod=turni]').count(): await E.click('[data-sezmod=turni]'); await E.wait_for_timeout(900)
            if W==393:
                print('sezioni',sez,'| pagina:', await E.evaluate("document.querySelector('#main').innerText.slice(0,120).replace(/\\n/g,' | ')"))
                oggi=await E.evaluate("FM.iso(new Date())")
                await E.click(f'[data-g="{oggi}"]'); await E.click('[data-tipo=lavoro]'); await E.wait_for_timeout(400)
                await E.click('.tu-tabs [data-pag="2"]'); await E.wait_for_timeout(500); await E.click('[data-ctipo=ristorazione]'); await E.wait_for_timeout(400)
                await E.click('#cPaga'); await E.wait_for_timeout(100); await E.keyboard.type('9,5'); await E.click('.tu-cc'); await E.wait_for_timeout(600)
            for i in range(3):
                await E.click(f'.tu-tabs [data-pag="{i}"]'); await E.wait_for_timeout(500)
                print(W,'pag',i,'| problemi:', await E.evaluate(CHK), '| altezza', await E.evaluate("document.querySelector('.tu-pag').offsetHeight"), '| pagina attiva', await E.evaluate("document.querySelector('#main').dataset.p||''"))
                atteso(not await E.evaluate(CHK), f'turni nell\'app personale: impaginazione a {W} punti, pagina {i}')
            if W==393:
                # scorrere di lato dentro i turni non deve cambiare sezione dell'app
                pg=await E.evaluate("pagina"); 
                await E.evaluate("""(()=>{const el=document.querySelector('.tu-pag');const t=(type,x)=>{const ev=new Event(type,{bubbles:true});ev.touches=[{clientX:x,clientY:300}];ev.changedTouches=[{clientX:x,clientY:300}];el.dispatchEvent(ev)};t('touchstart',300);t('touchmove',120);t('touchend',60)})()""")
                await E.wait_for_timeout(500); print('swipe nei turni cambia sezione?', pg, '→', await E.evaluate("pagina"))
                atteso(pg==await E.evaluate('pagina'), 'scorrere di lato nei turni non cambia sezione')
                await E.screenshot(path=os.path.join(TMP, 'tu_membro.png'))
        print('paga visibile al membro:', await E.evaluate("document.querySelectorAll('.tu-pag .calpg')[1].innerText.includes('Paga lorda')"))
        print('errori',eR,eE); await b.close()
asyncio.run(main())
