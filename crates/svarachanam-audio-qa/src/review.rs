//! Canonical notation and hash-bound review export validation; no policy tuning.
use serde_json::{Value, json};
use std::collections::{BTreeMap, BTreeSet};
use unicode_normalization::UnicodeNormalization;

pub fn notation(registry: &Value) -> Result<Value, &'static str> {
    if registry["schema"] != "svarachanam.learner-notation/v1" {
        return Err("NOTATION_SCHEMA");
    }
    let sounds = registry["sounds"].as_array().ok_or("NOTATION_SOUNDS")?;
    let expected = [
        ("nasal-dental", "न"),
        ("nasal-alveolar", "ऩ"),
        ("nasal-retroflex", "ण"),
    ];
    for (id, glyph) in expected {
        let mut rows = sounds.iter().filter(|s| s["id"] == id);
        let text = rows
            .next()
            .and_then(|s| s["deva"].as_str())
            .ok_or("NOTATION_GLYPH")?;
        if rows.next().is_some() || !text.nfc().eq(glyph.nfc()) {
            return Err("NOTATION_GLYPH");
        }
    }
    let words = registry["words"].as_array().ok_or("NOTATION_WORDS")?;
    let mut keys = BTreeSet::new();
    for row in words {
        let lang = row["lang"].as_str().ok_or("NOTATION_LANGUAGE")?;
        let native = row["native"]
            .as_str()
            .filter(|x| !x.is_empty())
            .ok_or("NOTATION_NATIVE")?;
        let deva = row["deva"]
            .as_str()
            .filter(|x| !x.is_empty())
            .ok_or("NOTATION_TRANSLITERATION")?;
        if !matches!(lang, "ta" | "kn" | "ml" | "mr")
            || !keys.insert((lang, native.nfc().collect::<String>()))
            || !deva
                .chars()
                .all(|ch| ('\u{0900}'..='\u{097f}').contains(&ch) || ch == ' ')
        {
            return Err("NOTATION_WORD_IDENTITY");
        }
    }
    Ok(
        json!({"schema":"svarachanam.learner-notation/v1","words":words.len(),"nasal_symbols_distinct":true}),
    )
}

pub fn feedback(export: &Value, batch: &Value) -> Result<Value, &'static str> {
    if export["schema"] != "svarachanam.listening-review/v1"
        || batch["schema"] != "svarachanam.nasal-batch/v1"
        || export["policy"] != batch["policy"]
    {
        return Err("REVIEW_SCHEMA");
    }
    let pairs = batch["pairs"].as_array().ok_or("REVIEW_BATCH")?;
    let rows = export["reviews"].as_array().ok_or("REVIEW_ROWS")?;
    let mut seen = BTreeSet::new();
    let mut summary = BTreeMap::new();
    let mut evidence = Vec::new();
    for row in rows {
        let id = row["id"].as_str().ok_or("REVIEW_ID")?;
        if !seen.insert(id) {
            return Err("REVIEW_DUPLICATE");
        }
        let pair = pairs
            .iter()
            .find(|p| p["id"] == id)
            .ok_or("REVIEW_UNKNOWN_PAIR")?;
        let tokens = pair["tokens"].as_array().ok_or("REVIEW_TOKENS")?;
        let hashes: Vec<_> = tokens
            .iter()
            .map(|t| t["assets"]["preferred"]["sha256"].clone())
            .collect();
        if row["hashes"] != json!(hashes) || row["version"] != "preferred" {
            return Err("REVIEW_STALE_IDENTITY");
        }
        let state = row["state"].as_str().ok_or("REVIEW_STATE")?;
        let key = match state {
            "accept" | "skip" => state,
            "flag" => row["reason"]
                .as_str()
                .filter(|s| {
                    matches!(
                        *s,
                        "noise" | "breath" | "pop" | "level" | "naturalness" | "other"
                    )
                })
                .ok_or("REVIEW_FLAG")?,
            _ => return Err("REVIEW_STATE"),
        };
        if state == "flag"
            && !matches!(row["token"].as_str(), Some("dental" | "retroflex" | "both"))
        {
            return Err("REVIEW_TOKEN");
        }
        *summary.entry(key).or_insert(0) += 1;
        evidence.push(json!({"id":id,"language":pair["lang"],"session":pair["session"],"contrast":pair["contrast"],"source_hashes":tokens.iter().map(|t| &t["sha256"]).collect::<Vec<_>>(),"candidate_hashes":hashes,"state":state,"affected":row["token"],"reason":row["reason"]}));
    }
    Ok(
        json!({"schema":"svarachanam.listening-summary/v1","policy":batch["policy"],"counts":summary,"unreviewed":pairs.len()-seen.len(),"assets":evidence,"scored_eligible":false}),
    )
}
