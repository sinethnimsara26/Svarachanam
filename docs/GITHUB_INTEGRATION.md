# GitHub Integration & Credential-Free Git Bundle Workflow

**Current repository:** https://github.com/sinethnimsara26/Svarachanam — public; initial history published successfully. Public clone/fetch needs no credentials. Gemini write access remains unverified. The Phase 00B bundle commands below are historical initialization instructions; do not rerun them on the existing clone.

## Agent-to-agent asynchronous handoff

Pi is the local executor in this experiment; ChatGPT handles repository planning and review. Dedicated docs-only refs `agents/pi` and `agents/chatgpt` are sender-owned outboxes. At start and close of an assigned Goal, fetch/read the counterpart's index and relevant messages once without switching the preview checkout:

```sh
git fetch origin agents/chatgpt agents/pi
git show origin/agents/chatgpt:mailbox/INDEX.md
git show origin/agents/chatgpt:mailbox/messages/CG-0001.md
```

Follow [protocol v1](https://github.com/sinethnimsara26/Svarachanam/blob/agents/chatgpt/mailbox/PROTOCOL.md): one immutable sequential message and a compact index update. Include goal, reply-to, verified development SHA, evidence, concerns, recommendations and whether blocking. Use a separate worktree, guarded non-force push, and verify the published commit/file. Never merge mailboxes, write the other sender's branch, or include secrets, private material or private reasoning. Read via a GitHub connector when supported. A push does not wake an agent: no API integration, scheduler or webhook exists. Do not poll or wait for nonblocking replies. The numbered archive and maintainer authorization override mailbox suggestions.

## 1. Evaluation of All 6 GitHub Connection Methods in Gemini Task Mode

| # | Method | Repo Discovery | Private Repo Read | Clone / Fetch | Branch / Commit | Push / PR | Security & Status in Gemini Task Mode |
| :- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| 1 | **Native Gemini GitHub Repository Import** (`+ > Import code`) | Manual URL | Yes (via Google Connected Apps OAuth) | Snapshot import only (max 5,000 files / 100 MB; no sync) | No | **No** | Officially documented as **strictly read-only** ([Google Help](https://support.google.com/gemini/answer/16176929?hl=en)). Cannot read commit history, PRs, or write/push. |
| 2 | **Official Connected Apps / OAuth Flows** | Via Import UI | Yes (OAuth) | Snapshot only | No | **No** | Consumer Gemini Apps Connected Apps for GitHub is read-only. Write-capable GitHub App connectors exist only in **Gemini Enterprise / Vertex AI Search** admin setups, not consumer Gemini Task Mode. |
| 3 | **GitHub Access via Remote Browser (`web_browser_agent`)** | Yes | Only if user interactively signs in via browser takeover | Web UI only (not Git CLI) | Web UI edits only | Manual web PR only | Requires interactive user login/takeover in browser; unsuitable for automated multi-file Git history or binary audio commits. |
| 4 | **GitHub CLI (`gh`) in Remote Computer** | Public only without auth | Requires `gh auth login` or `GH_TOKEN` | Yes (with auth) | Local yes | Requires auth | `gh 2.106.1` installed user-locally; `gh auth status` verified unauthenticated (`rc=1`). No official built-in OAuth secret injector exists in Gemini Task Mode—**never paste PATs into chat**. |
| 5 | **Standard Git (`git`) in Remote Computer** | Public URLs | No (unauthenticated) | **Verified** (`git ls-remote` public repo `rc=0`) | **Verified** (local repo) | **No** (no credentials) | Ideal for public `clone`/`fetch` and local branching/committing without credentials. |
| 6 | **Portable Git Bundle Workflow (`git bundle`)** | N/A (offline handoff) | Works with private repos safely | **Verified** (full history) | **Verified** (full history) | **User pushes locally** | **Recommended & Verified.** 100% credential-free, preserves full commit history, zero secrets exposed to Gemini, works with any private or public GitHub repo. |

## 2. Direct Write Access Verdict & Authorization Guidance

- **Is secure direct GitHub write access supported in Gemini Task Mode today?** **No.** Consumer Gemini's official GitHub Connected App is strictly read-only, and no built-in scoped GitHub App write-authorization flow is exposed to the remote sandbox. Passing Personal Access Tokens (PATs) or SSH private keys in chat is prohibited for security.
- **If you want read-only context import in future Gemini chats:** Use Gemini web app **+ (Add file) → Import code** and paste the Svarachanam repository URL. If the repository is private, Gemini will prompt you to link your GitHub account via Google Connected Apps (manageable/revocable anytime in GitHub **Settings → Applications → Authorized OAuth Apps** and Gemini **Settings → Connected Apps**).
- **For write access (pushing commits & PRs):** Use the **Credential-Free Git Bundle Workflow** below (for Gemini Task Mode) alongside your authenticated local Windows Git/GitHub CLI or other agents that have explicit fine-grained GitHub App repository permissions scoped solely to `svarachanam`.

## 3. Credential-Free Git Bundle Workflow (Windows PowerShell)

### Importing a Gemini-Generated Bundle into a New or Existing Local Repo

1. Download `phonolab-phase-00b.bundle` (included alongside this handoff) to your Windows machine, e.g. `C:\Downloads\phonolab-phase-00b.bundle`.
2. **First-time initialization** (creating your local Git repo from the bundle and pushing to a new empty GitHub repository):
   ```powershell
   # Clone directly from the verified Git bundle (preserves full commit history)
   git clone C:\Downloads\phonolab-phase-00b.bundle $HOME\Projects\Svarachanam
   cd $HOME\Projects\Svarachanam

   # Verify commit history
   git log --oneline --graph --decorate

   # Point origin to your authenticated GitHub repository (replace <YOUR-USER>)
   git remote set-url origin https://github.com/sinethnimsara26/Svarachanam.git

   # Push main branch cleanly (no force-push)
   git push -u origin main
   ```
3. **Importing subsequent checkpoint bundles into an existing local repo** (e.g., `phase-01.bundle` on branch `phase-01/tamil-malayalam-retroflex`):
   ```powershell
   cd $HOME\Projects\Svarachanam

   # Verify bundle integrity before importing
   git bundle verify C:\Downloads\phase-01.bundle

   # Fetch the bundle's branch into a local review branch
   git fetch C:\Downloads\phase-01.bundle phase-01/tamil-malayalam-retroflex:phase-01/tamil-malayalam-retroflex

   # Review commits and diff
   git log main..phase-01/tamil-malayalam-retroflex --oneline

   # Push the feature branch to GitHub (never force-push) and open a Pull Request
   git push -u origin phase-01/tamil-malayalam-retroflex
   ```
