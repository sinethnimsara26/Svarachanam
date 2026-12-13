# Svarachanam Volunteer Recording Protocol (Proposed)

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
