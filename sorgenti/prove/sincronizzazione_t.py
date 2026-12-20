import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx3(b); await R.set_viewport_size({'width':393,'height':852})
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        await R.click('#fmTab [data-k=turni]'); await R.wait_for_timeout(900); await R.evaluate("(document.querySelector('[data-chi=r]')||{click(){}}).click()"); await R.wait_for_timeout(300)
        await R.click('.tu-tabs [data-pag="2"]'); await R.wait_for_timeout(500); await R.click('[data-ctipo=commercio]'); await R.wait_for_timeout(400)
        await R.click('.tu-percd summary'); await R.wait_for_timeout(300)
        await R.evaluate("(()=>{const s=[...document.querySelectorAll('#fmRegia, #fmRegia *')].find(x=>x.scrollHeight>x.clientHeight+50&&getComputedStyle(x).overflowY!='visible');s.scrollTop=600;window._sc=s})()")
        st=lambda: R.evaluate("JSON.stringify({pag:document.querySelector('.tu-tabs .on')?.textContent, left:Math.round(document.querySelector('.tu-pag').scrollLeft), perc:document.querySelector('.tu-percd')?.open, scroll:Math.round(window._sc.scrollTop), nodo:document.querySelector('.tu-pag')===window._n})")
        await R.evaluate("window._n=document.querySelector('.tu-pag')"); print('prima  :', await st())
        await R.evaluate("window.dispatchEvent(new Event('fm-sync'))"); await R.wait_for_timeout(700); print('dopo sync:', await st())
        # lettere: cosa vede un membro nei dati
        await R.evaluate("FM.salvaLettera('a','Lettera privata per A'); FM.salvaLettera('b','Lettera per B'); FM.sync()"); await R.wait_for_timeout(1500)
        E,eE=await entra(b,R,'b'); await E.wait_for_timeout(2500)
        print('B: busta subito =', await E.evaluate("!!document.querySelector('.fm-busta')"), '| B legge nei dati le lettere di:', await E.evaluate("Object.keys(FM.tutti().r.lettere||{}).join(',')"))
        atteso(not await E.evaluate("!!document.querySelector('.fm-busta')"), 'lettera non consegnata: nessuna busta')
        print('errori',eR,eE); await b.close()
asyncio.run(main())
