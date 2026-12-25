import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio
"""La festa con la torta (festa.js) si adatta allo schermo: titolo, riga sotto e scritta in basso non finiscono mai sotto i festoni o sotto la torta.
Telefoni dritti e di traverso, iPad, titoli molto lunghi, testo «molto grande», coi bordi di sicurezza veri di iPhone e iPad (su, giù, lati).
Si guarda la torta ferma («Riduci movimento»): è lo stesso disegno, senza coriandoli di passaggio. Nomi inventati."""
# quanti punti pieni (festoni, torta, candeline, fiamme: non gli aloni di luce) stanno sotto il titolo, la riga sotto e la scritta in basso; e il corpo del titolo
COPERTO = """() => { const f = document.querySelector('.fm-festa'), cv = f.querySelector('canvas'), k = cv.width / cv.getBoundingClientRect().width, d = cv.getContext('2d'); let tot = 0;
  const basso = document.createRange(); basso.selectNodeContents(f.querySelector('small')); // la scritta in basso è larga come lo schermo: conta solo dove ci sono le lettere
  const coperti = [...f.querySelectorAll('h1, p:not(.vh)'), basso].map(e => { const r = e.getBoundingClientRect(), px = d.getImageData(Math.max(0, Math.floor(r.left * k)), Math.max(0, Math.floor(r.top * k)), Math.ceil(r.width * k), Math.ceil(r.height * k)).data;
    let n = 0; for (let i = 3; i < px.length; i += 4) { tot++; if (px[i] >= 250) n++; } return n; });
  const tutto = d.getImageData(0, 0, cv.width, cv.height).data; let pieni = 0; for (let i = 3; i < tutto.length; i += 4) if (tutto[i] >= 250) pieni++;
  return { coperti, tot, pieni: pieni / (tutto.length / 4), corpo: getComputedStyle(f.querySelector('h1')).fontSize }; }"""
async def main():
    global ctx
    ctx=ctx3
    async with async_playwright() as pw:
        b=await pw.chromium.launch()
        R,eR=await ctx(b); await R.set_viewport_size({'width':393,'height':852}); await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800)
        await R.evaluate("document.querySelectorAll('.benv,.fm-festa').forEach(x=>x.remove()); document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        await R.evaluate("FM.impostaNome('a','Anna'); FM.sync()"); await R.wait_for_timeout(1200)
        A,eA=await entra(b,R,'a')
        LUNGO='Oggi è il compleanno di Anna, di Bice, di Carlo, di Dario, di Elena e anche di Franco!'
        async def misura(p,w,h,bordi,titolo,corpo,nome):
            s=await p.context.new_cdp_session(p); su,giu,lati=bordi
            await s.send('Emulation.setSafeAreaInsetsOverride',{'insets':{'top':su,'topMax':su,'bottom':giu,'bottomMax':giu,'left':lati,'leftMax':lati,'right':lati,'rightMax':lati}})
            await p.emulate_media(reduced_motion='reduce'); await p.set_viewport_size({'width':w,'height':h}); await p.wait_for_timeout(250)
            await p.evaluate("t => { FM_FESTA.mostra({ scena: 'torta', tu: true, anni: 12, colore: '#1e9e5a', titolo: t, sotto: 'Buon compleanno da tutta la famiglia 🎂' }); }",titolo)
            await p.wait_for_timeout(1000); g=await p.evaluate(COPERTO)
            atteso(g['tot']>0 and g['coperti']==[0,0,0] and g['pieni']>.01, nome+' ('+str(w)+'×'+str(h)+'): festoni e torta non coprono titolo, riga sotto e scritta in basso: '+str(g))
            atteso(g['corpo']==corpo, nome+': il titolo è grande '+corpo+': '+str(g['corpo']))
            await p.screenshot(path=os.path.join(TMP,'ft_misura_%s.png'%nome.replace(',','').replace(' ','_')))
            await p.evaluate("document.querySelector('.fm-festa').click()"); await p.wait_for_timeout(900); atteso(await p.locator('.fm-festa').count()==0, nome+': un tocco chiude'); await s.detach()
        for caso in ((402,874,(62,34,0),'Tanti auguri, Carlo!','34px','telefono'),(390,844,(47,34,0),LUNGO,'34px','telefono, titolo molto lungo'),(874,402,(0,21,62),'Tanti auguri, Carlo!','34px','telefono di traverso'),
                     (834,1210,(24,20,0),'Tanti auguri, Carlo!','44px','iPad'),(1210,834,(24,20,0),LUNGO,'44px','iPad di traverso, titolo molto lungo'),(1376,1032,(24,20,0),'Tanti auguri, Carlo!','44px','iPad grande di traverso')): await misura(R,*caso)
        # con «Grandezza del testo: molto grande» (Impostazioni) tutta l'app è ingrandita, festa compresa
        await A.evaluate("applica(Object.assign(pref(), { testo: 'molto grande' }))")
        await misura(A,402,874,(62,34,0),'Oggi è il compleanno di Carlo!','34px','telefono con testo molto grande'); await misura(A,874,402,(0,21,62),'Tanti auguri, Carlo!','34px','telefono di traverso con testo molto grande')
        print('errori',eR,eA); await b.close()
asyncio.run(main())
