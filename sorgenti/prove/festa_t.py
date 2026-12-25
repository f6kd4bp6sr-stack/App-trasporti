import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio
"""La piccola festa (festa.js, la stessa in tutte le app). Dal 25/12/2026 nei compleanni c'è la torta con le candeline:
chi festeggia le spegne con un tocco (poi coriandoli e palloncini) ed entra con un secondo tocco; gli altri vedono la torta accesa
ed entrano con un tocco. Il 24 dicembre restano i fuochi d'artificio. La festa non deve mai bloccare l'app: si chiude da sola,
con «Riduci movimento» è un'immagine ferma che si chiude al primo tocco, e si chiude anche se il disegno si rompe.
Nomi inventati; il calendario delle pagine è finto (2 aprile e 24 dicembre 2027)."""
VIA = "document.querySelectorAll('.benv,.fm-festa').forEach(x=>x.remove()); document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"  # il riquadro #pop di Muoviti si nasconde, non si toglie: l'app lo usa
# com'è la festa in questo momento, letta dalla pagina (None se non c'è)
STATO = """() => { const f = document.querySelector('.fm-festa'); if (!f) return null; const q = s => f.querySelector(s), t = s => q(s) ? q(s).innerText.replace(/\\s+/g, ' ').trim() : '';
  const cv = q('canvas'); let pieni = -1, impronta = 0;
  if (cv && cv.width) { const d = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data; pieni = 0; for (let i = 3; i < d.length; i += 16) { if (d[i]) pieni++; impronta = (impronta * 31 + d[i - 3] + d[i - 2] * 3 + d[i - 1] * 7 + d[i]) >>> 0; } pieni = pieni / (d.length / 16); }
  return { torta: f.classList.contains('torta'), su: f.classList.contains('su'), tocca: f.classList.contains('tocca'), titolo: t('h1'), sotto: t('p:not(.vh)'), scritta: t('small'),
    numerone: !!q('.anni'), detti: t('.vh'), tinta: q('h1') ? getComputedStyle(q('h1')).color : '', nome: f.getAttribute('aria-label'), fermo: !!q('.fermo'), tela: !!cv, pieni, impronta,
    giusta: !!cv && cv.width === Math.round(f.clientWidth * Math.min(2, devicePixelRatio || 1)) && cv.height === Math.round(f.clientHeight * Math.min(2, devicePixelRatio || 1)), largo: f.clientWidth > f.clientHeight }; }"""
# quanti punti pieni (festoni, torta, candeline, fiamme: non gli aloni di luce) stanno sotto il titolo e la riga sotto; e il corpo del titolo
COPERTO = """() => { const f = document.querySelector('.fm-festa'), cv = f.querySelector('canvas'), k = cv.width / f.clientWidth, d = cv.getContext('2d'); let coperti = 0, tot = 0;
  for (const e of f.querySelectorAll('h1, p:not(.vh)')) { const r = e.getBoundingClientRect(), px = d.getImageData(Math.max(0, Math.floor(r.left * k)), Math.max(0, Math.floor(r.top * k)), Math.ceil(r.width * k), Math.ceil(r.height * k)).data;
    for (let i = 3; i < px.length; i += 4) { tot++; if (px[i] >= 250) coperti++; } }
  const tutto = d.getImageData(0, 0, cv.width, cv.height).data; let pieni = 0; for (let i = 3; i < tutto.length; i += 4) if (tutto[i] >= 250) pieni++;
  return { coperti, tot, pieni: pieni / (tutto.length / 4), corpo: getComputedStyle(f.querySelector('h1')).fontSize, righe: Math.round(f.querySelector('h1').getBoundingClientRect().height / parseFloat(getComputedStyle(f.querySelector('h1')).lineHeight)) }; }"""
async def festa(p): return await p.evaluate(STATO)
async def aspetta(p, cosa, ms):
    """aspetta (al massimo ms) che lo stato della festa soddisfi «cosa»; rende l'ultimo stato letto e se è andata"""
    s = None
    for _ in range(max(1, ms // 100)):
        s = await festa(p)
        if cosa(s): return s, True
        await p.wait_for_timeout(100)
    return s, False
async def vista(p, k):
    """il ricordo «festa già vista» dell'app di famiglia k (scritto come JSON)"""
    return json.loads(await p.evaluate("k=>localStorage.getItem('fm-'+k+'-festa')", k) or 'null')
async def tocca(p): await p.evaluate("document.querySelector('.fm-festa') && document.querySelector('.fm-festa').click()")
async def main():
    global ctx
    ctx=ctx3
    async with async_playwright() as pw:
        b=await pw.chromium.launch()
        R,eR=await ctx(b); await R.set_viewport_size({'width':393,'height':852}); await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate(VIA)
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        await R.evaluate("FM.impostaNome('a','Anna'); FM.impostaNome('b','Bice'); FM.impostaNome('c','Carlo'); FM.impostaCompleanno('c','2015-04-02'); FM.sync()"); await R.wait_for_timeout(1200)
        # ---- 0. che festa è (le regole, con date finte): torta per i compleanni, fuochi per Natale ----
        OGGI="""([comp, nas, io, a, m, g]) => FM_FESTA.oggi({ compleanni: () => comp, nascite: () => nas, nome: k => ({a:'Anna',b:'Bice',c:'Carlo'})[k] || 'Ingresso ' + k.toUpperCase(), colore: FM.colore }, io, new Date(a, m - 1, g, 12))"""
        col=await R.evaluate("FM.colore ? ['a','c','r'].map(FM.colore) : null")
        atteso(bool(col) and all(re.fullmatch(r'#[0-9a-f]{6}',x or '') for x in col) and len(set(col))==3, 'il motore dice il colore di ognuno (quello del suo tondino): '+str(col))
        f=await R.evaluate(OGGI,[{'c':'04-02'},{'c':{'md':'04-02','anno':2015}},'c',2027,4,2])
        atteso(f and f.get('scena')=='torta' and f.get('tu') is True and f.get('anni')==12 and bool(col) and f.get('colore')==col[1], 'chi festeggia: scena con la torta, sua, col suo colore e i suoi anni: '+str(f))
        f=await R.evaluate(OGGI,[{'c':'04-02'},{'c':{'md':'04-02','anno':2015}},'a',2027,4,2])
        atteso(f and f.get('scena')=='torta' and not f.get('tu') and f.get('anni')==12 and bool(col) and f.get('colore')==col[1], 'gli altri: la stessa torta, col colore di chi festeggia: '+str(f))
        f=await R.evaluate(OGGI,[{'a':'04-02','c':'04-02'},{},'b',2027,4,2])
        atteso(f and f.get('scena')=='torta' and not f.get('colore') and not f.get('anni') and 'Anna e Carlo' in f.get('titolo',''), 'due compleanni lo stesso giorno: una torta sola, senza anni e senza il colore di uno dei due: '+str(f))
        f=await R.evaluate(OGGI,[{'a':'12-24'},{},'a',2027,12,24])
        atteso(f and not f.get('scena') and f.get('titolo')=='Buon Natale!' and 'buon compleanno' in f.get('sotto',''), 'il 24 dicembre resta Natale (fuochi), anche per chi compie gli anni: '+str(f))
        # ---- le app: chi festeggia (Carlo), un altro (Anna), Marco ----
        K,eK=await entra(b,R,'c'); await K.set_viewport_size({'width':393,'height':852})
        A,eA=await entra(b,R,'a'); await A.set_viewport_size({'width':393,'height':852})
        GIORNO=datetime.datetime(2027,4,2,10,0)
        for p in (K,A,R): await p.clock.set_fixed_time(GIORNO)
        async def apre(p,k):
            """la prima apertura del giorno: toglie il ricordo della festa e chiama l'apertura. Prima non deve esserci nessuna festa in giro"""
            c=await p.evaluate("k=>{const c=!!document.querySelector('.fm-festa'); document.querySelectorAll('.benv').forEach(x=>x.remove()); localStorage.removeItem('fm-'+k+'-festa'); benvenutoApertura(); return c}",k)
            atteso(not c, 'prima di aprire non c\'è una festa rimasta da prima')
        async def chiudi(p):
            """chiude la festa come farebbe una persona: tocca finché non si chiude (chi festeggia deve prima spegnere le candeline)"""
            for _ in range(60):
                if await festa(p) is None: return True
                await tocca(p); await p.wait_for_timeout(250)
            return False
        # ---- 1. chi festeggia: torta, candeline da spegnere con un tocco, poi si entra ----
        await apre(K,'c'); await K.wait_for_timeout(700); await tocca(K)  # un tocco subito, prima che le candeline siano accese
        s,ok=await aspetta(K,lambda s:bool(s) and s['su'],6000)
        atteso(ok and s['torta'] and s['tela'] and s['titolo']=='Tanti auguri, Carlo!' and s['sotto']=='Buon compleanno da tutta la famiglia 🎂', 'chi festeggia: la festa con la torta e il suo augurio: '+str(s))
        atteso(ok and s['tinta']=='rgb(255, 255, 255)', 'il titolo è bianco: '+str(s and s['tinta']))
        atteso(ok and not s['numerone'] and s['detti']=='12 anni' and s['nome']=='Tanti auguri, Carlo!', 'gli anni sono le candeline: niente numero grande, ma «12 anni» resta per chi ascolta lo schermo: '+str(s))
        s,ok=await aspetta(K,lambda s:bool(s) and s['tocca'],6000)
        atteso(ok and s['scritta']=='Tocca per spegnere le candeline', 'il tocco dato troppo presto non ha chiuso né spento niente: a candeline accese compare «Tocca per spegnere le candeline»: '+str(s))
        atteso(ok and s['pieni']>.03, 'la scena è disegnata davvero (tela non vuota): '+str(s and s['pieni']))
        await K.screenshot(path=os.path.join(TMP,'ft_torta_accesa.png'))
        await tocca(K); await K.wait_for_timeout(150); s=await festa(K)
        atteso(bool(s) and not s['tocca'], 'il primo tocco spegne le candeline e non chiude la festa: '+str(s))
        atteso(bool(s) and s['scritta']=='Tocca per spegnere le candeline', 'la scritta non cambia sotto gli occhi mentre sparisce: diventa «Tocca per entrare» solo quando ricompare: '+str(s and s['scritta']))
        await K.screenshot(path=os.path.join(TMP,'ft_torta_soffio.png'))
        s,ok=await aspetta(K,lambda s:bool(s) and s['tocca'],4000)
        atteso(ok and s['scritta']=='Tocca per entrare', 'dopo il soffio (coriandoli e palloncini) compare «Tocca per entrare»: '+str(s))
        await K.screenshot(path=os.path.join(TMP,'ft_torta_festa.png'))
        # il telefono viene girato a festa in corso: la scena si rifà alla nuova misura e resta al punto in cui era (candeline già spente)
        await K.set_viewport_size({'width':852,'height':393}); await K.wait_for_timeout(500); s=await festa(K)
        atteso(bool(s) and s['torta'] and s['largo'] and s['giusta'] and s['pieni']>.01, 'telefono girato: la scena riempie il nuovo schermo: '+str(s))
        atteso(bool(s) and s['tocca'] and s['scritta']=='Tocca per entrare', 'telefono girato: le candeline restano spente, non si ricomincia da capo: '+str(s))
        await K.screenshot(path=os.path.join(TMP,'ft_torta_girata.png'))
        await K.set_viewport_size({'width':393,'height':852}); await K.wait_for_timeout(500); s=await festa(K)
        atteso(bool(s) and not s['largo'] and s['giusta'] and s['tocca'] and s['scritta']=='Tocca per entrare', 'telefono rimesso dritto: la festa continua: '+str(s))
        await tocca(K); s,ok=await aspetta(K,lambda s:s is None,2000)
        atteso(ok and await vista(K,'c')=='comp-c-2027', 'il secondo tocco chiude e la festa resta segnata come vista: '+str(await vista(K,'c')))
        await K.evaluate("benvenutoApertura()"); await K.wait_for_timeout(600)
        atteso(await festa(K) is None, 'alla seconda apertura dello stesso giorno la festa non torna')
        # in Oggi il tasto per rivederla
        await K.evaluate("document.querySelectorAll('.benv').forEach(x=>x.remove()); apri('casa')"); await K.wait_for_timeout(500)
        t=(await K.inner_text('[data-festa]')).replace('\n',' ') if await K.locator('[data-festa]').count() else ''
        atteso('🎂' in t and 'Tanti auguri, Carlo!' in t and 'Rivedi la festa' in t, 'in Oggi c\'è «🎂 … Rivedi la festa»: '+t)
        if t: await K.click('[data-festa]')
        s,ok=await aspetta(K,lambda s:bool(s) and s['su'],6000); atteso(ok and s['torta'], '«Rivedi la festa» riapre la torta: '+str(s))
        atteso(await chiudi(K), 'la festa rivista si chiude con i tocchi')
        # da sola: senza toccare niente la festa finisce e si chiude
        await apre(K,'c'); await K.wait_for_timeout(1000); s0=await festa(K); s,ok=await aspetta(K,lambda s:s is None,24000)
        atteso(bool(s0) and ok and await vista(K,'c')=='comp-c-2027', 'senza tocchi la festa di chi compie gli anni si chiude da sola e resta segnata come vista')
        # ---- 2. un altro di famiglia: la torta accesa, un tocco per entrare ----
        await apre(A,'a'); await A.wait_for_timeout(700); await tocca(A); await A.wait_for_timeout(500)
        atteso(bool(await festa(A)), 'un tocco appena aperta (meno di due secondi) non la chiude per sbaglio')
        s,ok=await aspetta(A,lambda s:bool(s) and (s['su'] or s['tocca']),6000)
        atteso(ok and s['su'] and not s['tocca'], 'gli altri: prima compare di chi è il compleanno, poi «Tocca per entrare» (non si entra senza averlo letto): '+str(s))
        atteso(ok and s['torta'] and s['titolo']=='Oggi è il compleanno di Carlo!' and s['sotto']=='Non dimenticare gli auguri 🎂' and s['detti']=='12 anni' and not s['numerone'], 'gli altri: la torta con l\'invito a fare gli auguri: '+str(s))
        s,ok=await aspetta(A,lambda s:bool(s) and s['tocca'],4000)
        atteso(ok and s['scritta']=='Tocca per entrare', 'per gli altri la scritta è «Tocca per entrare»: '+str(s))
        await A.wait_for_timeout(500); await A.screenshot(path=os.path.join(TMP,'ft_torta_altri.png'))
        await tocca(A); s,ok=await aspetta(A,lambda s:s is None,2000)
        atteso(ok and await vista(A,'a')=='comp-c-2027', 'per gli altri un tocco chiude e resta segnata come vista: '+str(await vista(A,'a')))
        # ---- 3. Marco: alla riapertura la stessa torta; da sola si chiude ----
        await R.evaluate("localStorage.removeItem('fm-r-festa'); document.dispatchEvent(new Event('visibilitychange'))")
        s,ok=await aspetta(R,lambda s:bool(s) and s['su'],7000)
        atteso(ok and s['torta'] and s['titolo']=='Oggi è il compleanno di Carlo!', 'Marco: alla riapertura la torta del compleanno: '+str(s))
        atteso(ok and s['tinta']=='rgb(255, 255, 255)', 'Marco: il titolo è bianco come nelle altre app (non prende il colore dei titoli di Muoviti): '+str(s and s['tinta']))
        s,ok=await aspetta(R,lambda s:s is None,24000)
        atteso(ok and await R.evaluate("localStorage.getItem('fm-r-festa')")=='comp-c-2027', 'Marco: senza tocchi si chiude da sola e resta segnata come vista')
        await R.click('#fmTab [data-t=oggi]'); await R.wait_for_timeout(500)
        t=(await R.inner_text('[data-rivedi]')).replace('\n',' ') if await R.locator('[data-rivedi]').count() else ''
        atteso('🎂' in t and 'Rivedi la festa' in t, 'Marco, in Oggi: «🎂 … Rivedi la festa»: '+t)
        # ---- 4. «Riduci movimento»: la torta ferma, la scritta subito, un tocco chiude ----
        await K.emulate_media(reduced_motion='reduce'); await apre(K,'c'); await K.wait_for_timeout(500); s=await festa(K)
        atteso(bool(s) and s['torta'] and s['su'] and s['tocca'] and s['scritta']=='Tocca per entrare' and s['pieni']>.03, 'movimento ridotto: torta ferma già disegnata, testo e «Tocca per entrare» subito: '+str(s))
        await K.screenshot(path=os.path.join(TMP,'ft_torta_ferma.png'))
        await K.wait_for_timeout(600); s2=await festa(K)
        atteso(bool(s) and bool(s2) and s['impronta']==s2['impronta'], 'movimento ridotto: il disegno resta fermo')
        await tocca(K); s,ok=await aspetta(K,lambda s:s is None,2000); atteso(ok, 'movimento ridotto: un tocco chiude')
        await K.emulate_media(reduced_motion='no-preference')
        # ---- 5. se il disegno si rompe la festa non blocca l'app: testo, «Tocca per entrare», un tocco chiude ----
        await K.evaluate("() => { window._di = CanvasRenderingContext2D.prototype.drawImage; CanvasRenderingContext2D.prototype.drawImage = function () { throw new Error('disegno rotto (prova)'); }; }")
        await apre(K,'c'); s,ok=await aspetta(K,lambda s:bool(s) and s['su'] and s['tocca'],4000)
        atteso(ok and s['scritta']=='Tocca per entrare' and s['titolo']=='Tanti auguri, Carlo!', 'disegno rotto: restano il testo e «Tocca per entrare»: '+str(s))
        await tocca(K); s,ok=await aspetta(K,lambda s:s is None,2000); atteso(ok, 'disegno rotto: un tocco chiude lo stesso')
        await K.evaluate("() => { CanvasRenderingContext2D.prototype.drawImage = window._di; }")
        # ---- 6. il 24 dicembre: i fuochi di prima ----
        await A.clock.set_fixed_time(datetime.datetime(2027,12,24,9,0)); await apre(A,'a'); s,ok=await aspetta(A,lambda s:bool(s) and s['su'],6000)
        atteso(ok and not s['torta'] and s['tela'] and s['titolo']=='Buon Natale!' and s['sotto'].startswith('Auguri da tutta la famiglia 🎄'), 'il 24 dicembre: i fuochi, non la torta: '+str(s))
        s,ok=await aspetta(A,lambda s:bool(s) and s['tocca'] and s['pieni']>0,5000)
        atteso(ok and s['scritta']=='Tocca per entrare', 'Natale: i fuochi si disegnano e si entra con un tocco: '+str(s))
        await tocca(A); s,ok=await aspetta(A,lambda s:s is None,2000)
        atteso(ok and await vista(A,'a')=='natale-2027', 'Natale: un tocco chiude e resta segnata come vista')
        await A.evaluate("document.querySelectorAll('.benv').forEach(x=>x.remove()); apri('casa')"); await A.wait_for_timeout(500)
        t=(await A.inner_text('[data-festa]')).replace('\n',' ') if await A.locator('[data-festa]').count() else ''
        atteso('🎆' in t and 'Buon Natale!' in t, 'Natale, in Oggi: «🎆 Buon Natale! Rivedi la festa»: '+t)
        await A.emulate_media(reduced_motion='reduce'); await apre(A,'a'); await A.wait_for_timeout(500); s=await festa(A)
        atteso(bool(s) and not s['torta'] and s['fermo'] and s['tocca'], 'Natale con movimento ridotto: le scintille ferme di prima: '+str(s))
        atteso(await chiudi(A), 'Natale con movimento ridotto: un tocco chiude')
        # ---- 7. la scena si adatta allo schermo: il testo non finisce mai sotto i festoni o sotto la torta; su iPad il testo è più grande ----
        LUNGO='Oggi è il compleanno di Anna, di Bice, di Carlo, di Dario, di Elena e anche di Franco!'
        await R.emulate_media(reduced_motion='reduce')
        for (w,h,titolo,corpo,nome) in ((393,852,'Tanti auguri, Carlo!','34px','telefono'),(390,844,LUNGO,'34px','telefono, titolo molto lungo'),(874,402,'Tanti auguri, Carlo!','34px','telefono di traverso'),
                                        (834,1210,'Tanti auguri, Carlo!','44px','iPad'),(1210,834,LUNGO,'44px','iPad di traverso, titolo molto lungo'),(1376,1032,'Tanti auguri, Carlo!','44px','iPad grande di traverso')):
            await R.set_viewport_size({'width':w,'height':h}); await R.wait_for_timeout(250)
            await R.evaluate("t => { FM_FESTA.mostra({ scena: 'torta', tu: true, anni: 12, colore: '#1e9e5a', titolo: t, sotto: 'Buon compleanno da tutta la famiglia 🎂' }); }",titolo)
            await R.wait_for_timeout(1000); g=await R.evaluate(COPERTO)
            atteso(g['tot']>0 and g['coperti']==0 and g['pieni']>.02, nome+' ('+str(w)+'×'+str(h)+'): festoni e torta non coprono il testo: '+str(g))
            atteso(g['corpo']==corpo, nome+': il titolo è grande '+corpo+': '+str(g['corpo']))
            await R.screenshot(path=os.path.join(TMP,'ft_misura_%dx%d.png'%(w,h)))
            await tocca(R); s,ok=await aspetta(R,lambda s:s is None,2500); atteso(ok, nome+': un tocco chiude')
        await R.emulate_media(reduced_motion='no-preference'); await R.set_viewport_size({'width':393,'height':852})
        print('errori',eR,eK,eA); await b.close()
asyncio.run(main())
