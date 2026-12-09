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
        atteso(all(n in nomi for n in ['barzellette','trasporti','calcio','gol','fine','carte','mescola','dado-lancio','dado-urto','dado-fermo']) and male==[], f'tutte le ricette dei suoni si eseguono senza errori: {nomi} {male}')
        atteso(not await E.evaluate("FM.suoni.suona('non-esiste')"), 'un suono che non esiste non fa niente')
        n0=len(await E.evaluate(REG))
        await E.evaluate("apri('trasporti')"); await E.wait_for_timeout(700); r=(await E.evaluate(REG))[n0:]; atteso(r==['trasporti'], 'aprendo Muoviti: la campanella del tram: '+str(r))
        await E.evaluate("apri('trasporti')"); await E.wait_for_timeout(300); atteso((await E.evaluate(REG))[n0:]==['trasporti'], 'se Muoviti è già aperta non risuona')
        await E.evaluate("apri('casa')"); await E.wait_for_timeout(400); await E.evaluate("apriAmpliamento('angolo','barzellette')"); await E.wait_for_timeout(1200); await E.evaluate(VIA)
        r=(await E.evaluate(REG))[n0:]; atteso(r==['trasporti','barzellette'], 'aprendo le Barzellette: il «ba-dum-tss»: '+str(r))
        await E.evaluate("apriAmpliamento('angolo','barzellette')"); await E.wait_for_timeout(500); atteso((await E.evaluate(REG))[n0:]==['trasporti','barzellette'], 'se le Barzellette sono già aperte non risuona')
        await E.evaluate("apriAmpliamento('angolo','settimana')"); await E.wait_for_timeout(700); atteso((await E.evaluate(REG))[n0:]==['trasporti','barzellette'], 'un ampliamento senza suono resta zitto')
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
        print('errori',eR,eE); await b.close()
asyncio.run(main())
