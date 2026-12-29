import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
CON_MESSAGGI = True # la prova usa la chat: Regia dà il modulo «Messaggi»
import asyncio
"""Chat di famiglia: 🍝 Proponi (riquadro con le risposte, appuntamento nel calendario, chi manca, promemoria in Oggi),
📊 Sondaggio (voto, «Deciso» che chiude e mette in alto, riapri), e le righe corte quando la cena è passata o il sondaggio è chiuso da un giorno."""
async def main():
    global ctx
    ctx=ctx3
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx(b); await R.set_viewport_size({'width':393,'height':852})
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.evaluate("localStorage.setItem('fm-r-natale26','1')") # la cena di Natale che Regia mette da sola in calendario qui non serve: il 23 dicembre sarebbe una seconda cena «di domani», con il suo promemoria
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        await R.evaluate("FM.impostaNome('b','Bice'); FM.impostaNome('c','Carlo'); FM.sync()"); await R.wait_for_timeout(1300)
        B,eB=await entra(b,R,'b'); await B.set_viewport_size({'width':393,'height':852}); C,eC=await entra(b,R,'c'); await C.set_viewport_size({'width':320,'height':667})
        togli="document.querySelectorAll('.benv,.fm-festa').forEach(x=>x.remove());"
        giro3=lambda: asyncio.gather()
        async def sinc(*P):
            for X in P: await X.evaluate("FM.sync()"); await X.wait_for_timeout(1300)
        tx=lambda P: P.evaluate("[...document.querySelectorAll('.thread .msg')].map(m=>m.innerText.replace(/\\n/g,' ')).join(' || ')")
        # --- B propone una cena per domani alle 20
        await B.evaluate(togli+"apri('messaggi')"); await B.wait_for_timeout(700)
        await B.click('[data-a=formProp]'); await B.wait_for_timeout(300)
        atteso(await B.evaluate("/T20:00$/.test(document.querySelector('#fmPq').value)"), 'il modulo parte da sabato alle 20')
        await B.evaluate("(()=>{const d=new Date();d.setDate(d.getDate()+1);const q=document.querySelector('#fmPq');q.value=FM.iso(d)+'T20:00';q.dispatchEvent(new Event('input',{bubbles:true}))})()")
        await B.fill('#fmPd','da noi'); await B.evaluate("window.dispatchEvent(new Event('fm-sync'))"); await B.wait_for_timeout(400)
        atteso(await B.evaluate("document.querySelector('#fmPd').value")=='da noi', 'il modulo della proposta resta com\'è dopo una sincronizzazione')
        await B.click('[data-a=proponi]'); await B.wait_for_timeout(500)
        t=await tx(B); print('B dopo la proposta:', t)
        atteso('Cena' in t and 'da noi' in t and 'Ci sono: tu' in t and 'Proponi tu' in t, 'la proposta compare come riquadro con chi c\'è')
        ev=await B.evaluate("JSON.stringify(FM.eventi().filter(x=>x.da==='b').map(x=>[x.k,x.d,x.per]))"); atteso(ev=='[["cena","da noi","tutti"]]', 'la proposta è anche nel calendario, per tutti: '+ev)
        await sinc(B,C,R)
        # --- C: promemoria in Oggi (è per domani e non ha risposto), risponde da lì
        await C.evaluate(togli+"apri('casa')"); await C.wait_for_timeout(700)
        p=await C.evaluate("(document.querySelector('.fm-prom')||{}).innerText||''"); print('promemoria C:', p.replace('\n',' | '))
        atteso('Cena di famiglia' in p and 'domani, 20:00 · da noi' in p and all(x in p for x in ('Ci sono','Forse','No')), 'in Oggi il promemoria del giorno prima, con i tre tasti: '+p)
        print('impaginazione Oggi C (320):', await C.evaluate(CHK)); atteso(not await C.evaluate(CHK), 'il promemoria non esce di lato a 320 punti')
        await C.screenshot(path=os.path.join(TMP,'p_oggiC.png'))
        await C.click('.fm-prom [data-prs=si]'); await C.wait_for_timeout(600)
        atteso(await C.evaluate("!document.querySelector('.fm-prom') && FM.daRispondere().length===0"), 'dopo la risposta il promemoria sparisce')
        await sinc(C,R)
        # --- Regia: vede chi c'è e chi manca, risponde, segna «Deciso»
        await R.click('#fmTab [data-t=oggi]'); await R.wait_for_timeout(600)
        atteso('domani, 20:00 · da noi' in await R.evaluate("(document.querySelector('.fm-prom')||{}).innerText||''"), 'promemoria anche nell\'Oggi di Regia')
        await R.click('#fmTab [data-t=messaggi]'); await R.wait_for_timeout(800)
        t=await tx(R); print('Regia:', t)
        atteso('Bice propone' in t and 'Ci sono: Bice, Carlo' in t and 'Manca: tu' in t, 'Regia vede chi c\'è e chi manca')
        await R.click('.msg.carta [data-rs=forse]'); await R.wait_for_timeout(400)
        t=await tx(R); atteso('Forse: tu' in t and 'Hanno risposto tutti' in t, 'la risposta dalla chat vale: '+t[:200])
        await R.click('.msg.carta [data-deciso]'); await R.wait_for_timeout(400)
        f=await R.evaluate("(document.querySelector('.fisso')||{}).innerText||''"); print('in alto:', f.replace('\n',' '))
        atteso('Deciso:' in f and 'Cena' in f and '20:00' in f and 'da noi' in f, '«Deciso» mette la cena in alto')
        # --- sondaggio di Regia
        await R.click('[data-a=formSond]'); await R.wait_for_timeout(300); await R.click('[data-a=chiedi]'); await R.wait_for_timeout(300)
        atteso(await R.evaluate("!!document.querySelector('.prform')"), 'sondaggio senza domanda: non parte')
        await R.fill('#fmSq','Cosa mangiamo?'); await R.fill('[data-so="0"]','Pizza'); await R.fill('[data-so="1"]','Sushi'); await R.fill('[data-so="2"]','Grigliata'); await R.click('[data-a=chiedi]'); await R.wait_for_timeout(500)
        await sinc(R,B,C)
        await B.evaluate("apri('messaggi')"); await B.wait_for_timeout(600); await C.evaluate("apri('messaggi')"); await C.wait_for_timeout(600)
        await B.locator('.sd-o', has_text='Pizza').click(); await B.wait_for_timeout(300); await C.locator('.sd-o', has_text='Sushi').click(); await C.wait_for_timeout(300)
        await C.locator('.sd-o', has_text='Pizza').click(); await C.wait_for_timeout(300)   # cambia idea: un voto solo
        print('impaginazione chat C (320):', await C.evaluate(CHK)); atteso(not await C.evaluate(CHK), 'riquadri della chat a 320 punti')
        await C.screenshot(path=os.path.join(TMP,'p_chatC.png'))
        await sinc(B,C,R)
        t=await tx(R); print('sondaggio in Regia:', t[-260:])
        atteso('Cosa mangiamo?' in t and 'Pizza 2 Bice, Carlo' in t and 'Manca: tu' in t and 'Sushi 1' not in t, 'voti contati, uno per persona')
        await R.locator('.msg.carta', has_text='Cosa mangiamo?').locator('[data-deciso]').click(); await R.wait_for_timeout(300)
        await R.locator('[data-decopz]', has_text='Pizza').click(); await R.wait_for_timeout(500)
        f=await R.evaluate("(document.querySelector('.fisso')||{}).innerText||''"); print('in alto:', f.replace('\n',' '))
        atteso('Deciso:' in f and 'Pizza' in f, '«Deciso» chiude il sondaggio e lo mette in alto')
        await R.screenshot(path=os.path.join(TMP,'p_regia.png'))
        await sinc(R,B)
        s=await B.evaluate("JSON.stringify([!!document.querySelector('.sd-o:not([disabled])'), (document.querySelector('.fisso')||{}).innerText.includes('Pizza'), !!document.querySelector('.sd-o.vince')])"); print('B dopo deciso:', s)
        atteso(s=='[false,true,true]', 'per gli altri il sondaggio è chiuso e la decisione è in alto')
        await B.evaluate("(()=>{const m=FM.messaggi().find(x=>x.sd);FM.vota(m.id,1)})()"); atteso(await B.evaluate("(()=>{const m=FM.messaggi().find(x=>x.sd);return FM.votiDi(m.id).b})()")==0, 'a sondaggio chiuso non si vota più')
        # riapri
        await R.click('[data-riapri]'); await R.wait_for_timeout(400)
        atteso(await R.evaluate("!!document.querySelector('.sd-o[data-voto]') && !document.querySelector('.fisso')"), 'riaperto: si vota di nuovo e non è più in alto')
        await R.locator('.msg.carta', has_text='Cosa mangiamo?').locator('[data-deciso]').click(); await R.locator('[data-decopz]', has_text='Pizza').click(); await R.wait_for_timeout(300)
        # --- pulizia: sondaggio deciso da più di un giorno e cena passata diventano una riga
        await R.evaluate("(()=>{const d=FM.mio().decisi;Object.keys(d).forEach(k=>d[k].t-=2*864e5)})()"); await B.evaluate("(()=>{const d=new Date();d.setDate(d.getDate()-1);FM.mio().cene[0].q=FM.iso(d)+'T20:00'})()")
        await sinc(R,B,R)
        await R.click('#fmTab [data-t=calendario]'); await R.wait_for_timeout(300); await R.click('#fmTab [data-t=messaggi]'); await R.wait_for_timeout(700)
        rg=await R.evaluate("[...document.querySelectorAll('.msg.riga')].map(x=>x.innerText).join(' || ')"); print('righe:', rg)
        atteso("c'erano in 2" in rg and 'Cosa mangiamo? → ✓ Pizza' in rg and await R.evaluate("!document.querySelector('.msg.carta')"), 'cena passata e sondaggio chiuso si riducono a una riga')
        # --- eliminare una proposta toglie anche l'appuntamento
        await B.evaluate("apri('messaggi')"); await B.wait_for_timeout(500); await B.locator('.msg.riga').first.click(); await B.wait_for_timeout(200)
        atteso(await B.evaluate("!document.querySelector('.azz [data-a=modifica]') && !!document.querySelector('.azz [data-a=elimina]')"), 'una proposta si elimina ma non si modifica')
        await B.click('.azz [data-a=elimina]'); await B.wait_for_timeout(500)
        atteso(await B.evaluate("FM.eventi().filter(x=>x.da==='b').length")==0, 'eliminata la proposta, sparisce anche dal calendario')
        # --- dati rovinati in un sondaggio: scartati
        await C.evaluate("FM.mio().msgs.push({id:'rotto1',t:Date.now(),a:'tutti',x:'sondaggio rotto',sd:{q:'<img src=x onerror=\"window._xss=1\">',o:'no'},ev:{a:1}}); FM.mio().voti={x:{i:'<b>',t:1}}; FM.sync()"); await C.wait_for_timeout(1400)
        n0=len(eR); await sinc(R); await R.click('#fmTab [data-t=calendario]'); await R.wait_for_timeout(300); await R.click('#fmTab [data-t=messaggi]'); await R.wait_for_timeout(700)
        atteso('sondaggio rotto' in await tx(R) and not await R.evaluate("!!window._xss") and len(eR)==n0, 'un sondaggio scritto male arriva come messaggio normale, senza errori')
        print('errori',eR,eB,eC); await b.close()
asyncio.run(main())
