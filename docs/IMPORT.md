# Import instructions (ZIP fallback)

The connected GitHub API reported the repository public, default branch main and no branches. Initial README create failed with HTTP 403 "Resource not accessible by integration"; no remote write succeeded. These commands are for the owner on a local terminal with GitHub authentication. If the repo is no longer empty, stop and inspect, do not overwrite existing files. No force push or merge.

1. Extract ZIP to a separate absolute directory and set FOUNDATION to the extracted directory containing README.md and AGENTS.md.
2. Clone the empty repo, check remote refs. The commands assume an empty repository and POSIX shell.

```sh
FOUNDATION=/absolute/path/to/extracted/foundation
git clone https://github.com/tap/rust-for-audio.git
cd rust-for-audio
git ls-remote --heads origin
# Stop if any branch exists; use a clean branch from current main instead.
git switch --orphan main
printf '%s\n' '# Rust for the Audio DSP Engineer' '' \
  'Four-volume book and companion software project. Foundation and licensing pending review.' > README.md
git add README.md
git commit -m 'Initialize project README'
git push -u origin main
git switch -c phase-0/project-foundation
cp -R "$FOUNDATION"/. .
git add README.md AGENTS.md docs
git diff --cached --stat
git diff --cached --check
git commit -m 'RFC-0001: propose four-volume project foundation'
git push -u origin phase-0/project-foundation
```

If authenticated GitHub CLI is available, create a draft PR:

```sh
gh pr create --repo tap/rust-for-audio \
  --base main --head phase-0/project-foundation --draft \
  --title 'RFC-0001: Project foundation' \
  --body-file docs/PR_BODY.md
```

Alternatively use GitHub's Compare & pull request UI, base main, head phase-0/project-foundation, title RFC-0001: Project foundation, paste PR_BODY.md. Leave unmerged. To reconnect integration instead, inspect account installation/repository Contents write permissions; metadata push permission was not sufficient to establish app-level write access. Do not grant broader access than necessary.
