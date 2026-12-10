use std::collections::{BTreeMap, BTreeSet};

use serde::Serialize;

use crate::{LabelStatus, LanguagePack, Recording};

#[derive(Debug, Clone, Copy, Ord, PartialOrd, Eq, PartialEq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Exclusion {
    MissingLabelVerification,
    AuditoryReviewPending,
    AmbiguousLabel,
    MissingPhoneticFocus,
    MissingExplicitMatchedPair,
    ScoredPairPolicyUnavailable,
    InsufficientContributors,
    InsufficientDocumentedSpeakers,
    MissingSpeakerSplit,
}

#[derive(Debug, Default, Serialize)]
pub struct ModeReport {
    pub eligible: usize,
    pub excluded: usize,
    pub exclusion_reasons: BTreeMap<Exclusion, usize>,
}

impl ModeReport {
    fn include(&mut self, reasons: &[Exclusion]) {
        if reasons.is_empty() {
            self.eligible += 1;
        } else {
            self.excluded += 1;
            for reason in reasons {
                *self.exclusion_reasons.entry(*reason).or_default() += 1;
            }
        }
    }
}

#[derive(Debug, Serialize)]
pub struct PackReport {
    pub pack_id: String,
    pub recording_count: usize,
    pub contributors: BTreeSet<String>,
    pub speaker_ids: BTreeSet<String>,
    pub exploratory_listening: ModeReport,
    pub scored_identification: ModeReport,
    pub matched_pair_discrimination: ModeReport,
    pub speaker_independent_evaluation: ModeReport,
    pub recordings: Vec<RecordingEligibility>,
}

/// A recording in a validated pack is available for exploratory listening.
/// An empty exclusion list makes it eligible for the respective scored mode.
#[derive(Debug, Serialize)]
pub struct RecordingEligibility {
    pub recording_id: String,
    pub scored_identification_exclusions: Vec<Exclusion>,
    pub matched_pair_discrimination_exclusions: Vec<Exclusion>,
    pub speaker_independent_evaluation_exclusions: Vec<Exclusion>,
}

fn identification_reason(item: &Recording) -> Option<Exclusion> {
    match item.phonetic_label_status {
        None => Some(Exclusion::MissingLabelVerification),
        Some(LabelStatus::ExpectedFromTranscription) => Some(Exclusion::AuditoryReviewPending),
        Some(LabelStatus::Ambiguous) => Some(Exclusion::AmbiguousLabel),
        Some(LabelStatus::AuditorilyVerified) => {
            let has_focus = item.phonetic_focus.as_ref().is_some_and(|focus| {
                !focus.is_empty() && focus.iter().all(|value| !value.trim().is_empty())
            });
            (!has_focus).then_some(Exclusion::MissingPhoneticFocus)
        }
    }
}

pub(crate) fn summarize(pack: &LanguagePack) -> PackReport {
    let recordings = || pack.categories.iter().flat_map(|category| &category.items);
    let contributors = recordings()
        .map(|item| item.attribution.contributor.trim().to_owned())
        .collect::<BTreeSet<_>>();
    let speaker_ids = recordings()
        .filter_map(|item| item.attribution.speaker_id.as_deref())
        .map(|id| id.trim().to_owned())
        .collect::<BTreeSet<_>>();
    let mut report = PackReport {
        pack_id: pack.id.clone(),
        recording_count: 0,
        exploratory_listening: ModeReport::default(),
        scored_identification: ModeReport::default(),
        matched_pair_discrimination: ModeReport::default(),
        speaker_independent_evaluation: ModeReport::default(),
        recordings: Vec::new(),
        contributors,
        speaker_ids,
    };

    // The current manifest has no explicit pair links or train/evaluation split.
    // A category, similar spelling, or contributor name cannot supply that evidence.
    let mut evaluation_requirements = vec![Exclusion::MissingSpeakerSplit];
    let paired: BTreeSet<_> = pack
        .contrasts
        .iter()
        .flat_map(|contrast| &contrast.pairs)
        .flatten()
        .collect();
    if report.contributors.len() < 2 {
        evaluation_requirements.push(Exclusion::InsufficientContributors);
    }
    if report.speaker_ids.len() < 2 {
        evaluation_requirements.push(Exclusion::InsufficientDocumentedSpeakers);
    }
    for item in recordings() {
        report.recording_count += 1;
        report.exploratory_listening.include(&[]);
        let identification = identification_reason(item);
        report
            .scored_identification
            .include(identification.as_slice());
        let mut pair_reasons = vec![if paired.contains(&item.id) {
            Exclusion::ScoredPairPolicyUnavailable
        } else {
            Exclusion::MissingExplicitMatchedPair
        }];
        pair_reasons.extend(identification);
        report.matched_pair_discrimination.include(&pair_reasons);
        let mut evaluation_reasons = evaluation_requirements.clone();
        evaluation_reasons.extend(identification);
        report
            .speaker_independent_evaluation
            .include(&evaluation_reasons);
        report.recordings.push(RecordingEligibility {
            recording_id: item.id.clone(),
            scored_identification_exclusions: identification.into_iter().collect(),
            matched_pair_discrimination_exclusions: pair_reasons,
            speaker_independent_evaluation_exclusions: evaluation_reasons,
        });
    }
    report
}
