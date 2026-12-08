import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio
"""Le correzioni fatte prima di pubblicare: due dispositivi della stessa persona, conversazione che si aggiorna mentre si scrive,
modulo del calendario che non si azzera, lettere in bozza che restano sul telefono di Regia, busta che torna se non è stata chiusa,
catalogo dei moduli scaricato una volta sola."""
async def main():
    global ctx
    ctx=ctx3
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx(b); await R.set_viewport_size({'width':393,'height':852})
        cat=[0]; R.on('request', lambda q: cat.__setitem__(0, cat[0]+(1 if 'catalogo.json' in q.url else 0)))
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        await R.evaluate("FM.impostaNome('a','Anna'); FM.sync()"); await R.wait_for_timeout(1300)
        # --- secondo dispositivo di Regia (come l'iPad): stessa lettera, stesso spazio
        link=await R.evaluate("FM.linkInstallazione('r')")
        R2,eR2=await ctx(b); await R2.goto('http://localhost:8766/muoviti/'); await R2.wait_for_timeout(800)
        await R2.evaluate("(c)=>{FM.collega(c); return FM.sync()}", link[link.index('#')+1:]); await R2.wait_for_timeout(1500)
        atteso(await R2.evaluate("FM.nome('a')")=='Anna', 'il secondo dispositivo di Regia riceve i nomi già scritti')
        await R.evaluate("FM.impostaNome('b','Bice')"); await R2.evaluate("FM.impostaCompleanno('c','03-15'); FM.impostaNome('d','Dario')")
        await R.evaluate("FM.sync()"); await R.wait_for_timeout(1300); await R2.evaluate("FM.sync()"); await R2.wait_for_timeout(1300)
        await R.evaluate("FM.sync()"); await R.wait_for_timeout(1300); await R2.evaluate("FM.sync()"); await R2.wait_for_timeout(1300)
        st=lambda P: P.evaluate("JSON.stringify([FM.nome('a'),FM.nome('b'),FM.nome('d'),FM.compleanni().c||''])")
        s1,s2=await st(R),await st(R2); print('due dispositivi:', s1, s2)
        atteso(s1==s2=='["Anna","Bice","Dario","03-15"]', 'due dispositivi di Regia arrivano agli stessi dati senza perdere niente: '+s1+' / '+s2)
        # --- lettere: la bozza resta sul telefono di Regia
        await R.evaluate("FM.salvaLettera('b','Cara Bice, lettera di prova'); FM.sync()"); await R.wait_for_timeout(1300)
        E,eE=await entra(b,R,'b'); await E.set_viewport_size({'width':393,'height':852}); await E.wait_for_timeout(1500)
        atteso(await E.evaluate("Object.keys((FM.tutti().r||{}).lettere||{}).length")==0, 'lettera in bozza: nei dati condivisi non c\'è')
        atteso(not await E.evaluate("!!document.querySelector('.fm-busta')"), 'lettera in bozza: nessuna busta')
        await R.evaluate("FM.consegnaLettera('b',true); FM.sync()"); await R.wait_for_timeout(1300)
        await E.evaluate("FM.sync()"); await E.wait_for_timeout(1300); await E.reload(); await E.wait_for_timeout(2500)
        atteso(await E.evaluate("!!document.querySelector('.fm-busta')"), 'lettera consegnata: la busta compare')
        await E.reload(); await E.wait_for_timeout(2500)
        atteso(await E.evaluate("!!document.querySelector('.fm-busta')"), 'busta non chiusa: dopo un ricaricamento torna')
        await E.evaluate("document.querySelector('.fb-busta').click()"); await E.wait_for_timeout(2500)  # la busta ondeggia: il tocco si dà da codice
        atteso(not await E.evaluate("!!document.querySelector('.benv')"), 'con la busta aperta non compare altro sopra')
        await E.evaluate("document.querySelector('.fb-entra').click()"); await E.wait_for_timeout(1500)
        await E.reload(); await E.wait_for_timeout(2500)
        atteso(not await E.evaluate("!!document.querySelector('.fm-busta')"), 'busta chiusa: non torna')
        await E.evaluate("document.querySelectorAll('.benv,.fm-festa').forEach(x=>x.remove())")
        # --- conversazione: i messaggi arrivano anche mentre si scrive, e una bozza lasciata lì non blocca
        await R.evaluate("FM.invia('b','Primo messaggio'); FM.sync()"); await R.wait_for_timeout(1300)
        await E.evaluate("FM.sync()"); await E.wait_for_timeout(1300)
        atteso(await E.evaluate("FM.nonLetti()")>=1, 'messaggio nuovo: risulta da leggere')
        await E.evaluate("apri('messaggi')"); await E.wait_for_timeout(600); await E.locator('#fmLista [data-k]').first.click(); await E.wait_for_timeout(600)
        atteso(await E.evaluate("FM.nonLetti()")==0, 'conversazione aperta: risulta letta')
        await E.click('#fmTxt'); await E.keyboard.type('sto scrivendo'); nodo=await E.evaluate("window._ta=document.querySelector('#fmTxt'),1")
        await R.evaluate("FM.invia('b','Secondo messaggio'); FM.sync()"); await R.wait_for_timeout(1300)
        await E.evaluate("FM.sync()"); await E.wait_for_timeout(1500)
        s=await E.evaluate("JSON.stringify([document.querySelector('.thread').innerText.includes('Secondo messaggio'), document.activeElement===window._ta, window._ta.value, window._ta.isConnected])")
        print('mentre scrive:', s); atteso(s=='[true,true,"sto scrivendo",true]', 'mentre si scrive il messaggio nuovo arriva e la casella resta com\'è: '+s)
        await E.keyboard.type(' ancora'); atteso(await E.evaluate("document.querySelector('#fmTxt').value")=='sto scrivendo ancora', 'si continua a scrivere dopo l\'arrivo del messaggio')
        await E.evaluate("document.activeElement.blur()"); await E.wait_for_timeout(200)
        await R.evaluate("FM.invia('b','Terzo messaggio'); FM.sync()"); await R.wait_for_timeout(1300)
        await E.evaluate("FM.sync()"); await E.wait_for_timeout(1500)
        s=await E.evaluate("JSON.stringify([document.querySelector('.thread').innerText.includes('Terzo messaggio'), document.querySelector('#fmTxt').value])")
        print('bozza ferma:', s); atteso(s=='[true,"sto scrivendo ancora"]', 'una bozza lasciata nella casella non blocca i messaggi nuovi: '+s)
        await E.reload(); await E.wait_for_timeout(2000)
        atteso(await E.evaluate("FM.nonLetti()")==0, 'dopo aver riaperto l\'app i messaggi letti restano letti')
        # --- calendario: il modulo «＋ Nuovo» non si azzera con una sincronizzazione
        await E.evaluate("document.querySelectorAll('.benv,.fm-festa').forEach(x=>x.remove()); apri('calendario')"); await E.wait_for_timeout(700)
        await E.locator('[data-pag]').nth(1).click(); await E.wait_for_timeout(600)
        await E.evaluate("(()=>{const q=document.querySelector('#fmCq');q.value='2027-01-06T20:30';q.dispatchEvent(new Event('change',{bubbles:true}));window._q=q})()")
        await R.evaluate("FM.invia('b','Quarto'); FM.sync()"); await R.wait_for_timeout(1300); await E.evaluate("FM.sync()"); await E.wait_for_timeout(1500)
        s=await E.evaluate("JSON.stringify([window._q.isConnected, document.querySelector('#fmCq').value])"); print('modulo calendario:', s)
        atteso(s=='[true,"2027-01-06T20:30"]', 'il modulo «＋ Nuovo» del calendario resta com\'è dopo una sincronizzazione: '+s)
        # --- Regia → Moduli: il catalogo si scarica una volta sola
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=ampliamenti]'); await R.wait_for_timeout(900); n1=cat[0]
        for _ in range(3): await R.evaluate("window.dispatchEvent(new Event('fm-sync'))"); await R.wait_for_timeout(400)
        print('catalogo scaricato', n1, '→', cat[0], 'volte'); atteso(n1>=1 and cat[0]==n1, 'il catalogo dei moduli non si riscarica a ogni sincronizzazione')
        atteso(not await R.evaluate("document.querySelector('#fmRegia').innerText.includes('Carico il catalogo')"), 'la pagina Moduli è disegnata')
        print('errori',eR,eR2,eE); atteso(not (eR or eR2 or eE), 'nessun errore nelle pagine')
        # --- dati rovinati (o scritti apposta) in arrivo da un altro telefono: Regia non si rompe e non li mostra come pagina
        await E.evaluate("""(()=>{const m=FM.mio(); m.uso={g:{'2026-12-08':'<img src=x onerror="window._xss=1">'},s:{casa:'<b id="xss">x</b>',messaggi:7}};
          m.cene=[{id:'zz1',q:'non una data',n:'<i id="xss2">x</i>',t:Date.now()}]; m.prof={interessi:'non un elenco'}; m.reaz='x'; m.fiss=7; m.lettere=[1,2]; return FM.sync()})()"""); await E.wait_for_timeout(1500)
        n0=len(eR); await R.evaluate("FM.sync()"); await R.wait_for_timeout(1500)
        await R.click('#fmMenuBtn'); await R.wait_for_timeout(200); await R.click('#fmMenuV [data-k=stat]'); await R.wait_for_timeout(800)
        await R.click('#fmTab [data-t=calendario]'); await R.wait_for_timeout(700)
        x=await R.evaluate("JSON.stringify([!!window._xss, !!document.querySelector('#xss,#xss2'), JSON.stringify((FM.tutti().b||{}).cene), JSON.stringify((FM.tutti().b||{}).uso)])"); print('dati rovinati:', x, eR[n0:])
        atteso(x.startswith('[false,false,"[]"') and '<' not in x and len(eR)==n0, 'dati rovinati da un altro telefono: scartati, nessun errore: '+x)
        await b.close()
asyncio.run(main())
