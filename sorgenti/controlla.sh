#!/bin/sh
# Prima di pubblicare Family e Muoviti: costruisce, controlla e prova tutto. Se qualcosa non va si ferma con un errore.
#   sh sorgenti/controlla.sh            → sintassi, costruzione, segreti e nomi, tutte le prove
#   sh sorgenti/controlla.sh attendi    → dopo «git push»: aspetta che GitHub Pages pubblichi; se resta in coda più di 5 minuti
#                                         rimanda la pubblicazione con un commit vuoto (una volta) e aspetta ancora
RADICE=$(cd "$(dirname "$0")/.." && pwd); cd "$RADICE" || exit 2
if [ "$1" = "attendi" ]; then
  command -v gh >/dev/null || { echo "serve il comando gh"; exit 2; }
  RIPROVATO=0; T0=$(date +%s)
  while :; do
    RIGA=$(gh run list -L 1 --json status,conclusion,headSha -q '.[0] | .status + " " + (.conclusion // "") + " " + .headSha' 2>/dev/null); STATO=${RIGA%% *}
    ULTIMO=$(git rev-parse origin/main 2>/dev/null)
    case "$RIGA" in "completed success $ULTIMO"*) echo "✓ pubblicato ($(cut -c7-12 muoviti/version.json 2>/dev/null))"; exit 0;; "completed failure"*|"completed cancelled"*) echo "✗ pubblicazione non riuscita: $RIGA"; exit 1;; esac
    PASSATI=$(( $(date +%s) - T0 ))
    if [ "$STATO" = "queued" ] && [ $PASSATI -gt 300 ] && [ $RIPROVATO -eq 0 ]; then
      echo "… in coda da più di 5 minuti: rimando la pubblicazione"; git commit -q --allow-empty -m "Ripubblica (la pubblicazione precedente è rimasta in coda)" && git pull -q --rebase && git push -q; RIPROVATO=1; T0=$(date +%s)
    fi
    [ $PASSATI -gt 900 ] && { echo "✗ dopo 15 minuti non è ancora pubblicato: $RIGA"; exit 1; }
    sleep 15
  done
fi
echo "1. sintassi"; for f in sorgenti/family/*.js sorgenti/family/moduli/*/modulo.js; do node --check "$f" || exit 1; done
echo "2. costruzione"; python3 sorgenti/family/pubblica.py >/dev/null || exit 1; python3 sorgenti/muoviti/pubblica.py >/dev/null || exit 1; python3 sorgenti/festa/pubblica.py >/dev/null || exit 1
# la festa del biglietto deve restare staccata da Family: niente motore, niente memoria del telefono, niente richieste in rete
if grep -n -E "motore\.js|localStorage|sessionStorage|indexedDB|fetch\(|XMLHttpRequest|serviceWorker|api\.github|FM1:" festa/index.html stampa/index.html | head -3 | grep .; then echo "✗ le pagine della festa e della stampa non devono usare niente di Family né la rete"; exit 1; fi
for f in family/*/motore.js muoviti/family-motore.js family/moduli/*.js; do node --check "$f" || exit 1; done
echo "3. segreti e nomi"
if git grep -n -I -E "ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|FM1:[A-Za-z0-9_-]{40,}" -- family muoviti festa stampa sorgenti/family sorgenti/muoviti sorgenti/festa sorgenti/stampa sorgenti/prove | head -3 | grep .; then echo "✗ c'è una chiave nel codice"; exit 1; fi
# i nomi veri non stanno nella repository: se esiste il file locale sorgenti/prove/.nomi-privati (uno per riga, ignorato da git) si controlla che non compaiano
if [ -s sorgenti/prove/.nomi-privati ]; then
  if grep -r -n -I -i -w -F -f sorgenti/prove/.nomi-privati family festa stampa/index.html sorgenti/family sorgenti/festa sorgenti/stampa sorgenti/prove muoviti/index.html muoviti/*.js sorgenti/muoviti 2>/dev/null | grep -v "\.nomi-privati" | head -5 | cut -c1-160 | grep .; then echo "✗ c'è un nome di famiglia nel codice pubblico"; exit 1; fi
fi
echo "4. prove"; sh sorgenti/prove/tutte.sh || { echo "✗ prove fallite: non pubblicare"; exit 1; }
echo "✓ tutto a posto: si può fare commit e push, poi «sh sorgenti/controlla.sh attendi»"
