# Setup

SYSTEMS.LAB lives in a dedicated WSL2 distro named `SystemsLab` (Ubuntu 24.04). Every Windows-side command names it explicitly with `-d SystemsLab`.
Other distros and global WSL settings are never touched, and the default distro is unchanged.

## What was installed and where
- Toolchain: gcc/g++/clang, make/cmake/ninja, gdb, valgrind, strace/ltrace, perf (where the kernel allows), Rust via rustup (user-local), Go, Python 3, QEMU, a RISC-V cross compiler, hyperfine, ripgrep, fd, fzf, bat, jq, Neovim, tmux, zsh, GitHub CLI.
- `lab` binary: `~/.local/bin/lab` (built from `dashboard/` with `make install`).
- Zsh integration: a single managed block in `~/.zshrc` plus one line in `~/.zshenv`. See RECOVERY for how to remove them.
- User service: `~/.config/systemd/user/systems-lab.service` (the dashboard).

## Re-running setup
`scripts/setup-configs.sh` is idempotent: it replaces its own marked block instead of appending. Run it twice and you still get one block.
`lab doctor` reports which tracked tools are present (38 are tracked).

## Windows side
No Windows software is installed. The browser opens through the Windows default handler. No startup task launches SystemsLab at boot.
The dashboard is reached at http://127.0.0.1:8787 (WSL mirrored networking makes WSL loopback reachable from Windows; use the IP, not `localhost`, which can stall on IPv6).

## Shell startup performance
`/etc/wsl.conf` in this distro sets `[interop] appendWindowsPath=false` (the previous file is saved as `/etc/wsl.conf.bak-before-systemslab-perf`). Without it every failed command lookup walks about 35 slow Windows directories. `~/.zshrc` re-adds only `System32`, the PowerShell directory and `C:\Windows`, so `clip.exe`, `powershell.exe` and `explorer.exe` still resolve in zsh; interop itself stays enabled and the browser launcher uses an absolute path. Other distros and Windows settings are untouched. Scripts that run outside zsh must use absolute paths (under the Windows drive mount) for Windows programs.
