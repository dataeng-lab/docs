#!/bin/sh
# Render an .excalidraw.svg to PNG with macOS Quick Look so it can be inspected.
# usage: preview.sh <file.excalidraw.svg> [out_dir]   -> prints the PNG path
# Quick Look crops to a square, so the SVG is padded to a square canvas first.
set -e
svg="$1"; out="${2:-${TMPDIR:-/tmp}}"
mkdir -p "$out"
n=$(basename "$svg" .excalidraw.svg)
w=$(grep -o 'viewBox="0 0 [0-9.]*' "$svg" | awk '{print $3}')
sed -E "s/viewBox=\"0 0 ([0-9.]+) [0-9.]+\" width=\"[0-9.]+\" height=\"[0-9.]+\"/viewBox=\"0 0 \1 \1\" width=\"$w\" height=\"$w\"/" "$svg" > "$out/prev-$n.svg"
qlmanage -t -s 1400 -o "$out" "$out/prev-$n.svg" >/dev/null 2>&1
echo "$out/prev-$n.svg.png"
