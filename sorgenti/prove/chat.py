"""Pezzi comuni delle prove dei Messaggi (messaggi_rete_t, messaggi_lettura_t, messaggi_scrittura_t, messaggi_aspetto_t, messaggi_guida_t). Non è una prova (non finisce per _t).
Una famiglia inventata, GitHub finto, nessuna rete vera."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
CON_MESSAGGI = True # Regia dà il modulo «Messaggi» a ogni app che entra
NOMI = {'a': 'Anna', 'b': 'Bice', 'c': 'Carlo', 'd': 'Dario', 'e': 'Elena', 'f': 'Franco'}
TOGLI = "document.querySelectorAll('.benv,.fm-festa').forEach(x=>x.remove());"
SEGNO = "x => { const m = [...document.querySelectorAll('.thread .msg')].find(e => e.innerText.includes(x)); return m ? ((m.querySelector('.sp') || {}).innerText || '') : null; }"
async def ctx(b): # senza rete vera nemmeno per il Calcio
    P, e = await ctx3(b); await P.context.route(re.compile('espn'), lambda r: r.abort()); return P, e
async def regia(b, cfg=None, nomi=NOMI):
    """l'app di Marco: crea lo spazio di famiglia, oppure (cfg) è un secondo dispositivo della stessa persona"""
    R, e = await ctx(b); await R.goto('http://localhost:8766/muoviti/'); await R.wait_for_timeout(600)
    if cfg: await R.evaluate("([k, v]) => localStorage.setItem(k, v)", cfg); await R.reload(); await R.wait_for_timeout(1200)
    await R.evaluate("document.querySelectorAll('#pop').forEach(x=>x.hidden=true)")
    if not cfg:
        await R.click('#fmMenuBtn'); await R.click('#fmMenuV [data-k=collega]'); await R.fill('#fmTok', 'ghp_test'); await R.click('[data-a=crea]'); await R.wait_for_timeout(1000)
        await R.evaluate("n => { Object.entries(n).forEach(([k, v]) => FM.impostaNome(k, v)); return FM.sync(); }", nomi); await R.wait_for_timeout(300)
    return R, e
async def persona(b, R, k):
    P, e = await entra(b, R, k); await P.evaluate(TOGLI); return P, e
async def scrive(P, righe):
    """messaggi già scritti: [id, minuti fa, testo, a chi risponde (facoltativo)]"""
    await P.evaluate("""righe => { const m = FM.mio(); righe.forEach(([id, min, x, r]) => { const o = { id, t: Date.now() - min * 60000, a: 'tutti', x }; if (r) o.r = r; m.msgs.push(o); }); m.msgs.sort((a, b) => a.t - b.t); FM.profilo({}); return FM.sync(); }""", righe)
async def manda(P, *testi): await P.evaluate("testi => { testi.forEach(x => FM.invia(x)); return FM.sync(); }", list(testi)); await P.wait_for_timeout(150)
async def allinea(*pp):
    for p in pp: await p.evaluate("() => FM.sync()"); await p.wait_for_timeout(150)
async def stacca(P): await P.route('https://api.github.com/**', lambda r: r.abort('internetdisconnected')); await P.context.set_offline(True)
async def riattacca(P): await P.unroute('https://api.github.com/**'); await P.context.set_offline(False)
async def chat(P):
    """la chat aperta da capo, come toccando «Messaggi» nella barra"""
    await P.evaluate("() => { if (typeof apri === 'function') { apri('casa'); apri('messaggi'); } else { document.querySelector('#fmTab [data-t=calendario]').click(); document.querySelector('#fmTab [data-t=messaggi]').click(); } }"); await P.wait_for_timeout(450)
# i telefoni di famiglia come sono davvero: larghezza, altezza e i bordi che l'app non può usare (in alto l'isola o la tacca, in basso la riga per tornare alla Home)
TELEFONI = {'telefono a': (402, 874, 62, 34), 'telefono b': (390, 844, 47, 34), 'telefono e': (393, 852, 59, 34)}
_CDP = {}
async def schermo(P, w, h, su=0, giu=0):
    await P.set_viewport_size({'width': w, 'height': h}); s = _CDP.get(id(P)) or _CDP.setdefault(id(P), await P.context.new_cdp_session(P))
    await s.send('Emulation.setSafeAreaInsetsOverride', {'insets': {'top': su, 'topMax': su, 'bottom': giu, 'bottomMax': giu, 'left': 0, 'leftMax': 0, 'right': 0, 'rightMax': 0}})
async def altrove(P):
    await P.evaluate("() => { if (typeof apri === 'function') apri('casa'); else document.querySelector('#fmTab [data-t=calendario]').click(); }"); await P.wait_for_timeout(200)
# un messaggio rispetto allo spazio libero: [quanto sta sotto la testata (e il fissato), quanto sta sopra la casella]; negativo = coperto
DOVE = """x => { const m = typeof x === 'string' && x[0] === '.' ? document.querySelector(x) : [...document.querySelectorAll('.thread .msg')].find(e => e.innerText.includes(x)); if (!m) return null;
  const r = m.getBoundingClientRect(), c = document.querySelector('.compose2').getBoundingClientRect(), h = document.querySelector(m.closest('#fmRegia') ? '#fmRegia .fh' : 'header').getBoundingClientRect(), f = document.querySelector('.fisso'),
    su = Math.max(h.bottom, f && f.getBoundingClientRect().top >= h.bottom - 3 && f.getBoundingClientRect().top < c.top ? f.getBoundingClientRect().bottom : 0); return [Math.round(r.top - su), Math.round(c.top - r.bottom)]; }"""
FISSO = "() => { const f = document.querySelector('.fisso'); if (!f) return null; const r = f.getBoundingClientRect(), h = document.querySelector(f.closest('#fmRegia') ? '#fmRegia .fh' : 'header').getBoundingClientRect(), c = document.querySelector('.compose2').getBoundingClientRect(); return r.top >= h.bottom - 3 && r.top <= h.bottom + 70 && r.bottom < c.top; }"
SCORRI = "y => { const S = document.querySelector('.thread').closest('#fmRegia') || document.scrollingElement; S.scrollTop = y < 0 ? S.scrollHeight : y; return S.scrollTop; }"
QUANTO = "() => { const S = document.querySelector('.thread').closest('#fmRegia') || document.scrollingElement; return Math.round(S.scrollTop); }"
GIU = "() => { const g = document.querySelector('[data-a=giu]'); return g && g.offsetHeight ? g.innerText.replace(/\\s+/g, ' ').trim() : ''; }"
TOCCA = "x => { const m = [...document.querySelectorAll('.thread .msg')].find(e => e.innerText.includes(x)); m.click(); }"
def bene(v, meno=0): return bool(v) and v[0] >= -meno and v[1] >= -meno
async def finche(P, js, arg=None, ms=4000):
    """aspetta che una cosa diventi vera (gli scorrimenti morbidi durano di più se il computer è carico)"""
    for _ in range(ms // 50):
        if await P.evaluate(js, arg): return True
        await P.wait_for_timeout(50)
    return False
async def due_tocchi(P, dove, x=.5, ms=130):
    """un doppio tocco nello stesso punto (x: a che altezza della larghezza del tasto)"""
    b = P.locator(dove).first; await b.scroll_into_view_if_needed(); r = await b.bounding_box(); x, y = r['x'] + r['width'] * x, r['y'] + r['height'] / 2
    await P.touchscreen.tap(x, y); await P.wait_for_timeout(ms); await P.touchscreen.tap(x, y); await P.wait_for_timeout(500)
async def dito(P, sel, dx):
    """un dito vero che scorre di lato partendo da sel; torna se si è aperto il menu"""
    x, y = await P.evaluate("s => { const r = document.querySelector(s).getBoundingClientRect(); return [Math.min(innerWidth - 30, r.right - 30), r.top + r.height / 2]; }", sel); cdp = await P.context.new_cdp_session(P)
    await cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]})
    for k in range(1, 11): await cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x + dx * k / 10, 'y': y}]}); await P.wait_for_timeout(16)
    await cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); await P.wait_for_timeout(350)
    return await P.evaluate("() => { const m = document.querySelector('#menuBtn, #fmMenuBtn'), a = m.getAttribute('aria-expanded') === 'true'; if (a) m.click(); return a; }")
