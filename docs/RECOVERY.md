# Recovery

## Progress
- `lab backup` writes a timestamped snapshot to `backups/`. `lab restore <file>` restores one (the current state is snapshotted first).
- A corrupted `state.json` is quarantined automatically and the previous good copy is restored on the next command.
- `lab export` writes a plain JSON export.

## Undo configuration changes
- Zsh: delete the block between `# >>> systems-lab managed block ... >>>` and `# <<< systems-lab managed block <<<` in `~/.zshrc`, and the one `skip_global_compinit=1` line marked `systems-lab` in `~/.zshenv`.
- Service: `systemctl --user disable --now systems-lab.service`.
- The workspace is plain files under `~/systems-lab`; deleting it removes everything the lab created except `~/.local/bin/lab` and the shell block.

## Restore the Windows PATH import (this distro only)
`sudo cp /etc/wsl.conf.bak-before-systemslab-perf /etc/wsl.conf`, then `wsl --terminate SystemsLab` from Windows.

## Remove the profile section
Delete the two lines `<!-- systems-lab:start -->` and `<!-- systems-lab:end -->` and everything between them in your profile README. Automatic profile updates then stop with a message (they never re-insert the block); `lab admin install-profile --yes` adds it again.

## Sync problems
`lab sync` reports why it stopped. A secret-scan block lists the file and pattern; fix the file and sync again. Offline: nothing is lost, the queue retries. A diverged remote is merged without force; a refused merge stops and leaves the remote untouched.

## Rebuild the binary
`cd ~/systems-lab/dashboard && make test && make install` (or `lab update`).

## Reset the learning state
Restore an empty-state backup, or move `state/state.json` aside. The lab recreates a zero-progress state. Nothing outside `state/` is affected.
