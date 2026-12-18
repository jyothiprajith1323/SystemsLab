# Security model

SYSTEMS.LAB runs code you write and publishes a small, reviewed subset of your progress. The model below says what is protected, how, and where the limits are.

## Dashboard
- Binds to `127.0.0.1` only (checked by `tests/startup.sh`: no wildcard or external listener).
- `Host` must be an allowed loopback name; writes need a same-origin `Origin` and a per-process `X-Lab-Token` (CSRF); bodies are JSON only and capped at 1 MB.
- Content Security Policy `default-src 'self'`, no inline script or style, no external requests (verified by the UI suite). Notes and all user text are inserted as text, never as markup.
- No endpoint runs arbitrary shell. Verification runs a fixed allowlist of `make` targets, with timeouts.
- The state file is mode 0600 and is written atomically (lock, temp file, fsync, rename, `.bak`).

## Challenge and project execution (sandbox)
Automated verification never runs your code directly. `lab verify` and the dashboard run each target inside a sandbox built from:
- `bwrap` with new user, pid, ipc, uts and **network** namespaces (no external network; a private loopback exists), `--clearenv`, read-only `/usr`, read-only Rust toolchain, tmpfs `$HOME` and `/tmp`, and only the project directory mounted (at `/work`). Your real home, `state/`, notes, `~/.config`, credentials and the Windows drives are not visible.
- `systemd-run --user --scope` limits (`MemoryMax=4G`, `TasksMax=1024`) and `prlimit` (CPU seconds, file size, open files).
- A timeout that kills the whole process group, and a 64 MiB output cap.
- If no isolation is available the run is **refused**. The only override is the explicit flag `lab verify --unsandboxed`, which prints a warning and is never used by the dashboard.

Honest limits: bwrap is an unprivileged-container boundary, not a virtual machine. A kernel vulnerability could cross it. Project code can still consume CPU up to the limits above.

## Test isolation
Tests never touch the real lab, the real GitHub account or the network. `ghsync.Select` is the only place a production transport can be created. With `LAB_ENV=test` it returns only a local bare-repository transport; any other environment needs a marker file naming the exact lab root. The test wrapper `tests/run-isolated.sh` runs in a network namespace with a scrubbed environment and scratch `HOME`. Tests of the real-GitHub path use a fake `gh`.

## Publication
- `lab sync` publishes an allowlist only: README, curriculum JSON, project READMEs (specs), generated progress files, achievements (real completions only), selected docs, the validator and audit scripts.
- Never published: state, notes, experiments, raw benchmark output, verification logs, credentials, machine information, private paths and any course solution.
- Every file is scanned; a finding blocks the whole sync. Patterns: tokens (GitHub, AWS, Slack-style), private keys, credential assignments, home and Windows paths, mounted-drive paths and personal email addresses.
- Sync never force-pushes (the git wrapper refuses force flags), never creates a repository (a separate admin command does), and verifies the remote head with `ls-remote` before reporting success.
- Credentials live only in the `gh` credential store. The token is not widened: it lacks the `workflow` scope, so the CI workflow ships as an example file.
- The profile README is edited only between `<!-- systems-lab:start -->` and `<!-- systems-lab:end -->`, only after `lab admin install-profile --yes`, and the remote text outside the markers is never changed.

## Browser launch
The browser opens at most once per WSL lifecycle, and only from a person's interactive terminal. The shell hook requires an interactive zsh that is not `-c`/script, stdin/stdout/stderr on a terminal, and `WSL_INTEROP` plus `WSL_DISTRO_NAME`. The Go side re-checks that the interop socket exists and accepts connections, that the launching shell has a controlling terminal, and that no ancestor is `login`, `sshd`, `cron`, `systemd` or `sudo`. The once-only marker is created with `O_EXCL` on tmpfs (safe for simultaneous terminals) and is removed if the launch fails. The launcher itself has a 20 second limit.

## Known limits
See `docs/LIMITATIONS.md`.
