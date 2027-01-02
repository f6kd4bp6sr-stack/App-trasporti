import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'leggibile.py'), encoding='utf-8').read())
import base64
"""iPhone e iPad di Marco, tutti e due con Regia (27/12/2026): il collegamento che non riesce fino in fondo, il telefono nuovo di un familiare da
accettare, lo spazio rinnovato (con la chiave GitHub di prima o con una nuova). L'iPad non decide mai da solo al posto di Marco."""
MV = 'http://localhost:8766/muoviti/'
ICONA = "Object.defineProperty(navigator,'standalone',{get:()=>true,configurable:true})"  # aperta dalla schermata Home
MORTE = set()  # chiavi GitHub rigenerate: non valgono più
TOLTI = []  # le cancellazioni chieste a GitHub
DOPO = []  # [(che cosa si cerca in un invio, che cosa succede appena è arrivato e prima della risposta)]: una volta sola
class Trattieni:
    """la richiesta arriva a GitHub, la risposta si dà dopo"""
    def __init__(self, r): self.request = r.request
    async def fulfill(self, **k): self.risposta = k
async def apparecchio(b, icona=False, misure={'width': 402, 'height': 874}):
    X, e = await ctx3(b); await X.set_viewport_size(misure); rete = {'muto': '', 'risposta': 0}
    if icona: await X.context.add_init_script(ICONA)
    async def strada(route):
        if (route.request.headers.get('authorization') or '').replace('Bearer ', '') in MORTE: return await route.fulfill(status=401, json={'message': 'Bad credentials'})
        if rete['muto'] and '/gists/' + rete['muto'] in route.request.url: return await (route.fulfill(status=rete['risposta'], json={}) if rete['risposta'] else route.abort())
        if rete.get('non_crea') and route.request.method == 'POST': return await route.fulfill(status=403, json={'message': 'Resource not accessible by personal access token'})
        if route.request.method == 'DELETE': TOLTI.append(route.request.url)
        if DOPO and DOPO[0][0] in (route.request.post_data or ''): t = Trattieni(route); await gh(t); await DOPO.pop(0)[1](); return await route.fulfill(**t.risposta)
        await gh(route)
    await X.context.route('https://api.github.com/**', strada); return X, e, rete
def dentro(link):
    s = link.split('FM2:')[1]; return json.loads(base64.urlsafe_b64decode(s + '=' * (-len(s) % 4)).decode())
async def finche(P, js, ms=6000):
    try: await P.wait_for_function(js, timeout=ms); return True
    except Exception: return False
async def pari(*quali, giri=2):
    for _ in range(giri):
        for P in quali: await P.evaluate("FM.sync()"); await P.wait_for_timeout(300)
testo = lambda P: P.inner_text('#fmCorpo')
async def collegamenti(P):
    await P.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)"); await P.click('#fmMenuBtn'); await P.click('#fmMenuV [data-k=collega]'); await P.wait_for_timeout(400)
async def iphone(b):
    G.clear(); NOTE_G.clear(); MORTE.clear(); R, e, _ = await apparecchio(b); await R.goto(MV); await R.wait_for_timeout(700); await collegamenti(R)
    await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await finche(R, "()=>!!document.querySelector('[data-qr]')"); await R.evaluate("FM.impostaNome('b','Bice');FM.impostaNome('c','Carlo')"); await R.wait_for_timeout(300); return R, e
async def ipad(b, R):
    I, e, _ = await apparecchio(b, icona=True, misure={'width': 834, 'height': 1210}); await I.goto(await R.evaluate("FM.linkInstallazione('r')")); await finche(I, "()=>!!FM.cfg()&&FM.stato.fase==='ok'"); await I.wait_for_timeout(500); return I, e
async def rinnova(R, chiave):
    g0 = await R.evaluate("FM.cfg().gist"); await collegamenti(R); await R.evaluate("t=>{window.prompt=()=>t}", chiave); await R.evaluate("document.querySelector('[data-a=rinnova]').click()")
    await finche(R, "()=>FM.cfg().gist!==" + repr(g0) + "&&FM.stato.fase==='ok'", 9000); await R.wait_for_timeout(700); atteso(await R.evaluate("FM.cfg().gist") != g0, 'spazio rinnovato dall\'iPhone')
CHIAVI = "()=>Object.keys(FM.mio().chiavi).sort().join()"; NUOVE = "()=>Object.keys(FM.stato.nuoveChiavi).join()"

async def appena_creato(b):
    """lo spazio si crea (o si rinnova) ma la prima lettura non riesce, e si fa subito il collegamento per l'iPad: i due si riconoscono lo stesso, ognuno riceve i dati
    dell'altro, un turno provato e tolto sull'iPad prima di collegarlo (anche dopo aver tentato di crearci uno spazio) non toglie quello vero, e le chiavi dei familiari che valevano nello spazio di prima non passano in quello nuovo"""
    segna = "t=>{const d=JSON.parse(JSON.stringify(FM.datiModulo('turni')));d.turni=t?{'2027-01-08':{tipo:t}}:{};FM.salvaModulo('turni',d)}"
    G.clear(); NOTE_G.clear(); MORTE.clear(); R, eR, rete = await apparecchio(b); await R.goto(MV); await R.wait_for_timeout(700); await R.evaluate(segna, 'lavoro'); await collegamenti(R); rete['muto'] = 'g%d' % (N[0] + 1)
    await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); atteso(await finche(R, "()=>!!FM.cfg()&&FM.stato.fase==='errore'"), 'spazio creato, prima lettura non riuscita'); rete['muto'] = ''; link = await R.evaluate("FM.linkInstallazione('r')")
    I, eI, reteI = await apparecchio(b, icona=True, misure={'width': 834, 'height': 1210}); await I.goto(MV); await I.wait_for_timeout(700); await collegamenti(I); reteI['non_crea'] = True
    await I.fill('#fmTok', 'ghp_test'); await I.click('[data-a=crea]'); await I.wait_for_timeout(500); atteso(await I.evaluate("!FM.cfg()&&!FM.mio().at"), 'spazio non creato: l\'iPad resta mai collegato'); reteI['non_crea'] = False; await I.evaluate(segna, 'riposo'); await I.evaluate(segna, ''); await I.goto('about:blank')
    await I.goto(link); atteso(await finche(I, "()=>!!FM.cfg()&&FM.stato.fase==='ok'"), 'iPad collegato'); await I.wait_for_timeout(500)
    await R.evaluate("FM.impostaNome('b','Bice')"); await pari(R, I); await I.evaluate("FM.impostaNome('c','Carlo')"); await pari(I, R); t = [await P.evaluate("FM.nome('b')+' '+FM.nome('c')+' '+Object.keys(FM.stato.scartati).join()") for P in (R, I)]
    atteso(t == ['Bice Carlo '] * 2, f'nessuno dei due scarta i dati dell\'altro: {t}')
    t = [await P.evaluate("((FM.datiModulo('turni').turni||{})['2027-01-08']||{}).tipo") for P in (R, I)]; atteso(t == ['lavoro'] * 2, f'il turno dell\'iPhone c\'è su tutti e due: {t}')
    M, eM = await entra(b, R, 'b'); await pari(R, I); atteso(await I.evaluate(CHIAVI) == 'b', 'un familiare è collegato'); await collegamenti(R); rete['muto'] = 'g%d' % (N[0] + 1); await R.evaluate("()=>{window.prompt=()=>'ghp_test';document.querySelector('[data-a=rinnova]').click()}")
    atteso(await finche(R, f"()=>FM.cfg().gist==='{rete['muto']}'&&FM.stato.fase==='errore'"), 'spazio rinnovato, prima lettura non riuscita'); rete['muto'] = ''; link = await R.evaluate("FM.linkInstallazione('r')"); await I.evaluate("c=>FM.collega(c,'r')", link)
    await pari(I, giri=1); t = [await P.evaluate(CHIAVI) + '|' + await P.evaluate("mvDaRicollegare().join()") for P in (I, R)]; atteso(t == ['|b'] * 2, f'nello spazio nuovo non c\'è la chiave di prima: quel familiare è da ricollegare, su tutti e due: {t}')
    atteso(not eR and not eI and not eM, f'nessun errore nelle pagine: {eR} {eI} {eM}'); await R.context.close(); await I.context.close(); await M.context.close()

async def a_meta(b):
    """l'invito si apre ma lo spazio di famiglia non risponde: non dice che è collegata né «Non riuscito» (si collega da sola appena torna), e l'invito non deve restare buono per qualcun altro"""
    R, eR = await iphone(b); gs = await R.evaluate("FM.cfg().gist")
    for caso, risposta, dice in (('rete caduta', 0, 'Manca la rete: appena torna mi collego da sola'), ('GitHub in errore', 500, 'GitHub non risponde (errore 500): tra poco riprovo da sola'), ('rete tornata da sola', 0, 'Manca la rete: appena torna mi collego da sola')):
        link = await R.evaluate("FM.linkInstallazione('r')"); g = dentro(link)['g']; I, eI, rete = await apparecchio(b, icona=True, misure={'width': 834, 'height': 1210}); rete.update(muto=gs, risposta=risposta)
        await I.goto(link); await finche(I, "()=>/Non riuscito|da sola|è collegata/.test(document.querySelector('#fmCorpo').innerText)"); t = await testo(I)
        atteso('è collegata' not in t and 'Non riuscito' not in t and dice in t, f'{caso}: non dice che è collegata, dice che cosa manca: {t[:260]}')
        await I.click('#fmCorpo [data-a=riprova]', timeout=2000); await I.wait_for_timeout(900); t = await testo(I); atteso('è collegata' not in t and 'Non riuscito' not in t and dice in t, f'{caso}: riprovando senza che sia tornata, lo stesso: {t[:200]}')
        rete['muto'] = ''
        if risposta: await I.click('#fmCorpo [data-a=riprova]', timeout=2000)
        elif caso == 'rete tornata da sola': await I.evaluate("dispatchEvent(new Event('online'))"); atteso(await finche(I, "()=>/è collegata/.test(document.querySelector('#fmCorpo').innerText)"), f'{caso}: la pagina lo dice da sé, senza toccare niente: {(await testo(I))[:160]}')
        else: await I.goto('about:blank'); await I.goto(link)  # riaperta dall'icona, che ha ancora l'invito
        atteso(await finche(I, "()=>!!FM.cfg()&&FM.stato.fase==='ok'&&FM.nome('b')==='Bice'"), f'{caso}: quando torna si collega'); await I.wait_for_timeout(600); t = await testo(I)
        atteso(g not in G, f'{caso}: l\'invito usato si cancella anche se il primo tentativo si era fermato a metà'); atteso('#' not in I.url and 'Non riuscito' not in t and dice not in t, f'{caso}: indirizzo pulito e nessun errore rimasto: {I.url} {t[:120]}')
        atteso(not eI, f'nessun errore nelle pagine: {eI}'); await I.context.close()
    # lo stesso per un familiare: invito letto, spazio che non risponde, poi la rete torna
    link = await R.evaluate("FM.linkInstallazione('b')"); g = dentro(link)['g']; F, eF, rete = await apparecchio(b); rete['muto'] = gs; await F.goto('http://localhost:8766/family/b/'); await F.wait_for_timeout(700)
    await F.evaluate("c=>FM.collega(c,'b').catch(()=>{})", link); atteso(await F.evaluate("FM.stato.fase") == 'errore' and g in G, 'un familiare con lo spazio che non risponde: l\'invito resta'); rete['muto'] = ''
    await pari(F); atteso(await F.evaluate("FM.stato.fase") == 'ok' and g not in G, 'e si cancella appena la sincronizzazione riesce')
    # intanto Marco ne ha fatto un altro, e quello di prima non c'è già più: non si continua a chiederlo a GitHub
    link = await R.evaluate("FM.linkInstallazione('c')"); C, eC, rete = await apparecchio(b); rete['muto'] = gs; await C.goto('http://localhost:8766/family/c/'); await C.wait_for_timeout(700); await C.evaluate("c=>FM.collega(c,'c').catch(()=>{})", link); await R.evaluate("FM.linkInstallazione('c')")
    rete['muto'] = ''; await pari(C); TOLTI.clear(); await pari(C); atteso(await C.evaluate("FM.stato.fase") == 'ok' and not TOLTI, f'invito già tolto da Regia: collegato, e non ci riprova a ogni giro: {TOLTI}')
    atteso(not eR and not eF and not eC, f'nessun errore nelle pagine: {eR} {eF} {eC}')
    for P in (R, F, C): await P.context.close()

async def da_accettare(b):
    """il telefono nuovo di un familiare aspetta che Marco lo accetti: collegare l'iPad non lo accetta al posto suo"""
    R, eR = await iphone(b); M, eM = await entra(b, R, 'b'); await pari(R); buona = await R.evaluate("FM.mio().chiavi.b")
    N, eN = await entra(b, R, 'b'); await N.evaluate("FM.profilo({nome:'Altro telefono'})"); await pari(N, R); atteso(await R.evaluate(NUOVE) == 'b' and await R.evaluate("FM.nome('b')") == 'Bice', 'sull\'iPhone il telefono nuovo è da accettare')
    I, eI = await ipad(b, R); await pari(I, R)
    for nome, P in (('iPad', I), ('iPhone', R)):
        atteso(await P.evaluate("FM.mio().chiavi.b") == buona and await P.evaluate("FM.nome('b')") == 'Bice', f'{nome}: vale ancora la chiave accettata da Marco, e il nome di prima: {await P.evaluate("FM.nome(\'b\')")}'); atteso(await P.evaluate(NUOVE) == 'b', f'{nome}: c\'è da accettare il telefono nuovo')
    # Marco accetta dall'iPhone: l'avviso se ne va anche dall'iPad, senza riaprirlo. Il telefono di prima ha scritto fino all'ultimo, e un suo invio arriva anche dopo: l'iPad non propone di riprenderlo
    await collegamenti(I); atteso(await I.locator('[data-accchiave=b]').count() == 1, 'l\'avviso si vede anche sull\'iPad'); await collegamenti(R); await M.evaluate("FM.profilo({nome:'Di prima'});FM.sync()"); await pari(R, giri=1); atteso(await R.evaluate(NUOVE) == 'b' and await R.locator('[data-accchiave=b]').count() == 1, 'il telefono di prima scrive ancora: quello nuovo resta da accettare'); sp = G[await R.evaluate("FM.cfg().gist")]; tardi = {f: sp[f] for f in ('b.fm', 'b.sig', 'b.pub')}
    await R.click('[data-accchiave=b]'); await R.wait_for_timeout(700)
    for quando in ('subito prima', 'dopo'):
        await pari(I, giri=1); atteso(await I.evaluate(NUOVE) == '' and await I.locator('[data-accchiave=b]').count() == 0, f'accettato sull\'iPhone: sull\'iPad non c\'è niente da accettare, neanche il telefono di prima che ha scritto {quando}: «{await I.evaluate(NUOVE)}»')
        await N.evaluate("n=>FM.profilo({nome:n})", quando); await pari(N, R, I); t = [await P.evaluate("FM.nome('b')") for P in (R, I)]; atteso(t == [quando] * 2, f'quello che scrive il telefono nuovo vale anche sull\'iPad: {t}'); sp.update(tardi)
    await pari(N, R, I)
    # «Riparti da zero» sull'iPhone: l'iPad non rimette la chiave di prima, neanche se il telefono di prima scrive ancora una volta, prima di saperlo; e il telefono nuovo entra senza chiedere niente
    await N.evaluate("FM.profilo({nome:'Tardi'})"); DOPO.append(('"b.fm":null', lambda: N.evaluate("FM.sync()")))
    await collegamenti(R); await R.evaluate("document.querySelector('[data-azzera=b]').click()"); await finche(R, "()=>/Fatto/.test((document.querySelector('[data-azz=b]')||{}).textContent||'')", 9000); await pari(I, giri=1); atteso(not await I.evaluate("!!FM.tutti().b"), 'ripartito da zero: l\'iPad non ha più i dati di quel telefono'); await pari(I, R); atteso(not DOPO and 'b' not in await R.evaluate(CHIAVI) and 'b' not in await I.evaluate(CHIAVI), 'ripartito da zero: la chiave di prima non torna dall\'iPad')
    Q, eQ = await entra(b, R, 'b'); await Q.evaluate("FM.profilo({nome:'Dopo'})"); await pari(Q, I, R); atteso([await P.evaluate("FM.nome('b')") for P in (R, I)] == ['Dopo'] * 2 and await R.evaluate(NUOVE) == '' and await I.evaluate(NUOVE) == '', 'il telefono dopo «Riparti da zero» entra subito, su tutti e due')
    atteso(not any((eR, eM, eN, eI, eQ)), f'nessun errore nelle pagine: {eR} {eM} {eN} {eI} {eQ}')
    for P in (R, M, N, I, Q): await P.context.close()

async def rinnovo(b):
    """«Rinnova lo spazio» dall'iPhone: l'iPad si ricollega prima dei familiari, poi (secondo giro, con la chiave GitHub rigenerata) dopo di loro"""
    R, eR = await iphone(b); M, eM = await entra(b, R, 'b'); C, eC = await entra(b, R, 'c'); await pari(R); I, eI = await ipad(b, R); await pari(I, R); await collegamenti(I)
    riscrivi = lambda k: R.evaluate("k=>FM.linkInstallazione(k)", k); N, eN = await entra(b, R, 'b'); await pari(N, R, I); atteso([await P.evaluate(NUOVE) for P in (R, I)] == ['b', 'b'], 'prima del rinnovo c\'è un telefono nuovo da accettare'); await N.context.close()
    async def ricollega_ipad():
        l = await riscrivi('r'); atteso(await I.locator('#fmRip2').count() == 1, 'sull\'iPad c\'è la casella dove incollare il collegamento nuovo: ' + (await testo(I))[:160])
        await I.fill('#fmRip2', l, timeout=2500); await I.click('[data-a=ripristina2]'); atteso(await finche(I, "()=>FM.cfg().gist===" + repr(await R.evaluate("FM.cfg().gist")) + "&&FM.stato.fase==='ok'"), 'l\'iPad è di nuovo nello spazio'); await I.wait_for_timeout(500)
    async def rientra(P, k, nome):
        await P.evaluate("([c,k])=>FM.collega(c,k)", [await riscrivi(k), k]); await P.wait_for_timeout(500); await P.evaluate("n=>FM.profilo({nome:n})", nome); await pari(P, R, I)
        for q, X in (('iPhone', R), ('iPad', I)): atteso(await X.evaluate("k=>FM.nome(k)", k) == nome and await X.evaluate(NUOVE) == '' and k not in await X.evaluate("mvDaRicollegare().join()"), f'{q}: «{k}» rientrato col suo link nuovo vale subito, niente da accettare a mano: {await X.evaluate("k=>FM.nome(k)", k)} / {await X.evaluate(NUOVE)} / {await X.evaluate("mvDaRicollegare().join()")}')
        atteso(not await P.evaluate("FM.stato.altroTelefono"), f'«{k}» non legge «Questo telefono non è riconosciuto»')
    await I.evaluate("FM.impostaNome('d','Dario')"); await pari(I, R, giri=1)  # l'ultimo ad aver scritto è l'iPad
    nota = lambda P, n: P.evaluate("n=>FM.salvaModulo('note',{voci:((FM.datiModulo('note').voci)||[]).concat([{id:n,t:1,x:n}])})", n); NOTE = "()=>((FM.datiModulo('note').voci)||[]).map(x=>x.id).sort().join()"
    async def manda(n): await nota(I, n); await I.evaluate("FM.sync()")
    await nota(R, 'n1'); await pari(R, I, giri=1); await R.evaluate("{const st=window.ST=setTimeout;window.setTimeout=(f,ms,...a)=>ms===600?0:st(f,ms,...a)}")  # l'iPhone non si allinea da solo
    await manda('n2'); await nota(R, 'n3'); await rinnova(R, 'ghp_test'); atteso(await R.evaluate(NOTE) == 'n1,n3', f'l\'iPad ha mandato una nota che l\'iPhone, rinnovando, non ha letto: {await R.evaluate(NOTE)}'); await R.evaluate("window.setTimeout=window.ST"); await pari(I); atteso(await R.evaluate(NUOVE) == '', 'nello spazio nuovo non c\'è niente da accettare: quella chiave era del vecchio'); atteso(await R.evaluate("mvDaRicollegare().join()") == 'b,c', 'dopo il rinnovo ci sono due da ricollegare')
    await ricollega_ipad(); atteso(await I.evaluate(NUOVE) == '', 'neanche sull\'iPad'); await pari(I, R); atteso([await P.evaluate("mvDaRicollegare().join()") for P in (R, I)] == ['b,c'] * 2 and await R.evaluate(CHIAVI) == '', f'ricollegato l\'iPad, i due sono ancora da ricollegare: {[await P.evaluate("mvDaRicollegare().join()") for P in (R, I)]}, chiavi «{await R.evaluate(CHIAVI)}»')
    t = [await P.evaluate(NOTE) for P in (R, I)]; atteso(t == ['n1,n2,n3'] * 2, f'quella nota c\'è ancora, su tutti e due: {t}')
    await rientra(M, 'b', 'Bice due'); await rientra(C, 'c', 'Carlo due')
    # secondo rinnovo, con la chiave GitHub rigenerata (telefono perso): i familiari rientrano prima dell'iPad
    MORTE.add('ghp_test'); await nota(I, 'n4'); await rinnova(R, 'ghp_nuova'); await pari(I); t = await testo(I); atteso('chiave GitHub non valida' in await I.evaluate("FM.stato.err"), 'la chiave di prima non vale più')
    atteso('iPad di Marco' in t.split('Usa il nuovo codice')[0] and '«Rinnova lo spazio» qui' in t and 'è collegata' not in t, 'l\'iPad dice che cosa è successo e che cosa incollare: ' + t[:420])
    for tema in ('light', 'dark'):
        await I.emulate_media(color_scheme=tema); await I.wait_for_timeout(300); n, male = await leggibile(I, radici=('#fmCorpo',)); atteso(n > 10 and not male, f'e si legge bene, anche il motivo in rosso ({tema}, {n} scritte): {male}')
    for P, k in ((M, 'b'), (C, 'c')): await P.evaluate("([c,k])=>FM.collega(c,k)", [await riscrivi(k), k]); await P.wait_for_timeout(400)
    await pari(R); await ricollega_ipad(); await pari(I, R); dice = [await P.evaluate("mvDaRicollegare().join()+'|'+Object.keys(FM.stato.nuoveChiavi).join()") for P in (R, I)]
    atteso(dice == ['|', '|'], f'ricollegato per ultimo, l\'iPad non dice di ricollegare o accettare chi è già rientrato: {dice}')
    t = [await P.evaluate(NOTE) for P in (R, I)]; atteso(t == ['n1,n2,n3,n4'] * 2, f'e la nota scritta sull\'iPad mentre era fuori arriva anche sull\'iPhone: {t}')
    atteso(await I.locator('#fmRip2').count() == 0 and await I.evaluate("Object.keys(FM.mio().chiavi).sort().join()") == 'b,c', 'e la casella del codice non c\'è più')
    # un controllo già partito (ha appena letto quello che ha scritto l'iPad) finisce mentre si rinnova: le chiavi dei familiari, che valevano nello spazio vecchio, non entrano in quello nuovo
    await manda('n5')
    await R.evaluate("(()=>{const s=crypto.subtle,v=s.verify.bind(s);let prima=true;s.verify=async(...a)=>{if(prima){prima=false;await new Promise(r=>{window.APRI=r})}return v(...a)}})()"); giro = asyncio.create_task(R.evaluate("FM.sync()")); atteso(await finche(R, "()=>!!window.APRI"), 'un controllo è fermo a metà')
    c_erano = set(G); await collegamenti(R); await R.evaluate("()=>{window.prompt=()=>'ghp_nuova';document.querySelector('[data-a=rinnova]').click()}")
    for _ in range(40):
        if set(G) - c_erano: break  # lo spazio nuovo c'è
        await R.wait_for_timeout(50)
    await R.wait_for_timeout(300); await R.evaluate("APRI()"); await giro; await R.wait_for_timeout(900); await pari(R)
    atteso(await R.evaluate(CHIAVI) == '' and await R.evaluate("mvDaRicollegare().join()") == 'b,c', f'le chiavi di prima non rientrano, e tutti e due sono da ricollegare: chiavi «{await R.evaluate(CHIAVI)}», da ricollegare «{await R.evaluate("mvDaRicollegare().join()")}»'); atteso('n5' in await R.evaluate(NOTE), 'e quello che ha scritto l\'iPad c\'è')
    atteso(not any((eR, eM, eC, eI)), f'nessun errore nelle pagine: {eR} {eM} {eC} {eI}')

async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); quali = sys.argv[1:] or ['appena_creato', 'a_meta', 'da_accettare', 'rinnovo']
        for q in quali: print('—', q); await globals()[q](b)
        await b.close()
asyncio.run(main())
print('falliti', len(FALLITI))
if FALLITI: sys.exit(1)
