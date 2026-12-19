# Curriculum review (human pass)

`docs/CURRICULUM_AUDIT.md` is generated and proves structure. This page records what was read and judged by hand, what was changed because of it, and what was not checked.

## What was read
- All 71 modules' titles, first objectives, prerequisites and difficulty, in order, for progression and distinctness (the full objective lists of the flagged modules were read in full).
- All 213 knowledge-check questions (3 per module, including the 24 of the optional branches).
- The required resources of every module with their chapter or section locators.
- Chapter citations against the official tables of contents of Dive Into Systems, CS:APP, Beej's guides, Drepper, OSTEP and the Rust book (about 38 corrections, see `CHANGELOG.md`).

## Findings and changes
| Area | Finding | Action |
|---|---|---|
| Competency wording | 11 competency titles in 10 modules were abstract ("Locking discipline", "Core C fluency") and could not be checked against the module text | Rewritten as concrete, checkable skills |
| Difficulty | P08.M08 (interview preparation) was rated 3 but depends on P08.M06 (rated 5) | Rated 4 |
| Exercises | 7 optional modules had one exercise | A second exercise added to each (a task, never a solution) |
| Resource relevance | P02.M08 (fuzzing) pointed only at the AddressSanitizer "pairing" note | Added the official libFuzzer documentation as a required resource |
| Resource relevance | P05.M05 (network security) said "search RFC Editor" | Points at RFC 8446 with named sections |
| Resource relevance | P08.M05 (secure systems) had man pages only | Added the OWASP Cheat Sheet Series as a required resource |
| Resource relevance | O03 (networking branch) said "Relevant RFCs" | Points at RFC 1035 sections for the DNS exercise |
| Citations | Dive Into Systems has no networking chapter; Rust book Ch.17 is async (trait objects are 18.2); SDM memory ordering is Vol.3A section 11.2; OSTEP Ch.26 and Ch.32 titles | Corrected |

## Knowledge checks
No factual errors were found in the 213 questions. They are open prompts with no answer key: the learner writes an answer (at least 20 characters) that is recorded as self-assessed evidence. The lab does not grade the content of those answers, and says so.

## Exercise feasibility
Automated projects (Toolsmith, MemLab, MiniSH, ThreadForge, NetCore, SysScope) were proven feasible by running native reference solutions once, outside the workspace, through their harnesses; Toolsmith, MiniSH, NetCore and SysScope were run under the sandbox, MemLab and ThreadForge before the sandbox existed. Afterwards the sanitizer and Valgrind tooling those two rely on was proven to work inside the sandbox (`tests/sanitizer_test.go`), but the two complete references were not re-run there. KernelLab exercises use the course's own graders; the untouched starters were run for six labs (syscall, pgtbl, traps, cow, lock, fs) and fail as expected. A full-score KernelLab run was not performed. Other exercises are self-assessed and were judged for scope by reading, not by solving them.

## Upstream labs not used
The upstream xv6 repository also has `util`, `mmap` and `net` labs. The curriculum does not use them and their grading contracts were not run or verified.

## Known gaps
- O08 (systems security branch) has questions about gadgets and responsible disclosure but no required resource that covers them; a suitable free source should be added before that branch is assigned.

## Not checked
- Whether each external page still says what the locator promises after future edits.
- Difficulty ratings are judgement, not measurement; no learner has taken the curriculum yet.
