import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
"""Gli orari di Marco non stanno nel codice (27/12/2026): si parte da valori generici e senza giorni, la nota in cima lo ricorda finché non si
tocca «Sono giusti», quello che era già salvato sul telefono resta, e la fascia del tram 3 è quella scelta."""
VIA = "document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"
STATO = """()=>{const E=i=>document.getElementById(i);return {casa:E('sCasa').value,uff:E('sOut').value,g:[...document.querySelectorAll('#days input:checked')].map(x=>+x.value),
  nota:!E('notaOrari').hidden,ora:E('notaOra').textContent,fascia:E('fascia3').textContent,dep:[...document.querySelectorAll('#tt3 button')].map(x=>+x.dataset.m)}}"""
async def apri(p, prima):
    await p.goto('http://localhost:8766/muoviti/'); await p.evaluate("o=>{Object.keys(localStorage).filter(k=>k.startsWith('mv-')).forEach(k=>localStorage.removeItem(k));for(const k in o)localStorage.setItem('mv-'+k,o[k])}", prima)
    await p.reload(); await p.wait_for_timeout(1200); await p.evaluate(VIA); await p.evaluate("document.querySelector('#fmTab [data-t=muoviti]').click()"); await p.wait_for_timeout(900)
    await p.screenshot(path=os.path.join(TMP, 'muoviti_apre.png')); await p.evaluate("document.querySelector('.pgt [data-p=\"0\"]').click()"); await p.wait_for_timeout(900)
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); P, eP = await ctx(b); await P.set_viewport_size({'width': 402, 'height': 874})
        # la nota sta nascosta nelle altre prove: qui si parte da «non ancora visti»
        await P.context.add_init_script("if(!sessionStorage.getItem('fatto')&&localStorage.getItem('mv-orariOk')==='1')localStorage.removeItem('mv-orariOk')")
        await apri(P, {}); s = await P.evaluate(STATO)
        atteso(s['casa'] == '08:00' and s['uff'] == '17:00' and s['g'] == [] and s['nota'], 'telefono senza scelte: orari generici, nessun giorno, nota visibile: ' + str(s)[:200])
        atteso('nessuno' in s['ora'] and '08:00' in s['ora'], 'la nota dice i valori di adesso: ' + s['ora'])
        await P.screenshot(path=os.path.join(TMP, 'nota_orari.png'))
        await P.click('[data-orari=apri]'); await P.wait_for_timeout(1500)
        r = await P.evaluate("(()=>{const q=document.getElementById('sCasa').getBoundingClientRect();return {l:q.left,t:q.top,aperto:document.getElementById('days').closest('details').open}})()")
        atteso(0 <= r['l'] < 402 and 0 < r['t'] < 874 and r['aperto'], '«Controlla adesso» porta agli orari in «⋯ Altro»: ' + str(r))
        await P.fill('#sDa3', '10:00'); await P.fill('#sA3', '11:00'); await P.click('#days label:has(input[value="2"])'); await P.wait_for_timeout(300); s = await P.evaluate(STATO)
        atteso(s['g'] == [2] and s['fascia'] == '10:00–11:00' and s['dep'] and all(600 <= m <= 660 for m in s['dep']) and 'mar' in s['ora'], 'giorni e fascia scelti valgono subito: ' + str(s)[:260])
        await P.screenshot(path=os.path.join(TMP, 'orari_altro.png'))
        for a, z in (('23:55', '23:59'), ('12:00', '09:00'), ('12:00', '12:01'), ('', '')):
            await P.fill('#sDa3', a); await P.fill('#sA3', z); await P.wait_for_timeout(100); s = await P.evaluate(STATO); t = await P.evaluate("document.getElementById('sum3').textContent")
            atteso(len(s['dep']) > 0 and 'NaN' not in t, f'fascia strana «{a}»–«{z}»: le corse ci sono lo stesso ({s["fascia"]})')
        # chi aveva già salvato i suoi li ritrova
        await apri(P, {'casa': '06:10', 'out3': '13:20', 'giorni': '[2,4]', 'walk': '9'}); s = await P.evaluate(STATO)
        atteso(s['casa'] == '06:10' and s['uff'] == '13:20' and s['g'] == [2, 4] and await P.evaluate("document.getElementById('sWalk').value") == '9' and s['nota'], 'orari già salvati sul telefono: restano, con la nota da confermare')
        await P.evaluate("sessionStorage.setItem('fatto','1')"); await P.click('[data-orari=ok]'); await P.reload(); await P.wait_for_timeout(1000)
        atteso(not (await P.evaluate(STATO))['nota'], '«Sono giusti»: la nota non torna')
        atteso(not eP, 'nessun errore: ' + str(eP)); await b.close()
asyncio.run(main())
if FALLITI: raise SystemExit(1)
