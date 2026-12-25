import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
"""La consegna (20/12/2026):
1. letto il benvenuto e collegato il telefono si entra subito nell'app: niente questionario, niente domande all'apertura;
2. i moduli non si accendono da soli: chi non ha ricevuto niente da Regia non ha moduli; Regia li assegna dalla pagina «Moduli»,
   dove è scritto per chi è pensato ogni modulo."""
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await ctx(b)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        # ---- 1. si entra subito ----
        M, eM = await ctx(b); await M.goto(await R.evaluate('FM.linkInstallazione("a")')); await M.wait_for_timeout(500)
        await M.click('[data-a=b]'); t = await M.inner_text('#main')
        atteso('Benvenuto in Family' in t and 'Cosa vede Regia' in t, 'il primo schermo resta il benvenuto, con che cosa vede Regia')
        DICE = ("quante volte al giorno si apre l'app", 'si aprono le sue pagine e i suoi moduli', 'non dicono a che ora', 'si è collegato l\'ultima volta')  # statistiche del 25/12/2026: va detto prima di entrare
        atteso(all(x in t for x in DICE), 'il benvenuto dice che Regia conta anche pagine e moduli (solo numeri, senza l\'ora) e vede l\'ultimo collegamento: ' + t[t.find('Cosa vede Regia'):][:420].replace('\n', ' '))
        await M.click('[data-a=ok]'); await M.wait_for_timeout(300); await M.fill('#cod', M.url); await M.click('[data-a=inc]'); await M.wait_for_timeout(1800)
        s = await M.evaluate("({passi:document.querySelectorAll('.passi').length, nav:!!document.querySelector('nav button'), pagina:typeof pagina==='string'?pagina:'', fine:L.get('passo',0)>=PASSI.length, pronto:!!(FM.mio().prof||{}).pronto, t:document.querySelector('#main').innerText})")
        atteso(s['fine'] and s['passi'] == 0 and s['nav'] and s['pronto'], 'dopo il collegamento si è già nell\'app, con la barra in basso: ' + str({k: s[k] for k in ('fine', 'passi', 'nav', 'pronto', 'pagina')}))
        atteso(not any(x in s['t'] for x in ('I tuoi interessi', 'Com\'è la tua Family', 'Cosa vorresti trovare', 'Il tuo nome')), 'nessuna richiesta di preferenze alla consegna')
        atteso(s['pagina'] == 'guida' and 'Cosa vede Regia' in s['t'] and all(x in s['t'] for x in DICE), 'lo stesso testo si ritrova in «Come funziona» (chi ha già l\'app non rivede il benvenuto): ' + s['pagina'] + ' ' + s['t'][-330:].replace('\n', ' '))
        await M.wait_for_timeout(5500); await M.evaluate("document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove())"); await M.wait_for_timeout(800)
        atteso(await M.locator('.foglio').count() == 0, 'nessun foglio di domande all\'apertura (idee, pallino, foto di sfondo)')
        # le Impostazioni offrono ancora aspetto e nome: si aprono e si chiudono tornando nell'app
        await M.evaluate("apri('imp')"); await M.wait_for_timeout(500)
        if await M.locator('#main [data-a=aspetto]').count():
            await M.click('#main [data-a=aspetto]'); await M.wait_for_timeout(400); atteso('Com\'è la tua Family' in await M.inner_text('#main'), 'dalle Impostazioni l\'aspetto si può ancora scegliere')
            await M.click('#main [data-a=ok]'); await M.wait_for_timeout(500); atteso(await M.evaluate("L.get('passo',0)>=PASSI.length") and await M.locator('.passi').count() == 0, 'scelto l\'aspetto si torna subito nell\'app')
        else: atteso(False, 'nelle Impostazioni manca il tasto dell\'aspetto')
        # ---- 2. niente moduli da soli ----
        await M.evaluate("FM.sync()"); await M.wait_for_timeout(1500)
        atteso(await M.evaluate("FM.moduliAttivi('a')") == [] and await R.evaluate("['a','b','c','d','e','f'].every(k=>FM.moduliAttivi(k).length===0)"), 'senza una scelta di Regia nessuno ha moduli (il catalogo non accende più niente)')
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=ampliamenti]'); await R.wait_for_timeout(1200); t = await R.inner_text('#fmRegia')
        atteso('niente si accende da solo' in t and 'Pensato per' in t and 'nessun modulo' in t, 'la pagina «Moduli» di Regia dice che decide lei, per chi è pensato ogni modulo e che per ora nessuno ne ha')
        await R.click('[data-mod="lista"][data-per="a"]'); await R.wait_for_timeout(600)
        atteso(await R.evaluate("FM.moduliAttivi('a')") == ['lista'] and await R.get_attribute('[data-mod="lista"][data-per="a"]', 'aria-pressed') == 'true', 'un tocco sul nome assegna il modulo a quella persona, e solo quello')
        await R.evaluate("FM.sync()"); await R.wait_for_timeout(1500); await M.evaluate("FM.sync()"); await M.wait_for_timeout(1800)
        atteso(await M.evaluate("FM.moduliAttivi('a')") == ['lista'], 'il modulo assegnato arriva nell\'app della persona')
        atteso(not eR and not eM, f'nessun errore: {eR} {eM}')
        await b.close()
asyncio.run(main())
if FALLITI: sys.exit(1)
