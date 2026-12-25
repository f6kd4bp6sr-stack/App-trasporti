import copy, datetime, json, os, re, sys, urllib.error
"""Il raccoglitore delle novità (sorgenti/novita/novita.py), senza rete: fonti finte, memoria, documenti nuovi o cambiati, fonti che non rispondono."""
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(QUI, '..', 'novita')); import novita as N
male = []
def atteso(ok, cosa):
    if not ok: male.append(cosa); print('NO', cosa)
N.time.sleep = lambda s: None
base = json.load(open(os.path.join(QUI, '..', 'novita', 'base.json'), encoding='utf-8')); ORA = datetime.datetime(2026, 12, 25, 6, 30, tzinfo=N.ROMA)
extra = [{'date': '2026-12-24T09:00:00', 'title': {'rendered': 'Sciopero &#8211; <b>Chivasso</b>'}, 'link': 'https://www.extrato.it/a'}, {'date': '2026-12-24T09:00:00', 'title': {'rendered': 'Linea 252 Giaveno'}, 'link': 'https://www.extrato.it/b'}]
avvisi = {'voci': [{'date': '2026-12-18', 'titolo': 'Convocazione', 'url': 'https://www.uniupo.it/en/x', 'stato': 'in corso', 'fonte': 'UPO', 'dettaglio': 'alle 8:45'}, {'date': '2026-12-02', 'titolo': 'Vecchio', 'url': 'https://www.uniupo.it/y', 'stato': 'in corso'}]}
riempi = 'x' * 6000; st = {'pdf': '<a href="/sites/default/files/a.pdf">Primo</a>', 'lm': None, 'giu': (), 'avvisi': avvisi}
def finto(u, metodo='GET'):
    if any(g in u for g in st['giu']): raise urllib.error.URLError('giù')
    if metodo == 'HEAD': return '', {'Last-Modified': st['lm'] or base['documenti'][u][3]}
    if 'extrato' in u: return json.dumps(extra), {}
    if 'ufficiale.json' in u: return json.dumps(st['avvisi']), {}
    if u == 'https://www.mur.gov.it/it': return '<a href="/it/news/mercoledi-09122026/m">Medicina: fondi</a><a href="/it/news/venerdi-27112026/b">Biomedicina: libro</a>', {}
    if 'comunicati-stampa' in u: return '<article><div>24 novembre 2026</div><a href="/ateneo/comunicati-stampa/t">I test TOLC</a></article><article>23 dicembre 2026<a href="/ateneo/comunicati-stampa/r">Batteri e ricotta</a></article>', {}
    if 'rss.xml' in u: return '<item><title>Open Day</title><link>https://www.polito.it/od</link>&lt;time datetime="2026-12-20T1"</item>', {}
    if 'cisiaonline' in u: return '<div class="box-news">11 Novembre 2026<a href="/news/c" title="c">Nuovo calendario TOLC</a></div>', {}
    return riempi + st['pdf'], {}
vero = N.chiedi; N.chiedi = finto
T = lambda j, k: [v['t'] for v in j['voci'][k]]
a = N.aggiorna({}, base, ORA)
atteso('Sciopero – Chivasso' in T(a, 'caluso') and not any('252' in x for x in T(a, 'caluso')), 'Extra.To: testo pulito, solo ciò che riguarda la sezione: ' + str(T(a, 'caluso')))
atteso('Medicina: fondi' in T(a, 'semestre') and not any('Biomed' in x or x == 'Vecchio' for x in T(a, 'semestre')), 'Ministero e avvisi: ' + str(T(a, 'semestre')))
atteso(next(v for v in a['voci']['semestre'] if v['t'] == 'Convocazione')['u'] == N.UPO, 'la pagina inglese diventa quella italiana')
atteso({'I test TOLC', 'Open Day', 'Nuovo calendario TOLC'} <= set(T(a, 'ingegneria')) and not any('ricotta' in x for x in T(a, 'ingegneria')), 'Politecnico e CISIA: ' + str(T(a, 'ingegneria')))
atteso(not any('documento' in x.lower() for k in a['voci'] for x in T(a, k)), 'la prima volta i documenti già presenti non sono novità')
atteso(all(v['u'].startswith('https://') and re.fullmatch(r'\d{4}-\d\d-\d\d', v['d']) and v['f'] for L in a['voci'].values() for v in L) and all([v['d'] for v in L] == sorted((v['d'] for v in L), reverse=True) for L in a['voci'].values()), 'ogni voce ha data e fonte, dalla più recente')
atteso(N.aggiorna(copy.deepcopy(a), base, ORA) == a, 'rileggere non raddoppia niente')
st.update(pdf=st['pdf'] + '<a href="/sites/default/files/b.pdf">Aule</a>', lm='Sat, 26 Dec 2026 08:00:00 GMT', avvisi={'voci': []}, giu=('extrato', 'mur.gov.it/it'))
prima = copy.deepcopy(a); b = N.aggiorna(a, base, ORA + datetime.timedelta(days=1))
atteso('Nuovo documento: Aule' in T(b, 'semestre') and 'Nuovo documento: Aule' in T(b, 'ingegneria'), 'un documento nuovo nella pagina è una novità: ' + str(T(b, 'semestre')))
atteso('Documento aggiornato: bando di Ingegneria 2027/28' in T(b, 'ingegneria'), 'un documento cambiato è una novità')
atteso('Convocazione' not in T(b, 'semestre'), 'un avviso tolto dalla fonte sparisce')
atteso('Sciopero – Chivasso' in T(b, 'caluso') and b['fonti']['extrato'] == '2026-12-25' and b['fonti']['cisia'] == '2026-12-26', 'una fonte giù lascia le sue notizie e il suo ultimo giorno buono')
atteso(b['mute']['caluso'] == [{'f': 'Extra.To', 'u': 'https://www.extrato.it/', 'da': '2026-12-25'}] and b['mute']['semestre'][0]['f'].startswith('Ministero') and b['mute']['ingegneria'] == [] and not any(a['mute'].values()), 'le fonti non lette oggi si dicono: ' + str(b['mute']))
atteso(a == prima, 'il file di prima non viene toccato')
st.update(giu=()); d = N.aggiorna(b, base, ORA + datetime.timedelta(days=200)); atteso(len(d['voci']['caluso']) >= 4 and all(len(L) <= N.QUANTE for L in d['voci'].values()), 'le vecchie scadono, quelle scritte a mano restano')
# un sito che chiude la connessione: si riprova; un rifiuto resta un rifiuto
N.chiedi = vero; conta = []
def rete(r, timeout=0): conta.append(1); raise (ConnectionResetError() if 'cade' in r.full_url else urllib.error.HTTPError(r.full_url, 403, 'no', {}, None))
N.urllib.request.urlopen, salvo = rete, N.urllib.request.urlopen
for u, n in (('https://cade.it/', 3), ('https://rifiuta.it/', 1)):
    conta.clear(); atteso(N.prova(N.chiedi, u)[0] is None and len(conta) == n, f'{u}: {len(conta)} tentativi')
N.urllib.request.urlopen = salvo
print('errori', male); sys.exit(1 if male else 0)
