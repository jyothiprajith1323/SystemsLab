# Toolsmith: your own coreutils

Re-implement six classic tools in C, byte-for-byte compatible with the GNU versions for the behaviour specified here.
Build them from system calls and `stdio` only. This project exercises file I/O, buffering, error handling and
careful edge cases: empty files, missing newlines, NUL bytes, huge files, pipes and bad arguments.

| Tool | Specification (compared against the system tool) |
|---|---|
| `mywc [-l] [-w] [-c] [FILE...]` | lines, words, bytes. No flags = all three. Reads stdin with no FILE. A `total` line for 2+ files. Whitespace in the output is normalised before comparison, so you do not need GNU's column padding. A word is a maximal run of non-whitespace (C locale). |
| `mycat [FILE...]` | concatenate. `-` or no FILE means stdin. A missing file prints `mycat: NAME: reason` to stderr, the remaining files are still processed, and the exit status is non-zero. |
| `myhead [-n N] [FILE...]` | first N lines (default 10). With 2+ files print GNU-style headers `==> name <==` separated by a blank line. |
| `mytail [-n N] [FILE...]` | last N lines (default 10). Must work on pipes (non-seekable). Same header rules. |
| `mycp SRC DST` | copy a regular file. DST may be a directory. Preserves the permission bits. Refuses to copy a file onto itself. Never truncates DST if SRC cannot be opened. Non-zero status plus a message on error. |
| `myod FILE` | identical to `od -Ax -tx1 -v FILE` (also reads stdin). |

## Milestones (make targets)
`test-mywc`, `test-mycat`, `test-headtail`, `test-mycp`, `test-myod`, and finally `test-sanitize`: all of the above rebuilt with
AddressSanitizer + UndefinedBehaviorSanitizer and run again with zero reports.

## Build and test
```sh
make mywc && ./mywc -l README.md      # build one tool
make test-mywc                         # differential test against /usr/bin/wc
make test                              # everything
```
Start from `src/*.c` (stubs that fail). Compile flags: `-std=c11 -Wall -Wextra -Werror`.

## Acceptance criteria
- Every `make test-*` target passes on a clean checkout, and `make test-sanitize` reports nothing.
- No fixed-size buffers that a long line can overflow; handle lines longer than any buffer you choose.
- Correct handling of `read`/`write` short counts and `EINTR`.
- Errors go to stderr with the tool name; exit status 0 only if everything succeeded.

## House rules
- **Write this yourself.** These projects are the exercises. Do not paste in generated solutions, and do not copy a reference implementation. Reading man pages, specs and documentation is the point.
- The tests are deliberately strict and are the definition of done. A failing target tells you what to fix; it never changes your progress.
- Progress is recorded only when `lab verify <mission>` (or the dashboard) runs the target and it passes.
- Solutions are private by default. Nothing under `src/` is published unless you explicitly decide to.
