# MiniSH: a Unix shell

Build an interactive shell in C using `fork`, `execvp`, `waitpid`, `pipe`, `dup2`, `setpgid`, `tcsetpgrp` and signals.
Prompt is exactly `minish$ ` (the tests synchronise on it).

## Required behaviour
**Commands.** Whitespace-separated words, single quotes (literal) and double quotes (spaces kept). Empty lines do nothing.
Command not found: print `minish: NAME: command not found` to stderr, status 127. `echo $?` prints the last status (the only expansion required).
Builtins: `cd [DIR]`, `pwd`, `exit [N]`, `jobs`, `fg [%N]`, `bg [%N]`. End of input (Ctrl-D) exits with status 0.

**Redirection.** `< file`, `> file`, `>> file`, `2> file`. A failing redirection prints an error, runs nothing, and the shell survives.

**Pipelines.** `a | b | c` with any number of stages. A pipeline's status is its last command's. No deadlocks on large data, `yes | head` terminates.

**Background and job control.** `cmd &` returns the prompt immediately and prints `[N] PID`. Finished jobs are reaped (no zombies) and reported as
`[N]+ Done  cmd`. Ctrl-C interrupts only the foreground job, never the shell. Ctrl-Z stops the foreground job (`[N]+ Stopped  cmd`), `jobs` lists
jobs, `bg` resumes one in the background and `fg` brings it forward. Each pipeline runs in its own process group and gets the terminal while in the foreground.

**Hygiene.** No file descriptor leaks (children see only 0, 1, 2), no zombie processes, no orphaned pipe ends.

## Milestones (make targets)
`test-exec`, `test-redirect`, `test-pipeline`, `test-background`, `test-signals`, `test-jobcontrol`, `test-leaks`.

```sh
make            # builds ./minish from src/minish.c (add more files to SRCS in the Makefile)
make test-exec  # runs the pty-based harness for that milestone
```
The harness drives your shell through a real pseudo-terminal, so Ctrl-C and Ctrl-Z behave exactly as in a terminal.

## House rules
- **Write this yourself.** These projects are the exercises. Do not paste in generated solutions, and do not copy a reference implementation. Reading man pages, specs and documentation is the point.
- The tests are deliberately strict and are the definition of done. A failing target tells you what to fix; it never changes your progress.
- Progress is recorded only when `lab verify <mission>` (or the dashboard) runs the target and it passes.
- Solutions are private by default. Nothing under `src/` is published unless you explicitly decide to.
