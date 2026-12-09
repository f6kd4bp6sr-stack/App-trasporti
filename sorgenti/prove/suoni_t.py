import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio
"""I suoni (FM.suoni, creati con Web Audio: nessun file): ogni ricetta si esegue senza errori, all'avvio non suona niente,
aprendo Muoviti e gli ampliamenti che ne hanno uno parte il suono giusto (una volta sola), da Impostazioni si spengono e si riaccendono.
(Il fischio al gol è provato in calcio_t, i dadi e le carte in carte_t.)"""
VIA="document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove())"
REG="FM.suoni.registro()"
async def main():
    global ctx
    ctx=ctx3
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx(b)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        E,eE=await entra(b,R,'b'); await E.evaluate("apri('casa')"); await E.wait_for_timeout(900); await E.evaluate(VIA)
        atteso(await E.evaluate("FM.suoni.acceso()") and await E.evaluate(REG)==[], 'i suoni partono accesi, e all\'avvio non suona niente')
        nomi=await E.evaluate("FM.suoni.nomi()"); male=await E.evaluate("FM.suoni.collauda()")
        atteso(all(n in nomi for n in ['barzellette','trasporti','tram','bus','metro','calcio','gol','fine','carte','mescola','dado-lancio','dado-urto','dado-fermo']) and male==[], f'tutte le ricette dei suoni si eseguono senza errori: {nomi} {male}')
        atteso(not await E.evaluate("FM.suoni.suona('non-esiste')"), 'un suono che non esiste non fa niente')
        n0=len(await E.evaluate(REG))
        await E.evaluate("apri('trasporti')"); await E.wait_for_timeout(700); r=(await E.evaluate(REG))[n0:]; atteso(r==['tram'], 'aprendo Muoviti sulla linea 4: la campanella del tram: '+str(r))
        await E.evaluate("apri('trasporti')"); await E.wait_for_timeout(300); atteso((await E.evaluate(REG))[n0:]==['tram'], 'se Muoviti è già aperta non risuona')
        await E.evaluate("[...document.querySelectorAll('.pgt button')].find(b=>/Metro/.test(b.innerText)).click()"); await E.wait_for_timeout(900)
        atteso((await E.evaluate(REG))[n0:]==['tram','metro'] and await E.evaluate("mezzoPagina(0)")=='tram', 'passando alla metro: le tre note delle porte; ogni mezzo ha il suo suono')
        await E.evaluate("[...document.querySelectorAll('.pgt button')].find(b=>/Fermate/.test(b.innerText)).click()"); await E.wait_for_timeout(700); atteso((await E.evaluate(REG))[n0:]==['tram','metro'], 'le pagine che non sono un mezzo restano zitte')
        await E.evaluate("apri('casa')"); await E.wait_for_timeout(400); await E.evaluate("apriAmpliamento('angolo','barzellette')"); await E.wait_for_timeout(1200); await E.evaluate(VIA)
        r=(await E.evaluate(REG))[n0:]; atteso(r==['tram','metro','barzellette'], 'aprendo le Barzellette: il «ba-dum-tss»: '+str(r))
        await E.evaluate("apriAmpliamento('angolo','barzellette')"); await E.wait_for_timeout(500); atteso((await E.evaluate(REG))[n0:]==['tram','metro','barzellette'], 'se le Barzellette sono già aperte non risuona')
        await E.evaluate("apriAmpliamento('angolo','settimana')"); await E.wait_for_timeout(700); atteso((await E.evaluate(REG))[n0:]==['tram','metro','barzellette'], 'un ampliamento senza suono resta zitto')
        # Impostazioni: spegni e riaccendi
        await E.evaluate("apri('imp')"); await E.wait_for_timeout(700); await E.evaluate(VIA)
        t=await E.inner_text('#impSuoni'); atteso('Suoni' in t and 'Accesi' in t and await E.locator('#impSuoni [data-a="suonoprova"]').count()==1, 'in Impostazioni c\'è la scheda dei suoni, con «Prova»')
        await E.evaluate("document.querySelector('#impSuoni [data-a=\"suoni\"]').click()"); await E.wait_for_timeout(400)
        atteso(not await E.evaluate("FM.suoni.acceso()") and 'Spenti' in await E.inner_text('#impSuoni') and not await E.evaluate("FM.suoni.suona('trasporti',{sempre:true})"), '«spegni i suoni»: non suona più niente')
        await E.reload(); await E.wait_for_timeout(2500); atteso(not await E.evaluate("FM.suoni.acceso()"), 'la scelta resta anche riaprendo l\'app')
        await E.evaluate("apri('imp')"); await E.wait_for_timeout(700); await E.evaluate(VIA); await E.evaluate("document.querySelector('#impSuoni [data-a=\"suoni\"]').click()"); await E.wait_for_timeout(400)
        atteso(await E.evaluate("FM.suoni.acceso()") and 'prova' in await E.evaluate(REG), '«accendi i suoni» li riaccende e ne fa sentire uno')
        for W in (390,320):
            await E.set_viewport_size({'width':W,'height':844 if W>380 else 568}); await E.wait_for_timeout(300); pr=await E.evaluate(CHK); atteso(not pr, f'Impostazioni a {W} punti: {pr}')
        # ---- il movimento: cambiando pagina le prime parti entrano una dopo l'altra e poi tornano ferme; con «Riduci movimento» niente ----
        atteso(await E.evaluate("apri('casa'); entrata()")==0, 'durante le prove automatiche (e per chi non lo vuole) nessun movimento')
        await E.evaluate("window.FM_MUOVI=true"); await E.evaluate("apri('calendario')"); await E.wait_for_timeout(120)
        mv=await E.evaluate("[...document.querySelectorAll('.fm-entra')].map(x=>getComputedStyle(x).animationName+'|'+x.style.getPropertyValue('--k'))")
        atteso(len(mv)>=1 and all(x.startswith('fmEntra|') for x in mv) and len({x for x in mv})==len(mv) and len(mv)<=9, 'cambiando pagina le prime parti entrano una dopo l\'altra: '+str(mv))
        await E.wait_for_timeout(1100); atteso(await E.locator('.fm-entra').count()==0 and not await E.evaluate(CHK), 'finito il movimento tutto torna fermo e a posto')
        await E.evaluate("document.body.style.minHeight='3000px'; scrollTo(0,300); window.dispatchEvent(new Event('scroll'))"); await E.wait_for_timeout(200); g1=await E.evaluate("document.querySelector('header').classList.contains('giu')")
        await E.evaluate("scrollTo(0,0); window.dispatchEvent(new Event('scroll'))"); await E.wait_for_timeout(200); atteso(g1 and not await E.evaluate("document.querySelector('header').classList.contains('giu')"), 'scorrendo, la testata prende un filo d\'ombra; in cima la perde'); await E.evaluate("document.body.style.minHeight=''")
        await E.emulate_media(reduced_motion='reduce'); atteso(await E.evaluate("apri('casa'); entrata()")==0 and await E.locator('.fm-entra').count()==0, 'con «Riduci movimento» le pagine cambiano senza animazioni'); await E.emulate_media(reduced_motion='no-preference'); await E.evaluate("window.FM_MUOVI=false")
        print('errori',eR,eE); await b.close()
asyncio.run(main())
