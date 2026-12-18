# ThreadForge: concurrency primitives and a worker pool

Build a correct, fast concurrent core in C with POSIX threads, mutexes and condition variables: a bounded blocking queue, a thread pool with graceful
shutdown, and a parallel file-processing tool built on top. Prove it with ThreadSanitizer. The API and its exact semantics are in `include/tf.h`.

| Milestone | What it checks |
|---|---|
| `queue` | FIFO order, blocking when full/empty, timeouts, `close` wakes everyone, 4 producers x 4 consumers transfer every item exactly once |
| `pool` | every job runs exactly once, exactly the requested number of threads exist, concurrent submitters |
| `shutdown` | shutdown drains all queued work, rejects new work, is idempotent, joins every thread (no thread leaks), no deadlock with a full queue |
| `fileproc` | `tf_count_dir` gives the same totals with 1 or 8 threads and matches an independent sequential count |
| `tsan` | all of the above built with `-fsanitize=thread`: zero data races, zero deadlock reports |
| `scaling` | a measured scaling report in `benchmarks/threadforge-scaling.md` |

```sh
make test-queue      # builds tests/queue.c + src/*.c
make test-tsan       # everything under ThreadSanitizer
```
**ThreadSanitizer on this WSL kernel:** TSan aborts with "unexpected memory mapping" because of address-space randomisation, so `make test-tsan`
runs the tests under `setarch $(uname -m) -R`. That is an environment limitation, documented in `docs/TROUBLESHOOTING.md`, not a flaw in your code.

## The scaling report
Run the file-processing workload with 1, 2, 4, 8 threads on a tree large enough to take seconds. Report wall time (several runs, with variance), speedup and
efficiency, and explain where it stops scaling (Amdahl, lock contention, disk or cache effects). Measure, do not guess.

## House rules
- **Write this yourself.** These projects are the exercises. Do not paste in generated solutions or copy a reference implementation.
- The tests are strict and are the definition of done. A failing target never changes your progress; only a passing `lab verify` does.
- Solutions are private by default. Nothing under `src/` is published unless you decide to.
