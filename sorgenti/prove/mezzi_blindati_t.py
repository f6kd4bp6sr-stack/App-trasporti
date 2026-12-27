import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf-8').read())
"""Il motore dei mezzi in movimento non deve fallire (27/12/2026, «blindiamo il motore della ricerca mezzi in movimento»).
Qui c'è solo mezzi.js, senza l'app attorno: server, rete e tempo sono finti e stanno dentro la pagina, così un'ora di guasti si prova in un secondo
e ogni volta allo stesso modo. Si controlla: un collegamento morto in silenzio si scopre e si riapre da solo in pochi secondi; se il server
rifiuta «tutte le linee», le accetta e poi tace, o appena gliele si chiede chiude, si chiede l'elenco completo delle linee della città (uguale per
tutti: non dice la zona) e i mezzi arrivano lo stesso; torna la rete e si riprova subito; l'orologio del telefono che cambia, i messaggi storti, un collegamento
che non finisce mai di chiudersi non fermano niente; una posizione nuova arriva alla mappa in un quarto di secondo; mai due collegamenti insieme;
lontano dalla mappa tutto chiuso. Alla fine quattrocento giri di guasti a caso: quando tutto torna a posto i mezzi tornano sempre, da soli."""
import json
NAV = r"""(() => {
  /* il tempo: passi = quello che scorre davvero (gli orologi interni), ora = l'orologio del telefono, che si può spostare */
  let passi = 0, sfasa = Date.parse('2026-12-28T11:00:00') , n = 0; const T = new Map(), vero = Date.now.bind(Date); Date.now = () => sfasa + passi;
  window.setTimeout = (f, ms) => { T.set(++n, { f, a: passi + Math.max(0, ms || 0) }); return n; }; window.setInterval = (f, ms) => { T.set(++n, { f, a: passi + ms, ogni: ms }); return n; };
  window.clearTimeout = window.clearInterval = i => T.delete(i);
  const err = []; const fai = f => { try { f(); } catch (e) { err.push(String(e)); } };
  const avanti = ms => { const fine = passi + ms; for (;;) { let k = 0, q = null; for (const [i, t] of T) if (t.a <= fine && (!q || t.a < q.a)) { q = t; k = i; } if (!q) break; passi = q.a; if (q.ogni) q.a += q.ogni; else T.delete(k); fai(q.f); } passi = fine; };
  /* il server. apre: si lascia aprire; saluta: risponde a chi si presenta (codice ≠ 0: lo respinge); tutte: 'si' | 'no' (rifiuta «#») | 'cieco' (lo accetta e non manda niente) | 'chiude' (chiude a chi lo chiede);
     nomi: accetta le linee per nome ('chiude': come sopra); risponde: ai «ci sei?»; ogni: una posizione nuova ogni tot ms; chiude: chiude appena aperto; lancia: non lo lascia nemmeno cominciare;
     finisce: la chiusura arriva in fondo; ritardo: di rete, in ms */
  const S = { apre: true, saluta: true, codice: 0, tutte: 'si', nomi: true, risponde: true, ogni: 1000, chiude: false, lancia: false, finisce: true, ritardo: 100, aperture: [], iscrizioni: [], ping: [], prese: [], mezzi: { '/4/2801': [45.07, 7.68], '/15/12': [45.071, 7.681], '/13B/7': [45.072, 7.682], '/STX/9': [45.07, 7.68] } };
  const enc = new TextEncoder(), dec = new TextDecoder(), pac = (t, c) => { const l = []; let k = c.length; do { let x = k % 128; k = Math.floor(k / 128); if (k) x |= 128; l.push(x); } while (k); return [t, ...l, ...c]; };
  const pos = (tema, v, ric) => { const a = enc.encode(tema); return pac(0x30 | (ric ? 1 : 0), [a.length >> 8, a.length & 255, ...a, ...enc.encode(typeof v === 'string' ? v : JSON.stringify([...v, 90, 20, 1, 0, 5]))]); };
  const va = (f, t) => f === '#' ? S.tutte === 'si' : S.nomi && f.endsWith('/#') && t.startsWith(f.slice(0, -1));
  window.WebSocket = class { constructor() { S.aperture.push(passi); if (S.lancia) throw new Error('non si apre'); this.readyState = 0; this.filtri = []; S.prese.push(this); this.tra(() => { if (S.chiude) return this.cade(); if (S.apre && this.readyState === 0) { this.readyState = 1; this.onopen && this.onopen({}); } }); }
    tra(f, x) { setTimeout(f, S.ritardo + (x || 0)); }
    manda(b) { if (this.readyState === 1 && this.onmessage) this.onmessage({ data: new Uint8Array(b).buffer }); }
    cade() { if (this.readyState > 2) return; this.readyState = 3; this.onclose && this.onclose({}); }
    send(d) { if (this.readyState !== 1 || S.rompe) throw new Error('non si manda'); const b = new Uint8Array(d), t = b[0]; if (this.morto) return; let i = 1; while (b[i] & 128) i++; const c = b.subarray(i + 1);
      if (t === 0x10) { if (S.saluta) this.tra(() => this.manda([0x20, 2, 0, S.codice])); }
      else if (t === 0x82) { const F = []; let k = 2; while (k < c.length) { const m = c[k] << 8 | c[k + 1]; F.push(dec.decode(c.subarray(k + 2, k + 2 + m))); k += 3 + m; } S.iscrizioni.push(F); if ((F.includes('#') ? S.tutte : S.nomi) === 'chiude') return this.tra(() => this.cade()); const si = F.filter(f => f === '#' ? S.tutte !== 'no' : S.nomi);
        this.tra(() => { this.manda(pac(0x90, [c[0], c[1], ...F.map(f => si.includes(f) ? 0 : 0x80)])); this.filtri.push(...si); let b = []; Object.keys(S.mezzi).forEach(t => { if (si.some(f => va(f, t))) b = b.concat(pos(t, S.mezzi[t], true)); }); if (b.length) this.manda(b); }); }
      else if (t === 0xC0) { S.ping.push(passi); if (S.risponde) this.tra(() => this.manda([0xD0, 0])); }
      else if (t === 0xE0) this.saluta = true; }
    close() { if (this.readyState > 1) return; this.readyState = 2; if (S.finisce) this.tra(() => this.cade()); } };
  setInterval(() => { if (!S.ogni || Math.floor(passi / S.ogni) === Math.floor((passi - 250) / S.ogni)) return; Object.keys(S.mezzi).forEach(t => { S.mezzi[t] = [+(S.mezzi[t][0] + .0001).toFixed(4), S.mezzi[t][1]]; tutti(pos(t, S.mezzi[t]), t); }); }, 250);
  const tutti = (b, t) => S.prese.forEach(w => { if (w.readyState === 1 && !w.morto && (!t || w.filtri.some(f => va(f, t)))) w.tra(() => w.manda(b)); });
  /* il telefono */
  let nascosta = false, rete = true, vista = true; Object.defineProperty(document, 'hidden', { get: () => nascosta, configurable: true }); Object.defineProperty(navigator, 'onLine', { get: () => rete, configurable: true });
  const N = window.N = { S, avanti, err, tutti, pos, sposta: ms => { sfasa += ms; }, ora: () => passi, nascondi: x => { nascosta = x; document.dispatchEvent(new Event('visibilitychange')); }, rete: (x, zitta) => { rete = x; if (!zitta) dispatchEvent(new Event(x ? 'online' : 'offline')); }, vista: x => { vista = x; },
    guasto: () => S.prese.forEach(w => { if (w.readyState === 1) w.morto = true; }), /* il collegamento muore senza dirlo: galleria, dal Wi-Fi alla rete del telefono */
    vive: () => S.prese.filter(w => w.readyState < 2).length, chiusi: () => S.prese.every(w => w.readyState > 1), L: [], giri: 0, polsi: [], vicine: ['4'], tutte: ['4', '15', '13+', '10', '58/', 'STAR 2'],
    via: () => FM_MEZZI.segui(N.vicine, L => { N.L = L; N.giri++; N.quando = passi; if (N.rompe) throw new Error('disegno rotto'); }, () => vista, { tutte: N.tutte, polso: p => { N.polsi.push(p); if (N.polsi.length > 50) N.polsi.shift(); } }),
    stato: () => FM_MEZZI.stato(), ids: () => N.L.map(v => v.id).sort().join(' '),
    /* quanto ci mettono i mezzi a tornare: ms prima che alla mappa arrivi una posizione nuova di zecca (null: non arriva entro il limite) */
    torna: lim => { const da = passi, prima = S.mezzi['/4/2801'][0]; while (passi - da < lim) { avanti(250); const v = N.L.find(x => x.id === '/4/2801'); if (v && v.vivo && v.lat > prima) return passi - da; } return null; } };
})()"""
async def prova(b, js, arg=None):
    """una pagina pulita, solo il motore dentro, e una scena: restituisce quello che la scena misura"""
    c = await b.new_context(); p = await c.new_page(); err = []; p.on('pageerror', lambda e: err.append(str(e)))
    await p.goto('http://localhost:8766/muoviti/version.json'); await p.evaluate(NAV); await p.add_script_tag(url='/muoviti/mezzi.js')
    r = await p.evaluate(js, arg); r = r if isinstance(r, dict) else {'r': r}; r['err'] = err + await p.evaluate('N.err'); await c.close(); return r
PARTE = "N.via(); N.avanti(4000);"
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); R = {}
        async def scena(nome, js, arg=None):
            try: R[nome] = await prova(b, js, arg)
            except Exception as x: R[nome] = {'rotta': str(x)[:300], 'err': []}
        def v(nome, k): return R[nome].get(k)
        def sotto(nome, k, lim, da=0): x = v(nome, k); return x is not None and da <= x <= lim
        await asyncio.gather(
          scena('parte', "() => { N.via(); N.avanti(1500); const a = N.ids(), st = N.stato(); N.S.ogni = 0; N.avanti(2000); const g = N.giri; N.tutti(N.pos('/4/2801', [45.0801, 7.68]), '/4/2801'); const da = N.ora(); N.avanti(1000); const w = N.L.find(x => x.id === '/4/2801'); return { a, fase: st.fase, isc: N.S.iscrizioni, ritardo: N.quando - da, lat: w && w.lat, giri: N.giri - g, vive: N.vive() }; }"),
          scena('morto', "() => { N.via(); N.avanti(40000); N.guasto(); const t = N.torna(90000), n = N.S.aperture.length; N.avanti(60000); return { t, n, poi: N.S.aperture.length, attesa: N.stato().attesa, vive: N.vive() }; }"),
          scena('zitto', "() => { N.via(); N.avanti(10000); N.S.ogni = 0; const p0 = N.S.ping.length; N.avanti(40000); return { ping: N.S.ping.length - p0, n: N.S.aperture.length }; }"),
          scena('saluto', "() => { N.S.saluta = false; N.via(); N.avanti(9500); const n = N.S.aperture.length; N.S.saluta = true; return { n, t: N.torna(60000) }; }"),
          scena('lento', "() => { N.S.ritardo = 4500; N.via(); return { t: N.torna(120000), n: N.S.aperture.length }; }"),
          scena('rifiuta', "() => { N.S.tutte = 'no'; N.via(); N.avanti(3000); const a = N.S.iscrizioni.slice(1).flat(), ids = N.ids(); N.S.iscrizioni.length = 0; N.vicine = ['10', '15']; N.via(); N.guasto(); N.avanti(40000); return { a, ids, b: N.S.iscrizioni.filter(x => x[0] !== '#').flat().slice(0, a.length), st: N.stato() }; }"),
          scena('chiude a tutte', "() => { N.S.tutte = 'chiude'; N.via(); const t = N.torna(60000), n = N.S.aperture.length; N.avanti(30000); N.guasto(); const t2 = N.torna(60000), n2 = N.S.aperture.length - n; N.vista(false); N.avanti(2000); N.vista(true); return { t, n, t2, n2, t3: N.torna(60000), nomi: [...new Set(N.S.iscrizioni.filter(x => x[0] !== '#').flat())].length }; }"),
          scena('chiude ai nomi', "() => { N.S.tutte = N.S.nomi = 'chiude'; N.via(); N.avanti(60000); N.S.tutte = 'si'; return { t: N.torna(200000), n: N.S.aperture.length }; }"),
          scena('va e viene', "() => { N.via(); for (let i = 0; i < 6; i++) { N.vista(false); N.avanti(1100); N.vista(true); N.avanti(1250); } N.avanti(5000); return { isc: N.S.iscrizioni, ids: N.ids(), n: N.S.aperture.length }; }"),
          scena('via subito', "() => { N.via(); for (let i = 0; i < 5; i++) { N.avanti(250); N.nascondi(true); N.avanti(500); N.nascondi(false); } const a = N.stato().diario; N.avanti(5000); return { isc: N.S.iscrizioni, ids: N.ids(), accettate: a.accettate, messaggi: a.messaggi }; }"),
          scena('cade spesso', "() => { N.via(); for (let i = 0; i < 5; i++) { N.avanti(6000); N.S.prese.forEach(w => w.cade()); } N.avanti(6000); return { isc: N.S.iscrizioni, ids: N.ids(), n: N.S.aperture.length }; }"),
          scena('coda', "() => { " + PARTE + " N.S.prese[0].manda([0x20, 2, 0, 5, ...N.pos('/4/7777', [45.09, 7.68])]); N.avanti(300); return { vivi: N.L.filter(x => x.vivo).length, coda: N.L.some(x => x.id === '/4/7777'), t: N.torna(9000) }; }"),
          scena('cieco', "() => { N.S.tutte = 'cieco'; N.via(); return { t: N.torna(60000), isc: N.S.iscrizioni.map(x => x.length) }; }"),
          scena('notte', "() => { N.sposta(16 * 3600000); N.S.mezzi = {}; N.via(); N.avanti(180000); return { n: N.S.aperture.length, isc: N.S.iscrizioni.map(x => x.length), fase: N.stato().fase, vive: N.vive() }; }"),
          scena('notte cieca', "() => { N.sposta(16 * 3600000); N.S.tutte = 'cieco'; N.via(); return { t: N.torna(60000), n: N.S.aperture.length }; }"),
          scena('tre volte', "() => { N.S.chiude = true; N.via(); N.avanti(3500); const n = N.S.aperture.length; N.S.chiude = false; return { n, t: N.torna(60000) }; }"),
          scena('server giu', "() => { N.S.chiude = true; N.via(); N.avanti(300000); const n = N.S.aperture.length; N.avanti(7000); N.S.chiude = false; return { n, t: N.torna(120000) }; }"),
          scena('rete torna', "() => { " + PARTE + " N.S.chiude = true; N.S.prese.forEach(w => w.cade()); N.avanti(50000); N.S.chiude = false; N.rete(false); N.rete(true); return { t: N.torna(60000) }; }"),
          scena('rete bugiarda', "() => { N.rete(false, true); N.via(); return { t: N.torna(60000), spia: N.stato().fase }; }"),
          scena('senza rete', "() => { N.rete(false, true); N.S.chiude = true; N.via(); N.avanti(120000); return { n: N.S.aperture.length, fase: N.stato().fase, polso: (N.polsi.slice(-1)[0] || {}).fase, spia: FM_MEZZI.spia().colore }; }"),
          scena('orologio', "() => { N.S.chiude = true; N.via(); N.avanti(10000); N.sposta(-3600000); N.S.chiude = false; const t = N.torna(60000); N.S.mezzi = { '/15/12': [45.071, 7.681] }; N.sposta(-3600000); N.avanti(100000); return { t, ids: N.ids(), n: N.S.aperture.length }; }"),
          scena('sonno', "() => { " + PARTE + " N.guasto(); N.sposta(600000); return { t: N.torna(60000) }; }"),
          scena('storti', """() => { """ + PARTE + """ const w = N.S.prese[0], z = (t, x) => w.manda(N.pos(t, x)); ['{', 'null', '7', '"x"', '[]', '[1,2]', '[null,null]', '{"a":{"b":1}}', '[45.07]', '["45.07","7.68"]', '[1e999,7]'].forEach((x, i) => z('/4/' + (9000 + i), x)); z('', '[45,7]'); z('/', '[45.07,7.68]'); z('senzabarre', '[45.07,7.68]'); z('/__proto__/1', '[45.07,7.68]'); z('/constructor/toString', '[45.07,7.68]');
             w.manda([0x30, 0]); w.manda([0x30, 1, 0]); w.manda([0x30, 5, 0, 200, 1, 2, 3]); w.manda([0x90, 0]); w.manda([0xD0, 0]); w.manda([0x20, 0]); w.manda([]); N.avanti(3000); const n = N.S.aperture.length, t = N.torna(30000); w.onmessage({ data: 'testo e basta' }); return { n, t, testo: N.torna(30000), vive: N.vive() }; }"""),
          scena('enorme', "() => { " + PARTE + " N.S.finisce = false; N.S.prese[0].manda([0x30, 0xC0, 0x9A, 0x0C, 1, 2, 3]); return { t: N.torna(30000), vive: N.vive() }; }"),
          scena('non finisce', "() => { " + PARTE + " N.S.finisce = false; N.S.prese[0].readyState = 2; return { t: N.torna(30000) }; }"),
          scena('non parte', "() => { N.S.lancia = true; N.via(); N.avanti(5000); N.S.lancia = false; return { t: N.torna(30000) }; }"),
          scena('respinge', "() => { N.S.codice = 5; N.via(); N.avanti(5000); N.S.codice = 0; return { t: N.torna(30000) }; }"),
          scena('disegno', "() => { N.rompe = true; N.via(); N.avanti(5000); N.rompe = false; return { t: N.torna(5000), n: N.S.aperture.length }; }"),
          scena('via', "() => { " + PARTE + " const o = {}; N.vista(false); N.avanti(1100); o.vista = [N.vive(), N.L.length, N.stato().fase]; N.avanti(120000); o.fermo = N.S.aperture.length; N.vista(true); o.t1 = N.torna(9000); N.nascondi(true); o.nasc = [N.vive(), N.L.length]; N.avanti(60000); N.nascondi(false); o.t2 = N.torna(9000); return o; }"),
          scena('sbiadisce', "() => { " + PARTE + " const pieni = N.L.filter(v => v.vivo).length; N.S.chiude = true; N.S.prese.forEach(w => w.cade()); N.avanti(300); const dopo = N.L.filter(v => v.vivo).length, ci = N.L.length; N.avanti(17000); return { pieni, dopo, ci, fine: N.L.length }; }"),
          scena('lontano', "() => { N.vicine = []; N.via(); return { t: N.torna(9000), mia: N.L.some(v => v.mia) }; }"),
          scena('fasi', """() => { const o = [], f = () => o.push(N.stato().fase); N.via(); f(); N.avanti(1500); f(); N.S.chiude = true; N.S.prese.forEach(w => w.cade()); N.avanti(4000); f(); N.S.chiude = false; const n = N.S.aperture.length; N.avanti(4100); N.S.chiude = true; N.S.prese.forEach(w => w.cade()); N.avanti(40000); N.S.chiude = false; const a = N.S.aperture.length; FM_MEZZI.riprova && FM_MEZZI.riprova(); N.avanti(1200); f(); o.push(N.S.aperture.length - a); N.S.mezzi = {}; N.avanti(100000); f(); return { o }; }"""),
          scena('sosta', "() => { N.via(); N.avanti(30000); N.S.ogni = 0; N.avanti(80000); const n = N.S.aperture.length; N.S.ogni = 1000; return { n, t: N.torna(60000) }; }"))
        print('scene', json.dumps(R, ensure_ascii=False)[:6000])
        for k, x in R.items(): atteso(not x.get('rotta') and not x['err'], f'«{k}»: la scena arriva in fondo e il motore non solleva errori ({x.get("rotta") or x["err"][:2]})')
        g = lambda k: v('parte', k)
        atteso(g('a') == '/13B/7 /15/12 /4/2801' and g('fase') == 'diretta' and g('isc') == [['#']] and g('vive') == 1, 'si collega, chiede tutte le linee insieme («#») e in un secondo e mezzo ha i mezzi delle linee che l\'app conosce')
        atteso(g('lat') == 45.0801 and g('ritardo') is not None and g('ritardo') <= 400, 'una posizione nuova arriva alla mappa entro un quarto di secondo (più la rete), non al prossimo secondo')
        atteso(sotto('morto', 't', 20000) and v('morto', 'n') == 2 and v('morto', 'poi') == 2 and v('morto', 'attesa') == 0 and v('morto', 'vive') == 1, 'collegamento morto in silenzio: scoperto e riaperto da solo entro 20 secondi, una volta sola')
        atteso((v('zitto', 'ping') or 0) >= 3 and v('zitto', 'n') == 1, 'server zitto ma vivo: gli si chiede «ci sei?», risponde e il collegamento resta quello')
        atteso(v('saluto', 'n') == 2 and sotto('saluto', 't', 20000), 'il server apre e non si presenta: dopo otto secondi si riprova da capo')
        atteso(sotto('lento', 't', 90000) and v('lento', 'n') <= 4, 'rete lentissima (4 secondi e mezzo a messaggio): si aspetta di più a ogni tentativo e ci si collega lo stesso')
        attesi = sorted('/' + x + '/#' for x in ['4', '15', '13B', '10', '58B', 'ST2'])
        atteso(sorted(v('rifiuta', 'a') or []) == attesi and v('rifiuta', 'ids') == '/13B/7 /15/12 /4/2801', 'il server rifiuta «tutte le linee»: si chiede l\'elenco completo della città e i mezzi arrivano')
        atteso(bool(v('rifiuta', 'a')) and v('rifiuta', 'a') == v('rifiuta', 'b'), 'l\'elenco chiesto è identico (stesse linee, stesso ordine) anche con altre fermate vicine: al server non dice la zona')
        atteso(sotto('cieco', 't', 16000) and sotto('notte cieca', 't', 16000) and v('notte cieca', 'n') == 1, f"il server accetta «tutte le linee» ma non manda niente: entro un quarto di minuto si chiede l'elenco e i mezzi arrivano, anche di notte ({R['cieco']}, {R['notte cieca']})")
        atteso(sotto('chiude a tutte', 't', 8000) and v('chiude a tutte', 'nomi') == len(attesi), f"il server chiude a chi chiede «tutte le linee»: dopo due porte chiuse si chiede l'elenco e i mezzi arrivano ({R['chiude a tutte']})")
        atteso(v('chiude a tutte', 'n2') == 1 and sotto('chiude a tutte', 't2', 20000) and sotto('chiude a tutte', 't3', 3000), 'e la volta dopo si parte subito dall\'elenco, senza sbattere di nuovo')
        atteso(sotto('chiude ai nomi', 't', 70000), f"se invece è l'elenco che non va, si torna a chiedere «tutte le linee»: si provano a turno tutte e due ({R['chiude ai nomi']})")
        atteso(all(x == ['#'] for x in v('va e viene', 'isc') or [['?']]) and v('va e viene', 'ids') == '/13B/7 /15/12 /4/2801', f"chi entra ed esce in fretta dalla mappa non è un server che chiude: si continua a chiedere tutto insieme ({v('va e viene', 'n')} aperture)")
        atteso(v('via subito', 'accettate') == 5 and v('via subito', 'messaggi') == 0 and all(x == ['#'] for x in v('via subito', 'isc') or [['?']]) and v('via subito', 'ids') == '/13B/7 /15/12 /4/2801', f"nemmeno chi esce appena il server ha risposto, prima della prima posizione ({R['via subito']})")
        atteso((v('cade spesso', 'n') or 0) >= 4 and all(x == ['#'] for x in v('cade spesso', 'isc') or [['?']]) and v('cade spesso', 'ids') == '/13B/7 /15/12 /4/2801', f"e nemmeno un collegamento che cade spesso ma ogni volta ha dato posizioni ({R['cade spesso']})")
        atteso(v('coda', 'vivi') == 0 and v('coda', 'coda') is False and sotto('coda', 't', 5000), f"il server chiude con un rifiuto: quello che arriva attaccato in coda non conta, e ci si ricollega ({R['coda']})")
        atteso(v('notte', 'n') == 1 and v('notte', 'isc') == [1, len(attesi)] and v('notte', 'fase') == 'vuota' and v('notte', 'vive') == 1, f"di notte senza mezzi in giro: un collegamento solo, l'elenco chiesto una volta, e lo stato dice che non gira nessuno ({R['notte']})")
        atteso(v('tre volte', 'n') == 3 and sotto('tre volte', 't', 8000), 'il server chiude la porta tre volte: si riprova dopo 1, 2, 4 secondi e i mezzi arrivano')
        atteso(12 <= (v('server giu', 'n') or 0) <= 18 and sotto('server giu', 't', 32000), 'server giù per cinque minuti: si bussa ogni mezzo minuto (non di più) e quando torna i mezzi tornano entro mezzo minuto')
        atteso(sotto('rete torna', 't', 3000), 'torna la rete: si riprova subito, senza finire l\'attesa')
        atteso(sotto('rete bugiarda', 't', 4000), 'il telefono dice «senza rete» ma la rete c\'è: ci si collega lo stesso')
        atteso(3 <= (v('senza rete', 'n') or 0) <= 6 and v('senza rete', 'fase') == 'rete' and v('senza rete', 'polso') == 'rete' and v('senza rete', 'spia') == 'grigio', 'senza rete davvero: si prova ogni mezzo minuto, lo stato lo dice e la spia non diventa rossa (la colpa non è del server)')
        atteso(sotto('orologio', 't', 32000) and v('orologio', 'ids') == '/15/12', 'l\'orologio del telefono torna indietro di un\'ora: ci si collega lo stesso e i mezzi che tacciono spariscono')
        atteso(sotto('sonno', 't', 12000), 'il telefono si riaddormenta e il collegamento muore: al risveglio si chiede subito «ci sei?» e si riapre')
        atteso(v('storti', 'n') == 1 and sotto('storti', 't', 3000), 'messaggi storti, vuoti o tagliati: si scartano, il collegamento resta e i mezzi continuano')
        atteso(sotto('storti', 'testo', 5000) and v('storti', 'vive') == 1, 'un messaggio di tipo sbagliato (testo): non si prova a indovinare, si riapre e i mezzi tornano')
        atteso(sotto('enorme', 't', 5000) and v('enorme', 'vive') == 1, 'un pacchetto enorme: si chiude e si riapre subito, anche se il vecchio collegamento non finisce mai di chiudersi')
        atteso(sotto('non finisce', 't', 5000), 'collegamento rimasto a metà della chiusura: non si aspetta, se ne apre un altro')
        atteso(sotto('non parte', 't', 9000) and sotto('respinge', 't', 9000), 'il telefono non lascia aprire, o il server respinge: si riprova finché va')
        atteso(sotto('disegno', 't', 3000) and v('disegno', 'n') == 1, 'un errore nel disegno della mappa non ferma il collegamento')
        atteso(v('via', 'vista') == [0, 0, ''] and v('via', 'fermo') == 1 and sotto('via', 't1', 3000) and v('via', 'nasc') == [0, 0] and sotto('via', 't2', 3000), 'mappa non in vista o app in secondo piano: collegamento chiuso, nessun tentativo; tornando i mezzi tornano entro tre secondi')
        atteso([v('sbiadisce', k) for k in ('pieni', 'dopo', 'ci', 'fine')] == [3, 0, 3, 0], f'cade il collegamento: i mezzi sbiadiscono subito (non sono più posizioni fresche) e dopo quindici secondi spariscono ({R["sbiadisce"]})')
        atteso(sotto('lontano', 't', 4000) and v('lontano', 'mia') is False, 'mappa aperta senza fermate in elenco: i mezzi della città arrivano lo stesso')
        o = v('fasi', 'o') or []; atteso(o == ['collego', 'diretta', 'ricollego', 'diretta', 1, 'vuota'], f'lo stato dice sempre com\'è: mi collego, in diretta, mi ricollego, un tocco riprova subito, nessun mezzo ({o})')
        atteso((v('sosta', 'n') or 0) >= 2 and sotto('sosta', 't', 30000), 'collegati ma di giorno le posizioni si fermano: si riapre, e quando ripartono arrivano')
        # quattrocento giri di guasti a caso, cinque minuti l'uno: quando tutto torna a posto i mezzi tornano da soli, sempre con un collegamento solo
        CASO = """semi => semi.map(seme => { let s = seme; const c = () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }, S = N.S, sano = () => Object.assign(S, { apre: true, saluta: true, codice: 0, tutte: 'si', nomi: true, risponde: true, ogni: 1000, chiude: false, lancia: false, finisce: true, ritardo: 100, rompe: false });
          let due = 0, storia = [], ore = 0; Object.assign(S.mezzi, { '/4/2801': [45.07, 7.68], '/15/12': [45.071, 7.681], '/13B/7': [45.072, 7.682], '/STX/9': [45.07, 7.68] }); /* a ogni giro dal loro posto: salendo sempre verso nord, dopo quattro ore uscirebbero dalla zona di Torino */ const G = { chiude: () => { S.chiude = true; S.prese.forEach(w => { if (w.readyState < 2) w.cade(); }); }, muore: () => N.guasto(), nonapre: () => { S.apre = false; N.guasto(); }, nonsaluta: () => { S.saluta = false; N.guasto(); }, codice: () => { S.codice = 5; N.guasto(); }, no: () => { S.tutte = 'no'; }, cieco: () => { S.tutte = 'cieco'; }, muto: () => { S.risponde = false; S.ogni = 0; }, zitto: () => { S.ogni = 0; }, lancia: () => { S.lancia = true; }, nonfinisce: () => { S.finisce = false; }, rompe: () => { S.rompe = true; }, lento: () => { S.ritardo = 3000; },
            enorme: () => S.prese.forEach(w => w.manda([0x30, 0xC0, 0x9A, 0x0C, 1])), spezza: () => S.prese.forEach(w => w.manda([0x30, 90, 0, 9])), staccarete: () => N.rete(false), riattacca: () => N.rete(true), avantiora: () => { const x = 60000 * Math.ceil(c() * 60); ore += x; N.sposta(x); }, indietro: () => { const x = 60000 * Math.ceil(c() * 60); ore -= x; N.sposta(-x); }, via: () => N.vista(false), torna: () => N.vista(true), giu: () => N.nascondi(true), su: () => N.nascondi(false), altre: () => { N.vicine = [['4'], ['15', '10'], []][Math.floor(c() * 3)]; N.via(); }, sano,
            rifiuta: () => { S.tutte = 'no'; }, cieco: () => { S.tutte = 'cieco'; }, sbatte: () => { S.tutte = 'chiude'; }, nonomi: () => { S.nomi = c() < .5 ? 'chiude' : false; } }; /* gli ultimi quattro solo nei giri pari: il server cambia idea su che cosa lascia ascoltare */
          const nomi = Object.keys(G).slice(0, seme % 2 ? -4 : undefined); N.via(); let fine = N.ora() + 300000; while (N.ora() < fine) { const k = nomi[Math.floor(c() * nomi.length)]; storia.push(k); G[k](); const q = 250 * Math.ceil(c() * 60); for (let i = 0; i < q; i += 250) { N.avanti(250); due = Math.max(due, N.vive()); } }
          sano(); if (ore) N.sposta(-ore); N.vista(true); if (document.hidden) N.nascondi(false); if (!navigator.onLine) N.rete(true); N.vicine = ['4']; N.via(); const t = N.torna(60000), vive = N.vive(); N.vista(false); N.avanti(2000); const chiusi = N.chiusi(); N.vista(true); S.prese.length = 0; return [seme, t, due, vive, chiusi, t === null ? storia.slice(-12).join(' ') : '']; })"""
        G = await asyncio.gather(*[prova(b, CASO, list(range(i * 100 + 1, i * 100 + 101))) for i in range(4)]); T = [x for g in G for x in g['r']]; peggio = max((x[1] if x[1] is not None else 10**9) for x in T)
        print('guasti a caso', len(T), 'peggio', peggio, [x for x in T if x[1] is None or x[1] > (35000 if x[0] % 2 else 55000) or x[2] > 1 or x[3] != 1 or not x[4]][:5]); print('errori', [e for g in G for e in g['err']][:3])
        atteso(len(T) == 400 and all(x[1] is not None and x[1] <= (35000 if x[0] % 2 else 55000) for x in T), 'quattrocento giri di guasti a caso: quando tutto torna a posto i mezzi tornano sempre, da soli, entro 35 secondi (55 se il server aveva rifiutato ogni ascolto)')
        atteso(all(x[2] <= 1 and x[3] == 1 and x[4] for x in T) and not any(g['err'] for g in G), 'mai due collegamenti insieme, mai un errore, e fuori dalla mappa tutto chiuso')
        await b.close()
    print('falliti', len(FALLITI)); sys.exit(1 if FALLITI else 0)
asyncio.run(main())
