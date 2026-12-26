import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
CON_MESSAGGI = True # la prova usa la chat: Regia dà il modulo «Messaggi»
"""Stress test (16/12/2026): quello che si rompeva sotto carico.
Memoria del telefono piena: avviso in Oggi e nessun messaggio perso (alla riapertura il proprio file su GitHub, più nuovo, si unisce);
il file troppo grande di un altro che non si scarica non ferma la sincronizzazione; GitHub che chiede una pausa (troppe richieste) viene
ascoltato; una pagina HTML al posto dei dati dà un avviso in italiano; la chat mostra gli ultimi 150 messaggi (i precedenti con un tocco)
e l'ultimo non resta sotto la casella; al massimo 4 richieste agli orari insieme e niente passaggi di stamattina come «prossimi»;
le sincronizzazioni del minuto non contano aperture dell'app."""
VIA = "document.querySelectorAll('.benv,.fm-festa,.fm-busta,.foglio').forEach(x=>x.remove())"
TRONCA = [None]
async def gh2(route):
    """GitHub finto che per il file TRONCA[0] fa come quello vero oltre 1 MB: contenuto tagliato, il resto da raw_url."""
    req = route.request; u = req.url
    if TRONCA[0] and req.method == 'GET' and '/gists/' in u:
        gid = re.search(r'/gists/([^/?]+)', u).group(1)
        if gid in G:
            fs = {k: ({'content': v['content'][:100], 'truncated': True, 'raw_url': 'https://gist.githubusercontent.com/raw/' + k} if k == TRONCA[0] else {'content': v['content'], 'truncated': False}) for k, v in G[gid].items()}
            return await route.fulfill(json={'id': gid, 'files': fs})
    return await gh(route)
async def raw502(route): await route.fulfill(status=502, body='no')
NRICH = [0]
async def pausa(route): NRICH[0] += 1; await route.fulfill(status=403, headers={'access-control-expose-headers': 'x-ratelimit-remaining, x-ratelimit-reset, retry-after', 'x-ratelimit-remaining': '0', 'x-ratelimit-reset': str(int(datetime.datetime.now().timestamp()) + 600)}, json={'message': 'API rate limit exceeded'})
async def html(route): await route.fulfill(status=200, content_type='text/html', body='<html>Unicorn! Questa pagina ci mette troppo</html>')
VOLO = [0, 0]
async def lento(route):
    VOLO[0] += 1; VOLO[1] = max(VOLO[1], VOLO[0]); await asyncio.sleep(0.4); VOLO[0] -= 1
    await route.fulfill(json=[{'Linea': '4', 'Direzione': 'FALCHERA', 'Passaggi': hm(5) + ';' + hm(-200) + ';', 'PassaggiRT': []}])

async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await ctx3(b)
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1500)
        A, eA = await entra(b, R, 'a'); await A.evaluate(VIA)
        for _ in range(2):
            for p in (A, R): await p.evaluate("FM.sync()"); await p.wait_for_timeout(700)

        # ---- le sincronizzazioni del minuto non contano aperture ----
        u0 = await A.evaluate("JSON.stringify(FM.mio().uso)")
        for _ in range(3): await A.evaluate("FM.sync()"); await A.wait_for_timeout(700)
        atteso(await A.evaluate("JSON.stringify(FM.mio().uso)") == u0, 'tre sincronizzazioni di fila non contano aperture dell\'app (prima ognuna ne contava una e faceva riscrivere il file)')

        # ---- memoria piena: avviso, e il messaggio non si perde ----
        await A.evaluate("""window._si = Storage.prototype.setItem; Storage.prototype.setItem = function (k, v) { if (String(v).length > 60) { const e = new Error('piena'); e.name = 'QuotaExceededError'; throw e; } return window._si.call(this, k, v); }; 0""")
        await A.evaluate("FM.invia('scritto con la memoria piena')"); await A.wait_for_timeout(300); await A.evaluate("FM.sync()"); await A.wait_for_timeout(1200)
        atteso('memoria di Safari per Family è piena' in await A.evaluate("FM.promemoriaHtml()"), 'memoria piena: in Oggi un avviso chiaro, non più un silenzio')
        await A.evaluate("Storage.prototype.setItem = window._si; 0"); await R.evaluate("FM.sync()"); await R.wait_for_timeout(1200)
        atteso(any(m['x'] == 'scritto con la memoria piena' for m in await R.evaluate("FM.messaggi()")), 'il messaggio scritto con la memoria piena arriva a Regia')
        await A.reload(); await A.wait_for_timeout(2500); await A.evaluate(VIA); await A.evaluate("FM.sync()"); await A.wait_for_timeout(1200)
        atteso(any(m['x'] == 'scritto con la memoria piena' for m in await A.evaluate("FM.messaggi()")), 'riaprendo l\'app il messaggio c\'è ancora: il proprio file su GitHub, più nuovo, si unisce invece di essere sovrascritto')
        await R.evaluate("FM.sync()"); await R.wait_for_timeout(1200)
        atteso(any(m['x'] == 'scritto con la memoria piena' for m in await R.evaluate("FM.messaggi()")), 'e non sparisce nemmeno dal telefono degli altri')
        atteso('è piena' not in await A.evaluate("FM.promemoriaHtml()"), 'con di nuovo posto l\'avviso sparisce')
        atteso(len(await A.evaluate("localStorage.getItem(Object.keys(localStorage).find(k=>/-hash$/.test(k)))||''")) < 40, 'al posto della seconda copia intera dei dati c\'è un\'impronta corta')

        # ---- il file troppo grande di un altro, non scaricato, non ferma la sincronizzazione ----
        await R.context.route('https://api.github.com/**', gh2); await R.context.route('https://gist.githubusercontent.com/**', raw502); TRONCA[0] = 'a.fm'
        await R.evaluate("FM.invia('Regia scrive lo stesso')"); await R.wait_for_timeout(300); await R.evaluate("FM.sync()"); await R.wait_for_timeout(1500)
        atteso(await R.evaluate("FM.stato.fase") == 'ok', 'il file di Anna non si scarica (502): la sincronizzazione di Regia va avanti lo stesso: ' + await R.evaluate("FM.stato.err"))
        atteso(any(m['x'] == 'scritto con la memoria piena' for m in await R.evaluate("FM.messaggi()")), 'e di Anna resta l\'ultima copia buona')
        await A.evaluate("FM.sync()"); await A.wait_for_timeout(1200)
        atteso(any(m['x'] == 'Regia scrive lo stesso' for m in await A.evaluate("FM.messaggi()")), 'il messaggio di Regia arriva ad Anna')
        TRONCA[0] = None

        # ---- la chat con tanti messaggi ----
        # prima Anna legge quello che è arrivato, come succede davvero: con messaggi da leggere la chat si apre dal primo di quelli (messaggi_lettura_t), non dall'ultimo
        await A.evaluate("apri('messaggi')"); await A.wait_for_timeout(600); atteso(await A.evaluate("FM.nonLetti()") == 0, 'aperta la chat, quello di Regia è letto'); await A.evaluate("apri('casa')")
        await A.evaluate("for (let i = 0; i < 170; i++) FM.invia('riga ' + i)"); await A.wait_for_timeout(300)
        await A.evaluate("apri('messaggi')"); await A.wait_for_timeout(1200)
        n = await A.evaluate("document.querySelectorAll('.thread .msg').length"); tot = len(await A.evaluate("FM.messaggi()"))
        atteso(n == 150 and await A.locator('[data-a=precedenti]').count() == 1 and str(tot - 150) in await A.inner_text('[data-a=precedenti]'), f'con {tot} messaggi la chat ne mostra 150, e un tasto per i {tot - 150} precedenti: {n}')
        g = await A.evaluate("(()=>{const t=document.querySelectorAll('.thread .msg'), l=t[t.length-1].getBoundingClientRect(), c=document.querySelector('.compose2').getBoundingClientRect(); return [Math.round(l.bottom), Math.round(c.top)]})()")
        atteso(g[0] <= g[1] + 2, 'aprendo la chat l\'ultimo messaggio si vede sopra la casella di scrittura: ' + str(g))
        await A.click('[data-a=precedenti]'); await A.wait_for_timeout(600)
        atteso(await A.evaluate("document.querySelectorAll('.thread .msg').length") == tot, 'toccando il tasto compaiono tutti')
        await A.evaluate("scrollTo(0, 400)"); y0 = await A.evaluate("scrollY")
        await R.evaluate("FM.invia('nuovo mentre Anna legge i vecchi')"); await R.wait_for_timeout(300); await R.evaluate("FM.sync()"); await R.wait_for_timeout(1000)
        await A.evaluate("FM.sync()"); await A.wait_for_timeout(1500)
        atteso('nuovo mentre Anna legge' in await A.inner_text('.thread') and abs(await A.evaluate("scrollY") - y0) < 50, 'chi legge i messaggi vecchi resta dov\'è quando ne arriva uno nuovo')
        await A.evaluate("FM.chiudiChat(); apri('casa')"); await A.wait_for_timeout(500)

        # ---- Lista: «pane» e «Pane» scritti insieme da due telefoni sono una riga sola, spuntata insieme ----
        await A.evaluate("apriAmpliamento('noi','lista')"); await A.wait_for_timeout(900)
        await A.fill('#lsX', 'pane'); await A.evaluate("document.querySelector('[data-a=add]').click()"); await A.wait_for_timeout(300)
        await A.evaluate("(()=>{const m=JSON.parse(JSON.stringify(FM.datiModulo('lista'))), v=m.voci.find(x=>x.x==='pane'); m.voci.push({id:'gemello1',t:v.t+5,x:'Pane ',l:v.l}); FM.salvaModulo('lista',m)})()")
        await A.evaluate("apri('casa'); apriAmpliamento('noi','lista')"); await A.wait_for_timeout(900)
        righe = await A.evaluate("[...document.querySelectorAll('[data-v]')].filter(c=>/pane/i.test(c.closest('.row').innerText)).length")
        atteso(righe == 1, '«pane» e «Pane» aggiunti insieme da due telefoni: una riga sola: %d' % righe)
        await A.evaluate("(()=>{const c=[...document.querySelectorAll('[data-v]')].find(c=>/pane/i.test(c.closest('.row').innerText)); c.click()})()"); await A.wait_for_timeout(400)
        sp = await A.evaluate("(()=>{const m=FM.datiModulo('lista'), ids=m.voci.filter(x=>/^pane$/i.test(x.x.trim())).map(x=>x.id); return ids.map(i=>!!(m.spunte[i]&&m.spunte[i].s))})()")
        atteso(len(sp) == 2 and all(sp), 'spuntandola si spuntano tutte e due: ' + str(sp))
        # ---- il menu ☰ si chiude con ✕ (col menu aperto il ☰ resta sotto il pannello) ----
        await A.evaluate("apri('casa')"); await A.click('#menuBtn'); await A.wait_for_timeout(400)
        await A.click('#menu .mchiudi'); await A.wait_for_timeout(400)
        atteso(not await A.evaluate("document.getElementById('menu').classList.contains('aperto')"), 'il menu aperto si chiude toccando ✕')
        # ---- a 320 punti i nomi della barra in basso non si toccano ----
        await A.set_viewport_size({'width': 320, 'height': 568}); await A.wait_for_timeout(400)
        bx = await A.evaluate("[...document.querySelectorAll('nav button')].filter(b=>b.offsetParent).map(b=>{const r=document.createRange(); const t=[...b.childNodes].filter(n=>n.nodeType===3&&n.textContent.trim()).pop(); if(!t) return null; r.selectNodeContents(t); const q=r.getBoundingClientRect(); return [Math.round(q.left),Math.round(q.right)]}).filter(Boolean)")
        atteso(len(bx) >= 4 and all(bx[i][1] + 2 <= bx[i + 1][0] for i in range(len(bx) - 1)), 'a 320 punti i nomi della barra in basso restano staccati: ' + str(bx))
        await A.evaluate("FM.mio().prof=FM.mio().prof||{}; FM.mio().prof.pref=Object.assign({},FM.mio().prof.pref,{testo:'molto grande'}); applica(); 0"); await A.wait_for_timeout(400)
        bx = await A.evaluate("[...document.querySelectorAll('nav button')].filter(b=>b.offsetParent).map(b=>{const r=document.createRange(); const t=[...b.childNodes].filter(n=>n.nodeType===3&&n.textContent.trim()).pop(); if(!t) return null; r.selectNodeContents(t); const q=r.getBoundingClientRect(); return [Math.round(q.left),Math.round(q.right)]}).filter(Boolean)")
        atteso(len(bx) >= 4 and all(bx[i][1] + 2 <= bx[i + 1][0] for i in range(len(bx) - 1)), 'a 320 punti con testo molto grande i nomi della barra restano staccati: ' + str(bx))
        await A.evaluate("FM.mio().prof.pref=Object.assign({},FM.mio().prof.pref,{testo:''}); applica(); 0")
        await A.set_viewport_size({'width': 390, 'height': 844}); await A.wait_for_timeout(300)

        # ---- orari: al massimo 4 richieste insieme, niente passaggi di stamattina come «prossimi» ----
        await A.context.route(re.compile(r'https://(www\.gtt|gpa\.madbob).*'), lento)
        r = await A.evaluate("Promise.all(Array.from({length: 20}, (_, i) => FM.orari(String(7000 + i), { forza: true }))).then(v => v.map(x => x.t.map(e => e.m)))")
        atteso(VOLO[1] <= 4, 'venti paline chieste insieme: al massimo 4 richieste in volo (prima tutte insieme): %d' % VOLO[1])
        ora = datetime.datetime.now().hour
        if 4 <= ora <= 20: atteso(all(len(x) == 1 and x[0] < 1440 for x in r), 'un passaggio di tre ore fa non diventa «domani»: resta passato e non si mostra ' + str(r[:2]))

        # ---- GitHub: pagina HTML al posto dei dati, poi «troppe richieste» ----
        await A.context.route('https://api.github.com/**', html); await A.evaluate("FM.sync()"); await A.wait_for_timeout(800)
        er = await A.evaluate("FM.stato.err"); atteso('non risponde bene' in er and 'Unexpected' not in er, 'una pagina HTML al posto dei dati: avviso in italiano, non «Unexpected token»: ' + er)
        await A.context.route('https://api.github.com/**', pausa); await A.evaluate("FM.sync()"); await A.wait_for_timeout(800); n0 = NRICH[0]
        er = await A.evaluate("FM.stato.err"); atteso('pausa' in er, 'GitHub chiede una pausa: lo si dice, con l\'ora: ' + er)
        for _ in range(3): await A.evaluate("FM.sync()"); await A.wait_for_timeout(400)
        atteso(n0 >= 1 and NRICH[0] == n0, 'durante la pausa non partono altre richieste a GitHub: %d → %d' % (n0, NRICH[0]))

        print('errori', eA, eR)
        atteso(not eA and not eR, 'nessun errore nelle pagine')
        await b.close()
    print('FALLITI:', len(FALLITI))
asyncio.run(main())
