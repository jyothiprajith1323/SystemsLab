# Known limitations (v1.0.0)

These are stated plainly so nothing is assumed to be proven that is not.

## Verification
- **KernelLab full-score grading is not demonstrated against real xv6.** The grading wrapper (`projects/kernellab/tests/grade.sh`) was verified with synthetic grader output (full, partial, 0/0, missing score line, timeout, tampered `gradelib.py`) and the real xv6 graders were run on untouched starters inside the sandbox (they fail as they should: for example 0/45 for syscall, 19/95 for traps). A full-score run needs a complete solution, which this project deliberately does not contain. Expect the first learner who finishes a lab to be the first real proof.
- The upstream `util`, `mmap` and `net` labs are not part of the curriculum and their grading was not verified.
- The `lock` lab's untouched starter run takes about 11 minutes under the sandbox; the grading time limits are set to 20 minutes per lab and 25 minutes overall.
- Native reference solutions were used once, outside the workspace, to prove that each automated harness accepts a correct solution and rejects a wrong one (toolsmith, memlab, minish, netcore, threadforge in C; sysscope in Rust). They were deleted afterwards and are not published. MemLab and ThreadForge were validated before the sandbox existed; afterwards ThreadSanitizer (under `setarch -R`), AddressSanitizer and Valgrind were proven to work inside the sandbox with small purpose-written programs, but the two complete references were not re-run there.
- ThreadSanitizer on this WSL kernel is unreliable with address-space randomization on (it fails on the host too); run it under `setarch $(uname -m) -R` as the ThreadForge Makefile does.
- The install instructions in `docs/SETUP.md` describe the lab as built on the owner's machine; they cannot be followed from this public repository alone because the dashboard source is not published.
- Knowledge-check questions are open prompts with no answer key; they are self-assessed with a written answer. Self-assessed progress is counted separately from automatically verified progress.
- Chapter and section citations were checked against the official tables of contents available at the time. Editions change numbering; `lab doctor --links` checks reachability, not correctness.

## Resources
- OSDev Wiki blocks scripted access with a Cloudflare challenge; it works in a browser and is marked "browser only".
- The Intel SDM landing page returns 403 to scripts; the library points at the official PDF on Intel's CDN.
- External sites can change or disappear; `lab doctor --links` shows the current state.

## Platform
- WSL2 only (Ubuntu 24.04), tested on one machine. Other distributions and native Linux are untested.
- `perf` and `bpftrace` are limited by the WSL kernel and unprivileged access; some observability exercises need `sudo` or fall back to `strace`/`/proc`.
- Because the Windows PATH is not imported, `code` (VS Code) is not on the PATH inside this distro; use the Windows side or an absolute path.
- gdb attaches to children only (`ptrace_scope=1`) unless you lower it.
- The sandbox is a container boundary, not a virtual machine (see `docs/SECURITY.md`).
- Windows PATH import is disabled for this distro only (`/etc/wsl.conf`, backup next to it). Windows programs need `.exe` names and the three imported directories (`System32`, PowerShell, `Windows`).

## Publication
- The dashboard and `lab` source code is **not** published in this repository: the publication scanner blocks the files that contain its own test strings and Windows interop paths, and it is not weakened to allow them. The public repository carries curriculum, validators, progress, documentation and release notes. Publishing source later is a deliberate allowlist change.
- GitHub may serve cached copies of the progress images for a short time after an update.
- The CI workflow is an example file because the stored token lacks the `workflow` scope.
