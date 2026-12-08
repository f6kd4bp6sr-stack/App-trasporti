import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio
async def main():
    global ctx
    ctx=ctx3
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx(b); await R.set_viewport_size({'width':393,'height':852})
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        await R.fill('[data-nome=c]','Prova'); await R.dispatch_event('[data-nome=c]','change')
        # compleanno di C fra 3 giorni (anno 2000), di Marco fra 30
        await R.evaluate("const f=n=>{const d=new Date(Date.now()+n*864e5);return String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')}; FM.impostaCompleanno('c','2000-'+f(3)); FM.impostaCompleanno('r','1970-'+f(30)); FM.sync()"); await R.wait_for_timeout(1000)
        await R.click('#fmTab [data-t=oggi]'); await R.wait_for_timeout(900)
        print('Regia Oggi:', await R.evaluate("(document.querySelector('.fm-conto')||{innerText:'niente'}).innerText.replace(/\\n+/g,' · ')"))
        await R.screenshot(path=os.path.join(TMP, 'conto_m.png'))
        for k in ('c','a'):
            E,eE=await entra(b,R,k); await E.set_viewport_size({'width':393,'height':852})
            await E.evaluate("document.querySelectorAll('.benv,.fm-festa').forEach(x=>x.remove()); apri('casa')"); await E.wait_for_timeout(800)
            print(k,'Oggi:', await E.evaluate("(document.querySelector('.fm-conto')||{innerText:'niente'}).innerText.replace(/\\n+/g,' · ')"))
            # finto 17 dicembre (senza il compleanno vicino): Natale fra 7 giorni
            r=await E.evaluate("(()=>{const p=FM_FESTA.prossima({nascite:()=>({}),nome:FM.nome},'"+k+"',new Date(2026,11,17));return p?p.e+' '+p.t+' '+p.gg:'niente'})()")
            r2=await E.evaluate("(()=>{const p=FM_FESTA.prossima({nascite:()=>({}),nome:FM.nome},'"+k+"',new Date(2026,11,10));return p?p.e+' '+p.t+' '+p.gg:'niente'})()")
            r3=await E.evaluate("(()=>{const p=FM_FESTA.prossima({nascite:()=>({}),nome:FM.nome},'"+k+"',new Date(2026,11,23));return p?p.e+' '+p.t+' '+p.gg:'niente'})()")
            print('   17 dic →',r,'| 10 dic →',r2,'| 23 dic →',r3)
            if k=='c': await E.screenshot(path=os.path.join(TMP, 'conto_c.png'))
            print('   errori',eE)
        print('errori',eR); await b.close()
asyncio.run(main())
