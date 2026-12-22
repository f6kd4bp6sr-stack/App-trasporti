import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
"""La consegna del regalo, come succede davvero, per tutti e sei gli ingressi (22/12/2026):
Regia prepara nome, modulo e lettera e mostra il QR → la persona apre il link in Safari (che non deve consumare l'invito) → aggiunge alla
schermata Home → la prima apertura dall'icona collega da sola → trova nome, modulo e lettera → riaprendo l'icona resta collegata."""
ICONA = "Object.defineProperty(navigator,'standalone',{value:true,configurable:true});"
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await ctx(b); err = []
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500); gid = await R.evaluate("FM.cfg().gist")
        for k in 'abcdef':
            await R.evaluate("([k])=>{FM.impostaNome(k,'Prova '+k.toUpperCase());FM.assegnaModuli(k,['lista']);FM.salvaLettera(k,'Cara Prova, auguri.')}", [k])
        await R.evaluate("FM.sync()"); await R.wait_for_timeout(1200)
        for k in 'abcdef':
            await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.wait_for_timeout(400)
            await R.click(f'[data-qr={k}]'); await R.wait_for_timeout(900)
            atteso(await R.locator(f'[data-out={k}] .qr svg').count() == 1, f'{k}: Regia mostra il QR')
            cod = await R.evaluate("k=>document.querySelector(`[data-out=${k}] .code`).textContent", k); link = f'http://localhost:8766/family/{k}/#{cod}'
            # 1. Safari
            S, eS = await ctx(b); await S.goto(link); await S.wait_for_timeout(900); t = await S.inner_text('#main')
            atteso('Installa Family' in t and 'link personale' in t and 'Aggiungi alla schermata Home' in t and 'tieni premuto' in t, f'{k}: in Safari la pagina spiega come installarla')
            atteso(not await S.evaluate("!!FM.cfg()") and f'inv-{k}.fmi' in G[gid] and await S.locator('link[rel=manifest]').count() == 0 and cod in S.url, f'{k}: Safari non consuma l\'invito, e l\'icona salva l\'indirizzo intero')
            await S.context.close()
            # 2. prima apertura dall'icona
            I, eI = await ctx(b); await I.add_init_script(ICONA); await I.goto(link); await I.wait_for_timeout(700)
            atteso('Benvenuto in Family' in await I.inner_text('#main') and 'FM2' not in I.url, f'{k}: dall\'icona si apre il benvenuto, e l\'invito sparisce dall\'indirizzo')
            await I.click('[data-a=ok]')
            for _ in range(60):
                if await I.evaluate("!!FM.cfg() && L.get('passo',0)>=PASSI.length"): break
                await I.wait_for_timeout(100)
            await I.wait_for_timeout(1200); st = await I.evaluate("({io:FM.io(),fase:FM.stato.fase,nome:FM.nome(P.code),mod:FM.moduliAttivi(P.code),nav:!!document.querySelector('nav button')})")
            atteso(st['io'] == k and st['fase'] == 'ok' and st['nav'], f'{k}: con un solo tocco si collega da sola: {st}')
            atteso(st['nome'] == 'Prova ' + k.upper() and st['mod'] == ['lista'], f'{k}: trova già il suo nome e il modulo assegnato')
            atteso(f'inv-{k}.fmi' not in G[gid], f'{k}: l\'invito usato è cancellato')
            # 3. riapertura dall'icona (che conserva l'indirizzo con l'invito già usato)
            await I.goto('about:blank'); await I.goto(link); await I.wait_for_timeout(1500)
            atteso(await I.evaluate("FM.io()") == k and await I.evaluate("!!document.querySelector('nav button') && !document.getElementById('nav').hidden") and 'Collegati alla famiglia' not in await I.inner_text('#main'), f'{k}: riaperta dall\'icona resta collegata')
            err += eI + eS; await I.context.close()
        await R.evaluate("FM.sync()"); await R.wait_for_timeout(1200)
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.wait_for_timeout(600); t = await R.inner_text('#fmRegia')
        atteso(t.count('collegato · versione') == 6, 'Regia vede collegati tutti e sei')
        atteso(not eR and not err, f'nessun errore: {eR} {err}')
        await b.close()
asyncio.run(main())
if FALLITI: sys.exit(1)
