# SysScope: a /proc inspector in Rust

Write a small system inspector in **safe Rust (standard library only; no external crates, so it builds offline)**. SysScope reads the Linux
`/proc` filesystem and reports processes, CPU, memory, process trees, open file descriptors and sockets. It must be robust: `/proc` is a live,
racy, text-based interface, and processes vanish while you read them.

All reads go through a configurable root so the tests can feed it fixtures: `sysscope [--proc-root DIR] COMMAND` (default `/proc`).

| Command | Output |
|---|---|
| `procs` | one JSON object per line per process: `{"pid":N,"ppid":N,"comm":"...","state":"S","rss_kb":N,"threads":N,"utime":N,"stime":N}`. `comm` comes from `/proc/PID/stat` (between the **first** `(` and the **last** `)`: names may contain spaces and parentheses). `rss_kb` is `VmRSS` from `status` (0 for kernel threads). `utime`/`stime` in clock ticks. A process that vanishes or is unreadable is skipped silently. |
| `cpu` | `{"user":N,"nice":N,"system":N,"idle":N,"iowait":N,"irq":N,"softirq":N,"steal":N}` from the aggregate `cpu` line of `/proc/stat` (jiffies). `cpu --interval MS` samples twice and prints `{"usage_percent":X}` (0 to 100, busy over total). |
| `mem` | `{"total_kb","free_kb","available_kb","buffers_kb","cached_kb","swap_total_kb","swap_free_kb"}` from `/proc/meminfo`. |
| `tree [PID]` | the process tree rooted at PID (default 1), children sorted by pid, one `PID COMM` line per process, indented two spaces per level. |
| `fds PID` | one JSON object per line per open fd: `{"fd":N,"kind":"file|dir|pipe|socket|anon|other","target":"..."}`. `kind` comes from the link target (`pipe:[..]`, `socket:[..]`, `anon_inode:..`) or from `stat` of the target (directory or file). Permission denied: print a message to stderr, exit status 1, **never panic**. |
| `sockets` | one JSON object per line: `{"proto":"tcp|udp|unix","local":"127.0.0.1:8080","remote":"...","state":"LISTEN","pid":N or null}` from `net/tcp`, `net/udp`, `net/unix`. IPv4 addresses and ports in `/proc/net/tcp` are hexadecimal and the address is little-endian. `pid` is the owner found by matching the socket inode against `/proc/PID/fd/*` links (`socket:[inode]`). |

TCP states: 01 ESTABLISHED, 02 SYN_SENT, 03 SYN_RECV, 04 FIN_WAIT1, 05 FIN_WAIT2, 06 TIME_WAIT, 07 CLOSE, 08 CLOSE_WAIT, 09 LAST_ACK, 0A LISTEN, 0B CLOSING.

## Milestones (make targets)
`test-procparse`, `test-cpumem`, `test-proctree`, `test-fdscan`, `test-sockets`, and `validate`: a written report comparing your output with `ps`, `free`,
`ss` and `lsof` on the live machine, in `benchmarks/sysscope-validate.md`: what matches exactly, what differs and why (sampling skew, races, units).

```sh
make build           # cargo build --release --offline
make test-procparse  # builds, then runs the fixture + live tests
```
Edit `src/main.rs`; split into modules as it grows. Run `cargo clippy` and `cargo fmt` as you go.

## House rules
- **Write this yourself.** These projects are the exercises. Do not paste in generated solutions or copy a reference implementation.
- The tests are strict and are the definition of done. A failing target never changes your progress; only a passing `lab verify` does.
- Solutions are private by default. Nothing under `src/` is published unless you decide to.
