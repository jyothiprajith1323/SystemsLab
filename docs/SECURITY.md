# Security

- Dashboard binds to 127.0.0.1 only; Host and Origin are validated; writes need a per-process token header (CSRF); bodies are JSON-only and capped at 1 MB.
- Content Security Policy: `default-src 'self'`, no inline script or style, no external requests. Verified in the UI test (zero external requests).
- No endpoint executes arbitrary shell. Verification runs a fixed allowlist of `make` targets inside project directories, with timeouts.
- Notes and user text are rendered as text (no `innerHTML`); an XSS payload test renders inert.
- Secrets: sync runs a scanner and blocks on a finding. Tokens are never stored by the lab.
- The state file is mode 0600.

## Known limits
- Challenge and project code runs as your user with network access. It is your own code, but a buggy test can still delete files in its working directory. Keep experiments inside the workspace.
- `ptrace_scope=1`: gdb attaches to children only, unless you lower it with sudo.
- Other local users on this machine could connect to the loopback port; the CSRF token and Host checks protect against browsers, not against a hostile local process.
