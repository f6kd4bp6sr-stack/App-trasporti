import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio
"""Sfondi di pagina (11/12/2026): la città vista dall'alto sotto i trasporti, la carta da lettere sotto i messaggi, la pergamena sotto le Carte.
Nell'app personale un velo fermo sotto tutta la pagina, solo in quelle due pagine; chi ha scelto una sua foto tiene la foto.
Nell'app di Marco: la città dentro lo sfondo di Muoviti, la carta dentro il pannello di Family (ferma mentre la pagina scorre)."""
VIA="document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove())"
SF="""(()=>{const c=document.getElementById('fmSf'),h=document.documentElement;return c?[c.dataset.t,c.parentNode===document.body,getComputedStyle(c).position,getComputedStyle(c).zIndex,
  h.classList.contains('sf-su'),h.classList.contains('sf-citta'),h.classList.contains('sf-carta'),!!c.querySelector('svg pattern'),Math.round(c.firstChild.getBoundingClientRect().height)>=innerHeight-1]:null})()"""
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx(b)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        E,eE=await entra(b,R,'e'); await E.set_viewport_size({'width':393,'height':852}); await E.evaluate(VIA)
        # ---- app personale ----
        await E.evaluate("apri('casa')"); await E.wait_for_timeout(500); atteso(await E.evaluate(SF) is None and not await E.evaluate("document.documentElement.classList.contains('sf-su')"), 'in «Oggi» nessuno sfondo di pagina')
        await E.evaluate("apri('trasporti')"); await E.wait_for_timeout(900); s=await E.evaluate(SF)
        atteso(s==['citta',True,'fixed','-1',True,True,False,True,True], 'nei trasporti la città vista dall\'alto, ferma sotto tutta la pagina: '+str(s))
        atteso(await E.evaluate("getComputedStyle(document.body).backgroundColor")=='rgba(0, 0, 0, 0)' and await E.evaluate("(()=>{const c=document.querySelector('#main .card');return !c||/rgba|color\\(/.test(getComputedStyle(c).backgroundColor)})()"), 'la pagina lascia vedere lo sfondo e le schede sono un po\' trasparenti')
        for W,H in [(393,852),(320,568)]:
            await E.set_viewport_size({'width':W,'height':H}); await E.wait_for_timeout(300); pr=await E.evaluate(CHK); atteso(not pr, f'trasporti con lo sfondo a {W} px: {pr}')
        await E.set_viewport_size({'width':393,'height':852}); await E.screenshot(path=os.path.join(TMP,'sfondo_citta.png'))
        await E.evaluate("apri('messaggi')"); await E.wait_for_timeout(900); s=await E.evaluate(SF)
        atteso(s==['carta',True,'fixed','-1',True,False,True,False,True] and (await E.evaluate("getComputedStyle(document.querySelector('#fmSf .sf-c'),'::before').backgroundImage")).count('gradient')>=2, 'nei messaggi la carta da lettere con le righe: '+str(s))
        atteso(await E.locator('#fmSf').count()==1 and not await E.evaluate(CHK), 'un solo velo alla volta; impaginazione dei messaggi')
        await E.evaluate("FM.ui.messaggi(document.getElementById('main'))"); await E.wait_for_timeout(300); atteso(await E.locator('#fmSf').count()==1, 'ridisegnando la chat il velo resta uno')
        await E.screenshot(path=os.path.join(TMP,'sfondo_carta.png'))
        await E.evaluate("apri('calendario')"); await E.wait_for_timeout(600); atteso(await E.evaluate(SF) is None and await E.evaluate("document.documentElement.className.indexOf('sf-')")<0 and await E.evaluate("getComputedStyle(document.body).backgroundColor!=='rgba(0, 0, 0, 0)' || getComputedStyle(document.body).backgroundImage!=='none'"), 'cambiando pagina lo sfondo sparisce e la pagina torna com\'era')
        # al buio i colori seguono la pagina
        await E.evaluate("apri('trasporti')"); await E.wait_for_timeout(600); await E.evaluate("document.documentElement.setAttribute('data-tema','scuro')"); await E.wait_for_timeout(200)
        fi=await E.evaluate("getComputedStyle(document.querySelector('#fmSf .sf-i')).fill"); print('isolati al buio:', fi); n=[float(x) for x in re.findall(r'[\d.]+', fi)][:3]; atteso(len(n)==3 and max(n)<(90 if max(n)>1 else .36), 'al buio anche la città è scura: '+fi)
        await E.evaluate("document.documentElement.removeAttribute('data-tema')")
        # chi ha scelto una sua foto come sfondo tiene la foto
        await E.evaluate("apri('casa')"); await E.wait_for_timeout(300); await E.evaluate("document.documentElement.classList.add('con-sfondo')"); await E.evaluate("apri('trasporti')"); await E.wait_for_timeout(600)
        atteso(await E.evaluate(SF) is None, 'con una foto scelta come sfondo, la foto resta'); await E.evaluate("document.documentElement.classList.remove('con-sfondo')")
        # ---- app di Marco ----
        await R.set_viewport_size({'width':393,'height':852}); await R.click('#fmTab [data-t=muoviti]'); await R.wait_for_timeout(900)
        atteso(await R.evaluate("!!document.querySelector('#mvSf .sf-c.citta svg pattern') && document.querySelectorAll('#mvSf .sf-c').length===1 && document.documentElement.classList.contains('mv-citta')"), 'Muoviti di Marco: la città dentro il suo sfondo')
        pr=await R.evaluate(CHK); atteso(not pr, f'Muoviti con la città: {pr}'); await R.screenshot(path=os.path.join(TMP,'sfondo_muoviti.png'))
        await R.evaluate("localStorage.setItem('mv-sfondo','cielo');mvSfondo()"); await R.wait_for_timeout(200); atteso(await R.evaluate("document.querySelectorAll('#mvSf .sf-c.citta').length")==1, 'cambiando colore la città resta, una sola')
        await R.evaluate("localStorage.setItem('mv-sfondo-foto','data:image/jpeg;base64,AAAA');localStorage.setItem('mv-sfondo','foto');mvSfondo()"); await R.wait_for_timeout(200)
        atteso(await R.evaluate("document.querySelectorAll('#mvSf .sf-c').length")==0 and not await R.evaluate("document.documentElement.classList.contains('mv-citta')"), 'con una foto sua, in Muoviti resta la foto')
        await R.evaluate("localStorage.removeItem('mv-sfondo-foto');localStorage.setItem('mv-sfondo','bianco');mvSfondo()"); await R.wait_for_timeout(200)
        await R.click('#fmTab [data-t=messaggi]'); await R.wait_for_timeout(900)
        c=await R.evaluate("(()=>{const c=document.getElementById('fmSf'),F=document.getElementById('fmRegia');if(!c)return null;F.scrollTo(0,200);return [c.dataset.t,c.className,c.parentNode.id,getComputedStyle(c).position,F.classList.contains('sf-carta'),document.documentElement.classList.contains('sf-su'),Math.round(c.firstChild.getBoundingClientRect().top)]})()")
        atteso(c==['carta','dentro','fmRegia','sticky',True,False,0], 'Messaggi di Marco: la carta dentro il pannello, ferma in alto: '+str(c)); pr=await R.evaluate(CHK); atteso(not pr, f'Messaggi di Marco con la carta: {pr}')
        await R.click('#fmTab [data-t=oggi]'); await R.wait_for_timeout(700); atteso(not await R.evaluate("!!document.getElementById('fmSf') || /sf-/.test(document.getElementById('fmRegia').className)"), 'in «Oggi» di Marco niente carta')
        # le Carte («Da verificare»): la pergamena dentro il pannello; poi i messaggi rimettono la carta, senza che la pergamena di prima la porti via
        await R.evaluate("document.getElementById('fmMenuBtn').click()"); await R.wait_for_timeout(300); await R.evaluate("document.querySelector('#fmMenuV [data-k=\"prova-carte\"]').click()"); await R.wait_for_timeout(1200)
        c=await R.evaluate("(()=>{const c=document.getElementById('fmSf'),F=document.getElementById('fmRegia');return c?[c.dataset.t,c.className,c.parentNode.id,F.classList.contains('sf-pergamena'),!!c.querySelector('svg circle')]:null})()")
        atteso(c==['pergamena','dentro','fmRegia',True,True], 'Carte di Marco: la pergamena dentro il pannello: '+str(c)); pr=await R.evaluate(CHK); atteso(not pr, f'Carte di Marco con la pergamena: {pr}')
        await R.click('#fmTab [data-t=messaggi]'); await R.wait_for_timeout(900); atteso(await R.evaluate("(document.getElementById('fmSf')||{dataset:{}}).dataset.t")=='carta' and await R.evaluate("document.getElementById('fmRegia').classList.contains('sf-carta') && !document.getElementById('fmRegia').classList.contains('sf-pergamena')"), 'dalle Carte ai Messaggi: resta la carta da lettere')
        await R.click('#fmTab [data-t=oggi]'); await R.wait_for_timeout(700); atteso(not await R.evaluate("!!document.getElementById('fmSf')"), 'e in «Oggi» niente')
        print('errori',eR,eE); await b.close()
asyncio.run(main())
