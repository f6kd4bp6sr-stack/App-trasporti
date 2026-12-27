import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio
"""Il tasto «⚠️ Avvisi sulle linee della fermata» nelle app personali (23/12/2026). In «Cerca», quando su una linea di una fermata vicina c'è
un avviso, la sua carta ha quel tasto. L'aggiornamento di ogni mezzo minuto (e quello dopo ogni lettura degli orari) riscriveva tutto quello che
in pagina aveva l'attributo degli avvisi, tasto compreso: al posto della scritta comparivano gli avvisi «della linea» col numero della fermata
(di solito «✓ Nessun avviso…», il contrario di quello che il tasto annuncia). Ora si riscrive solo il riquadro in cima alla pagina di una linea."""
VIA="document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove());document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"
TASTI="[...document.querySelectorAll('[data-vic=fermate] .vc-avv')].map(b=>b.textContent.trim())"
async def main():
    global ctx
    ctx=ctx3
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx3(b)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(900); await R.evaluate(VIA)
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1800)
        P,eP=await entra(b,R,'a',linee=[{'lin':'15','pal':paline_di('15')}]); await P.evaluate(VIA)
        await P.evaluate("FM_AVVISI.attivi=()=>[{linee:['15'],titolo:'Deviazione di prova',url:'https://www.gtt.to.it/x',quando:''}]") # un avviso sulla linea 15, che passa in piazza Castello
        await P.evaluate("document.querySelector('#nav [data-k=trasporti]').click()"); await P.wait_for_function("()=>document.querySelectorAll('[data-vic=fermate] .vc-card').length>=2",timeout=15000); await P.wait_for_timeout(800)
        prima=await P.evaluate(TASTI)
        atteso(len(prima)>=1 and all(t.startswith('⚠️ Avvisi sulle linee della fermata') for t in prima), f'premessa: le carte delle fermate dove passa il 15 hanno il tasto degli avvisi: {prima[:2]}')
        await P.evaluate("aggiornaLive(document.getElementById('main'))"); await P.wait_for_timeout(200); dopo=await P.evaluate(TASTI) # quello che l'app fa da sola ogni mezzo minuto
        atteso(dopo==prima, f'dopo l\'aggiornamento di ogni mezzo minuto il tasto dice ancora la stessa cosa: {dopo[:2]}')
        await P.evaluate(APRI_FOGLIO); await P.evaluate("document.querySelector('[data-vic=fermate] .vc-avv').click()"); await P.wait_for_timeout(300)
        atteso('Deviazione di prova' in await P.inner_text('[data-vic=fermate] .vc-avvl'), 'toccandolo si apre l\'avviso della linea')
        # il riquadro in cima alla pagina della linea continua ad aggiornarsi
        await P.evaluate("document.querySelector('.pgt [data-p=\"0\"]').click()"); await P.wait_for_timeout(600); await P.evaluate("document.querySelector('.pg>[data-avv]').innerHTML='vecchio'"); await P.evaluate("aggiornaLive(document.getElementById('main'))"); await P.wait_for_timeout(200)
        t=await P.inner_text('.pg>[data-avv]'); atteso('vecchio' not in t and 'Deviazione di prova' in t, f'il riquadro degli avvisi nella pagina della linea 15 si aggiorna ancora: {t[:80]!r}')
        atteso(not eP, f'nessun errore: {eP[:3]}'); await b.close()
    print('errori',eP); print('PROBLEMI:', FALLITI if FALLITI else 'nessuno')
asyncio.run(main())
