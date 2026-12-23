import os, json
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
"""Ogni app sullo schermo del suo telefono (20/12/2026), tutti con iOS 27 o seguenti.
L'app sta sulla schermata Home, quindi usa tutto lo schermo: misure in punti dello schermo intero (non quelle di Safari con le barre).
Per ogni ingresso: Oggi, Muoviti (ogni linguetta), Messaggi, Calendario, Impostazioni, ogni modulo consigliato, in chiaro e in scuro.
Niente deve uscire di lato né restare tagliato; la barra in basso deve stare nello schermo. Regia anche su iPad, in verticale e in orizzontale."""
# i telefoni stanno in configurazione/app.json (misure dalle pagine ufficiali Apple, controllate il 20/12/2026):
# 2532×1170 pixel = 390×844 punti (iPhone 14, con la tacca); 2556×1179 = 393×852 (iPhone 15, 16); 2622×1206 = 402×874 (iPhone 16 Pro, 17 Pro, 18 Pro).
# L'iPad di Regia è un iPad Pro (indicato da Marco il 23/12/2026): si provano le due misure, 11 pollici (834×1210) e 13 pollici (1032×1376), nei due versi.
CONF = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'configurazione', 'app.json'), encoding='utf-8'))
SCHERMI = [(k, tel, W, H) for k, v in CONF['app'].items() if v.get('tipo') == 'ingresso' for tel, W, H in v.get('dispositivi', [])]
REGIA = []
for tel, W, H in CONF['app']['regia']['dispositivi']:
    REGIA += [(tel + ' in verticale', W, H), (tel + ' in orizzontale', H, W)] if tel.startswith('iPad') else [(tel, W, H)]
VIA = "document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove())"
BARRA = "(()=>{const n=document.querySelector('nav');if(!n)return 'manca';const r=n.getBoundingClientRect();return r.bottom<=innerHeight+1&&r.top>innerHeight*.7?'':'barra fuori posto '+Math.round(r.top)+'→'+Math.round(r.bottom)})()"
async def main():
    global ctx
    ctx = ctx3
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await ctx(b)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        for k, tel, W, H in SCHERMI:
            E, eE = await entra(b, R, k); await E.set_viewport_size({'width': W, 'height': H}); await E.evaluate(VIA)
            pag = [('Oggi', "apri('casa')"), ('Messaggi', "apri('messaggi')"), ('Calendario', "apri('calendario')"), ('Impostazioni', "apri('imp')")]
            pag += [(i, f"apriAmpliamento('{s}','{i}')") for s, i in await E.evaluate("sezioniAttive().flatMap(s=>FM.idsSezione(s).map(i=>[s,i]))")]
            for tema in ('light', 'dark'):
                await E.emulate_media(color_scheme=tema)
                for nome, ap in pag:
                    await E.evaluate(ap); await E.wait_for_timeout(900); await E.evaluate(VIA)
                    pr = await E.evaluate(CHK); ba = await E.evaluate(BARRA)
                    atteso(not pr and not ba, f'{k} ({tel}, {W}×{H}) {nome} {tema}: {pr} {ba}')
                await E.evaluate("apri('trasporti')"); await E.wait_for_timeout(900)
                for i in range(await E.locator('.pgt button').count()):
                    await E.locator(f'.pgt button[data-p="{i}"]').click(); await E.wait_for_timeout(600)
                    pr = await E.evaluate(CHK); atteso(not pr, f'{k} ({tel}) Muoviti linguetta {i} {tema}: {pr}')
            await E.emulate_media(color_scheme='light'); await E.evaluate("apri('casa')"); await E.wait_for_timeout(700)
            await E.screenshot(path=os.path.join(TMP, f'disp_{k}.png'))
            atteso(not eE, f'{k}: nessun errore {eE[:2]}'); print(k, tel, W, H, 'pagine', len(pag))
            await E.context.close()
        # Regia: telefono e iPad
        for tel, W, H in REGIA:
            await R.set_viewport_size({'width': W, 'height': H}); await R.wait_for_timeout(400)
            for v in ('bacheca', 'calendario', 'ampliamenti', 'collega'):
                await R.click('#fmMenuBtn'); await R.wait_for_timeout(200)
                if not await R.locator(f'#fmMenuV [data-k={v}]').count(): await R.keyboard.press('Escape'); continue
                await R.click(f'#fmMenuV [data-k={v}]'); await R.wait_for_timeout(900)
                larga = await R.evaluate("document.documentElement.scrollWidth>innerWidth+1||[...document.querySelectorAll('#fmRegia *')].some(e=>{const r=e.getBoundingClientRect();if(!r.width||r.right<=innerWidth+1.5||e.closest('svg'))return false;for(let p=e.parentElement;p;p=p.parentElement){const s=getComputedStyle(p).overflowX;if(s==='auto'||s==='scroll'||s==='hidden')return false}return true})")
                atteso(not larga, f'Regia su {tel} ({W}×{H}), {v}: qualcosa esce di lato')
            await R.screenshot(path=os.path.join(TMP, f'disp_regia_{W}.png'))
        atteso(not eR, f'Regia: nessun errore {eR[:2]}')
        await b.close()
asyncio.run(main())
if FALLITI: sys.exit(1)
