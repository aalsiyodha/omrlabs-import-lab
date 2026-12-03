#!/usr/bin/env bash
set -euo pipefail
# Run from OMRLabs checkout. Explicit upstream revision required.
: "${PDFTRACT_REV:?Set PDFTRACT_REV to a reviewed upstream commit SHA}"
root="$(pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
git clone https://github.com/jedarden/pdftract.git "$tmp/pdftract"
cd "$tmp/pdftract"
git checkout --detach "$PDFTRACT_REV"
rustup target add wasm32-unknown-unknown
cargo check -p pdftract-wasm --locked --target wasm32-unknown-unknown
cargo build -p pdftract-wasm --locked --release --target wasm32-unknown-unknown
mkdir -p "$root/vendor/pdftract"
wasm-bindgen --target web --out-dir "$root/vendor/pdftract" --out-name pdftract_wasm target/wasm32-unknown-unknown/release/pdftract_wasm.wasm
printf '%s\n' "$PDFTRACT_REV" > "$root/vendor/pdftract/upstream-revision.txt"
# Inspect generated exports and output schema before enabling adapter.
