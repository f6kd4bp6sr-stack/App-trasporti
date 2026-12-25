import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio
"""Regia → 🎂 Compleanni: le date di nascita e «Prova la festa» (solo nell'app di Marco, le app di famiglia non vedono niente).
La simulazione mostra la festa vera della variante scelta: i fuochi per Natale, la torta con le candeline per i compleanni
(anche per chi non ha ancora un nome). Spenta, non compare niente e la festa vera non viene toccata.
Nomi inventati; il calendario della pagina è finto (10 marzo 2027: nessuna festa vera quel giorno)."""
STATO = """() => { const f = document.querySelector('.fm-festa'); if (!f) return null; const q = s => f.querySelector(s), t = s => q(s) ? q(s).innerText.replace(/\\s+/g, ' ').trim() : '';
  return { torta: f.classList.contains('torta'), su: f.classList.contains('su'), tocca: f.classList.contains('tocca'), titolo: t('h1'), scritta: t('small'), detti: t('.vh'), tela: !!q('canvas') }; }"""
async def festa(p): return await p.evaluate(STATO)
async def aspetta(p, cosa, ms):
    s = None
    for _ in range(max(1, ms // 100)):
        s = await festa(p)
        if cosa(s): return s, True
        await p.wait_for_timeout(100)
    return s, False
async def chiudi(p):
    """chiude la festa come farebbe una persona: tocca finché non si chiude"""
    for _ in range(60):
        if await festa(p) is None: return True
        await p.evaluate("document.querySelector('.fm-festa') && document.querySelector('.fm-festa').click()"); await p.wait_for_timeout(250)
    return False
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx3(b); await R.set_viewport_size({'width':393,'height':852})
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(1200)
        await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"); await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        await R.fill('[data-nome=d]','Dario'); await R.dispatch_event('[data-nome=d]','change'); await R.wait_for_timeout(300)
        await R.clock.set_fixed_time(datetime.datetime(2027,3,10,10,0))
        await R.click('#fmChips button[data-k=festa]'); await R.wait_for_timeout(500)
        await R.fill('[data-nasc=r]','1967-05-31'); await R.dispatch_event('[data-nasc=r]','change'); await R.wait_for_timeout(300)
        await R.fill('[data-nasc=d]','2001-07-15'); await R.dispatch_event('[data-nasc=d]','change'); await R.wait_for_timeout(300)
        await R.evaluate("() => { document.activeElement && document.activeElement.blur(); }"); await R.wait_for_timeout(300)  # la pagina si ridisegna quando si esce dal campo
        nas=await R.evaluate("FM.nascite()")
        atteso(nas.get('r')=={'md':'05-31','anno':1967} and nas.get('d')=={'md':'07-15','anno':2001}, 'le date di nascita scritte in Regia restano salvate: '+str(nas))
        # ---- la pagina: una riga per persona col conto, e il testo che spiega torta e conto da 30 giorni ----
        righe=await R.evaluate("[...document.querySelectorAll('.cmp')].map(x=>x.innerText.replace(/\\s+/g,' ').trim())")
        atteso(len(righe)==7 and '82 giorni' in righe[0] and '60 anni' in righe[0], 'sette righe (Marco e i sei ingressi); la prima conta i giorni e gli anni: '+str(righe[:1]))
        testo=(await R.inner_text('#fmCorpo')).replace('\n',' ')
        atteso('torta' in testo and '30 giorni' in testo and 'fuochi d\'artificio il 24 dicembre' in testo, 'la pagina spiega: torta nei compleanni, conto da 30 giorni, fuochi a Natale')
        await R.evaluate("document.getElementById('fmRegia').scrollTo(0,0)"); await R.wait_for_timeout(200); await R.screenshot(path=os.path.join(TMP, 'pf_spenta.png'))
        # ---- simulazione accesa: parte subito, con la variante scelta (all'inizio Natale: i fuochi) ----
        await R.click('[data-a=pon]'); s,ok=await aspetta(R,lambda s:bool(s) and s['su'],6000)
        atteso(ok and not s['torta'] and s['titolo']=='Buon Natale!' and s['tela'], 'accesa, variante Natale: i fuochi con «Buon Natale!»: '+str(s))
        atteso(await chiudi(R), 'la prova di Natale si chiude con un tocco')
        # ---- il tuo compleanno: la torta, con le candeline da spegnere ----
        await R.click('[data-v=mio]'); await R.click('[data-a=pvai]'); s,ok=await aspetta(R,lambda s:bool(s) and s['su'],6000)
        atteso(ok and s['torta'] and s['titolo'].startswith('Tanti auguri') and s['detti']=='60 anni', 'variante «il tuo compleanno»: la torta, con gli anni di Marco: '+str(s))
        s,ok=await aspetta(R,lambda s:bool(s) and s['tocca'],6000)
        atteso(ok and s['scritta']=='Tocca per spegnere le candeline', 'variante «il tuo compleanno»: si spengono le candeline con un tocco: '+str(s))
        atteso(await chiudi(R), 'la prova del proprio compleanno si chiude con i tocchi')
        # ---- compleanno di un altro: la torta accesa ----
        await R.click('[data-v=altri]'); await R.click('[data-chi=d]'); await R.click('[data-a=pvai]'); s,ok=await aspetta(R,lambda s:bool(s) and s['su'],6000)
        atteso(ok and s['torta'] and s['titolo']=='Oggi è il compleanno di Dario!' and s['detti']=='26 anni', 'variante «compleanno di un altro»: la torta col suo nome e i suoi anni: '+str(s))
        s,ok=await aspetta(R,lambda s:bool(s) and s['tocca'],4000)
        atteso(ok and s['scritta']=='Tocca per entrare', 'variante «compleanno di un altro»: un tocco per entrare: '+str(s))
        atteso(await chiudi(R), 'la prova del compleanno di un altro si chiude con un tocco')
        # chi non ha ancora un nome: la torta lo stesso, senza anni
        await R.click('[data-chi=e]'); await R.click('[data-a=pvai]'); s,ok=await aspetta(R,lambda s:bool(s) and s['su'],6000)
        atteso(ok and s['torta'] and s['titolo']=='Oggi è il compleanno di Ingresso E!' and s['detti']=='', 'chi non ha ancora un nome: la torta lo stesso, senza anni: '+str(s))
        atteso(await chiudi(R), 'anche questa si chiude con un tocco')
        await R.evaluate("document.getElementById('fmRegia').scrollTo(0,0)"); await R.screenshot(path=os.path.join(TMP, 'pf_accesa.png'))
        # ---- riapertura dell'app: con la simulazione accesa la festa riparte, spenta no; la festa vera non viene toccata ----
        await R.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); s,ok=await aspetta(R,lambda s:bool(s) and s['su'],7000)
        atteso(ok and s['torta'] and s['titolo']=='Oggi è il compleanno di Ingresso E!', 'riapertura con la simulazione accesa: la festa riparte: '+str(s))
        atteso(await chiudi(R), 'e si chiude')
        await R.click('[data-a=pon]'); await R.wait_for_timeout(300)
        await R.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); await R.wait_for_timeout(1800)
        atteso(await festa(R) is None, 'riapertura con la simulazione spenta (e nessuna festa vera quel giorno): niente festa')
        vera=await R.evaluate("localStorage.getItem('fm-r-festa')"); prova=json.loads(await R.evaluate("localStorage.getItem('fm-r-festa-prova')") or '{}')
        atteso(vera is None and prova=={'v':'altri','chi':'e','on':False}, 'la simulazione non tocca il ricordo della festa vera e ricorda la sua scelta: '+str(vera)+' '+str(prova))
        print('errori',eR); await b.close()
asyncio.run(main())
