# Audio Storage & Licensing Strategy

## 1. Free-Tier GitHub Storage Constraints (Verified Documentation)

- **Standard Git repository:** GitHub warns on files `> 50 MiB` and hard-blocks files `> 100 MiB`. Repositories should remain compact (ideally `< 1–5 GiB`) for fast cloning across all AI agents and local machines.
- **Git Large File Storage (Git LFS):**
  - Per-file cap on GitHub Free/Pro: `2 GiB`.
  - Free-tier monthly quotas are tightly metered (historically `1 GiB` storage / `1 GiB` bandwidth on Free; newer metered tiers still cap free usage and block clones/downloads once exhausted if budget is `$0`).
  - **Critical limitation:** Git LFS **cannot** be used with GitHub Pages static hosting ([GitHub Docs](https://docs.github.com/repositories/working-with-files/managing-large-files/about-git-large-file-storage)).
- **GitHub Releases:**
  - Individual release assets up to `2 GiB` per file, with no Git-clone bloat and generous public download bandwidth for versioned audio-pack archives.

## 2. Svarachanam Tiered Storage Separation (100% Free Workflow)

| Asset Category | Where Stored | Committed to Git? | Rationale |
| :--- | :--- | :---: | :--- |
| **Application Source Code** (`web/`, `scripts/`, `tests/`, `schemas/`) | Ordinary Git | **Yes** | Small text files; full diff/review/branching support. |
| **Language-Pack Manifests & Metadata** (`web/data/`, `*.json`, `SOURCE_ATTRIBUTION.md`) | Ordinary Git | **Yes** | Tiny JSON/Markdown files; GitHub is single source of truth. |
| **Small Verified Sample Audio** (short single-word tokens, e.g., `< 200 KB` WAV/Opus for tests & starter packs) | Ordinary Git (`web/assets/audio/`) | **Yes (budgeted)** | Works seamlessly offline and on GitHub Pages with zero LFS quota consumption. Keep total in-repo audio small (`< 50 MB`) and prefer Opus/Ogg or trimmed mono WAV for production packs. |
| **Versioned Full Language Packs** (larger multi-speaker packs, e.g., 50 MB–500 MB) | **GitHub Releases** (`.zip` assets, `<= 2 GiB` each) | **No** | Zero Git history bloat, free on public repos, versioned by release tag (`v0.2.0-tam-mal`), and downloadable on demand. |
| **Large Upstream Speech Corpora** (e.g., OpenSLR SLR65/SLR63 multi-GB archives) | Upstream hosts (OpenSLR, Wikimedia Commons) + **Reproducible Acquisition Scripts** in Git | **Never** | Scripts download, checksum-verify, slice, and normalize locally into ignored `datasets/raw/` and `datasets/cache/`. |
| **Regenerable Processed Audio** (temporary normalized/resampled intermediates) | Local ignored `datasets/cache/` | **Never** | Reproducible deterministically from upstream sources + `scripts/process_audio.py`. |

## 3. Licensing & Attribution Policy

1. Every recording must carry an open license permitting redistribution and adaptation (e.g., **CC0**, **CC BY 4.0**, **CC BY-SA 4.0**).
2. Derivative normalized files of **CC BY-SA 4.0** recordings must retain **CC BY-SA 4.0**, embed attribution metadata (where container supports it), and list the exact modification in `docs/SOURCE_ATTRIBUTION.md` and the pack manifest.
3. No final paid external object store (S3/R2/GCS) is selected until free-tier GitHub Releases + upstream acquisition scripts are insufficient and costs/limits are reviewed with the user.
