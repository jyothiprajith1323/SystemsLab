# Changelog

## 1.0.0

First public release. Progress at release: **0 of 77 competencies** (the lab starts at zero by design).

### Added
- Sandboxed verification: bubblewrap namespaces (no network), resource limits, output cap, timeouts; refusal when isolation is unavailable.
- Test isolation: a single transport selector makes production GitHub access impossible from tests; a local-only transport replaces it.
- Sanitizer and Valgrind verification proven inside the sandbox (ThreadSanitizer needs address randomization off on this WSL kernel; the ThreadForge Makefile already does that with `setarch -R`).
- Public presentation: generated README (progress, 8 phases, completed and remaining competencies, current mission, next milestone, verified projects, achievements, curriculum overview, specialization direction, resources), an accessible progress SVG and a compact profile card.
- Profile integration: one managed block in the owner's profile README, installed once by `lab admin install-profile --yes`, then kept current without touching anything else.
- Strict interactive-terminal detection for the one-time browser launch (live interop socket, controlling terminal, ancestor chain, no `-c`), with a bounded launcher.
- Curriculum audit tooling (`scripts/audit_curriculum.py`) and `docs/CURRICULUM_AUDIT.md`.
- `clangd` for the engineering editor mode.
- Graceful shutdown of `lab serve` (flushes coverage counters).

### Changed
- About 38 chapter citations corrected against official tables of contents; Intel SDM now links to the official PDF; OSDev is marked browser-only.
- Competency titles made concrete (11 titles in 10 modules); one difficulty rating corrected (P08.M08); seven optional modules gained a second exercise.
- KernelLab grading verifies that the grader files match upstream, rejects `0/0` scores and allows longer timeouts.
- Windows PATH import disabled for the SystemsLab distro only (interactive shell start was already about 35 ms and is unchanged): 200 failed command lookups dropped from about 9.6 s to 0.28 s (bash, same machine).

### Fixed
- Published summary no longer changes on every internal event (it caused a new commit on every sync).
- A scripted `zsh -ic` call from Windows could open the browser; it cannot now.
- A restart race could move the dashboard off port 8787 permanently. The service now waits for a busy port, treats a fallback as temporary, returns to the preferred port on the next start and never saves a one-off override.
- A problem with the profile README (markers removed, diverged checkout) could have blocked progress syncing; it now pauses only the profile step and reports why.
- QEMU-based grading failed inside the sandbox because `localhost` did not resolve.

### Known limitations
See `docs/LIMITATIONS.md`.
