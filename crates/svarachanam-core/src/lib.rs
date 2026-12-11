//! Portable language-pack validation and stimulus eligibility.
mod eligibility;
mod listening;
mod model;
mod validation;

pub use eligibility::{Exclusion, ModeReport, PackReport, RecordingEligibility};
pub use listening::{Contrast, ListeningSession, Sound};
pub use model::*;
pub use validation::{Issue, Stage};

use serde::{Serialize, de::DeserializeOwned};

#[derive(Debug, Serialize)]
pub struct InvalidInput {
    pub errors: Vec<Issue>,
}

/// Decode the JSON shape separately from semantic checks.
fn decode<T: DeserializeOwned>(input: &str) -> Result<T, InvalidInput> {
    serde_json::from_str(input).map_err(|error| {
        let stage = match error.classify() {
            serde_json::error::Category::Data => Stage::Structure,
            _ => Stage::Json,
        };
        InvalidInput {
            errors: vec![Issue {
                stage,
                code: "decode_error",
                path: String::new(),
                message: error.to_string(),
                line: Some(error.line()),
                column: Some(error.column()),
            }],
        }
    })
}

/// Parse, validate, and summarize a pack using the same policy on all targets.
pub fn inspect_pack(input: &str) -> Result<(LanguagePack, PackReport), InvalidInput> {
    let pack: LanguagePack = decode(input)?;
    validation::pack(&pack)?;
    let report = eligibility::summarize(&pack);
    Ok((pack, report))
}

/// Parse and validate the index independently of external files.
pub fn inspect_index(input: &str) -> Result<PackIndex, InvalidInput> {
    let index = decode(input)?;
    validation::index(&index)?;
    Ok(index)
}
