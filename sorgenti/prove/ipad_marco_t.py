import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import base64, time
"""Il collegamento per l'iPad di Marco (27/12/2026): Regia → Collegamenti → «iPad di Marco» dà un QR e un link all'app di Marco con dentro
un invito, come quelli della famiglia ma di Regia: vale una volta sola e per un'ora. In Safari l'iPad mostra come metterla sulla schermata
Home; aperta dall'icona l'app si collega da sola allo stesso spazio, con la firma di Regia. Le app di famiglia quell'invito non lo aprono."""
IPAD = {'width': 834, 'height': 1210}; TRAVERSO = {'width': 1210, 'height': 834}
MV = 'http://localhost:8766/muoviti/'
# conta le richieste di posizione, e ricorda che cosa si copia
SPIA = "window._pos=0;try{const g=navigator.geolocation.getCurrentPosition.bind(navigator.geolocation);navigator.geolocation.getCurrentPosition=(...a)=>{window._pos++;return g(...a)}}catch(e){}"
ICONA = "Object.defineProperty(navigator,'standalone',{get:()=>true,configurable:true})"  # aperta dalla schermata Home
CONDIVIDI = "if(!navigator.share)navigator.share=async()=>{}"
def dentro(link):
    s = link.split('FM2:')[1]; return json.loads(base64.urlsafe_b64decode(s + '=' * (-len(s) % 4)).decode())
async def apparecchio(b, icona=False, misure=IPAD):
    X, e = await ctx3(b); await X.set_viewport_size(misure); await X.context.add_init_script(SPIA); await X.context.add_init_script(CONDIVIDI)
    if icona: await X.context.add_init_script(ICONA)
    await X.context.grant_permissions(['clipboard-read', 'clipboard-write', 'geolocation'], origin='http://localhost:8766'); return X, e
async def collegamenti(P):
    await P.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"); await P.click('#fmMenuBtn'); await P.click('#fmMenuV [data-k=collega]'); await P.wait_for_timeout(500)
testo = lambda P: P.inner_text('#fmCorpo')
async def finche(P, js, ms=6000):
    try: await P.wait_for_function(js, timeout=ms); return True
    except Exception: return False
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await apparecchio(b, misure={'width': 402, 'height': 874}); tuttiE = [eR]
        await R.goto(MV); await R.wait_for_timeout(800); await collegamenti(R)
        await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await finche(R, "()=>!!document.querySelector('[data-qr]')")
        await R.evaluate("FM.impostaNome('a','Anna'); FM.sync()"); await R.wait_for_timeout(900)
        k = await R.evaluate("(c=>({t:c.token,k:c.key,g:c.gist,d:c.firma.priv.d,p:c.firma.pub}))(FM.cfg())")

        # ---- 1. la voce in Regia → Collegamenti ----
        carta = R.locator('#fmCorpo .card', has=R.locator('[data-qr=r]'))
        c_e = await carta.count() == 1; atteso(c_e, 'in Regia → Collegamenti c\'è la voce per l\'iPad')
        if not c_e: await b.close(); return
        atteso('iPad di Marco' in await carta.inner_text(), 'la voce si chiama «iPad di Marco»: ' + await carta.inner_text())
        prima_dei_membri = await R.evaluate("()=>{const q=document.querySelector('#fmCorpo [data-qr=r]'),a=document.querySelector('#fmCorpo [data-qr=a]');return !!(q.compareDocumentPosition(a)&Node.DOCUMENT_POSITION_FOLLOWING)}")
        atteso(prima_dei_membri, 'sta sopra i membri, senza scorrere tutta la pagina')
        t0 = time.time() * 1000; await R.click('[data-qr=r]'); await finche(R, "()=>!!document.querySelector('[data-out=r] .code')")
        link = await R.evaluate("location.origin+'/muoviti/#'+document.querySelector('[data-out=r] .code').textContent"); fuori = await R.inner_text('[data-out=r]')
        atteso(await R.locator('[data-out=r] .qr svg').count() == 1 and dentro(link)['c'] == 'r', 'il QR e il codice sono di Regia')
        await R.click('[data-out=r] [data-copia]'); await R.wait_for_timeout(200); copiato = await R.evaluate("navigator.clipboard.readText()")
        atteso(copiato == link and copiato.startswith(MV + '#FM2:'), 'il link apre l\'app di Marco: ' + copiato[:60])
        atteso(await R.locator('[data-out=r] [data-invia]').count() == 0, 'per l\'iPad niente tasto «Invia…»: non è un link da mandare')
        g = dentro(link)['g']; f = G[g]['inv-r.fmi']['content']; scade = int(f.split('.')[1])
        atteso(list(G[g]) == ['inv-r.fmi'] and g != k['g'], 'l\'invito sta in un gist tutto suo')
        segreti = [k['t'], k['k'], k['d']]; atteso(all(x not in link and x not in json.dumps(dentro(link)) and x not in f and x not in fuori for x in segreti), 'né nel link né nell\'invito si legge una chiave')
        atteso(55 * 6e4 < scade - t0 < 65 * 6e4, f'vale un\'ora, non due settimane: {round((scade - t0) / 6e4)} minuti')
        ora = await R.evaluate("t=>FM.ora(t)", scade); atteso(ora in fuori and 'una volta sola' in fuori and 'giorni' not in fuori, f'è scritto che vale una volta sola e fino a quando ({ora}): {fuori}')
        await R.evaluate("(()=>{const v=Date.now;window._vero=()=>{Date.now=v};const t=new Date();t.setHours(23,40,0,0);Date.now=()=>+t})()"); await R.evaluate("document.querySelector('[data-out=r]').innerHTML=''"); await R.click('[data-qr=r]'); await finche(R, "()=>!!document.querySelector('[data-out=r] .code')")
        atteso('fino alle 00:40' in await R.inner_text('[data-out=r]'), 'fatto poco prima di mezzanotte dice solo l\'ora: ' + (await R.inner_text('[data-out=r]'))[-420:]); await R.evaluate("window._vero()")
        await R.evaluate("document.querySelector('[data-out=r]').innerHTML=''"); await R.click('[data-qr=r]'); await finche(R, "()=>!!document.querySelector('[data-out=r] .code')"); atteso(g not in G, 'toccando di nuovo il tasto quello di prima non vale più')
        link = await R.evaluate("location.origin+'/muoviti/#'+document.querySelector('[data-out=r] .code').textContent"); g = dentro(link)['g']
        await R.click('[data-qr=a]'); await finche(R, "()=>!!document.querySelector('[data-out=a] .code')"); la = await R.evaluate("location.origin+'/family/a/#'+document.querySelector('[data-out=a] .code').textContent")
        atteso(await R.locator('[data-out=a] [data-invia]').count() == 1 and '14 giorni' in await R.inner_text('[data-out=a]') and await R.locator('[data-out=r] .qr').count() == 1, 'i link dei membri restano com\'erano, e il QR per l\'iPad resta aperto')

        # ---- 2. le app di famiglia non lo aprono; l'app di Marco non apre quelli dei membri ----
        F, eF = await apparecchio(b, misure={'width': 390, 'height': 844}); tuttiE.append(eF); await F.goto('http://localhost:8766/family/a/'); await F.wait_for_timeout(700)
        for come in ("c=>FM.collega(c,'a')", "c=>FM.collega(c)"):
            err = await F.evaluate(come + ".then(()=>'collegato',e=>e.message)", link); atteso(err != 'collegato' and not await F.evaluate("FM.cfg()") and g in G, f'un\'app di famiglia non apre il collegamento di Regia, e non lo consuma: {err}')
        S, eS = await apparecchio(b); tuttiE.append(eS); await S.goto(MV + '#' + la.split('#')[1]); await S.wait_for_timeout(900)
        atteso(await S.locator('link[rel=manifest]').count() == 1 and 'schermata Home' not in await S.inner_text('body'), 'il link di un membro aperto in Muoviti non fa niente')
        await S.goto('about:blank'); await S.goto(MV); await S.wait_for_timeout(900)
        atteso(await S.locator('link[rel=manifest]').count() == 1 and 'Installa Muoviti' not in await S.inner_text('body'), 'senza collegamento Muoviti si apre come sempre')

        # ---- 3. sull'iPad in Safari: come si installa. Non si collega qui, e il collegamento resta buono ----
        for misure in (IPAD, TRAVERSO):
            A, eA = await apparecchio(b, misure=misure); tuttiE.append(eA); await A.goto(link); await A.wait_for_timeout(1500); t = await testo(A); come = f'{misure["width"]}×{misure["height"]}'
            atteso(await A.locator('#fmCorpo').is_visible() and all(x in t for x in ('Installa Muoviti', 'Condividi', 'Aggiungi alla schermata Home', 'icona', 'vale un\'ora', '«Spazio di famiglia attivo» è già collegata')), f'{come}: in Safari ci sono i passi per installarla: {t[:300]}')
            atteso('Crea lo spazio' not in t, f'{come}: niente «Crea lo spazio di famiglia» a confondere')
            atteso(await A.locator('link[rel=manifest]').count() == 0 and A.url == link, f'{come}: l\'icona conserverà l\'indirizzo con l\'invito')
            atteso(not await A.evaluate("FM.cfg()") and g in G and await A.evaluate("window._pos") == 0, f'{come}: in Safari non si collega, non consuma il link e non chiede la posizione')
            await A.click('#fmCorpo [data-a=copiaInvito]'); await A.wait_for_timeout(200)
            atteso(await A.evaluate("navigator.clipboard.readText()") == link, f'{come}: chi ha già l\'icona copia da qui il collegamento')
            alti = await A.evaluate("()=>[...document.querySelectorAll('#fmCorpo button')].filter(x=>x.offsetParent).map(x=>Math.round(x.getBoundingClientRect().height))"); atteso(min(alti) >= 44, f'{come}: tasti comodi da toccare {alti}')
            atteso(await A.evaluate("()=>document.documentElement.scrollWidth<=innerWidth"), f'{come}: niente esce di lato')
            await A.evaluate("(()=>{let h=true;Object.defineProperty(document,'hidden',{configurable:true,get:()=>h});document.dispatchEvent(new Event('visibilitychange'));const d=Date.now.bind(Date);Date.now=()=>d()+6*6e4;h=false;document.dispatchEvent(new Event('visibilitychange'))})()"); await A.wait_for_timeout(300)
            atteso('Installa Muoviti' in await testo(A), f'{come}: tornando in Safari dopo qualche minuto i passi ci sono ancora')
            await A.click('#fmTab [data-t=muoviti]'); await A.wait_for_timeout(300); atteso(A.url == link, f'{come}: anche passando a un\'altra pagina l\'icona conserverebbe l\'invito: {A.url[:60]}')
        # già collegata dentro Safari (per esempio con il codice di riserva): i passi per l'icona servono lo stesso
        lz = await R.evaluate("FM.linkInstallazione('r')"); Z, eZ = await apparecchio(b); tuttiE.append(eZ); await Z.goto(MV); await Z.wait_for_timeout(700); await Z.evaluate("c=>FM.collega(c,'r')", lz); await Z.wait_for_timeout(700)
        link = await R.evaluate("FM.linkInstallazione('r')"); g = dentro(link)['g']; await Z.goto('about:blank'); await Z.goto(link); await Z.wait_for_timeout(1200)
        atteso(await Z.evaluate("!!FM.cfg()") and 'Installa Muoviti' in await testo(Z) and await Z.locator('link[rel=manifest]').count() == 0 and Z.url == link and g in G, 'collegata solo dentro Safari: i passi per metterla sulla Home ci sono, e l\'invito resta buono')
        # collegamento incollato nell'indirizzo con Muoviti già aperta, e con i due punti riscritti da un'altra app
        Y, eY = await apparecchio(b); tuttiE.append(eY); await Y.goto(MV); await Y.wait_for_timeout(700); await Y.evaluate("h=>{location.hash=h}", '#' + link.split('#')[1].replace(':', '%3A'))
        atteso(await finche(Y, "()=>/Installa Muoviti/.test((document.querySelector('#fmCorpo')||{}).innerText||'')") and await Y.locator('link[rel=manifest]').count() == 0, 'incollato nell\'indirizzo con Muoviti già aperta: compaiono i passi')

        # ---- 4. senza rete la prima volta: lo dice, e si riprova ----
        I, eI = await apparecchio(b, icona=True); tuttiE.append(eI); giu = [True]
        async def rete(route):
            if giu[0]: await route.abort()
            else: await gh(route)
        await I.context.route('https://api.github.com/**', rete)
        await I.goto(link); atteso(await finche(I, "()=>/serve internet/.test(document.querySelector('#fmCorpo').innerText)"), 'dall\'icona ma senza rete: dice che serve internet: ' + (await testo(I))[:200])
        atteso('Crea lo spazio' not in await testo(I) and g in G and not await I.evaluate("FM.cfg()"), 'il collegamento non è perso e non propone di creare un altro spazio')
        # ---- 5. dall'icona si collega da sola ----
        giu[0] = False; await I.click('#fmCorpo [data-a=riprova]')
        ok = await finche(I, "()=>!!FM.cfg()&&FM.stato.fase==='ok'&&FM.nome('a')==='Anna'"); await I.wait_for_timeout(500); c = await I.evaluate("FM.cfg()") or {}
        atteso(ok and c.get('me') == 'r' and c.get('gist') == k['g'] and (c.get('firma') or {}).get('pub') == k['p'] and (c['firma'].get('priv') or {}).get('d') == k['d'], 'dall\'icona l\'iPad si collega da solo come Regia, allo stesso spazio e con la stessa firma')
        t = await testo(I); atteso('collegata' in t.lower() and 'Spazio di famiglia attivo' in t, 'e lo dice: ' + t[:300]); atteso('#' not in I.url, 'l\'indirizzo resta pulito: ' + I.url)
        atteso(g not in G, 'il collegamento usato non apre più niente')
        # riaperta dall'icona, che ha ancora l'indirizzo con l'invito
        await I.goto('about:blank'); await I.goto(link); await I.wait_for_timeout(1500); t = await I.inner_text('body')
        atteso(await I.evaluate("FM.cfg().gist") == k['g'] and 'Non riuscito' not in t and 'già stato usato' not in t and '#' not in I.url and await I.evaluate("FM_TAB()") == 'oggi', 'riaperta dall\'icona parte da Oggi come sempre, senza dire niente del vecchio invito')

        # ---- 6. iPhone e iPad scrivono tutti e due, e la famiglia accetta tutti e due ----
        M, eM = await entra(b, R, 'b'); tuttiE.append(eM); await R.evaluate("FM.sync()"); await R.wait_for_timeout(700)
        await I.evaluate("FM.sync()"); await I.wait_for_timeout(700); await I.evaluate("FM.impostaNome('c','Carlo')"); await R.evaluate("FM.impostaNome('d','Dario')")
        for P in (I, R, I, R, M): await P.evaluate("FM.sync()"); await P.wait_for_timeout(700)
        n = [await P.evaluate("['a','c','d'].map(FM.nome).join()") for P in (R, I, M)]; atteso(n == ['Anna,Carlo,Dario'] * 3, f'i nomi scritti sull\'iPhone e sull\'iPad arrivano a tutti: {n}')
        atteso(await M.evaluate("!FM.stato.scartati.r"), 'la famiglia riconosce la firma di Regia anche quando scrive l\'iPad')

        # ---- 7. una volta sola; quello nuovo spegne quello di prima; incollato a mano ----
        U, eU = await apparecchio(b, icona=True); tuttiE.append(eU); await U.goto(link)
        atteso(await finche(U, "()=>/già stato usato/.test(document.querySelector('#fmCorpo').innerText)") and 'iPad di Marco' in await testo(U), 'già usato: lo dice, e dice dove farne uno nuovo: ' + (await testo(U))[:260])
        l1 = await R.evaluate("FM.linkInstallazione('r')"); l2 = await R.evaluate("FM.linkInstallazione('r')")
        atteso(dentro(l1)['g'] not in G and dentro(l2)['g'] in G, 'un collegamento nuovo spegne quello di prima')
        await U.click('#fmCorpo [data-a=altro]'); await U.wait_for_timeout(300); await U.fill('#fmRip', l1); await U.click('[data-a=ripristina]')
        atteso(await finche(U, "()=>/già stato usato/.test((document.querySelector('#fmRipEr')||{}).textContent||'')"), 'incollato quello vecchio: rifiutato')
        await U.fill('#fmRip', l2); await U.click('[data-a=ripristina]')
        atteso(await finche(U, "()=>!!FM.cfg()&&FM.cfg().me==='r'&&FM.nome('c')==='Carlo'"), 'nella casella del codice di riserva si può incollare anche il collegamento per l\'iPad')
        W, eW = await apparecchio(b, icona=True); tuttiE.append(eW); await W.goto(MV); await W.wait_for_timeout(700); await collegamenti(W); lb = await R.evaluate("FM.linkInstallazione('b')")
        await W.fill('#fmRip', lb); await W.click('[data-a=ripristina]'); atteso(await finche(W, "()=>/altro ingresso/.test((document.querySelector('#fmRipEr')||{}).textContent||'')") and not await W.evaluate("FM.cfg()") and dentro(lb)['g'] in G, 'il link di un membro incollato qui: rifiutato, e resta buono')

        # non riuscito a farne uno nuovo: non si segna una scadenza per un collegamento che non c'è
        async def senza_nuovi(route): await (route.abort() if route.request.method == 'POST' else gh(route))
        await R.context.route('https://api.github.com/gists', senza_nuovi); await R.evaluate("localStorage.setItem('fm-r-ipad','0')"); err = await R.evaluate("FM.linkInstallazione('r').then(()=>'fatto',e=>e.message)"); await R.context.unroute('https://api.github.com/gists', senza_nuovi)
        atteso(err != 'fatto' and await R.evaluate("localStorage.getItem('fm-r-ipad')") == '0', f'collegamento non riuscito: nessuna scadenza segnata: {err}')

        # ---- 8. scaduto: non apre più niente, e Regia lo toglie subito, non al giro del giorno dopo ----
        avanti = lambda minuti: "(()=>{const d=Date.now.bind(Date);Date.now=()=>d()+" + str(minuti * 60000) + "})()"
        for minuti, buono in ((59, True), (61, False)):
            l3 = await R.evaluate("FM.linkInstallazione('r')"); g3 = dentro(l3)['g']; V, eV = await apparecchio(b, icona=True); tuttiE.append(eV); await V.context.add_init_script(avanti(minuti)); await V.goto(l3)
            fine = await finche(V, "()=>/scaduto/.test(document.querySelector('#fmCorpo').innerText)||(!!FM.cfg()&&FM.stato.fase==='ok')"); t = await testo(V)
            atteso(fine and bool(await V.evaluate("FM.cfg()")) == buono and ('scaduto' in t) != buono, f'collegamento vero aperto {minuti} minuti dopo: {"vale" if buono else "scaduto, lo dice e non collega niente"}: {t[:200]}')
        await R.evaluate("FM.sync()"); await R.wait_for_timeout(700); atteso(g3 in G, 'finché vale resta')
        await R.evaluate(avanti(61)); await R.evaluate("FM.sync()"); await R.wait_for_timeout(900)
        atteso(g3 not in G and dentro(lb)['g'] in G and k['g'] in G, 'passata l\'ora sparisce al primo controllo; quelli dei membri restano')
        # ---- 9. spazio rinnovato dall'iPhone: l'iPad si ricollega con un collegamento nuovo ----
        await collegamenti(I); await collegamenti(R); await R.evaluate("[...document.querySelectorAll('#fmCorpo h2')].find(h=>/sicurezza/i.test(h.innerText)&&h.classList.contains('chiuso'))?.click()"); await R.wait_for_timeout(300)
        await R.evaluate("window.prompt=()=>'ghp_nuova'"); await R.click('[data-a=rinnova]'); await finche(R, "()=>FM.cfg().gist!==" + repr(k['g']), 9000)
        for _ in range(50):  # lo spazio vecchio si cancella un attimo dopo
            if k['g'] not in G: break
            await R.wait_for_timeout(100)
        atteso(k['g'] not in G, 'spazio rinnovato')
        await I.evaluate("FM.sync()"); await I.wait_for_timeout(900); t = await testo(I); atteso('non si trova più' in t and 'iPad di Marco' in t.split('Usa il nuovo codice')[0], 'l\'iPad, con Collegamenti già aperta, se ne accorge e dice che cosa incollare: ' + t[:200])
        l4 = await R.evaluate("FM.linkInstallazione('r')"); await I.fill('#fmRip2', l4, timeout=3000); await I.click('[data-a=ripristina2]')
        atteso(await finche(I, "()=>FM.cfg().gist===" + repr(await R.evaluate("FM.cfg().gist")) + "&&FM.stato.fase==='ok'"), 'l\'iPad è di nuovo nello spazio della famiglia')
        print('errori', *tuttiE); atteso(not any(tuttiE), f'nessun errore nelle pagine: {tuttiE}')
        await b.close()
asyncio.run(main())
print('falliti', len(FALLITI))
if FALLITI: sys.exit(1)
