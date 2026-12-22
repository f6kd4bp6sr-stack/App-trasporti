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
        E,eE=await entra(b,R,'b',linee=['4']); await E.evaluate("apri('casa')"); await E.wait_for_timeout(900); await E.evaluate(VIA)
        atteso(await E.evaluate("FM.suoni.acceso()") and await E.evaluate(REG)==[], 'i suoni partono accesi, e all\'avvio non suona niente')
        nomi=await E.evaluate("FM.suoni.nomi()"); male=await E.evaluate("FM.suoni.collauda()")
        atteso(all(n in nomi for n in ['barzellette','trasporti','tram','bus','metro','calcio','gol','fine','carte','mescola','dado-lancio','dado-urto','dado-fermo']) and male==[], f'tutte le ricette dei suoni si eseguono senza errori: {nomi} {male}')
        atteso(not await E.evaluate("FM.suoni.suona('non-esiste')"), 'un suono che non esiste non fa niente')
        n0=len(await E.evaluate(REG))
        await E.evaluate("apri('trasporti')"); await E.wait_for_timeout(700); r=(await E.evaluate(REG))[n0:]; atteso(r==['tram'], 'aprendo Muoviti sulla linea 4: la campanella del tram: '+str(r))
        await E.evaluate("apri('trasporti')"); await E.wait_for_timeout(300); atteso((await E.evaluate(REG))[n0:]==['tram'], 'se Muoviti è già aperta non risuona')
        await E.evaluate("[...document.querySelectorAll('.pgt button')].find(b=>/Metro/.test(b.innerText)).click()"); await E.wait_for_timeout(900)
        atteso((await E.evaluate(REG))[n0:]==['tram','metro'] and await E.evaluate("mezzoPagina(0)")=='tram', 'passando alla metro: le tre note delle porte; ogni mezzo ha il suo suono')
        await E.evaluate("[...document.querySelectorAll('.pgt button')].find(b=>/Cerca/.test(b.innerText)).click()"); await E.wait_for_timeout(700); atteso((await E.evaluate(REG))[n0:]==['tram','metro'], 'le pagine che non sono un mezzo (Cerca, che dal 12/12/2026 riunisce Fermate vicine e Linee) restano zitte')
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
        r0=await E.evaluate("FM.suoni.rifatti()"); await E.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); await E.mouse.click(5,5); await E.wait_for_timeout(300); r1=await E.evaluate("FM.suoni.rifatti()"); await E.mouse.click(5,5); await E.wait_for_timeout(200)
        atteso(r1==r0+1 and await E.evaluate("FM.suoni.rifatti()")==r1 and await E.evaluate("FM.suoni.suona('prova',{sempre:true})"), 'tornando nell\'app, al primo tocco l\'audio si rifà da capo (una volta sola) e i suoni ripartono: %d → %d'%(r0,r1))
        await E.evaluate("()=>{Object.defineProperty(document,'visibilityState',{configurable:true,get:()=>'hidden'});document.dispatchEvent(new Event('visibilitychange'))}"); await E.wait_for_timeout(200); st_n=await E.evaluate("FM.suoni.stato()")
        await E.evaluate("()=>{delete document.visibilityState;document.dispatchEvent(new Event('visibilitychange'))}"); await E.mouse.click(5,5); await E.wait_for_timeout(300)
        atteso(st_n=='' and await E.evaluate("FM.suoni.stato()")=='running' and await E.evaluate("FM.suoni.suona('prova',{sempre:true})"), 'schermo bloccato o app in secondo piano: l\'audio si chiude (niente riquadro «in riproduzione» sulla schermata di blocco) e al primo tocco riparte: «%s»'%st_n)
        r1=await E.evaluate("FM.suoni.rifatti()")
        await E.evaluate("document.querySelector('#impSuoni [data-a=\"suonoprova\"]').click()"); await E.wait_for_timeout(700); atteso(await E.evaluate("FM.suoni.rifatti()")==r1+1 and await E.evaluate("FM.suoni.stato()")=='running' and 'partito' in await E.inner_text('#impSuoniEsito'), '«Prova» rifà l\'audio e dice che il suono è partito: '+await E.inner_text('#impSuoniEsito'))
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
        # ---- Muoviti (10/12/2026): via la barra «Andata / Ritorno», le due paline del 10 con gli orari; i suoni dei mezzi e la scheda «Suoni» anche qui ----
        Mv=R; eM=eR; await R._c.route(re.compile(r'https://(www\.gtt|gpa\.madbob|api\.open-meteo).*'),gtt); await Mv.evaluate("document.querySelector('#fmTab [data-t=oggi]').click()"); await Mv.wait_for_timeout(400)
        await Mv.evaluate("document.querySelector('#fmTab [data-t=muoviti]').click()"); await Mv.wait_for_timeout(700); await Mv.evaluate("document.querySelectorAll('.pgt button')[0].click()"); await Mv.wait_for_timeout(900) # si apre sulla mappa: la linea è a un tocco
        atteso(await Mv.evaluate("getComputedStyle(document.querySelector('.sw')).display")=='none' and await Mv.locator('#due10 .p10').count()==2, 'Muoviti: la barra arancione «Andata / Ritorno» non c\'è più; al suo posto le due paline del 10')
        pp=await Mv.evaluate("[...document.querySelectorAll('#due10 .p10')].map(b=>[b.dataset.dir10,b.getAttribute('aria-pressed'),b.innerText.replace(/\\s+/g,' ').trim()])")
        atteso([x[0] for x in pp]==['A','R'] and 'Statuto Cap' in pp[0][2] and '951' in pp[0][2] and 'Caprera' in pp[1][2] and '387' in pp[1][2] and sorted(x[1] for x in pp)==['false','true'] and all('reali, aggiornati alle' in x[2] for x in pp), 'andata (Statuto Cap, 951) e ritorno (Caprera, 387), una delle due scelta; dal 12/12/2026 aprendo Muoviti gli orari reali si chiedono da soli: '+str(pp))
        h4p=hhmm(4); await Mv.evaluate("document.querySelector('[data-aggora]').click()"); await Mv.wait_for_timeout(1800)
        pp=await Mv.evaluate("[...document.querySelectorAll('#due10 .p10')].map(b=>b.innerText.replace(/\\s+/g,' ').trim())"); h4=hhmm(4)
        atteso(all('reali, aggiornati alle' in x and (h4 in x or h4p in x) and '●' in x and 'progr.' in x for x in pp), 'la riga di stato (prima «Aggiorna orario»), toccata, chiede a GTT tutte e due le paline: passaggi reali (●) e programmati, con l\'ora dell\'aggiornamento: '+str(pp))
        altra='R' if await Mv.evaluate("document.querySelector('#due10 .p10[aria-pressed=true]').dataset.dir10")=='A' else 'A'; s0=await Mv.inner_text('#sum')
        await Mv.evaluate("(d)=>document.querySelector('#due10 [data-dir10=\"'+d+'\"]').click()", altra); await Mv.wait_for_timeout(400)
        atteso(await Mv.evaluate("document.querySelector('#due10 .p10[aria-pressed=true]').dataset.dir10")==altra and await Mv.inner_text('#sum')!=s0 and not await Mv.evaluate(CHK), 'toccando l\'altra palina il piano e il percorso seguono quella; pagina a posto: '+str(await Mv.evaluate(CHK)))
        rg=await Mv.evaluate("FM.suoni.registro()"); atteso('tram' in rg, 'Muoviti: aprendo i mezzi sul tram 10 suona il tram: '+str(rg[-4:]))
        await Mv.click('.pgt [data-p="1"]'); await Mv.wait_for_timeout(500); await Mv.click('.pgt [data-g="m"]'); await Mv.wait_for_timeout(500); rg=await Mv.evaluate("FM.suoni.registro()")
        atteso(rg[-2:]==['bus','metro'], 'Muoviti: cambiando pagina suona il mezzo di quella pagina (bus, poi metro): '+str(rg[-4:]))
        await Mv.evaluate("document.querySelector('#fmTab [data-t=oggi]').click()"); await Mv.wait_for_timeout(400); await Mv.click('#fmMenuBtn'); await Mv.wait_for_timeout(300); await Mv.evaluate("[...document.querySelectorAll('#fmMenuV button')].find(b=>/Impostazioni/.test(b.innerText)).click()"); await Mv.wait_for_timeout(600)
        t=await Mv.inner_text('#impSuoni'); atteso('Accesi' in t and 'silenzioso' in t and await Mv.locator('#impSuoni [data-a="suonoprova"]').count()==1, 'Muoviti: nelle Impostazioni c\'è la scheda «Suoni», che ricorda il tasto del silenzioso')
        await Mv.evaluate("document.querySelector('#impSuoni [data-a=\"suonoprova\"]').click()"); await Mv.wait_for_timeout(700); t=await Mv.inner_text('#impSuoniEsito'); rg=await Mv.evaluate("FM.suoni.registro()")
        atteso(rg[-1]=='prova' and ('partito' in t or 'tocca di nuovo' in t), '«Prova» suona e dice com\'è andata: '+t)
        await Mv.evaluate("document.querySelector('#impSuoni [data-a=\"suoni\"]').click()"); await Mv.wait_for_timeout(300); atteso('Spenti' in await Mv.inner_text('#impSuoni') and not await Mv.evaluate("FM.suoni.acceso()"), 'Muoviti: «Spegni i suoni» li spegne'); await Mv.evaluate("document.querySelector('#impSuoni [data-a=\"suoni\"]').click()"); await Mv.wait_for_timeout(300)
        # «anche col silenzioso»: dove l'iPhone lo permette la sessione audio diventa «playback» (qui finta)
        await Mv.evaluate("Object.defineProperty(navigator,'audioSession',{value:{type:'auto'},configurable:true})"); await Mv.evaluate("document.querySelector('#fmTab [data-t=oggi]').click()"); await Mv.wait_for_timeout(300); await Mv.click('#fmMenuBtn'); await Mv.wait_for_timeout(300); await Mv.evaluate("[...document.querySelectorAll('#fmMenuV button')].find(b=>/Impostazioni/.test(b.innerText)).click()"); await Mv.wait_for_timeout(600)
        atteso(await Mv.locator('#impSuoni [data-a="suonoforte"]').count()==1 and await Mv.get_attribute('#impSuoni [data-a="suonoforte"]','aria-pressed')=='false' and await Mv.evaluate("navigator.audioSession.type")=='auto', 'dove si può c\'è «Anche col silenzioso», spento di partenza')
        await Mv.evaluate("document.querySelector('#impSuoni [data-a=\"suonoforte\"]').click()"); await Mv.wait_for_timeout(300)
        atteso(await Mv.evaluate("navigator.audioSession.type")=='playback' and await Mv.get_attribute('#impSuoni [data-a="suonoforte"]','aria-pressed')=='true' and 'anche con il silenzioso' in await Mv.inner_text('#impSuoni'), 'acceso: la sessione audio diventa «playback» e i suoni si sentono anche col silenzioso')
        await Mv.evaluate("document.querySelector('#impSuoni [data-a=\"suonoforte\"]').click()"); await Mv.wait_for_timeout(300); atteso(await Mv.evaluate("navigator.audioSession.type")=='auto' and not await Mv.evaluate(CHK), 'rispento torna com\'era; pagina a posto')
        print('errori',eR,eE); await b.close()
asyncio.run(main())
