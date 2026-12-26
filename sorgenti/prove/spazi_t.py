import os
QUI = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(QUI, 'chat.py'), encoding='utf-8').read())
_c = open(os.path.join(QUI, 'calcio_t.py'), encoding='utf-8').read().split('\n'); exec('\n'.join(_c[2:_c.index('async def main():')]))  # i dati finti del calcio (espn): la prova non esce in rete
CON_MESSAGGI = True
"""Pagine fitte in tutte le sezioni (26/12/2026): una misura sola per bordi, distanze e interlinea, nelle app di famiglia e in quella di Marco (Muoviti, Marco, Regia).
La prova apre tutte le pagine, coi moduli accesi, le parti che si aprono aperte e dati inventati, e controlla che:
  · il testo su due o più righe abbia l'interlinea delle app dell'iPhone (17 punti su 22, cioè circa 1,3 volte il corpo) e non di più;
  · i riquadri abbiano dentro al massimo 10 punti di bordo sopra e sotto e 12 ai lati; la pagina 12 ai lati (di un riquadro tenuto in fondo allo schermo conta il bordo
    che si vede: quello finito dietro la barra in basso no);
  · tra una cosa e la seguente non restino più di VUOTO punti;
  · nessuna scritta arrivi a meno di 8 punti dal bordo della sua scheda, e nessun tasto a meno di 5 da sopra e da sotto;
  · stringendo le distanze un comando non sia finito sotto un altro: i tasti rispondono fino al bordo, i collegamenti nel testo per almeno 40 punti in altezza, anche col
    testo molto grande; due tasti larghi uno sotto l'altro non si toccano.
Dove lo spazio serve c'è scritto perché (SALVO). Che i tasti restino comodi e le scritte leggibili lo provano dispositivi_t, contrasto_t e le prove delle singole pagine."""
INTERLINEA, SOPRA, LATO, VUOTO = 1.34, 10, 12, 34
SALVO = {'vuoti': {'messaggi': 'la chat ha pochi messaggi e la casella sta in fondo'}, 'bordi': {'div.bz-foglio': 'a sinistra c’è disegnata la piega del libro: 26 punti'}}
MISURE = r"""([sel, INTER, SOPRA, LATO]) => { const R = document.querySelector(sel); if (!R) return null; const cont = R.getBoundingClientRect(), n1 = x => Math.round(x * 10) / 10;
  const nome = e => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (typeof e.className === 'string' && e.className.trim() ? '.' + e.className.trim().split(/\s+/).slice(0, 2).join('.') : '');
  const vede = e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 1 && r.height > 1 && s.visibility !== 'hidden' && s.opacity !== '0' && s.position !== 'fixed'; };
  const larghe = new Set(), bordi = new Set(), addosso = new Set(), pieni = [], w = document.createTreeWalker(R, NodeFilter.SHOW_ELEMENT); let sin = 1e9, des = 1e9;
  const barra = document.querySelector('nav:not([hidden]), #fmTab'), bt = barra ? barra.getBoundingClientRect().top : 1e9; // la barra in basso: quello che le finisce dietro non si vede
  for (let e = w.nextNode(); e; e = w.nextNode()) { if (!vede(e) || e.parentElement.closest('svg')) continue; const s = getComputedStyle(e), r = e.getBoundingClientRect(), f = parseFloat(s.fontSize);
    const fondo = s.backgroundColor !== 'rgba(0, 0, 0, 0)' || s.backgroundImage !== 'none' || s.boxShadow !== 'none'; // si vede: ha un fondo o un'ombra
    if (/^(IMG|svg|CANVAS|INPUT|SELECT|TEXTAREA|BUTTON|VIDEO)$/i.test(e.tagName) || fondo && r.height <= 60) pieni.push([r.top, r.bottom, nome(e)]); // anche i tondi, le pastiglie e le strisce col loro fondo sono cose, non vuoti
    if (e.tagName.toLowerCase() === 'svg') continue;
    const righe = new Set(), sk = e.closest('.card'), kr = sk && sk.getBoundingClientRect(); for (const n of e.childNodes) if (n.nodeType === 3 && n.textContent.trim()) { const g = document.createRange(); g.selectNodeContents(n); for (const q of g.getClientRects()) if (q.width > .5) { const m = (q.top + q.bottom) / 2; righe.add(Math.round(m)); const qd = s.overflowX === 'visible' ? q.right : Math.min(q.right, r.right); /* le righe tagliate coi puntini finiscono col loro riquadro */ if (kr && (qd > kr.right - 8 || q.left < kr.left + 8)) addosso.add('«' + n.textContent.trim().slice(0, 22) + '» ' + [q.left - kr.left, kr.right - qd].map(n1).join('/')); pieni.push([m - f / 2, m + f / 2, '«' + n.textContent.trim().slice(0, 22) + '»']); } }
    if (righe.size > 1 && s.lineHeight !== 'normal' && parseFloat(s.lineHeight) > INTER * f + .1) larghe.add(nome(e.closest('[class]') || e) + ' ' + f + '/' + n1(parseFloat(s.lineHeight)));
    if (/^(BUTTON|A|LABEL|SUMMARY|INPUT|SELECT|TEXTAREA)$/.test(e.tagName) || r.width < cont.width * .6 || !e.innerText || !e.innerText.trim()) continue;
    if (!fondo) continue;
    const p = [s.paddingTop, s.paddingRight, s.paddingBottom, s.paddingLeft].map(parseFloat);
    if (s.position === 'sticky' && r.top < bt && r.bottom > bt) p[2] = Math.max(0, p[2] - (r.bottom - bt)); // tenuto in fondo allo schermo, a cavallo della barra: il bordo di sotto conta per quanto se ne vede (la fascia della casella dei Messaggi scende dietro la barra)
    if (r.left > cont.left - 1 && r.right < Math.min(innerWidth, cont.right) + 1) { sin = Math.min(sin, r.left - Math.max(0, cont.left)); des = Math.min(des, Math.min(innerWidth, cont.right) - r.right); } // i fogli che scorrono di lato (calendario, turni) stanno in parte fuori dallo schermo
    if (p[0] > SOPRA || p[2] > SOPRA || p[1] > LATO || p[3] > LATO) bordi.add(nome(e) + ' ' + p.map(n1).join('/')); }
  pieni.sort((a, b) => a[0] - b[0]); let y = cont.top, chi = '(inizio)'; const vuoti = [];
  for (const [a, b, c] of pieni) { if (b < cont.top) continue; if (a - y > 1) vuoti.push([Math.round(a - y), chi + ' → ' + c]); if (b > y) { y = b; chi = c; } }
  return { alto: Math.round(cont.height), larghe: [...larghe], bordi: [...bordi], addosso: [...addosso], lati: [n1(sin), n1(des)], vuoti: vuoti.sort((a, b) => b[0] - a[0]).slice(0, 5) }; }"""
# si tocca davvero? COMODI = righe e collegamenti da tenere alti almeno 44 punti. Le tabelle e la griglia delle venti squadre (.ca-venti) arrivano apposta fino al bordo della scheda
COMODI = 'a[href*="arrivi?palina"]:not([class]), .row>label:not(.btn), a.avv'
TOCCO = r"""([sel, COMODI]) => { const R = document.querySelector(sel), o = { coperti: [], corti: [], bassi: [], attaccati: [], ridosso: [] }; if (!R) return o; const y0 = scrollY;
  const C = 'button,a[href],input,select,textarea,summary,label,[data-vai],[role=button],h2[data-pieg]', n1 = x => Math.round(x * 10) / 10, t = e => '«' + (e.innerText || e.value || e.placeholder || e.getAttribute('aria-label') || e.className || e.tagName).replace(/\s+/g, ' ').trim().slice(0, 24) + '»';
  const chi = (x, y) => { const q = document.elementFromPoint(x, y); return q && (q.closest(C) || q); }, suo = (e, x, y) => { const q = document.elementFromPoint(x, y); return !!q && (q === e || e.contains(q)); };
  for (const e of R.querySelectorAll(C)) { if (e.closest('svg') || e.disabled || !e.checkVisibility({ opacityProperty: true, visibilityProperty: true })) continue; let r = e.getClientRects()[0]; if (!r || r.width < 2 || r.height < 2) continue;
    e.scrollIntoView({ block: 'center' }); r = e.getClientRects()[0]; const x = (r.left + r.right) / 2, y = (r.top + r.bottom) / 2; if (r.left < -1 || r.right > innerWidth + 1 || !suo(e, x, y)) continue; // foglio di lato o parte chiusa
    const s = getComputedStyle(e), fondo = s.backgroundColor !== 'rgba(0, 0, 0, 0)' || s.backgroundImage !== 'none' || s.boxShadow !== 'none' || parseFloat(s.borderTopWidth) > 0 && s.borderTopColor !== 'rgba(0, 0, 0, 0)' && parseFloat(s.borderBottomWidth) > 0;
    if (fondo || e.matches('h2[data-pieg]')) { for (const v of [r.top + 2, r.bottom - 2]) if (!suo(e, x, v)) o.coperti.push(t(e) + ' da ' + t(chi(x, v) || R)); }
    else if (r.height >= 40) for (const v of [-1, 1].map(k => y + k * Math.min(20, r.height / 2 - 2))) if (!suo(e, x, v)) o.corti.push(t(e) + ' da ' + t(chi(x, v) || R));
    if (e.matches(COMODI) && r.height < 43.5) o.bassi.push(t(e) + ' ' + n1(r.height));
    const n = e.nextElementSibling, sotto = n && n.matches('.w') && n.checkVisibility() ? n.getBoundingClientRect().top - r.bottom : 99; if (e.matches('.w') && Math.abs(sotto) < 4) o.attaccati.push(t(e) + ' e ' + t(n));
    const k = e.closest('.card'); if (fondo && k && k !== e && !e.closest('.dis,table,.ca-venti')) { const q = k.getBoundingClientRect(), d = [n1(r.top - q.top), n1(q.bottom - r.bottom)]; if (d[0] < 5 || d[1] < 5) o.ridosso.push(t(e) + ' ' + d.join('/')); } }
  scrollTo(0, y0); return o; }"""
STRISCE = "[...document.querySelectorAll('.dis svg')].filter(s => s.getBoundingClientRect().height > 1).map(s => Math.round(s.getBoundingClientRect().bottom - Math.max(...[...s.querySelectorAll('text,rect,circle,path,line,polygon')].filter(e => !e.closest('[opacity=\"0\"]')).map(e => e.getBoundingClientRect().bottom))))"
VIA = "document.querySelectorAll('.benv,.fm-festa').forEach(x=>x.remove());document.querySelectorAll('#pop,.foglio').forEach(x=>x.hidden=true)"
VISTE = {}
async def si_tocca(P, nome, sel):
    t = await P.evaluate(TOCCO, [sel, COMODI])
    atteso(not t['coperti'], f"{nome}: nessun tasto finisce sotto un altro: {len(t['coperti'])} {t['coperti'][:4]}")
    atteso(not t['corti'], f"{nome}: i collegamenti rispondono per almeno 40 punti in altezza: {len(t['corti'])} {t['corti'][:4]}")
    atteso(not t['bassi'], f"{nome}: righe e collegamenti comodi, almeno 44 punti: {len(t['bassi'])} {t['bassi'][:4]}")
    atteso(not t['attaccati'], f"{nome}: due tasti larghi non si toccano: {t['attaccati'][:4]}")
    atteso(not t['ridosso'], f"{nome}: nessun tasto a ridosso del bordo sopra o sotto della sua scheda: {t['ridosso'][:4]}")
# le sezioni che si aprono e si chiudono col loro titolo: tutte chiuse (i titoli non si coprono) e tutte aperte
PIEGA = "([s, chiuse]) => { const H = [...document.querySelectorAll(s + ' h2[data-pieg]')].filter(h => h.checkVisibility() && h.classList.contains('chiuso') !== chiuse); H.forEach(h => h.click()); return document.querySelectorAll(s + ' h2[data-pieg]').length; }"
async def guarda(P, nome, sel):
    await misura(P, nome, sel); await si_tocca(P, nome, sel)
    if not await P.evaluate(PIEGA, [sel, True]): return
    await P.wait_for_timeout(120); await si_tocca(P, nome + ' (tutto chiuso)', sel); await P.evaluate(PIEGA, [sel, False]); await P.wait_for_timeout(120); await P.evaluate(APRE, sel); await misura(P, nome + ' (tutto aperto)', sel); await si_tocca(P, nome + ' (tutto aperto)', sel)
async def misura(P, nome, sel):
    v = await P.evaluate(MISURE, [sel, INTERLINEA, SOPRA, LATO]); atteso(v is not None and v['alto'] > 40, f'{nome}: la pagina si apre')
    if not v: return
    VISTE[nome] = v['alto']; v['bordi'] = [x for x in v['bordi'] if x.split(' ')[0] not in SALVO['bordi']]; vuoti = [] if any(k in nome for k in SALVO['vuoti']) else [x for x in v['vuoti'] if x[0] > VUOTO]
    if v['larghe'] or v['bordi'] or vuoti: print(f"{nome:26} alta {v['alto']:5} · interlinea {v['larghe'][:6]} · bordi {v['bordi'][:5]} · vuoti {vuoti[:4]}")
    atteso(not v['larghe'], f"{nome}: interlinea al massimo {INTERLINEA} volte il corpo: {len(v['larghe'])} testi più larghi")
    atteso(not v['bordi'], f"{nome}: riquadri con al massimo {SOPRA} punti sopra e sotto e {LATO} ai lati: {len(v['bordi'])} più larghi")
    atteso(not v['addosso'], f"{nome}: nessuna scritta tocca il bordo della sua scheda: {v['addosso'][:4]}")
    atteso(not vuoti, f"{nome}: al massimo {VUOTO} punti vuoti tra una cosa e la seguente: {[x[0] for x in vuoti]}")
    dis = await P.evaluate(STRISCE); atteso(all(x <= 8 for x in dis), f"{nome}: la striscia animata finisce dove finisce il disegno, non resta vuota in fondo: {dis}")
    if v['lati'][0] < 1e6 and P.viewport_size['width'] < 500: atteso(-1 <= v['lati'][0] <= 13 and -1 <= v['lati'][1] <= 13, f"{nome}: 12 punti di margine ai lati della pagina: {v['lati']}")
APRE = "s => document.querySelectorAll(s + ' details').forEach(d => { d.open = true; })"
# dati inventati per le pagine che senza dati sarebbero vuote
DATI = r"""async () => { const ora = Date.now(), G = 864e5, d = n => { const x = new Date(ora + n * G), p = v => String(v).padStart(2, '0'); return x.getFullYear() + '-' + p(x.getMonth() + 1) + '-' + p(x.getDate()); };
  FM.profilo({ linee: [{ lin: '4', pal: ['', ''] }] }); await FM.caricaModuli(['lista', 'note', 'regali', 'agenda', 'settimana', 'turni']).catch(() => 0);
  FM.salvaModulo('lista', { voci: ['Latte', 'Pane integrale', 'Panettone senza canditi'].map((x, i) => ({ id: 'v' + i, t: ora - i * 6e5, x, l: 'spesa' })), spunte: { v1: { s: true, t: ora } }, tolte: {}, liste: { l1: { n: 'Natale', e: '🎄', nata: ora, t: ora } } });
  FM.salvaModulo('note', { voci: [{ id: 'n1', t: ora, x: 'Portare la bici dal meccanico', q: d(0) + 'T18:00' }, { id: 'n2', t: ora - 9e6, x: 'Chiamare l’idraulico per la caldaia, chiedere anche del rubinetto', q: '' }], st: {} });
  FM.salvaModulo('regali', { voci: [{ id: 'r1', t: ora, o: 'Natale 2026', per: 'Bice', x: 'Pattini', da: 'a', n: 'numero 38' }, { id: 'r2', t: ora, o: 'Natale 2026', per: 'Dario', x: 'Zaino da montagna', da: 'r', n: '' }], st: {} });
  FM.salvaModulo('agenda', { voci: [{ id: 'g1', t: ora, x: 'Dentista', d: d(1), h: '16:30', w: 'corso Francia', c: 'a', n: '', sett: false, g: 0 }, { id: 'g2', t: ora, x: 'Allenamento', d: d(2), h: '18:00', w: '', c: 'r', n: 'portare la borsa', sett: true, g: new Date(ora + 2 * G).getDay() }], chi: {} });
  const tu = {}; for (let i = -6; i < 9; i++) tu[d(i)] = i % 3 ? { tipo: 'lavoro', da: '08:00', a: '14:00', p: 20 } : { tipo: 'riposo' }; FM.salvaModulo('turni', { turni: tu, eventi: [], imp: { da: '08:00', a: '14:00', p: 20 } });
  const m = FM.mio(); m.msgs.push({ id: 'z1', t: ora - 9e6, a: 'tutti', x: 'Buongiorno! Chi c’è stasera?' }, { id: 'z2', t: ora - 6e6, a: 'tutti', x: 'Io arrivo verso le otto, porto il dolce e passo a prendere il pane, se serve altro ditemelo entro le sei' });
  m.cene.push({ id: 'c1', t: ora, q: d(9) + 'T17:15', k: 'sport', n: 'Torneo di bocce con gli zii', per: 'tutti' }, { id: 'c2', t: ora, q: d(20) + 'T20:30', k: 'cena', n: '', d: 'da noi', per: 'tutti' }); FM.profilo({}); return FM.sync(); }"""
AVVISO = "() => { const a = document.createElement('a'); a.className = 'avv'; a.href = '#'; a.innerHTML = '⚠️ <b>Sciopero</b> ↗'; document.querySelector('#main').append(a); const r = [a.offsetHeight, a.firstElementChild.getBoundingClientRect().top - a.getBoundingClientRect().top, a.getBoundingClientRect().bottom - a.firstElementChild.getBoundingClientRect().bottom].map(Math.round); a.remove(); return r; }"
async def famiglia(A):
    a = await A.evaluate(AVVISO); atteso(a[0] >= 44 and abs(a[1] - a[2]) <= 1, f'famiglia: un avviso GTT di una riga sola è alto 44 punti, con la scritta a metà: {a}')
    pag = [(n, f"apri('{k}')") for n, k in (('Oggi', 'casa'), ('Calendario', 'calendario'), ('Messaggi', 'messaggi'), ('Impostazioni', 'imp'), ('Come funziona', 'guida'))] + [(i, f"apriAmpliamento('{s}','{i}')") for s, i in await A.evaluate("sezioniAttive().flatMap(s=>FM.idsSezione(s).map(i=>[s,i]))")]
    for nome, ap in pag:
        await A.evaluate(ap); await A.wait_for_timeout(500); await A.evaluate(VIA); await A.evaluate(APRE, '#main'); await A.wait_for_timeout(100); await guarda(A, 'famiglia: ' + nome.lower(), '#main')
        for i in range(await A.locator('#main .smf-te button').count()):
            await A.evaluate("i => { const b = document.querySelectorAll('#main .smf-te button')[i]; if (b.getAttribute('aria-selected') !== 'true') b.click(); }", i); await A.wait_for_timeout(60); await guarda(A, f'famiglia: {nome} argomento {i + 1}', '#main')
    await A.evaluate("apri('trasporti')"); await A.wait_for_timeout(700)
    for i in range(await A.locator('.pgt button').count()): await A.locator(f'.pgt button[data-p="{i}"]').click(); await A.wait_for_timeout(500); await A.evaluate(APRE, '#pager'); await A.wait_for_timeout(100); await guarda(A, f'famiglia: Muoviti {i + 1}', f'.pager>.pg:nth-child({i + 1})')
    # col testo molto grande (Impostazioni) le righe vanno a capo prima: i comandi restano tutti da toccare
    await A.evaluate("t => { L.set('pref-prova', { testo: t }); applica(); }", 'molto grande')
    for nome, ap in pag:
        if nome in ('semestre', 'ingegneria', 'caluso', 'turni', 'lista'): await A.evaluate(ap); await A.wait_for_timeout(500); await A.evaluate(VIA); await A.evaluate(APRE, '#main'); await A.wait_for_timeout(100); await si_tocca(A, f'famiglia, testo molto grande: {nome}', '#main')
    await A.evaluate("() => { L.set('pref-prova', {}); applica(); }")
MENU = "document.getElementById(document.getElementById('fmRegia').hidden?'mvMenuBtn':'fmMenuBtn').click()"
async def marco(R):
    voci = await R.evaluate("(()=>{" + MENU + ";const v=[...document.querySelectorAll('#fmMenuV button')].map(b=>[b.dataset.t||'',b.innerText.replace(/\\s+/g,' ').trim()]);document.querySelector('#fmMenu .velo').click();return v})()")
    for i, (t, nome) in enumerate(voci):
        if t == 'muoviti': continue
        await R.evaluate(MENU); await R.wait_for_timeout(60); await R.evaluate("i => document.querySelectorAll('#fmMenuV button')[i].click()", i); await R.wait_for_timeout(500); await R.evaluate(VIA); await R.evaluate(APRE, '#fmRegia .fb'); await R.wait_for_timeout(100); await guarda(R, ('Regia: ' if t == 'regia' else 'Marco: ') + nome.lower(), '#fmRegia .fb')
        if 'impostazioni' in nome.lower(): righe = await R.evaluate("[...new Set([...document.querySelectorAll('#fmRegia [data-col]')].map(b => Math.round(b.getBoundingClientRect().top)))].length"); atteso(righe == 1, f'Marco: gli otto colori stanno su una riga sola: {righe}')
    await R.click('#fmTab [data-t=muoviti]'); await R.wait_for_timeout(700)
    for i in range(await R.locator('.pgt [data-p]').count()): await R.evaluate("i => document.querySelector(`.pgt [data-p=\"${i}\"]`).click()", i); await R.wait_for_timeout(600); await R.evaluate(APRE, f'#pager .pg:nth-child({i + 1})'); await R.wait_for_timeout(100); await guarda(R, f'Muoviti: pagina {i + 1}', f'#pager .pg:nth-child({i + 1})'); alti = await R.evaluate("i => [...document.querySelectorAll(`#pager .pg:nth-child(${i}) .live`)].filter(l => l.offsetHeight).map(l => [...l.children].filter(x => x.offsetHeight).map(x => x.offsetHeight))", i + 1); atteso(all(len(set(x)) == 1 for x in alti), f'Muoviti: pagina {i + 1}: i tasti in riga sono alti uguali: {alti}')
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R, eR = await regia(b); tutti = [m['id'] for m in json.load(open(os.path.join(RADICE_PROVE, 'family', 'moduli', 'catalogo.json'), encoding='utf-8')) if not m.get('nascosto')]
        A, eA = await persona(b, R, 'a'); await R.evaluate("ids => { FM.assegnaModuli('a', ids); FM.assegnaModuli('r', ids); return FM.sync(); }", tutti)
        for P in (R, A): await P.context.route(re.compile(r'https://(site\.api\.espn\.com|a\.espncdn\.com)/.*'), espn)
        await allinea(A); await A.evaluate(DATI); await allinea(R, A); await asyncio.gather(A.reload(), R.reload()); await R.wait_for_timeout(1500); await R.evaluate(VIA)
        await schermo(A, *TELEFONI['telefono a']); await schermo(R, *TELEFONI['telefono a'])
        await asyncio.gather(famiglia(A), marco(R))
        print(len(VISTE), 'pagine, altezza in tutto', sum(VISTE.values())); atteso(len(VISTE) >= 60, f'la prova ha aperto tutte le pagine: {len(VISTE)}')
        atteso(not eR and not eA, f'nessun errore nelle pagine: {eR[:2]} {eA[:2]}'); await b.close()
asyncio.run(main()); print('FALLITO' if FALLITI else 'BENE: pagine fitte in tutte le sezioni')
