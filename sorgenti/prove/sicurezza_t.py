import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
# Prova della rete di sicurezza di Family (rilascio finale, 17/12/2026): una pagina che si rompe mostra «Riprova» / «Torna a Oggi»
# invece dello schermo vuoto; un errore improvviso finisce nel registro del telefono e fa comparire l'avviso «Ricarica»;
# se il motore non arriva c'è subito la schermata di soccorso. E i file pubblicati sono compressi.
import asyncio, glob, re
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx3(b)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        E,eE=await entra(b,R,'b')
        atteso(await E.evaluate("typeof FM_NOTA==='function' && Array.isArray(FM_ERRORI())") and await E.evaluate("FM_ERRORI().length")==0, 'la rete di sicurezza c\'è e il registro degli errori è vuoto')

        # ---- una pagina che si rompe ----
        await E.evaluate("apri('casa')"); await E.wait_for_timeout(400)
        await E.evaluate("window.__f=PAGINE.casa.f; PAGINE.casa.f=()=>{throw new Error('prova: pagina rotta')}; render()"); await E.wait_for_timeout(300)
        t=await E.inner_text('#main')
        atteso('ha avuto un problema' in t and await E.locator('#main [data-a=riprova]').count()==1 and await E.locator('#nav').is_visible(), 'una pagina rotta: al suo posto il foglio con «Riprova», e la barra in basso resta')
        atteso(any('pagina rotta' in x['m'] and x['d']=='pagina casa' for x in await E.evaluate("FM_ERRORI()")), 'l\'errore della pagina è nel registro')
        await E.evaluate("()=>{PAGINE.casa.f=window.__f}"); await E.click('#main [data-a=riprova]'); await E.wait_for_timeout(400)
        atteso('ha avuto un problema' not in await E.inner_text('#main') and await E.locator('#main .card, #main .tile').count()>0, '«Riprova» ridisegna la pagina, di nuovo funzionante')
        await E.evaluate("apri('imp')"); await E.wait_for_timeout(300); k=await E.evaluate("pagina")
        await E.evaluate("k=>{const P2=PAGINE[k]||NASCOSTE[k]; window.__g=P2.f; P2.f=()=>{throw new Error('prova 2')}; render()}", k); await E.wait_for_timeout(300)
        atteso(await E.locator('#main [data-a=aoggi]').count()==1, f'su un\'altra pagina ({k}) c\'è anche «Torna a Oggi»')
        await E.evaluate("k=>{const P2=PAGINE[k]||NASCOSTE[k]; P2.f=window.__g}", k); await E.click('#main [data-a=aoggi]'); await E.wait_for_timeout(400)
        atteso(await E.evaluate("pagina")=='casa' and 'ha avuto un problema' not in await E.inner_text('#main'), '«Torna a Oggi» porta a Oggi')

        # ---- un errore improvviso (in un tocco, in un timer): avviso discreto con «Ricarica», e nel registro ----
        n0=len(eE); await E.evaluate("setTimeout(()=>{throw new Error('prova: errore improvviso')},0)"); await E.wait_for_timeout(400)
        atteso(await E.locator('#fmOps').count()==1 and 'Ricarica' in await E.inner_text('#fmOps'), 'un errore improvviso fa comparire l\'avviso con «Ricarica»')
        atteso(any('errore improvviso' in x['m'] for x in await E.evaluate("FM_ERRORI()")), 'e finisce nel registro')
        await E.evaluate("setTimeout(()=>{throw new Error('prova: secondo errore')},0)"); await E.wait_for_timeout(300)
        atteso(await E.locator('#fmOps').count()==1, 'un avviso solo, anche con più errori di fila')
        await E.wait_for_timeout(7200); atteso(await E.locator('#fmOps').count()==0, 'l\'avviso sparisce da solo')
        del eE[n0:]  # gli errori fatti apposta qui sopra
        await E.evaluate("for(let i=0;i<30;i++) FM_NOTA('riempi '+i,'prova')")
        atteso(len(await E.evaluate("FM_ERRORI()"))==20, 'il registro tiene solo gli ultimi 20')

        # ---- il motore non arriva: subito la schermata di soccorso (i dati non si toccano) ----
        c=await b.new_context(viewport={'width':390,'height':800},service_workers='block'); S=await c.new_page(); eS=[]; S.on('pageerror',lambda e:eS.append(str(e)))
        await c.route(re.compile(r'.*/motore\.js.*'), lambda r: asyncio.ensure_future(r.abort()))
        await S.goto(E.url.split('#')[0]); await S.wait_for_timeout(1500)
        t=await S.inner_text('#main')
        atteso('Family non è partita' in t and await S.locator('[data-s=riprova]').count()==1 and await S.locator('[data-s=pulita]').count()==1 and 'non cancella' in t, 'senza motore: la schermata di soccorso con «Riprova» e «Riparti pulita»')
        pr=await S.evaluate(CHK); atteso(not pr, f'impaginazione della schermata di soccorso: {pr}')
        await c.close()

        # ---- i file pubblicati sono compressi (e funzionano: tutta questa prova gira su di loro) ----
        F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','family')
        for f in ['a/motore.js','a/vicino.js','moduli/turni.js','moduli/barzellette.js']:
            s=open(os.path.join(F,f),encoding='utf-8').read(); src=os.path.join(F,'..','sorgenti','family',f.split('/')[-1] if f.startswith('a/') else 'moduli/'+f.split('/')[-1][:-3]+'/modulo.js')
            atteso(len(s)<0.85*os.path.getsize(src) and s.count('\n')<0.2*open(src,encoding='utf-8').read().count('\n'), f'{f} è compresso: {len(s)} contro {os.path.getsize(src)}')
        ih=open(os.path.join(F,'a','index.html'),encoding='utf-8').read()
        av=open(os.path.join(F,'a','avvio.js'),encoding='utf-8').read()
        atteso('rete di sicurezza' not in av and 'FM_SOCCORSO' in av, 'anche gli script della pagina (avvio.js, profilo.js, app.js) sono compressi (senza commenti)')
        # (19/12/2026) nella pagina nessuno script scritto dentro l'HTML, e la regola di sicurezza non li permette
        csp=re.search(r'Content-Security-Policy" content="([^"]*)"',ih).group(1); sc=re.search(r"script-src ([^;]*)",csp).group(1)
        atteso('<script>' not in ih and 'unsafe-inline' not in sc and all(os.path.exists(os.path.join(F,'a',n)) for n in ('avvio.js','profilo.js','app.js')), f'la pagina non ha script dentro l\'HTML e li vieta: script-src {sc}')
        print('errori',eR,eE); await b.close()
asyncio.run(main())
