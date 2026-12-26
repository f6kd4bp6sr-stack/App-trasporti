import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
import asyncio, io
from PIL import Image
"""La scena della torta ha profondità (festa.js, la stessa in tutte le app). Dietro la tela che si muove c'è un fondale fermo, disegnato una volta sola:
la parete e un tavolo in prospettiva (il disegno della tovaglia si infittisce andando verso il fondo). La torta si vede un po' dall'alto (il piatto è un ovale)
e fa un'ombra morbida sul tavolo, dalla parte opposta alla luce, che viene da sinistra. Dopo la festa i coriandoli si posano sul tavolo e ci restano,
mai sotto la scritta in basso né a ridosso (nemmeno su iPad, dove i pezzi sono più grandi), e senza ammucchiarsi lì sotto. Al finale i palloncini lontani
spuntano subito da dietro il tavolo. Se il disegno si rompe, anche a scena avviata, fondale e torta se ne vanno e restano il testo e «Tocca per entrare».
Se lo schermo gira il fondale si rifà alla misura nuova; se si esce dall'app e si torna, viene ridipinto (iOS può svuotare le tele di un'app in secondo piano).
Le scritte restano leggibili sopra il fondale su ogni schermo di riferimento, anche con le candeline accese (il momento più chiaro).
Il tempo lo fa avanzare la prova, un fotogramma alla volta (come in festa_scena_t). Nomi inventati."""
# il tempo in mano alla prova; in più si contano i disegni fatti sul fondale e, mentre la scena gira, le ombre sfocate (costose), le tele create
# e dove si posano i coriandoli (ogni rettangolo dipinto sul fondale a scena avviata: prima l'ombra del pezzo, poi il pezzo)
MANO = """() => { const w = window._m = { ora: 0, coda: [], n: 0, fondo: 0, sfocate: 0, tele: 0, gira: false, chiuse: 0, posati: [] }, P = CanvasRenderingContext2D.prototype, doc = document;
  window.requestAnimationFrame = f => { w.coda.push([++w.n, f]); return w.n; }; window.cancelAnimationFrame = id => { w.coda = w.coda.filter(c => c[0] !== id); };
  w.avanti = ms => { w.gira = true; for (const fine = w.ora + ms; w.ora < fine;) { w.ora = Math.min(fine, w.ora + 50); w.coda.splice(0).forEach(c => c[1](w.ora)); } w.gira = false; };
  for (const m of ['fillRect', 'fill', 'stroke', 'drawImage', 'clearRect', 'putImageData', 'fillText', 'strokeText']) { const v = P[m]; P[m] = function (...a) { if (this.canvas && this.canvas.classList && this.canvas.classList.contains('fondale')) { w.fondo++; if (m === 'fillRect' && w.gira) { const t = this.getTransform(), s = this.canvas.width / this.canvas.getBoundingClientRect().width; w.posati.push([t.e / s, t.f / s]); } } return v.apply(this, a); }; }
  const sb = Object.getOwnPropertyDescriptor(P, 'shadowBlur'); Object.defineProperty(P, 'shadowBlur', { configurable: true, get() { return sb.get.call(this); }, set(v) { if (v > 0 && w.gira) w.sfocate++; sb.set.call(this, v); } });
  const crea = doc.createElement.bind(doc); doc.createElement = (t, ...a) => { if (w.gira && String(t).toLowerCase() === 'canvas') w.tele++; return crea(t, ...a); };
  w.apri = o => { w.chiuse = 0; w.ora = 0; w.posati = []; FM_FESTA.mostra(o, () => { w.chiuse++; }); }; w.c = () => !!document.querySelector('.fm-festa'); w.tocca = () => document.querySelector('.fm-festa').click(); }"""
# che cosa c'è nella scena, in punti dello schermo: il fondale (dov'è, l'orlo del tavolo, quanto è fitto il disegno della tovaglia vicino e lontano, un'impronta dei suoi punti)
# e, sulla tela che si muove, il piatto (quanto è alto l'ovale rispetto a quanto è largo) e l'ombra attorno al piatto (quanta, quanto è sfumata, da che parte cade)
SCENA = """() => { const f = document.querySelector('.fm-festa'); if (!f) return null; const tele = [...f.querySelectorAll('canvas')], cv = tele[0], fo = f.querySelector('canvas.fondale'), W = f.clientWidth, H = f.clientHeight, o = { tele: tele.length, posto: tele.indexOf(fo), W, H };
  const tx = f.querySelector('.tx'); o.testo = tx ? tx.getBoundingClientRect().bottom - f.getBoundingClientRect().top : 0;
  if (fo && fo.width) { const st = getComputedStyle(fo), r = fo.getBoundingClientRect(), rf = f.getBoundingClientRect(), w = fo.width, h = fo.height, s = w / W, d = fo.getContext('2d').getImageData(0, 0, w, h).data, lum = i => .2126 * d[i] + .7152 * d[i + 1] + .0722 * d[i + 2];
    o.fondale = { dietro: +st.zIndex < 0, grande: Math.abs(r.width - W) < 1 && Math.abs(r.height - H) < 1 && Math.abs(r.left - rf.left) < 1 && Math.abs(r.top - rf.top) < 1, zitto: fo.getAttribute('aria-hidden') === 'true', nitido: s >= 1, quadro: Math.abs(w / W - h / H) < .02 };
    const riga = new Float64Array(h); for (let y = 0; y < h; y++) { let t = 0, n = 0; for (let x = 0; x < w; x += 3) { t += lum((y * w + x) * 4); n++; } riga[y] = t / n; }
    let orlo = 0, salto = 0; const p = Math.max(1, Math.round(2 * s)); for (let y = Math.round(h * .3); y < h - p - 1; y++) { const v = Math.abs(riga[y + p] - riga[y - p]); if (v > salto) { salto = v; orlo = y; } }
    /* il disegno della tovaglia lungo una riga: quanto stacca dal fondo (forza, in livelli di luminosità), quante volte cambia tono e ogni quanti punti si ripete (passo) */
    const disegno = y => { y = Math.min(h - 1, Math.round(y)); const L = new Float64Array(w), pre = new Float64Array(w + 1), V = new Float64Array(w), m = Math.round(30 * s); for (let x = 0; x < w; x++) { L[x] = lum((y * w + x) * 4); pre[x + 1] = pre[x] + L[x]; }
      let su = -1e9, giu = 1e9; for (let x = 0; x < w; x++) { const a = Math.max(0, x - m), b = Math.min(w, x + m + 1); V[x] = L[x] - (pre[b] - pre[a]) / (b - a); su = Math.max(su, V[x]); giu = Math.min(giu, V[x]); }
      const forza = su - giu, sg = Math.max(1.5, forza * .25), salite = []; let n = 0, segno = 0;
      for (let x = 0; x < w; x++) { if (V[x] > sg && segno <= 0) { if (segno) { n++; salite.push(x); } segno = 1; } else if (V[x] < -sg && segno >= 0) { if (segno) n++; segno = -1; } }
      const passi = salite.slice(1).map((x, i) => x - salite[i]).sort((a, b) => a - b); return { forza: +forza.toFixed(1), n, passo: passi.length ? Math.round(passi[passi.length >> 1] / s) : 0 }; };
    /* la tovaglia può essere a pallini: si guarda una fascia di righe e si tiene quella dove il disegno stacca di più */
    const fascia = y => { let m = { forza: 0, n: 0, passo: 0 }; for (let d = -16 * s; d <= 16 * s; d++) if (y + d > orlo + 2 * s && y + d < h) { const r = disegno(y + d); if (r.forza > m.forza) m = r; } return m; };
    let pieno = true; for (let i = 3; i < d.length; i += 4 * 97) if (d[i] !== 255) { pieno = false; break; }
    let imp = 0; for (let i = 0; i < d.length; i += 4 * 7) imp = (imp * 31 + d[i] + d[i + 1] * 3 + d[i + 2] * 7) >>> 0;
    o.tavolo = { orlo: Math.round(orlo / s), salto: +salto.toFixed(1), lontano: fascia(orlo + (h - orlo) * .1), vicino: fascia(orlo + (h - orlo) * .75), pieno }; o.impronta = imp; }
  if (cv && cv.width) { const w = cv.width, h = cv.height, s = w / W, d = cv.getContext('2d').getImageData(0, 0, w, h).data, larga = new Int32Array(h); let yb = -1;
    for (let y = h - 1; y >= 0; y--) { let a = -1, b = -1; for (let x = 0; x < w; x++) if (d[(y * w + x) * 4 + 3] > 250) { if (a < 0) a = x; b = x; } larga[y] = a < 0 ? 0 : b - a + 1; if (yb < 0 && larga[y] > 20 * s) yb = y; }
    let wmax = 0, yw = yb, cima = yb; for (let y = yb; y >= 0 && larga[y] > 0; y--) { wmax = Math.max(wmax, larga[y]); cima = y; } for (let y = yb; y >= cima; y--) if (larga[y] >= wmax * .99) { yw = y; break; }
    o.piatto = { largo: Math.round(wmax / s), base: Math.round(yw / s), fondo: Math.round(yb / s), ovale: wmax ? +((yb - yw) / (wmax / 2)).toFixed(3) : 0 };
    const posato = o.tavolo ? yb / s > o.tavolo.orlo : yb >= 0, y0 = posato ? Math.max(0, Math.round(yw - 90 * s)) : Math.round((o.tavolo ? o.tavolo.orlo : H / 2) * s), y1 = posato ? Math.min(h, yb + 50 * s) : h; /* finché il piatto non è sul tavolo si guarda tutto il tavolo, dall'orlo in giù */
    const alfe = new Map(); let n = 0, sx = 0; for (let y = y0; y < y1; y++) for (let x = 0; x < w; x++) { const i = (y * w + x) * 4, a = d[i + 3]; if (a > 12 && a < 245 && d[i] < 80 && d[i + 1] < 80 && d[i + 2] < 80) { n++; sx += x; alfe.set(a, (alfe.get(a) || 0) + 1); } }
    o.ombra = { area: Math.round(n / s / s), moda: n ? +(Math.max(...alfe.values()) / n).toFixed(2) : 1, dx: n ? Math.round(sx / n / s - W / 2) : 0 }; }
  return o; }"""
# i punti del fondale (uno ogni due, in ogni verso) per vedere dove cambia: i coriandoli posati
PUNTI = """() => { const fo = document.querySelector('.fm-festa canvas.fondale'); if (!fo || !fo.width) return null; const w = fo.width, h = fo.height, d = fo.getContext('2d').getImageData(0, 0, w, h).data, v = [];
  for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) { const i = (y * w + x) * 4; v.push(d[i] << 16 | d[i + 1] << 8 | d[i + 2]); } return { v, w: Math.ceil(w / 2), s: w / fo.getBoundingClientRect().width }; }"""
# quanto è dipinta la tela che si muove (punti non trasparenti): zero se è vuota o non c'è più
TELA = """() => { const cv = document.querySelector('.fm-festa canvas:not(.fondale)'); if (!cv || !cv.width || !cv.height) return 0; const d = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data, s = cv.width / cv.getBoundingClientRect().width;
  let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 8) n++; return Math.round(n / s / s); }"""
# prima del finale: si tengono da parte la tela che si muove e il fondale, per vedere dopo che cosa è arrivato (palloncini) e che cosa si è posato (coriandoli)
PRIMA = """() => { const f = document.querySelector('.fm-festa'), cv = f.querySelector('canvas'), fo = f.querySelector('canvas.fondale'); window._p0 = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data; window._f0 = fo.getContext('2d').getImageData(0, 0, fo.width, fo.height).data; }"""
# i palloncini sopra l'orlo del tavolo, ai lati: quante righe (in punti) hanno un tratto pieno nuovo lungo almeno «lungo» punti (un coriandolo è più corto), tra il testo e l'orlo
PALLONI = """([orlo, testo, lungo]) => { const f = document.querySelector('.fm-festa'), cv = f.querySelector('canvas'), w = cv.width, s = w / f.clientWidth, d = cv.getContext('2d').getImageData(0, 0, w, cv.height).data, p = window._p0; let righe = 0;
  for (let y = Math.round((testo + 4) * s); y < Math.round((orlo - 2) * s); y++) { let fila = 0, max = 0; for (let x = 0; x < w; x++) { const i = (y * w + x) * 4 + 3; if ((x < w * .3 || x > w * .7) && d[i] >= 200 && p[i] < 200) { if (++fila > max) max = fila; } else fila = 0; } if (max >= lungo * s) righe++; }
  return Math.round(righe / s); }"""
# i coriandoli posati (i punti del fondale cambiati da PRIMA): quanti, e quanto dista il più vicino dalle lettere della scritta in basso
POSATI = """() => { const f = document.querySelector('.fm-festa'), fo = f.querySelector('canvas.fondale'), w = fo.width, h = fo.height, s = w / f.clientWidth, A = window._f0, B = fo.getContext('2d').getImageData(0, 0, w, h).data;
  const g = document.createRange(); g.selectNodeContents(f.querySelector('small')); const r = g.getBoundingClientRect(), o = f.getBoundingClientRect(), q = [r.left - o.left, r.top - o.top, r.right - o.left, r.bottom - o.top]; let vicino = 99, tutti = 0;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = (y * w + x) * 4; if (A[i] === B[i] && A[i + 1] === B[i + 1] && A[i + 2] === B[i + 2]) continue; tutti++; const px = x / s, py = y / s; vicino = Math.min(vicino, Math.hypot(Math.max(q[0] - px, 0, px - q[2]), Math.max(q[1] - py, 0, py - q[3]))); }
  return { riga: q.map(Math.round), scritta: f.querySelector('small').textContent, H: f.clientHeight, vicino: +vicino.toFixed(1), posati: Math.round(tutti / s / s), pezzi: _m.posati.length / 2 }; }"""
# quanti coriandoli (contati uno per uno, vedi MANO) si sono posati nella fascia subito sotto la scritta in basso: da 7 a 25 punti più giù, larga come la scritta più 40 punti per parte
MUCCHIO = """() => { const f = document.querySelector('.fm-festa'), g = document.createRange(); g.selectNodeContents(f.querySelector('small')); const r = g.getBoundingClientRect(), o = f.getBoundingClientRect(), a = r.left - o.left - 40, z = r.right - o.left + 40, y = r.bottom - o.top;
  return _m.posati.filter((p, i) => i % 2 && p[0] >= a && p[0] <= z && p[1] > y + 7 && p[1] <= y + 25).length; }"""
SENZA_SCRITTE = '.fm-festa h1,.fm-festa p,.fm-festa small{color:transparent!important;-webkit-text-fill-color:transparent!important;text-shadow:none!important}'
def _lin(v):
    v /= 255; return v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4
def _lum(c): return .2126 * _lin(c[0]) + .7152 * _lin(c[1]) + .0722 * _lin(c[2])
def prospettiva(t):
    """il disegno della tovaglia si vede (stacca di almeno 4 livelli) sia lontano sia vicino, e lontano si ripete più fitto: il passo vicino è almeno 1,3 volte quello lontano"""
    l, v = (t or {}).get('lontano') or {}, (t or {}).get('vicino') or {}
    return bool(l) and bool(v) and min(l['forza'], v['forza']) >= 4 and v['n'] >= 4 and l['passo'] > 0 and v['passo'] >= l['passo'] * 1.3
async def leggibili(p):
    """il contrasto più basso di titolo, riga sotto e scritta in basso col fondo che hanno davvero sotto (fotografato senza le scritte), punto per punto"""
    cose = await p.evaluate("""() => [...document.querySelectorAll('.fm-festa h1, .fm-festa p:not(.vh), .fm-festa small')].map(e => { const g = document.createRange(); g.selectNodeContents(e); const r = g.getBoundingClientRect(), s = getComputedStyle(e);
      let op = 1; for (let a = e; a && !a.classList.contains('fm-festa'); a = a.parentElement) op *= +getComputedStyle(a).opacity; return { chi: e.tagName.toLowerCase(), x: r.left, y: r.top, w: r.width, h: r.height, c: s.color.match(/[\\d.]+/g).slice(0, 3).map(Number), op, corpo: parseFloat(s.fontSize) }; })""")
    st = await p.add_style_tag(content=SENZA_SCRITTE); await p.wait_for_timeout(120); out = {}
    for e in cose:
        im = Image.open(io.BytesIO(await p.screenshot(clip={'x': max(0, e['x']), 'y': max(0, e['y']), 'width': max(1, e['w']), 'height': max(1, e['h'])}))).convert('RGB'); peggio = 99
        for _, px in im.getcolors(im.width * im.height) or []:
            t = [e['op'] * e['c'][i] + (1 - e['op']) * px[i] for i in range(3)]; a, b = _lum(t), _lum(px); peggio = min(peggio, (max(a, b) + .05) / (min(a, b) + .05))
        out[e['chi']] = round(peggio, 2)
    await st.evaluate("e => e.remove()"); return out
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await ctx3(b); await R.context.route(re.compile('espn'), lambda r: r.abort()); await R.set_viewport_size({'width': 393, 'height': 852})
        await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(800); await R.evaluate("document.querySelectorAll('#pop').forEach(x => x.hidden = true)"); await R.evaluate(MANO)
        js = R.evaluate
        async def scena(): return await js(SCENA)
        async def avanti(ms): await js("ms => _m.avanti(ms)", ms)
        ALTRI = {'scena': 'torta', 'tu': False, 'anni': 12, 'colore': '#1e9e5a', 'titolo': 'Oggi è il compleanno di Carlo!', 'sotto': 'Una riga di auguri'}

        # 1. il fondale: una seconda tela ferma, dietro quella che si muove (che resta la prima: è quella che le altre prove guardano), grande come la scena
        await js("o => _m.apri(o)", ALTRI); await avanti(300); a = await scena(); print('inizio', a)
        fo = a.get('fondale') or {}
        atteso(a['tele'] == 2 and a['posto'] == 1, f"la festa ha due tele: quella che si muove, per prima, e il fondale: {a['tele']} tele, fondale al posto {a['posto']}")
        atteso(bool(fo) and fo['dietro'] and fo['grande'] and fo['quadro'] and fo['zitto'] and fo['nitido'], f'il fondale sta dietro, è grande come la scena, è nascosto a chi ascolta lo schermo e non è sgranato né stirato: {fo}')
        atteso(a.get('ombra', {}).get('area', 1) < 60, f"prima che arrivi la torta non c'è nessuna ombra sul tavolo: {a.get('ombra')}")
        # 2. parete e tavolo: il fondale è tutto dipinto, con un orlo netto (il tavolo contro la parete) più giù del testo
        t = a.get('tavolo') or {}
        atteso(bool(t) and t['pieno'] and t['salto'] >= 4 and a['testo'] + 40 < t['orlo'] < a['H'] * .9, f"il fondale è tutto dipinto e ha l'orlo del tavolo sotto il testo (che finisce a {a['testo']:.0f}): {t}")
        # 3. prospettiva: il disegno della tovaglia è più fitto lontano (vicino all'orlo) che vicino a chi guarda
        atteso(prospettiva(t), f'la tovaglia è in prospettiva: il disegno si vede e si infittisce verso il fondo (lontano {t.get("lontano")}, vicino {t.get("vicino")})')
        # 4. il fondale resta fermo mentre la scena gira: stessi punti, nessun disegno in più; niente ombre sfocate né tele nuove a ogni fotogramma
        prima = await js("_m.fondo"); await avanti(3600); c = await scena(); dopo = await js("() => [_m.fondo, _m.sfocate, _m.tele]"); print('accesa', c)
        atteso('impronta' in a and a.get('impronta') == c.get('impronta') and dopo[0] == prima, f"il fondale è disegnato una volta sola: impronta {a.get('impronta')} → {c.get('impronta')}, disegni {prima} → {dopo[0]}")
        atteso(dopo[1] == 0 and dopo[2] == 0, f'mentre gira la scena non usa ombre sfocate né crea tele nuove: {dopo[1:]}')
        # 5. la torta si vede un po' dall'alto: il piatto è un ovale alto almeno un sesto di quanto è largo; e sta sul tavolo, più giù dell'orlo
        pt = c.get('piatto') or {}
        atteso(bool(pt) and pt['largo'] > 200 and pt['ovale'] >= .18, f'il piatto si vede dall\'alto (un ovale, non una riga): {pt}')
        atteso(bool(pt) and bool(t) and t['orlo'] < pt['base'] - 20, f"la torta sta sul tavolo, più avanti dell'orlo: orlo {t.get('orlo')}, piatto {pt}")
        # 6. l'ombra: morbida (non una macchia tutta uguale) e dalla parte opposta alla luce, che viene da sinistra
        om = c.get('ombra') or {}
        atteso(bool(om) and om['area'] > 1500 and om['moda'] < .3, f"la torta fa un'ombra morbida sul tavolo: {om}")
        atteso(bool(om) and om['dx'] >= 8, f"l'ombra cade a destra (la luce viene da sinistra): {om}")
        # 7. i coriandoli si posano sul tavolo e ci restano: il fondale cambia solo lì, a pezzetti
        f0 = await js(PUNTI); await avanti(5400); f1 = await js(PUNTI); await avanti(900); f2 = await js(PUNTI); s9 = await scena()
        if f0 and f1 and f2:
            k = 4 / f0['s'] / f0['s']; orlo = (t.get('orlo') or 0) * f0['s'] / 2; cambiati = [i for i, v in enumerate(f1['v']) if v != f0['v'][i]]; sopra = sum(1 for i in cambiati if i // f0['w'] < orlo - 2); tornati = sum(1 for i in cambiati if f2['v'][i] == f0['v'][i])
            print('posati', round(len(cambiati) * k), 'sopra', sopra, 'tornati', tornati)
            atteso(150 < len(cambiati) * k < 9000, f'dopo la festa i coriandoli sono posati sul tavolo: {len(cambiati) * k:.0f} punti cambiati')
            atteso(sopra == 0, f'e solo sul tavolo, non sulla parete: {sopra} punti sopra l\'orlo'); atteso(tornati == 0, f'e ci restano: {tornati} spariti')
            # …e mai sotto la scritta in basso (le sue lettere, con due punti di margine): lì un coriandolo fermo la renderebbe illeggibile per sempre
            rg = await js("() => { const f = document.querySelector('.fm-festa'), g = document.createRange(); g.selectNodeContents(f.querySelector('small')); const r = g.getBoundingClientRect(), o = f.getBoundingClientRect(); return [r.left - o.left, r.top - o.top, r.right - o.left, r.bottom - o.top, f.querySelector('small').textContent]; }")
            p2 = 2 / f0['s']; sotto = sum(1 for i in cambiati if rg[0] - 2 <= (i % f0['w']) * p2 <= rg[2] + 2 and rg[1] - 2 <= (i // f0['w']) * p2 <= rg[3] + 2)
            atteso(rg[2] - rg[0] > 60 and sotto == 0, f'e mai sotto «{rg[4]}»: {sotto} punti cambiati dentro {[round(v) for v in rg[:4]]}')
        else: atteso(False, 'il fondale si legge prima e dopo la festa')
        atteso(await js("_m.c()") and bool(s9), 'la festa è ancora aperta'); await js("_m.tocca()"); await R.wait_for_timeout(900); atteso(not await js("_m.c()") and await js("_m.chiuse") == 1, 'e un tocco la chiude, fondale compreso')

        # 8. se il disegno si rompe la festa non resta a metà: il fondale se ne va, restano il testo e «Tocca per entrare» sullo sfondo di sempre, e un tocco chiude
        await js("() => { window._di = CanvasRenderingContext2D.prototype.drawImage; CanvasRenderingContext2D.prototype.drawImage = () => { throw new Error('disegno rotto (prova)'); }; }"); await js("o => _m.apri(o)", ALTRI); await avanti(300)
        r = await js("() => { const f = document.querySelector('.fm-festa'); return f ? { fondali: f.querySelectorAll('canvas.fondale').length, scritta: f.querySelector('small').textContent, tocca: f.classList.contains('tocca'), testo: f.classList.contains('su') } : null; }")
        atteso(bool(r) and r['fondali'] == 0 and r['scritta'] == 'Tocca per entrare' and r['tocca'] and r['testo'], f'disegno rotto: niente fondale a metà, restano il testo e «Tocca per entrare»: {r}')
        await js("() => { CanvasRenderingContext2D.prototype.drawImage = window._di; }"); await js("_m.tocca()"); await R.wait_for_timeout(900); atteso(not await js("_m.c()"), 'disegno rotto: un tocco chiude lo stesso')

        # 8b. …e nemmeno se si rompe a scena avviata (torta sul tavolo, candeline accese), nel disegno o nei conti del movimento: l'errore non esce,
        #     e non resta una torta ferma a metà senza tavolo (fondale e tela che si muove se ne vanno insieme)
        for come, rompi, ripara in (('nel disegno', "CanvasRenderingContext2D.prototype.drawImage = () => { throw new Error('disegno rotto (prova)'); }", "CanvasRenderingContext2D.prototype.drawImage = window._di"),
                                    ('nei conti', "window._ex = Math.exp; Math.exp = () => { throw new Error('conti rotti (prova)'); }", "Math.exp = window._ex")):
            await js("o => _m.apri(o)", ALTRI); await avanti(2500); piena = await js(TELA)
            uscito = await js("() => { %s; try { _m.avanti(100); return ''; } catch (e) { return String(e); } finally { %s; } }" % (rompi, ripara))
            r = await js("() => { const f = document.querySelector('.fm-festa'); return f ? { fondali: f.querySelectorAll('canvas.fondale').length, scritta: f.querySelector('small').textContent, tocca: f.classList.contains('tocca'), testo: f.classList.contains('su') } : null; }"); vuota = await js(TELA); print('rotto a metà', come, piena, '→', vuota, r, uscito)
            atteso(piena > 5000 and uscito == '' and bool(r) and r['fondali'] == 0 and r['scritta'] == 'Tocca per entrare' and r['tocca'] and r['testo'], f'rotto {come} a scena avviata (tela dipinta per {piena} punti): l\'errore non esce, via il fondale, restano il testo e «Tocca per entrare»: {r} {uscito}')
            atteso(vuota == 0, f'rotto {come} a scena avviata: non resta la torta ferma a metà senza il tavolo: {vuota} punti ancora dipinti')
            await js("_m.tocca()"); await R.wait_for_timeout(900); atteso(not await js("_m.c()"), f'rotto {come} a scena avviata: un tocco chiude lo stesso')

        # 8c. la festa intera di chi festeggia, coi bordi di sicurezza veri, su un telefono e su un iPad (pezzi più grandi): soffio a 4 secondi, finale mezzo secondo dopo
        cdp = await R.context.new_cdp_session(R); TU = {**ALTRI, 'tu': True, 'titolo': 'Tanti auguri, Carlo!'}
        for nome, w, h, (su, giu, lati), lungo in (('telefono e', 393, 852, (59, 34, 0), 24), ('iPad', 834, 1210, (24, 20, 0), 38)):
            await cdp.send('Emulation.setSafeAreaInsetsOverride', {'insets': {'top': su, 'topMax': su, 'bottom': giu, 'bottomMax': giu, 'left': lati, 'leftMax': lati, 'right': lati, 'rightMax': lati}})
            await R.set_viewport_size({'width': w, 'height': h}); await R.wait_for_timeout(250); await js("o => _m.apri(o)", TU); await avanti(4000); g = await scena(); await js("_m.tocca()"); await avanti(500); await js(PRIMA)
            # i palloncini lontani spuntano subito da dietro il tavolo (quelli vicini partono da sotto lo schermo: sopra l'orlo non arrivano prima di 1,7 secondi)
            await avanti(1550); pal = await js(PALLONI, [g['tavolo']['orlo'], g['testo'], lungo]); print(nome, 'palloncini sopra il tavolo a 1,5 s dal finale: righe', pal)
            atteso(pal >= 14, f'{nome}: un secondo e mezzo dopo il finale si vede già un palloncino sopra il tavolo ({pal} righe piene, ne servono 14)')
            # a fine festa: i coriandoli posati stanno ad almeno 4 punti dalle lettere della scritta in basso, e sotto la scritta non ce n'è un mucchio
            await avanti(4850); po = await js(POSATI); print(nome, 'posati', po)
            atteso(bool(po) and po['posati'] > 150 and po['scritta'] == 'Tocca per entrare' and po['vicino'] > 4, f'{nome}: a fine festa nessun coriandolo posato a meno di 4 punti da «Tocca per entrare»: {po}')
            mucchi = [await js(MUCCHIO)]
            if nome == 'iPad':
                # si esce dall'app e si torna: il fondale viene ridipinto com'era (qui lo si svuota a mano, come può fare iOS con le tele di un'app in secondo piano)
                i0 = (await scena())['impronta']; await js("() => { const fo = document.querySelector('.fm-festa canvas.fondale'); fo.width = fo.width; document.dispatchEvent(new Event('visibilitychange')); }"); z = await scena(); print(nome, 'ritorno', i0, z.get('impronta'), z.get('tavolo'))
                atteso(bool(z.get('tavolo')) and z['tavolo']['pieno'] and z.get('impronta') == i0, f"{nome}: al ritorno in primo piano il fondale è ridipinto com'era, coriandoli posati compresi: {i0} → {z.get('impronta')}, {z.get('tavolo')}")
                # lo schermo gira a festa aperta: il fondale si rifà alla misura nuova, non resta stirato
                await R.set_viewport_size({'width': h, 'height': w}); await R.wait_for_timeout(300); await avanti(50); z = await scena(); print(nome, 'girato', z)
                zf, zt, zp = z.get('fondale') or {}, z.get('tavolo') or {}, z.get('piatto') or {} # (la tovaglia qui non si misura: ci sono sopra i coriandoli posati)
                atteso(z['W'] == h and z['H'] == w and bool(zf) and zf['grande'] and zf['quadro'] and bool(zt) and zt['pieno'] and zt['salto'] >= 4 and bool(zp) and z['testo'] < zt['orlo'] < zp['base'], f"{nome} girato a festa aperta: il fondale si rifà alla misura nuova ({z['W']}×{z['H']}), tutto dipinto, col tavolo sotto la torta: {zf}, {zt}, piatto {zp}")
            atteso(await js("_m.c()"), f'{nome}: la festa è ancora aperta'); await js("_m.tocca()"); await R.wait_for_timeout(900); atteso(not await js("_m.c()"), f'{nome}: e un tocco la chiude')
            if nome == 'telefono e':
                # sotto la scritta i coriandoli non si ammucchiano: chi ci finirebbe sopra prosegue e si posa dove capita, non in fila subito sotto. In una festa sono una decina
                # di pezzi (troppo pochi per dire qualcosa): si contano su quattro feste diverse (una o due candeline, di chi festeggia o di un altro)
                for o in ({**TU, 'anni': 7}, ALTRI, {**ALTRI, 'anni': 7}):
                    await js("o => _m.apri(o)", o)
                    if o['tu']: await avanti(4000); await js("_m.tocca()"); await avanti(6900)
                    else: await avanti(10700)
                    mucchi.append(await js(MUCCHIO)); await js("_m.tocca()"); await R.wait_for_timeout(900); atteso(not await js("_m.c()"), f'{nome}: festa chiusa')
                print(nome, 'coriandoli subito sotto la scritta, in quattro feste:', mucchi)
                atteso(sum(mucchi) <= 45, f'{nome}: sotto la scritta i coriandoli non si ammucchiano: in quattro feste se ne posano {sum(mucchi)} nella fascia subito sotto ({mucchi}; al più 45)')

        # 9. su ogni schermo di riferimento, coi bordi di sicurezza veri: fondale e tavolo ci sono, la torta è sul tavolo con la sua ombra, e le scritte si leggono
        #    (torta ferma con «Riduci movimento»: candeline accese, il momento più chiaro). Contrasto: almeno 4,5 (regola WCAG per le scritte normali)
        await R.emulate_media(reduced_motion='reduce')
        for nome, w, h, (su, giu, lati) in (('telefono a', 402, 874, (62, 34, 0)), ('telefono b', 390, 844, (47, 34, 0)), ('telefono e', 393, 852, (59, 34, 0)), ('telefono di traverso', 874, 402, (0, 21, 62)), ('iPad', 834, 1210, (24, 20, 0)), ('iPad grande', 1032, 1376, (24, 20, 0)), ('iPad grande di traverso', 1376, 1032, (24, 20, 0))):
            await cdp.send('Emulation.setSafeAreaInsetsOverride', {'insets': {'top': su, 'topMax': su, 'bottom': giu, 'bottomMax': giu, 'left': lati, 'leftMax': lati, 'right': lati, 'rightMax': lati}})
            await R.set_viewport_size({'width': w, 'height': h}); await R.wait_for_timeout(250); await js("o => FM_FESTA.mostra(o)", ALTRI); await R.wait_for_timeout(700); g = await scena(); lg = await leggibili(R); print(nome, g, lg)
            t, pt, om = g.get('tavolo') or {}, g.get('piatto') or {}, g.get('ombra') or {}
            atteso(bool(t) and t['pieno'] and t['salto'] >= 4 and g['testo'] < t['orlo'] and prospettiva(t), f'{nome} ({w}×{h}): parete e tavolo in prospettiva: {t}')
            atteso(bool(pt) and bool(t) and pt['ovale'] >= .18 and t['orlo'] < pt['base'], f'{nome}: la torta è sul tavolo e si vede dall\'alto: {pt}, orlo {t.get("orlo")}')
            atteso(bool(om) and om['area'] > 150 and om['moda'] < .3 and om['dx'] > 0, f'{nome}: con la sua ombra, a destra: {om}')
            atteso(len(lg) == 3 and min(lg.values()) >= 4.5, f'{nome}: titolo, riga sotto e scritta in basso si leggono sul fondale (contrasto almeno 4,5): {lg}')
            await R.screenshot(path=os.path.join(TMP, 'fp_%s.png' % nome.replace(' ', '_')))
            await js("document.querySelector('.fm-festa').click()"); await R.wait_for_timeout(900); atteso(await R.locator('.fm-festa').count() == 0, f'{nome}: un tocco chiude')
        print('errori', eR); await b.close()
asyncio.run(main())
