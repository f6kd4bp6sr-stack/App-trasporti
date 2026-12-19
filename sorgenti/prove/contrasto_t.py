import os
QUI=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(QUI, 'base.py'), encoding='utf-8').read())
exec(open(os.path.join(QUI, 'leggibile.py'), encoding='utf-8').read())
_c=open(os.path.join(QUI, 'calcio_t.py'), encoding='utf-8').read().split('\n'); exec('\n'.join(_c[2:_c.index('async def main():')]))  # i dati finti del calcio (espn)
import asyncio
"""Misura completa del contrasto (19/12/2026). Ogni scritta di ogni pagina e di ogni modulo, al chiaro e al buio, con tutti i riquadri
chiusi (<details>) aperti e scorrendo la pagina fino in fondo: nessuna deve stare sotto la soglia (4,5; 3 per le scritte grandi).
Nasce da un difetto vero: la lucentezza dei tasti aveva coperto il fondo oro di «Inizia» nelle Carte (scritta scura su fondo scuro)
e nessuna prova lo vedeva, perché sfondi_t misura solo alcune pagine e senza aprire i riquadri.
Gli ingressi a, c e d insieme hanno tutti i moduli; in più la pagina Carte dentro l'app di Marco (sopra la pergamena), al buio e al chiaro."""
VIA="document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove())"
TEMA="(t)=>{FM.profilo({pref:Object.assign({},(FM.mio().prof||{}).pref||{},{tema:t})});document.documentElement.setAttribute('data-tema',t)}"
async def misura(p, scorri="window.scrollTo(0,%d)", alto="document.documentElement.scrollHeight", **kw):
    """Scorre la pagina a passi e raccoglie le scritte sotto soglia (una volta sola ciascuna)."""
    H=await p.evaluate(alto); male=[]; mis=0; y=0
    while y<min(H,9000):
        await p.evaluate(scorri % y); await p.wait_for_timeout(120); n,m=await leggibile(p, **kw); mis+=n; male+=m; y+=600
    await p.evaluate(scorri % 0); visti=set()
    return mis,[x for x in male if not (str(x[1:4]) in visti or visti.add(str(x[1:4])))]
async def main():
    global ctx
    ctx=ctx3
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx(b)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        fatti=set(); err=[]
        for k in 'acd':
            E,eE=await entra(b,R,k); await E.context.route(re.compile(r'https://(site\.api\.espn\.com|a\.espncdn\.com)/.*'), espn); await E.set_viewport_size({'width':393,'height':852}); await E.evaluate(VIA)
            mods=await E.evaluate("['mio','angolo','noi','altro'].flatMap(s=>FM.idsSezione(s).map(id=>[s,id]))")
            pag=[('oggi',"apri('casa')"),('trasporti',"apri('trasporti')"),('messaggi',"apri('messaggi')"),('calendario',"apri('calendario')"),('impostazioni',"apri('imp')")] if k=='a' else []
            pag+=[(i,f"apriAmpliamento('{s}','{i}')") for s,i in mods if i not in fatti]; fatti|={i for s,i in mods}
            for tema in ('scuro','chiaro'):
                await E.evaluate(TEMA, tema)
                for nome,ap in pag:
                    await E.evaluate(ap); await E.wait_for_timeout(1300); await E.evaluate(VIA)
                    if nome=='calcio' and await E.locator('[data-tifo="110"]').count(): await E.click('[data-tifo="110"]'); await E.wait_for_timeout(1800)
                    await E.evaluate("document.querySelectorAll('#main details').forEach(d=>d.open=true)"); await E.wait_for_timeout(300)
                    mis,male=await misura(E); print(f'{nome:12} {tema:6}: {mis} scritte misurate, sotto la soglia {len(male)}', male[:6])
                    atteso(mis>=10 and not male, f'{nome} al {tema}: ogni scritta ha contrasto sufficiente (misurate {mis}): {male[:6]}')
            err+=eE; await E.context.close()
        atteso(fatti>={'barzellette','settimana','lista','regali','agenda','note','carte','turni','calcio'}, 'misurati tutti i moduli: '+str(sorted(fatti)))
        # la pagina Carte dentro l'app di Marco, sopra la pergamena
        await R.set_viewport_size({'width':393,'height':852})
        await R.evaluate("document.getElementById('fmMenuBtn').click()"); await R.wait_for_timeout(300); await R.evaluate("document.querySelector('#fmMenuV [data-k=\"prova-carte\"]').click()"); await R.wait_for_timeout(1500)
        for tema in ('scuro','chiaro'):
            await R.evaluate("(t)=>document.documentElement.setAttribute('data-tema',t)", tema); await R.wait_for_timeout(300)
            await R.evaluate("document.querySelectorAll('#fmRegia details').forEach(d=>d.open=true)"); await R.wait_for_timeout(300)
            mis,male=await misura(R, scorri="document.getElementById('fmRegia').scrollTo(0,%d)", alto="document.getElementById('fmRegia').scrollHeight", radici=('#fmRegia',))
            print(f'Carte in Regia {tema:6}: {mis} scritte misurate, sotto la soglia {len(male)}', male[:6])
            atteso(mis>=10 and not male, f'Carte nell\'app di Marco al {tema}: ogni scritta ha contrasto sufficiente (misurate {mis}): {male[:6]}')
        atteso(not err and not eR, f'nessun errore: {err[:3]} {eR[:3]}')
        await b.close()
asyncio.run(main())
