import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio,re,sys
async def main():
    global ctx
    ctx=ctx3
    async with async_playwright() as pw:
        b=await pw.chromium.launch()
        R,eR=await ctx(b); await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]')
        await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        await R.fill('[data-nome=c]','Prova'); 
        await R.evaluate("FM.impostaCompleanno('c','2000-'+new Date().toISOString().slice(5,10)); FM.impostaCompleanno('r','12-'+String(new Date().getDate()).padStart(2,'0'))")
        await R.wait_for_timeout(300); print('Regia compleanni:', await R.evaluate("JSON.stringify(FM.compleanni())"))
        await R.screenshot(path=os.path.join(TMP, 'ft_regia.png')); await R.evaluate("FM.sync()"); await R.wait_for_timeout(1200)
        # Muoviti di Marco: festa alla riapertura
        await R.evaluate("localStorage.removeItem('fm-r-festa'); document.dispatchEvent(new Event('visibilitychange'))"); await R.wait_for_timeout(1200)
        print('Muoviti:', (await R.inner_text('.fm-festa .tx')).replace('\n',' | ') if await R.locator('.fm-festa').count() else 'nessuna festa')
        for k in ('c','a'):
            E,eE=await entra(b,R,k); await E.wait_for_timeout(500)
            await E.evaluate("document.querySelectorAll('.benv,.fm-festa').forEach(x=>x.remove()); localStorage.removeItem('fm-"+k+"-festa'); benvenutoApertura()"); await E.wait_for_timeout(1500)
            print(k,'apertura:', (await E.inner_text('.fm-festa .tx')).replace('\n',' | ') if await E.locator('.fm-festa').count() else 'nessuna festa')
            if k=='c': await E.screenshot(path=os.path.join(TMP, 'ft_c.png'))
            await E.evaluate("document.querySelectorAll('.fm-festa').forEach(x=>x.remove()); benvenutoApertura()"); await E.wait_for_timeout(500)
            print('  seconda apertura:', 'festa' if await E.locator('.fm-festa').count() else ('banner' if await E.locator('.benv').count() else 'niente'))
            await E.evaluate("document.querySelectorAll('.benv').forEach(x=>x.remove()); apri('casa')"); await E.wait_for_timeout(500)
            print('  Oggi:', (await E.inner_text('[data-festa]')).replace('\n',' ') if await E.locator('[data-festa]').count() else 'nessun tasto')
            if k=='a':
                await E.evaluate("const _D=Date; window.Date=class extends _D{constructor(...a){super(...(a.length?a:[new _D('2026-12-24T09:00:00').getTime()]))} static now(){return new _D('2026-12-24T09:00:00').getTime()}}; document.querySelectorAll('.benv,.fm-festa').forEach(x=>x.remove()); benvenutoApertura()")
                await E.wait_for_timeout(1500); print('  24 dicembre:', (await E.inner_text('.fm-festa .tx')).replace('\n',' | ') if await E.locator('.fm-festa').count() else 'nessuna festa')
            print('  errori',eE)
        print('errori Regia',eR); await b.close()
asyncio.run(main())
