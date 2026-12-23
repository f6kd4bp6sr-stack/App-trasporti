import os
QUI = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(QUI, 'base.py'), encoding='utf-8').read())
exec(open(os.path.join(QUI, 'leggibile.py'), encoding='utf-8').read())
"""Difetti aperti corretti nell'app di Marco, Muoviti con la Regia (12/12/2026):
1. tema scuro: Automatico (segue l'iPhone), Chiaro, Scuro; in ogni pagina le scritte si leggono (contrasto misurato, chiaro e scuro);
2. Regia › Collegamenti resta aggiornata da sola (a ogni «fm-sync») senza toccare quello che Marco scrive né il link aperto;
3. dopo «Rinnova lo spazio» chi non è rientrato è «da ricollegare: manda il nuovo invito», finché non si ricollega davvero;
4. le sette linguette di Muoviti stanno tutte in vista da 320 a 393 punti, alte e larghe almeno 40, ognuna col suo nome per VoiceOver;
5. la striscia in cima non c'è più dove ripeteva (Oggi, Messaggi, Bacheca) e resta dove porta dati o funzioni."""
SITO = 'http://localhost:8766'
PGT = "(()=>{const p=document.querySelector('.pgt');return {largo:p.scrollWidth,spazio:p.clientWidth,righe:new Set([...p.children].map(b=>Math.round(b.getBoundingClientRect().top))).size,t:[...p.children].map(b=>{const r=b.getBoundingClientRect(),i=b.querySelector('i'),ri=i?i.getBoundingClientRect():null;return [b.innerText.replace(/\\s+/g,' ').trim().split(' ').pop(),Math.round(r.width),Math.round(r.height),b.getAttribute('aria-label')||'',ri?Math.round(ri.width):-1,r.left>=0&&r.right<=innerWidth+.5,b.scrollWidth<=b.clientWidth+1]})}})()"
STATO = "(k)=>{const c=document.querySelector('#fmCorpo [data-qr=\"'+k+'\"]').closest('.card');return c.querySelector('.row .t small').innerText.trim()}"
VIA_POP = "document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"
async def telefono(b, largo=393, alto=700, scuro=False):
    c = await b.new_context(viewport={'width': largo, 'height': alto}, has_touch=True, color_scheme='dark' if scuro else 'light', geolocation={'latitude': 45.0711, 'longitude': 7.6857}, permissions=['geolocation'])
    await c.route('https://api.github.com/**', gh); await c.route(re.compile(r'https://(www\.gtt|gpa\.madbob|api\.open-meteo).*'), gtt3); await c.route(re.compile(r'https://(site\.api\.espn\.com|a\.espncdn\.com)/.*'), lambda r: asyncio.ensure_future(r.abort()))
    p = await c.new_page(); errs = []; p.on('pageerror', lambda e: errs.append(str(e))); p.on('dialog', lambda d: asyncio.ensure_future(d.accept('ghp_nuova') if d.type == 'prompt' else d.accept())); p._c = c
    return p, errs
async def menu(p, k, t='regia'):
    await p.click('#fmMenuBtn'); await p.wait_for_timeout(300); await p.click(f'#fmMenuV [data-t={t}][data-k="{k}"]'); await p.wait_for_timeout(700)
async def si_legge(p, dove, radici, soglia=2.2):
    """Nessuna scritta illeggibile (bianco su bianco, nero su scuro: contrasto sotto 2,2): ritorna quante ne ha misurate.
    La soglia è bassa apposta: i tasti arancioni e dorati con la scritta bianca (2,5–2,6) sono la veste dell'app, non un difetto del tema."""
    n, male = await leggibile(p, radici=radici, fondo=('#mvSf', '#fmSf', '#caCampo'), minimo=soglia, grande=soglia)
    atteso(n > 0 and not male, f'{dove}: le scritte si leggono (misurate {n}): {male[:4]}')
    return n
async def giro_tema(p, nome, calcio=False):  # il Calcio ha il suo campo dietro (misurato in calcio_t e sfondi_t) e chiederebbe le partite in rete
    """Tutte le pagine dell'app di Marco, una per una: contrasto di ogni scritta."""
    tot = 0
    await p.click('#fmTab [data-t=muoviti]'); await p.wait_for_timeout(900)
    for i in range(7):
        await p.evaluate(f"document.querySelector('.pgt [data-p=\"{i}\"]').click()"); await p.wait_for_timeout(900); await p.evaluate("scrollTo(0,0)")
        tot += await si_legge(p, f'{nome} · Muoviti pagina {i + 1}', ('#pager .pg:nth-child(%d)' % (i + 1), 'header.top'))
        if i in (0, 6):
            await p.evaluate("scrollTo(0,700)"); await p.wait_for_timeout(250); tot += await si_legge(p, f'{nome} · Muoviti pagina {i + 1}, più giù', ('#pager .pg:nth-child(%d)' % (i + 1),)); await p.evaluate("scrollTo(0,0)")
    await p.evaluate("popup('A')"); await p.wait_for_timeout(500); tot += await si_legge(p, f'{nome} · popup della partenza', ('#pop .sheet',)); await p.evaluate("document.getElementById('pop').hidden=true")
    await p.evaluate("document.getElementById('esciBtn').click()"); await p.wait_for_timeout(400); tot += await si_legge(p, f'{nome} · conto alla rovescia', ('#go',)); await p.evaluate("document.getElementById('goX').click()")
    await p.evaluate("document.getElementById('mvMenuBtn').click()"); await p.wait_for_timeout(400); tot += await si_legge(p, f'{nome} · menu ☰', ('#fmMenu .pann',)); await p.evaluate("document.querySelector('#fmMenu .velo').click()"); await p.wait_for_timeout(200)
    voci = await p.evaluate("(()=>{document.getElementById('mvMenuBtn').click();const v=[...document.querySelectorAll('#fmMenuV button')].map(b=>[b.dataset.t,b.dataset.k||'',b.dataset.mod||'']);document.querySelector('#fmMenu .velo').click();return v})()")
    for i, (t, k, mod) in enumerate(voci):
        if t == 'muoviti' or (not calcio and 'calcio' in k): continue
        await p.evaluate("document.getElementById(document.getElementById('fmRegia').hidden?'mvMenuBtn':'fmMenuBtn').click()"); await p.wait_for_timeout(250); await p.locator('#fmMenuV button').nth(i).click(); await p.wait_for_timeout(900)
        tot += await si_legge(p, f'{nome} · Family {t}/{k or mod}', ('#fmRegia .fh', '#fmRegia .fb', '#fmTab'))
    return tot
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        # ---- 4. linguette: tutte in vista da 320 a 393 ----
        M, eM = await telefono(b, 320, 568)
        await M.goto(SITO + '/muoviti/'); await M.wait_for_timeout(900); await M.evaluate(VIA_POP); await M.evaluate("document.querySelector('#fmTab [data-t=muoviti]').click()"); await M.wait_for_timeout(1200)
        for w in (320, 360, 375, 390, 393):
            await M.set_viewport_size({'width': w, 'height': 667}); await M.wait_for_timeout(350); v = await M.evaluate(PGT)
            atteso(len(v['t']) == 7 and v['righe'] == 1 and v['largo'] <= v['spazio'] + 1 and all(x[5] for x in v['t']), f'a {w} punti le sette linguette stanno tutte in vista su una riga, senza scorrere di lato: {v}')
            atteso(all(x[1] >= 40 and x[2] >= 40 for x in v['t']) and all(x[6] for x in v['t']), f'a {w} punti ogni linguetta è alta e larga almeno 40 e niente è tagliato: {[x[:3] for x in v["t"]]}')
            atteso(all(x[3] for x in v['t']) and [x[0] for x in v['t']] == ['10', '60+10', '3', 'Cerca', 'Percorso', 'Metro', 'Altro'], f'a {w} punti ogni linguetta ha il suo nome per VoiceOver (aria-label): {[x[3] for x in v["t"]]}')
            nomi = [x[4] for x in v['t'][3:]]
            atteso(all(n <= 1 for n in nomi) if w <= 350 else all(n > 15 for n in nomi), f'a {w} punti: ' + ('Cerca, Percorso, Metro e Altro col solo disegno' if w <= 350 else 'i nomi sotto i disegni si vedono') + f': {nomi}')
        await M.set_viewport_size({'width': 320, 'height': 568}); await M.wait_for_timeout(300)
        for i in (6, 3, 0):
            await M.evaluate(f"document.querySelector('.pgt [data-p=\"{i}\"]').click()"); await M.wait_for_timeout(700)
            atteso(await M.evaluate("(()=>{const b=document.querySelector('.pgt [aria-selected=true]'),r=b.getBoundingClientRect();return b.dataset.p+'|'+(r.left>=0&&r.right<=innerWidth)})()") == f'{i}|true', f'a 320 la linguetta scelta ({i + 1}) è in vista')
        # ---- 1. tema: Automatico segue l'iPhone, la scelta resta, vale anche per Family ----
        atteso(await M.evaluate("[document.documentElement.dataset.tema,document.documentElement.classList.contains('mv-chiaro'),mvTema.scelta()]") == ['chiaro', True, 'auto'], 'tema: si parte da Automatico; con l\'iPhone in chiaro l\'app è chiara')
        await M.emulate_media(color_scheme='dark'); await M.wait_for_timeout(400)
        s = await M.evaluate("[document.documentElement.dataset.tema,document.documentElement.classList.contains('mv-chiaro'),getComputedStyle(document.body).color,getComputedStyle(document.querySelector('.top')).backgroundColor,document.querySelector('meta[name=theme-color]').content]")
        atteso(s[0] == 'scuro' and s[1] is False and s[2] == 'rgb(245, 245, 247)' and s[4] == '#000000', 'tema Automatico: quando l\'iPhone passa a scuro, Muoviti diventa scura da sola: ' + str(s))
        await M.evaluate("document.querySelector('.pgt [data-p=\"6\"]').click()"); await M.wait_for_timeout(700)
        t = await M.evaluate("[...document.querySelectorAll('#mvSfCard [data-mvtema]')].map(b=>[b.innerText.trim(),b.getAttribute('aria-pressed'),Math.round(b.getBoundingClientRect().height)])")
        atteso([x[0] for x in t] == ['Automatico', 'Chiaro', 'Scuro'] and [x[1] for x in t] == ['true', 'false', 'false'] and all(x[2] >= 44 for x in t), '⋯ Altro: la scelta del tema (Automatico / Chiaro / Scuro), con tasti alti almeno 44: ' + str(t))
        await M.evaluate("document.querySelector('#mvSfCard [data-mvtema=chiaro]').click()"); await M.wait_for_timeout(400)
        atteso(await M.evaluate("[document.documentElement.dataset.tema,localStorage.getItem('mv-tema'),document.querySelector('#mvSfCard [data-mvtema=chiaro]').getAttribute('aria-pressed')]") == ['chiaro', 'chiaro', 'true'], 'tema Chiaro: resta chiara anche con l\'iPhone in scuro')
        await M.emulate_media(color_scheme='light'); await M.evaluate("document.querySelector('#mvSfCard [data-mvtema=scuro]').click()"); await M.wait_for_timeout(400); await M.reload(); await M.wait_for_timeout(900); await M.evaluate(VIA_POP)
        s = await M.evaluate("[document.documentElement.dataset.tema,document.documentElement.classList.contains('mv-chiaro'),getComputedStyle(document.getElementById('fmRegia')).backgroundColor,getComputedStyle(document.getElementById('fmTit')).color]")
        atteso(s == ['scuro', False, 'rgb(0, 0, 0)', 'rgb(242, 242, 247)'], 'tema Scuro: la scelta resta alla riapertura e vale anche per le pagine di Family (Oggi): ' + str(s))
        await menu(M, 'imp', 'oggi'); t = await M.evaluate("[...document.querySelectorAll('#fmCorpo [data-mvtema]')].map(b=>b.innerText.trim()+':'+b.getAttribute('aria-pressed'))")
        atteso(t == ['Automatico:false', 'Chiaro:false', 'Scuro:true'], 'Impostazioni di Family: la stessa scelta del tema: ' + str(t))
        await M.evaluate("document.querySelector('#fmCorpo [data-mvtema=auto]').click()"); await M.wait_for_timeout(500)
        atteso(await M.evaluate("[document.documentElement.dataset.tema,localStorage.getItem('mv-tema'),(document.querySelector('#fmCorpo [data-mvtema=auto]')||{getAttribute:()=>''}).getAttribute('aria-pressed')]") == ['chiaro', None, 'true'], 'dalle Impostazioni si torna ad Automatico (qui: chiaro, come l\'iPhone)')
        # ---- 5. la striscia in cima: via da Oggi, Messaggi e Bacheca; resta dove porta dati (Calendario, Turni) ----
        DIS = "(()=>{const d=document.getElementById('fmDis');return [d.querySelectorAll('[data-vai]').length,Math.round(d.getBoundingClientRect().height)]})()"
        await M.click('#fmTab [data-t=oggi]'); await M.wait_for_timeout(600); atteso(await M.evaluate(DIS) == [0, 0] and await M.locator('#fmCorpo .oggi-griglia .tile').count() >= 2, 'Oggi di Marco: niente striscia di tasti in cima (ripeteva i riquadri e la barra in basso); i riquadri ci sono')
        await menu(M, 'bacheca'); atteso(await M.evaluate(DIS) == [0, 0] and await M.locator('#fmChips button').count() >= 8, 'Bacheca di Regia: niente disegno con le etichette finte; le pagine restano nelle linguette e nel menu')
        await M.click('#fmTab [data-t=calendario]'); await M.wait_for_timeout(700); atteso((await M.evaluate(DIS))[1] > 60, 'Calendario: la settimana in cima resta')
        # ---- 2. Collegamenti si aggiorna da sola, senza far perdere quello che Marco sta facendo ----
        R, eR = await telefono(b)
        await R.goto(SITO + '/muoviti/'); await R.wait_for_timeout(900); await R.evaluate(VIA_POP)
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        for k, n in (('a', 'Anna'), ('b', 'Bice')): await R.fill(f'[data-nome={k}]', n)
        await R.wait_for_timeout(900); await R.evaluate("FM.sync()"); await R.wait_for_timeout(900)
        la = await R.evaluate('FM.linkInstallazione("a")')
        await R.click('[data-qr=b]'); await R.wait_for_timeout(1000); await R.click('[data-nome=c]'); await R.keyboard.type('Car')   # Marco sta scrivendo un nome, con un link aperto
        await R.evaluate("document.getElementById('fmRegia').scrollTop=260; window.__nodo=document.querySelector('#fmCorpo [data-qr=a]')")
        atteso(await R.evaluate(STATO, 'a') == 'non collegato' and await R.evaluate("FM_SCRIVE()") is True, 'Collegamenti: Anna non è ancora collegata, e Marco sta scrivendo')
        A, eA = await telefono(b); await A.goto(SITO + '/family/a/'); await A.wait_for_timeout(700); await A.evaluate("c=>FM.collega(c,'a')", la); await A.wait_for_timeout(1300)
        await R.evaluate("FM.sync()"); await R.wait_for_timeout(1000)
        v = await R.evaluate("[window.__nodo===document.querySelector('#fmCorpo [data-qr=a]'),document.activeElement.dataset.nome,document.activeElement.value,!!document.querySelector('#fmCorpo [data-out=b] .qr svg'),document.getElementById('fmRegia').scrollTop]")
        atteso((await R.evaluate(STATO, 'a')).startswith('collegato'), 'Collegamenti resta aperta: quando Anna si collega lo stato cambia da solo, senza uscire e rientrare: ' + await R.evaluate(STATO, 'a'))
        atteso(v == [True, 'c', 'Car', True, 260], 'l\'aggiornamento non rifà la pagina: il nome che Marco sta scrivendo, il link aperto e lo scorrimento restano: ' + str(v))
        await A.evaluate("FM.profilo({nome:'Annina'})"); await A.evaluate("FM.sync()"); await A.wait_for_timeout(800); await R.evaluate("FM.sync()"); await R.wait_for_timeout(900)
        atteso('Annina' in await R.evaluate("document.querySelector('#fmCorpo [data-qr=a]').closest('.card').innerText") and await R.evaluate("document.activeElement.value") == 'Car', 'anche «Ha scelto il nome…» arriva da solo, a pagina aperta')
        # ---- 3. dopo «Rinnova lo spazio»: «da ricollegare» finché non rientra davvero ----
        await R.evaluate("document.activeElement.blur()"); await R.evaluate("[...document.querySelectorAll('#fmCorpo h2')].find(h=>/sicurezza/i.test(h.innerText)&&h.classList.contains('chiuso'))?.click()"); await R.wait_for_timeout(300)
        g0 = await R.evaluate("FM.cfg().gist"); await R.click('[data-a=rinnova]'); await R.wait_for_timeout(2500)
        atteso(await R.evaluate("FM.cfg().gist") != g0, 'lo spazio è stato rinnovato')
        s = [await R.evaluate(STATO, 'a'), await R.evaluate(STATO, 'b'), await R.evaluate("(document.getElementById('mvRicoll')||{innerText:''}).innerText")]
        atteso(s[0] == 'da ricollegare: manda il nuovo invito' and s[1] == 'non collegato' and 'Annina' in s[2] and 'rinnovato' in s[2], 'dopo il rinnovo: chi era collegato è «da ricollegare: manda il nuovo invito» (non più «collegato»), con un avviso in cima; chi non lo era resta «non collegato»: ' + str(s))
        await A.evaluate("FM.sync()"); await A.wait_for_timeout(700); await R.evaluate("FM.sync()"); await R.wait_for_timeout(900)
        await menu(R, 'bacheca'); await menu(R, 'collega')
        atteso(await R.evaluate(STATO, 'a') == 'da ricollegare: manda il nuovo invito', 'resta «da ricollegare» anche dopo altre sincronizzazioni e uscendo e rientrando dalla pagina')
        await R.reload(); await R.wait_for_timeout(1000); await R.evaluate(VIA_POP); await menu(R, 'collega')
        atteso(await R.evaluate(STATO, 'a') == 'da ricollegare: manda il nuovo invito' and await R.evaluate("mvDaRicollegare()") == ['a'], 'e anche riaprendo Muoviti')
        la2 = await R.evaluate('FM.linkInstallazione("a")'); await A.evaluate("c=>FM.collega(c,'a')", la2); await A.wait_for_timeout(1300); await R.evaluate("FM.sync()"); await R.wait_for_timeout(1000)
        atteso((await R.evaluate(STATO, 'a')).startswith('collegato') and await R.locator('#mvRicoll').count() == 0, 'quando Anna apre il nuovo invito torna «collegato» (da sola, a pagina aperta) e l\'avviso sparisce: ' + await R.evaluate(STATO, 'a'))
        # ---- 1. tema scuro e chiaro: ogni pagina si legge, a 393 e a 320 (compresi i moduli comuni aperti dentro Muoviti) ----
        await R.evaluate("FM.assegnaModuli('a',['messaggi']); FM.sync()"); await R.wait_for_timeout(900); await A.evaluate("FM.sync()"); await A.wait_for_timeout(900)
        await R.click('#fmTab [data-t=messaggi]'); await R.wait_for_timeout(600); atteso(await R.evaluate(DIS) == [0, 0], 'Messaggi di Marco (modulo acceso): niente striscia in cima')
        await A.evaluate("FM.invia('Ciao a tutti!')"); await A.evaluate("FM.sync()"); await A.wait_for_timeout(700)
        await R.evaluate("FM.nuovoEvento({id:'e1',k:'cena',n:'Pizza',q:'2026-12-14T20:00',d:'da noi',per:'tutti'})"); await R.evaluate("FM.sync()"); await R.wait_for_timeout(900)
        for scuro, w in ((True, 393), (True, 320), (False, 393)):
            await R.emulate_media(color_scheme='dark' if scuro else 'light'); await R.set_viewport_size({'width': w, 'height': 700}); await R.wait_for_timeout(500)
            atteso(await R.evaluate("document.documentElement.dataset.tema") == ('scuro' if scuro else 'chiaro'), 'il tema segue l\'iPhone anche con la Regia aperta')
            n = await giro_tema(R, ('scuro' if scuro else 'chiaro') + f' {w}')
            print(('scuro' if scuro else 'chiaro'), w, 'scritte misurate:', n)
        print('errori', eM + eR + eA)
        atteso(not (eM + eR + eA), 'nessun errore di pagina')
        await b.close()
asyncio.run(main())
if FALLITI: raise SystemExit(1)
