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
RESTA = "x => Object.keys(localStorage).filter(k => localStorage.getItem(k).includes(x))"
async def giro(P, chi, marco):
    eventi = lambda: P.evaluate("() => FM.mio().cene.map(x => [x.n, x.q, x.d, x.x, x.k, x.per === 'tutti' ? 'tutti' : x.per.slice().sort().join()])")
    async def vai(dove):
        await P.click(f'#fmTab [data-t={dove}]' if marco else f'nav [data-k={"casa" if dove == "oggi" else dove}]'); await P.wait_for_timeout(300)
    async def linguetta(k): await P.click(f'[data-pag="{k}"]'); await P.wait_for_timeout(650)
    async def riapri():
        await P.reload(); await P.wait_for_timeout(1200); await P.evaluate(TOGLI); await P.evaluate("() => document.querySelectorAll('#pop').forEach(x => x.hidden = true)"); await vai('calendario')
    await P.evaluate(TOGLI); await vai('calendario'); await linguetta(1); vuoto = await P.evaluate(MODULO)
    atteso(vuoto[0] == '' and vuoto[4:] == ['cena', 'tutti'] and not await P.evaluate(TASTO, 'nomod'), f'{chi}: il modulo nuovo parte vuoto, senza tasti in più: {vuoto}')

    # ---- 1. si cambia pagina a metà ----
    await P.fill('#fmEn', 'Pizza "da Gino"'); await P.fill('#fmCd', 'in <centro>'); await P.fill('#fmCx', 'portare i giochi'); await P.click('[data-tipo=sport]'); await P.click('.persone[data-gruppo="cal"] [data-pers=c]')
    scritto = ['Pizza "da Gino"', vuoto[1], 'in <centro>', 'portare i giochi', 'sport', 'c']; atteso(await P.evaluate(MODULO) == scritto, f'{chi}: la prova ha riempito il modulo: {await P.evaluate(MODULO)}')
    await vai('oggi'); await vai('calendario'); v = await P.evaluate(MODULO); atteso(v == scritto, f'{chi}: cambiando pagina il testo resta: {v}'); atteso(await P.evaluate(APERTO) == '＋ Nuovo', f'{chi}: e si torna lì dove si scriveva')
    atteso(not await P.evaluate("() => JSON.stringify(FM.mio()).includes('Gino')"), f'{chi}: finché non si salva resta su questo telefono')

    # ---- 2. nella stessa pagina: un giorno, le frecce del mese, «Tutti i prossimi». Il giorno non toccato a mano segue quello scelto, l'ora scritta a mano resta ----
    g = await P.evaluate("() => [...document.querySelectorAll('.cal-g [data-g]')].map(x => x.dataset.g)"); await P.click(f'.cal-g [data-g="{g[11]}"]'); await P.wait_for_timeout(250); await linguetta(1); v = await P.evaluate(MODULO)
    atteso(v == scritto[:1] + [g[11] + 'T19:00'] + scritto[2:], f'{chi}: toccando un giorno resta il testo, e la data è quella del giorno: {v}')
    q = TRA(5, '18:30'); await P.fill('#fmCq', q); await P.click('[data-mese="1"]'); await P.wait_for_timeout(250); await linguetta(1); v = await P.evaluate(MODULO); atteso(v == scritto[:1] + [q] + scritto[2:], f'{chi}: con le frecce del mese resta tutto, anche la data messa a mano: {v}')
    await P.click('[data-mese="-1"]'); await P.wait_for_timeout(250); await P.click(f'.cal-g [data-g="{g[3]}"]'); await P.wait_for_timeout(250); await linguetta(1); v = await P.evaluate(MODULO); atteso(v[1] == q, f'{chi}: la data messa a mano non la cambia un giorno guardato dopo: {v}')
    await P.fill('#fmCq', ''); await vai('oggi'); await vai('calendario'); v = await P.evaluate(MODULO); atteso(v == scritto[:1] + [g[3] + 'T19:00'] + scritto[2:], f'{chi}: svuotata, la data torna quella di partenza e il resto rimane: {v}'); await P.fill('#fmCq', q)

    # ---- 3. un avviso toccato, l'app chiusa e riaperta ----
    await P.evaluate("() => dispatchEvent(new CustomEvent('fm-campana', { detail: 'messaggi' }))"); await P.wait_for_timeout(300); await vai('calendario'); await linguetta(1); v = await P.evaluate(MODULO); atteso(v == scritto[:1] + [q] + scritto[2:], f'{chi}: toccando un avviso il testo resta: {v}')
    await riapri(); await linguetta(1); v = await P.evaluate(MODULO); atteso(v == scritto[:1] + [q] + scritto[2:], f'{chi}: chiusa e riaperta l\'app il testo c\'è ancora: {v}')

    # ---- 4. un altro appuntamento da cambiare non si mescola con quello nuovo ----
    eid = await P.evaluate("q => FM.nuovoEvento({ k: 'festa', n: 'Festa vecchia', q, d: 'a casa', x: 'nota', per: ['c'] }).id", TRA(3, '20:00')); await vai('oggi'); await vai('calendario'); await linguetta(0); await P.click(f'[data-modev="{eid}"]'); await P.wait_for_timeout(650); v = await P.evaluate(MODULO)
    atteso(v == ['Festa vecchia', TRA(3, '20:00'), 'a casa', 'nota', 'festa', 'c'], f'{chi}: «✏️» mostra l\'appuntamento, non il testo di quello nuovo: {v}')
    await P.fill('#fmEn', 'Festa rifatta'); await P.fill('#fmCx', ''); await vai('oggi'); await vai('calendario'); v = await P.evaluate(MODULO)
    atteso(v == ['Festa rifatta', TRA(3, '20:00'), 'a casa', '', 'festa', 'c'] and await P.evaluate(APERTO) == '✏️ Modifica', f'{chi}: cambiando pagina resta anche la modifica a metà, con quello che si è cancellato: {v}')
    # intanto l'altro dispositivo di Marco (o un'altra strada) cambia il posto: quello che non si è toccato qui è quello di adesso
    await P.evaluate("([id, q]) => { const x = FM.mio().cene.find(y => y.id === id); FM.modificaEvento(id, { k: x.k, n: x.n, q, d: 'in giardino', x: x.x, per: x.per }); }", [eid, TRA(4, '21:00')]); await vai('oggi'); await vai('calendario'); v = await P.evaluate(MODULO)
    atteso(v == ['Festa rifatta', TRA(4, '21:00'), 'in giardino', '', 'festa', 'c'], f'{chi}: i campi non toccati seguono l\'appuntamento di adesso: {v}')
    await riapri(); await linguetta(1); v = await P.evaluate(MODULO); atteso(v == scritto[:1] + [q] + scritto[2:] and await P.evaluate(APERTO) == '＋ Nuovo', f'{chi}: riaperta l\'app «＋ Nuovo» ha il suo testo: {v}')
    await linguetta(0); await P.click(f'[data-modev="{eid}"]'); await P.wait_for_timeout(650); v = await P.evaluate(MODULO); atteso(v[0] == 'Festa rifatta' and v[3] == '', f'{chi}: e con «✏️» si ritrova la modifica a metà: {v}')
    await P.click('[data-a=nomod]'); await P.wait_for_timeout(300); await P.click(f'[data-modev="{eid}"]'); await P.wait_for_timeout(650); v = await P.evaluate(MODULO); atteso(v == ['Festa vecchia', TRA(4, '21:00'), 'in giardino', 'nota', 'festa', 'c'], f'{chi}: «Lascia com\'era» butta via la modifica: {v}')
    await P.fill('#fmEn', 'Festa nuova'); await P.click('[data-a=nuovo]'); await P.wait_for_timeout(400); atteso(['Festa nuova', TRA(4, '21:00'), 'in giardino', 'nota', 'festa', 'c'] in await eventi(), f'{chi}: la modifica salvata vale: {await eventi()}')
    await P.click(f'[data-modev="{eid}"]'); await P.wait_for_timeout(650); await P.fill('#fmCd', 'posto lasciato a metà'); await linguetta(0); await P.click(f'[data-ann="{eid}"]'); await P.wait_for_timeout(300)

    # ---- 5. salvato l'appuntamento nuovo il modulo torna vuoto e non resta niente da parte ----
    await linguetta(1); v = await P.evaluate(MODULO); atteso(v == scritto[:1] + [q] + scritto[2:], f'{chi}: tolto l\'altro, «＋ Nuovo» ha ancora il suo testo: {v}')
    await P.click('[data-a=nuovo]'); await P.wait_for_timeout(400); atteso([scritto[0], q] + scritto[2:] in await eventi(), f'{chi}: si salva quello che si era scritto: {await eventi()}')
    await linguetta(1); v = await P.evaluate(MODULO); atteso(v[0] == '' and v[2:] == ['', '', 'cena', 'tutti'], f'{chi}: dopo averlo salvato il modulo è vuoto: {v}'); await vai('oggi'); await vai('calendario'); await linguetta(1); v = await P.evaluate(MODULO); atteso(v[0] == '' and v[2:] == ['', '', 'cena', 'tutti'], f'{chi}: e resta vuoto cambiando pagina: {v}')
    atteso(not [k for k in await P.evaluate(RESTA, 'posto lasciato') if 'bozze' in k] and not [k for k in await P.evaluate(RESTA, 'Gino') if 'bozze' in k], f'{chi}: di un appuntamento salvato o tolto non resta la bozza')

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
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); B, eB = await persona(b, R, 'b'); C, eC = await persona(b, R, 'c'); await allinea(R, B, C, R)
        await asyncio.gather(giro(B, 'app di famiglia', False), giro(R, 'app di Marco', True))
        # ---- 7. «Riparti da zero»: il telefono riparte vuoto, bozze comprese ----
        await B.evaluate("() => apri('calendario')"); await B.click('[data-pag="1"]'); await B.wait_for_timeout(650); await B.fill('#fmEn', 'Scritto da chi c\'era prima'); await R.evaluate("() => FM.azzeraIngresso('b')"); link = await R.evaluate("() => FM.linkInstallazione('b')")
        await B.evaluate("l => FM.collega(l, 'b')", link); await B.wait_for_timeout(300); resta = await B.evaluate(RESTA, "Scritto da chi c'era prima"); atteso(not resta, f'ripartendo da zero non resta il testo di chi c\'era prima: {resta}')
        atteso(not eR and not eB and not eC, f'nessun errore: {eR} {eB} {eC}'); await b.close()
    print('fatta: calendario, il testo non si perde')
asyncio.run(main())
