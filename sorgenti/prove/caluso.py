"""Pezzi comuni delle prove di Caluso e Muoviti collegati (caluso_mezzi_t, caluso_casi_t, caluso_schermi_t). Non è una prova (non finisce per _t)."""
import os
_Q = os.path.dirname(os.path.abspath(__file__))
for _f in ('arrivo.py', 'leggibile.py'): exec(open(os.path.join(_Q, _f), encoding='utf-8').read())
GTT = {'chieste': [], 'fermo': None}
async def palina(route):
    m = re.search(r'(?:palina|stop)=(\w+)', route.request.url)
    if not m: return await route.abort()
    if GTT['fermo']: await GTT['fermo'].wait()
    GTT['chieste'].append(m.group(1)); await route.fulfill(json=[{'Linea': '19', 'Direzione': 'CORSO BOLZANO', 'Passaggi': '09:22;09:41;', 'PassaggiRT': ['09:22']}])
# che cosa si vede adesso: dove siamo, la ricerca, il foglio, le prime carte, il primo pezzo dell'elenco, le fermate che cadono nella parte libera della mappa
VEDI = """() => { const marco = typeof apri !== 'function', V = e => !!e && e.getClientRects().length > 0 && e.offsetHeight > 0, tr = marco ? FM_TAB() === 'muoviti' : pagina === 'trasporti', q = document.querySelector('header #vcQ'), cl = document.querySelector('#clCmd'),
    C = tr ? [...document.querySelectorAll('.vc-campo')].find(V) : null, c = C && C.querySelector('.vc-corpo'), m = C && C.querySelector('.fm-mappa'), s = m && m._mappa ? m._mappa.stato() : null, giu = C ? C.querySelector('.vc-striscia').getBoundingClientRect().top - C.getBoundingClientRect().top : 0, x = c && c.querySelector('[data-modulo]');
  return { trasporti: tr, su: c ? Math.round(c.scrollTop) : 0, cerca: tr && document.querySelector('.pgt [aria-selected=true], .pgt .on') ? document.querySelector('.pgt [aria-selected=true], .pgt .on').innerText.replace(/\\s+/g, ' ').trim() : '', q: V(q) ? q.value : null, foglio: C ? C.dataset.foglio : null, carte: c ? [...c.querySelectorAll('.vc-card')].map(k => [k.dataset.cod, k.querySelector('.vc-t b').textContent, k.querySelector('.stato').textContent, (k.querySelector('.vc-r') || {}).innerText || '']) : [],
    primo: c && c.firstElementChild ? c.firstElementChild.dataset.modulo || c.firstElementChild.className : '', riga: V(x) ? x.innerText.replace(/\\s+/g, ' ').trim() : '', alta: x ? x.offsetHeight : 0, viste: s ? s.segni.filter(g => g.x > 0 && g.x < C.clientWidth && g.y > 40 && g.y < giu).map(g => String(g.id)) : [],
    caluso: V(cl) && (marco ? FM_TAB() === 'oggi' : pagina === 'mio' && FM.sezioneAperta() === 'caluso'), tasto: (() => { const b = document.querySelector('#clLista [data-a=mezzi]'); return V(b) ? [b.innerText.replace(/\\s+/g, ' ').trim(), b.offsetHeight] : null; })(), tasti: [...document.querySelectorAll('#clLista .cl-az button')].map(b => { const r = b.getBoundingClientRect(), g = document.createRange(); g.selectNodeContents(b); return [Math.round(r.top), Math.round(r.height), new Set([...g.getClientRects()].map(q => Math.round(q.bottom / 10))).size]; }) }; }"""
FERMO = "() => Promise.all(document.getAnimations().filter(a => a.effect && a.effect.getComputedTiming().endTime !== Infinity).map(a => a.finished.catch(() => 0))).then(() => 0)" # il tema ha finito di cambiare colore
TRENI = "() => [[...document.querySelectorAll('#clCmd [aria-pressed=true]')].map(b => b.innerText.replace(/\\s+/g, ' ').trim()).join(), [...document.querySelectorAll('#clLista h3,#clLista .cl-g')].map(x => x.innerText.replace(/\\s+/g, ' ')).join(' | '), document.querySelectorAll('#clLista details[open]').length]" # com'è messa la pagina Caluso: verso, dove, giorno, corse aperte
SCORSO = "() => { const c = [...document.querySelectorAll('.vc-corpo')].find(e => e.getClientRects().length); c.scrollTop = 900; return Math.round(c.scrollTop); }"
MAPPA, LENTA = re.compile(r'/mappa/indice\.json'), {'porta': None}
async def lenta(route):
    if LENTA['porta']: await LENTA['porta'].wait()
    await route.continue_()
# quanti fotogrammi la mappa, pronta e con la ricerca scritta, si vede altrove (il salto dal centro di Torino a Porta Susa)
SALTI = """() => { window.salti = 0; const giro = () => { const C = [...document.querySelectorAll('.vc-campo')].find(e => e.getClientRects().length), m = C && C.querySelector('.fm-mappa'), s = m && m._mappa ? m._mappa.stato() : null, q = document.querySelector('header #vcQ');
  if (s && s.pronta && q && q.value === 'Porta Susa') { const g = s.segni.find(g => String(g.id) === '1300'); if (!g || g.x < 0 || g.x > s.w || g.y < 0 || g.y > s.h) salti++; } requestAnimationFrame(giro); }; giro(); }"""
GPS = "window.attesaGps = []; navigator.geolocation.getCurrentPosition = ok => attesaGps.push(ok);" # la posizione arriva quando lo dice la prova
# com'è messa «Cerca»: foglio, ricerca, stelle, fermate, quella scelta, avvisi aperti
FERME = "() => { const C = [...document.querySelectorAll('.vc-campo')].find(e => e.getClientRects().length), n = s => C ? C.querySelectorAll(s).length : -1; return [C ? C.dataset.foglio : '', (document.querySelector('header #vcQ') || {}).value, [...document.querySelectorAll('.vc-corpo .vc-star')].map(b => b.textContent).join(''), n('.vc-card'), n('.vc-card.sel'), n('.vc-avvl')]; }"
# l'elenco delle fermate mai arrivato: la richiesta cade finché sessionStorage.senzaElenco c'è (nell'app personale le richieste passano dal service worker, che la prova non vede)
MURO = "{ const f = window.fetch; window.fetch = (u, ...a) => sessionStorage.senzaElenco && String(u && u.url || u).includes('fermate.json') ? Promise.reject(new TypeError('Failed to fetch')) : f(u, ...a); }"
GUASTO = "() => { const b = [...document.querySelectorAll('[data-a=rifai]')].find(b => b.offsetHeight), k = [...document.querySelectorAll('.card')].find(e => e.offsetHeight && e.innerText.includes('ogni settimana')); return k ? [k.innerText.replace(/\\s+/g, ' ').trim(), b ? Math.round(b.offsetHeight) : 0] : null; }"
A_META = "([s, y]) => { const e = document.querySelector(s), S = e.closest('#fmRegia') || document.scrollingElement, m = () => { const r = e.getBoundingClientRect(); return r.top + r.height / 2; }; S.scrollTop += m() - y; return Math.round(m()); }" # porta un tasto a quell'altezza dello schermo
CROCE = 'header .vc-q button, header.vc-q button, #vcTesta button, #mvTesta button'
TRE_VISTE = "() => { const x = (" + VEDI + ")(); return x.carte.length > 2 && x.carte.slice(0, 3).every(c => x.viste.includes(c[0])); }" # le prime tre fermate sono sulla mappa
v = lambda P: P.evaluate(VEDI)
marco = lambda P: P.evaluate("typeof apri !== 'function'")
async def telefoni(b, chi='c', acceso=True):
    """l'app di Marco e quelle delle lettere indicate; acceso: il modulo Caluso dato a «c»"""
    R, e = await regia(b); pp, err = [R], [e]
    for k in chi: p, e = await persona(b, R, k); pp.append(p); err.append(e)
    for p in pp: p.set_default_timeout(6000); await p.context.route(re.compile(r'https://(www\.gtt|gpa\.madbob).*'), palina); await schermo(p, *TELEFONI['telefono a'])
    if acceso: await moduli(R, 'c', 'caluso'); await allinea(*pp[1:], R)
    return pp, err # gli errori di pagina, una lista per telefono (si riempiono strada facendo)
async def riapre(P, attesa=1200): await P.reload(); await P.wait_for_timeout(attesa); await P.evaluate(TOGLI); await P.evaluate("document.querySelectorAll('#pop').forEach(x => x.hidden = true)")
async def muoviti(P):
    """Muoviti dalla barra in basso, arrivando da un'altra pagina"""
    if await marco(P): await P.click('#fmTab [data-t=calendario]'); await P.click('#fmTab [data-t=muoviti]')
    else: await P.evaluate("() => apri('casa')"); await P.click('nav [data-k=trasporti]')
    await P.wait_for_selector('header #vcQ:visible'); await P.wait_for_timeout(500)
async def cerca(P, t): await P.click('header #vcQ'); await P.fill('header #vcQ', t); await P.wait_for_timeout(250); return await v(P)
async def caluso(P):
    """la pagina Caluso dal menu"""
    if await marco(P): await P.evaluate("() => [...document.querySelectorAll('#fmMenuBtn, #mvMenuBtn')].find(x => x.offsetHeight).click()"); await P.click('#fmMenuV [data-k="prova-caluso"]')
    else: await P.evaluate("() => { apri('casa'); apriAmpliamento('mio', 'caluso'); }")
    await P.wait_for_selector('#clLista'); await P.wait_for_timeout(200); return await v(P)
