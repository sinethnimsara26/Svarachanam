#!/usr/bin/env python3
"""Stage 5a: Generate volunteer validation sheets, V2 question sheets, PENDING_VALIDATION clean UTF-8 word lists, ITEM_MAP.csv, and guides."""

import csv
import json
import os
import random

BASE = "/working_dir/c_99bed2900468abb9"
OUT_DIR = f"{BASE}/artifacts/file_generation/ttl=63d/output/final-phonetic-audit"
VOL_DIR = f"{OUT_DIR}/volunteer"
VAL_DIR = f"{VOL_DIR}/VALIDATION"
PND_DIR = f"{VOL_DIR}/PENDING_VALIDATION"
APP_DIR = f"{VOL_DIR}/APPROVED"
for d in (VAL_DIR, PND_DIR, APP_DIR):
    os.makedirs(d, exist_ok=True)


def non_adjacent_shuffle(words, pair_of, seed=20261212):
    """Shuffle unique words so paired members are not adjacent where mathematically possible."""
    rng = random.Random(seed)
    items = list(words)
    for _ in range(500):
        rng.shuffle(items)
        ok = True
        for i in range(len(items) - 1):
            if pair_of.get(items[i]) and pair_of.get(items[i]) == pair_of.get(items[i + 1]):
                ok = False
                break
        if ok:
            return items, True
    return items, False


def main():
    reg = json.load(open(f"{OUT_DIR}/CANDIDATE_REGISTRY.json", encoding="utf-8"))
    nasal_v1 = [r for r in reg if r["track_kind"] == "primary_nasal" and r["tier"] == "V1"]
    nasal_v2 = [r for r in reg if r["track_kind"] == "primary_nasal" and r["tier"] == "V2"]

    track_configs = [
        ("Marathi", "MARATHI", "Marathi (Standard / Regional)", "[UNCHECKED DRAFT — मराठी] कृपया प्रत्येक जोडीतील दोन्ही शब्द तुमच्या बोलीभाषेत नैसर्गिक स्वतंत्र शब्द आहेत का ते तपासा."),
        ("Malayalam", "MALAYALAM", "Malayalam (Kerala Varieties)", "[UNCHECKED DRAFT — മലയാളം] ഓരോ ജോഡിയിലെയും രണ്ട് വാക്കുകളും നിങ്ങളുടെ പ്രാദേശിക ഭാഷയിൽ സ്വാഭാവികമായ സ്വതന്ത്ര വാക്കുകളാണോ എന്ന് പരിശോധിക്കുക."),
        ("Kannada", "KANNADA", "Kannada (Standard / Karavali / Regional)", "[UNCHECKED DRAFT — ಕನ್ನಡ] ಪ್ರತಿ ಜೋಡಿಯಲ್ಲಿರುವ ಎರಡೂ ಪದಗಳು ನಿಮ್ಮ ಪ್ರಾದೇಶಿಕ ಕನ್ನಡದಲ್ಲಿ ಸಹಜವಾದ ಸ್ವತಂತ್ರ ಪದಗಳೇ ಎಂದು ದಯವಿಟ್ಟು ಪರಿಶೀಲಿಸಿ."),
        ("Indian Tamil", "INDIAN_TAMIL", "Indian Tamil (Specify District)", "[UNCHECKED DRAFT — தமிழ்] ஒவ்வொரு ஜோடியிலும் உள்ள இரண்டு சொற்களும் உங்கள் பேச்சு வழக்கில் இயல்பான தனிச்சொற்களா என்பதைச் சரிபார்க்கவும்."),
        ("Sri Lankan Tamil", "SRI_LANKAN_TAMIL_JAFFNA", "Sri Lankan Tamil — Jaffna Variety", "[UNCHECKED DRAFT — யாழ்ப்பாணத் தமிழ்] ஒவ்வொரு ஜோடியிலும் உள்ள இரண்டு சொற்களும் யாழ்ப்பாணப் பேச்சு வழக்கில் இயல்பான தனிச்சொற்களா என்பதைச் சரிபார்க்கவும்."),
        ("Sri Lankan Tamil", "SRI_LANKAN_TAMIL_BATTICALOA", "Sri Lankan Tamil — Batticaloa Variety", "[UNCHECKED DRAFT — மட்டக்களப்புத் தமிழ்] ஒவ்வொரு ஜோடியிலும் உள்ள இரண்டு சொற்களும் மட்டக்களப்புப் பேச்சு வழக்கில் இயல்பான தனிச்சொற்களா என்பதைச் சரிபார்க்கவும்."),
    ]

    item_map_rows = []
    processed_tracks_for_lists = set()

    for track, slug, label, local_draft in track_configs:
        cands = [r for r in nasal_v1 if r["language"] == track]
        # Prioritize everyday / shared-A first, then natural_careful_reading
        cands.sort(key=lambda r: (0 if r["practice_status"] == "everyday" else 1, r["candidate_id"]))
        pilot = cands[:10]

        lines = [
            f"# V1 Native-Speaker Validation Sheet — {label}",
            "",
            "**Purpose:** First-pass lexical and pronunciation check BEFORE any recording. IPA and expected phonetic labels are intentionally hidden so your natural intuition is not primed.",
            "",
            f"> {local_draft}",
            "",
            "### Speaker Background (No private contact or address details)",
            "- Broad region / district where you grew up: `____________________`",
            "- Primary home variety / dialect: `____________________`",
            "- Anonymized reviewer code (assigned by coordinator): `____________________`",
            "",
            "### Instructions",
            "For each pair below, answer honestly from your own natural speech (skip unfamiliar words rather than guessing):",
            "1. **Meaning first:** What do Word 1 and Word 2 mean to you? Do they match the glosses shown?",
            "2. **Standalone naturalness:** Would you say each word naturally on its own, or only inside a phrase/literary text?",
            "3. **Sound difference:** When you say them normally (and in careful reading), do they sound identical, differ ONLY in the nasal sound, or differ in vowel/length/other consonants too?",
            "4. **Suggested replacement:** If a word feels rare or awkward, suggest a more everyday local word.",
            "",
            f"## Prioritized Pilot Pairs ({len(pilot)} of {len(cands)} V1 candidates)",
            "",
            "| # | Candidate ID | Word 1 | Intended Gloss 1 | Word 2 | Intended Gloss 2 | Both Familiar? (Y/N) | Standalone Natural? (Y/N) | Differ ONLY in Nasal? (Y/N/Unsure) | Everyday vs Careful / Notes |",
            "|---|---|---|---|---|---|---|---|---|---|",
        ]
        for idx, r in enumerate(pilot, 1):
            lines.append(f"| {idx} | {r['candidate_id']} | {r['word1']} | {r['sense1']} | {r['word2']} | {r['sense2']} | | | | |")

        if len(cands) > len(pilot):
            lines += [
                "",
                f"## Extended V1 Backlog ({len(cands) - len(pilot)} additional candidates)",
                "",
                "| # | Candidate ID | Word 1 | Intended Gloss 1 | Word 2 | Intended Gloss 2 | Familiar? | Natural? | Only Nasal Differs? | Notes |",
                "|---|---|---|---|---|---|---|---|---|---|",
            ]
            for idx, r in enumerate(cands[len(pilot):], len(pilot) + 1):
                lines.append(f"| {idx} | {r['candidate_id']} | {r['word1']} | {r['sense1']} | {r['word2']} | {r['sense2']} | | | | |")

        open(f"{VAL_DIR}/{slug}_V1_VALIDATION.md", "w", encoding="utf-8").write("\n".join(lines) + "\n")

        # Generate clean UTF-8 recording-only proposed word lists in PENDING_VALIDATION (once per track)
        if track not in processed_tracks_for_lists:
            processed_tracks_for_lists.add(track)
            list_slug = slug.replace("_JAFFNA", "")
            ordered_words = []
            seen_w = set()
            pair_of = {}
            word_meta = {}
            for r in pilot:
                if r["word1"] == r["word2"]:
                    continue  # Never include bare homographs
                for w, s in ((r["word1"], r["sense1"]), (r["word2"], r["sense2"])):
                    if w not in seen_w:
                        seen_w.add(w)
                        ordered_words.append(w)
                        pair_of[w] = r["candidate_id"]
                        word_meta[w] = (r["candidate_id"], s)

            rand_words, non_adj_ok = non_adjacent_shuffle(ordered_words, pair_of, seed=20261212)

            open(f"{PND_DIR}/{list_slug}_PILOT_ORDERED.txt", "w", encoding="utf-8").write("\n".join(ordered_words) + "\n")
            open(f"{PND_DIR}/{list_slug}_PILOT_RANDOM.txt", "w", encoding="utf-8").write("\n".join(rand_words) + "\n")

            for pos_ord, w in enumerate(ordered_words, 1):
                cid, sense = word_meta[w]
                pos_rnd = rand_words.index(w) + 1
                item_map_rows.append({
                    "track": track,
                    "list_prefix": list_slug,
                    "candidate_id": cid,
                    "word": w,
                    "intended_sense": sense,
                    "ordered_line": pos_ord,
                    "random_line": pos_rnd,
                    "random_seed": 20261212,
                    "non_adjacent_verified": str(non_adj_ok).lower(),
                    "approval_status": "PENDING_NATIVE_VALIDATION",
                })

    # Write V2 Exploratory Question Sheet
    v2_lines = [
        "# V2 Exploratory & Disputed Forms Question Sheet",
        "",
        "**Do NOT use this sheet as a recording list.** These candidates have unresolved lexical, register, affricate, final-nasal, or homograph questions that require targeted native-speaker answers before deciding whether to promote, redesign, or exclude them.",
        "",
        "| Candidate ID | Language | Word 1 | Word 2 | Targeted Question for Native Speaker |",
        "|---|---|---|---|---|",
    ]
    for r in nasal_v2:
        v2_lines.append(f"| {r['candidate_id']} | {r['language']} | {r['word1']} | {r['word2']} | {r['native_questions'] or r['minimality_reason'][:150]} |")
    open(f"{VAL_DIR}/V2_EXPLORATORY_QUESTIONS.md", "w", encoding="utf-8").write("\n".join(v2_lines) + "\n")

    # Write APPROVED/README.md (explicitly empty with reason)
    open(f"{APP_DIR}/README.md", "w", encoding="utf-8").write(
        "# APPROVED Volunteer Recording Lists (Currently Empty)\n\n"
        "**Status:** 0 recording-ready lists (`recording_ready = false` across all 264 canonical entries).\n\n"
        "**Reason:** No candidate has yet completed project-specific native-speaker validation under this mandate. "
        "All proposed pilot lists are staged in `../PENDING_VALIDATION/`. Move a track's list into `APPROVED/` only after "
        "a native speaker of that exact variety signs off on the corresponding worksheet in `../VALIDATION/`.\n"
    )

    # Write ITEM_MAP.csv
    with open(f"{VOL_DIR}/ITEM_MAP.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(item_map_rows[0].keys()))
        w.writeheader()
        w.writerows(item_map_rows)

    # Write RECORDING_GUIDE.md
    open(f"{VOL_DIR}/RECORDING_GUIDE.md", "w", encoding="utf-8").write("""# Svarachanam Volunteer Recording Protocol (Proposed)

**Important:** Only begin recording after a track's word list has been validated via `VALIDATION/` and moved to `APPROVED/`. Do not coach tongue placement before baseline recording.

## 1. Environment & Setup
- Record in a quiet indoor room with minimal echo (soft furnishings help); avoid fans, AC hum, or traffic noise.
- Keep consistent microphone distance (~15–20 cm, slightly off-axis to prevent plosive pops).
- Format: uncompressed WAV (48 kHz or 44.1 kHz, 16-bit or 24-bit, mono). Do not apply aggressive noise gates, compression, or auto-trimming.

## 2. Session Design & Confound Control
- **Same session for both members:** Record both words of every pair in the same sitting, with the same microphone position and gain.
- **Randomization:** Use the `*_PILOT_RANDOM.txt` order (non-adjacent pair members) so speakers do not artificially hyper-articulate contrasts by reading pairs back-to-back.
- **Natural speech:** Read each word naturally as a standalone word. Skip any word that feels unfamiliar or unnatural in your variety rather than guessing.
- **Repetitions (proposed starting point):** Record 3 natural repetitions per word across 3 short passes, with a 2–3 minute break between passes.
- **Optional carrier phrases:** Only record carrier-phrase tokens as a separately labeled condition; never mix carrier-segmented clips into standalone-word sets.

## 3. Independent Blind Listener Check
- After recording, shuffle the clips (hiding filenames and spellings) and have a **second independent native speaker** of the same variety identify each spoken word and flag unclear tokens.
- Log all disagreements and exclude ambiguous tokens from scored training sets.
""")

    # Write CONSENT_AND_ATTRIBUTION.md
    open(f"{VOL_DIR}/CONSENT_AND_ATTRIBUTION.md", "w", encoding="utf-8").write("""# Volunteer Consent, Licensing & Attribution Checklist

*Note: This is a practical project checklist, not formal legal counsel. Obtain explicit written consent before recording or publishing any volunteer audio.*

## 1. Non-Sensitive Speaker Metadata to Collect
- Anonymized speaker ID (e.g., `SPK-TA-JAF-01`)
- Broad region / district of upbringing (never collect home street address, phone numbers, or sensitive personal identifiers)
- Primary spoken variety and self-reported fluency
- Recording date, microphone type (general), and environment notes

## 2. Recommended Open License Options (Explain Public Exposure Clearly)
- **CC0 1.0 Universal (Public Domain Dedication):** Easiest for open research and app reuse; no attribution required (though project can still credit volunteers by chosen pseudonym/name).
- **CC BY 4.0 (Attribution):** Allows app reuse and redistribution with credit to the speaker's chosen attribution name.
- **CC BY-SA 4.0 (Attribution-ShareAlike):** Compatible with Lingua Libre / Wikimedia Commons; derivative audio adaptations must carry the same license.

## 3. Explicit Consent Items Before Recording
- [ ] Speaker understands recordings are of isolated spoken words for an educational phonetic perception trainer (Svarachanam).
- [ ] Speaker chooses how (or whether) to be credited publicly (real name, pseudonym, or anonymous).
- [ ] Speaker selects one explicit license option above and confirms they have the right to grant it.
- [ ] Speaker knows they may skip any word or withdraw before publication.
""")

    print(f"Generated all volunteer validation sheets, V2 questions, PENDING_VALIDATION lists ({len(item_map_rows)} mapped items), guides, and empty APPROVED folder.")


if __name__ == "__main__":
    main()
