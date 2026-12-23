import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
"""Il menu e i bordi dell'app (23/12/2026, dalle schermate di Marco): niente più Check-in nella sua app (menu, Oggi, Bacheca) e nemmeno
nelle app personali; i dati vecchi si cancellano da soli; la ✕ del menu sta a destra e non copre il titolo; il cartellino «Trascina per aggiornare» a riposo non
spunta in cima allo schermo. Nell'app di Marco e in quella personale."""
VIA = "document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove());document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"
TESTA = """s=>{const p=document.querySelector(s+' .pann'),x=p.querySelector('.mchiudi').getBoundingClientRect(),h=document.createRange();h.selectNodeContents(p.querySelector('.mtesta h2'));const t=h.getBoundingClientRect(),b=p.getBoundingClientRect();
  return {w:Math.round(x.width),h:Math.round(x.height),stacco:Math.round(x.left-t.right),bordo:Math.round(b.right-x.right),dentro:x.right<=b.right}}"""
PTR = "(()=>{const p=document.getElementById('ptr'),r=p.getBoundingClientRect();return [Math.round(r.bottom),+getComputedStyle(p).opacity,Math.round(r.height)]})()"
async def bordi(p, chi, menu):
    t = await p.evaluate(TESTA, menu); atteso(t['w'] == 44 and t['h'] >= 44 and t['stacco'] >= 20 and 0 <= t['bordo'] <= 24, f'{chi}: la ✕ del menu è un quadrato da 44 a destra, staccata dal titolo: {t}')
    r = await p.evaluate(PTR); atteso(r[0] <= -20 and r[1] == 0, f'{chi}: a riposo «Trascina per aggiornare» sta tutto fuori dallo schermo e non si vede: {r}')
    await p.evaluate("document.getElementById('ptr').classList.add('on')"); await p.wait_for_timeout(350); r = await p.evaluate(PTR); await p.evaluate("document.getElementById('ptr').classList.remove('on')")
    atteso(r[0] > 20 and r[1] == 1 and r[2] <= 40, f'{chi}: mentre si trascina si vede, su una riga sola: {r}')
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await ctx3(b); await R.set_viewport_size({'width': 402, 'height': 874})
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(900); await R.evaluate(VIA)
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500); await R.evaluate(VIA)
        P, eP = await entra(b, R, 'a'); await P.evaluate("(()=>{const k=Object.keys(localStorage).find(k=>/(^|[^a-z])mio$/.test(k)),m=JSON.parse(localStorage.getItem(k));m.ck=[{id:'vecchio1',t:Date.now(),k:'arrivato',x:''}];localStorage.setItem(k,JSON.stringify(m));window.__k=k})()"); await P.reload(); await P.wait_for_timeout(1500); await P.evaluate(VIA)  # un telefono con un vecchio check-in salvato
        atteso(await P.evaluate("(()=>{const k=Object.keys(localStorage).find(k=>/(^|[^a-z])mio$/.test(k));return !('ck' in JSON.parse(localStorage.getItem(k)))&&!('ck' in FM.mio())})()"), 'i vecchi check-in salvati sul telefono si cancellano da soli')
        await P.evaluate("FM.sync()"); await P.wait_for_timeout(1500); await R.evaluate("FM.sync()"); await R.wait_for_timeout(1500)
        await R.evaluate("localStorage.setItem('fm-sub-oggi','checkin')"); await R.reload(); await R.wait_for_timeout(1500); await R.evaluate(VIA)  # un telefono che l'ultima volta stava su Check-in
        t = await R.inner_text('#fmCorpo'); atteso(len(t.strip()) > 60 and 'Calendario' in t and 'Check-in' not in t, 'app di Marco, Oggi: niente riquadro Check-in, e la pagina ricordata che non c\'è più non lascia vuoto: ' + t[:120].replace('\n', ' '))
        await R.evaluate("document.getElementById('fmMenuBtn').click()"); await R.wait_for_timeout(500); v = await R.evaluate("[...document.querySelectorAll('#fmMenuV button')].map(b=>b.dataset.k)")
        atteso('checkin' not in v and 'Check-in' not in await R.inner_text('#fmMenuV') and {'oggi', 'turni', 'imp', 'bacheca'} <= set(v), f'app di Marco: nel menu non c\'è Check-in, il resto sì: {v}')
        await bordi(R, 'app di Marco', '#fmMenu'); await R.screenshot(path=os.path.join(TMP, 'menu_marco.png'))
        await R.click('#fmMenu .mchiudi'); atteso(not await R.evaluate("document.getElementById('fmMenu').classList.contains('aperto')"), 'la ✕ chiude il menu')
        await R.evaluate("document.getElementById('fmMenuBtn').click()"); await R.click('#fmMenuV [data-k=bacheca]'); await R.wait_for_timeout(900); t = await R.inner_text('#fmCorpo')
        atteso('check-in' not in t.lower() and 'sono arrivat' not in t.lower() and 'visto' in t.lower(), 'Bacheca: niente check-in, le righe delle persone sì: ' + t[:200].replace('\n', ' '))
        await P.click('#menuBtn'); await P.wait_for_timeout(500); atteso('Check-in' not in await P.inner_text('#menuV'), 'app personale: nel menu non c\'è più Check-in'); await bordi(P, 'app personale', '#menu')
        atteso(not eR and not eP, f'nessun errore: {eR} {eP}'); print('errori', eR, eP); await b.close()
asyncio.run(main())
