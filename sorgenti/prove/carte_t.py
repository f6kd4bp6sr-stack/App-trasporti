import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio
"""Ampliamento Carte (solo ingresso c): nuova partita da 2 a 4 giocatori nei tre modi, il tavolo a tutto schermo con i riquadri
girati, vita, veleno, danno da comandante, sconfitte e vittoria, annulla, turno, dado, serata e storico, regole di casa."""
VIA="document.querySelectorAll('.benv,.fm-festa,.fm-busta').forEach(x=>x.remove())"
M="FM.moduli.carte.prova"
async def tocca(E, sel, volte=1):
    for _ in range(volte): await E.evaluate("(s)=>document.querySelector(s).click()", sel)
    await E.wait_for_timeout(120)
async def apri(E):
    await E.evaluate(VIA); await E.evaluate("apriAmpliamento('mio','carte')"); await E.wait_for_timeout(1300); await E.evaluate(VIA)
async def main():
    global ctx
    ctx=ctx3
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); R,eR=await ctx(b)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok','ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        E,eE=await entra(b,R,'c'); D,eD=await entra(b,R,'d')
        atteso('carte' in await E.evaluate("FM.moduliAttivi(FM.io()).join(',')") and 'carte' not in await D.evaluate("FM.moduliAttivi(FM.io()).join(',')"), 'Carte c\'è solo per l\'ingresso c')
        await E.evaluate("apri('casa')"); await E.wait_for_timeout(700); nav=(await E.inner_text('#nav')).replace('\n',' ')
        atteso('Carte' in nav and 'Carte' not in (await D.inner_text('#nav')), 'c ha il tasto Carte nella barra in basso, d no: '+nav)
        await apri(E); t=await E.inner_text('#main')
        # sfondo leggero della sezione (11/12/2026): una pergamena, ferma sotto la pagina; va via cambiando pagina
        pg=await E.evaluate("(()=>{const c=document.getElementById('fmSf');return c?[c.dataset.t,getComputedStyle(c).position,document.documentElement.classList.contains('sf-pergamena'),!!c.querySelector('svg circle'),/rgba|color\\(/.test(getComputedStyle(document.querySelector('#main .card')).backgroundColor)]:null})()")
        atteso(pg==['pergamena','fixed',True,True,True], 'la pagina delle Carte ha la pergamena sotto e le schede un po\' trasparenti: '+str(pg))
        await E.evaluate("apri('casa')"); await E.wait_for_timeout(500); atteso(not await E.evaluate("!!document.getElementById('fmSf') || document.documentElement.classList.contains('sf-pergamena')"), 'uscendo dalle Carte la pergamena sparisce'); await apri(E)
        atteso('Nuova partita' in t and 'La serata' in t and 'Regole di casa' in t and await E.locator('#fmDis [data-vai]').count()==4, 'pagina: nuova partita, serata, regole, regole di casa, e i quattro tasti in cima')
        for W in (390,320):
            await E.set_viewport_size({'width':W,'height':844 if W>380 else 568}); await E.wait_for_timeout(400); pr=await E.evaluate(CHK); atteso(not pr, f'impaginazione della pagina a {W} punti: {pr}')
        await E.set_viewport_size({'width':390,'height':844})
        # ---- le regole che cambiano: date, novità in cima alla pagina, scelta di casa ----
        atteso('carte' in await E.evaluate("FM.suoni.registro()"), 'aprendo le Carte parte il suono delle carte')
        t=await E.inner_text('#main'); n0=await E.evaluate("FM.moduli.carte.prova.NOVITA().length")
        atteso('testo del 6 novembre 2026' in t and 'controllate il 9 dicembre 2026' in t and ('14 dicembre 2026' in t) and '5 febbraio 2027' in t, 'regole: data del testo ufficiale, data del controllo e prossimi aggiornamenti attesi')
        atteso(n0>=6 and await E.locator('[data-s="novita"] .cr-nv').count()==n0 and 'Regole cambiate' in t, 'in cima alla pagina le regole cambiate, ancora da scegliere: '+str(n0))
        atteso(await E.evaluate("[...document.querySelectorAll('[data-s=\"novita\"] .cr-nv')].every(x=>x.querySelector('.quando').textContent.startsWith('dal ')&&x.querySelector('.sin').textContent.length>40&&x.querySelector('details summary').textContent==='Spiegami'&&x.querySelector('details p').textContent.length>40&&x.querySelectorAll('.sc button').length>=1)"), 'ogni novità ha la data, la sintesi, «Spiegami» che si apre e si chiude, e la scelta')
        atteso(await E.evaluate("[...document.querySelectorAll('#fmDis [data-vai]')].some(g=>/novità/.test(g.getAttribute('aria-label')))"), 'il tasto «regole» in cima dice che ci sono novità')
        await tocca(E,'[data-s="novita"] [data-a="nv"][data-id="danno24"][data-v="n"]'); await tocca(E,'[data-s="novita"] [data-a="nv"][data-id="ibrido26"][data-v="v"]')
        sc=await E.evaluate(M+".scelte()"); t=await E.inner_text('[data-s="casa"]')
        atteso(sc=={'danno24':'n','ibrido26':'v'} and await E.locator('[data-s="novita"] .cr-nv').count()==n0-2 and 'basta uno dei due colori' in t, 'scelta fatta: la novità esce dalla cima, e la scelta «di casa» compare tra le regole di casa: '+str(sc))
        await E.evaluate("document.querySelector('details[data-k=\"nov\"]').open=true"); atteso(await E.locator('details[data-k="nov"] .cr-nv').count()==n0 and 'Nuove regole dal 13 novembre 2026' in await E.inner_text('details[data-k="nov"] summary'), 'sezione apri e chiudi «Nuove regole dal …» con tutte le novità')
        await tocca(E,'details[data-k="nov"] [data-a="nv"][data-id="ibrido26"][data-v="n"]')
        atteso(await E.evaluate("document.querySelector('details[data-k=\"nov\"]').open") and (await E.evaluate(M+".scelte()"))['ibrido26']=='n' and 'basta uno dei due colori' not in await E.inner_text('[data-s="casa"]') and await E.evaluate("document.querySelector('details[data-k=\"nov\"] [data-id=\"ibrido26\"][data-v=\"n\"]').getAttribute('aria-pressed')")=='true', 'la scelta si può cambiare, e la sezione resta aperta')
        for W in (390,320):
            await E.set_viewport_size({'width':W,'height':844 if W>380 else 568}); await E.wait_for_timeout(300); pr=await E.evaluate(CHK); atteso(not pr, f'impaginazione con le novità a {W} punti: {pr}')
        await E.set_viewport_size({'width':390,'height':844}); await E.screenshot(path=os.path.join(TMP,'carte_novita.png'),full_page=True)
        # ---- una data nuova: il controllo periodico aggiorna «carte-regole.json»; il modulo lo legge e la novità torna in cima, da scegliere ----
        f=await E.evaluate("fetch(new URL('../moduli/carte-regole.json',location.href)).then(r=>r.json())")
        atteso(f['testo']=='2026-11-06' and len(f['novita'])==n0 and f['novita'][0]['id']=='trk26', 'accanto al modulo c\'è «carte-regole.json» con le stesse date e novità')
        nuovo=dict(f); nuovo['testo']='2027-01-29'; nuovo['controllo']='2027-02-02'; nuovo['prossime']=[['2027-04-09','nuova espansione']]
        nuovo['novita']=[{'id':'prova27','dal':'2027-02-05','t':'Regola <b>di prova</b>','s':'Una sintesi di prova <img src=x onerror=window._x=1> lunga abbastanza da sembrare vera.','x':'Spiegazione di prova <script>window._x=1</script> lunga abbastanza da sembrare vera, davvero.','n':'Nuova: così','v':'Vecchia: cosà'},{'id':'ROTTA','dal':'ieri','t':'x','s':'y'}]+f['novita']
        atteso(await E.evaluate("(j)=>FM.moduli.carte.prova.applicaRegole(j)", nuovo), 'un file con un controllo più recente viene accolto')
        await E.evaluate("document.querySelector('#fmDis [data-vai=\"az:carte:regole\"]').dispatchEvent(new MouseEvent('click',{bubbles:true}))"); await E.wait_for_timeout(300); await apri(E); t=await E.inner_text('#main')
        atteso('testo del 29 gennaio 2027' in t and 'controllate il 2 febbraio 2027' in t and '9 aprile 2027' in t and await E.locator('[data-s="novita"] .cr-nv').count()==n0-2+1 and 'Regola <b>di prova</b>' in await E.inner_text('[data-s="novita"] .cr-nv .tit'), 'data nuova: cambiano le date e la novità compare in cima, da scegliere: '+str(await E.locator('[data-s="novita"] .cr-nv').count()))
        atteso(not await E.evaluate("window._x") and not await E.evaluate("!!document.querySelector('.cr-nv b, .cr-nv img, .cr-nv script')") and await E.evaluate(M+".NOVITA().length")==n0+1, 'i testi del file restano testo, e una voce scritta male viene scartata')
        vecchio=dict(f); vecchio['controllo']='2026-01-01'; atteso(not await E.evaluate("(j)=>FM.moduli.carte.prova.applicaRegole(j)", vecchio) and not await E.evaluate("FM.moduli.carte.prova.applicaRegole({testo:'x'})"), 'un file più vecchio o scritto male non cambia niente')
        await tocca(E,'[data-s="novita"] [data-a="nv"][data-id="prova27"][data-v="n"]'); atteso(await E.locator('[data-s="novita"] .cr-nv').count()==n0-2, 'scelta anche quella, in cima restano le altre')
        # ---- la casualità dei dadi: tanti tiri, ogni faccia esce quanto deve (chi quadrato), i tiri non dipendono dal precedente, la faccia mostrata è quella uscita ----
        await E.evaluate("window.__pv=FM.moduli.carte.prova; (()=>{const d=FM.datiModulo('carte'); return 0})()")
        await tocca(E,'[data-a="inizia"]'); await E.wait_for_timeout(300)   # serve una partita aperta: i dadi stanno sul tavolo
        st=await E.evaluate("""(()=>{const X=FM.moduli.carte.prova, chi=(v,n,N)=>{const c=new Array(n).fill(0); v.forEach(x=>c[x]++); const a=N/n; return [c.reduce((s,x)=>s+(x-a)*(x-a)/a,0), Math.min(...c), Math.max(...c)]};
          const N=24000, d20=X.numeri('d20',N).map(x=>x-1), d6=X.numeri('d6',N).map(x=>x-1), mo=X.numeri('moneta',N), due=X.numeri('2d6',N);
          let uguali=0; for(let i=1;i<N;i++) if(d20[i]===d20[i-1]) uguali++;
          const dopo=new Array(20).fill(0); let n7=0; for(let i=1;i<N;i++) if(d20[i-1]===6){dopo[d20[i]]++; n7++}   /* che cosa esce dopo un 7: deve essere ancora tutto alla pari */
          const chiDopo=dopo.reduce((s,x)=>s+(x-n7/20)*(x-n7/20)/(n7/20),0), sette=due.filter(x=>x===7).length/N, dodici=due.filter(x=>x===12).length/N;
          let facce=true; for(let i=0;i<200;i++){const f=X.faccia('d20'); if(String(f[1]).replace('.','')!==String(f[0])) facce=false; const g=X.faccia('d6'); if(g[1]!==g[0]) facce=false}
          let c7=true; for(const n of [2,3,4,6,20]){const v=[]; for(let i=0;i<6000;i++){const x=X.caso(n); if(!(Number.isInteger(x)&&x>=0&&x<n)) c7=false; v.push(x)} if(new Set(v).size!==n) c7=false}
          return {d20:chi(d20,20,N), d6:chi(d6,6,N), mo:mo.reduce((s,x)=>s+x,0)/N, uguali:uguali/(N-1), chiDopo, sette, dodici, facce, c7, cripto:!!(window.crypto&&crypto.getRandomValues)}})()""")
        print('casualità dei dadi (24.000 tiri per tipo):', st)
        atteso(st['cripto'] and st['c7'], 'i numeri vengono dal generatore sicuro del telefono, sempre dentro i limiti e con tutti i valori possibili')
        atteso(st['d20'][0]<60 and st['d20'][1]>1000 and st['d20'][2]<1400, f"dado da venti: su 24.000 tiri ogni faccia esce circa 1.200 volte (da {st['d20'][1]} a {st['d20'][2]}, chi quadrato {st['d20'][0]:.1f})")
        atteso(st['d6'][0]<35 and st['d6'][1]>3700 and st['d6'][2]<4300, f"dado da sei: ogni faccia circa 4.000 volte (da {st['d6'][1]} a {st['d6'][2]}, chi quadrato {st['d6'][0]:.1f})")
        atteso(abs(st['mo']-.5)<.02 and abs(st['uguali']-.05)<.012 and st['chiDopo']<60, f"moneta alla pari ({st['mo']:.3f}); un tiro non dipende dal precedente (uguali di fila {st['uguali']:.3f}, atteso 0,050; dopo un 7 chi quadrato {st['chiDopo']:.1f})")
        atteso(abs(st['sette']-1/6)<.012 and abs(st['dodici']-1/36)<.006 and st['facce'], f"due dadi: il 7 esce un sesto delle volte ({st['sette']:.3f}), il 12 una su 36 ({st['dodici']:.3f}); la faccia mostrata è sempre il numero uscito")
        await tocca(E,'.cg-f [data-cg="chiudifoglio"]'); await tocca(E,'[data-cg="menu"]'); await tocca(E,'[data-cg="butta"]'); await E.wait_for_timeout(500); await apri(E)
        # ---- cercare nel regolamento ----
        await E.evaluate("window._cr=document.querySelector('[data-cerca=\"pagina\"]')"); await E.fill('[data-cerca="pagina"]','volare'); await E.wait_for_timeout(300)
        r=await E.evaluate("[...document.querySelectorAll('[data-s=\"regole\"] .cr-tr')].map(x=>x.innerText.replace(/\\n/g,' | '))")
        atteso(len(r)>=1 and any('Volare' in x for x in r) and await E.locator('[data-s="regole"] .cr-tr mark').count()>=1 and await E.evaluate("document.querySelector('[data-cerca=\"pagina\"]')===window._cr"), 'cercando «volare» nel regolamento esce la voce, con la parola in evidenza (e il campo resta lo stesso mentre si scrive): '+str(r[:2]))
        await E.fill('[data-cerca="pagina"]','comandante tassa'); await E.wait_for_timeout(300); r=await E.inner_text('[data-s="regole"] .cr-trovati'); atteso('2' in r and 'omandante' in r, 'con due parole trova la voce che le ha tutte e due (la tassa del comandante)')
        await E.fill('[data-cerca="pagina"]','<b>zzz'); await E.wait_for_timeout(300); atteso('non c\'è' in await E.inner_text('[data-s="regole"] .cr-trovati') and not await E.evaluate("!!document.querySelector('.cr-trovati b b')"), 'se non c\'è lo dice, senza errori')
        await E.fill('[data-cerca="pagina"]',''); await E.wait_for_timeout(200)
        atteso('tengono i punti' in await E.inner_text('[data-s="gioca"]') and 'mazzi sono quelli veri' in await E.inner_text('[data-s="gioca"]'), 'in cima si dice a che cosa serve: punti, dadi e regolamento; carte e mazzi sono quelli veri')
        # ---- le buone abitudini del tavolo (ricerca del 9/12/2026) ----
        us=await E.evaluate(M+".USI.map(x=>[x.id,x.q,x.tipo,x.t.length,x.s.length,x.x.length])")
        atteso(len(us)==16 and len({x[0] for x in us})==16 and all(x[1] in('prima','durante','sempre','multi') and x[2] in('regola','uso') and 8<x[3]<70 and 40<x[4]<240 and 150<x[5]<700 for x in us) and sum(1 for x in us if x[2]=='regola')==3, 'sedici abitudini del tavolo, tre delle quali sono regole scritte: '+str(len(us)))
        atteso(await E.locator('[data-k="prima"] p b').count()==5 and await E.locator('details[data-k="usi"] .cr-nv').count()==16 and await E.locator('details[data-k="usi"] .cr-uq').count()==4, 'cinque stanno anche in cima, «Prima di cominciare»; tutte nel regolamento, divise in quattro momenti')
        await E.fill('[data-cerca="pagina"]','tagliare'); await E.wait_for_timeout(300); r=await E.inner_text('[data-s="regole"] .cr-trovati'); atteso('al tavolo' in r.lower() and 'escol' in r, 'la ricerca trova anche le abitudini del tavolo (mescolare e far tagliare): '+r[:200]); await E.fill('[data-cerca="pagina"]',''); await E.wait_for_timeout(200)
        atteso(await E.evaluate("(()=>{const t=document.querySelector('[data-s=\"regole\"]').innerHTML;return t.includes('alla battaglia che sta attaccando')&&t.includes('Gigante a Due Teste')})()"), 'le due precisazioni della verifica: travolgere vale anche sulle battaglie, a coppie la squadra che comincia non pesca')
        cr=await E.evaluate("Object.entries("+M+".CREA).map(([k,v])=>[k,v.n,v.d.length,/<script|href|url\\(|style=|#[0-9a-f]{3}/i.test(v.d)])")
        atteso([x[0] for x in cr]==['sole','onda','ombra','fiamma','foglia'] and all(500<x[2]<6000 and not x[3] for x in cr) and await E.locator('.cr-emb svg path').count()>=10, 'cinque creature disegnate da noi (grifone, serpente marino, pipistrello, drago, cervo), solo tracciati: '+str([x[1] for x in cr]))
        # ---- Commander a quattro ----
        await tocca(E,'[data-modo="commander"]'); await tocca(E,'[data-n="4"]'); atteso(await E.locator('[data-gn]').count()==4, 'a quattro: quattro nomi da scrivere')
        await E.fill('[data-gn="1"]','<b>Zed</b>'); await tocca(E,'[data-ge="1:onda"]'); atteso(await E.input_value('[data-gn="1"]')=='<b>Zed</b>', 'scegliere il colore non cancella il nome scritto')
        await E.fill('[data-gm="0"]','Draghi rossi'); await E.fill('[data-gm="1"]','<i>Foresta</i>')
        await tocca(E,'[data-a="inizia"]'); await E.wait_for_timeout(500)
        mz=await E.evaluate("[...document.querySelectorAll('.cg-mz')].map(x=>x.textContent)"); atteso(sorted(mz)==sorted(['Draghi rossi','<i>Foresta</i>']) and (await E.evaluate(M+".partita().g.map(g=>g.m)"))[:2]==['Draghi rossi','<i>Foresta</i>'], 'il nome del mazzo si scrive prima di cominciare e compare nel riquadro del giocatore (come testo): '+str(mz))
        pe=await E.evaluate("[...document.querySelectorAll('.cg-p')].map(p=>[p.dataset.el,!!p.querySelector('.cg-med .cg-cr path'),!!p.querySelector(':scope>.cg-em path'),getComputedStyle(p).backgroundImage.split('gradient(').length-1])")
        atteso(len(pe)==4 and all(x[0] in('sole','onda','ombra','fiamma','foglia') and x[1] and x[2] and x[3]>=5 for x in pe) and 'onda' in [x[0] for x in pe], 'ogni scheda ha lo sfondo del suo elemento e la sua creatura, nel medaglione e in filigrana: '+str(pe))
        # all'inizio della partita: le regole cambiate ancora da scegliere, sul tavolo
        atteso('mescola' in await E.evaluate("FM.suoni.registro()") and await E.locator('.cg-f .cg-nov .cr-nv').count()==n0-2 and 'Regole cambiate' in await E.inner_text('.cg-f'), 'cominciando una partita si mescola (suono) e compaiono le regole cambiate da scegliere')
        m=await E.evaluate("(()=>{const r=document.querySelector('.cg-f .in').getBoundingClientRect();return [r.left,r.right,r.top,r.bottom,innerWidth,innerHeight].map(Math.round)})()"); atteso(m[0]>=0 and m[1]<=m[4] and m[2]>=0 and m[3]<=m[5], 'il foglio delle novità sta nello schermo: '+str(m))
        await E.screenshot(path=os.path.join(TMP,'carte_novita_tavolo.png'))
        await tocca(E,'.cg-nov [data-cg="nv"][data-id="trk26"]'); atteso(await E.locator('.cg-f .cg-nov .cr-nv').count()==n0-3 and (await E.evaluate(M+".scelte()")).get('trk26')=='n', '«ho letto» toglie la novità che non ha scelta')
        await tocca(E,'.cg-f [data-cg="chiudifoglio"]'); atteso(await E.locator('.cg-f').count()==0 and len(await E.evaluate(M+".daScegliere().map(x=>x.id)"))==n0-3, '«decidiamo dopo» fa giocare lo stesso; le novità restano da scegliere')
        await E.evaluate(M+".daScegliere().map(x=>x.id)")
        g=await E.evaluate("(()=>{const t=document.querySelector('.cg'),r=t.getBoundingClientRect();return {w:r.width,h:r.height,ih:innerHeight,p:[...t.querySelectorAll('.cg-p')].map(p=>({i:p.dataset.p,su:p.classList.contains('su'),w:Math.round(p.getBoundingClientRect().width),h:Math.round(p.getBoundingClientRect().height),v:p.querySelector('.cg-v').textContent})),b:!!document.querySelector('.cg b:not(.al)') }})()")
        print('tavolo a 4:', g['p'])
        atteso(g['h']>=g['ih']-1 and len(g['p'])==4 and [x['su'] for x in g['p']]==[True,True,False,False] and all(x['v']=='40' for x in g['p']) and all(x['w']>150 and x['h']>300 for x in g['p']), 'tavolo a tutto schermo: quattro riquadri da 40, i due sopra girati')
        atteso(not await E.evaluate("!!document.querySelector('.cg .cg-n b')") and '<b>Zed</b>' in await E.evaluate("document.querySelector('.cg [data-p=\"1\"] .cg-n').textContent"), 'un nome scritto con i simboli resta testo')
        atteso(await E.evaluate("[...document.querySelectorAll('.cg-meno,.cg-piu,.cg-c,.cg-b button')].every(b=>{const r=b.getBoundingClientRect();return r.width>=36&&r.height>=36})"), 'sul tavolo ogni tasto è grande abbastanza')
        # tutto lo schermo (10/12/2026): le schede arrivano ai bordi anche su iPhone con l'ora in alto e la barretta in basso (qui gli spazi sono forzati:
        # 62 e 34 punti, come su iPhone 16 Pro); nome, medaglione e segnalini restano nella parte libera; il medaglione prende quasi tutta la larghezza
        await E.evaluate("(()=>{const t=document.querySelector('.cg');t.style.setProperty('--st','62px');t.style.setProperty('--sb','34px')})()"); await E.wait_for_timeout(300)
        MIS="""(()=>{const R=e=>e.getBoundingClientRect();return [...document.querySelectorAll('.cg-p')].map(p=>{const r=R(p),m=R(p.querySelector('.cg-med')),v=R(p.querySelector('.cg-v')),
          parti=[...p.querySelectorAll('.cg-n,.cg-mz,.cg-med,.cg-c,.cg-pm')].map(R).filter(x=>x.width>0),su=p.classList.contains('su');
          return {su,top:Math.round(r.top),bot:Math.round(innerHeight-r.bottom),w:Math.round(r.width),med:Math.round(m.width),tondo:Math.abs(m.width-m.height)<1,
            dentro:Math.round(su?Math.min(...parti.map(x=>x.top)):innerHeight-Math.max(...parti.map(x=>x.bottom))),interno:Math.round(su?r.bottom-Math.max(...parti.map(x=>x.bottom)):Math.min(...parti.map(x=>x.top))-r.top),
            lati:parti.every(x=>x.left>=r.left-1&&x.right<=r.right+1),num:v.width<=m.width*.84&&v.height<=m.height*.84,dischi:[...p.querySelectorAll('.cg-pm')].filter(x=>getComputedStyle(x).display!=='none').length,
            ang:[getComputedStyle(p).borderBottomLeftRadius,getComputedStyle(p).borderBottomRightRadius].join(' ')}})})()"""
        ms=await E.evaluate(MIS); print('schede a tutto schermo:', [(x['top'],x['bot'],x['med'],x['dentro'],x['interno']) for x in ms])
        atteso(all((x['top']<=3) if x['su'] else (x['bot']<=3) for x in ms), 'le schede arrivano al bordo dello schermo, sopra e sotto')
        atteso(all(x['dentro']>=54 and x['interno']>=0 and x['lati'] for x in ms), 'nome, medaglione e segnalini restano nella parte libera (fuori dall\'ora e dalla barretta) e dentro la scheda')
        atteso(all(x['tondo'] and x['med']>=x['w']*.84 and x['num'] and x['dischi']==2 for x in ms), 'a quattro il medaglione prende quasi tutta la larghezza, il numero ci sta dentro, − e + sono ai suoi piedi: '+str([(x['w'],x['med']) for x in ms]))
        atteso(sorted(x['ang'] for x in ms)==['14px 54px','14px 54px','54px 14px','54px 14px'], 'gli angoli verso il bordo seguono la curva dello schermo: '+str([x['ang'] for x in ms]))
        await E.evaluate("document.querySelectorAll('.cg-v').forEach(v=>{v.textContent='128';v.classList.add('tre')})"); await E.wait_for_timeout(200); ms=await E.evaluate(MIS); atteso(all(x['num'] for x in ms), 'anche un numero a tre cifre sta nel medaglione')
        await E.evaluate("document.querySelectorAll('.cg-v').forEach(v=>{v.textContent='40';v.classList.remove('tre')})")
        atteso(await E.evaluate("document.documentElement.classList.contains('cg-su') && getComputedStyle(document.documentElement).backgroundColor==='rgb(6, 7, 10)' && document.querySelector('meta[name=theme-color]').content==='#06070a'"), 'col tavolo aperto la pagina sotto è scura (la fascia dell\'ora prende il colore del tavolo)')
        for W,H in [(375,667),(320,568),(844,390)]:
            await E.set_viewport_size({'width':W,'height':H}); await E.wait_for_timeout(350); ms=await E.evaluate(MIS)
            atteso(all(x['tondo'] and x['num'] and x['lati'] and x['interno']>=0 and x['dentro']>=0 for x in ms), f'tavolo a {W}×{H}: tutto dentro le schede: '+str([(x['med'],x['dentro'],x['interno']) for x in ms]))
        await E.set_viewport_size({'width':390,'height':844}); await E.wait_for_timeout(300); await E.screenshot(path=os.path.join(TMP,'carte_tavolo_pieno.png'))
        # la grafica delle schede: effetti dell'elemento che restano fermi al loro posto quando si tocca (la scheda non si ricostruisce), anello della vita
        fx0=await E.evaluate("(()=>{const p=document.querySelector('.cg [data-p=\"0\"]');p._segno=1;return [p.querySelectorAll('.cg-fx .pt').length,!!p.querySelector('.cg-an .a'),!!p.querySelector('.cg-n svg')]})()")
        atteso(fx0==[8,True,True], 'ogni scheda ha gli effetti del suo elemento, l\'anello della vita e il suo simbolo accanto al nome: '+str(fx0))
        # le creature si muovono, ognuna col suo passo; a un colpo sussultano, a una cura si gonfiano, poi tornano al loro passo
        PASSO={'sole':'cgVolo','onda':'cgOnda','ombra':'cgBatte','fiamma':'cgFiato','foglia':'cgVento'}
        mv=await E.evaluate("[...document.querySelectorAll('.cg-p')].map(p=>[p.dataset.el,getComputedStyle(p.querySelector(':scope>.cg-em')).animationName,getComputedStyle(p.querySelector('.cg-cr')).animationName,getComputedStyle(p.querySelector('.cg-cr')).animationIterationCount])")
        atteso(len(mv)==4 and all(x[1]==PASSO[x[0]] and x[2]==PASSO[x[0]] and x[3]=='infinite' for x in mv) and len({x[1] for x in mv})==4, 'le creature si muovono in sottofondo, ognuna col suo passo: '+str(mv))
        await tocca(E,'.cg-piu[data-i="0"]',3); await tocca(E,'.cg-meno[data-i="1"]',5)
        rz=await E.evaluate("[0,1].map(i=>{const p=document.querySelector('.cg [data-p=\"'+i+'\"]');return [p.classList.contains('cr-piu'),p.classList.contains('cr-meno'),getComputedStyle(p.querySelector('.cg-cr')).animationName,getComputedStyle(p.querySelector(':scope>.cg-em')).animationName]})")
        atteso(rz==[[True,False,'cgGonfia','cgGonfia'],[False,True,'cgSussulto','cgSussulto']], 'a una cura la creatura si gonfia, a un colpo sussulta: '+str(rz))
        await E.wait_for_timeout(800); rz=await E.evaluate("[0,1].map(i=>{const p=document.querySelector('.cg [data-p=\"'+i+'\"]');return [p.classList.contains('cr-piu')||p.classList.contains('cr-meno'),getComputedStyle(p.querySelector('.cg-cr')).animationName]})")
        atteso(all(not x[0] and x[1] in PASSO.values() for x in rz), 'poi ognuna torna al suo passo: '+str(rz))
        await E.emulate_media(reduced_motion='reduce'); atteso(await E.evaluate("[...document.querySelectorAll('.cg-em,.cg-cr')].every(x=>getComputedStyle(x).animationName==='none')"), 'con «Riduci movimento» le creature stanno ferme'); await E.emulate_media(reduced_motion='no-preference')
        atteso(await E.evaluate("document.querySelector('.cg [data-p=\"0\"]')._segno===1") and float(await E.evaluate("document.querySelector('.cg [data-p=\"1\"] .cg-an .a').getAttribute('stroke-dashoffset')"))>0, 'a ogni tocco la scheda resta la stessa (gli effetti non ripartono) e l\'anello segue la vita')
        v=await E.evaluate(M+".partita().g.map(x=>x.v).join()"); atteso(v=='43,35,40,40' and '+3' in await E.inner_text('.cg [data-p="0"] .cg-d') and '-5' in await E.inner_text('.cg [data-p="1"] .cg-d'), 'tocchi a destra e a sinistra: +3 e −5, con il cambio in vista: '+v)
        await tocca(E,'[data-cg="annulla"]'); atteso(await E.evaluate(M+".partita().g[1].v")==36, '«annulla» toglie l\'ultimo tocco')
        # danno da comandante: toglie vita, e a 21 dallo stesso comandante si è sconfitti
        await tocca(E,'.cg-c[data-i="2"]'); atteso(await E.locator('.cg [data-p="2"] .cg-pop .r').count()==5, 'segnalini: vita ±5, veleno e un contatore per ogni comandante avversario')
        await tocca(E,'.cg-pop [data-cg="cd"][data-i="2"][data-j="0"][data-d="1"]',21)
        p=await E.evaluate(M+".partita().g[2]"); atteso(p['cd'][0]==21 and p['v']==19 and p['ko']=='comandante' and 'SCONFITTO' in (await E.inner_text('.cg [data-p="2"]')).upper(), '21 danni dallo stesso comandante: sconfitto (e la vita è scesa a 19): '+str(p))
        await tocca(E,'.cg [data-p="2"] .cg-ko [data-cg="annulla"]'); atteso(await E.evaluate(M+".partita().g[2].ko")=='' , '«non era così» rimette in gioco')
        await tocca(E,'.cg-pop [data-cg="cd"][data-i="2"][data-j="0"][data-d="1"]'); await tocca(E,'[data-cg="chiudipop"]')
        # veleno
        await tocca(E,'.cg-c[data-i="3"]'); await tocca(E,'.cg-pop [data-cg="ve"][data-i="3"][data-d="1"]',10); atteso(await E.evaluate(M+".partita().g[3].ko")=='veleno', 'dieci segnalini veleno: sconfitto'); await tocca(E,'[data-cg="chiudipop"]')
        # turno: salta gli sconfitti; dado
        di=await E.evaluate(M+".partita().di"); await tocca(E,'[data-cg="turno"]'); d2=await E.evaluate(M+".partita().di"); atteso(d2 in (0,1) and d2!=di or di in (2,3), f'il turno passa a un giocatore ancora in gioco ({di}→{d2})')
        # i dadi di vetro: il lancio copre tutto lo schermo, il dado parte piccolo e si apre grande sul risultato
        await tocca(E,'[data-cg="dado"]'); atteso(await E.locator('.cg-f [data-cg="tira"]').count()==5, 'dadi: da venti, da sei, due dadi, moneta, chi comincia')
        await E.evaluate("document.querySelector('[data-cg=\"tira\"][data-k=\"d20\"]').click()"); await E.wait_for_timeout(380)
        q=await E.evaluate("(()=>{const d=document.querySelector('.cg-dadi'),c=d.querySelector('canvas'),r=c.getBoundingClientRect(),x=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=3;i<x.length;i+=40)if(x[i]>20)n++;return {w:r.width,h:r.height,iw:innerWidth,ih:innerHeight,n,fatto:d.classList.contains('fatto'),t:d.querySelector('.cg-tiro').textContent,r:"+M+".dadi().r,foglio:!!document.querySelector('.cg-f')}})()")
        atteso(q['w']>=q['iw']-1 and q['h']>=q['ih']-1 and q['n']>50 and not q['fatto'] and q['t']=='' and not q['foglio'], 'il lancio copre tutto lo schermo, il dado è disegnato e sta girando, il risultato ancora non si legge: '+str(q))
        await E.wait_for_selector('.cg-dadi.fatto',timeout=8000); await E.wait_for_timeout(400); d=await E.evaluate(M+".dadi()"); n=await E.inner_text('.cg-tiro')
        atteso(n.strip().isdigit() and 1<=int(n)<=20 and d['v']==int(n) and 'venti' in await E.inner_text('.cg-dn'), 'il dado da venti dà un numero da 1 a 20: '+n)
        atteso(q['r']<390*.2 and d['r']>390*.27, f"il dado parte piccolo (raggio {q['r']}) e si apre grande sul risultato (raggio {d['r']})")
        f1=d['fot']; await E.wait_for_timeout(400); atteso((await E.evaluate(M+".dadi()"))['fot']>f1, 'fermo sul risultato il dado dondola ancora (i riflessi continuano)')
        rg=await E.evaluate("FM.suoni.registro()"); nu=rg.count('dado-urto')
        atteso('dado-lancio' in rg and d['previsti']>=4 and d['urti']==d['previsti'] and nu==d['urti'] and rg[-1]=='dado-fermo', f"i suoni del lancio: il lancio, un colpo per ogni rimbalzo sul tavolo ({nu} su {d['previsti']}) e il dado che si ferma")
        atteso(await E.evaluate("[...document.querySelectorAll('.cg-dr button')].every(b=>{const r=b.getBoundingClientRect();return r.height>=44&&r.right<=innerWidth&&r.bottom<=innerHeight})"), 'sotto il risultato: rilancia, altro tiro, fatto, tutti dentro lo schermo')
        await E.screenshot(path=os.path.join(TMP,'carte_dado.png'))
        # due dadi: un tocco durante il lancio porta subito al risultato; la somma è quella dei due
        await tocca(E,'.cg-dadi [data-cg="dado"]'); atteso(await E.locator('.cg-dadi').count()==0 and await E.locator('.cg-f [data-cg="tira"]').count()==5, '«altro tiro» riporta alla scelta')
        await E.evaluate("document.querySelector('[data-cg=\"tira\"][data-k=\"2d6\"]').click()"); await E.wait_for_timeout(200); await E.evaluate("document.querySelector('.cg-dadi canvas').click()"); await E.wait_for_selector('.cg-dadi.fatto',timeout=1500)
        n=(await E.inner_text('.cg-tiro')).strip(); t=await E.inner_text('.cg-dn'); ab=[int(x) for x in t.split('·')[1].split('+')]
        atteso(len(ab)==2 and all(1<=x<=6 for x in ab) and sum(ab)==int(n), 'due dadi: un tocco salta al risultato, e il numero grande è la somma: '+t+' = '+n)
        await tocca(E,'.cg-dadi [data-cg="tira"]'); await E.evaluate("document.querySelector('.cg-dadi canvas').click()"); await E.wait_for_selector('.cg-dadi.fatto',timeout=1500); atteso('due dadi' in await E.inner_text('.cg-dn'), '«rilancia» tira di nuovo gli stessi dadi')
        await tocca(E,'.cg-dadi [data-cg="dado"]'); await E.evaluate("document.querySelector('[data-cg=\"tira\"][data-k=\"moneta\"]').click()"); await E.wait_for_timeout(150); await E.evaluate("document.querySelector('.cg-dadi canvas').click()"); await E.wait_for_selector('.cg-dadi.fatto',timeout=1500)
        atteso((await E.inner_text('.cg-tiro')).strip() in ('Testa','Croce'), 'la moneta dà testa o croce')
        # con «Riduci movimento» niente volo: subito il risultato, fermo
        await E.emulate_media(reduced_motion='reduce'); await tocca(E,'.cg-dadi [data-cg="dado"]'); await E.evaluate("document.querySelector('[data-cg=\"tira\"][data-k=\"d6\"]').click()"); await E.wait_for_timeout(350)
        d=await E.evaluate(M+".dadi()"); f1=d['fot']; await E.wait_for_timeout(300); atteso(d['fatto'] and 1<=d['v']<=6 and (await E.evaluate(M+".dadi()"))['fot']==f1, 'con «riduci movimento» il dado non vola e non dondola: '+str(d))
        await E.emulate_media(reduced_motion='no-preference'); await tocca(E,'[data-cg="chiudidadi"]'); atteso(await E.locator('.cg-dadi').count()==0 and await E.locator('.cg-f').count()==0, '«fatto» chiude i dadi e si torna al tavolo')
        await E.screenshot(path=os.path.join(TMP,'carte_4.png'))
        # si esce e si rientra: la partita resta (anche ricaricando)
        await tocca(E,'[data-cg="menu"]'); await tocca(E,'[data-cg="esci"]'); await E.wait_for_timeout(400)
        atteso(await E.locator('.cg').count()==0 and 'Partita in corso' in await E.inner_text('#main'), 'tornando all\'app la partita resta in corso')
        await E.reload(); await E.wait_for_timeout(2500); await apri(E); atteso('Partita in corso' in await E.inner_text('#main'), 'anche ricaricando la partita è ancora lì')
        tt=await E.evaluate("[...document.querySelectorAll('#fmDis [data-vai]')].map(g=>g.getAttribute('aria-label'))"); atteso('riprendi' in tt[0], 'il primo tasto in cima dice «riprendi»: '+str(tt))
        await tocca(E,'[data-a="riprendi"]'); await E.wait_for_timeout(300)
        # vittoria: resta un solo giocatore
        await tocca(E,'.cg-c[data-i="1"]'); await tocca(E,'.cg-pop [data-cg="v"][data-i="1"][data-d="-5"]',8); await E.wait_for_timeout(200)
        atteso('Vince' in await E.inner_text('.cg-f') and await E.locator('.cg-f [data-cg="vince"][data-i="0"]').count()==1, 'resta un solo giocatore: «Vince …»')
        await E.screenshot(path=os.path.join(TMP,'carte_vince.png'))
        # la statistica di fine partita: grafico e premi sul foglio della vittoria, tutti i numeri a parte
        S=await E.evaluate(M+".statistica()"); print('statistica:', [(x['n'],x['fin'],x['dan'],x['cur'],x['colpo'],x['ko'],x['koT']) for x in S['g']], S['ord'], S['premi'])
        atteso(S['ord'][0]==0 and S['g'][0]['cur']==3 and S['g'][0]['dan']==0 and S['g'][0]['cmdOut']==21 and S['g'][2]['cdMax']==21 and S['g'][2]['ko']=='comandante' and S['g'][3]['ve']==10 and S['g'][3]['ko']=='veleno', 'statistica: cure, danni, comandante e veleno contati giusti')
        atteso(S['g'][1]['dan']==44 and S['g'][1]['colpo']==40 and S['g'][1]['ko']=='vita' and S['g'][1]['fin']==-4 and S['tocchi']==46, 'statistica: il tocco annullato non conta (44 danni, non 45) e i tocchi vicini fanno un colpo solo da 40')
        atteso(await E.locator('.cg-f .cg-gr path').count()==4 and await E.locator('.cg-f .cg-pr li').count()==2 and 'Colpo più grosso' in await E.inner_text('.cg-f'), 'sul foglio della vittoria: il grafico dei punti vita (una linea a testa) e due premi')
        await tocca(E,'.cg-f [data-cg="stat"]'); t=await E.inner_text('.cg-f')
        atteso(await E.locator('.cg-tb tr').count()==5 and 'Com\'è andata' in t and '🏆' in await E.inner_text('.cg-tb tr:nth-child(2)') and '<b>Zed</b>' in t and not await E.evaluate("!!document.querySelector('.cg-tb td b b, .cg-lg b')"), '«tutti i numeri»: una riga a testa in ordine di arrivo, il vincitore in cima, i nomi restano testo')
        m=await E.evaluate("(()=>{const r=document.querySelector('.cg-f .in').getBoundingClientRect(),t=document.querySelector('.cg-tb').getBoundingClientRect();return [r.left,r.right,r.top,r.bottom,t.left,t.right,innerWidth,innerHeight].map(Math.round)})()")
        atteso(m[0]>=0 and m[1]<=m[6] and m[2]>=0 and m[3]<=m[7] and m[5]<=m[1]+1, 'la statistica sta nello schermo, la tabella non esce dal foglio: '+str(m))
        await E.screenshot(path=os.path.join(TMP,'carte_stat.png')); await tocca(E,'.cg-f .pr'); atteso('Vince' in await E.inner_text('.cg-f'), '«indietro» riporta alla vittoria')
        await tocca(E,'[data-cg="vince"]'); await E.wait_for_timeout(600)
        st=await E.evaluate("FM.datiModulo('carte').storico[0]"); atteso(len(st.get('s',[]))==4 and st['s'][1][1]==44 and st['s'][0][0]==43 and 'Statistiche (1 partita)' in await E.inner_text('#main'), 'nello storico restano i numeri di ognuno, e la pagina mostra le statistiche: '+str(st.get('s')))
        t=await E.inner_text('#main'); s=await E.evaluate("JSON.stringify("+M+".serata())"); print('serata:', s)
        atteso(await E.locator('.cg').count()==0 and 'Partita in corso' not in t and '"' in s and ',1]' in s and 'Le ultime partite (1)' in t, 'la vittoria finisce nella serata e nello storico')
        # ---- a due (classica) e a tre (di casa, con i numeri scelti) ----
        await tocca(E,'[data-modo="classica"]'); await tocca(E,'[data-n="2"]'); await tocca(E,'[data-a="inizia"]'); await E.wait_for_timeout(400)
        atteso(await E.locator('.cg-f .cg-nov .cr-nv').count()==n0-3, 'alla partita dopo le novità non scelte tornano sul tavolo')
        for _ in range(n0): 
            if not await E.locator('.cg-nov [data-cg="nv"][data-v="n"]').count(): break
            await tocca(E,'.cg-nov [data-cg="nv"][data-v="n"]')
        atteso(await E.locator('.cg-f').count()==0 and await E.evaluate(M+".daScegliere().length")==0, 'scelte tutte, il foglio si chiude da solo e non torna più')
        g=await E.evaluate("[...document.querySelectorAll('.cg-p')].map(p=>[p.classList.contains('su'),p.querySelector('.cg-v').textContent,Math.round(p.getBoundingClientRect().width)])"); atteso(g==[[True,'20',382],[False,'20',382]] or (len(g)==2 and g[0][0] and not g[1][0] and g[0][1]=='20' and g[0][2]>370), 'a due: due riquadri larghi da 20, quello sopra girato: '+str(g))
        atteso(await E.locator('.cg-c span').count()==2, 'in Classica niente danno da comandante'); await E.screenshot(path=os.path.join(TMP,'carte_2.png'))
        # partita patta: l'ultimo tocco fa cadere tutti quelli rimasti (qui: si porta a 1 e 1, poi un −5 a testa con «continua» in mezzo non serve: basta azzerare l'ultimo)
        await E.evaluate(M+".partita().g.forEach(g=>{g.v=1})"); await tocca(E,'.cg-meno[data-i="0"]'); await E.wait_for_timeout(150)
        atteso(await E.evaluate("(()=>{const p=document.querySelector('.cg-p.ko');return !!p&&getComputedStyle(p.querySelector('.cg-cr')).animationName==='none'&&getComputedStyle(p.querySelector('.cg-cr')).rotate!=='none'})()"), 'la creatura di chi è fuori gioco si accascia e resta ferma')
        atteso('Vince' in await E.inner_text('.cg-f'), 'a due, chi resta vince'); await tocca(E,'.cg-f [data-cg="continua"]'); await tocca(E,'.cg-meno[data-i="1"]'); await E.wait_for_timeout(150)
        atteso('patta' in (await E.inner_text('.cg-f')).lower(), 'se cadono tutti, la partita è patta'); await tocca(E,'.cg-f [data-cg="annulla"]'); await E.wait_for_timeout(150)
        await tocca(E,'[data-cg="menu"]'); await tocca(E,'[data-cg="butta"]'); await E.wait_for_timeout(400)
        await tocca(E,'[data-modo="pers"]'); await E.fill('[data-pe="vita"]','30'); await E.fill('[data-pe="veleno"]','5'); await E.fill('[data-pe="cmd"]','0'); await tocca(E,'[data-n="3"]'); await tocca(E,'[data-a="inizia"]'); await E.wait_for_timeout(400)
        g=await E.evaluate("[...document.querySelectorAll('.cg-p')].map(p=>[p.classList.contains('su'),p.classList.contains('largo'),p.querySelector('.cg-v').textContent])"); atteso(g==[[True,False,'30'],[True,False,'30'],[False,True,'30']], 'a tre con le regole di casa: 30 punti vita, due sopra e uno largo sotto: '+str(g))
        await tocca(E,'.cg-c[data-i="1"]'); await tocca(E,'.cg-pop [data-cg="ve"][data-i="1"][data-d="1"]',5); atteso(await E.evaluate(M+".partita().g[1].ko")=='veleno', 'di casa: sconfitti con il veleno scelto (5)')
        await E.screenshot(path=os.path.join(TMP,'carte_3.png')); await tocca(E,'[data-cg="chiudipop"]'); await tocca(E,'[data-cg="menu"]'); await tocca(E,'[data-cg="butta"]'); await E.wait_for_timeout(400)
        # ---- regole di casa: aggiungi, cambia, togli; restano testo; passano dalla sincronizzazione ----
        await E.fill('#crNuova','Primo mulligan <i>gratis</i>'); await tocca(E,'[data-a="aggiungi"]'); await E.fill('#crNuova','Chi perde comincia'); await tocca(E,'[data-a="aggiungi"]'); await E.wait_for_timeout(300)
        atteso(await E.evaluate("JSON.stringify(FM.datiModulo('carte').regole)")=='["Primo mulligan <i>gratis</i>","Chi perde comincia"]' and not await E.evaluate("!!document.querySelector('#main .cr i')"), 'regole di casa aggiunte, e restano testo')
        await tocca(E,'[data-a="cambia"][data-i="1"]'); await E.fill('#crCambia','Chi perde sceglie'); await tocca(E,'[data-a="salvaregola"]'); await tocca(E,'[data-a="togli"][data-i="0"]'); await E.wait_for_timeout(300)
        atteso(await E.evaluate("JSON.stringify(FM.datiModulo('carte').regole)")=='["Chi perde sceglie"]', 'una regola si cambia e si toglie')
        tt=await E.evaluate("[...document.querySelectorAll('#fmDis [data-vai]')].map(g=>g.getAttribute('aria-label'))"); atteso('1 regola vostra' in tt[3], 'il tasto «di casa» conta le regole: '+tt[3])
        await E.evaluate("document.querySelector('#fmDis [data-vai=\"az:carte:regole\"]').dispatchEvent(new MouseEvent('click',{bubbles:true}))"); await E.wait_for_timeout(700); atteso(await E.evaluate("document.querySelector('[data-s=regole] details').open"), 'il tasto «regole» apre il turno passo per passo')
        r=await E.evaluate("document.querySelector('[data-s=regole]').textContent"); atteso('acquisizione' in r and 'In tre o quattro giocatori il primo mulligan non conta' in r and 'per ogni volta che' in r and 'Casi che capitano spesso' in r and 'terre base a parte' in r, 'le regole portano le correzioni della verifica (mulligan a più giocatori, tassa che cresce, nomi delle carte)')
        await E.evaluate("FM.sync()"); await E.wait_for_timeout(1200)
        atteso(not any('fm-carte' in k or 'partita' in k.lower() for gg in G.values() for k in gg), 'la partita in corso non va nella sincronizzazione')
        await E.screenshot(path=os.path.join(TMP,'carte_pagina.png'), full_page=True)
        print('errori',eR,eE,eD); await b.close()
asyncio.run(main())
