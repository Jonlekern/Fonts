#!/bin/bash
# Télécharge les polices des maîtres : les familles de familles.txt, telles que
# les distribue le projet Fontsource sur le registre npm (paquets @fontsource/<famille>).
#
#   bash telecharge.sh DOSSIER_DE_TRAVAIL
#
# Ne garde que ce qui sert : les fichiers latins de chaque graisse, et les
# fichiers cyrilliques en 400 et 700. Les polices ne sont pas recopiées dans ce
# dépôt : elles restent dans le dossier de travail.
set -u
ici="$(cd "$(dirname "$0")" && pwd)"
travail="${1:?indique un dossier de travail}"
mkdir -p "$travail/x" "$travail/paquets"
cd "$travail/paquets" || exit 1

for famille in $(cat "$ici/familles.txt"); do
  [ -d "../x/$famille" ] && continue
  if npm pack --silent "@fontsource/$famille" >/dev/null 2>&1; then
    archive=$(ls fontsource-"$famille"-[0-9]*.tgz 2>/dev/null | head -1)
    mkdir -p "../x/$famille"
    tar -xzf "$archive" -C "../x/$famille" --wildcards \
      'package/files/*-latin-[0-9]00-*.woff2' \
      'package/files/*-cyrillic-[47]00-normal.woff2' 2>/dev/null
    rm -f "$archive"
    echo "ok $famille $(ls "../x/$famille/package/files" 2>/dev/null | wc -l)"
  else
    echo "ECHEC $famille"
  fi
done
echo FIN
