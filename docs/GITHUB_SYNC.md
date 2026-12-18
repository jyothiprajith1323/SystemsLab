# GitHub sync

`lab sync` builds a sanitized copy of progress in `portfolio/`, scans it for secrets, merges non-destructively with the remote, pushes, then confirms with `git ls-remote` that the remote head equals what was pushed. Only then does it report success.

## Published (allowlist)
README, `.gitignore`, curriculum JSON, project READMEs, the curriculum validator, an example workflow file under `docs/`, and generated progress files (`summary.json`, an SVG, a profile snippet, an achievements list that contains only real completions). Run `lab sync --preview` to see the exact list; nothing is sent in preview.

## Never published
The raw state database, notes, experiments, benchmarks raw output, authentication data, environment variables, machine information, private paths, unreviewed project source and any course solution you did not choose to publish.

## Safety
- Never force pushes (the wrapper refuses force flags). Never overwrites a remote it has not inspected.
- The repository starts **private**. Making it public, or editing your profile README, needs your explicit approval each time.
- Tokens live in the `gh` credential store only; nothing is written into this workspace.
- Offline: the push is queued and retried with backoff; local progress is unaffected.
- The CI workflow is shipped as `docs/validate-curriculum.workflow.yml.example` because the current token lacks the `workflow` scope; copy it to `.github/workflows/` yourself if you want it.
- Sync refuses to run against real GitHub from a temporary lab root, so tests cannot publish.
