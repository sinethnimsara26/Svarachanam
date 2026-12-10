# Low-vision and TV-first UI standard

User requirement REQ-012. Follow the established accessibility principles of the prior language reader, without copying private assets or content. The design should feel polished, calm, legible and usable at distance, not like a tiny desktop dashboard enlarged after the fact.

## Visual requirements
- Strong foreground/background contrast; target at least 4.5:1 for ordinary text, 3:1 for large text and essential control boundaries, and prefer substantially higher contrast where practical. Never rely on color alone for correct/wrong, selection or focus.
- Large bold primary labels, generous line height and spacing; scalable relative units and a large-text/TV mode. Initial suggested desktop body 20–24 CSS px and TV mode 28–36 CSS px, adjustable after user testing. Primary action text and target symbols larger. Avoid tiny IPA, native-script glyphs and secondary labels.
- Touch/click targets at least 56 CSS px; TV mode aim 72+ CSS px for primary actions. Full visible, symmetric icons with clear adjacent labels. Avoid clipped icons, orange/white low-contrast buttons, distracting gradients, and dense grid/card clutter. Use stable alignment, large rows, readable hover/focus cues and restrained decoration.
- No full-bleed art or decorative elements that compete with learning. Preserve real Unicode scripts, avoid clipping combining diacritics, allow fallback fonts and verify Sinhala, Tamil, Malayalam and IPA.
- Responsive phone, desktop and 16:9 TV layouts; avoid horizontal scrolling or fixed heights that clip zoomed text. Offer high-contrast theme and large-text settings; respect reduced motion.

## Navigation and auditory training
- Keyboard-first and TV directional/remote-friendly navigation (predictable focus order, visible focus, Enter/Space activation, arrow navigation where appropriate, Back/Escape behavior). Do not require mouse hover, dragging or fine motor input. Use semantic buttons and accessible names, live feedback, no unexpected autoplay.
- Make playback, replay and answer actions obvious; provide visual plus textual/audio-compatible feedback without revealing target labels before blind answers. Separate reference/listening modes and scored modes.
- Preserve UI state safely during rapid changes. No heavy animation or unnecessary dependencies.

## Acceptance evidence
For UI changes record viewport/zoom and input method, contrast checks, keyboard focus/navigation, overflow/clipping, audio/playback errors, and screenshots where useful. Test at representative mobile, desktop and 1080p TV dimensions; physical TV viewing and subjective legibility require user verification, not just a screenshot. Do not declare a visual complaint resolved without evidence. Log deviations in feedback/issues and rationale in decisions.

Prototype v0.1 evidence is in [Test Results](TEST_RESULTS.md). Large text is adjustable in the header. A physical TV, remote hardware, and subjective distance readability still require review (KI-005).
