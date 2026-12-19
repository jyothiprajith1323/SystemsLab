# GitHub sync

`lab sync` builds a sanitized copy of progress under `portfolio/`, scans it for secrets, merges non-destructively with the remote, pushes, then confirms with `git ls-remote` that the remote head equals what was pushed. Only then does it report success.

## Published (allowlist)
README, `.gitignore`, `VERSION`, `CHANGELOG.md`, curriculum JSON, project READMEs (specs only), the curriculum validator and audit scripts, selected docs, an example workflow file, and generated progress files: `progress/summary.json`, `progress/progress.svg`, `progress/profile-card.svg`, `progress/profile-section.md` and an achievements list that contains only real completions. Run `lab sync --preview` to see the exact list; nothing is sent in preview.

## Never published
The raw state database, notes, experiments, raw benchmark output, verification logs, authentication data, environment variables, machine information, private paths, unreviewed project source and any course solution.

## Automatic updates
- Every real change of progress queues a sync (30 second debounce, exponential backoff when offline). Local progress never depends on it.
- Published files contain no counters that change without progress. Syncing unchanged progress makes no commit, so there is no artificial activity.
- Images are referenced by stable URLs. GitHub's image proxy may show a cached copy for a short while after an update; no cache-busting commits are made.

## Profile README
The section's text carries no counters: the percentage and competency counts are in the image (a stable URL), so the profile README changes only at milestones (a new current phase, a verified project) and the owner's profile history stays short. `lab status` and `lab doctor` show when the profile step is paused.

`lab admin install-profile --yes` inserts one managed block into the profile repository's `README.md` (after the project grid, before the next picture block), and turns on automatic profile updates. After that, each sync that changes progress updates only the text between `<!-- systems-lab:start -->` and `<!-- systems-lab:end -->`. Everything else in the profile is left byte for byte as the owner wrote it. If the markers are missing or damaged, the line endings are mixed, or the profile checkout cannot fast-forward, the profile step stops with guidance instead of guessing, profile updates pause (the reason is recorded), and **the progress repository still syncs normally**. Network failures are simply retried on the next sync. Remove the block by deleting the two markers and what is between them.

## Safety
- Never force pushes (the wrapper refuses force flags). Never overwrites a remote it has not inspected.
- Sync never creates a repository; `lab admin provision-repo --yes` does, as a private repository.
- Visibility changes are made by the owner, deliberately, after a history audit.
- Tokens live in the `gh` credential store only; nothing is written into this workspace.
- The CI workflow is shipped as `docs/validate-curriculum.workflow.yml.example` because the token lacks the `workflow` scope; copy it to `.github/workflows/` to enable it.
- Sync refuses to run against real GitHub from a temporary lab root or with `LAB_ENV` set, so tests cannot publish.
