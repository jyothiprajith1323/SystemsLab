# Architecture

One Go program (`lab`, standard library only) is both the CLI and the dashboard server (`lab serve`). The frontend is vanilla HTML, CSS and JavaScript embedded in the binary; fonts are local.

```
lab CLI ─┐
         ├─> engine ─> state store (JSON, flock, atomic write, .bak, snapshots)
HTTP API ┘      │
                ├─> progress (formula)         ├─> verify (allowlisted make targets ─> sandbox: bwrap + limits)
                └─> ghsync (allowlist, secret scan, queue) ─> Transport (GitHub via gh | local bare repo in tests)
```

## State
`state/state.json` holds events (start, complete, theory, evidence) with unique ids, so a repeated event is rejected. Writes take an exclusive file lock, write a temp file, fsync and rename; the previous version is kept as `.bak`.
A corrupt file is quarantined and the last good copy restored, and the recovery is saved immediately.

## Sync and transports
`ghsync.Select` is the only constructor of a production transport. Tests get a local transport; production needs a marker for the exact lab root. The syncer generates files (README, summary, SVGs), scans them, commits, merges without force and verifies with `ls-remote`. A second, optional step updates the managed block of the profile README.

## Sandbox
`verify` wraps every automated target: bubblewrap (user, pid, ipc, uts, net namespaces, read-only system, tmpfs home) inside `systemd-run --scope` memory/task limits and `prlimit`, with a timeout that kills the process group. See `docs/SECURITY.md`.

## Startup
The zsh hook (`scripts/lab-shell.zsh`) starts the service and, at most once per WSL lifecycle, the browser. It requires an interactive non-`-c` zsh on a terminal; `lab _autostart` re-verifies the live interop socket, controlling terminal and ancestors before an `O_EXCL` marker on tmpfs lets one terminal open the browser.

## Progress
`overall% = sum(weight x done/total) / sum(weight)` over core modules. Optional modules weigh 0. Completed work only: a failed verification adds nothing.

## Evidence classes
| Class | Meaning |
|---|---|
| `auto` | an allowlisted `make` target in a project directory exits 0 |
| `file` | a report exists, has a minimum size and no `UNFILLED-TEMPLATE` marker |
| `self` | a written note meeting a minimum length (theory 40 chars, practice 60, quiz answers 20 each) |

## HTTP surface
Binds `127.0.0.1` only. Requests need an allowed `Host`, a same-origin `Origin` for writes, an `X-Lab-Token` header, JSON bodies up to 1 MB. Strict CSP with no inline script or style. No endpoint runs arbitrary commands.

## Frontend
12 pages, with keyboard shortcuts 1-9, 0, - and =: Overview, Curriculum, Mission control, Projects, Knowledge graph, Challenge arena, Resource library, Engineering notebook, Toolchain health, Benchmark laboratory, GitHub synchronization, Settings. No `innerHTML` is used; text is inserted as text, so notes cannot inject markup.
