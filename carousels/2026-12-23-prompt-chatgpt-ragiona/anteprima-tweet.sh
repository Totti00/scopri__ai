#!/bin/bash
# Bozza in stile tweet: tweet.py cancella exports/slide-*, quindi lavora in una cartella a parte e copia il risultato in exports/tweet/.
# Uso (dalla cartella del carosello): bash anteprima-tweet.sh
set -e
qui="$(cd "$(dirname "$0")" && pwd)"; t="$(mktemp -d)"
for v in "" -b -c; do mkdir -p "$t/x$v"; ln -s "$qui/media" "$t/x$v/media"; cp "$qui/tweet$v.json" "$t/x$v/tweet.json"; python3 "$qui/../../strumenti/tweet.py" "$t/x$v/tweet.json" --anteprima > "$t/x$v/log" & done
wait; cat "$t"/x*/log | grep -v "^slide" || true
mkdir -p "$qui/exports/tweet"; cp "$t"/x/exports/* "$qui/exports/tweet/"
for v in b c; do cp "$t/x-$v/exports/slide-01.png" "$qui/exports/tweet/copertina-$v.png"; done
rm -r "$t"
