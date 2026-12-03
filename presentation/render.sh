#!/usr/bin/env bash
# Build the deck, render it with Windows PowerPoint (WSL), copy the PDF back.
# Usage: presentation/render.sh PNG_DIR   (PNG_DIR receives per-slide images for inspection)
set -euo pipefail
cd "$(dirname "$0")/.."
PY="${SLIDES_PYTHON:-$HOME/.venvs/adaptivehealth-slides/bin/python}"
"$PY" presentation/build_deck.py
WTMP="$(powershell.exe -NoProfile -Command '$env:TEMP' | tr -d '\r')"
WORK="$(wslpath -u "$WTMP")/adaptivehealth-render-$$"
mkdir -p "$WORK"
cp presentation/AdaptiveHealth_slides.pptx presentation/export_pdf.ps1 "$WORK/"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$(wslpath -w "$WORK/export_pdf.ps1")" \
  -Deck "$(wslpath -w "$WORK/AdaptiveHealth_slides.pptx")" -OutDir "$(wslpath -w "$WORK")" | tr -d '\r'
cp "$WORK/slides.pdf" presentation/AdaptiveHealth_slides.pdf
mkdir -p "$1"
cp "$WORK"/slide*.png "$1/"
rm -rf "$WORK"
"$PY" presentation/check_deck.py
