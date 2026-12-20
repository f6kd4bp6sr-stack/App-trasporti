#!/bin/sh
# Prima di pubblicare Family e Muoviti: costruisce, controlla e prova tutto. Se qualcosa non va si ferma con un errore.
#   sh sorgenti/controlla.sh            → sintassi, costruzione, segreti e nomi, tutte le prove
# Le cartelle costruite (family, muoviti, festa, stampa, carte) non vanno nel repository: le ricostruisce GitHub a ogni pubblicazione.
RADICE=$(cd "$(dirname "$0")/.." && pwd); cd "$RADICE" || exit 2
echo "1. sintassi"; for f in sorgenti/family/*.js sorgenti/family/moduli/*/modulo.js; do node --check "$f" || exit 1; done
echo "2. costruzione"; python3 sorgenti/family/pubblica.py >/dev/null || exit 1; python3 sorgenti/muoviti/pubblica.py >/dev/null || exit 1; python3 sorgenti/festa/pubblica.py >/dev/null || exit 1; python3 sorgenti/carte-app/pubblica.py >/dev/null || exit 1
# la festa del biglietto deve restare staccata da Family: niente motore, niente memoria del telefono, niente richieste in rete
if grep -n -E "motore\.js|localStorage|sessionStorage|indexedDB|fetch\(|XMLHttpRequest|serviceWorker|api\.github|FM1:" festa/index.html stampa/index.html | head -3 | grep .; then echo "✗ le pagine della festa e della stampa non devono usare niente di Family né la rete"; exit 1; fi
for f in family/*/motore.js muoviti/family-motore.js family/moduli/*.js; do node --check "$f" || exit 1; done
echo "3. segreti e nomi"
if grep -r -n -I -E "ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|FM1:[A-Za-z0-9_-]{40,}" family muoviti festa stampa carte sorgenti configurazione --exclude-dir=node_modules | head -3 | grep .; then echo "✗ c'è una chiave nel codice"; exit 1; fi
# i nomi veri non stanno nella repository: se esiste il file locale sorgenti/prove/.nomi-privati (uno per riga, ignorato da git) si controlla che non compaiano
if [ -s sorgenti/prove/.nomi-privati ]; then
  if grep -r -n -I -i -w -F -f sorgenti/prove/.nomi-privati family festa stampa/index.html carte sorgenti/family sorgenti/festa sorgenti/stampa sorgenti/carte-app sorgenti/prove muoviti/index.html muoviti/*.js sorgenti/muoviti configurazione 2>/dev/null | grep -v "\.nomi-privati" | head -5 | cut -c1-160 | grep .; then echo "✗ c'è un nome di famiglia nel codice pubblico"; exit 1; fi
fi
# nessuna pagina pubblicata deve finire nei motori di ricerca (l'indirizzo delle app non è pubblico)
for f in family/a/index.html muoviti/index.html festa/index.html stampa/index.html carte/index.html strumenti/vuota.html; do grep -q 'name="robots" content="noindex' "$f" || { echo "✗ $f senza noindex"; exit 1; }; done
echo "4. prove"; sh sorgenti/prove/tutte.sh || { echo "✗ prove fallite: non pubblicare"; exit 1; }
echo "✓ tutto a posto: si può fare commit e push (la pubblicazione la fa GitHub, quando Marco lo dice)"
