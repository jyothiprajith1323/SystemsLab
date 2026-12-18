# NetCore: an HTTP/1.1 static file server

Write a single-process, event-driven web server in C using non-blocking sockets and `epoll`. No threads are required (and none help here): the point is
to understand readiness notification, partial reads and writes, buffering, timeouts, and what a hostile or slow client can do to a server.

```
./netcore PORT DOCROOT          listen on 127.0.0.1:PORT, serve files below DOCROOT
env NETCORE_IDLE_TIMEOUT=N      seconds a keep-alive connection may sit idle before the server closes it (default 10)
env NETCORE_HEADER_TIMEOUT=N    seconds a client may take to deliver a complete request head (default 10)
```
Bind to `127.0.0.1` only. Set `SO_REUSEADDR`. Ignore `SIGPIPE`.

## Behaviour
**Parsing (incremental).** The request head may arrive in any number of pieces, including one byte at a time. Header names are case-insensitive.
`HTTP/1.1` requires `Host` (else 400). A head larger than 16 KiB gets 431 (or 400) and the connection is closed. Garbage gets 400 and a close.
Methods: `GET` and `HEAD` only. Anything else gets 405 (or 501) and any request body is consumed so the connection stays in sync.
Percent-decode the path (`%2e` is `.`), ignore the query string.

**Static files.** `GET /` serves `index.html`. `Content-Type` by extension: `.html` text/html, `.css` text/css, `.txt` text/plain, anything else application/octet-stream.
Always send `Content-Length`. Missing files get 404 with a non-empty body. `HEAD` sends the same headers as `GET` and no body.
A directory without a trailing slash gets a 301 to the slash form; with a slash it serves its `index.html` or else 403/404.
**Never serve anything outside DOCROOT**: `..`, encoded dots, double encoding and symlinks that escape must all fail (400/403/404).
Large files (megabytes) must stream correctly when the socket would block (`EAGAIN`) and must not block other clients.

**Connections.** HTTP/1.1 is keep-alive by default; `Connection: close` closes after the response. HTTP/1.0 closes unless `Connection: keep-alive`.
Pipelined requests (several in one packet) are answered in order. Idle and slow clients are timed out.

**Robustness.** Hundreds of slow or idle connections must not delay a normal request. Running out of file descriptors (`EMFILE`) must never crash
or spin the server; it recovers when connections close. No file descriptor leaks.

## Milestones (make targets)
`test-accept`, `test-parse`, `test-static`, `test-keepalive`, `test-slow`, `test-exhaust`, and the `report` milestone: a measured throughput/latency
report in `benchmarks/netcore-report.md` (use `wrk`, `ab` or your own load generator; state the machine, concurrency, file sizes, and variance).

```sh
make                 # builds ./netcore from src/*.c
make test-accept     # drives the server over real sockets
```

## House rules
- **Write this yourself.** These projects are the exercises. Do not paste in generated solutions or copy a reference implementation.
- The tests are strict and are the definition of done. A failing target never changes your progress; only a passing `lab verify` does.
- Solutions are private by default. Nothing under `src/` is published unless you decide to.
