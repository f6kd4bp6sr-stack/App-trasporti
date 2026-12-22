import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio
"""La dimostrazione (#demo) delle app personali e la pagina «Come funziona» alla prima apertura.
Demo: famiglia finta, nessuna richiesta a GitHub, memoria a parte; non parte se l'app vera è già collegata."""
async def main():
    global ctx
    ctx=ctx3
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); c=await b.new_context(viewport={'width':393,'height':852},has_touch=True,geolocation={'latitude':45.0711,'longitude':7.6857},permissions=['geolocation'])
        D=await c.new_page(); eD=[]; rq=[]; D.on('pageerror',lambda e:eD.append(str(e))); D.on('request',lambda r:rq.append(r.url)); D.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
        await c.route(re.compile(r'https://.*'), lambda r: r.abort())
        SEZ={}
        for k in 'abcdef':
            await D.goto('about:blank'); await D.goto(f'http://localhost:8766/family/{k}/#demo'); await D.wait_for_timeout(1000)
            atteso(await D.evaluate("FM.demo===true && FM.cfg().demo===true && location.hash===''"), f'{k}: la dimostrazione parte e toglie #demo dall\'indirizzo')
            atteso('Installa Family' not in await D.inner_text('#main'), f'{k}: nella dimostrazione non si chiede di installare')
            for _ in range(8):
                if await D.locator('[data-a=ok]').count(): await D.click('[data-a=ok]'); await D.wait_for_timeout(300)
            await D.wait_for_timeout(1400)
            atteso(await D.evaluate("!!document.querySelector('.fm-busta')"), f'{k}: alla prima apertura la busta con la lettera')
            await D.evaluate("document.querySelector('.fb-busta').click()"); await D.wait_for_timeout(2300); await D.evaluate("document.querySelector('.fb-entra').click()"); await D.wait_for_timeout(900)
            await D.evaluate("document.querySelectorAll('.benv,.fm-festa').forEach(x=>x.remove())")
            t=await D.inner_text('#main'); atteso(await D.evaluate("pagina")=='guida' and 'La tua lettera' in t and 'Come funziona la tua app' in t and 'lettera di prova' in t and 'Ho capito, entro' in t, f'{k}: poi la pagina con la lettera e come funziona l\'app')
            sez=await D.evaluate("JSON.stringify(sezioniAttive().map(s=>FM.idsSezione(s)))"); SEZ[k]=sez; voci=await D.evaluate("[...document.querySelectorAll('.g-voce')].length"); print(k, 'sezioni:', sez, '| voci della guida:', voci)
            atteso(voci>=7 and not await D.evaluate(CHK), f'{k}: guida completa e impaginata')
            if k=='b': await D.screenshot(path=os.path.join(TMP,'dimo_guida.png'), full_page=True)
            await D.click('[data-g=messaggi]'); await D.wait_for_timeout(800)
            atteso(await D.evaluate("document.querySelectorAll('.thread .msg.carta').length")==2 and await D.evaluate("!!document.querySelector('#demoP')"), f'{k}: nella chat finta una proposta e un sondaggio; etichetta «Demo»')
            await D.click('.msg.carta [data-rs=si]'); await D.wait_for_timeout(300); await D.fill('#fmTxt','Prova'); await D.click('[data-a=invia]'); await D.wait_for_timeout(300)
            atteso('Prova' in await D.inner_text('.thread'), f'{k}: nella dimostrazione si può scrivere e rispondere')
            await D.evaluate("apri('trasporti')"); await D.wait_for_timeout(1500); await D.evaluate("apri('casa')"); await D.wait_for_timeout(600); atteso('Ciao' in await D.inner_text('#main'), f'{k}: Oggi si apre')
            vere=await D.evaluate("Object.keys(localStorage).filter(x=>x.startsWith('fm-%s-')).join(',')" % k); atteso(vere=='', f'{k}: la dimostrazione non scrive nella memoria dell\'app vera ({vere})')
        atteso(SEZ['e']=='[["turni","calcio"]]', 'e: nella dimostrazione ci sono i turni e il calcio: '+SEZ['e'])
        atteso(SEZ['f']=='[["calcio","carte"]]', 'f: nella dimostrazione ci sono il calcio e le carte: '+SEZ['f'])
        gh_=[u for u in rq if 'github' in u]; atteso(not gh_, 'la dimostrazione non contatta GitHub: '+str(gh_[:2]))
        # ricomincia
        await D.click('#demoP'); await D.wait_for_timeout(1500); atteso(await D.evaluate("FM.demo===true") and 'Benvenuto' in await D.inner_text('#main'), '«Demo ↻» ricomincia da capo')
        # con l'app vera già collegata nello stesso browser la dimostrazione non parte
        R,eR=await ctx(b); await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        await R.evaluate("FM.impostaNome('b','Bice'); FM.salvaLettera('b','Cara Bice, lettera vera di prova.'); FM.consegnaLettera('b',true); FM.sync()"); await R.wait_for_timeout(1400)
        E,eE=await entra(b,R,'b',guida=True); await E.set_viewport_size({'width':393,'height':852}); await E.wait_for_timeout(1800)
        # app vera, prima apertura: busta, poi «Come funziona» con la lettera vera
        atteso(await E.evaluate("!!document.querySelector('.fm-busta')"), 'app vera: alla prima apertura la busta')
        await E.evaluate("document.querySelector('.fb-busta').click()"); await E.wait_for_timeout(2300); await E.evaluate("document.querySelector('.fb-entra').click()"); await E.wait_for_timeout(900); await E.evaluate("document.querySelectorAll('.benv,.fm-festa').forEach(x=>x.remove())")
        t=await E.inner_text('#main'); atteso(await E.evaluate("pagina")=='guida' and 'lettera vera di prova' in t and 'Come funziona la tua app' in t, 'app vera: la prima pagina è la lettera con la spiegazione')
        await E.click('[data-g=casa]'); await E.wait_for_timeout(500); await E.reload(); await E.wait_for_timeout(1500); await E.evaluate("document.querySelectorAll('.benv,.fm-festa').forEach(x=>x.remove())")
        atteso(await E.evaluate("pagina")!='guida', 'dalla seconda apertura si parte dalla pagina solita')
        await E.evaluate("apriMenu()"); await E.wait_for_timeout(300); atteso('Come funziona' in await E.inner_text('#menuV'), '«Come funziona» resta nel menu')
        await E.goto(E.url.split('#')[0]+'#demo'); await E.reload(); await E.wait_for_timeout(1200)
        atteso(await E.evaluate("FM.demo===false && FM.cfg().token==='ghp_test'"), 'con l\'app vera collegata, #demo viene ignorato')
        print('errori',eD,eR,eE); await b.close()
asyncio.run(main())
