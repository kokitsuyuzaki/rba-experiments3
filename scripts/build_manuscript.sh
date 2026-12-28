#!/usr/bin/env bash
# Build manuscript PDF: pandoc (markdown -> typst) + typst, from envs/rba3-doc.yml. (conda quarto package lacks its resources)
set -euo pipefail
cd "$(dirname "$0")/../manuscript"; B=/data/conda/envs/rba3-doc/bin; mkdir -p build
for f in paper supplement; do
  $B/pandoc $f.qmd -f markdown -t typst -s --metadata-file=typst_meta.yaml -o build/$f.typ
  sed -i 's#"\.\./results/#"../../results/#g' build/$f.typ
  $B/typst compile --root .. build/$f.typ build/$f.pdf
done
echo built manuscript/build/{paper,supplement}.pdf
