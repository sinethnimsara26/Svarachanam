# Contributing to Svarachanam

Thank you for contributing to Svarachanam. Both human contributors and AI development agents must follow these standards.

## Workflow

1. Read [`AGENTS.md`](AGENTS.md) and [`docs/CURRENT_STATE.md`](docs/CURRENT_STATE.md).
2. Run the bootstrap script (`bash scripts/bootstrap.sh` on Linux/macOS or `.\scripts\bootstrap.ps1` on Windows).
3. Create a feature or fix branch from `main`.
4. Make focused changes, keeping application logic separate from language-pack data files.
5. Run all validation checks:
   - `npm run validate:schemas`
   - `uv run pytest`
6. Update `docs/CURRENT_STATE.md`, `docs/CHANGELOG.md`, `docs/TEST_RESULTS.md`, and `docs/HANDOFF.md`.
7. Submit changes via Pull Request (or via a verified Git bundle when operating in a credential-free sandbox; see [`docs/GITHUB_INTEGRATION.md`](docs/GITHUB_INTEGRATION.md)).

## Audio & Licensing Rules

- **Genuine human recordings only:** Never substitute TTS or synthetic speech for language-pack pronunciation items.
- **Mandatory provenance:** Every audio file must include verified source URL, contributor, license, and SHA-1/SHA-256 checksum in both its manifest entry and `docs/SOURCE_ATTRIBUTION.md`.
- **No multi-gigabyte raw corpora in Git:** Follow [`docs/AUDIO_STORAGE_STRATEGY.md`](docs/AUDIO_STORAGE_STRATEGY.md).
