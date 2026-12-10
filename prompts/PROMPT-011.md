# Prompt #11 — Svarachanam — Urgent Prototype Accessibility Correction

Historical archive — original prompt text. Executed on prototype PR #5; physical user review pending at time of archival.

The user has low vision and finds the current bright, predominantly white interface uncomfortable. Even the prototype must meet the established accessibility requirements.

## Required corrections

- Make a genuinely dark, high-contrast theme the DEFAULT.
- Use near-black or deep charcoal backgrounds with restrained dark surface variations.
- Use comfortably bright, bold text without excessive glare.
- Eliminate large white and pale-colored surfaces, including dropdown menus and dialogs.
- Add Dark, Light and extra-dark Night theme options. Persist the selected preference locally.
- Make the large-text setting enabled by default.
- Increase font sizes, font weights, icon sizes and control dimensions throughout the interface.
- Prioritize TV-distance readability, including secondary labels, Sinhala characters, IPA symbols and navigation controls.
- Ensure strong, clearly visible keyboard focus indicators.
- Avoid low-contrast gray text, glaring accent colors and excessively bright buttons.

Follow the visual accessibility principles of our Hindi textbook reader.

## Engineering requirements

This is a focused UI correction. Preserve the working Rust/WASM backend, audio recordings and all existing functionality.

Register the user's complaint in USER_FEEDBACK.md and update UI_DESIGN_STANDARD.md to establish dark mode and large text as permanent defaults.

Complete all mandatory documentation updates under ENGINEERING_CONTRACT.md.

Test the revised interface at desktop, mobile and 1080p TV dimensions. Capture screenshots and verify contrast, navigation, text readability and clipping.

Regenerate the runnable prototype ZIP and provide its exact local path.

Do not mark the visual complaint as fully resolved until the user personally reviews the new interface.

Minimize credit consumption. Do not perform unrelated development, research or architectural changes.

Once the revised prototype is packaged and tested, STOP for user review.

Execute now.
