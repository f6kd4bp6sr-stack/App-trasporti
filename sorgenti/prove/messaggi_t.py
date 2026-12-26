import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
CON_MESSAGGI = True # la prova usa la chat: Regia dà il modulo «Messaggi»
import asyncio
"""Messaggi: una sola chat di famiglia. Tutti scrivono; ognuno modifica ed elimina i propri messaggi quando vuole;
reazione, risposta, fissato in alto, bozza. I messaggi a una sola persona della versione precedente non si vedono più."""
async def main():
    global ctx
    ctx=ctx3
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx(b); await R.set_viewport_size({'width':393,'height':852})
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        await R.evaluate("FM.impostaNome('b','Bice'); FM.impostaNome('c','Carlo'); FM.sync()"); await R.wait_for_timeout(1300)
        E,eE=await entra(b,R,'b'); await E.set_viewport_size({'width':393,'height':852}); C,eC=await entra(b,R,'c')
        togli="document.querySelectorAll('.benv,.fm-festa').forEach(x=>x.remove());"
        # un messaggio della versione precedente (a una sola persona): non deve comparire a nessuno
        await E.evaluate(togli+"FM.mio().msgs.push({id:'vecchio1',t:Date.now()-60000,a:'r',x:'Messaggio privato di prima'}); FM.invia('Stasera pizza?'); FM.sync()"); await E.wait_for_timeout(1500)
        await C.evaluate(togli+"FM.invia('Io ci sono, porto il dolce'); FM.sync()"); await C.wait_for_timeout(1500)
        await R.evaluate("FM.sync()"); await R.wait_for_timeout(1300)
        atteso(await R.evaluate("FM.nonLetti()")==2, 'Regia: due messaggi da leggere nella chat di famiglia')
        await R.click('#fmTab [data-t=messaggi]'); await R.wait_for_timeout(800)
        tx=lambda P: P.evaluate("[...document.querySelectorAll('.thread .msg')].map(m=>m.innerText.replace(/\\n/g,' ')).join(' || ')")
        t=await tx(R); print('chat Regia:', t)
        atteso('Stasera pizza?' in t and 'porto il dolce' in t and 'Bice' in t and 'Carlo' in t, 'la chat mostra i messaggi di tutti con il nome')
        atteso('privato di prima' not in t, 'i messaggi a una sola persona della versione precedente non si vedono')
        atteso(await R.evaluate("!document.querySelector('#fmLista,#fmCerca,[data-a=indietro],[data-a=nuovaApri]') && !!document.querySelector('#fmTxt')"), 'niente elenco di conversazioni: si apre subito la chat con la casella per scrivere')
        atteso(await R.evaluate("FM.nonLetti()")==0, 'chat aperta: tutto letto')
        # reazione, fissa, risposta con un rapido
        await R.locator('.thread .msg').first.click(); await R.wait_for_timeout(200)
        atteso(await R.evaluate("!document.querySelector('.azz [data-a=modifica],.azz [data-a=elimina]')"), 'sui messaggi degli altri niente modifica né elimina')
        await R.click('.azz [data-rz="❤️"]'); await R.wait_for_timeout(200)
        await R.locator('.thread .msg').first.click(); await R.click('.azz [data-a=fissa]'); await R.wait_for_timeout(200)
        await R.locator('.thread .msg').first.click(); await R.click('.azz [data-a=rispondi]'); await R.wait_for_timeout(200)
        await R.locator('.rapidi button', has_text='Ci sono').first.click(); await R.wait_for_timeout(100); await R.click('[data-a=invia]'); await R.wait_for_timeout(300)
        # modifica ed elimina i propri, senza limite di tempo
        await R.evaluate("FM.mio().msgs.push({id:'ieri1',t:Date.now()-26*3600000,a:'tutti',x:'Scritto ieri'}); FM.mio().msgs.sort((a,b)=>a.t-b.t)")
        await R.click('#fmTab [data-t=calendario]'); await R.wait_for_timeout(300); await R.click('#fmTab [data-t=messaggi]'); await R.wait_for_timeout(600)
        await R.locator('.thread .msg', has_text='Scritto ieri').click(); await R.click('.azz [data-a=modifica]'); await R.wait_for_timeout(200)
        await R.fill('#fmTxt','Scritto ieri e corretto oggi'); await R.click('[data-a=invia]'); await R.wait_for_timeout(300)
        t=await tx(R); atteso('Scritto ieri e corretto oggi' in t and 'modificato' in t, 'un proprio messaggio di ieri si modifica: '+t[:120])
        # si tocca il testo: a metà di una risposta corta c'è la citazione, che porta al messaggio citato
        await R.locator('.thread .msg.me').last.click(position={'x': 16, 'y': 52}); await R.click('.azz [data-a=modifica]'); await R.fill('#fmTxt','Sì, pizza alle 20!'); await R.click('[data-a=invia]'); await R.wait_for_timeout(300)
        await R.evaluate("FM.invia('Da cancellare')"); await R.click('#fmTab [data-t=calendario]'); await R.wait_for_timeout(300); await R.click('#fmTab [data-t=messaggi]'); await R.wait_for_timeout(600)
        await R.locator('.thread .msg', has_text='Da cancellare').click(); await R.click('.azz [data-a=elimina]'); await R.wait_for_timeout(400)
        # bozza
        await R.fill('#fmTxt','bozza da finire'); await R.dispatch_event('#fmTxt','input'); await R.wait_for_timeout(100)
        await R.click('#fmTab [data-t=calendario]'); await R.wait_for_timeout(300); await R.click('#fmTab [data-t=messaggi]'); await R.wait_for_timeout(600)
        atteso(await R.evaluate("document.querySelector('#fmTxt').value")=='bozza da finire', 'la bozza resta nella casella')
        await R.screenshot(path=os.path.join(TMP, 'm3_regia.png'))
        print('impaginazione Regia:', await R.evaluate(CHK)); atteso(not await R.evaluate(CHK), 'niente esce di lato nella chat (Regia)')
        await R.evaluate("FM.sync()"); await R.wait_for_timeout(1500); await E.evaluate("FM.sync()"); await E.wait_for_timeout(1500)
        await E.evaluate("apri('messaggi')"); await E.wait_for_timeout(800)
        t=await tx(E); f=await E.evaluate("(document.querySelector('.fisso')||{}).innerText||''"); print('B:', f.replace('\n',' '), '//', t)
        atteso('Sì, pizza alle 20!' in t and 'corretto oggi' in t and 'Da cancellare' not in t and '❤️' in t and '↩' in t, 'B vede risposta, reazione, modifiche; il messaggio eliminato non c\'è')
        atteso('Stasera pizza?' in f, 'B vede il messaggio fissato in alto')
        atteso('privato di prima' not in t, 'nemmeno chi l\'aveva scritto vede più il vecchio messaggio privato')
        await E.screenshot(path=os.path.join(TMP, 'm3_B.png'))
        print('impaginazione B:', await E.evaluate(CHK)); atteso(not await E.evaluate(CHK), 'niente esce di lato nella chat (B)')
        g=await E.evaluate("JSON.stringify({c:Math.round(document.querySelector('.compose2').getBoundingClientRect().bottom),nav:Math.round(document.querySelector('nav').getBoundingClientRect().top)})"); print('geom B:', g)
        # Regia: non esiste più «Messaggi di tutti»
        await R.click('#fmMenuBtn'); await R.wait_for_timeout(300)
        atteso('Messaggi di tutti' not in await R.evaluate("document.body.innerText"), 'in Regia non c\'è più «Messaggi di tutti»')
        print('errori',eE,eR,eC); await b.close()
asyncio.run(main())
