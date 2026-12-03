/* tslint:disable */
/* eslint-disable */

/**
 * Extract vector text from an in-memory PDF and return the structured result
 * as JSON.
 *
 * The wasm build supports vector-text extraction only. Scanned-page OCR,
 * full-page PDFium rendering, remote HTTP sources, the filesystem cache, and
 * the `pdftract serve` process mode are native-only features.
 */
export function extract_vector_text(pdf_bytes: Uint8Array): string;

/**
 * Returns the pdftract version this binding was built against.
 *
 * The workspace shares a single version across all pdftract crates, so this
 * is also the `pdftract-core` version linked into the wasm bundle.
 */
export function pdftract_version(): string;

export type InitInput = RequestInfo | URL | Response | BufferSource | WebAssembly.Module;

export interface InitOutput {
    readonly memory: WebAssembly.Memory;
    readonly extract_vector_text: (a: number, b: number) => [number, number, number, number];
    readonly pdftract_version: () => [number, number];
    readonly __wbindgen_externrefs: WebAssembly.Table;
    readonly __wbindgen_malloc: (a: number, b: number) => number;
    readonly __externref_table_dealloc: (a: number) => void;
    readonly __wbindgen_free: (a: number, b: number, c: number) => void;
    readonly __wbindgen_start: () => void;
}

export type SyncInitInput = BufferSource | WebAssembly.Module;

/**
 * Instantiates the given `module`, which can either be bytes or
 * a precompiled `WebAssembly.Module`.
 *
 * @param {{ module: SyncInitInput }} module - Passing `SyncInitInput` directly is deprecated.
 *
 * @returns {InitOutput}
 */
export function initSync(module: { module: SyncInitInput } | SyncInitInput): InitOutput;

/**
 * If `module_or_path` is {RequestInfo} or {URL}, makes a request and
 * for everything else, calls `WebAssembly.instantiate` directly.
 *
 * @param {{ module_or_path: InitInput | Promise<InitInput> }} module_or_path - Passing `InitInput` directly is deprecated.
 *
 * @returns {Promise<InitOutput>}
 */
export default function __wbg_init (module_or_path?: { module_or_path: InitInput | Promise<InitInput> } | InitInput | Promise<InitInput>): Promise<InitOutput>;
