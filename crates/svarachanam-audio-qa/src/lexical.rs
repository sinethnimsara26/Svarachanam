//! Evidence admission, not a pronunciation classifier. Fail closed before retrieval.
use serde::{Deserialize, Serialize};
use std::collections::BTreeSet;
use unicode_normalization::UnicodeNormalization;

#[derive(Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Plan {
    pub schema: String,
    pub pairs: Vec<WordPair>,
}
#[derive(Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct WordPair {
    pub id: String,
    pub language: String,
    pub kind: String,
    pub speaker: String,
    pub session: String,
    pub dialect: String,
    pub phonology_ref: String,
    pub pair_context: String,
    pub tokens: [Word; 2],
}
#[derive(Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Word {
    pub native: String,
    pub lexical_status: String,
    pub meaning: String,
    pub lexical_ref: String,
    pub place: String,
    pub target_context: String,
    pub confidence: String,
    pub source_id: u64,
    pub license: String,
    pub author: String,
    pub source_sha1: String,
    pub source_sha256: Option<String>,
}
pub fn hex(s: &str, n: usize) -> bool {
    s.len() == n
        && s.bytes()
            .all(|b| b.is_ascii_digit() || (b'a'..=b'f').contains(&b))
}
pub fn id(s: &str) -> bool {
    (2..=52).contains(&s.len())
        && s.as_bytes()[0].is_ascii_lowercase()
        && s.bytes()
            .all(|b| b.is_ascii_lowercase() || b.is_ascii_digit() || b == b'-')
}
fn text(s: &str) -> bool {
    !s.trim().is_empty() && s.len() <= 1024 && !s.chars().any(char::is_control)
}
fn reference(s: &str) -> bool {
    text(s)
        && s.strip_prefix("https://").is_some_and(|r| {
            let host = r.split('/').next().unwrap_or_default();
            host.contains('.')
                && host
                    .bytes()
                    .all(|b| b.is_ascii_alphanumeric() || matches!(b, b'-' | b'.'))
                && !r.chars().any(char::is_whitespace)
        })
}
pub fn check(pair: &WordPair) -> Result<(), &'static str> {
    if !id(&pair.id)
        || !matches!(pair.language.as_str(), "kn" | "mr" | "ml" | "gu" | "pa")
        || !matches!(
            pair.kind.as_str(),
            "minimal-candidate" | "near-minimal" | "retained-word" | "familiarization"
        )
    {
        return Err("PAIR_CLASS_OR_ID");
    }
    if !reference(&pair.phonology_ref)
        || !text(&pair.pair_context)
        || !text(&pair.speaker)
        || !text(&pair.session)
        || !text(&pair.dialect)
    {
        return Err("PAIR_EVIDENCE_MISSING");
    }
    if pair.tokens[0].native.nfc().eq(pair.tokens[1].native.nfc()) {
        return Err("DUPLICATE_WORD");
    }
    for (t, place) in pair.tokens.iter().zip(["dental", "retroflex"]) {
        if t.lexical_status != "documented-real-word"
            || !text(&t.native)
            || t.native.chars().any(char::is_whitespace)
            || !text(&t.meaning)
            || !reference(&t.lexical_ref)
        {
            return Err("LEXICAL_EVIDENCE_MISSING");
        }
        if t.place != place
            || !text(&t.target_context)
            || !matches!(t.confidence.as_str(), "expected-context" | "reviewed-token")
        {
            return Err("PLACE_EVIDENCE_MISSING");
        }
        if t.source_id == 0
            || !hex(&t.source_sha1, 40)
            || t.source_sha256.as_ref().is_some_and(|h| !hex(h, 64))
            || !text(&t.author)
            || !matches!(
                t.license.as_str(),
                "CC0-1.0" | "CC-BY-SA-4.0" | "CC-BY-SA-3.0" | "CC-BY-4.0"
            )
        {
            return Err("SOURCE_EVIDENCE_MISSING");
        }
    }
    Ok(())
}
pub type Admission<'a> = (&'a WordPair, Result<(), &'static str>);
pub fn evaluate(plan: &Plan) -> Result<Vec<Admission<'_>>, &'static str> {
    if plan.schema != "svarachanam.lexical-admission/v1" || plan.pairs.len() > 24 {
        return Err("LEXICAL_PLAN_BOUNDS");
    }
    let mut ids = BTreeSet::new();
    let mut sources = BTreeSet::new();
    let mut hashes = BTreeSet::new();
    for p in &plan.pairs {
        if !ids.insert(&p.id)
            || p.tokens.iter().any(|t| {
                t.source_id != 0 && (!sources.insert(t.source_id) || !hashes.insert(&t.source_sha1))
            })
        {
            return Err("DUPLICATE_SOURCE_OR_PAIR");
        }
    }
    Ok(plan.pairs.iter().map(|p| (p, check(p))).collect())
}

#[cfg(test)]
mod tests {
    use super::*;
    fn sample() -> WordPair {
        let w = |n: &str, p: &str, s: u64| Word {
            native: n.into(),
            lexical_status: "documented-real-word".into(),
            meaning: "fixture meaning".into(),
            lexical_ref: "https://example.org/dictionary".into(),
            place: p.into(),
            target_context: "word-final nasal".into(),
            confidence: "expected-context".into(),
            source_id: s,
            license: "CC0-1.0".into(),
            author: "fixture".into(),
            source_sha1: format!("{s:040x}"),
            source_sha256: None,
        };
        WordPair {
            id: "fixture".into(),
            language: "mr".into(),
            kind: "minimal-candidate".into(),
            speaker: "fixture".into(),
            session: "unknown".into(),
            dialect: "unknown".into(),
            phonology_ref: "https://example.org/phonology".into(),
            pair_context: "shared context".into(),
            tokens: [w("मन", "dental", 1), w("मण", "retroflex", 2)],
        }
    }
    #[test]
    fn goal_027_archive_is_not_an_acquisition_gate() {
        let archived: serde_json::Value =
            serde_json::from_str(include_str!("../../../docs/nasal-027-sources.json")).unwrap();
        let rows = archived.as_array().unwrap();
        assert_eq!(
            rows.iter()
                .filter(|r| r["group"] == "elicited-syllable")
                .count(),
            19
        );
        // The source archive includes one held Kannada pair; 18 elicited pairs were served.
        for row in rows {
            let mut p = sample();
            for (t, source) in p.tokens.iter_mut().zip(row["tokens"].as_array().unwrap()) {
                t.native = source["native"].as_str().unwrap().into();
                t.lexical_status = if row["group"] == "elicited-syllable" {
                    "elicited-syllable"
                } else {
                    "unknown"
                }
                .into();
            }
            assert_eq!(check(&p), Err("LEXICAL_EVIDENCE_MISSING"));
        }
        let documented: Plan =
            serde_json::from_str(include_str!("../../../docs/word-028-admission.json")).unwrap();
        assert!(
            evaluate(&documented)
                .unwrap()
                .into_iter()
                .all(|(_, ok)| ok.is_ok())
        );
    }
    #[test]
    fn familiarization_is_explicit_and_still_requires_word_evidence() {
        let mut p = sample();
        p.kind = "familiarization".into();
        p.tokens[1].native = "बाण".into();
        p.pair_context = "Nonminimal examples; unscored only".into();
        assert_eq!(check(&p), Ok(()));
        p.tokens[0].lexical_status = "elicited-syllable".into();
        assert_eq!(check(&p), Err("LEXICAL_EVIDENCE_MISSING"));
    }
    #[test]
    fn admits_attested_monosyllables_but_not_length_or_spelling_alone() {
        let mut p = sample();
        assert_eq!(check(&p), Ok(()));
        p.tokens[0].native = "अतिदीर्घकल्पितशब्द".into();
        for status in ["nonword", "elicited-syllable", "unknown", "letter-name"] {
            p.tokens[0].lexical_status = status.into();
            assert_eq!(check(&p), Err("LEXICAL_EVIDENCE_MISSING"));
        }
        p = sample();
        p.tokens[0].place = "alveolar".into();
        assert_eq!(check(&p), Err("PLACE_EVIDENCE_MISSING"));
        p = sample();
        p.tokens[1].source_id = 1;
        assert!(matches!(
            evaluate(&Plan {
                schema: "svarachanam.lexical-admission/v1".into(),
                pairs: vec![p]
            }),
            Err("DUPLICATE_SOURCE_OR_PAIR")
        ));
    }
}
