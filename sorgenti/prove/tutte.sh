#!/bin/sh
# Tutte le prove di Family e Muoviti, sulle app pubblicate nella cartella della repository (family/, muoviti/).
# Uso: sh sorgenti/prove/tutte.sh [nome_prova ...]     (prima: python3 sorgenti/family/pubblica.py && python3 sorgenti/muoviti/pubblica.py)
# Servono python3 con playwright (pip install playwright && playwright install chromium). Niente esce in rete: GitHub e GTT sono finti.
QUI=$(cd "$(dirname "$0")" && pwd); RADICE=$(cd "$QUI/../.." && pwd); PORTA=8766; cd "$RADICE" || exit 2
# Dalle 2 alle 5 l'app di Marco non chiede gli orari a GTT (lo fa apposta: di notte non passa niente) e le prove degli orari non possono passare.
# Di notte, quindi, le prove girano con l'orologio di Tokyo: stesso giorno, tarda mattina. Per provare con l'ora vera: PROVE_ORA_VERA=1 sh sorgenti/prove/tutte.sh
ORA=$(date +%H); if [ -z "$PROVE_ORA_VERA" ] && [ "$ORA" -ge 1 ] && [ "$ORA" -lt 5 ]; then export TZ=Asia/Tokyo; echo "(notte: le prove girano con l'ora di Tokyo, $(date '+%d/%m %H:%M'))"; fi
python3 -m http.server $PORTA >/dev/null 2>&1 & SRV=$!; trap 'kill $SRV 2>/dev/null' EXIT; trap 'echo "interrotte"; exit 130' INT TERM; sleep 1
if [ $# -gt 0 ]; then PROVE="$*"; else PROVE=$(cd "$QUI" && ls *_t.py | sed 's/\.py$//'); fi
ROTTE=0; TOT=0; SALTATE=0
for p in $PROVE; do TOT=$((TOT+1)); OUT=$(timeout 420 python3 "$QUI/$p.py" 2>&1); COD=$?
  MALE=""
  [ $COD -ne 0 ] && MALE="si è fermata (codice $COD)"
  echo "$OUT" | grep -q "FALLITO" && MALE="$MALE controlli falliti;"
  echo "$OUT" | grep -E "errori" | grep -q -E "\[[^]]+\]" && MALE="$MALE errori nella pagina;"
  echo "$OUT" | grep -E "PROBLEMI:" | grep -v -q -E "PROBLEMI: (\[\]|nessuno)$" && echo "$OUT" | grep -q "PROBLEMI:" && MALE="$MALE problemi di impaginazione o di contenuto;"
  if [ -n "$MALE" ]; then ROTTE=$((ROTTE+1)); echo "✗ $p: $MALE"; echo "$OUT" | grep -E "FALLITO|Error|errori|PROBLEMI" | grep -v -E "errori \[\]( \[\])?$|PROBLEMI: (\[\]|nessuno)$" | head -8 | cut -c1-300 | sed 's/^/    /'
    # se si è fermata con un'eccezione: la riga della prova dove è successo (e l'uscita intera resta in un file, per capire le cadute saltuarie)
    if [ $COD -ne 0 ]; then echo "$OUT" | grep -A1 -E "_t\.py\", line [0-9]+" | tail -2 | cut -c1-300 | sed 's/^/    /'; mkdir -p "${TMPDIR:-/tmp}/prove-family"; echo "$OUT" > "${TMPDIR:-/tmp}/prove-family/$p.caduta.txt"; echo "    uscita intera: ${TMPDIR:-/tmp}/prove-family/$p.caduta.txt"; fi
  elif echo "$OUT" | grep -q "^SALTATA"; then SALTATE=$((SALTATE+1)); echo "– $p: saltata ($(echo "$OUT" | grep "^SALTATA" | head -1 | cut -c1-120))"
  else echo "✓ $p"; fi
done
echo "Prove: $TOT · fallite: $ROTTE · saltate: $SALTATE"; [ $ROTTE -eq 0 ]
