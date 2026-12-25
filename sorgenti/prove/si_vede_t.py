import os
QUI = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(QUI, 'base.py'), encoding='utf-8').read())
_c = open(os.path.join(QUI, 'calcio_t.py'), encoding='utf-8').read().split('\n'); exec('\n'.join(_c[2:_c.index('async def main():')]))  # i dati finti del calcio (espn): la prova non esce in rete
import asyncio
"""Le sezioni di «Per me» si vedono davvero, non solo «ci sono» (25/12/2026: una sigla di stile uguale a quella degli sfondi metteva tutte le schede
una sopra l'altra, e la pagina sembrava vuota). In anteprima da Marco e nell'app di famiglia, con gli sfondi già caricati."""
VIA = "document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove());document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"
# ogni scheda: nel flusso della pagina, non sovrapposta alla precedente, e toccandone il titolo si tocca proprio lei
VEDE = """async q=>{const box=document.querySelector(q);if(!box)return ['manca '+q];const C=[...box.querySelectorAll('.card')].filter(c=>!c.parentElement.closest('.card')&&c.offsetHeight),out=[];if(!C.length)return ['nessuna scheda'];
 for(const c of C){const n=c.id||c.className,p=getComputedStyle(c).position;if(p==='absolute'||p==='fixed')out.push(n+' è '+p);const t=[...c.querySelectorAll('h3,summary,button,p')].find(x=>x.offsetHeight)||c;let e=null;
  for(let g=0;g<4&&!(e&&c.contains(e));g++){t.scrollIntoView({block:'center',inline:'center',behavior:'instant'});await new Promise(r=>setTimeout(r,g?250:30));/* pagine affiancate da scorrere (Turni) e schede che si stanno ancora disegnando */
   const r=t.getBoundingClientRect();e=document.elementFromPoint(r.left+Math.min(12,r.width/2),r.top+r.height/2)}
  if(!c.isConnected)return null;/* la pagina si è ridisegnata mentre la si misurava: questo pezzo non c'è più, si ricomincia */
  if(!e||!c.contains(e))out.push(n+' è coperta da '+(e?e.id||e.className||e.tagName:'niente'))}
 if(C.some(c=>!c.isConnected))return null;
 for(let i=1;i<C.length;i++){const a=C[i-1].getBoundingClientRect(),b=C[i].getBoundingClientRect();if(b.top<a.bottom-2&&b.left<a.right-2&&a.left<b.right-2)out.push((C[i].id||'scheda '+i)+' è sopra la precedente')}return out}"""
CALCIO = re.compile(r'https://(site\.api\.espn\.com|a\.espncdn\.com)/.*')
async def guarda(p, q):
    # Calcio si ridisegna quando arrivano i dati: se capita durante la misura si rimisura da capo. Un difetto vero si segnala alla prima.
    for _ in range(8):
        m = await p.evaluate(VEDE, q)
        if m is not None: return m
        await p.wait_for_timeout(300)
    return ['non smette di ridisegnarsi']
async def main():
    global ctx
    ctx = ctx3
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await ctx(b); await R.context.route(CALCIO, espn); await R.set_viewport_size({'width': 393, 'height': 852}); await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate(VIA)
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        E, eE = await entra(b, R, 'c'); await E.context.route(CALCIO, espn); await E.set_viewport_size({'width': 393, 'height': 852}); await E.evaluate(VIA)
        ids = await R.evaluate("FM.catalogo().filter(x=>x.evidenza&&!x.nascosto&&x.sezione==='mio').map(x=>x.id)"); atteso({'caluso', 'semestre', 'ingegneria'} <= set(ids), 'le sezioni da vedere: ' + str(ids))
        for k in ids:
            await R.evaluate(VIA); await R.click('#fmMenuBtn'); await R.wait_for_timeout(350); v = R.locator(f'#fmMenuV [data-k=prova-{k}]')
            if not await v.count(): await R.keyboard.press('Escape'); atteso(k == 'turni', f'{k} è nel menu di Marco'); await R.reload(); await R.wait_for_timeout(1200); continue
            await v.click(); await R.wait_for_timeout(1300); m = await guarda(R, '#fmProva'); atteso(not m, f'da Marco, {k}: {m[:6]}'); await R.evaluate("scrollTo(0,0)"); await R.screenshot(path=os.path.join(TMP, f'marco-{k}.png'))
        await R.evaluate("ids=>FM.assegnaModuli('c',ids)", ids); await R.evaluate("FM.sync()"); await R.wait_for_timeout(1000); await E.evaluate("FM.sync()"); await E.wait_for_timeout(1000)
        await E.evaluate("apri('trasporti')"); await E.wait_for_timeout(900); atteso(await E.locator('#fmSf').count() == 1, 'nell\'app di famiglia gli sfondi sono caricati')
        for k in ids:
            await E.evaluate(VIA); await E.evaluate("k=>apriAmpliamento('mio',k)", k); await E.wait_for_timeout(1300); m = await guarda(E, '#fmMod'); atteso(not m, f'in famiglia, {k}: {m[:6]}')
        print('errori', eR + eE); atteso(not (eR + eE), 'nessun errore'); await b.close()
asyncio.run(main())
