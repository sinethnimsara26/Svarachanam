# Low-vision and TV-first UI standard

DEV-024: `/qa/` leads to one preferred version with equal cards, clear keyboard focus, true SVG controls and local review actions. Preserve 56 px targets, collapse details and honor reduced motion; use shared language-tagged Devanagari with native script secondary. [Evidence and pending review](NASAL_026_DELIVERY.md).

User requirement REQ-012. Follow the established accessibility principles of the prior language reader, without copying private assets or content. The design should feel polished, calm, legible and usable at distance, not like a tiny desktop dashboard enlarged after the fact.

## Visual requirements
- Use स्वरचनम् as the sole visible brand name with a neutral subtitle. Preserve diacritics and the final virama. Use larger leading icons for primary actions and smaller icons for secondary actions.
- **Appearance:** Use one eye-comfortable dark theme, including native controls and dialogs. Layer charcoal surfaces with readable borders, solid fallbacks and restrained gradients or translucency. Goal #013 supersedes the previous Dark/Light/Night and large-text presets. Ignore those stored preferences. Preserve ordinary browser zoom and reflow.
- Strong foreground/background contrast; target at least 4.5:1 for ordinary text, 3:1 for large text and essential control boundaries, and prefer substantially higher contrast where practical. Never rely on color alone for correct/wrong, selection or focus.
- Use a balanced hierarchy and relative units. The prototype uses 20 CSS px body text at standard browser zoom. Keep navigation, the recording and its actions together on typical desktops. Preserve legible native scripts, IPA, Sinhala and secondary labels at mobile and TV sizes.
- Primary touch/click targets at least 56 CSS px. Consistent icons precede text on navigation, playback and review actions. Icons remain fully visible with adjacent labels and do not supply meaning alone. Use clear hover and focus treatments and reduced-motion support.
- No full-bleed art or decorative elements that compete with learning. Preserve real Unicode scripts, avoid clipping combining diacritics, allow fallback fonts and verify Sinhala, Tamil, Malayalam and IPA.
- Responsive phone, desktop and 16:9 TV layouts. Allow vertical scrolling at narrow sizes and increased zoom. Avoid horizontal scrolling and fixed heights that clip text.

## Navigation and auditory training
- Keyboard-first and TV directional/remote-friendly navigation (predictable focus order, visible focus, Enter/Space activation, arrow navigation where appropriate, Back/Escape behavior). Do not require mouse hover, dragging or fine motor input. Use semantic buttons and accessible names, live feedback, no unexpected autoplay.
- Make playback, replay and answer actions obvious; provide visual plus textual/audio-compatible feedback without revealing target labels before blind answers. Separate reference/listening modes and scored modes.
- Preserve UI state safely during rapid changes. No heavy animation or unnecessary dependencies.

## QA starts with listening (REQ-021)

The default Audio QA screen exposes the current pair and playback version immediately. Keep two clear, genuinely SVG-led word cards, short labels, shared transport and status within the first normal desktop/TV viewport. Keep notes and sources collapsed and put prior experiments and technical diagnostics in Advanced. Preserve zoom, small-screen scrolling, visible focus and no autoplay. Test both clean and warmed browser sessions with actual audio after changing delivery assets.

## Acceptance evidence
For UI changes record viewport/zoom and input method, contrast checks, keyboard focus/navigation, overflow/clipping, audio/playback errors, and screenshots where useful. Test at representative mobile, desktop and 1080p TV dimensions; physical TV viewing and subjective legibility require user verification, not just a screenshot. Do not declare a visual complaint resolved without evidence. Log deviations in feedback/issues and rationale in decisions.

Goal #013 evidence is in [Test Results](TEST_RESULTS.md). Brightness comfort and distance readability still require hands-on review (FB-011, KI-005).

## True SVG rule
REQ-016: every authored icon must be genuine SVG vector geometry (inline, local sprite, local SVG image or SVG mask); no raster wrappers, emoji, icon fonts or CSS border glyphs. Native browser/OS accessibility affordances exempt. Keep readable labels and visible focus. SVG compliance is not icon-first visual acceptance. FB-029/030 remain open for later hierarchy and motion refinements.

## Goal #026 — multilingual display and deferred polish
Extended Devanagari first; native spelling and IPA secondary or compact details. Distinct dental न, alveolar ऩ, retroflex ण. Preserve font shaping and nukta visibility, test canonical equivalents. Resolve FB-029/030 with consistent recognizable leading SVG icons, balanced compact spacing and restrained transitions (about 120–180 ms, reduced-motion disables nonessential animation). Batch review queue with one preferred candidate, simple accept/flag and next/previous, no autoplay, no giant diagnostics. Preserve existing first-viewport controls and separate Advanced. Apply shared visual tokens to main practice and QA; never hide answer in a blind exercise. Physical display acceptance pending.
