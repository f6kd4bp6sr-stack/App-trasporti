import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio
"""La scena della torta, passo per passo (festa.js). Qui il tempo lo fa avanzare la prova, un fotogramma alla volta: si guarda la tela e si contano i punti
di glassa, cifre, fiamme, fumo, coriandoli e palloncini, senza aspettare e senza dipendere da quanto è veloce il computer. Poi le garanzie: la festa finisce
da sola, non resta mai aperta se il disegno si rompe, aspetta chi esce un attimo dall'app, e una volta chiusa non lascia niente acceso.
(festa_t prova le stesse cose come le vive una persona, col tempo vero e nelle app vere.)"""
# il tempo in mano alla prova: i fotogrammi aspettano «avanti(ms)»; il limite di sicurezza (20 s) si accorcia per non aspettarlo; si contano gli ascoltatori
MANO = """() => { const w = window._m = { ora: 0, coda: [], n: 0, limite: 20000, su: new Set(), chiuse: 0 }, st = window.setTimeout, doc = document;
  window.setTimeout = (f, ms, ...a) => st(f, ms === 20000 ? w.limite : ms, ...a);
  window.requestAnimationFrame = f => { w.coda.push([++w.n, f]); return w.n; }; window.cancelAnimationFrame = id => { w.coda = w.coda.filter(c => c[0] !== id); };
  w.avanti = ms => { for (const fine = w.ora + ms; w.ora < fine;) { w.ora = Math.min(fine, w.ora + 50); w.coda.splice(0).forEach(c => c[1](w.ora)); } };
  for (const o of [window, doc]) { const su = o.addEventListener.bind(o), giu = o.removeEventListener.bind(o); o.addEventListener = (t, f, x) => { if (t === 'resize' || t === 'visibilitychange') w.su.add(f); su(t, f, x); }; o.removeEventListener = (t, f, x) => { w.su.delete(f); giu(t, f, x); }; }
  w.via = v => { Object.defineProperty(doc, 'hidden', { configurable: true, get: () => v }); doc.dispatchEvent(new Event('visibilitychange')); };
  w.apri = o => { w.chiuse = 0; FM_FESTA.mostra(o, () => { w.chiuse++; }); }; w.c = () => !!document.querySelector('.fm-festa'); w.tocca = () => document.querySelector('.fm-festa').click(); }"""
# che cosa c'è sulla tela, in punti dello schermo: la glassa di un certo colore, il bordo delle cifre, la fiamma e il fumo sopra le cifre, le cose colorate ai lati (in mezzo e in basso) e in alto, sopra la torta
TELA = """col => { const f = document.querySelector('.fm-festa'), cv = f && f.querySelector('canvas'); if (!cv || !cv.width) return null;
  const w = cv.width, h = cv.height, s = w / f.clientWidth, d = cv.getContext('2d').getImageData(0, 0, w, h).data, q = [1, 3, 5].map(i => parseInt(col.slice(i, i + 2), 16)), n = { glassa: 0, cifre: 0, fiamme: 0, fumo: 0, lati: 0, basso: 0, alto: 0 };
  const pari = (i, c) => d[i + 3] > 250 && Math.abs(d[i] - c[0]) < 5 && Math.abs(d[i + 1] - c[1]) < 5 && Math.abs(d[i + 2] - c[2]) < 5; let x0 = w, x1 = 0, y0 = h;
  for (let i = 0; i < d.length; i += 4) { if (pari(i, q)) n.glassa++; if (pari(i, [138, 75, 18])) { n.cifre++; const x = (i / 4) % w; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, (i / 4 - x) / w); } }
  if (!n.cifre) { x0 = w * .3; x1 = w * .7; y0 = h * .53; }
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = (y * w + x) * 4, a = d[i + 3];
    if (x >= x0 && x <= x1 && y > y0 - 60 * s && y < y0 - 8 * s) { if (a > 240 && d[i] > 235 && d[i + 1] > 150) n.fiamme++; if (a > 12 && a < 235 && Math.abs(d[i] - d[i + 1]) < 26 && d[i + 2] >= d[i]) n.fumo++; }
    if (a > 240 && (x < w * .12 || x > w * .88)) { if (y > h * .3 && y < h * .8) n.lati++; else if (y >= h * .8) n.basso++; } if (a > 240 && y > h * .2 && y < h * .46) n.alto++; }
  for (const k in n) n[k] = Math.round(n[k] / s / s); return n; }"""
VERDE = '#1e9e5a'
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await ctx3(b); await R.context.route(re.compile('espn'), lambda r: r.abort()); await R.set_viewport_size({'width': 393, 'height': 852})
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x => x.hidden = true)"); await R.evaluate(MANO)
        # la canzoncina ha la sua prova (festa_canzone_t). Qui i suoni sono spenti: nel browser di prova anche un tocco finto sveglia l'audio (sull'iPhone no),
        # e con la musica la festa resta aperta finché suona: le durate misurate qui sotto sono quelle della scena da sola
        await R.evaluate("FM.suoni.imposta(false)")
        js = R.evaluate
        async def tela(col=VERDE): return await js(TELA, col)
        async def avanti(ms): await js("ms => _m.avanti(ms)", ms)
        async def chiusa(ms=2500):
            """la festa si è chiusa (entro ms) e l'app è stata avvisata una volta sola"""
            for _ in range(ms // 50):
                if not await js("_m.c()"): return await js("_m.chiuse") == 1
                await R.wait_for_timeout(50)
            return False
        IO = {'scena': 'torta', 'tu': True, 'anni': 12, 'colore': VERDE, 'titolo': 'Tanti auguri, Carlo!', 'sotto': 'Una riga'}; ALTRI = {**IO, 'tu': False}; prima = await js("_m.su.size")

        # 1. chi festeggia: la torta del suo colore, le cifre degli anni accese; un tocco dato prima che siano accese non le spegne
        await js("o => _m.apri(o)", IO); await avanti(1500); await js("_m.tocca()"); await avanti(2100); t = await tela(); print('accese', t)
        atteso(t['glassa'] > 3000, f'la glassa ha il colore della persona: {t}'); atteso(t['cifre'] > 300, f'le candeline sono le cifre degli anni: {t}'); atteso(t['fiamme'] > 500, f'accese (il tocco troppo presto non le ha spente): {t}'); atteso(t['lati'] < 50, f'ancora niente coriandoli né palloncini: {t}')
        # 2. il tocco le spegne: fumo; un secondo tocco subito dopo non chiude; poi coriandoli dai lati, palloncini dal basso
        await js("_m.tocca()"); await avanti(200); await js("_m.tocca()"); await avanti(400); s = await tela(); await avanti(250); c = await tela(); await avanti(150); await js("_m.tocca()"); await R.wait_for_timeout(750); print('spente', s, c)
        atteso(s['fiamme'] < 100, f'il tocco spegne le candeline: {s}'); atteso(max(s['fumo'], c['fumo']) > 200, f'e fanno fumo: {s} {c}'); atteso(c['lati'] > 150 and c['basso'] < t['basso'] + 100, f'partono i coriandoli dai lati: {c}'); atteso(await js("_m.c()"), 'un doppio tocco sulle candeline non chiude la festa')
        await avanti(1500); p = await tela(); print('festa', p); atteso(p['lati'] + p['basso'] > t['basso'] + 3000, f'e salgono i palloncini: {p}')
        await avanti(1200); p = await tela(); print('pioggia', p); atteso(p['alto'] > 100, f'mentre dall\'alto scende ancora qualche coriandolo: {p}'); await js("_m.tocca()"); atteso(await chiusa(), 'il tocco dopo chiude')
        # 3. una volta chiusa non resta niente acceso: né il disegno, né chi ascolta lo schermo che gira o l'app che va via
        await avanti(300); v = await js("() => [_m.su.size, _m.coda.length]"); atteso(v == [prima, 0], f'chiusa la festa non resta niente acceso (ascoltatori, disegno): prima {prima}, dopo {v}')
        # 4. senza toccare niente finisce da sola, senza bisogno del limite di sicurezza: chi festeggia vede le candeline spegnersi e la festa partire
        await js("() => { _m.limite = 1e9; }")
        for nome, o, dura in (('chi festeggia', IO, 14100), ('gli altri', ALTRI, 10800)):
            await js("o => _m.apri(o)", o); await avanti(dura - 300); atteso(await js("_m.c()") and not await js("document.querySelector('.fm-festa').classList.contains('via')"), f'{nome}: a {dura - 300} millesimi la festa è ancora aperta'); await avanti(700); atteso(await chiusa(), f'{nome}: senza toccare niente la festa finisce da sola')
        # 5. senza anni: cinque candeline al posto delle cifre, glassa rosa
        await js("o => _m.apri(o)", {'scena': 'torta', 'titolo': 'Due compleanni'}); await avanti(3300); t = await tela('#ff5fa2'); print('senza anni', t); atteso(t['cifre'] == 0 and t['fiamme'] > 300 and t['glassa'] > 3000, f'senza anni: cinque candeline accese, nessuna cifra: {t}')
        await avanti(200); await js("_m.tocca()"); atteso(await chiusa(), 'e un tocco chiude')
        # 6. il disegno si rompe e nessuno tocca: la festa si chiude lo stesso, col limite di sicurezza
        await js("() => { _m.limite = 400; window._di = CanvasRenderingContext2D.prototype.drawImage; CanvasRenderingContext2D.prototype.drawImage = () => { throw new Error('disegno rotto (prova)'); }; }"); await js("o => _m.apri(o)", IO); atteso(await chiusa(), 'disegno rotto, nessun tocco: si chiude da sola'); await js("() => { CanvasRenderingContext2D.prototype.drawImage = window._di; }")
        # 7. si esce dall'app a festa aperta (una telefonata) e si torna più tardi: la festa è ancora lì, dov'era; poi il limite riparte
        await js("o => { _m.limite = 1200; _m.apri(o); _m.avanti(1500); _m.via(true); }", IO); await R.wait_for_timeout(2300); atteso(await js("() => _m.c() && _m.chiuse === 0"), 'app in secondo piano più a lungo del limite: la festa aspetta')
        await js("_m.via(false)"); await R.wait_for_timeout(300); atteso(await js("() => _m.c() && !document.querySelector('.fm-festa').classList.contains('via')"), 'tornando nell\'app la festa c\'è ancora'); await avanti(2100); t = await tela(); atteso(t['fiamme'] > 500, f'e le candeline sono ancora da spegnere: {t}')
        atteso(await chiusa(4000), 'il limite di sicurezza riparte da quando si torna'); await avanti(300); v = await js("() => [_m.su.size, _m.coda.length]"); atteso(v == [prima, 0], f'e anche così non resta niente acceso: prima {prima}, dopo {v}')
        print('errori', eR); await b.close()
asyncio.run(main())
