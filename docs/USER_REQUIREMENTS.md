# User Requirements

## Functional Requirements
- **REQ-001 (Data-Driven Language Packs):** New languages, phoneme contrasts, and stimulus sets must be addable via external JSON manifests and audio assets without modifying core HTML/CSS/JS logic.
- **REQ-002 (Genuine Human Audio & Attribution):** Every pronunciation clip must be an openly licensed human recording with verified source URL, speaker/contributor attribution, license, and checksum metadata preserved.
- **REQ-003 (Initial Contrast Focus):** Phase 01 targets Tamil and Malayalam nasal and lateral retroflex contrasts.
- **REQ-004 (Offline Practice):** Core web application and active language packs must operate offline once cached/downloaded.
- **REQ-005 (Accessibility):** High-contrast UI, large touch/click targets (`>= 56px`), clear `:focus-visible` states, semantic landmarks, and `aria-live` status updates.
- **REQ-006 (Reproducible Audio Pipeline):** Audio inspection, peak/RMS metering, clipping-free normalization, and acoustic verification must be scripted and repeatable.

## Engineering & Collaboration Requirements
- **REQ-007 (Multi-Agent Continuity):** Repository documentation and state files must allow Gemini Task Mode, ChatGPT, OpenAI Codex, and Google Antigravity to collaborate seamlessly via GitHub without sharing chat histories.
- **REQ-008 (Cross-Platform Dev Environment):** Bootstrap and test scripts must run unprivileged on both Linux cloud sandboxes and Windows local machines.
- **REQ-009 (Zero-Cost Free Workflow):** Prioritize completely free storage, tooling, and hosting; do not commit multi-gigabyte speech corpora to Git history.
- **REQ-010 (Credential Hygiene):** Never embed secrets, PATs, or passwords in code, scripts, Git URLs, logs, or chat.
