//! Browser-facing transport for portable domain validation.
use serde_json::json;
use svarachanam_core::inspect_pack;
#[cfg(target_arch = "wasm32")]
use wasm_bindgen::prelude::wasm_bindgen;

/// Returns an eligibility report or structured validation errors as JSON.
#[cfg_attr(target_arch = "wasm32", wasm_bindgen)]
pub fn inspect_language_pack(input: &str) -> String {
    match inspect_pack(input) {
        Ok((_, report)) => json!({ "pack": report }),
        Err(error) => json!({ "errors": error.errors }),
    }
    .to_string()
}
