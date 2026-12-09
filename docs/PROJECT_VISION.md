# Project Vision — Svarachanam

Svarachanam is an extensible, offline-capable, multilingual phonetic auditory training platform designed to help learners perceive and distinguish subtle phonological contrasts across world languages.

## Core Principles

1. **Arbitrary Sound Contrasts:** The core engine is contrast-agnostic—whether training nasal/lateral retroflexes in Tamil and Malayalam, dental vs. retroflex stops, vowel length, or tone contrasts in future languages, contrasts are modeled declaratively in external data packs.
2. **Genuine Human Recordings:** All phonetic training stimuli must come from verified, openly licensed native human speakers (e.g., Lingua Libre, Wikimedia Commons, OpenSLR). Text-to-speech (TTS) audio is never substituted for real phonetic tokens.
3. **Scientifically Informed Learning Methods:** Support High Variability Phonetic Training (HVPT) across multiple speakers and phonetic contexts, adaptive discrimination/identification tasks (AX, ABX, 2AFC), immediate feedback, and spaced review.
4. **Accessibility First:** Large, high-contrast controls, full keyboard navigation, screen-reader-friendly ARIA status announcements, and clear native-script + IPA + transliteration rendering.
5. **Offline-Capable & Zero-Cost Architecture:** Runs as a static web application with local asset caching so learners can practice without reliable internet connectivity and maintainers incur zero hosting or cloud API fees.
6. **Initial Target (Phase 01):** Tamil (`tam`) and Malayalam (`mal`) nasal and lateral retroflex contrasts (e.g., alveolar vs. retroflex nasals `/n̪, n, ɳ/` and laterals `/l, ɭ, ɻ/`).
