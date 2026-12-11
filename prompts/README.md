# Svarachanam — numbered development prompt archive

Established 2026-12-10 at the user's request. This directory is the canonical **instruction archive**, on the dedicated Git branch `instructions/prompt-archive`. Code remains on its normal development/review branches. Keeping this archive independent avoids collisions with active agents and does not require merging code to main. Do not check out this branch over an active working tree.

## Workflow (all future goals)
1. ChatGPT checks the latest code/PR state and creates the next unused `prompts/PROMPT-NNN.md` here, with the complete, self-contained Goal: objective, verified base, scope, resource limits, implementation, acceptance tests, documentation closeout, deliverables and stopping condition. No placeholder batch or automatic continuation. The header identifies the prompt number and revision date. Index it below.
2. Publish to this archive branch, verify the file and commit, then give the user only a short Codex Goal referring to the exact prompt number and file. Prefer a pinned archive commit SHA when handing off, so instructions cannot change mid-run.
3. Codex fetches the archive branch into its remote-tracking ref and reads the exact file with Git, **without switching its working branch** or merging the archive. Instructions are authoritative for the named assignment only when explicitly assigned by the user. Earlier records are historical, not pending work.
4. Codex follows the assigned file, AGENTS.md and the engineering contract on the actual development branch. Record the prompt number and archive SHA in DEVELOPMENT_LOG.md, HANDOFF.md, and the final response. Stop when its stated acceptance/termination rule is reached. Do not poll for new prompts or automatically execute later numbers.
5. ChatGPT reviews the result, updates the index status where evidence supports it and writes the next prompt only when requested. Never overwrite issued prompt instructions; corrections get a new number and a supersedes reference. Never renumber past prompts.

### Reading an assigned file without a checkout

From the Svarachanam repository (origin must be the project's GitHub repository):

```powershell
git fetch origin refs/heads/instructions/prompt-archive:refs/remotes/origin/instructions/prompt-archive
git show origin/instructions/prompt-archive:prompts/PROMPT-012.md
```

The second command is an example of reading the historical #12, not an assignment to repeat it. For a live Goal replace the file with the explicitly assigned number. If given a pinned archive SHA, use `git show SHA:prompts/PROMPT-NNN.md` after fetching. If fetch/read fails, make a bounded recovery attempt and report the blocker rather than guess instructions. No forced fetch or branch switches required.

### Archive integrity and privacy
This is a public repository: no secrets, private transcripts, machine-specific personal paths, restricted textbook assets or unrelated private information. Preserve factual project requirements. For new prompts, store the entire issued instruction text, not summaries. Older entries marked condensed/reconstructed retain their substantive requirements but are not exact transcripts; entries marked original reproduce the available prompt body (archive headings/notes added). The first research prompt's exact text could not be recovered. Historical assignments are not evidence of successful execution; outcomes below are based on available reports/checkpoints.

## Historical prompt index

| Number | Assignment | Agent | Archive format | Status at creation |
| --- | --- | --- | --- | --- |
| [#1](PROMPT-001.md) | Retroflex resource research | Antigravity | Reconstructed | Research precursor; dashboard reported |
| [#2](PROMPT-002.md) | Capability verification | Gemini | Original body | Completed capability probe |
| [#3](PROMPT-003.md) | Initial production foundation plan | Gemini | Condensed | Drafted, superseded by #4 before development |
| [#4](PROMPT-004.md) | Phase 00B infrastructure and GitHub | Gemini | Condensed | Completed; original Git history published |
| [#5](PROMPT-005.md) | Resolve integration and start Phase 01 | Gemini | Condensed | Drafted; superseded by Codex workflow, execution unconfirmed |
| [#6](PROMPT-006.md) | Phase 01A audio and Tamil pilot | Codex | Condensed | PR #2, included in #3 |
| [#7](PROMPT-007.md) | Reusable instruction prefix | Codex | Original body | Incomplete template, not a standalone goal |
| [#8](PROMPT-008.md) | Phase 01A integration | Codex | Original body | PR #3 |
| [#9](PROMPT-009.md) | Rust core foundation | Codex | Condensed | PR #4 |
| [#10](PROMPT-010.md) | Reviewable prototype v0.1 | Codex | Condensed | PR #5 |
| [#11](PROMPT-011.md) | Dark/large-text accessibility correction | Codex | Original body | PR #5 updated; user acceptance pending |
| [#12](PROMPT-012.md) | Launch local preview | Codex | Original body | User reports running; result pending |
| [#13](PROMPT-013.md) | Balanced low-vision redesign, multilingual branding, new icon and reuse-first rule | Codex | Full issued Goal | Implemented in PR #5 at fe2ba77; follow-up visual/audio review in #14 |
| [#14](PROMPT-014.md) | Perceptual loudness investigation and targeted visual polish | Codex | Full issued Goal | Implemented at 13a7183; audio follow-up #15 |
| [#15](PROMPT-015.md) | Local noise cleanup pilot, listening review and SVG verification | Codex | Full issued Goal | Paused after preview launch; cleanup pending; superseded by #16 |
| [#16](PROMPT-016.md) | Recover unfinished audio QA; CLI/headless testing and scoped MCP | Codex | Full issued Goal | Implemented at 7d38eb9; review corrected; follow-up #17 |
| [#17](PROMPT-017.md) | Correct confusing QA comparison and investigate residual retroflex noise | Codex | Full issued Goal | Implemented at e7ce316; edge-only rejected by user; follow-up #18 |
| [#18](PROMPT-018.md) | Actual stronger FFT and offline speech enhancement trials | Codex | Full issued Goal | Implemented at d9efa4e; partial DFN3 improvement, channel issue; follow-up #19 |
| [#19](PROMPT-019.md) | Verify digital channel balance, final bounded DFN3 comparison | Codex | Full issued Goal | Scope amended by #20; channel complaint withdrawn |
| [#20](PROMPT-020.md) | Withdraw stereo complaint; retain lightweight channel guard and final DFN3 trial | Codex | Scope amendment | Apply to #19, not a separate batch |
| [#21](PROMPT-021.md) | Pi launch-only: latest audio QA in Brave | Pi | Full issued Goal | User reviewed DFN3-45; residual cue remains |
| [#22](PROMPT-022.md) | Cleaner native N recording replacement pilot | Pi | Full issued Goal | Implemented at ed0dcd6; user-facing load and clutter defect; #23 |
| [#23](PROMPT-023.md) | Fix replacement playback and minimalist icon-first Audio QA | Pi | Full issued Goal | Implemented at d527fee; replacement playback observed; follow-up #24 |
| [#24](PROMPT-024.md) | Replacement DFN3 cleanup and perceptual loudness matching | Pi | Full issued Goal | Implemented at daf79ac; breath improved, ending pop reported |
| [#25](PROMPT-025.md) | Tail repair, Rust-first automated audio QA and agent mailboxes | Pi | Full issued Goal | Implemented at 53e1f36; PI-0001 received |
| [#26](PROMPT-026.md) | Dental/retroflex batch, native Rust metering, Devanagari, UI polish | Pi | Full issued Goal | Implemented at 7c36f1a; two pairs, Marathi pop and pronunciation feedback; #27 |
| [#27](PROMPT-027.md) | Batch expansion, impulsive-noise restoration and spoken Devanagari | Pi | Full issued Goal | Implemented fd323d7; lexical target unmet, 18 elicited pairs rejected by user |
| [#28](PROMPT-028.md) | Word-only acquisition and default restoration pipeline | Pi | Full issued Goal | Implemented 35ae60f; zero new audio, user dissatisfied |
| [#29](PROMPT-029.md) | Targeted real-word familiarization acquisition | Pi | Full issued Goal | Ready; ChatGPT prep e1b58af |

Next unused prompt number: **#30**. Prompt #29 is ready for assignment. No assignment #30 has been issued yet. Initial archive base is main ea84b74; PR #5 was open at 2a131efcf17982adaab38e08e6d346e3714bb646 when checked. This branch contains documentation only, not the current prototype. No application tests were run for the archive.
