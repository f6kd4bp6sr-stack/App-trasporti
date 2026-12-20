import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio
T="document.querySelector('.fm-festa .tx')?document.querySelector('.fm-festa .tx').innerText.replace(/\\n+/g,' | '):'nessuna festa'"
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx3(b); await R.set_viewport_size({'width':393,'height':852})
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(1200)
        await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"); await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        await R.fill('[data-nome=d]','Prova'); await R.dispatch_event('[data-nome=d]','change'); await R.wait_for_timeout(300)
        await R.click('#fmChips button[data-k=festa]'); await R.wait_for_timeout(500)
        await R.fill('[data-nasc=r]','1967-05-31'); await R.dispatch_event('[data-nasc=r]','change'); await R.wait_for_timeout(300)
        import datetime; t=datetime.date.today(); await R.fill('[data-nasc=d]',f'2001-{t:%m-%d}'); await R.dispatch_event('[data-nasc=d]','change'); await R.wait_for_timeout(300)
        print('compleanni salvati:', await R.evaluate("JSON.stringify(FM.nascite())"))
        print('righe:', (await R.inner_text('.cmp:nth-of-type(1)')).replace('\n',' '), ' || ', await R.evaluate("[...document.querySelectorAll('.cmp')].map(x=>x.querySelector('.conto').innerText.replace(/\\n/g,' ')).join(' / ')"))
        await R.evaluate("document.getElementById('fmRegia').scrollTo(0,0)"); await R.wait_for_timeout(200); await R.screenshot(path=os.path.join(TMP, 'pf_spenta.png'))
        await R.click('[data-a=pon]'); await R.wait_for_timeout(1200); print('accesa, Natale:', await R.evaluate(T))
        await R.evaluate("document.querySelectorAll('.fm-festa').forEach(x=>x.remove())")
        await R.click('[data-v=mio]'); await R.click('[data-a=pvai]'); await R.wait_for_timeout(800); print('il tuo compleanno:', await R.evaluate(T))
        await R.evaluate("document.querySelectorAll('.fm-festa').forEach(x=>x.remove())")
        await R.click('[data-v=altri]'); await R.click('[data-chi=d]'); await R.click('[data-a=pvai]'); await R.wait_for_timeout(800); print('compleanno di un altro:', await R.evaluate(T))
        await R.evaluate("document.querySelectorAll('.fm-festa').forEach(x=>x.remove())"); await R.screenshot(path=os.path.join(TMP, 'pf_accesa.png'))
        # riapertura dell'app con la simulazione accesa
        await R.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); await R.wait_for_timeout(1200); print('riapertura (accesa):', await R.evaluate(T))
        await R.evaluate("document.querySelectorAll('.fm-festa').forEach(x=>x.remove())"); await R.click('[data-a=pon]'); await R.wait_for_timeout(300)
        await R.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); await R.wait_for_timeout(1200); print('riapertura (spenta):', await R.evaluate(T))
        print('memoria festa vera:', await R.evaluate("localStorage.getItem('fm-r-festa')"), '| prova:', await R.evaluate("localStorage.getItem('fm-r-festa-prova')"))
        print('errori',eR); await b.close()
asyncio.run(main())
