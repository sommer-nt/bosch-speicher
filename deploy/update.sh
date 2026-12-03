#!/usr/bin/env bash
# Neue Version der Speicherauswahl einspielen – egal aus welchem Ordner aufgerufen:
#   ~/bosch-speicher/deploy/update.sh
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
echo "▶ Code holen …"
git pull --ff-only
echo "▶ Container neu bauen und starten …"
docker compose -p speicher up -d --build
port=$(grep -s '^APP_PORT=' .env | cut -d= -f2); port=${port:-8505}
echo -n "▶ Prüfen (Port $port) … "
for i in $(seq 1 30); do
  if curl -fs "http://127.0.0.1:$port/_stcore/health" >/dev/null; then
    echo "ok"
    echo "✔ Fertig: https://speicher.sommer-nt.de – Stand $(git log -1 --format='%h %s')"
    exit 0
  fi
  sleep 2
done
echo "FEHLER – Logs: docker compose -p speicher logs --tail 50 app"
exit 1
