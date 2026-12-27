import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
"""🧪 Il link di prova della consegna (Regia → Collegamenti): stessi passaggi della consegna vera, senza chiavi nel link, senza occupare
l'ingresso di nessuno e senza toccare lo spazio di famiglia (l'invito di prova sta in un gist suo e non contiene niente)."""
ICONA = "Object.defineProperty(navigator,'standalone',{value:true,configurable:true});"
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await ctx(b); err = []; await R.set_viewport_size({'width': 402, 'height': 874})
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        cf = await R.evaluate("FM.cfg()"); gid = cf['gist']; vera = await R.evaluate("FM.linkInstallazione('b')"); prima = sorted(G[gid])
        for k in 'bf':
            await R.select_option('#fmPrK', k); await R.click('[data-a=provaLink]'); await R.wait_for_timeout(1000)
            atteso(await R.locator('#fmPrOut .qr svg').count() == 1 and not await R.evaluate(CHK), f'{k}: Regia mostra il QR di prova, impaginato')
            if k == 'b': await R.evaluate("document.getElementById('fmProva').scrollIntoView()"); await R.wait_for_timeout(300); await R.screenshot(path=os.path.join(TMP, 'prova_regia.png'))
            link = await R.evaluate(f"FM.linkProva('{k}')")
            import base64
            d = link.split('#PROVA.')[1]; d = base64.urlsafe_b64decode(d + '=' * (-len(d) % 4)).decode()
            atteso(cf['token'] not in d and cf['key'] not in d and 'FM2' not in link and 'FM1' not in link, f'{k}: nel link di prova nessuna chiave')
            S, eS = await ctx(b); await S.goto(link); await S.wait_for_timeout(900); t = await S.inner_text('#main')
            atteso('Installa Family' in t and 'Prova di consegna' in t and '#PROVA.' in S.url and await S.locator('link[rel=manifest]').count() == 0, f'{k}: in Safari la pagina di installazione, con scritto che è una prova; l\'icona salva l\'indirizzo intero')
            await S.context.close()
            I, eI = await ctx(b); await I.set_viewport_size({'width': 402, 'height': 874}); await I.add_init_script(ICONA); await I.goto(link); await I.wait_for_timeout(700)
            atteso('Benvenuto in Family' in await I.inner_text('#main') and 'PROVA' not in I.url, f'{k}: dall\'icona il benvenuto'); await I.click('[data-a=ok]'); await I.wait_for_timeout(1200)
            atteso('la consegna funziona' in await I.inner_text('#main'), f'{k}: l\'invito di prova si legge davvero dallo spazio: ' + (await I.inner_text('#main'))[:120])
            if k == 'b': await I.screenshot(path=os.path.join(TMP, 'prova_app.png'))
            await I.click('[data-a=entra]'); await I.wait_for_timeout(1500)
            atteso(await I.evaluate("FM.demo===true && !localStorage.getItem('fm-'+P.code+'-cfg') && !document.getElementById('nav').hidden") and 'Prova' in await I.inner_text('#demoP'), f'{k}: si entra nell\'app con la famiglia finta, etichetta «Prova», nessun collegamento vero')
            await I.goto('about:blank'); await I.goto(link); await I.wait_for_timeout(1500)
            atteso(await I.evaluate("!document.getElementById('nav').hidden"), f'{k}: riaperta dall\'icona resta dentro')
            err += eS + eI; await I.context.close()
        atteso(sorted(G[gid]) == prima and sum('inv-p.fmi' in v for v in G.values()) == 1, 'lo spazio non è toccato, e l\'invito di prova è uno solo, in un gist suo: ' + str(sorted(G[gid])))
        # il link vero, fatto prima delle prove, vale ancora
        V, eV = await ctx(b); await V.goto('http://localhost:8766/family/b/'); await V.wait_for_timeout(700)
        atteso(await V.evaluate("c=>FM.collega(c,'b').then(()=>'collegato',e=>e.message)", vera) == 'collegato' and await R.evaluate("Object.keys(FM.stato.nuoveChiavi).length") == 0, 'il link vero fatto prima della prova funziona ancora, senza chiavi da accettare')
        # link sostituito
        l1 = await R.evaluate("FM.linkProva('a')"); await R.evaluate("FM.linkProva('a')"); X, eX = await ctx(b); await X.add_init_script(ICONA); await X.goto(l1); await X.wait_for_timeout(600); await X.click('[data-a=ok]'); await X.wait_for_timeout(900); t = await X.inner_text('#main')
        atteso('rifallo da Regia' in t and await X.locator('[data-a=riprova]').count() == 1, 'link di prova sostituito: lo dice e lascia riprovare')
        # la dimostrazione normale resta com'era
        D, eD = await ctx(b); await D.goto('http://localhost:8766/family/a/#demo'); await D.wait_for_timeout(700); atteso('Installa Family' not in await D.inner_text('#main') and 'Demo' in await D.inner_text('#demoP'), '#demo funziona come prima')
        atteso(not eR and not err and not eV and not eX and not eD, f'nessun errore: {eR} {err} {eV} {eX} {eD}')
        await b.close()
asyncio.run(main())
if FALLITI: sys.exit(1)
