import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx3(b); await R.set_viewport_size({'width':393,'height':852})
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        await R.evaluate("""(()=>{const L=(da,a)=>({tipo:'lavoro',da,a,p:0});const t={};
          ['2026-12-14','2026-12-15','2026-12-16','2026-12-17','2026-12-18'].forEach(k=>t[k]=L('08:00','17:00'));t['2026-12-19']=L('08:00','14:00');
          t['2026-12-21']=L('22:00','06:00');t['2026-12-22']=L('14:00','22:00');t['2026-12-25']=L('10:00','14:00');t['2026-12-20']={tipo:'riposo'};
          FM.salvaModulo('turni',{turni:t,eventi:[]});})()""")
        await R.click('#fmTab [data-k=turni]'); await R.wait_for_timeout(900); await R.evaluate("(document.querySelector('[data-chi=r]')||{click(){}}).click()"); await R.wait_for_timeout(300)
        await R.evaluate(AL_MESE, '2026-12-14'); await R.wait_for_timeout(300)
        await R.screenshot(path=os.path.join(TMP, 'c_1.png'))
        await R.click('.tu-tabs [data-pag="2"]'); await R.wait_for_timeout(500)
        print('contratto vuoto:', await R.evaluate("document.querySelectorAll('.tu-pag .calpg')[2].innerText.slice(0,200).replace(/\\n/g,' | ')"))
        await R.click('[data-ctipo=commercio]'); await R.wait_for_timeout(400)
        await R.click('#cPaga'); await R.wait_for_timeout(100); await R.keyboard.type('10'); await R.click('.tu-cc'); await R.wait_for_timeout(600)
        print('contratto:', await R.evaluate("document.querySelectorAll('.tu-pag .calpg')[2].innerText.slice(0,700).replace(/\\n/g,' | ')"))
        await R.screenshot(path=os.path.join(TMP, 'c_3.png'))
        await R.click('.tu-tabs [data-pag="1"]'); await R.wait_for_timeout(500)
        print('mese:', await R.evaluate("document.querySelectorAll('.tu-pag .calpg')[1].innerText.replace(/\\n/g,' | ').slice(0,1500)"))
        mese=await R.evaluate("document.querySelectorAll('.tu-pag .calpg')[1].innerText.replace(/\\n/g,' | ')")
        atteso('752,00' in mese and '71 h' in mese and '60 h' in mese and '11 h' in mese and '+18,00' in mese and mese.count('+12,00')==2, 'Commercio tempo pieno: 71 h, 60 normali, 11 straordinario, 752,00 € lordi')
        await R.screenshot(path=os.path.join(TMP, 'c_2.png'))
        # part-time 24h
        await R.click('.tu-tabs [data-pag="2"]'); await R.wait_for_timeout(400); await R.click('[data-cpt="1"]'); await R.wait_for_timeout(400)
        await R.click('.tu-tabs [data-pag="1"]'); await R.wait_for_timeout(400)
        print('part-time:', await R.evaluate("document.querySelectorAll('.tu-pag .calpg')[1].innerText.replace(/\\n/g,' | ').slice(0,700)"))
        pt=await R.evaluate("document.querySelectorAll('.tu-pag .calpg')[1].innerText.replace(/\\n/g,' | ')")
        atteso('808,00' in pt and '+56,00' in pt and '44 h' in pt and '16 h' in pt, 'Commercio part-time 24 h: 16 h supplementari, 808,00 € lordi')
        # cambio contratto da 21/12 a ristorazione
        await R.click('.tu-tabs [data-pag="2"]'); await R.wait_for_timeout(300); await R.click('.tu-cambia summary'); await R.wait_for_timeout(200)
        await R.click('#nDal'); await R.wait_for_timeout(100); await R.keyboard.type('21/12/2026'); await R.click('.tu-cc'); await R.wait_for_timeout(300); await R.click('[data-ntipo=ristorazione]'); await R.wait_for_timeout(500)
        print('storico:', await R.evaluate("[...document.querySelectorAll('.tu-pag .calpg')[2].querySelectorAll('.tu-voci')][0]?.innerText.replace(/\\n/g,' | ')"))
        await R.click('.tu-tabs [data-pag="1"]'); await R.wait_for_timeout(400)
        print('dopo cambio:', await R.evaluate("document.querySelectorAll('.tu-pag .calpg')[1].innerText.replace(/\\n/g,' | ').slice(0,900)"))
        print('dati:', await R.evaluate("JSON.stringify(FM.mio().mod.turni.contratti)"))
        dopo=await R.evaluate("document.querySelectorAll('.tu-pag .calpg')[1].innerText.replace(/\\n/g,' | ')")
        atteso('807,00' in dopo and '+15,00' in dopo and '+8,00' in dopo, 'cambio a Ristorazione dal 21/12: 807,00 € lordi')
        # dallo storico si sistema un contratto passato senza toccare quello nuovo
        await R.click('.tu-tabs [data-pag="2"]'); await R.wait_for_timeout(400); await R.locator('[data-csel]').first.click(); await R.wait_for_timeout(400)
        await R.click('#cPaga'); await R.wait_for_timeout(100); await R.keyboard.type('11'); await R.click('.tu-cc'); await R.wait_for_timeout(600)
        cc=await R.evaluate("JSON.stringify(FM.mio().mod.turni.contratti.map(c=>[c.tipo,c.paga]))"); print('storico sistemato:', cc)
        atteso(cc=='[["commercio",11],["ristorazione",10]]', 'paga cambiata solo nel contratto scelto dallo storico: '+cc)
        print('errori',eR); await b.close()
asyncio.run(main())
