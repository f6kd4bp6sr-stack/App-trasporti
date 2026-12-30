"""Pezzi comuni delle prove di «In arrivo» (in_arrivo_t, in_arrivo_date_t, in_arrivo_novita_t, in_arrivo_schermi_t). Non è una prova (non finisce per _t). L'orologio parte dal 30 dicembre 2026, le 9."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chat.py'), encoding='utf-8').read())
CON_MESSAGGI = False
OROLOGIO = "{const D=Date,t0=D.now(),h=JSON.parse(sessionStorage.getItem('prova-ora')||'[2026,11,30,9,0,0]'),z=new D(...h).getTime();class X extends D{constructor(...a){a.length?super(...a):super(z+D.now()-t0)}static now(){return z+D.now()-t0}}window.Date=X}"
NUOVA = {'d': '2026-12-29', 't': 'Aule del secondo appello', 'u': 'https://www.uniupo.it/x', 'f': 'UPO'}
FILE = {'v': None, 'mute': {}, 'chieste': 0}
async def novita(route):
    FILE['chieste'] += 1
    if FILE['v'] is None: return await route.fulfill(status=404, body='')
    await route.fulfill(json={'letto': '2026-12-30T06:30+01:00', 'voci': FILE['v'], 'mute': FILE['mute']})
_ctx = ctx
async def ctx(b):
    P, e = await _ctx(b); await P.context.add_init_script(OROLOGIO); await P.context.route(re.compile(r'.*/muoviti/novita\.json.*'), novita); return P, e
ARR = """() => { const a = document.querySelector('#fmArr'), t = e => e.innerText.replace(/\\s+/g, ' ').trim(), si = e => e.offsetHeight > 0; if (!a) return null;
  return { alto: Math.round(a.getBoundingClientRect().height), righe: [...a.querySelectorAll('.arr-r')].filter(si).map(t), altre: [...a.querySelectorAll('[data-arr=altre]')].filter(si).map(t).join(), novita: [...a.querySelectorAll('[data-nv]')].filter(si).map(e => t(e).replace(/ ›$/, '')),
    tasti: [...a.querySelectorAll('button')].filter(si).map(b => { const r = b.getBoundingClientRect(); return [t(b), Math.round(r.height), Math.round(r.width)]; }) }; }"""
SU = "s => { const x = document.querySelector(s); if (!x) return null; const r = x.getBoundingClientRect(), h = document.querySelector(x.closest('#fmRegia') ? '#fmRegia .fh' : 'header').getBoundingClientRect(); return [Math.round(r.top - h.bottom), Math.round(innerHeight - r.top)]; }"
async def oggi(P, attesa=500):
    """Oggi aperta da capo"""
    await P.evaluate("() => { if (typeof apri === 'function') { apri('imp'); apri('casa'); } else { document.querySelector('#fmTab [data-t=calendario]').click(); document.querySelector('#fmTab [data-t=oggi]').click(); } }"); await P.wait_for_timeout(attesa)
    await P.evaluate(TOGLI); return await P.evaluate(ARR)
async def il_giorno(ora, *pp):
    """i telefoni ricaricati, con l'orologio spostato"""
    for P in pp: await P.evaluate("o => sessionStorage.setItem('prova-ora', o)", ora)
    await asyncio.gather(*[P.reload() for P in pp]); await pp[0].wait_for_timeout(1800); await allinea(*pp)
    return [await oggi(P, 700) for P in pp]
async def moduli(R, k, *ids): await R.evaluate("([k, ids]) => { FM.assegnaModuli(k, ids); return FM.sync(); }", [k, list(ids)]); await R.wait_for_timeout(200)
GIORNI = lambda g: {str(k): v for k, v in g.items()}
TURNI = "g => { const t = FM.datiModulo('turni') || {}, n = {}; Object.entries(g).forEach(([k, v]) => { const d = new Date(); d.setDate(d.getDate() + +k); n[FM.iso(d)] = v; }); FM.salvaModulo('turni', Object.assign({}, t, { turni: n })); }"
CENA = "([g, h, o]) => { const d = new Date(); d.setDate(d.getDate() + g); return FM[o.come || 'nuovoEvento'](Object.assign({ k: 'cena', per: 'tutti', q: FM.iso(d) + 'T' + h }, o)).id; }"
L = lambda da, a: {'tipo': 'lavoro', 'da': da, 'a': a}
