import os
QUI=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(QUI, 'base.py'), encoding='utf-8').read())
CON_MESSAGGI = True # la prova usa la chat: Regia dà il modulo «Messaggi»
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
# tasti e campi con la scritta scura su fondo scuro (i simboli come ☰ non passano dalla misura dei testi): colore quasi nero,
# nessun fondo proprio, e sotto un fondo quasi nero
SCURI = """(()=>{const lum=c=>{let m=(c.replace(/^color\\(srgb/,'').match(/[\\d.]+/g)||[]).map(Number);if(m.length<3)return null;if(/^color\\(/.test(c))m=[m[0]*255,m[1]*255,m[2]*255].concat(m.slice(3));const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return [.2126*f(m[0])+.7152*f(m[1])+.0722*f(m[2]),m.length>3?m[3]:1]};
 const out=[];document.querySelectorAll('header button,header a,nav button,#main button,#main input,#main select,#main textarea,#main a').forEach(e=>{const r=e.getBoundingClientRect();if(!r.width||!r.height||!(e.textContent||e.value||e.placeholder||'').trim())return;
  const s=getComputedStyle(e),c=lum(s.color);if(!c||c[0]>.03||c[1]<.5)return;let p=e,b=null;while(p){const q=getComputedStyle(p);if(q.backgroundImage!=='none')return;const x=lum(q.backgroundColor);if(x&&x[1]>.5){b=x[0];break}p=p.parentElement}
  if(b===null)b=lum(getComputedStyle(document.documentElement).getPropertyValue('--fm-bg')||'rgb(255,255,255)')?(/^#0{3,6}$/.test(getComputedStyle(document.documentElement).getPropertyValue('--fm-bg').trim())?0:1):1;
  if(b<.03)out.push((e.id||e.className||e.tagName)+' «'+(e.textContent||e.placeholder||'').trim().slice(0,14)+'»')});return [...new Set(out)]})()"""
async def casa(p, dove, tema, radici):
    """«Regole di casa» di Carte, con una regola scritta: portata al centro e misurata da sola (22/12/2026: marrone su vetro scuro, e scorrendo a passi si vedeva solo a volte)."""
    if not await p.locator(radici[0]+' .cr-casa .cr-r').count():
        await p.fill(radici[0]+' .cr-casa input','Chi perde mescola'); await p.locator(radici[0]+' .cr-casa button',has_text='Aggiungi').click(); await p.wait_for_timeout(500)
    await p.evaluate("(r)=>document.querySelector(r+' .cr-casa').scrollIntoView({block:'center'})", radici[0]); await p.wait_for_timeout(400)
    viste=await p.evaluate("(r)=>[...document.querySelectorAll(r+' .cr-casa h3,'+r+' .cr-casa .cr-r span')].filter(e=>{const b=e.getBoundingClientRect(),t=document.elementFromPoint(b.left+b.width/2,b.top+b.height/2);return t&&(t===e||e.contains(t)||t.contains(e))}).length", radici[0])
    n,m=await leggibile(p, radici=radici); m=[x for x in m if 'cr-casa' in str(x) or 'Chi perde' in str(x) or 'mescola' in str(x)]; n=viste; print(f'Regole di casa {dove} {tema}: {n} scritte, sotto la soglia {len(m)}', m[:6])
    atteso(n>=2 and not m, f'«Regole di casa» in {dove} al {tema} si legge (misurate {n}): {m[:6]}')
async def main():
    global ctx
    ctx=ctx3
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx(b)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        fatti=set(); err=[]
        for k in 'acd':
            E,eE=await entra(b,R,k)
            if k=='c': await R.evaluate("FM.assegnaModuli('c',['caluso','viaggi','semestre','ingegneria'])"); await R.evaluate('FM.sync()'); await R.wait_for_timeout(1000); await E.evaluate('FM.sync()'); await E.wait_for_timeout(1000)  # spento per tutti nel catalogo: qui si accende per misurarlo
            await E.context.route(re.compile(r'https://(site\.api\.espn\.com|a\.espncdn\.com)/.*'), espn); await E.set_viewport_size({'width':393,'height':852}); await E.evaluate(VIA)
            mods=await E.evaluate("['mio','angolo','noi','altro'].flatMap(s=>FM.idsSezione(s).map(id=>[s,id]))")
            pag=[('oggi',"apri('casa')"),('trasporti',"apri('trasporti')"),('messaggi',"apri('messaggi')"),('calendario',"apri('calendario')"),('impostazioni',"apri('imp')")] if k=='a' else []
            pag+=[(i,f"apriAmpliamento('{s}','{i}')") for s,i in mods if i not in fatti]; fatti|={i for s,i in mods}
            for tema in ('sistema','scuro','chiaro'):
                # «sistema»: tema «come l'iPhone» (quello di partenza) con il telefono in scuro; qui il tasto del menu era nero su nero
                if tema=='sistema': await E.emulate_media(color_scheme='dark'); await E.evaluate("FM.profilo({pref:Object.assign({},(FM.mio().prof||{}).pref||{},{tema:'auto'})});document.documentElement.removeAttribute('data-tema')")
                else: await E.emulate_media(color_scheme='light'); await E.evaluate(TEMA, tema)
                for nome,ap in pag:
                    await E.evaluate(ap); await E.wait_for_timeout(1300); await E.evaluate(VIA)
                    if nome=='calcio' and await E.locator('[data-tifo="110"]').count(): await E.click('[data-tifo="110"]'); await E.wait_for_timeout(1800)
                    await E.evaluate("document.querySelectorAll('#main details').forEach(d=>d.open=true)"); await E.wait_for_timeout(300)
                    if tema!='chiaro': sc=await E.evaluate(SCURI); atteso(not sc, f'{nome} {tema}: tasti o campi scuri su fondo scuro: {sc}')
                    mis,male=await misura(E); print(f'{nome:12} {tema:6}: {mis} scritte misurate, sotto la soglia {len(male)}', male[:6])
                    atteso(mis>=10 and not male, f'{nome} al {tema}: ogni scritta ha contrasto sufficiente (misurate {mis}): {male[:6]}')
                    if nome=='carte': await casa(E,'Family',tema,('#main',))
            err+=eE; await E.context.close()
        atteso(fatti>={'barzellette','settimana','lista','regali','agenda','note','carte','turni','calcio','caluso','viaggi','semestre','ingegneria'}, 'misurati tutti i moduli: '+str(sorted(fatti)))
        # la pagina Carte dentro l'app di Marco, sopra la pergamena
        await R.set_viewport_size({'width':393,'height':852})
        await R.evaluate("document.getElementById('fmMenuBtn').click()"); await R.wait_for_timeout(300); await R.evaluate("document.querySelector('#fmMenuV [data-k=\"prova-carte\"]').click()"); await R.wait_for_timeout(1500)
        for tema in ('scuro','chiaro'):
            await R.evaluate("(t)=>document.documentElement.setAttribute('data-tema',t)", tema); await R.wait_for_timeout(300)
            await R.evaluate("document.querySelectorAll('#fmRegia details').forEach(d=>d.open=true)"); await R.wait_for_timeout(300)
            mis,male=await misura(R, scorri="document.getElementById('fmRegia').scrollTo(0,%d)", alto="document.getElementById('fmRegia').scrollHeight", radici=('#fmRegia',))
            print(f'Carte in Regia {tema:6}: {mis} scritte misurate, sotto la soglia {len(male)}', male[:6])
            atteso(mis>=10 and not male, f'Carte nell\'app di Marco al {tema}: ogni scritta ha contrasto sufficiente (misurate {mis}): {male[:6]}')
            await casa(R,'app di Marco',tema,('#fmRegia',))
        atteso(not err and not eR, f'nessun errore: {err[:3]} {eR[:3]}')
        await b.close()
asyncio.run(main())
