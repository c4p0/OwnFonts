#!/usr/bin/env bash
# Descarga la base de geolocalización DB-IP Lite (país y ciudad; CC BY 4.0,
# https://db-ip.com) que usa stats.js. Se publica cada mes; si la del mes aún
# no está, prueba con la del anterior. El servidor la recarga solo (cada hora).
#
# Uso (como el usuario de la aplicación):
#   sudo -u ownfonts /opt/ownfonts/scripts/update-geoip.sh
set -euo pipefail

APP_DIR="$(cd "$(dirname "$0")/.." && pwd)"
DATA_DIR="${DATA_DIR:-$APP_DIR/storage}"
DEST="${GEOIP_DB:-$DATA_DIR/geoip/dbip-city-lite.mmdb}"
mkdir -p "$(dirname "$DEST")"
TMP=$(mktemp "$(dirname "$DEST")/.dbip.XXXXXX")
trap 'rm -f "$TMP" "$TMP.gz"' EXIT

for month in "$(date -u +%Y-%m)" "$(date -u -d "$(date -u +%Y-%m-01) -1 month" +%Y-%m)"; do
  url="https://download.db-ip.com/free/dbip-city-lite-$month.mmdb.gz"
  if curl -fsSL --retry 2 --max-time 600 -o "$TMP.gz" "$url"; then
    gunzip -c "$TMP.gz" > "$TMP"
    # Un archivo .mmdb termina con sus metadatos tras esta marca
    if [[ $(stat -c %s "$TMP") -gt 10000000 ]] && LC_ALL=C grep -aq $'\xab\xcd\xefMaxMind.com' <(tail -c 200000 "$TMP"); then
      chmod 644 "$TMP"
      mv -f "$TMP" "$DEST"
      echo "OK: base de geolocalización $month en $DEST"
      exit 0
    fi
    echo "AVISO: $url no parece una base .mmdb válida" >&2
  fi
done
echo "ERROR: no se pudo descargar la base de DB-IP" >&2
exit 1
