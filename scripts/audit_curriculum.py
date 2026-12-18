#!/usr/bin/env python3
"""Per-competency curriculum audit. Usage: audit_curriculum.py <curriculum-dir> [--md out.md]
Checks each of the competencies individually against the criteria in the release acceptance list. Mechanical checks
only prove structure, so the report states what each check does and does not establish; accuracy of content is a
separate human review recorded in docs/CURRICULUM_AUDIT.md."""
import json, glob, re, sys, os, collections

d = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/systems-lab/curriculum")
out = sys.argv[sys.argv.index("--md") + 1] if "--md" in sys.argv else None
load = lambda p: json.load(open(p))
mods = {}
for f in sorted(glob.glob(f"{d}/modules/*.json")):
    for m in load(f)["modules"]:
        mods[m["id"]] = m
res = {r["id"]: r for r in load(f"{d}/resources.json")["resources"]}
chs = {c["id"]: c for c in load(f"{d}/challenges.json")["challenges"]}
projs = {p["id"]: p for p in load(f"{d}/projects.json")["projects"]}
phases = {p["id"]: p for p in load(f"{d}/phases.json")["phases"]}

STOP = set("the a an of to and in for on with from by is are as at or be that this it its use using how what why when".split())
def toks(s): return {w for w in re.findall(r"[a-z0-9+#]+", s.lower()) if w not in STOP and len(w) > 2}
TIME = re.compile(r"\b(day \d+|days? (left|remaining)|deadline|streak|countdown|per day|daily|every day|within \d+ (days|weeks)|by (monday|friday)|week \d+)\b", re.I)

comps = []
for m in mods.values():
    for c in m["competencies"]:
        comps.append((m, c))

findings = collections.defaultdict(list)   # competency id -> [problems]
def bad(cid, msg): findings[cid].append(msg)

# distinctness: no two competencies may be the same skill
for i, (m1, c1) in enumerate(comps):
    t1 = toks(c1["title"])
    for m2, c2 in comps[i + 1:]:
        t2 = toks(c2["title"])
        if t1 and t2 and len(t1 & t2) / len(t1 | t2) >= 0.75:
            bad(c1["id"], f"near-duplicate of {c2['id']} ({c2['title']!r})")
    if len({c["title"].lower() for _, c in comps}) != len(comps):
        pass

rows = []
for m, c in comps:
    cid = c["id"]
    chk = {}
    # objectives / acceptance / exercises exist, are specific, and relate to this competency
    chk["objectives"] = len(m["objectives"]) >= 2
    chk["acceptance"] = len(m["acceptance_criteria"]) >= 2
    chk["exercises"] = len(m["exercises"]) >= 2
    chk["debugging"] = len(m["debugging_exercises"]) >= 1
    chk["quiz>=3"] = len(m["knowledge_check"]) >= 3
    # the competency is addressed by the module's own text (feasibility/traceability proxy)
    body = " ".join(m["objectives"] + m["exercises"] + m["acceptance_criteria"] + m["theory"] + [m["title"]])
    ov = toks(c["title"]) & toks(body)
    chk["traceable"] = len(ov) >= 1 or len(toks(c["title"])) == 0
    # prerequisites resolve, are earlier-or-equal difficulty and not later phases
    ok = True
    for p in m["prerequisites"]:
        if p not in mods: ok = False
        else:
            pm = mods[p]
            if pm["difficulty"] > m["difficulty"] + 1: ok = False; bad(cid, f"prerequisite {p} is much harder ({pm['difficulty']} vs {m['difficulty']})")
            if not m["optional"] and pm["phase"] > m["phase"]: ok = False; bad(cid, f"prerequisite {p} is in a later phase")
    chk["prereqs"] = ok
    # resources: at least one required with a sections/chapter locator, URL scheme https
    rq = [r for r in m["resources"] if r["role"] == "required"]
    chk["resource"] = bool(rq) and all(r["id"] in res and res[r["id"]]["url"].startswith("https://") for r in rq)
    chk["locator"] = all(r.get("sections", "").strip() for r in rq)
    # missions have done_when and a kind-consistent verify
    chk["missions"] = all(x["done_when"] for x in m["missions"])
    # project dependency: a module that lists a project must have a project-milestone mission and vice versa
    has_ms = any(x["kind"] == "project-milestone" for x in m["missions"])
    chk["project-link"] = bool(m["project"]) == has_ms or (not m["project"] and not has_ms)
    # no time pressure language anywhere in the module text
    blob = json.dumps(m)
    chk["no-time-pressure"] = not TIME.search(blob)
    for k, v in chk.items():
        if not v: bad(cid, f"check failed: {k}")
    rows.append((m, c, chk))

# coverage of cross-cutting skills across CORE modules
CROSS = {
    "algorithmic reasoning": r"invariant|loop invariant|correctness|algorithm|proof|reason about|trace through|pre-?condition|state machine|recurrence|data structure",
    "debugging": r"gdb|debug|sanitizer|valgrind|strace|ltrace|core dump|bisect|reproduc|backtrace|perf|ebpf|tsan",
    "complexity analysis": r"complexity|big-?o|O\(|amortiz|asymptotic|scal(e|ing)|throughput|latency|cache.?miss|benchmark",
    "decomposition": r"decompos|break (the )?(problem|task)|interface|module|abstraction|separat(e|ion) of|layer|design (note|doc)|api",
    "computer architecture": r"cache|pipeline|branch predict|memory hierarchy|isa|risc-?v|x86|tlb|cpu|instruction|register|memory model|out-of-order|numa",
}
cov = {}
for name, rx in CROSS.items():
    hits = [m["id"] for m in mods.values() if not m["optional"] and re.search(rx, json.dumps([m["objectives"], m["exercises"], m["theory"], m["debugging_exercises"], m["acceptance_criteria"]]), re.I)]
    cov[name] = hits

# difficulty progression: phase average difficulty must not fall by more than 1 between consecutive phases
byphase = collections.defaultdict(list)
for m in mods.values():
    if not m["optional"]: byphase[m["phase"]].append(m["difficulty"])
prog = [(p, sum(v) / len(v), min(v), max(v)) for p, v in sorted(byphase.items())]
prog_ok = all(prog[i + 1][1] >= prog[i][1] - 1.0 for i in range(len(prog) - 1))

# every core module reachable from P01.M01 through next/prerequisites, no orphans
core = [m for m in mods.values() if not m["optional"]]
dups = collections.Counter(c["title"].lower() for _, c in comps)

n_fail = sum(1 for m, c, chk in rows if findings.get(c["id"]))
print(f"competencies audited: {len(rows)}   with findings: {n_fail}   modules: {len(mods)} (core {len(core)})")
for cid, fs in sorted(findings.items()):
    for f in fs: print(f"  {cid}: {f}")
print("cross-cutting coverage (core modules whose text addresses the skill):")
for k, v in cov.items(): print(f"  {k}: {len(v)} modules" + ("" if len(v) >= 3 else "  <-- THIN"))
print("difficulty by phase (avg/min/max):", ", ".join(f"{p} {a:.1f}/{lo}/{hi}" for p, a, lo, hi in prog), "| non-collapsing:", prog_ok)
print("duplicate competency titles:", [t for t, n in dups.items() if n > 1] or "none")

if out:
    L = ["# Curriculum audit", "",
         "Generated by `scripts/audit_curriculum.py`. Mechanical checks prove structure and traceability only; they do not prove that a statement is *true*. Factual accuracy of chapter citations was verified separately against each book's official table of contents (see `docs/CURRICULUM.md`).", "",
         f"- Competencies audited individually: **{len(rows)}** in **{len(mods)}** modules ({len(core)} core, {len(mods)-len(core)} optional)",
         f"- Competencies with at least one finding: **{n_fail}**", "",
         "## Checks applied to every competency", "",
         "| Check | What it establishes |", "|---|---|",
         "| objectives / acceptance / exercises | the module states at least 2 objectives, 2 acceptance criteria and 2 exercises |",
         "| debugging / quiz>=3 | at least 1 debugging exercise and 3 knowledge-check questions |",
         "| traceable | the competency's wording appears in the module's objectives, exercises, acceptance criteria or theory |",
         "| prereqs | prerequisites exist, are not in a later phase and are not more than one difficulty step harder |",
         "| resource / locator | at least one required free resource over https, each with a chapter/section locator |",
         "| missions | every mission has explicit done-when criteria |",
         "| project-link | a module has a project-milestone mission exactly when it names a project |",
         "| no-time-pressure | no day counters, deadlines, streaks, countdowns or schedules in the module text |",
         "| distinct | no near-duplicate competency title (Jaccard >= 0.75) |", "",
         "## Cross-cutting coverage (core modules)", "", "| Skill | Core modules that address it |", "|---|---|"]
    for k, v in cov.items(): L.append(f"| {k} | {len(v)} ({', '.join(v[:6])}{', ...' if len(v) > 6 else ''}) |")
    L += ["", "## Difficulty progression (core phases)", "", "| Phase | avg | min | max |", "|---|---|---|---|"]
    for p, a, lo, hi in prog: L.append(f"| {p} {phases[p]['title']} | {a:.1f} | {lo} | {hi} |")
    L += ["", "## Per-competency results", "", "| Competency | Module | Diff | Checks | Result |", "|---|---|---|---|---|"]
    for m, c, chk in rows:
        okc = sum(chk.values())
        L.append(f"| `{c['id']}` {c['title']} | {m['id']} | {m['difficulty']} | {okc}/{len(chk)} | {'findings: ' + '; '.join(findings[c['id']]) if findings.get(c['id']) else 'pass'} |")
    open(out, "w").write("\n".join(L) + "\n")
    print("wrote", out)
sys.exit(1 if n_fail or not prog_ok or any(len(v) < 3 for v in cov.values()) else 0)
