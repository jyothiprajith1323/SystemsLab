# Curriculum

Eight phases, 63 core modules (plus 8 optional), 255 missions, 77 competencies, 14 challenges, 63 resources, 7 projects. The source is Python in `scripts/curriculum-src/`; `build.py <outdir>` generates the JSON and `scripts/validate_curriculum.py` checks schema, references and prerequisite cycles.

A module is unlocked when all its prerequisites are complete. Missions inside a module have their own order (theory, practice, quiz, project milestones).

## Projects
| Project | Language | Milestones |
|---|---|---|
| toolsmith | C | mywc, mycat, myhead/mytail, mycp, myod, sanitizers |
| minish | C | exec, redirect, pipeline, background, signals, job control, leak check |
| kernellab | xv6-riscv | boot, then labs: syscall, pgtbl, traps, cow, lock, fs (MIT 6.1810) |
| memlab | C | dynarray, strbuilder, list, hashtable, ringbuf, arena, allocator, failure injection, sanitizers |
| threadforge | C | queue, pool, shutdown, fileproc, ThreadSanitizer |
| netcore | C | accept, parse, static, keepalive, slow, exhaust, benchmark report |
| sysscope | Rust | procparse, cpumem, proctree, fdscan, sockets, validation report |

xv6 has no scheduling lab in the current 6.1810 course; KernelLab does not claim one.

## Changing the curriculum
Edit the source files, run `build.py`, run the validator, then run the Go tests and `tests/e2e.sh`. Mission ids are referenced by progress events; renaming one orphans its history, so prefer adding.
