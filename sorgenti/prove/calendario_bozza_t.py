"""Calendario: quello che si sta scrivendo in un appuntamento non si perde (2/1/2027). Fino ad allora bastava cambiare pagina, toccare un giorno o una freccia del mese, aprire un avviso o chiudere l'app.
«＋ Nuovo» e «✏️ Modifica» ritrovano i campi toccati a mano; quelli non toccati restano com'erano prima: il giorno scelto nel calendario, i dati di adesso dell'appuntamento. Sta solo su questo telefono, e se ne va
salvando, con «Lascia com'era» e con «Ricomincia da capo». Le app di famiglia e quella di Marco, stesso codice."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chat.py'), encoding='utf-8').read())
TRA = lambda g, ora: (datetime.datetime.now() + datetime.timedelta(days=g)).strftime('%Y-%m-%dT') + ora
MODULO = """() => { const v = i => (document.getElementById(i) || {}).value, t = document.querySelector('[data-tipo][aria-pressed=true]');
  return [v('fmEn'), v('fmCq'), v('fmCd'), v('fmCx'), t && t.dataset.tipo, [...document.querySelectorAll('.persone[data-gruppo="cal"] [aria-pressed=true]')].map(b => b.dataset.pers || 'tutti').sort().join()]; }"""
APERTO = "() => { const b = document.querySelector('[data-pag=\"1\"]'), c = document.querySelector('#fmCalp'); return !!b && b.classList.contains('on') && Math.abs(c.scrollLeft - c.clientWidth) < 5 ? b.innerText.trim() : ''; }"
TASTO = "a => { const b = document.querySelector('.calp [data-a=' + a + ']'); return b && b.offsetHeight ? b.innerText.trim() : ''; }"
# la riga in cima al modulo quando quello che c'è scritto è di prima: che cosa dice, il tasto accanto, e quanti tasti uguali ci sono in tutto
CIMA = "() => { const c = document.querySelectorAll('.calp .calpg')[1], r = c.querySelector('.card > .row:first-child'), b = r && r.querySelector('[data-a=nomod]'); return r ? [r.querySelector('.t').firstChild.textContent.trim(), b ? b.innerText.trim() : '', c.querySelectorAll('[data-a=nomod]').length] : []; }"
SOTTO = "() => { const s = document.querySelectorAll('.calp .calpg')[1].querySelector('.card > .row:first-child #fmBoz'); return s && s.scrollWidth <= s.clientWidth ? s.innerText.trim() : ''; }" # tutta intera, senza puntini
GG, MM = 'lun mar mer gio ven sab dom'.split(), 'gen feb mar apr mag giu lug ago set ott nov dic'.split()
def quando(q): d = datetime.datetime.fromisoformat(q); return f'{GG[d.weekday()]} {d.day} {MM[d.month - 1]}' + d.strftime(', %H:%M') # mai «domani»: col modulo davanti la pagina non si ridisegna, e il giorno dopo sarebbe sbagliato
GIA, MODIFICHE = ["✍️ L'avevi iniziato e non salvato", 'Ricomincia da capo', 1], ["✍️ Ci sono modifiche non salvate", "Lascia com'era", 2]
async def scorre(P, intanto):
    """un dito vero che scorre dall'elenco al modulo e a metà strada indugia: intanto succede qualcosa. Torna se sotto il dito c'è sempre la stessa pagina"""
    await P.evaluate("() => { const c = document.querySelector('#fmCalp'); c.scrollIntoView({ block: 'center' }); c.dataset.mio = 1; }"); x, y = await P.evaluate("() => { const r = document.querySelector('#fmCalp').getBoundingClientRect(); return [r.right - 40, Math.min(Math.max(r.top, 130) + 40, r.bottom - 10)]; }"); cdp = await P.context.new_cdp_session(P)
    async def t(tipo, k): await cdp.send('Input.dispatchTouchEvent', {'type': tipo, 'touchPoints': [] if tipo == 'touchEnd' else [{'x': x - k * 18, 'y': y}]}); await P.wait_for_timeout(16)
    await t('touchStart', 0); [await t('touchMove', k) for k in range(1, 8)]; a = await P.evaluate("() => document.querySelector('#fmCalp').scrollLeft"); await intanto(); mio = await P.evaluate("() => document.querySelector('#fmCalp').dataset.mio === '1'")
    [await t('touchMove', k) for k in range(8, 16)]; await t('touchEnd', 0); await P.wait_for_timeout(800); return a > 40 and mio
RESTA = "x => Object.keys(localStorage).filter(k => localStorage.getItem(k).includes(x))"
async def giro(P, chi, marco):
    io, mese = ('Marco' if marco else 'Bice'), lambda: P.evaluate("() => [...document.querySelectorAll('.cal-g [data-g]')].map(x => x.dataset.g)")
    eventi = lambda: P.evaluate("() => FM.mio().cene.map(x => [x.n, x.q, x.d, x.x, x.k, x.per === 'tutti' ? 'tutti' : x.per.slice().sort().join()])")
    async def vai(dove):
        await P.click(f'#fmTab [data-t={dove}]' if marco else f'nav [data-k={"casa" if dove == "oggi" else dove}]'); await P.wait_for_timeout(300)
    async def linguetta(k): await P.click(f'[data-pag="{k}"]'); await P.wait_for_timeout(650)
    async def riapri():
        await P.reload(); await P.wait_for_timeout(1200); await P.evaluate(TOGLI); await P.evaluate("() => document.querySelectorAll('#pop').forEach(x => x.hidden = true)"); await vai('calendario')
    await P.evaluate(TOGLI); await vai('calendario'); await linguetta(1); vuoto = await P.evaluate(MODULO)
    atteso(vuoto[0] == '' and vuoto[4:] == ['cena', 'tutti'] and not await P.evaluate(TASTO, 'nomod'), f'{chi}: il modulo nuovo parte vuoto, senza tasti in più: {vuoto}'); atteso(await P.evaluate(CIMA) == [], f'{chi}: e senza righe in più: {await P.evaluate(CIMA)}')

    # ---- 0. mentre si sceglie arriva qualcosa dagli altri: le scelte restano, e non compare una riga che sposta i tasti sotto il dito ----
    await P.click('[data-tipo=festa]'); await P.click('.persone[data-gruppo="cal"] [data-pers=c]'); alto = "() => Math.round(document.querySelector('[data-tipo=festa]').getBoundingClientRect().top)"; prima = await P.evaluate(alto); await P.evaluate("() => FM.sync()"); await P.wait_for_timeout(300); v = await P.evaluate(MODULO)
    atteso(v[4:] == ['festa', 'c'] and await P.evaluate(CIMA) == [] and await P.evaluate(alto) == prima, f'{chi}: mentre si sceglie le scelte restano e niente si sposta: {v} {await P.evaluate(CIMA)} {prima} {await P.evaluate(alto)}')
    await vai('oggi'); await vai('calendario'); x = await P.evaluate(CIMA); v = await P.evaluate(MODULO); atteso(x == GIA and v[4:] == ['festa', 'c'], f'{chi}: uscendo e tornando invece dice che era già iniziato, anche senza un testo: {x} {v}'); prima = await P.evaluate(alto); await P.evaluate("() => FM.sync()"); await P.wait_for_timeout(300)
    atteso(await P.evaluate(CIMA) == GIA and await P.evaluate(alto) == prima, f'{chi}: e la riga non va e viene: {await P.evaluate(CIMA)}')
    if x: await P.click('[data-a=nomod]'); await P.wait_for_timeout(300)
    await P.fill('#fmEn', 'x'); await P.fill('#fmEn', ''); atteso(not [k for k in await P.evaluate(RESTA, '"nuovo"') if 'bozze' in k], f'{chi}: scritto e cancellato, non resta niente da parte')

    # ---- 1. si cambia pagina a metà ----
    await P.fill('#fmEn', 'Pizza "da Gino"'); await P.fill('#fmCd', 'in <centro>'); await P.fill('#fmCx', 'portare i giochi'); await P.click('[data-tipo=sport]'); await P.click('.persone[data-gruppo="cal"] [data-pers=c]')
    scritto = ['Pizza "da Gino"', vuoto[1], 'in <centro>', 'portare i giochi', 'sport', 'c']; atteso(await P.evaluate(MODULO) == scritto, f'{chi}: la prova ha riempito il modulo: {await P.evaluate(MODULO)}')
    await vai('oggi'); await vai('calendario'); v = await P.evaluate(MODULO); atteso(v == scritto, f'{chi}: cambiando pagina il testo resta: {v}'); atteso(await P.evaluate(APERTO) == '＋ Nuovo', f'{chi}: e si torna lì dove si scriveva'); x = await P.evaluate(CIMA); atteso(x == GIA, f'{chi}: in cima dice che è di prima, col tasto per ricominciare: {x}')
    x = await P.evaluate(SOTTO); atteso(x == f'{quando(vuoto[1])} · 👥 {io}, Carlo', f'{chi}: e dice per quando e per chi, prima di salvarlo: {x!r}')
    atteso(not await P.evaluate("() => JSON.stringify(FM.mio()).includes('Gino')"), f'{chi}: finché non si salva resta su questo telefono')

    # ---- 2. nella stessa pagina: un giorno, le frecce del mese, «Tutti i prossimi». Il giorno non toccato a mano segue quello scelto, l'ora scritta a mano resta ----
    g = await P.evaluate("() => [...document.querySelectorAll('.cal-g [data-g]')].map(x => x.dataset.g)"); await P.click(f'.cal-g [data-g="{g[11]}"]'); await P.wait_for_timeout(250); await linguetta(1); v = await P.evaluate(MODULO)
    atteso(v == scritto[:1] + [g[11] + 'T19:00'] + scritto[2:], f'{chi}: toccando un giorno resta il testo, e la data è quella del giorno: {v}')
    q = TRA(5, '18:30'); await P.fill('#fmCq', q); await P.click('[data-mese="1"]'); await P.wait_for_timeout(250); await linguetta(1); v = await P.evaluate(MODULO); atteso(v == scritto[:1] + [q] + scritto[2:], f'{chi}: con le frecce del mese resta tutto, anche la data messa a mano: {v}')
    await P.click('[data-mese="-1"]'); await P.wait_for_timeout(250); await P.click(f'.cal-g [data-g="{g[3]}"]'); await P.wait_for_timeout(250); await linguetta(1); v = await P.evaluate(MODULO); atteso(v[1] == q, f'{chi}: la data messa a mano non la cambia un giorno guardato dopo: {v}')
    await P.fill('#fmCq', ''); await vai('oggi'); await vai('calendario'); v = await P.evaluate(MODULO); atteso(v == scritto[:1] + [g[3] + 'T19:00'] + scritto[2:], f'{chi}: svuotata, la data torna quella di partenza e il resto rimane: {v}'); await P.fill('#fmCq', q)

    # ---- 3. un avviso toccato, l'app chiusa e riaperta ----
    await P.evaluate("() => dispatchEvent(new CustomEvent('fm-campana', { detail: 'messaggi' }))"); await P.wait_for_timeout(300); await vai('calendario'); await linguetta(1); v = await P.evaluate(MODULO); atteso(v == scritto[:1] + [q] + scritto[2:], f'{chi}: toccando un avviso il testo resta: {v}')
    await riapri(); await linguetta(1); v = await P.evaluate(MODULO); atteso(v == scritto[:1] + [q] + scritto[2:], f'{chi}: chiusa e riaperta l\'app il testo c\'è ancora: {v}'); x = await P.evaluate(SOTTO); atteso(x == f'{quando(q)} · 👥 {io}, Carlo', f'{chi}: e in cima c\'è la data messa a mano: {x!r}')
    # corretti giorno e persone nel modulo, la riga in cima dice quelli nuovi; e accorciandosi non fa salire i tasti sotto il dito
    await P.fill('#fmCq', TRA(6, '09:15')); await P.click('.persone[data-gruppo="cal"] [data-pers=d]'); x = await P.evaluate(SOTTO); atteso(x == f"{quando(TRA(6, '09:15'))} · 👥 {io}, Carlo, Dario", f'{chi}: corretti giorno e persone, la riga in cima li segue: {x!r}'); await P.fill('#fmCq', ''); x = await P.evaluate(SOTTO); atteso(x == f'manca la data · 👥 {io}, Carlo, Dario', f'{chi}: svuotata la data, la riga dice che manca: {x!r}'); await P.click('.persone[data-gruppo="cal"] [data-pers=d]'); await P.fill('#fmCq', q)
    x = await P.evaluate(SOTTO); atteso(x == f'{quando(q)} · 👥 {io}, Carlo' and await P.evaluate(CIMA) == GIA, f'{chi}: e torna indietro con loro: {x!r}')
    # il giorno toccato sul calendario, senza scrivere la data: anche quello si ritrova, e non diventa «domani»
    await P.fill('#fmCq', ''); await P.click('[data-mese="1"]'); await P.wait_for_timeout(250); d = (await P.evaluate("() => [...document.querySelectorAll('.cal-g [data-g]')].map(x => x.dataset.g)"))[11]; await P.click(f'.cal-g [data-g="{d}"]'); await P.wait_for_timeout(250); await linguetta(1); await P.fill('#fmCx', 'portare i giochi, tutti'); await P.fill('#fmCx', 'portare i giochi')
    await riapri(); await linguetta(1); v = await P.evaluate(MODULO); atteso(v == scritto[:1] + [d + 'T19:00'] + scritto[2:], f'{chi}: riaperta l\'app l\'appuntamento è ancora nel giorno che si era toccato: {v}')
    await P.click('[data-mese="1"]'); await P.wait_for_timeout(250); await linguetta(1); v = await P.evaluate(MODULO); atteso(v[1] == d + 'T19:00', f'{chi}: e anche con le frecce del mese: {v}')
    eid = await P.evaluate("q => FM.nuovoEvento({ k: 'festa', n: 'Festa di passaggio', q, d: '', x: '', per: ['c'] }).id", TRA(3, '20:00')); await vai('oggi'); await vai('calendario'); await linguetta(0); await P.click(f'[data-modev="{eid}"]'); await P.wait_for_timeout(650); await P.fill('#fmCd', 'da qualche parte'); await P.click('[data-a=nuovo]'); await P.wait_for_timeout(400)
    await linguetta(1); v = await P.evaluate(MODULO); atteso(v == scritto[:1] + [d + 'T19:00'] + scritto[2:], f'{chi}: salvato un altro appuntamento, quello iniziato resta nel suo giorno: {v}'); x = await P.evaluate(SOTTO); atteso(x.startswith(quando(d + 'T19:00')), f'{chi}: e in cima si legge: {x!r}')
    await P.click('[data-mese="-1"]'); await P.wait_for_timeout(250); await P.click('[data-mese="-1"]'); await P.wait_for_timeout(250); await P.click(f'.cal-g [data-g="{(await mese())[11]}"]'); await P.wait_for_timeout(250); await linguetta(1)
    v = await P.evaluate(MODULO); atteso(v[1] == d + 'T19:00', f'{chi}: guardato un giorno passato, resta nel suo giorno: {v}'); await P.fill('#fmCq', q); await linguetta(0); await P.click('[data-a="tutti-ev"]'); await P.wait_for_timeout(250)

    # ---- 4. un altro appuntamento da cambiare non si mescola con quello nuovo ----
    eid = await P.evaluate("q => FM.nuovoEvento({ k: 'festa', n: 'Festa vecchia', q, d: 'a casa', x: 'nota', per: ['c'] }).id", TRA(3, '20:00')); await vai('oggi'); await vai('calendario'); await linguetta(0); await P.click(f'[data-modev="{eid}"]'); await P.wait_for_timeout(650); v = await P.evaluate(MODULO)
    atteso(v == ['Festa vecchia', TRA(3, '20:00'), 'a casa', 'nota', 'festa', 'c'], f'{chi}: «✏️» mostra l\'appuntamento, non il testo di quello nuovo: {v}'); atteso(await P.evaluate(CIMA) == [], f'{chi}: «✏️» appena toccato non dice che ci sono modifiche: {await P.evaluate(CIMA)}')
    await P.fill('#fmEn', 'Festa rifatta'); await P.fill('#fmCx', ''); await vai('oggi'); await vai('calendario'); v = await P.evaluate(MODULO)
    atteso(v == ['Festa rifatta', TRA(3, '20:00'), 'a casa', '', 'festa', 'c'] and await P.evaluate(APERTO) == '✏️ Modifica', f'{chi}: cambiando pagina resta anche la modifica a metà, con quello che si è cancellato: {v}'); x = await P.evaluate(CIMA); atteso(x == MODIFICHE, f'{chi}: in cima dice che ci sono modifiche non salvate: {x}'); x = await P.evaluate(SOTTO); atteso(x == f"{quando(TRA(3, '20:00'))} · 👥 {io}, Carlo", f'{chi}: col giorno, l\'ora e le persone: {x!r}')
    if await P.evaluate(TASTO, 'nomod'): await P.click('[data-a=nomod]'); await P.wait_for_timeout(300)
    await P.click(f'[data-modev="{eid}"]'); await P.wait_for_timeout(650); await P.fill('#fmCq', TRA(3, '22:30')); 
    while (await mese())[-1] <= TRA(3, '')[:10]: await P.click('[data-mese="1"]'); await P.wait_for_timeout(200)
    await P.click(f'.cal-g [data-g="{(await mese())[-1]}"]'); await P.wait_for_timeout(250); await linguetta(1); v = await P.evaluate(MODULO)
    atteso(v == ['Festa vecchia', TRA(3, '22:30'), 'a casa', 'nota', 'festa', 'c'] and await P.evaluate(APERTO) == '✏️ Modifica', f'{chi}: cambiata solo la data, un altro giorno guardato non la tocca: {v}'); await P.fill('#fmCq', TRA(3, '20:00')); await P.fill('#fmEn', 'Festa rifatta'); await P.fill('#fmCx', ''); await linguetta(0); await P.click('[data-a="tutti-ev"]'); await P.wait_for_timeout(250)
    # intanto l'altro dispositivo di Marco (o un'altra strada) cambia il posto: quello che non si è toccato qui è quello di adesso
    await P.evaluate("([id, q]) => { const x = FM.mio().cene.find(y => y.id === id); FM.modificaEvento(id, { k: x.k, n: x.n, q, d: 'in giardino', x: x.x, per: x.per }); }", [eid, TRA(4, '21:00')]); await vai('oggi'); await vai('calendario'); v = await P.evaluate(MODULO)
    atteso(v == ['Festa rifatta', TRA(4, '21:00'), 'in giardino', '', 'festa', 'c'], f'{chi}: i campi non toccati seguono l\'appuntamento di adesso: {v}')
    await riapri(); await linguetta(1); v = await P.evaluate(MODULO); atteso(v == scritto[:1] + [q] + scritto[2:] and await P.evaluate(APERTO) == '＋ Nuovo', f'{chi}: riaperta l\'app «＋ Nuovo» ha il suo testo: {v}')
    await linguetta(0); await P.click(f'[data-modev="{eid}"]'); await P.wait_for_timeout(650); v = await P.evaluate(MODULO); atteso(v[0] == 'Festa rifatta' and v[3] == '', f'{chi}: e con «✏️» si ritrova la modifica a metà: {v}')
    await P.evaluate("() => { window._passa = 0; document.addEventListener('click', e => { if (e.isTrusted) _passa++; }); }"); await due_tocchi(P, '.calp [data-a=nomod]', ms=90); x = await P.evaluate("() => _passa"); atteso(x == 1, f'{chi}: di un doppio tocco su «Lascia com\'era» vale solo il primo, il secondo non risponde a un invito: {x}')
    await due_tocchi(P, f'[data-modev="{eid}"]', ms=90); await P.wait_for_timeout(650); x = await P.evaluate("() => _passa"); atteso(x == 2, f'{chi}: e anche su «✏️»: il secondo non cambia il tipo: {x}'); v = await P.evaluate(MODULO); atteso(v == ['Festa vecchia', TRA(4, '21:00'), 'in giardino', 'nota', 'festa', 'c'], f'{chi}: «Lascia com\'era» butta via la modifica: {v}')
    # col modulo aperto arriva un cambio dall'altro dispositivo: salvando vale quello scritto qui, e il resto è quello di adesso
    await P.fill('#fmEn', 'Festa nuova'); await P.evaluate("([id, q]) => { const x = FM.mio().cene.find(y => y.id === id); FM.modificaEvento(id, { k: x.k, n: x.n, q, d: 'al parco', x: x.x, per: x.per }); }", [eid, TRA(5, '17:00')]); v = await P.evaluate(MODULO); atteso(v[:3] == ['Festa nuova', TRA(4, '21:00'), 'in giardino'], f'{chi}: mentre si scrive il modulo non si ridisegna: {v}')
    await P.click('[data-a=nuovo]'); await P.wait_for_timeout(400); atteso(['Festa nuova', TRA(5, '17:00'), 'al parco', 'nota', 'festa', 'c'] in await eventi(), f'{chi}: la modifica salvata vale, e non disfa quella dell\'altro dispositivo: {await eventi()}')
    await P.click(f'[data-modev="{eid}"]'); await P.wait_for_timeout(650); await P.fill('#fmCq', ''); await P.evaluate("() => { window._detto = []; window.alert = x => _detto.push(x); }"); await P.click('[data-a=nuovo]'); await P.wait_for_timeout(300); x = await P.evaluate("() => _detto.join()"); atteso(x == 'Manca la data', f'{chi}: senza data non si salva, e lo dice: {x!r}'); await P.click('[data-a=nomod]'); await P.wait_for_timeout(300)
    await P.click(f'[data-modev="{eid}"]'); await P.wait_for_timeout(650); await P.fill('#fmCd', 'posto lasciato a metà'); await linguetta(0); await P.click(f'[data-ann="{eid}"]'); await P.wait_for_timeout(300)
    atteso(not [k for k in await P.evaluate(RESTA, 'posto lasciato') if 'bozze' in k], f'{chi}: tolto l\'appuntamento, quello che si stava cambiando non resta sul telefono')
    eid = await P.evaluate("q => FM.nuovoEvento({ k: 'festa', n: 'Festa breve', q, d: '', x: '', per: ['c'] }).id", TRA(5, '20:00')); await vai('oggi'); await vai('calendario'); await linguetta(0); await P.click(f'[data-modev="{eid}"]'); await P.wait_for_timeout(650); await P.fill('#fmCd', 'posto mai salvato')
    await P.evaluate("id => { const m = FM.mio(); m.cene = m.cene.filter(x => x.id !== id); }", eid); await vai('oggi'); await vai('calendario'); await linguetta(1); await P.fill('#fmCx', 'portare i giochi, tutti'); await P.fill('#fmCx', 'portare i giochi'); atteso(not [k for k in await P.evaluate(RESTA, 'posto mai salvato') if 'bozze' in k], f'{chi}: tolto dall\'altro dispositivo, quello che si stava cambiando se ne va alla prima cosa scritta')

    # ---- 5. salvato l'appuntamento nuovo il modulo torna vuoto e non resta niente da parte ----
    await linguetta(1); v = await P.evaluate(MODULO); atteso(v == scritto[:1] + [q] + scritto[2:], f'{chi}: tolto l\'altro, «＋ Nuovo» ha ancora il suo testo: {v}')
    await P.evaluate("() => { _passa = 0; }"); await due_tocchi(P, '.calp [data-a=nuovo]', ms=90); x = await P.evaluate("() => _passa"); atteso(x == 1, f'{chi}: di un doppio tocco su «Aggiungi al calendario» vale solo il primo, il secondo non risponde all\'appuntamento appena nato: {x}')
    atteso([scritto[0], q] + scritto[2:] in await eventi(), f'{chi}: si salva quello che si era scritto: {await eventi()}')
    await linguetta(1); v = await P.evaluate(MODULO); atteso(v[0] == '' and v[2:] == ['', '', 'cena', 'tutti'], f'{chi}: dopo averlo salvato il modulo è vuoto: {v}'); atteso(await P.evaluate(CIMA) == [], f'{chi}: salvato, la riga in cima se ne va: {await P.evaluate(CIMA)}'); await vai('oggi'); await vai('calendario'); await linguetta(1); v = await P.evaluate(MODULO); atteso(v[0] == '' and v[2:] == ['', '', 'cena', 'tutti'], f'{chi}: e resta vuoto cambiando pagina: {v}')
    atteso(not [k for k in await P.evaluate(RESTA, 'posto lasciato') if 'bozze' in k] and not [k for k in await P.evaluate(RESTA, 'Gino') if 'bozze' in k], f'{chi}: di un appuntamento salvato non resta la bozza')

    # ---- 6. ricominciare da capo ----
    await P.fill('#fmEn', 'Non mi serve'); await P.click('[data-tipo=viaggio]'); atteso(not await P.evaluate(TASTO, 'nomod'), f'{chi}: mentre si scrive il modulo non cambia'); await vai('oggi'); await vai('calendario'); t = await P.evaluate(TASTO, 'nomod'); atteso(t == 'Ricomincia da capo', f'{chi}: ritrovato il testo di prima si può ricominciare: {t!r}')
    if t:
        await P.evaluate("() => { window._chiesto = []; window.confirm = x => { _chiesto.push(x); return false; }; }"); await P.click('[data-a=nomod]'); await P.wait_for_timeout(300); v = await P.evaluate(MODULO)
        atteso(v[0] == 'Non mi serve' and await P.evaluate("() => _chiesto.join()") == 'Cancello quello che hai scritto?', f'{chi}: prima chiede, e chi dice no ritrova il testo: {v}'); await P.evaluate("() => { window.confirm = () => true; }"); await P.click('[data-a=nomod]'); await P.wait_for_timeout(650)
    v = await P.evaluate(MODULO); atteso(v[0] == '' and v[2:] == ['', '', 'cena', 'tutti'] and await P.evaluate(APERTO) == '＋ Nuovo' and not await P.evaluate(TASTO, 'nomod'), f'{chi}: da capo: modulo vuoto, sempre lì, e il tasto se ne va: {v}')
    await vai('oggi'); await vai('calendario'); v = await P.evaluate(MODULO); atteso(v[0] == '', f'{chi}: e il testo di prima non torna: {v}')
    if marco: # Regia → Calendario di tutti è la stessa pagina: quello che si è iniziato di là si ritrova qui
        await P.fill('#fmEn', 'Iniziato di là'); await P.evaluate("() => { const b = document.getElementById('fmMenuBtn'); (b.offsetParent ? b : document.getElementById('mvMenuBtn')).click(); document.querySelector('#fmMenuV [data-t=regia][data-k=calendario]').click(); }"); await P.wait_for_timeout(650)
        v = await P.evaluate(MODULO); atteso(v[0] == 'Iniziato di là' and await P.evaluate("() => FM_TAB()") == 'regia', f'{chi}: nel calendario di Regia c\'è lo stesso testo: {v}'); await P.click('[data-a=nomod]'); await P.wait_for_timeout(300)
async def main():
    DOPO = "(() => { const D = Date, d = %d * 864e5; window.Date = class extends D { constructor(...a) { a.length ? super(...a) : super(D.now() + d); } static now() { return D.now() + d; } }; })()"
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c'); D, eD = await persona(b, R, 'd'); await allinea(R, B, C, D, R)
        async def torna(): await C.evaluate("() => apri('casa')"); await C.evaluate("() => apri('calendario')"); await C.wait_for_timeout(300); return await C.evaluate(MODULO)
        async def tocca(g): await C.click(f'.cal-g [data-g="{g}"]'); await C.wait_for_timeout(250); await C.click('[data-pag="1"]'); await C.wait_for_timeout(650); return await C.evaluate(MODULO)
        async def scelta_la_data():
            # ---- 6a. scelta solo la data, senza ancora un testo: cambiando pagina resta; toccato poi un altro giorno vale quello, e quella di prima non torna ----
            await C.evaluate("() => apri('calendario')"); await C.click('[data-pag="1"]'); await C.wait_for_timeout(650); await C.click('[data-tipo=sport]'); q = TRA(4, '18:30'); await C.fill('#fmCq', q); v = await torna(); atteso(v[1] == q and await C.evaluate(CIMA) == GIA, f'scelta solo la data: cambiando pagina resta: {v}')
            v = await tocca(q[:10]); atteso(v[1] == q, f'solo la data: guardato proprio quel giorno, resta anche l\'ora: {v}'); g = [x for x in await C.evaluate("() => [...document.querySelectorAll('.cal-g [data-g]')].map(x => x.dataset.g)") if x != q[:10]][20]; v = await tocca(g)
            atteso(v == ['', g + 'T19:00', '', '', 'sport', 'tutti'], f'solo la data: toccato un altro giorno vale quello, il tipo scelto resta: {v}'); await C.fill('#fmEn', 'Partita'); v = await torna(); atteso(v[:2] == ['Partita', g + 'T19:00'], f'solo la data: e quella di prima non torna: {v}')
            await C.click('[data-a=nomod]'); await C.wait_for_timeout(300); await C.fill('#fmCq', q); v = await torna(); atteso(v[1] == q, f'solo la data: messa dopo aver toccato un giorno, cambiando pagina resta: {v}')
            await C.fill('#fmCx', 'biglietti'); v = await tocca([x for x in await C.evaluate("() => [...document.querySelectorAll('.cal-g [data-g]')].map(x => x.dataset.g)") if x > q[:10]][0]); atteso(v[1] == q and v[3] == 'biglietti', f'con una nota scritta la data messa a mano resta: {v}')
            # un giorno già passato, scelto per scriverci (una visita di ieri da segnare), resta quello anche riaprendo l'app e guardandone un altro passato
            await C.click('[data-a=nomod]'); await C.wait_for_timeout(300); await C.click('[data-mese="-1"]'); await C.wait_for_timeout(250); gg = await C.evaluate("() => [...document.querySelectorAll('.cal-g [data-g]')].map(x => x.dataset.g)"); await tocca(gg[11]); await C.fill('#fmEn', 'Visita'); await C.reload(); await C.wait_for_timeout(1300); await C.evaluate(TOGLI); v = await torna()
            atteso(v[:2] == ['Visita', gg[11] + 'T19:00'] and await C.evaluate(CIMA) == GIA, f'scritto per un giorno già passato: riaperta l\'app è ancora in quel giorno: {v}'); await C.click('[data-mese="-1"]'); await C.wait_for_timeout(250); v = await tocca(gg[5]); atteso(v[:2] == ['Visita', gg[11] + 'T19:00'], f'e anche guardandone un altro passato: {v}'); await C.click('[data-mese="1"]'); await C.wait_for_timeout(250)
            await C.click('[data-a=nomod]'); await C.wait_for_timeout(300); await C.click('[data-mese="1"]'); await C.wait_for_timeout(250)
        await asyncio.gather(giro(B, 'app di famiglia', False), giro(R, 'app di Marco', True), scelta_la_data())
        # ---- 6b. il giorno per cui si scrive non lo cambia la riga di Oggi, che porta al giorno di un invito cambiato ----
        eid = await R.evaluate("q => FM.nuovoEvento({ k: 'cena', n: 'Cena spostata', q, d: '', x: '', per: ['c'] }).id", TRA(6, '20:00')); await allinea(R, C); await C.evaluate("id => FM.rispondiCena(id, 'si', '')", eid); await allinea(C, R); await R.evaluate("([id, q]) => FM.modificaEvento(id, { k: 'cena', n: 'Cena spostata', q, d: '', x: '', per: ['c'] })", [eid, TRA(9, '20:00')]); await allinea(R, C)
        await C.evaluate("() => apri('calendario')"); g = [x for x in await C.evaluate("() => [...document.querySelectorAll('.cal-g [data-g]')].map(x => x.dataset.g)") if x > TRA(10, '')[:10]][0]; await tocca(g); await C.fill('#fmEn', 'Teatro')
        for k in 'adef': await C.click(f'.persone[data-gruppo="cal"] [data-pers={k}]')
        await C.evaluate("() => apri('casa')"); await C.click('[data-arr^="g:"]'); await C.wait_for_timeout(400); atteso('Cena spostata' in await C.evaluate("() => document.querySelector('.calp .calpg').innerText"), 'la riga di Oggi porta al giorno dell\'invito cambiato')
        await C.click('[data-pag="1"]'); await C.wait_for_timeout(650); v = await C.evaluate(MODULO); atteso(v[:2] == ['Teatro', g + 'T19:00'], f'la riga di Oggi non sposta l\'appuntamento che si stava scrivendo: {v}'); x = await C.evaluate(SOTTO); atteso(x == f"{quando(g + 'T19:00')} · 👥 Carlo, Anna, Dario, Elena, Franco", f'in cima ci sono il giorno e tutte le persone, per intero: {x!r}')
        await C.evaluate("() => { document.querySelector('#fmBoz').style.paddingRight = '190px'; }"); dove = "() => Math.round(document.querySelector('.persone[data-gruppo=cal] [data-pers=a]').getBoundingClientRect().top - document.querySelector('#fmCalp').getBoundingClientRect().top)"; y = await C.evaluate(dove); alta = await C.evaluate("() => document.querySelector('#fmBoz').offsetHeight")
        for k in 'adef': await C.click(f'.persone[data-gruppo="cal"] [data-pers={k}]')
        x = [await C.evaluate(SOTTO), await C.evaluate(dove) - y, alta > 30]; atteso(x == [f"{quando(g + 'T19:00')} · 👥 Carlo", 0, True], f'tolte le persone la riga si accorcia, ma i tasti restano fermi: {x}')
        # ---- 6c. con un testo lasciato a metà l'elenco continua ad aggiornarsi; col modulo davanti invece la pagina sta ferma ----
        ELENCO = "x => document.querySelector('.calp .calpg').innerText.includes(x)"
        for (P, dove) in ((C, 'app di famiglia'), (R, 'app di Marco')):
            if P is R: await P.evaluate(TOGLI); await P.click('#fmTab [data-t=calendario]'); await P.wait_for_timeout(300); await P.click('[data-pag="1"]'); await P.wait_for_timeout(650)
            await P.fill('#fmEn', 'A metà'); await P.fill('#fmCd', 'qui'); await P.fill('#fmCx', 'ma'); await P.evaluate("() => document.activeElement.blur()"); await B.evaluate("([n, q]) => FM.nuovoEvento({ k: 'festa', n, q, d: '', x: '', per: 'tutti' })", [f'Uno per {dove}', TRA(7, '20:00')]); await allinea(B, P)
            atteso(not await P.evaluate(ELENCO, f'Uno per {dove}') and (await P.evaluate(MODULO))[0] == 'A metà', f'{dove}: col modulo davanti la pagina sta ferma'); await P.click('[data-pag="0"]'); await P.wait_for_timeout(650)
            if await P.query_selector('[data-a="tutti-ev"]'): await P.click('[data-a="tutti-ev"]'); await P.wait_for_timeout(300); await P.click('[data-pag="1"]'); await P.wait_for_timeout(650); [await P.fill(i, x) for i, x in (('#fmEn', 'A metà, sì'), ('#fmCd', 'qui'), ('#fmCx', 'ma'))]; await P.evaluate("() => document.activeElement.blur()"); await P.click('[data-pag="0"]'); await P.wait_for_timeout(650)
            await B.evaluate("([n, q]) => FM.nuovoEvento({ k: 'festa', n, q, d: '', x: '', per: 'tutti' })", [f'Due per {dove}', TRA(7, '21:00')]); await allinea(B, P); atteso(await finche(P, ELENCO, f'Due per {dove}', 1500), f'{dove}: con un testo lasciato a metà l\'elenco degli appuntamenti si aggiorna da solo')
            await P.click('[data-pag="1"]'); await P.wait_for_timeout(650); v = await P.evaluate(MODULO); atteso(v[0].startswith('A metà') and v[2:4] == ['qui', 'ma'], f'{dove}: e il testo è sempre lì: {v}')
            # un dito sta scorrendo dall'elenco al modulo proprio mentre arrivano i dati: la pagina non si rifà sotto il dito, e ci si arriva. Poi l'elenco si aggiorna
            await P.click('[data-pag="0"]'); await P.wait_for_timeout(650)
            async def arriva(): await B.evaluate("([n, q]) => FM.nuovoEvento({ k: 'festa', n, q, d: '', x: '', per: 'tutti' })", [f'Tre per {dove}', TRA(7, '22:00')]); await allinea(B, P)
            x = await scorre(P, arriva); atteso(x and await P.evaluate(APERTO) == '＋ Nuovo', f'{dove}: col dito si arriva al modulo anche se intanto arrivano i dati: {x} {await P.evaluate(APERTO)!r}'); await P.click('[data-pag="0"]'); await P.wait_for_timeout(650); await allinea(P); atteso(await finche(P, ELENCO, f'Tre per {dove}', 1500), f'{dove}: e dopo l\'elenco si aggiorna')
            await P.click('[data-pag="1"]'); await P.wait_for_timeout(650)
            if await P.evaluate(TASTO, 'nomod'): await P.click('[data-a=nomod]'); await P.wait_for_timeout(300)
        await C.click('[data-mese="1"]'); await C.wait_for_timeout(250)
        async def date_passate():
            # ---- 7. una data sbagliata, già passata mentre la si scrive, non fa perdere il testo; una che passa dopo sì: di un appuntamento di giorni fa non resta niente, e il modulo è quello del giorno toccato ----
            await C.evaluate("() => apri('calendario')"); await C.click('[data-pag="1"]'); await C.wait_for_timeout(650); await C.fill('#fmEn', 'Regalo'); await C.evaluate("() => apri('casa')"); await C.evaluate(DOPO % 3); await C.evaluate("() => apri('calendario')"); await C.wait_for_timeout(300); v = await C.evaluate(MODULO)
            atteso(v[:2] == ['Regalo', TRA(4, '20:00')] and await C.evaluate(CIMA) == GIA, f'la data proposta dal modulo è passata: resta il testo, con una data nuova: {v} {await C.evaluate(CIMA)}')
            await C.evaluate(DOPO % 3); await C.fill('#fmEn', 'Regalo grande'); await C.evaluate("() => apri('casa')"); await C.evaluate("() => apri('calendario')"); await C.wait_for_timeout(300); v = await C.evaluate(MODULO)
            atteso(v[:2] == ['Regalo grande', TRA(7, '20:00')], f'e anche se è passata col modulo lasciato davanti, e si scrive dopo: {v}'); await C.fill('#fmEn', ''); await C.reload(); await C.wait_for_timeout(1300); await C.evaluate(TOGLI); await C.evaluate("() => apri('calendario')"); await C.click('[data-pag="1"]'); await C.wait_for_timeout(650)
            await C.fill('#fmEn', 'Cinema'); await C.fill('#fmCq', TRA(-400, '18:30')); await C.click('.persone[data-gruppo="cal"] [data-pers=b]')
            await C.evaluate("() => apri('casa')"); await C.evaluate("() => apri('calendario')"); await C.wait_for_timeout(300); v = await C.evaluate(MODULO); atteso(v[:2] == ['Cinema', TRA(-400, '18:30')], f'una data già passata scritta adesso resta, col testo: {v}')
            await C.fill('#fmCq', TRA(5, '18:30')); await C.add_init_script(DOPO % 12); await C.reload(); await C.wait_for_timeout(1300); await C.evaluate(TOGLI); await C.evaluate("() => apri('calendario')"); await C.wait_for_timeout(300)
            g = (await C.evaluate("() => [...document.querySelectorAll('.cal-g [data-g]')].map(x => x.dataset.g)"))[24]; await C.click(f'.cal-g [data-g="{g}"]'); await C.wait_for_timeout(250); await C.click('[data-pag="1"]'); await C.wait_for_timeout(650); v = await C.evaluate(MODULO)
            atteso(v == ['', g + 'T19:00', '', '', 'cena', 'tutti'] and await C.evaluate(CIMA) == [] and not await C.evaluate(RESTA, 'Cinema'), f'passata la data, il modulo è quello del giorno toccato, e per tutti: {v} {await C.evaluate(CIMA)} {await C.evaluate(RESTA, "Cinema")}')
        async def da_zero():
            # ---- 8. «Riparti da zero»: il telefono riparte vuoto, bozze comprese ----
            await B.evaluate("() => apri('calendario')"); await B.click('[data-pag="1"]'); await B.wait_for_timeout(650); await B.fill('#fmEn', 'Scritto da chi c\'era prima'); await R.evaluate("() => FM.azzeraIngresso('b')"); link = await R.evaluate("() => FM.linkInstallazione('b')")
            await B.evaluate("l => FM.collega(l, 'b')", link); await B.wait_for_timeout(300); resta = await B.evaluate(RESTA, "Scritto da chi c'era prima"); atteso(not resta, f'ripartendo da zero non resta il testo di chi c\'era prima: {resta}')
            # e anche se in quel momento qualcuno sta scrivendo: fra lo svuotamento e la ricarica della pagina passa quasi mezzo secondo
            await B.evaluate("() => apri('calendario')"); await B.wait_for_timeout(300); await B.click('[data-pag="1"]'); await B.wait_for_timeout(650); await B.click('#fmEn'); await B.keyboard.type('Regalo per '); await R.evaluate("async () => { await FM.azzeraIngresso('b'); await FM.sync(); }"); await B.evaluate("() => { FM.sync(); }")
            await B.keyboard.type('chi so io, la cosa rossa', delay=40); atteso(await finche(B, "() => !!window.FM && !FM.cfg()"), 'ripartito da zero, il telefono non è più collegato'); await B.wait_for_timeout(1200); resta = await B.evaluate(RESTA, 'Regalo per'); atteso(not resta, f'scrivendo proprio mentre si svuota non torna niente in memoria: {resta}')
        async def giorno_passato():
            # ---- 9. il giorno scelto nel mese passa mentre l'app è aperta, e si tocca un giorno passato per guardare: quello che si scrive non ci finisce dentro. D sta senza rete, col suo orologio: il 10 del mese prossimo ----
            await D.route('https://api.github.com/**', lambda r: r.abort('internetdisconnected')); oggi = datetime.date.today(); dieci = (oggi.replace(day=1) + datetime.timedelta(days=32)).replace(day=10); G = lambda g, ora='': str(dieci.replace(day=g)) + ora
            await D.add_init_script("(() => { const D = Date, d = () => (+localStorage._giorni || 0) * 864e5; window.Date = class extends D { constructor(...a) { a.length ? super(...a) : super(D.now() + d()); } static now() { return D.now() + d(); } }; })()")
            async def il(g, chiusa=True): # è il giorno g; l'app era stata chiusa, oppure era rimasta aperta su un'altra pagina
                await D.evaluate("g => { localStorage._giorni = g; }", (dieci - oggi).days + g - 10)
                if chiusa: await D.reload(); await D.wait_for_timeout(1300); await D.evaluate(TOGLI)
                await D.evaluate("() => apri('casa')"); await D.evaluate("() => apri('calendario')"); await D.wait_for_timeout(300); return await modulo()
            async def modulo(): await D.click('[data-pag="1"]'); await D.wait_for_timeout(650); return (await D.evaluate(MODULO))[:2]
            async def tocca(g): await D.click(f'.cal-g [data-g="{G(g)}"]'); await D.wait_for_timeout(250); return await modulo()
            await il(10); await tocca(12); await D.fill('#fmEn', 'Gita'); v = await il(14, False); atteso(v == ['Gita', G(15, 'T20:00')], f'passato il giorno toccato, con l\'app aperta: resta il testo, con una data nuova: {v}')
            await D.fill('#fmEn', 'Gita al lago'); v = await il(18); atteso(v == ['Gita al lago', G(19, 'T20:00')], f'e anche dopo averci scritto ancora, e riaperta l\'app: {v}'); v = await tocca(12); atteso(v == ['Gita al lago', G(19, 'T20:00')], f'toccato un giorno passato per guardare, il testo non ci si sposta: {v}')
            await D.click('[data-a=nomod]'); await D.wait_for_timeout(300); await tocca(20); v = await il(22, False); atteso(v == ['', G(23, 'T20:00')], f'passato il giorno scelto, senza niente di scritto: il modulo propone domani: {v}')
            await tocca(12); await D.fill('#fmEn', 'Visita'); v = await il(23, False); atteso(v == ['Visita', G(12, 'T19:00')], f'un giorno già passato toccato per scriverci invece resta, anche il giorno dopo: {v}')
        await asyncio.gather(date_passate(), da_zero(), giorno_passato())
        atteso(not eR and not eB and not eC and not eD, f'nessun errore: {eR} {eB} {eC} {eD}'); await b.close()
    print('fatta: calendario, il testo non si perde')
asyncio.run(main())
