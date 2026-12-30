import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx3(b); await R.set_viewport_size({'width':393,'height':852})
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        await R.evaluate("""(()=>{const o=new Date(),k=i=>FM.iso(new Date(o.getFullYear(),o.getMonth(),o.getDate()+i));
          const tu={};tu[k(0)]={tipo:'lavoro',da:'08:00',a:'16:00',p:30};tu[k(1)]={tipo:'riposo'};tu[k(2)]={tipo:'lavoro',da:'14:00',a:'22:00'};tu[k(3)]={tipo:'ferie'};
          FM.salvaModulo('turni',{turni:tu,eventi:[]});
          FM.nuovoEvento({k:'cena',n:'Cena di famiglia',q:k(1)+'T20:00',per:'tutti'});FM.nuovoEvento({k:'impegno',n:'Riunione scuola',q:k(2)+'T17:30',per:'tutti'});})()""")
        await R.wait_for_timeout(500)
        await R.click('#fmTab [data-t=calendario]'); await R.wait_for_timeout(800)
        print('celle:', await R.evaluate("[...document.querySelectorAll('.cal-g button.tu-lavoro,.cal-g button.tu-riposo,.cal-g button.tu-ferie')].map(b=>b.className+':'+b.innerText.replace(/\\n/g,' ')).join(' | ')"))
        print('lista:', await R.evaluate("[...document.querySelectorAll('.giorno-ev,.ev-tu,.ev .ev-t')].map(x=>x.innerText.replace(/\\n/g,' ')).join(' || ')"))
        print('disegno:', await R.evaluate("[...document.querySelectorAll('#fmDis text')].map(t=>t.textContent).join(' ').slice(0,260)"))
        await R.screenshot(path=os.path.join(TMP, 'parla_cal.png'))
        await R.click('#fmTab [data-k=turni]'); await R.wait_for_timeout(1000)
        print('turni dis:', await R.evaluate("[...document.querySelectorAll('#fmDis text')].map(t=>t.textContent).join(' ').slice(0,200)"))
        await R.evaluate("(document.querySelector('[data-chi=r]')||{click(){}}).click()"); await R.wait_for_timeout(300)
        k2=await R.evaluate("(()=>{const o=new Date();return FM.iso(new Date(o.getFullYear(),o.getMonth(),o.getDate()+2))})()")
        if not await R.locator(f'[data-g="{k2}"]').count(): await R.click('.tu-mese [data-a=dopo]'); await R.wait_for_timeout(300) # a fine mese dopodomani è nella pagina dopo
        await R.click(f'[data-g="{k2}"]'); await R.wait_for_timeout(300)
        print('turni giorno:', await R.evaluate("document.querySelector('#fmMod').innerText.replace(/\\n/g,' | ').match(/In famiglia.{0,120}/)?.[0]"))
        await R.evaluate("document.querySelectorAll('#fmRegia').forEach(x=>x.scrollTop=0)"); await R.screenshot(path=os.path.join(TMP, 'parla_turni.png'))
        print('errori',eR); await b.close()
asyncio.run(main())
