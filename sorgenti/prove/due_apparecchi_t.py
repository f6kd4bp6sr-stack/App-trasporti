import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
"""iPhone e iPad di Marco usati insieme (27/12/2026): quello che si scrive su uno non cancella quello che si è scritto sull'altro. L'iPad aperto su
«Turni» prima che i dati siano arrivati; turni segnati coi tasti veri su tutti e due, uno senza rete; un invio che non parte o resta senza risposta;
due salvataggi nello stesso momento; gli orologi avanti e indietro; un appuntamento spostato; una copia di ripristino rimessa; i dati scritti con la
versione di prima; i telefoni di famiglia, dove non cambia niente. Alla fine i due sono uguali, e a cose ferme nessuno riscrive più lo spazio di famiglia."""
MV = 'http://localhost:8766/muoviti/'
ICONA = "Object.defineProperty(navigator,'standalone',{get:()=>true,configurable:true})"  # aperta dalla schermata Home
SCRITTE = []  # chi scrive nello spazio di famiglia, e quando
FERMO = "(()=>{const st=setTimeout;window.setTimeout=(f,ms,...a)=>ms===600?0:st(f,ms,...a)})()"  # si allinea solo quando lo dice la prova
class SenzaRisposta:
    """la richiesta arriva a GitHub, la risposta si perde per strada"""
    def __init__(self, r): self.request = r.request
    async def fulfill(self, **k): pass
async def apparecchio(b, nome, icona=False, misure={'width': 402, 'height': 874}, fermo=False, orologio=0):
    """un apparecchio con la sua rete: giu = non passa niente; muto = non risponde solo quel gist; ms = risposte lente; porta = le scritture aspettano che si apra;
    invio = il prossimo invio dei dati è «rifiutato» (non arriva) o «senza risposta» (arriva, ma l'app non lo sa)"""
    X, e = await ctx3(b); await X.set_viewport_size(misure); rete = {'giu': False, 'muto': '', 'ms': 0, 'porta': None, 'invio': ''}
    if icona: await X.context.add_init_script(ICONA)
    if fermo: await X.context.add_init_script(FERMO)
    if orologio: await X.context.add_init_script(f"(()=>{{const d=Date.now.bind(Date);Date.now=()=>d()+{orologio}}})()")
    async def strada(route):
        u = route.request.url
        if rete['giu'] or (rete['muto'] and '/gists/' + rete['muto'] in u): return await route.abort()
        if rete['ms']: await asyncio.sleep(rete['ms'] / 1000)
        if route.request.method == 'PATCH':
            if rete['porta']: await rete['porta'].wait()
            invio = '"r.fm"' in route.request.post_data and rete['invio']
            if invio: rete['invio'] = ''
            if invio == 'rifiutato': return await route.abort()
            SCRITTE.append(nome)
            if invio: await gh(SenzaRisposta(route)); return await route.abort()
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
async def iphone(b, **k):
    G.clear(); NOTE_G.clear(); SCRITTE.clear(); R, e, rete = await apparecchio(b, 'iPhone', **k); await R.goto(MV); await R.wait_for_timeout(700)
    await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await finche(R, "()=>!!document.querySelector('[data-qr]')"); await R.wait_for_timeout(300); return R, e, rete
async def ipad(b, R, attendi=True, **k):
    I, e, rete = await apparecchio(b, 'iPad', icona=True, misure={'width': 834, 'height': 1210}, **k)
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
    """l'iPad ha l'icona ma non è ancora collegato: quello che si è già segnato lì si aggiunge ai dati dell'iPhone, non si perde; quello che si è provato e tolto non toglie niente"""
    R, eR, rR = await iphone(b); await pagina(R)
    for g in (8, 9, 15, 17): await segna(R, g)
    await segna(R, 17, ''); await pari(R, giri=1); I, eI, _ = await ipad(b, R, attendi=False); await I.goto(MV); await I.wait_for_timeout(700); await pagina(I); await segna(I, 15, 'riposo'); await segna(I, 16); await segna(I, 17)  # il 17 sull'iPhone era stato tolto prima
    link = await R.evaluate("FM.linkInstallazione('r')"); rR['giu'] = True; await segna(R, 18)  # il 18 è solo sull'iPhone, senza rete: arriva nello spazio dopo l'iPad
    for g in (9, 18): await segna(I, g, 'riposo'); await segna(I, g, '')
    gemello = "FM.nuovoEvento({id:'gemello',k:'cena',q:'2027-01-06T19:00',n:'Cena',per:'tutti'}).t"; nati = [await R.evaluate(gemello), await I.evaluate(gemello)]  # nato uguale su tutti e due, come la cena di Natale che l'app mette da sola
    ev = await I.evaluate("FM.nuovoEvento({k:'impegno',q:'2027-01-10T20:00',n:'Prova',per:'tutti'}).id"); await I.click('#fmMenuBtn'); await I.click('#fmMenuV [data-k=collega]'); await I.fill('#fmRip', link); await I.click('[data-a=ripristina]')
    atteso(await finche(I, "()=>!!FM.cfg()&&FM.stato.fase==='ok'"), 'iPad collegato incollando il collegamento'); rR['giu'] = False; await pari(I, R); t = [await P.evaluate(TURNI) for P in (R, I)]; tutti = '8:lavoro 9:lavoro 15:lavoro 16:lavoro 17:lavoro 18:lavoro'
    atteso(t == [tutti, tutti], f'i turni dell\'iPhone restano come sono, anche dove sull\'iPad se n\'è provato uno e lo si è tolto, e quelli segnati solo sull\'iPad si aggiungono: {t}'); atteso(await R.evaluate("id=>!!FM.eventi().find(e=>e.id===id)", ev), 'lo stesso per un appuntamento scritto sull\'iPad prima di collegarlo')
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

async def invio_a_meta(b):
    """la rete cade mentre si manda: prima che i dati arrivino, oppure appena arrivati, e l'app non lo sa (chiusa subito dopo aver segnato il turno). Quello
    che si era scritto c'è, e quello che si toglie dopo resta tolto"""
    R, eR, rR = await iphone(b, fermo=True); await pagina(R); await segna(R, 3); await pari(R, giri=1); turni = lambda: asyncio.gather(*[P.evaluate(TURNI) for P in (R, I)])
    I, eI, rI = await ipad(b, R, attendi=False, fermo=True); await I.goto(MV); await I.wait_for_timeout(700); await pagina(I); await segna(I, 20); rI['invio'] = 'rifiutato'
    await I.evaluate("c=>FM.collega(c,'r').catch(()=>{})", await R.evaluate("FM.linkInstallazione('r')")); atteso(not rI['invio'] and await I.evaluate(TURNI) == '3:lavoro 20:lavoro', 'iPad appena collegato, col turno che aveva già: il suo primo invio non è partito')
    await segna(R, 8); await pari(R, giri=1); await pari(I, R); t = await turni(); atteso(t == ['3:lavoro 8:lavoro 20:lavoro'] * 2, f'quel turno arriva lo stesso: {t}')
    # l'iPhone ha ricevuto dall'iPad il turno del 15, ma il suo invio non parte; intanto dall'iPad quel turno si toglie
    await segna(I, 15); await pari(I, giri=1); await segna(R, 9); rR['invio'] = 'rifiutato'; await pari(R, giri=1); atteso(not rR['invio'] and '15:lavoro' in await R.evaluate(TURNI), 'il 15 è arrivato sull\'iPhone, il suo invio no')
    await segna(I, 15, ''); await pari(I, giri=1); await pari(R, I); t = await turni(); atteso(t == ['3:lavoro 8:lavoro 9:lavoro 20:lavoro'] * 2, f'invio non partito: il turno tolto resta tolto, quello nuovo c\'è: {t}')
    # l'invio dell'iPhone arriva e la risposta no; il turno appena segnato si toglie dall'iPad, prima che l'iPhone si riallinei
    await segna(R, 10); rR['invio'] = 'senza risposta'; await pari(R, giri=1); await pari(I, giri=1); atteso(await R.evaluate("FM.stato.fase") == 'errore' and '10:lavoro' in await I.evaluate(TURNI), 'l\'iPhone non sa che il suo invio è arrivato, ma l\'iPad l\'ha letto')
    await segna(I, 10, ''); await pari(I, giri=1); await pari(R, I); t = await turni(); atteso(t == ['3:lavoro 8:lavoro 9:lavoro 20:lavoro'] * 2, f'risposta persa: il turno tolto resta tolto: {t}')
    SCRITTE.clear(); await pari(R, I); atteso(not SCRITTE, f'a cose ferme nessuno riscrive: {SCRITTE}'); atteso(not eR and not eI, f'nessun errore nelle pagine: {eR} {eI}'); await R.context.close(); await I.context.close()

async def insieme(b):
    """tutti e due salvano nello stesso momento: hanno letto tutti e due prima che l'altro scrivesse, e chi arriva secondo copre il file del primo senza saperlo"""
    R, eR, rR = await iphone(b, fermo=True); await pagina(R); await segna(R, 2); await segna(R, 3); await pari(R, giri=1); I, eI, rI = await ipad(b, R, fermo=True); await pagina(I)
    for primo, secondo in ((0, 1), (1, 0)):
        coppia = [(R, rR), (I, rI)]; porte = [asyncio.Event(), asyncio.Event()]; rR['porta'], rI['porta'] = porte; g = 8 + primo
        await segna(R, g); await segna(R, 2 + primo, ''); await segna(I, 15 + primo); giri = [asyncio.create_task(P.evaluate("FM.sync()")) for P, _ in coppia]; await R.wait_for_timeout(700)
        for i in (primo, secondo): porte[i].set(); await giri[i]
        ore = lambda: asyncio.gather(*[P.evaluate("FM.mio().modT.turni") for P in (R, I)]); prima = await ore(); rR['porta'] = rI['porta'] = None; await pari(R, I); t = await ore(); atteso(t[0] == t[1] > max(prima), f'il risultato dell\'unione è uno solo, più recente dei due (lo riconosce anche la versione di prima): {prima} {t}')
        t = [await P.evaluate(TURNI) for P in (R, I)]; tutti = ['3:lavoro 8:lavoro 15:lavoro', '8:lavoro 9:lavoro 15:lavoro 16:lavoro'][primo]
        atteso(t == [tutti] * 2, f'scrive per primo l\'{"iPad" if primo else "iPhone"}: ci sono i turni di tutti e due, e quello tolto resta tolto: {t}')
    SCRITTE.clear(); await pari(R, I); atteso(not SCRITTE, f'a cose ferme nessuno riscrive: {SCRITTE}'); atteso(not eR and not eI, f'nessun errore nelle pagine: {eR} {eI}'); await R.context.close(); await I.context.close()

async def prima_volta(b):
    """«Turni» si usa per la prima volta su tutti e due, e ancora non si sono sentiti: i valori di partenza che la pagina scrive da sola non coprono le impostazioni scelte sull'altro"""
    R, eR, rR = await iphone(b, fermo=True); await pari(R, giri=1); I, eI, _ = await ipad(b, R, fermo=True); rR['giu'] = True; await pagina(R); await segna(R, 8)
    await R.evaluate("()=>FM.salvaModulo('turni',Object.assign(JSON.parse(JSON.stringify(FM.datiModulo('turni'))),{imp:{da:'06:00',a:'14:00',p:30},modelli:[{n:'Prova',da:'05:00',a:'13:00'}]}))")
    await pagina(I); await segna(I, 15); await pari(I, giri=1); rR['giu'] = False; await pari(R, I); t = [await P.evaluate("()=>{const d=FM.datiModulo('turni');return [Object.keys(d.turni).map(k=>+k.slice(8)).sort((a,b)=>a-b).join(),d.imp.da,d.modelli.map(x=>x.n).join()].join(' ')}") for P in (R, I)]
    atteso(t == ['8,15 06:00 Prova'] * 2, f'ci sono i turni di tutti e due e le impostazioni scelte: {t}'); SCRITTE.clear(); await pari(R, I); atteso(not SCRITTE, f'a cose ferme nessuno riscrive: {SCRITTE}'); atteso(not eR and not eI, f'nessun errore nelle pagine: {eR} {eI}'); await R.context.close(); await I.context.close()

async def elenchi(b):
    """gli elenchi senza un codice per ogni voce (le partite e le regole di casa di Carte, le barzellette preferite, i contratti) si uniscono lo stesso; una scheda di
    impostazioni (l'orario previsto) no: vale tutta quella salvata per ultima, mai l'inizio di una con la fine dell'altra"""
    R, eR, rR = await iphone(b, fermo=True); metti = "([m,o])=>FM.salvaModulo(m,Object.assign(JSON.parse(JSON.stringify(FM.datiModulo(m))),o))"; partita = lambda t: {'t': 1766000000000 + t, 'm': 'prova', 'g': ['uno', 'due'], 'v': 'uno'}
    async def scrivi(P, n):
        d = {m: await P.evaluate("m=>FM.datiModulo(m)", m) for m in ('carte', 'barzellette', 'turni')}
        await P.evaluate(metti, ['carte', {'storico': [partita(n)] + d['carte'].get('storico', []), 'regole': d['carte'].get('regole', []) + [f'regola {n}']}]); await P.evaluate(metti, ['barzellette', {'pref': d['barzellette'].get('pref', []) + [f'k{n}']}])
        await P.evaluate(metti, ['turni', {'contratti': d['turni'].get('contratti', []) + [{'dal': f'2027-0{n}-01', 'paga': 9}]}])
    LEGGI = "()=>{const c=FM.datiModulo('carte'),t=FM.datiModulo('turni');return {storico:c.storico.map(x=>x.t%100).join(),regole:c.regole.map(x=>x.slice(7)).sort().join(),pref:FM.datiModulo('barzellette').pref.map(x=>x.slice(1)).sort().join(),contratti:t.contratti.map(x=>+x.dal.slice(5,7)).sort().join()}}"
    await scrivi(R, 1); await R.evaluate(metti, ['turni', {'imp': {'da': '09:00', 'a': '18:00', 'p': 60}}]); await pari(R, giri=1); I, eI, rI = await ipad(b, R, fermo=True)
    rR['giu'] = True; await scrivi(R, 2); await R.evaluate(metti, ['turni', {'imp': {'da': '06:00', 'a': '14:00', 'p': 60}}]); await scrivi(I, 3); await I.evaluate(metti, ['turni', {'imp': {'da': '14:00', 'a': '18:00', 'p': 60}}]); await pari(I, giri=1); rR['giu'] = False; await pari(R, I)
    t = [await P.evaluate(LEGGI) for P in (R, I)]; atteso(t == [{'storico': '3,2,1', 'regole': '1,2,3', 'pref': '1,2,3', 'contratti': '1,2,3'}] * 2, f'ci sono le voci di tutti e due, e le partite restano dalla più recente: {t}')
    t = [await P.evaluate("(({da,a})=>da+'–'+a)(FM.datiModulo('turni').imp)") for P in (R, I)]; atteso(t == ['14:00–18:00'] * 2, f'l\'orario previsto è quello salvato per ultimo, per intero: {t}')
    await I.evaluate(metti, ['carte', {'regole': ['regola 2']}]); await R.evaluate(metti, ['barzellette', {'pref': ['k3']}]); await pari(I, R); t = [await P.evaluate(LEGGI) for P in (R, I)]; atteso([x['regole'] + ' ' + x['pref'] for x in t] == ['2 3'] * 2, f'e quello che si toglie si toglie su tutti e due: {t}')
    # un doppione che va e viene: alla fine l'elenco è quello che si vede
    for v in (['k2', 'k3', 'k3'], ['k3', 'k3', 'k4'], ['k3', 'k4'], ['k3', 'k4', 'k5']): await R.evaluate(metti, ['barzellette', {'pref': v}])
    # i modelli dei turni valgono per intero: tolti tutti, l'elenco resta vuoto (non sparisce) anche dopo altre modifiche su tutti e due
    for P, v in ((R, [{'n': 'Mattina', 'da': '06:00'}]), (R, [{'n': 'Mattina', 'da': '07:00'}]), (I, [])): await P.evaluate(metti, ['turni', {'modelli': v}]); await pari(P, R, I)
    await R.evaluate(metti, ['turni', {'imp': {'da': '05:00', 'a': '13:00', 'p': 0}}]); await I.evaluate(metti, ['turni', {'chiesto': 2}]); await pari(R, I, R)
    t = [await P.evaluate("JSON.stringify([FM.datiModulo('turni').modelli,FM.datiModulo('turni').imp.da,FM.datiModulo('turni').chiesto])") for P in (R, I)]; atteso(t == ['[[],"05:00",2]'] * 2, f'modelli tolti tutti: {t}')
    # una regola scritta due volte su uno, e una nuova sull'altro: ci sono tutte
    await R.evaluate(metti, ['carte', {'regole': ['regola 2', 'regola 4', 'regola 4']}]); await I.evaluate(metti, ['carte', {'regole': ['regola 2', 'regola 5']}]); await pari(R, I, R); t = [(await P.evaluate(LEGGI))['regole'] for P in (R, I)]; atteso(t == ['2,4,4,5'] * 2, f'una regola scritta due volte non fa perdere quella nuova dell\'altro: {t}')
    # l'ordine è quello dell'ultimo salvataggio, e gli elenchi con un codice restano dalla voce più vecchia, come li tengono i moduli
    nota = lambda *n: {'voci': [{'id': f'n{i}', 't': i, 'x': str(i)} for i in n]}; await R.evaluate(metti, ['calcio', {'squadre': ['1', '2', '3'], 'tifo': '1'}]); await R.evaluate(metti, ['note', nota(1, 2)]); await pari(R, I)
    await I.evaluate(metti, ['calcio', {'tifo': '2'}]); await I.evaluate(metti, ['note', nota(1, 2, 3)]); await R.evaluate(metti, ['calcio', {'squadre': ['3', '1', '2']}]); await R.evaluate(metti, ['note', nota(1, 2, 4)]); await pari(I, R)
    t = [await P.evaluate("()=>[FM.datiModulo('barzellette').pref.join(),FM.datiModulo('calcio').squadre.join(),FM.datiModulo('calcio').tifo,FM.datiModulo('note').voci.map(x=>x.id).join()].join(' ')") for P in (R, I)]; atteso(t == ['k3,k4,k5 3,1,2 2 n1,n2,n4,n3'] * 2, f'elenchi interi e in ordine: {t}')
    SCRITTE.clear(); await pari(R, I); atteso(not SCRITTE, f'a cose ferme nessuno riscrive: {SCRITTE}'); atteso(not eR and not eI, f'nessun errore nelle pagine: {eR} {eI}'); await R.context.close(); await I.context.close()

async def di_prima(b):
    """dati scritti con la versione di prima, senza l'ora delle singole voci (da nessuna parte, oppure con un turno già segnato con la versione nuova): unendoli non se ne perde
    nessuna, e di un giorno segnato su tutti e due vale l'ultimo salvataggio"""
    R, eR, rR = await iphone(b, fermo=True); await pagina(R); prima = "([g,t])=>{const m=FM.mio();m.mod.turni.turni[FM.iso(new Date()).slice(0,8)+g]={tipo:t};delete m.modK;m.modT.turni=Math.max(Date.now(),m.modT.turni+1)}"
    await R.evaluate(prima, ['03', 'lavoro']); await pari(R, giri=1); I, eI, _ = await ipad(b, R, fermo=True); await pagina(I); rR['giu'] = True
    for P, v in ((R, ['09', 'lavoro']), (R, ['20', 'lavoro']), (I, ['20', 'riposo']), (I, ['21', 'lavoro'])): await P.evaluate(prima, v); await P.wait_for_timeout(5)
    await pari(I, giri=1); rR['giu'] = False; await pari(R, I); t = [await P.evaluate(TURNI) for P in (R, I)]; atteso(t == ['3:lavoro 9:lavoro 20:riposo 21:lavoro'] * 2, f'segnati tutti con la versione di prima: ci sono tutti: {t}')
    rR['giu'] = True; await R.evaluate(prima, ['10', 'lavoro']); await R.wait_for_timeout(5); await segna(I, 15); await pari(I, giri=1); rR['giu'] = False; await pari(R, I)
    t = [await P.evaluate(TURNI) for P in (R, I)]; atteso(t == ['3:lavoro 9:lavoro 10:lavoro 15:lavoro 20:riposo 21:lavoro'] * 2, f'uno di prima e uno di adesso: ci sono tutti e due: {t}')
    SCRITTE.clear(); await pari(R, I); atteso(not SCRITTE, f'a cose ferme nessuno riscrive: {SCRITTE}'); atteso(not eR and not eI, f'nessun errore nelle pagine: {eR} {eI}'); await R.context.close(); await I.context.close()

async def orologi(b):
    """l'orologio dell'iPad non è giusto: avanti di dieci minuti, oppure indietro di un minuto e mezzo. Di un appuntamento, un nome, una risposta, un turno, il profilo, una richiesta e
    un modulo acceso o spento, un messaggio corretto, con la sua reazione e fissato in alto, un voto e la scelta di un sondaggio, vale lo stesso quello che si fa dopo, su qualunque dei due
    si faccia, e nessuno dei due continua a riscrivere: neanche quando l'orologio si è appena corretto e la stessa cosa si cambia su tutti e due"""
    FAI = """([n,q])=>{const e=FM.eventi().find(x=>x.id==='prova'),o={k:'cena',q:'2027-01-10T'+q,n:n,per:'tutti'};if(e)FM.modificaEvento('prova',o);else FM.nuovoEvento(Object.assign({id:'prova'},o));
      FM.impostaNome('b',n);FM.rispondiCena('prova','si',n);FM.profilo({nome:n});FM.rispondi('q1','fatta',n);const d=JSON.parse(JSON.stringify(FM.datiModulo('turni')));d.turni={'2027-01-10':{tipo:n}};FM.salvaModulo('turni',d);document.querySelector('[data-mod=lista][data-per=a]').click();
      const g=FM.mio(),di=q=>g.msgs.find(x=>(x.sd||{}).q===q),m=di(),su=Object.values(g.fiss||{}).some(x=>x.id);if(!m){FM.invia(n);FM.sondaggio('voto',['a','b']);return FM.sondaggio('scelta',['a','b'])}
      const s=di('scelta').id;FM.modificaMsg(m.id,n);FM.reagisci(m.id,'👍');FM.vota(di('voto').id,0);FM.decidi(s,(g.decisi[s]||{}).i===0?1:0);FM.fissa(su?'':m.id)}"""
    VEDI = "()=>{const e=FM.eventi().find(x=>x.id==='prova'),m=FM.mio(),di=q=>m.msgs.find(x=>(x.sd||{}).q===q)||{};return {evento:e.n+' '+e.q.slice(11),nome:FM.nome('b'),risposta:m.rsvp.prova.p,profilo:m.prof.nome,richiesta:m.ris.q1.r,turno:FM.datiModulo('turni').turni['2027-01-10'].tipo,modulo:FM.moduliAttivi('a').includes('lista'),messaggio:di().x,reazione:!!(m.reaz[di().id]||{}).e,fissato:Object.values(m.fiss||{}).some(x=>x.id),voto:(m.voti[di('voto').id]||{}).i===0,scelta:(m.decisi[di('scelta').id]||{i:-1}).i}}"
    for quanto, dice in ((600000, 'avanti di dieci minuti'), (-90000, 'indietro di un minuto e mezzo')):
        R, eR, _ = await iphone(b, fermo=True); await R.evaluate("FM.assegnaModuli('b',['messaggi'])"); I, eI, _ = await ipad(b, R, fermo=True, orologio=quanto)
        for P in (R, I): await P.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"); await P.click('#fmMenuBtn'); await P.click('#fmMenuV [data-k=ampliamenti]'); await P.wait_for_selector('[data-mod=lista][data-per=a]')
        for i, (P, n, q) in enumerate(((R, 'uno', '19:00'), (I, 'due', '20:00'), (R, 'tre', '21:00'), (I, 'quattro', '22:00'))):
            await P.evaluate(FAI, [n, q]); await pari(P, R, I); voluto = {'evento': n + ' ' + q, 'nome': n, 'risposta': n, 'profilo': n, 'richiesta': n, 'turno': n, 'modulo': i % 2 == 0, 'messaggio': n, 'reazione': i % 2 == 1, 'fissato': i % 2 == 1, 'voto': i % 2 == 1, 'scelta': (-1, 0, 1, 0)[i]}
            for X, chi in ((R, 'iPhone'), (I, 'iPad')): t = await X.evaluate(VEDI); atteso(t == voluto, f'orologio dell\'iPad {dice}: sull\'{chi} vale l\'ultima modifica, la n. {i + 1}; restano indietro: { {k: v for k, v in t.items() if v != voluto[k]} }')
        # la stessa cosa segnata su tutti e due senza essersi sentiti, prima sull'iPad e poi sull'iPhone; poi la si cambia sull'iPad: vale il cambio
        giorno = "t=>{const d=JSON.parse(JSON.stringify(FM.datiModulo('turni')));d.turni['2027-01-11']={tipo:t};FM.salvaModulo('turni',d)}"; await I.evaluate(giorno, 'lavoro'); await R.evaluate(giorno, 'lavoro'); await pari(I, R, I, giri=1); await I.evaluate(giorno, 'ferie'); await pari(I, R)
        t = [await P.evaluate("FM.datiModulo('turni').turni['2027-01-11'].tipo") for P in (R, I)]; atteso(t == ['ferie'] * 2, f'orologio dell\'iPad {dice}: segnato uguale su tutti e due e poi cambiato sull\'iPad, vale il cambio: {t}')
        squadre = "v=>FM.salvaModulo('calcio',{squadre:v})"; await R.evaluate(squadre, ['1', '2', '3']); await pari(R, I); await I.evaluate(squadre, ['3', '1', '2']); await pari(I, R)
        t = [await P.evaluate("FM.datiModulo('calcio').squadre.join()") for P in (R, I)]; atteso(t == ['3,1,2'] * 2, f'orologio dell\'iPad {dice}: cambiato solo l\'ordine di un elenco, vale quello dell\'iPad: {t}')
        # l'orologio dell'iPad si corregge, e la stessa cosa si cambia su tutti e due prima che si siano sentiti
        await I.evaluate("q=>{const d=Date.now;Date.now=()=>d()-q}", quanto); await R.evaluate(FAI, ['cinque', '17:00']); await I.evaluate(FAI, ['sei', '18:00']); await pari(R, I); t = [await P.evaluate(VEDI) for P in (R, I)]
        atteso(t[0] == t[1], f'orologio dell\'iPad {dice}, poi corretto: cambiato su tutti e due, i due dicono la stessa cosa: { {k: [t[0][k], t[1][k]] for k in t[0] if t[0][k] != t[1][k]} }')
        SCRITTE.clear(); await pari(R, I, giri=3); atteso(not SCRITTE, f'orologio dell\'iPad {dice}: a cose ferme nessuno riscrive: {SCRITTE}'); atteso(not eR and not eI, f'nessun errore nelle pagine: {eR} {eI}'); await R.context.close(); await I.context.close()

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
    await I.evaluate("FM.impostaNome('c','Carlo')"); await pari(I, giri=1); await R.evaluate(sposta, [ev, '18:00', 'Per ultima']); await pari(R, I, M); t = [await P.evaluate(leggi, ev) for P in (R, I, M)]; atteso(t == ['18:00 Per ultima'] * 3, f'spostato mentre sull\'iPad si era fatto altro: vale dappertutto: {t}')
    molte = "p=>{for(let i=0;i<500;i++)FM.mio().via.push(p+i);FM.impostaNome('c',p)}"; await R.evaluate(molte, 'a'); await I.evaluate(molte, 'b'); await pari(R, I)
    SCRITTE.clear(); await pari(R, I, giri=3); atteso(not SCRITTE, f'a cose ferme nessuno riscrive lo spazio di famiglia, neanche dopo centinaia di cancellazioni: {SCRITTE}'); atteso(not eR and not eI and not eM, f'nessun errore nelle pagine: {eR} {eI} {eM}')

async def in_famiglia(b):
    """i telefoni di famiglia restano com'erano: le ore voce per voce stanno solo nel file di Regia, e lì un modulo vale come l'ha salvato l'ultima volta"""
    R, eR, _ = await iphone(b); await pagina(R); await segna(R, 8); M, eM = await entra(b, R, 'b'); scrivi = "v=>FM.salvaModulo('note',{voci:v.map(id=>({id,t:1,x:id}))})"; await M.evaluate(scrivi, ['uno', 'due']); await pari(M, R)
    await M.evaluate(scrivi, ['due', 'tre']); await pari(M, R, M); t = await M.evaluate("()=>[!!FM.tutti().r.at,!!FM.mio().modK,!!FM.tutti().r.modK]"); atteso(t == [True, False, False] and await R.evaluate("()=>!!FM.mio().modK.turni&&!FM.tutti().b.modK"), f'le ore delle voci non arrivano ai telefoni di famiglia e non ne partono: {t}')
    t = [await R.evaluate("FM.tutti().b.mod.note.voci.map(x=>x.id).join()"), await M.evaluate("FM.mio().mod.note.voci.map(x=>x.id).join()")]; atteso(t == ['due,tre'] * 2, f'le note sono quelle dell\'ultimo salvataggio: {t}')
    # una copia di ripristino di prima rimessa su quel telefono: valgono i dati più nuovi, che sono nello spazio di famiglia, e non tornano quelli tolti
    vecchio = await M.evaluate("()=>{const m=JSON.parse(localStorage.getItem('fm-b-mio'));return JSON.stringify(Object.assign(m,{at:m.at-9e5,mod:{note:{voci:[{id:'uno',t:1,x:'uno'}]}},modT:{note:m.modT.note-9e5}}))}")
    await M.evaluate("v=>localStorage.setItem('fm-b-mio',v)", vecchio); await M.reload(); await M.wait_for_timeout(700); await pari(M, R); t = [await R.evaluate("FM.tutti().b.mod.note.voci.map(x=>x.id).join()"), await M.evaluate("FM.mio().mod.note.voci.map(x=>x.id).join()")]
    atteso(t == ['due,tre'] * 2, f'telefono di famiglia tornato indietro: si riprende l\'ultimo salvataggio, per intero: {t}'); SCRITTE.clear(); await pari(R, M); atteso(not SCRITTE, f'a cose ferme nessuno riscrive: {SCRITTE}'); atteso(not eR and not eM, f'nessun errore nelle pagine: {eR} {eM}'); await R.context.close(); await M.context.close()

async def a_caso(b, semi=6, dal=1, passi=45):
    """mosse a caso su due apparecchi, e su un terzo collegato a metà strada: turni, impegni e note messi, cambiati e tolti, ognuno allineato quando capita, con gli orologi
    sfasati, gli invii che ogni tanto non partono o restano senza risposta, le app chiuse e riaperte. Di ogni voce si tiene la storia: alla fine vale l'ultima mossa di chi aveva visto le altre; se due non si erano viste, una delle due. Mai una terza cosa"""
    import random
    MOSSA = "([m,c,k,v])=>{const d=JSON.parse(JSON.stringify(FM.datiModulo(m)));if(c==='turni'){d.turni=d.turni||{};if(v===null)delete d.turni[k];else d.turni[k]={tipo:v}}else{const l=(d[c]||[]).filter(x=>x.id!==k||v!==null),x=l.find(x=>x.id===k);if(x)x.x=v;else if(v!==null)l.push({id:k,t:1,d:'2027-01-04',h:'',x:v});d[c]=l}FM.salvaModulo(m,d)}"
    STATO = "()=>{const t=FM.datiModulo('turni'),o={};Object.entries(t.turni||{}).forEach(([k,v])=>o['turni '+k]=v.tipo);(t.eventi||[]).forEach(x=>o['eventi '+x.id]=x.x);(FM.datiModulo('note').voci||[]).forEach(x=>o['voci '+x.id]=x.x);return o}"
    for seme in range(dal, dal + semi):
        caso = random.Random(seme); G.clear(); NOTE_G.clear(); SCRITTE.clear(); chi, err, storia, reti, mosse, fatto = [], [], [], [], {}, 0
        async def nuovo(nome):
            X, e, rete = await apparecchio(b, nome, icona=True, fermo=True, orologio=caso.choice([0, 0, -90000, 40000, -3000, 1200000])); chi.append(X); err.append(e); storia.append(set()); reti.append(rete); return X, rete
        R, _ = await nuovo('uno'); await R.goto(MV); await R.wait_for_timeout(500); await R.evaluate("FM.sync()"); await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await finche(R, "()=>!!document.querySelector('[data-qr]')")
        spazio = set()  # le mosse che lo spazio di famiglia conosce
        async def allinea(i, guai=False):
            nonlocal spazio
            if guai and caso.random() < .1: await chi[i].reload(); await chi[i].wait_for_timeout(300)
            invio = reti[i]['invio'] = caso.choice(['rifiutato', 'senza risposta']) if guai and caso.random() < .3 else ''; await chi[i].evaluate("FM.sync()"); partito = reti[i]['invio'] == invio; reti[i]['invio'] = ''
            atteso(await chi[i].evaluate("FM.stato.fase") == ('ok' if partito else 'errore'), f'seme {seme}: allineato'); storia[i] |= spazio
            if partito or invio != 'rifiutato': spazio = set(storia[i])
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
            if caso.random() < .3: await allinea(i, guai=True)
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
        b = await pw.chromium.launch(); quali = sys.argv[1:2] or ['appena_collegato', 'prima_di_collegarlo', 'senza_rete', 'mentre_parte', 'invio_a_meta', 'insieme', 'prima_volta', 'elenchi', 'di_prima', 'orologi', 'appuntamento', 'in_famiglia', 'a_caso']
        for q in quali: print('—', q); await globals()[q](b, *map(int, sys.argv[2:]))  # a_caso <quanti> <dal seme> <passi>
        await b.close()
asyncio.run(main())
print('falliti', len(FALLITI))
if FALLITI: sys.exit(1)
