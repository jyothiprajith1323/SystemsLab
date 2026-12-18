# KernelLab: xv6 on RISC-V

Work through the real MIT 6.1810 (Operating System Engineering) labs on xv6-riscv, running in QEMU.
Course pages and lab list (verified against the course site): <https://pdos.csail.mit.edu/6.1810/2025/schedule.html>.
Labs used here: **syscall, pgtbl, traps, cow, lock, fs** (the course also has util, net and mmap; they are optional and not milestones).

## Setup (one time)
```sh
make setup      # clones git://g.csail.mit.edu/xv6-labs-2025 (the course's lab repo, one branch per lab) into ./xv6-labs
make boot       # builds upstream xv6 and boots it in QEMU headlessly: the first milestone
```
`make setup` is idempotent and never overwrites your work. xv6 and the lab handouts are MIT's. They are cloned, not redistributed,
and **the `xv6-labs/` directory is git-ignored and never published**: lab solutions must stay private under course policy.

## Milestones (make targets)
| Target | What it does |
|---|---|
| `boot` | Builds xv6, boots it in QEMU, runs `echo kernellab-ok` in its shell and checks the output. No code from you. It proves the toolchain works. |
| `grade-syscall` | Checks out branch `syscall`, runs the course's own `make grade`. You implement `trace` and `sysinfo`. |
| `grade-pgtbl` | Branch `pgtbl`: page-table lab. |
| `grade-traps` | Branch `traps`: RISC-V assembly, backtrace and alarm. |
| `grade-cow` | Branch `cow`: copy-on-write fork. |
| `grade-lock` | Branch `lock`: per-CPU allocator lists and a buffer cache with fine-grained locks. |
| `grade-fs` | Branch `fs`: large files and symbolic links. |

Each grade target switches the lab checkout to its branch (refusing if you have uncommitted changes), runs the course's grader, and passes only if
the grader reports full marks. Keep your work for each lab on a local branch off the lab branch (for example `git switch -c my-syscall syscall`);
`make grade-syscall` will use `my-syscall` automatically if it exists.

## Debugging
`make gdb` starts QEMU paused with a gdbstub, then attach with `gdb-multiarch` (setup instructions are in `LABS.md`).
Read `LABS.md` for the suggested order, time-boxing advice and per-lab notes.

## House rules
- **Write this yourself.** These projects are the exercises. Do not paste in generated solutions, and do not copy a reference implementation. Reading man pages, specs and documentation is the point.
- The tests are deliberately strict and are the definition of done. A failing target tells you what to fix; it never changes your progress.
- Progress is recorded only when `lab verify <mission>` (or the dashboard) runs the target and it passes.
- Solutions are private by default. Nothing under `src/` is published unless you explicitly decide to.
