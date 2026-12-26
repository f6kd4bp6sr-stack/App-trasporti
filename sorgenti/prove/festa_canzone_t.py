import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio
"""La canzoncina del compleanno (26/12/2026): «Tanti auguri a te» suonata nota per nota dal motore dei suoni dell'app (FM.suoni: nessun file audio),
con un timbro da carillon come la canzone della pagina di Natale. Parte insieme alla festa vera e propria (coriandoli e palloncini): per chi festeggia
al tocco che spegne le candeline; negli altri casi solo se l'audio è già sveglio (la festa aperta con un tocco: «Rivedi la festa», «Prova la festa»),
perché l'iPhone lascia suonare solo dopo un tocco. Finché suona la festa resta aperta, poi si chiude da sola come prima; un tocco chiude subito e la
musica tace. Rispetta «Suoni» spenti, tace se si esce dall'app, non riparte girando lo schermo, non c'è con «Riduci movimento» né nei fuochi di Natale.
In fondo la si ascolta «coi numeri»: la stessa ricetta resa su un audio fuori linea, e si controllano le note, la durata e il volume.
Il tempo della scena lo fa avanzare la prova (come in festa_scena_t); quello della musica è quello vero dell'audio. Nomi inventati."""
# il tempo della scena in mano alla prova; il limite di sicurezza (20 s) si può accorciare; si contano gli ascoltatori rimasti; «via» finge l'app in secondo piano
MANO = """() => { const w = window._m = { ora: 0, coda: [], n: 0, limite: 20000, su: new Set(), chiuse: 0 }, st = window.setTimeout, doc = document;
  window.setTimeout = (f, ms, ...a) => st(f, ms === 20000 ? w.limite : ms, ...a);
  window.requestAnimationFrame = f => { w.coda.push([++w.n, f]); return w.n; }; window.cancelAnimationFrame = id => { w.coda = w.coda.filter(c => c[0] !== id); };
  w.avanti = ms => { for (const fine = w.ora + ms; w.ora < fine;) { w.ora = Math.min(fine, w.ora + 50); w.coda.splice(0).forEach(c => c[1](w.ora)); } };
  for (const o of [window, doc]) { const su = o.addEventListener.bind(o), giu = o.removeEventListener.bind(o); o.addEventListener = (t, f, x) => { if (t === 'resize' || t === 'visibilitychange') w.su.add(f); su(t, f, x); }; o.removeEventListener = (t, f, x) => { w.su.delete(f); giu(t, f, x); }; }
  w.via = v => { Object.defineProperty(doc, 'hidden', { configurable: true, get: () => v }); Object.defineProperty(doc, 'visibilityState', { configurable: true, get: () => v ? 'hidden' : 'visible' }); doc.dispatchEvent(new Event('visibilitychange')); };
  w.apri = o => { w.chiuse = 0; FM_FESTA.mostra(o, () => { w.chiuse++; }); }; w.c = () => !!document.querySelector('.fm-festa'); w.aperta = () => w.c() && !document.querySelector('.fm-festa').classList.contains('via'); }"""
QUANTE = "FM.suoni.registro().filter(x => x === 'auguri').length"  # quante volte è stata chiesta la canzoncina
RESTA = "FM.suoni.resta ? FM.suoni.resta() : -1"                   # quanti millesimi mancano alla fine (0 = non sta suonando)
# l'audio fuori linea: al posto dell'audio vero una registrazione di 15 secondi, che la ricetta riempie come farebbe sul telefono
FUORI = """() => { const Vero = window.OfflineAudioContext; window.AudioContext = window.webkitAudioContext = function () { const c = new Vero(2, 44100 * 15, 44100);
  Object.defineProperty(c, 'state', { get: () => 'running' }); c.resume = () => Promise.resolve(); c.close = () => Promise.resolve(); window._off = c; return c; }; }"""
# che cosa si sente: il picco, fin quando c'è suono, e la melodia: ogni 40 millesimi (ascoltandone 80) la nota più forte fra re5 e re6 (le note della canzoncina), tolte le ripetizioni
ASCOLTA = """async () => { if (!window._off) return null; const b = await window._off.startRendering(), sr = b.sampleRate, a = b.getChannelData(0), z = b.getChannelData(1), n = a.length;
  let picco = 0, ultimo = 0; for (let i = 0; i < n; i++) { const v = Math.max(Math.abs(a[i]), Math.abs(z[i])); if (v > picco) picco = v; if (v > .01) ultimo = i; }
  const note = []; for (let m = 74; m <= 86; m++) note.push(m); const hz = m => 440 * Math.pow(2, (m - 69) / 12), L = Math.round(sr * .08), P = Math.round(sr * .04), seq = []; let prima = -1, volte = 0;
  for (let s = 0; s + L <= n; s += P) { let e = 0; for (let i = s; i < s + L; i++) e += a[i] * a[i]; if (e / L < 1e-5) { prima = -1; volte = 0; continue; }
    let meglio = -1, forza = 0; for (const m of note) { const w = 2 * Math.PI * hz(m) / sr; let re = 0, im = 0; for (let i = 0; i < L; i++) { const v = a[s + i] * (.5 - .5 * Math.cos(2 * Math.PI * i / L)); re += v * Math.cos(w * i); im += v * Math.sin(w * i); } const p = re * re + im * im; if (p > forza) { forza = p; meglio = m; } }
    if (meglio === prima) volte++; else { prima = meglio; volte = 1; } if (volte === 2 && seq[seq.length - 1] !== meglio) seq.push(meglio); }
  return { picco: Math.round(picco * 1000) / 1000, fino: Math.round(ultimo / sr * 10) / 10, seq }; }"""
# «Tanti auguri a te» in sol: re re mi re sol fa♯ · re re mi re la sol · re re RE si sol fa♯ mi · DO DO si sol la sol (le note uguali di fila contano una volta)
MELODIA = [74, 76, 74, 79, 78, 74, 76, 74, 81, 79, 74, 86, 83, 79, 78, 76, 84, 83, 79, 81, 79]
VERDE = '#1e9e5a'
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await ctx3(b); await R.context.route(re.compile('espn'), lambda r: r.abort()); await R.set_viewport_size({'width': 393, 'height': 852})
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x => x.hidden = true)"); await R.evaluate(MANO)
        js = R.evaluate
        async def avanti(ms): await js("ms => _m.avanti(ms)", ms)
        async def dito(): await R.mouse.click(196, 640)  # un tocco vero (sveglia l'audio, come sul telefono), in mezzo alla festa
        async def chiusa(ms=2500):
            """la festa si è chiusa (entro ms) e l'app è stata avvisata una volta sola"""
            for _ in range(ms // 50):
                if not await js("_m.c()"): return await js("_m.chiuse") == 1
                await R.wait_for_timeout(50)
            return False
        IO = {'scena': 'torta', 'tu': True, 'anni': 12, 'colore': VERDE, 'titolo': 'Tanti auguri, Carlo!', 'sotto': 'Una riga'}; ALTRI = {**IO, 'tu': False, 'titolo': 'Oggi è il compleanno di Carlo!'}; prima = await js("_m.su.size")
        atteso('auguri' in await js("FM.suoni.nomi()"), 'fra i suoni dell\'app c\'è la canzoncina del compleanno: ' + str(await js("FM.suoni.nomi()")))
        atteso('compleann' in await js("FM.suoni.scheda()"), 'la scheda «Suoni» delle Impostazioni dice che c\'è anche la canzoncina dei compleanni (lì si spegne)')

        # 1. la festa si apre da sola (nessun tocco prima): l'audio dorme, e senza un tocco non suona niente. Gli altri: finale da solo, muto, e la festa dura come prima
        await js("o => _m.apri(o)", ALTRI); await avanti(4600); atteso(await js(QUANTE) == 0 and await js(RESTA) == 0 and await js("FM.suoni.stato()") != 'running', f'gli altri, festa aperta da sola: al finale non suona niente e l\'audio non viene nemmeno toccato: {await js(QUANTE)} {await js(RESTA)} «{await js("FM.suoni.stato()")}»')
        await avanti(5900); atteso(await js("_m.aperta()"), 'gli altri, senza canzoncina: a 10,5 secondi la festa è ancora aperta'); await avanti(600); atteso(await chiusa(), 'e poco dopo si chiude da sola, come prima')
        # 2. chi festeggia: prima del tocco niente; il tocco che spegne le candeline fa partire la canzoncina, una volta sola, e dura fra 10 e 13 secondi
        await js("() => { _m.limite = 4000; }"); await js("o => _m.apri(o)", IO); await avanti(3600); atteso(await js(QUANTE) == 0 and await js(RESTA) == 0, 'chi festeggia: finché non tocca non suona niente')
        t0 = asyncio.get_event_loop().time(); await dito(); await R.wait_for_timeout(700); r = await js(RESTA); print('canzoncina: restano', r, 'millesimi · audio', await js("FM.suoni.stato()"))
        atteso(await js(QUANTE) == 1 and await js("FM.suoni.stato()") == 'running', f'il tocco che spegne le candeline fa partire la canzoncina, una volta: {await js(QUANTE)}')
        atteso(9300 <= r <= 12500, f'la canzoncina dura fra 10 e 13 secondi (ne restano {r} millesimi dopo 0,7 secondi)')
        # 3. finché suona la festa resta aperta: passati i sei secondi e mezzo di prima, e anche il limite di sicurezza (qui accorciato a 4 secondi)
        await avanti(600); await avanti(6600); atteso(await js("_m.aperta()") and await js(RESTA) > 3000, f'finché suona la festa resta aperta (prima si chiudeva sei secondi e mezzo dopo le candeline): restano {await js(RESTA)}')
        # 4. girando lo schermo la scena si rifà (e ripassa dal finale): la canzoncina non riparte
        await R.set_viewport_size({'width': 852, 'height': 393}); await R.wait_for_timeout(400); await avanti(100); await R.set_viewport_size({'width': 393, 'height': 852}); await R.wait_for_timeout(400); await avanti(100)
        atteso(await js(QUANTE) == 1 and await js("_m.aperta()"), f'girando lo schermo la canzoncina non riparte e la festa resta: {await js(QUANTE)}')
        while asyncio.get_event_loop().time() - t0 < 5.2: await R.wait_for_timeout(100)
        atteso(await js("_m.aperta()"), 'il limite di sicurezza non taglia la canzoncina a metà')
        # 5. finita la canzoncina la festa si chiude da sola, e non resta niente acceso
        for _ in range(200):
            if await js(RESTA) <= 0: break
            await R.wait_for_timeout(100)
        dur = asyncio.get_event_loop().time() - t0; await avanti(100); ok = await chiusa(); print('dal tocco alla fine: %.1f secondi' % dur)
        atteso(ok and 10 <= dur <= 14, 'finita la canzoncina la festa si chiude da sola: %.1f secondi dal tocco' % dur)
        await avanti(300); v = await js("() => [_m.su.size, _m.coda.length]"); atteso(v == [prima, 0] and await js(RESTA) == 0, f'chiusa la festa non resta niente acceso: prima {prima}, dopo {v}')
        # 6. un tocco («Tocca per entrare») chiude subito, e la canzoncina tace
        await js("() => { _m.limite = 20000; }"); await js("o => _m.apri(o)", IO); await avanti(3600); await dito(); await R.wait_for_timeout(600); await avanti(1700); r = await js(RESTA); await dito()
        atteso(r > 5000 and await chiusa() and await js(RESTA) == 0, f'un tocco chiude la festa e la canzoncina tace (ne restavano {r} millesimi)')
        # 7. gli altri, con l'audio già sveglio (la festa aperta da un tocco, come «Rivedi la festa»): la canzoncina parte al finale
        n0 = await js(QUANTE); await js("o => _m.apri(o)", ALTRI); await avanti(4200); atteso(await js(QUANTE) == n0, 'gli altri: prima del finale niente'); await avanti(200); await R.wait_for_timeout(300); r = await js(RESTA)
        atteso(await js(QUANTE) == n0 + 1 and r > 9300, f'gli altri, audio sveglio: al finale parte la canzoncina: {await js(QUANTE) - n0}, restano {r}')
        await avanti(6600); atteso(await js("_m.aperta()"), 'e la festa resta aperta finché suona'); await dito(); atteso(await chiusa() and await js(RESTA) == 0, 'un tocco la chiude e la musica tace')
        # 8. si esce dall'app mentre suona: l'audio si chiude (come per ogni suono); tornando la festa c'è ancora, la canzoncina non riparte, e la festa finisce come prima
        n0 = await js(QUANTE); await js("o => _m.apri(o)", IO); await avanti(3600); await dito(); await R.wait_for_timeout(600); await avanti(700); atteso(await js(RESTA) > 5000, 'sta suonando')
        await js("_m.via(true)"); await R.wait_for_timeout(200); atteso(await js("FM.suoni.stato()") == '' and await js(RESTA) == 0, f'uscendo dall\'app la canzoncina tace: «{await js("FM.suoni.stato()")}» {await js(RESTA)}')
        await js("_m.via(false)"); await R.wait_for_timeout(300); atteso(await js("_m.aperta()") and await js(QUANTE) == n0 + 1, 'tornando la festa c\'è ancora e la canzoncina non riparte'); await avanti(6400); atteso(await chiusa(), 'poi la festa finisce da sola, come prima')
        # 9. «Suoni» spenti nelle Impostazioni: niente canzoncina, e la festa dura come prima
        await js("FM.suoni.imposta(false)"); await js("o => _m.apri(o)", IO); await avanti(3600); await dito(); await R.wait_for_timeout(500); await avanti(520 + 6100)
        atteso(await js(RESTA) == 0 and await js("_m.aperta()"), 'suoni spenti: nessuna canzoncina, e sei secondi dopo le candeline la festa è ancora lì'); await avanti(700); atteso(await chiusa(), 'suoni spenti: poi si chiude da sola, come prima'); await js("FM.suoni.imposta(true)")
        # 10. «Riduci movimento» (scena ferma, un tocco chiude) e i fuochi di Natale: nessuna canzoncina
        n0 = await js(QUANTE); await R.emulate_media(reduced_motion='reduce'); await js("o => _m.apri(o)", IO); await R.wait_for_timeout(300); await dito(); atteso(await chiusa() and await js(QUANTE) == n0 and await js(RESTA) == 0, '«Riduci movimento»: scena ferma, niente canzoncina'); await R.emulate_media(reduced_motion='no-preference')
        await js("o => _m.apri(o)", {'titolo': 'Buon Natale!', 'sotto': 'Una riga'}); await R.wait_for_timeout(2500); await dito(); atteso(await chiusa() and await js(QUANTE) == n0 and await js(RESTA) == 0, 'i fuochi di Natale restano senza canzoncina')
        atteso(await js("FM.suoni.collauda()") == [], 'tutte le ricette dei suoni, canzoncina compresa, si eseguono senza errori: ' + str(await js("FM.suoni.collauda()")))
        # 11. l'ascolto coi numeri: la stessa ricetta resa su un audio fuori linea. Le note sono quelle di «Tanti auguri a te», non gracchia, dura quanto dice
        A, eA = await ctx3(b); await A.add_init_script("(" + FUORI + ")()"); await A.context.route(re.compile('espn'), lambda r: r.abort()); await A.goto('http://localhost:8766/muoviti/'); await A.wait_for_timeout(800)
        parte = await A.evaluate("FM.suoni.suona('auguri', { sempre: true })"); detto = await A.evaluate(RESTA); s = await A.evaluate(ASCOLTA) or {'picco': 0, 'fino': 0, 'seq': []}; print('ascolto', parte, detto, s)
        atteso(bool(parte) and s['seq'] == MELODIA, f'le note sono quelle di «Tanti auguri a te»: {s["seq"]}')
        atteso(.2 <= s['picco'] <= .8, f'si sente bene e non gracchia (il picco sta fra 0,2 e 0,8 del massimo): {s["picco"]}')
        atteso(10 <= s['fino'] <= 13.5 and abs(detto / 1000 - s['fino']) <= 1.6, f'dura quanto dice: si sente per {s["fino"]} secondi, e la festa la aspetta per {detto / 1000}')
        print('errori', eR, eA); await b.close()
asyncio.run(main())
