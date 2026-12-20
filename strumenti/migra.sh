#!/bin/sh
# Trasloco di Family, Muoviti, Festa, Stampa e Carte da mie-app a questo repository, con la storia delle modifiche.
#   sh strumenti/migra.sh            → prova: prepara tutto nel ramo locale «migrazione», non invia niente
#   sh strumenti/migra.sh --invia    → come sopra, poi invia il ramo «migrazione» (non main)
# Porta solo i sorgenti, le librerie dei QR e i dati GTT; le cartelle pubblicate no (le costruisce GitHub).
# Testi da togliere da tutta la storia (fermate di casa e simili): nel file .migra-togli.txt, che non va mai nel repository,
# una riga per testo nel formato di git filter-repo --replace-text (es. regex:"pal": \["123", "456"\]==>"pal": []).
# Serve git-filter-repo (pip install git-filter-repo).
set -e
INVIA=$1
QUI=$(cd "$(dirname "$0")/.." && pwd); T=$(mktemp -d); cd "$QUI"
command -v git-filter-repo >/dev/null || { echo "serve git-filter-repo: pip install git-filter-repo"; exit 2; }
git diff --quiet && git diff --cached --quiet || { echo "ci sono modifiche non salvate: prima un commit"; exit 2; }
echo "1. copia completa di mie-app"; git clone -q https://github.com/f6kd4bp6sr-stack/mie-app "$T/mie"
cd "$T/mie"
echo "2. solo le parti che traslocano"
set -- --path sorgenti/family --path sorgenti/muoviti --path sorgenti/festa --path sorgenti/stampa --path sorgenti/carte-app \
  --path sorgenti/mappa --path sorgenti/vicino --path sorgenti/avvisi --path sorgenti/prove --path sorgenti/controlla.sh --path sorgenti/package.json --path sorgenti/package-lock.json \
  --path licenze/jsqr.js --path licenze/qrcode.js --path licenze/LICENSE-jsQR.txt --path licenze/LICENSE-qrcode.txt \
  --path muoviti/fermate.json --path muoviti/strade.json --path muoviti/linee-gtt.json --path muoviti/mappa --path muoviti/icon-180.png --path muoviti/icon-192.png --path muoviti/icon-512.png
[ -s "$QUI/.migra-togli.txt" ] && set -- "$@" --replace-text "$QUI/.migra-togli.txt" && echo "   tolgo dalla storia i testi di .migra-togli.txt"
git filter-repo --force --quiet "$@"
echo "   $(git rev-list --count HEAD) modifiche, $(du -sh .git | cut -f1)"
cd "$QUI"
echo "3. ramo «migrazione»"
git fetch -q "$T/mie" HEAD:refs/heads/da-mie-app
git checkout -q -B migrazione
git merge -q --allow-unrelated-histories --no-edit -m "Trasloco da mie-app (storia delle sole parti spostate)" da-mie-app
git branch -q -D da-mie-app; rm -rf "$T"
echo "   pronto: $(git rev-list --count HEAD) modifiche nel ramo migrazione"
if [ "$INVIA" = "--invia" ]; then git push -u origin migrazione; else echo "   (prova: niente inviato; per inviare: --invia)"; fi
echo "Poi: i passi 4–9 di MIGRAZIONE.md"
