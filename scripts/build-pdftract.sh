#!/usr/bin/env bash
set -euo pipefail
: "${PDFTRACT_REV:?Set pinned upstream revision}"
root="$(pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
git clone --filter=blob:none https://github.com/jedarden/pdftract.git "$tmp/pdftract"
cd "$tmp/pdftract"
git checkout --detach "$PDFTRACT_REV"
cargo build -p pdftract-wasm --locked --release --target wasm32-unknown-unknown
out="$root/vendor/pdftract"
mkdir -p "$out"
wasm-bindgen --target web --out-dir "$out" --out-name pdftract_wasm target/wasm32-unknown-unknown/release/pdftract_wasm.wasm
cp LICENSE-MIT LICENSE-APACHE "$out/"
cp tests/fixtures/test-minimal.pdf "$tmp/fixture.pdf"
# Node loads the exact browser glue with an explicit WASM byte buffer.
cp "$out/pdftract_wasm.js" "$out/pdftract_wasm.mjs"
node --input-type=module - "$out" "$tmp/fixture.pdf" "$PDFTRACT_REV" <<'JS'
import fs from 'node:fs';
import crypto from 'node:crypto';
import {pathToFileURL} from 'node:url';
const [out,fixture,upstream]=process.argv.slice(2);
const glue=fs.readFileSync(out+'/pdftract_wasm.js');
const bytes=fs.readFileSync(out+'/pdftract_wasm_bg.wasm');
const m=await import(pathToFileURL(out+'/pdftract_wasm.mjs'));
await m.default({module_or_path:bytes});
const doc=JSON.parse(m.extract_vector_text(fs.readFileSync(fixture)));
if(doc.metadata.page_count!==1||!doc.pages[0].spans.some(s=>s.text.includes('Dummy PDF file')))throw Error('Upstream smoke failed');
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
fs.writeFileSync(out+'/manifest.json',JSON.stringify({upstream,version:m.pdftract_version(),smoke:'passed',wasmSha256:sha(bytes),jsSha256:sha(glue),bytes:bytes.length}));
JS
rm "$out/pdftract_wasm.mjs"
