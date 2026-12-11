//! Curated comparison pairs and unscored listening.
use std::collections::{BTreeMap, BTreeSet};

use serde::{Deserialize, Serialize};

use crate::{InvalidInput, LanguagePack, Recording, inspect_pack, validation::Checks};

#[derive(Debug, Deserialize, Serialize)]
pub struct Contrast {
    pub id: String,
    pub label: String,
    pub sounds: [Sound; 2],
    pub pairs: Vec<[String; 2]>,
}

#[derive(Debug, Deserialize, Serialize)]
pub struct Sound {
    pub label: String,
    pub ipa: String,
    pub guide: String,
    pub sinhala: String,
}

pub(crate) fn validate(pack: &LanguagePack, checks: &mut Checks) {
    let recordings: BTreeMap<_, _> = pack
        .categories
        .iter()
        .flat_map(|cat| &cat.items)
        .map(|item| (item.id.as_str(), item))
        .collect();
    let mut ids = BTreeSet::new();
    for (i, contrast) in pack.contrasts.iter().enumerate() {
        let path = format!("/contrasts/{i}");
        checks.text(&contrast.id, format!("{path}/id"));
        checks.text(&contrast.label, format!("{path}/label"));
        checks.require(
            ids.insert(&contrast.id),
            "duplicate_id",
            format!("{path}/id"),
            "Contrast IDs must be unique.",
        );
        checks.require(
            !contrast.pairs.is_empty(),
            "empty_contrast",
            format!("{path}/pairs"),
            "At least one complete pair is required.",
        );
        checks.require(
            contrast.sounds[0].ipa.trim() != contrast.sounds[1].ipa.trim()
                && contrast.sounds[0].label.trim() != contrast.sounds[1].label.trim(),
            "duplicate_sound",
            format!("{path}/sounds"),
            "Contrast sides must have distinct labels and IPA.",
        );
        for (side, sound) in contrast.sounds.iter().enumerate() {
            for (field, value) in [
                ("label", &sound.label),
                ("ipa", &sound.ipa),
                ("guide", &sound.guide),
                ("sinhala", &sound.sinhala),
            ] {
                checks.text(value, format!("{path}/sounds/{side}/{field}"));
            }
        }
        let mut recorded_sides = BTreeSet::new();
        for (pair_index, pair) in contrast.pairs.iter().enumerate() {
            for (side, id) in pair.iter().enumerate() {
                let reference = format!("{path}/pairs/{pair_index}/{side}");
                checks.require(
                    recorded_sides.insert(id),
                    "duplicate_recording",
                    reference.clone(),
                    "A recording may only occur once per contrast.",
                );
                let valid = recordings.get(id.as_str()).is_some_and(|item| {
                    item.phonetic_focus
                        .as_ref()
                        .is_some_and(|focus| focus.contains(&contrast.sounds[side].ipa))
                });
                checks.require(
                    valid,
                    "invalid_pair_member",
                    reference,
                    "This recording must exist and have the assigned expected phonetic focus.",
                );
            }
        }
    }
}

struct Stimulus {
    path: String,
    orthography: String,
    expected: usize,
}

#[derive(Debug, Serialize)]
pub struct Reveal<'a> {
    pub selected: usize,
    pub expected: usize,
    pub matches_expected: bool,
    pub orthography: &'a str,
}

enum Question {
    Waiting,
    Unheard(usize),
    Heard(usize),
    Answered(usize),
}

pub struct ListeningSession {
    stimuli: Vec<Stimulus>,
    question: Question,
}

impl ListeningSession {
    pub fn new(input: &str, contrast_id: &str) -> Result<Self, String> {
        let (pack, report) =
            inspect_pack(input).map_err(|_: InvalidInput| "The language pack is invalid.")?;
        let contrast = pack
            .contrasts
            .iter()
            .find(|item| item.id == contrast_id)
            .ok_or("This contrast is unavailable for exploratory listening.")?;
        if report.exploratory_listening.eligible != report.recording_count {
            return Err("This pack is unavailable for exploratory listening.".into());
        }
        let recordings: BTreeMap<&str, &Recording> = pack
            .categories
            .iter()
            .flat_map(|cat| &cat.items)
            .map(|item| (item.id.as_str(), item))
            .collect();
        let mut stimuli = Vec::new();
        for pair in &contrast.pairs {
            for (expected, id) in pair.iter().enumerate() {
                let item = recordings
                    .get(id.as_str())
                    .ok_or("A contrast recording is missing.")?;
                stimuli.push(Stimulus {
                    path: item.audio.normalized_path.clone(),
                    orthography: item.orthography.clone(),
                    expected,
                });
            }
        }
        Ok(Self {
            stimuli,
            question: Question::Waiting,
        })
    }

    pub fn advance(&mut self, entropy: u32) -> Result<(), &'static str> {
        let previous = match self.question {
            Question::Waiting => None,
            Question::Answered(index) => Some(index),
            _ => return Err("Choose an answer before continuing."),
        };
        let count = self.stimuli.len();
        let mut index = if previous.is_some() && count > 1 {
            entropy as usize % (count - 1)
        } else {
            entropy as usize % count
        };
        if previous.is_some_and(|previous| count > 1 && index >= previous) {
            index += 1;
        }
        self.question = Question::Unheard(index);
        Ok(())
    }

    pub fn audio_path(&self) -> Result<&str, &'static str> {
        let index = match self.question {
            Question::Waiting => return Err("Start the listening question first."),
            Question::Unheard(index) | Question::Heard(index) | Question::Answered(index) => index,
        };
        Ok(&self.stimuli[index].path)
    }

    pub fn mark_heard(&mut self) {
        if let Question::Unheard(index) = self.question {
            self.question = Question::Heard(index);
        }
    }

    pub fn answer(&mut self, selected: usize) -> Result<Reveal<'_>, &'static str> {
        let Question::Heard(index) = self.question else {
            return Err(
                "Listen to the full recording before answering. Each question accepts one answer.",
            );
        };
        if selected >= 2 {
            return Err("Choose one of the displayed sounds.");
        }
        self.question = Question::Answered(index);
        let item = &self.stimuli[index];
        Ok(Reveal {
            selected,
            expected: item.expected,
            matches_expected: selected == item.expected,
            orthography: &item.orthography,
        })
    }
}
