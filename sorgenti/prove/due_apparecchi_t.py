import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
"""iPhone e iPad di Marco usati insieme (27/12/2026): quello che si scrive su uno non cancella quello che si è scritto sull'altro. L'iPad aperto su
«Turni» prima che i dati siano arrivati; turni segnati coi tasti veri su tutti e due, uno senza rete; un orologio indietro; un appuntamento
spostato; una copia di ripristino rimessa. Alla fine i due sono uguali, e a cose ferme nessuno riscrive più lo spazio di famiglia."""
MV = 'http://localhost:8766/muoviti/'
ICONA = "Object.defineProperty(navigator,'standalone',{get:()=>true,configurable:true})"  # aperta dalla schermata Home
SCRITTE = []  # chi scrive nello spazio di famiglia, e quando
async def apparecchio(b, nome, icona=False, misure={'width': 402, 'height': 874}):
    """un apparecchio con la sua rete: giu = non passa niente; muto = non risponde solo quel gist; ms = risposte lente; porta = le scritture aspettano che si apra"""
    X, e = await ctx3(b); await X.set_viewport_size(misure); rete = {'giu': False, 'muto': '', 'ms': 0, 'porta': None}
    if icona: await X.context.add_init_script(ICONA)
    async def strada(route):
        u = route.request.url
        if rete['giu'] or (rete['muto'] and '/gists/' + rete['muto'] in u): return await route.abort()
        if rete['ms']: await asyncio.sleep(rete['ms'] / 1000)
        if route.request.method == 'PATCH':
            if rete['porta']: await rete['porta'].wait()
            SCRITTE.append(nome)
        await gh(route)
    await X.context.route('https://api.github.com/**', strada); return X, e, rete
async def finche(P, js, ms=6000):
    try: await P.wait_for_function(js, timeout=ms); return True
    except Exception: return False
async def pari(*quali, giri=2):
    for _ in range(giri):
        for P in quali: await P.evaluate("FM.sync()"); await P.wait_for_timeout(250)
testo = lambda P: P.inner_text('#fmCorpo')
# i turni come li vede chi guarda: giorno del mese e tipo, dal modulo vero
TURNI = "()=>Object.entries((FM.mio().mod.turni||{}).turni||{}).map(([k,v])=>+k.slice(8)+':'+v.tipo).sort((a,b)=>parseInt(a)-parseInt(b)).join(' ')"
async def pagina(P):
    await P.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"); await P.click('#fmTab [data-k=turni]'); await P.wait_for_selector('#fmMod .tu-cal [data-g], #fmMod [data-g]', timeout=4000)
async def segna(P, giorno, tipo='lavoro'):
    m = await P.evaluate("FM.iso(new Date()).slice(0,8)"); await P.click(f'#fmMod [data-g="{m}{giorno:02d}"]'); await P.wait_for_timeout(80); await P.click(f'#fmMod [data-tipo="{tipo}"]'); await P.wait_for_timeout(80)
async def iphone(b):
    G.clear(); NOTE_G.clear(); SCRITTE.clear(); R, e, rete = await apparecchio(b, 'iPhone'); await R.goto(MV); await R.wait_for_timeout(700)
    await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await finche(R, "()=>!!document.querySelector('[data-qr]')"); await R.wait_for_timeout(300); return R, e, rete
async def ipad(b, R, attendi=True):
    I, e, rete = await apparecchio(b, 'iPad', icona=True, misure={'width': 834, 'height': 1210})
    if attendi: await I.goto(await R.evaluate("FM.linkInstallazione('r')")); await finche(I, "()=>!!FM.cfg()&&FM.stato.fase==='ok'"); await I.wait_for_timeout(400)
    return I, e, rete

async def appena_collegato(b):
    """si tocca «Turni» sull'iPad prima che i dati siano arrivati: non risponde lo spazio di famiglia, oppure è solo lento"""
    for caso in ('non risponde', 'lento'):
        R, eR, _ = await iphone(b); await pagina(R)
        for g in (8, 9, 10, 11): await segna(R, g)
        await pari(R, giri=1); quattro = '8:lavoro 9:lavoro 10:lavoro 11:lavoro'; atteso(await R.evaluate(TURNI) == quattro, f'quattro turni segnati sull\'iPhone: {await R.evaluate(TURNI)}')
        link = await R.evaluate("FM.linkInstallazione('r')"); I, eI, rete = await ipad(b, R, attendi=False)
        if caso == 'lento': rete['ms'] = 1200
        else: rete['muto'] = await R.evaluate("FM.cfg().gist")
        await I.goto(link); await finche(I, "()=>!!FM.cfg()")
        await pagina(I); vuoti = await I.evaluate(TURNI); await segna(I, 15); atteso(vuoti == '', f'{caso}: la pagina Turni si è aperta prima dei dati (altrimenti la prova non prova niente): {vuoti}')
        rete['ms'] = 0; rete['muto'] = ''; await finche(I, "()=>FM.stato.fase==='ok'", 9000); await pari(I, R); tutti = quattro + ' 15:lavoro'
        t = [await P.evaluate(TURNI) for P in (R, I)]; atteso(t == [tutti, tutti], f'{caso}: i turni dell\'iPhone ci sono ancora, su tutti e due, e c\'è anche quello segnato sull\'iPad: iPhone «{t[0]}» iPad «{t[1]}»')
        atteso(not eR and not eI, f'nessun errore nelle pagine: {eR} {eI}'); await R.context.close(); await I.context.close()

async def prima_di_collegarlo(b):
    """l'iPad ha l'icona ma non è ancora collegato: quello che si è già segnato lì si aggiunge ai dati dell'iPhone, non si perde"""
    R, eR, _ = await iphone(b); await pagina(R)
    for g in (8, 9, 15): await segna(R, g)
    await pari(R, giri=1); I, eI, _ = await ipad(b, R, attendi=False); await I.goto(MV); await I.wait_for_timeout(700); await pagina(I); await segna(I, 15, 'riposo'); await segna(I, 16)
    gemello = "FM.nuovoEvento({id:'gemello',k:'cena',q:'2027-01-06T19:00',n:'Cena',per:'tutti'}).t"; nati = [await R.evaluate(gemello), await I.evaluate(gemello)]; await pari(R, giri=1)  # nato uguale su tutti e due, come la cena di Natale che l'app mette da sola
    ev = await I.evaluate("FM.nuovoEvento({k:'impegno',q:'2027-01-10T20:00',n:'Prova',per:'tutti'}).id"); await I.click('#fmMenuBtn'); await I.click('#fmMenuV [data-k=collega]'); await I.fill('#fmRip', await R.evaluate("FM.linkInstallazione('r')")); await I.click('[data-a=ripristina]')
    atteso(await finche(I, "()=>!!FM.cfg()&&FM.stato.fase==='ok'"), 'iPad collegato incollando il collegamento'); await pari(I, R); t = [await P.evaluate(TURNI) for P in (R, I)]; tutti = '8:lavoro 9:lavoro 15:lavoro 16:lavoro'
    atteso(t == [tutti, tutti], f'i turni dell\'iPhone restano come sono, e quello segnato solo sull\'iPad si aggiunge: {t}'); atteso(await R.evaluate("id=>!!FM.eventi().find(e=>e.id===id)", ev), 'lo stesso per un appuntamento scritto sull\'iPad prima di collegarlo')
    t = [await P.evaluate("FM.mio().cene.filter(x=>x.id==='gemello').map(x=>x.t)") for P in (R, I)]; atteso(nati[0] != nati[1] and t[0] == t[1] and len(t[0]) == 1, f'l\'appuntamento nato su tutti e due è uno solo, lo stesso: {t}')
    SCRITTE.clear(); await pari(R, I); atteso(not SCRITTE, f'e nessuno dei due continua a rimandare il suo all\'altro: {SCRITTE}')
    atteso(not eR and not eI, f'nessun errore nelle pagine: {eR} {eI}'); await R.context.close(); await I.context.close()

async def senza_rete(b):
    R, eR, rete = await iphone(b); await pagina(R); await segna(R, 2); await segna(R, 3); await pari(R, giri=1); I, eI, _ = await ipad(b, R); await pagina(I)
    # l'iPhone in metropolitana: quattro turni, un impegno e una nota. Intanto sull'iPad un turno, uno tolto, un altro impegno, e un giorno segnato anche sull'iPhone
    rete['giu'] = True
    for g in (8, 9, 10, 20): await segna(R, g)
    scrivi = "([id,v])=>{const d=JSON.parse(JSON.stringify(FM.datiModulo(id)));Object.entries(v).forEach(([k,x])=>{d[k]=(d[k]||[]).concat(x)});FM.salvaModulo(id,d)}"
    await R.evaluate(scrivi, ['turni', {'eventi': [{'id': 'ev1', 'd': '2027-01-04', 'h': '', 'x': 'uno'}]}]); await R.evaluate(scrivi, ['note', {'voci': [{'id': 'n1', 't': 1, 'x': 'dall\'iPhone'}]}])
    await I.wait_for_timeout(20); await segna(I, 15); await segna(I, 20, 'riposo'); await segna(I, 2, ''); giorno20 = "()=>JSON.stringify(Object.entries(FM.mio().mod.turni.turni).find(([k])=>k.endsWith('-20'))[1])"; riposo = await I.evaluate(giorno20)
    await I.evaluate(scrivi, ['turni', {'eventi': [{'id': 'ev2', 'd': '2027-01-05', 'h': '', 'x': 'due'}]}]); await I.evaluate(scrivi, ['note', {'voci': [{'id': 'n2', 't': 2, 'x': 'dall\'iPad'}]}]); await pari(I, giri=1)
    rete['giu'] = False; await pari(R, I); t = [await P.evaluate(TURNI) for P in (R, I)]; tutti = '3:lavoro 8:lavoro 9:lavoro 10:lavoro 15:lavoro 20:riposo'
    atteso(t == [tutti, tutti], f'tornata la rete ci sono i turni di tutti e due; quello tolto resta tolto; per lo stesso giorno vale l\'ultimo: iPhone «{t[0]}» iPad «{t[1]}»')
    v = [await P.evaluate(giorno20) for P in (R, I)]; atteso(v == [riposo] * 2, f'il giorno segnato due volte vale per intero, non un miscuglio dei due: {v}')
    voci = "()=>[(FM.datiModulo('turni').eventi||[]).map(x=>x.id).sort().join(),(FM.datiModulo('note').voci||[]).map(x=>x.id).sort().join()].join(' ')"
    v = [await P.evaluate(voci) for P in (R, I)]; atteso(v == ['ev1,ev2 n1,n2'] * 2, f'lo stesso per gli impegni e per le note: {v}')
    SCRITTE.clear(); await pari(R, I, giri=3); atteso(not SCRITTE, f'a cose ferme nessuno riscrive lo spazio di famiglia: {SCRITTE}')
    # uno alla volta, a turno: anche il turno tolto si toglie dappertutto
    await segna(R, 9, ''); await pari(R, I, giri=1); await segna(I, 10, 'ferie'); await pari(I, R, giri=1); t = [await P.evaluate(TURNI) for P in (R, I)]
    atteso(t == ['3:lavoro 8:lavoro 10:ferie 15:lavoro 20:riposo'] * 2, f'uno alla volta: ognuno riceve quello che ha fatto l\'altro: {t}')
    # l'orologio dell'iPad è indietro di un minuto e mezzo: quello che si segna lì vale lo stesso
    await segna(R, 21); await pari(R, I, giri=1); await I.evaluate("(()=>{const d=Date.now.bind(Date);Date.now=()=>d()-9e4})()"); await segna(I, 22); await pari(I, R); t = [await P.evaluate(TURNI) for P in (R, I)]
    atteso(all('21:lavoro 22:lavoro' in x for x in t), f'orologio dell\'iPad indietro: il turno segnato lì non si perde: {t}')
    # una copia di ripristino rimessa, fatta quando l'ultimo ad aver scritto era l'iPad: i turni segnati dopo la copia restano, su tutti e due
    apri = lambda: R.evaluate("(()=>{document.querySelector('#fmMenuBtn').click();document.querySelector('#fmMenuV [data-k=collega]').click()})()")
    await apri(); await pari(R, giri=1); await segna(I, 24); await pari(I, R, giri=1); await R.evaluate("document.querySelector('[data-a=copiaOra]').click()"); await finche(R, "()=>/Copia salvata/.test(document.querySelector('#fmCopieErr').textContent)")
    await segna(I, 25); await pari(I, R, giri=1); await pagina(R); await segna(R, 23); await pari(R, I, giri=1)
    await apri(); await finche(R, "()=>!!document.querySelector('[data-crip^=a-mano]')"); await R.evaluate("document.querySelector('[data-crip^=a-mano]').click()"); await R.wait_for_timeout(1500); await pari(R, I)
    t = [await P.evaluate(TURNI) for P in (R, I)]; atteso(all('22:lavoro 23:lavoro 24:lavoro 25:lavoro' in x for x in t) and t[0] == t[1], f'rimessa la copia di prima, i turni segnati dopo ci sono ancora: {t}')
    atteso(not eR and not eI, f'nessun errore nelle pagine: {eR} {eI}'); await R.context.close(); await I.context.close()

async def mentre_parte(b):
    """un turno segnato proprio mentre l'iPhone sta mandando i dati: non è ancora arrivato a nessuno, e l'iPad che salva subito dopo non lo cancella"""
    R, eR, rete = await iphone(b); await pagina(R); await segna(R, 2); await pari(R, giri=1); I, eI, _ = await ipad(b, R); await pagina(I)
    rete['porta'] = asyncio.Event(); await segna(R, 8); giro = asyncio.create_task(R.evaluate("FM.sync()")); await R.wait_for_timeout(500); await segna(R, 9); rete['porta'].set(); await giro; rete['giu'] = True
    await pari(I, giri=1); t = await I.evaluate(TURNI); atteso(t == '2:lavoro 8:lavoro', f'all\'iPad è arrivato quello che era partito: {t}'); await segna(I, 15); await pari(I, giri=1); rete['giu'] = False; await pari(R, I)
    t = [await P.evaluate(TURNI) for P in (R, I)]; atteso(t == ['2:lavoro 8:lavoro 9:lavoro 15:lavoro'] * 2, f'ci sono tutti: {t}'); atteso(not eR and not eI, f'nessun errore nelle pagine: {eR} {eI}'); await R.context.close(); await I.context.close()

async def appuntamento(b):
    """un appuntamento spostato: vale l'ora nuova, e non rimbalza"""
    R, eR, _ = await iphone(b); I, eI, _ = await ipad(b, R); M, eM = await entra(b, R, 'b'); await pari(R, I, M)
    ev = await R.evaluate("FM.nuovoEvento({k:'cena',q:'2027-01-10T20:00',n:'Prova',per:'tutti'}).id"); await pari(R, I, M)
    leggi = "id=>{const x=FM.eventi().find(e=>e.id===id);return x?x.q.slice(11)+' '+x.n:null}"; sposta = "([id,q,n])=>FM.modificaEvento(id,{k:'cena',q:'2027-01-10T'+q,n,per:'tutti'})"
    await R.evaluate(sposta, [ev, '19:00', 'Spostata']); await pari(R, M, giri=1)
    for i in range(3):
        for P in (I, M, R, M): await P.evaluate("FM.sync()"); await P.wait_for_timeout(250); atteso(await M.evaluate(leggi, ev) == '19:00 Spostata', f'giro {i + 1}: in famiglia l\'appuntamento resta all\'ora nuova: {await M.evaluate(leggi, ev)}')
    t = [await P.evaluate(leggi, ev) for P in (R, I)]; atteso(t == ['19:00 Spostata'] * 2, f'spostato sull\'iPhone vale anche sull\'iPad: {t}')
    await I.evaluate(sposta, [ev, '21:30', 'Ancora']); await pari(I, R, M); t = [await P.evaluate(leggi, ev) for P in (R, I, M)]; atteso(t == ['21:30 Ancora'] * 3, f'rispostato sull\'iPad vale dappertutto: {t}')
    SCRITTE.clear(); await pari(R, I, giri=3); atteso(not SCRITTE, f'a cose ferme nessuno riscrive lo spazio di famiglia: {SCRITTE}'); atteso(not eR and not eI and not eM, f'nessun errore nelle pagine: {eR} {eI} {eM}')

async def a_caso(b, semi=6, dal=1, passi=45):
    """mosse a caso su due apparecchi, e su un terzo collegato a metà strada: turni, impegni e note messi, cambiati e tolti, ognuno allineato quando capita, con gli orologi
    sfasati. Di ogni voce si tiene la storia: alla fine vale l'ultima mossa di chi aveva visto le altre; se due non si erano viste, una delle due. Mai una terza cosa"""
    import random
    FERMO = "(()=>{const st=setTimeout;window.setTimeout=(f,ms,...a)=>ms===600?0:st(f,ms,...a)})()"  # si allinea solo quando lo dice la prova
    MOSSA = "([m,c,k,v])=>{const d=JSON.parse(JSON.stringify(FM.datiModulo(m)));if(c==='turni'){d.turni=d.turni||{};if(v===null)delete d.turni[k];else d.turni[k]={tipo:v}}else{const l=(d[c]||[]).filter(x=>x.id!==k||v!==null),x=l.find(x=>x.id===k);if(x)x.x=v;else if(v!==null)l.push({id:k,t:1,d:'2027-01-04',h:'',x:v});d[c]=l}FM.salvaModulo(m,d)}"
    STATO = "()=>{const t=FM.datiModulo('turni'),o={};Object.entries(t.turni||{}).forEach(([k,v])=>o['turni '+k]=v.tipo);(t.eventi||[]).forEach(x=>o['eventi '+x.id]=x.x);(FM.datiModulo('note').voci||[]).forEach(x=>o['voci '+x.id]=x.x);return o}"
    for seme in range(dal, dal + semi):
        caso = random.Random(seme); G.clear(); NOTE_G.clear(); SCRITTE.clear(); chi, err, storia, mosse, fatto = [], [], [], {}, 0
        async def nuovo(nome):
            X, e, rete = await apparecchio(b, nome, icona=True); await X.context.add_init_script(FERMO + f";(()=>{{const d=Date.now.bind(Date),k={caso.choice([0, 0, -90000, 40000, -3000])};Date.now=()=>d()+k}})()"); chi.append(X); err.append(e); storia.append(set()); return X, rete
        R, _ = await nuovo('uno'); await R.goto(MV); await R.wait_for_timeout(500); await R.evaluate("FM.sync()"); await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await finche(R, "()=>!!document.querySelector('[data-qr]')")
        spazio = set()  # le mosse che lo spazio di famiglia conosce
        async def allinea(i):
            nonlocal spazio
            await chi[i].evaluate("FM.sync()"); atteso(await chi[i].evaluate("FM.stato.fase") == 'ok', f'seme {seme}: allineato'); storia[i] |= spazio; spazio = set(storia[i])
        async def muovi(i, solo_mette=False):
            c, k = caso.choice([('turni', f'2027-01-{caso.randint(1, 9):02d}'), ('eventi', f'e{caso.randint(1, 5)}'), ('voci', f'n{caso.randint(1, 5)}')]); n = len(mosse) + 1; v = None if not solo_mette and caso.random() < .3 else f'v{n}'
            mosse[n] = (c + ' ' + k, v, {m for m in storia[i] if mosse[m][0] == c + ' ' + k}); storia[i].add(n); await chi[i].evaluate(MOSSA, ['note' if c == 'voci' else 'turni', c, k, v])
        for _ in range(2): await allinea(0)
        I, _ = await nuovo('due'); await I.goto(await R.evaluate("FM.linkInstallazione('r')")); await finche(I, "()=>!!FM.cfg()&&FM.stato.fase==='ok'")
        for passo in range(passi):
            if passo == passi // 2:  # il terzo: lo spazio di famiglia non gli risponde ancora, e intanto ci si scrive
                T, rete = await nuovo('tre'); await allinea(0); rete['muto'] = await R.evaluate("FM.cfg().gist"); await T.goto(await R.evaluate("FM.linkInstallazione('r')")); await finche(T, "()=>!!FM.cfg()&&FM.stato.fase==='errore'"); fatto = caso.randint(0, 3)
                for _ in range(fatto): await muovi(2, solo_mette=True)
                rete['muto'] = ''; await allinea(2)
            i = caso.randrange(len(chi))
            if caso.random() < .3: await allinea(i)
            else: await muovi(i)
        for _ in range(2):
            for i in range(len(chi)): await allinea(i)
        fine = [await X.evaluate(STATO) for X in chi]; atteso(fine[0] == fine[1] == fine[2], f'seme {seme}: alla fine i tre apparecchi sono uguali: {fine}')
        for voce in {m[0] for m in mosse.values()}:
            sue = {n: m for n, m in mosse.items() if m[0] == voce}; ultime = [n for n in sue if not any(n in m[2] for m in sue.values())]; ora = fine[0].get(voce)
            atteso(ora in [sue[n][1] for n in ultime], f'seme {seme}: «{voce}» vale {ora}, doveva valere {[sue[n][1] for n in ultime]}')
        SCRITTE.clear()
        for i in range(len(chi)): await allinea(i)
        atteso(not SCRITTE, f'seme {seme}: a cose ferme nessuno riscrive: {SCRITTE}'); atteso(not any(err), f'seme {seme}: nessun errore nelle pagine: {err}')
        for X in chi: await X.context.close()

async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); quali = sys.argv[1:2] or ['appena_collegato', 'prima_di_collegarlo', 'senza_rete', 'mentre_parte', 'appuntamento', 'a_caso']
        for q in quali: print('—', q); await globals()[q](b, *map(int, sys.argv[2:]))  # a_caso <quanti> <dal seme> <passi>
        await b.close()
asyncio.run(main())
print('falliti', len(FALLITI))
if FALLITI: sys.exit(1)
