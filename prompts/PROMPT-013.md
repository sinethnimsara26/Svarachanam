# Prompt #13 — Svarachanam: prototype visual redesign, branding and reuse-first engineering

Issued 2026-12-10. Agent: Codex. This is the complete finite Goal, combining the prior unsent UI redesign instructions with the established local preview workflow. It supersedes the visual defaults introduced by Prompt #11 where they conflict; it does not invalidate the underlying accessibility requirement or the three learning activities.

## Objective and checkpoint

Deliver a polished, comfortable, genuinely low-vision-friendly prototype that the maintainer can review directly in Brave at the existing local preview address. The previous revision was rejected visually: exaggerated typography and controls, competing appearance modes, a disliked logo, Tamil-specific product branding, and an insufficiently refined visual hierarchy.

Repository: https://github.com/sinethnimsara26/Svarachanam
Latest verified prototype PR #5 head at issuance: `2a131efcf17982adaab38e08e6d346e3714bb646`, branch `prototype/v0.1-review`.

Fetch the current branch once, inspect status and history, and preserve newer local or remote preview work. Continue on the existing prototype review branch if appropriate; do not overwrite uncommitted changes, merge main, force-push, or restart from the older main branch. Read AGENTS.md, ENGINEERING_CONTRACT.md, RUST_PURITY.md, UI_DESIGN_STANDARD.md and the mandatory state/feedback/handoff records. Record Prompt #13 and its archive commit in the development log and handoff. Do not switch to or merge the instruction archive branch.

## 1. Reuse-first design research (permanent rule)

Before implementing new components, inspect existing Svarachanam CSS, HTML, JS and Git history. Consult the established Hindi textbook reader project for design inspiration: https://github.com/sinethnimsara26/hindi-textbook-reader. Use authorized local or connected access and inspect its latest relevant UI styles and reusable components rather than guessing from old screenshots. Look specifically for icon-first controls, accessible typography, compact list/card layout, contrast, spacing, hover/focus treatments, glass-like surfaces and playback controls.

Prefer adapting proven, compatible components and algorithms over rebuilding from scratch. For gaps where implementation would be expensive, perform a bounded GitHub search for maintained, battle-tested open-source components or libraries. Reuse only when it reduces overall complexity, credits, dependency weight and maintenance cost. Check actual license, compatibility, maintenance, accessibility and integration cost; record sources, versions, rationale and attribution. Do not import private textbook assets, private code without redistribution permission, credentials, entire unrelated repositories or unlicensed code into public Svarachanam. If a pattern is not reusable, implement the equivalent independently. Do not add a framework for a small visual change.

Make this reuse-first, license-aware, credit-efficient rule permanent in AGENTS.md / ENGINEERING_CONTRACT.md and record the associated requirement, feedback and decision using unused IDs. The Rust-first ownership rules still apply; do not import non-Rust production-domain logic simply for convenience.

## 2. One eye-comfortable visual theme

Replace the competing Dark/Light/Night and large-text mode controls in the main interface with ONE coherent, eye-comfortable dark default. The maintainer wants a consistent visual experience, not appearance presets. Remove redundant theme toggles and obsolete theme state, safely migrate or ignore old stored theme/scale values so an existing browser session cannot restore the rejected design. Preserve ordinary browser zoom and accessible scaling; do not disable zoom or lock users out of text enlargement. Do not introduce another mode selector disguised as settings. This instruction concerns appearance modes, not removal of sound library, comparison or blind listening functionality.

Use near-black/charcoal backgrounds, restrained softly layered glass-like panels, subtle translucency or gradients only where readability is preserved, elegant borders, consistent radius and smooth restrained feedback. Avoid costly live blur, animated backgrounds or glare. Use solid fallback surfaces and respect reduced-motion preferences. Text and essential controls must remain high contrast; aim substantially above WCAG AA where practical. No low-contrast gray-on-gray or orange-on-white controls. Make native dropdowns and their popups match the dark palette where browser capabilities permit.

## 3. Balanced low-vision scale and visual hierarchy

Do not equate accessibility with magnifying every element. The last prototype made header, tabs, headings, labels, selectors and recording glyphs disproportionately large and consumed too much of the viewport. Establish a balanced hierarchy and a consistent responsive spacing/type scale. Prioritize clear bold labels and recognizable native scripts, moderate headings, readable secondary text, and comfortably sized playback targets. Use relative units and sensible responsive breakpoints. Keep primary controls comfortably large, not cartoonish; use the earlier design-standard target of at least 56 CSS px for primary touch controls unless a documented accessible equivalent is demonstrably better. Do not mechanically enlarge all containers to TV scale.

On ordinary desktop at 100% zoom, aim to show the primary recording, its playback actions and essential navigation together without needless vertical scrolling. On mobile or increased zoom, allow natural scrolling and reflow instead of clipping. Make TV-distance viewing comfortable through thoughtful hierarchy and typography rather than forcing an exaggerated preset. Preserve keyboard/directional navigation, visible focus, readable hover states, reduced motion and script/IPA diacritic integrity. Avoid excessive whitespace, bulky headings, duplicated headings and dense decorative elements.

Apply the ICON FIRST principle throughout: meaningful, consistently sized, aligned icons precede text labels on navigation, playback, review actions and other important controls. Icons must be clean, visually balanced, recognizable and fully visible, with readable labels and accessible names. Prefer existing proven SVG/icon patterns or a small license-compatible icon set over inconsistent emoji or hand-drawn symbols. Never rely on icon or color alone for meaning.

## 4. Branding and new icon

Svarachanam is a multilingual phonetic listening and learning platform, not a Tamil-specific application. Remove the global subtitle “Tamil sound practice” and any Tamil-only product framing. Tamil labels remain appropriate inside the current Tamil language pack. Use a compact, language-neutral subtitle if useful (e.g. “Phonetic listening lab”).

Display the Latin name Svarachanam together with the established coined Devanagari spelling **स्वरचनम्**. Keep both legible and proportionate; render the lettering as actual Unicode text, not baked into a generated image. Do not present the coined spelling as a verified classical Sanskrit word.

Replace the rejected bar-chart-like logo. Use Codex's available image-generation skill/tool to create an original, professional app icon if supported. Aim for a distinctive abstract sound/phonetic identity, compact and recognizable at favicon size, with strong silhouette and good contrast against dark surfaces. No generic chart, clutter, tiny lettering, copyrighted brand imitation or inappropriate imagery. One or two candidate directions are enough; select a strong candidate, integrate a transparent or suitable optimized local asset, and use it consistently in header and favicon. Do not spend excessive credits generating variants. If actual image generation is unavailable, state that limitation truthfully and create a simple original accessible vector fallback; do not claim it was AI-image-generated. Record asset provenance and generation or fallback method. Do not depend on externally hosted icon assets at runtime.

## 5. Preserve function and Rust ownership

Keep the existing sound library, sound comparison and unscored exploratory blind listening activities functional. Preserve Rust/WASM validation, eligibility, selection and answer evaluation, all audio assets, checksums, attribution, original/normalized playback, expected-label language and human-verification safeguards. Do not change scientific labels or enable scored exercises. Do not redesign the core, expand datasets, migrate DSP or add unrelated features. Keep JavaScript thin and avoid duplicating Rust domain algorithms. Changes should predominantly be visual/presentation and the preview workflow.

## 6. Verify and refresh the real localhost preview

Reuse the established local preview process and address http://127.0.0.1:8765/ where possible. Inspect which process owns the port and which directory it serves. Do not kill unrelated processes. Build WASM only if needed. Ensure the local server serves the revised actual prototype (not an old extracted ZIP or stale cached assets). If restart is necessary, restart only the identified Svarachanam server, bind to localhost, and keep it running after Goal completion using the established supported local workflow. Verify a real HTTP response and browser load, including Rust/WASM initialization and audio playback. Refresh/open Brave if available. Return the exact clickable localhost URL; do not substitute a ZIP, file path, screenshot or theoretical command. Do not generate another ZIP unless necessary for the existing workflow.

## 7. Acceptance checks

Use existing browser automation and targeted regression tests, avoiding broad redundant builds. Capture actual revised desktop, mobile and 1080p TV screenshots, and inspect them rather than treating successful screenshot capture as visual approval. Verify:
- One coherent dark theme and no obsolete appearance controls; old persisted preferences do not restore the rejected UI.
- Correct multilingual branding, Devanagari text, new icon/favicon and icon-first controls.
- Balanced scale, high contrast, readable secondary labels, visible focus, no overlapping/clipped text or controls, sensible reflow and no unnecessary desktop scrolling.
- All three learning activities, playback/replay/stop and original/normalized toggling still work; Rust/WASM still invoked and unverified clips remain unscored.
- No runtime external asset dependencies, unexpected console errors or broken navigation.
- The exact local URL serves the new revision after a refresh, with no stale theme/cache issue.

Run the relevant existing regression suite once and focused new tests for visual/default-state changes. Distinguish actual PASS/FAIL/BLOCKED/NOT RUN. Do not claim physical TV viewing, subjective visual comfort, native pronunciation review or user acceptance has passed.

## 8. Mandatory records and delivery

Register each distinct visual complaint separately in USER_FEEDBACK.md, preserving earlier entries and linking them to this prompt. Record the prior dark/large-text defaults as superseded by the single balanced dark default, rather than silently contradicting the earlier decision. Update UI_DESIGN_STANDARD.md and USER_REQUIREMENTS.md accordingly, plus the permanent reuse-first rule and rationale. Update all six mandatory per-turn files CURRENT_STATE.md, DEVELOPMENT_LOG.md, CHANGELOG.md, TEST_RESULTS.md, HANDOFF.md and RUST_PURITY.md; review the other registers and update relevant DECISIONS, SOURCE_REGISTER, KNOWN_ISSUES, ARCHITECTURE and attribution records. Keep records concise and free of personal medical details or private project material because Svarachanam is public. Do not mark subjective complaints verified resolved until the maintainer reviews the revision.

Commit and push the scoped work to the review branch, update the existing PR if applicable, and verify the remote commit. No auto-merge. Report the exact local preview URL first, then branch/SHA/PR, concise changes, source reuse and icon method, actual test outcomes, screenshot paths and remaining blockers.

## Termination

Complete the visual redesign, verify and leave the local preview running, then STOP for hands-on review. Do not poll for assignments or begin new phases. If an external blocker arises, make at most two targeted recovery attempts, preserve the strongest valid checkpoint, document the limitation and stop. No unnecessary infrastructure work, research marathon or credit-consuming speculative development.
