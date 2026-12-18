# Test summary (v1.0.0)

Everything below was run on the development machine against synthetic fixtures. Nothing touches the real learning state, the real GitHub account or the external network (see `docs/SECURITY.md`, "Test isolation").

| Suite | Result | Notes |
|---|---|---|
| Go unit and integration tests (`go test -race ./tests`) | 84 test functions + 7 fuzz targets (seed corpora), 0 failures | race detector on |
| Fuzzing (`go test -fuzz`, 20-25 s per target) | 7 targets, no crashers | slug/notes paths, secret scanner, state restore, verify allowlist, transport selection, API bodies, profile markers |
| End-to-end (`tests/e2e.sh`, network namespace, scratch HOME) | 58 / 58 | CLI + HTTP + sandboxed verification |
| Startup (`tests/startup.sh`) | 24 / 24 | non-interactive shells, `-c`, stale or missing interop, hidden login shell, race of 5 terminals, loopback-only listener, service lifecycle |
| Browser UI (`tests/ui_test.py`, real Edge over DevTools) | 91 / 91 | throwaway service, zero external requests |
| Curriculum validator | OK | schema, references, no prerequisite cycles |
| Curriculum audit (`scripts/audit_curriculum.py`) | 77 / 77 competencies, 0 findings | see `docs/CURRICULUM_AUDIT.md` |

## Coverage
Measured by merging the instrumented unit/integration profile with the instrumented `lab` binary driven by the end-to-end suite (`tests/coverage.sh`).

| Scope | Statements covered | Target |
|---|---|---|
| Overall (backend + `cmd/lab`) | **82.7 %** (2379 / 2877) | about 80 % |
| Critical security/state components (state, progress, engine, verify, server, ghsync, curriculum, notes) | **91.4 %** (1884 / 2061) | about 90 % |
| Backend packages | 91.4 % (1966 / 2151) | |

Per package: curriculum 84.9, dotfont 100, engine 89.6, ghsync 92.3, health 89.2, notes 88.7, progress 94.4, server 94.6, state 91.6, verify 85.7, cmd/lab 56.9.

### Exclusions and weak spots (not hidden)
- `cmd/lab/service.go` (17 %): service lifecycle, browser launch and autostart need a real WSL session and systemd. They are covered by `tests/startup.sh` (24 checks) which is not instrumented, so the percentage understates them. Counting `cmd/lab` out, the backend is at 91.4 %.
- `cmd/lab/main.go` (73 %): interactive paths (editor launch, `lab update`, terminal rendering) are exercised manually or by the UI suite.
- `verify.go` (77 %): the unsandboxed fallback and benchmark probes.
- No assertion-free tests are counted: fuzz targets assert properties (paths stay inside the notes directory, the scanner never misses a token, restore never corrupts, the allowlist never admits a path, `Select` never returns a production transport by accident, the profile markers preserve outside text).

## Native harness validation
Reference solutions (written in the language each project teaches) were run once, outside the workspace, to prove each harness: toolsmith (C) 226 checks, memlab (C) 9/9, minish (C) 7/7, netcore (C, epoll) 6/6, threadforge (C, ThreadSanitizer) 5/5, sysscope (Rust, clippy clean) 5/5. Starters fail meaningfully. The references were deleted and are not published. KernelLab full-score grading is not demonstrated (see `docs/LIMITATIONS.md`).

## Reproduce
```
cd ~/systems-lab/dashboard && go vet ./... && go test -race ./tests
~/systems-lab/tests/run-isolated.sh ~/systems-lab/tests/e2e.sh
~/systems-lab/tests/startup.sh
python3 ~/systems-lab/tests/ui_test.py
~/systems-lab/tests/coverage.sh --no-ui
```
