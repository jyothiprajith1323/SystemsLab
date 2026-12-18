# MemLab: data structures and an allocator, from scratch

Build the foundational structures in C with explicit memory management, then write your own general-purpose allocator.
**Every internal allocation must go through `ml_alloc` / `ml_realloc` / `ml_free`** (provided in `include/mlmem.h`). That wrapper counts live
blocks and can inject failures, which is how the tests prove you have no leaks and that you survive `malloc` failing.
The allocator milestone is the exception: it implements `mm_malloc` and friends on top of `sbrk`/`mmap` (not libc `malloc`).

| Milestone | Header | Summary |
|---|---|---|
| `dynarray` | `dynarray.h` | growable array of fixed-size elements: push, pop, at, insert, remove |
| `strbuilder` | `strbuilder.h` | growable NUL-terminated string with `sb_appendf` |
| `list` | `list.h` | doubly linked list of `void *` with an optional destructor |
| `hashtable` | `hashtable.h` | string keys (copied), automatic resize, deletion |
| `ringbuf` | `ringbuf.h` | byte ring buffer with partial reads/writes and wrap-around |
| `arena` | `arena.h` | bump allocator over chunks, aligned allocation, reset |
| `allocator` | `allocator.h` | `mm_malloc/free/realloc/calloc`, 16-byte alignment, coalescing, `mm_check()` |
| `failinject` | all above | every structure survives `ml_fail_after(n)` for all n: no crash, no leak, state intact |
| `sanitize` | all above | all tests again under ASan + UBSan with zero reports |
| `report` | | a measured benchmark and fragmentation report in `benchmarks/memlab-report.md` |

Read each header: the contract (return values, ownership, what happens on failure) is written there and is what the tests check.

```sh
make test-dynarray      # builds tests/dynarray.c with src/*.c and runs it
make test               # everything except the report
```

## The report (milestone `report`)
Measure, do not assert. Compare your allocator with glibc `malloc` on at least two workloads (e.g. many small blocks; mixed sizes with random frees),
using `hyperfine` or `perf stat` for time and `mm_stats()` for peak heap and fragmentation. Include the machine, the compiler flags, the numbers with
variance, and one thing that surprised you. The mission checks that the file exists and is not the template, not that your allocator is fast.

## House rules
- **Write this yourself.** These projects are the exercises. Do not paste in generated solutions or copy a reference implementation.
- The tests are strict and are the definition of done. A failing target never changes your progress; only a passing `lab verify` does.
- Solutions are private by default. Nothing under `src/` is published unless you decide to.
