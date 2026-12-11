//! Browser-facing transport for portable domain validation.
use serde_json::json;
use svarachanam_core::{ListeningSession, inspect_index, inspect_pack};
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

#[cfg_attr(target_arch = "wasm32", wasm_bindgen)]
pub fn read_pack_index(input: &str) -> String {
    match inspect_index(input) {
        Ok(index) => json!({"index": index}),
        Err(error) => json!({"errors": error.errors}),
    }
    .to_string()
}

#[cfg_attr(target_arch = "wasm32", wasm_bindgen)]
pub fn read_indexed_pack(input: &str, index: &str, position: usize) -> Result<String, String> {
    let index = inspect_index(index).map_err(|_| "The language index is invalid.".to_owned())?;
    let entry = index
        .packs
        .get(position)
        .ok_or("This language pack is unavailable.")?;
    let (manifest, pack) = match inspect_pack(input) {
        Ok(result) => result,
        Err(error) => return Ok(json!({"errors": error.errors}).to_string()),
    };
    if let Err(error) = entry.validate_reference(&manifest, position) {
        return Ok(json!({"errors": error.errors}).to_string());
    }
    Ok(json!({"manifest": manifest, "pack": pack}).to_string())
}

#[cfg_attr(target_arch = "wasm32", wasm_bindgen)]
pub struct Listening {
    session: ListeningSession,
}

#[cfg_attr(target_arch = "wasm32", wasm_bindgen)]
impl Listening {
    #[cfg_attr(target_arch = "wasm32", wasm_bindgen(constructor))]
    pub fn new(input: &str, contrast: &str) -> Result<Listening, String> {
        Ok(Self {
            session: ListeningSession::new(input, contrast)?,
        })
    }

    pub fn next(&mut self, entropy: u32) -> Result<(), String> {
        self.session.advance(entropy).map_err(str::to_owned)
    }

    pub fn audio_path(&self) -> Result<String, String> {
        self.session
            .audio_path()
            .map(str::to_owned)
            .map_err(str::to_owned)
    }

    pub fn mark_heard(&mut self) {
        self.session.mark_heard();
    }

    pub fn answer(&mut self, selection: usize) -> Result<String, String> {
        let reveal = self.session.answer(selection).map_err(str::to_owned)?;
        serde_json::to_string(&reveal).map_err(|error| error.to_string())
    }
}
