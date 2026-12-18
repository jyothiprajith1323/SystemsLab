#!/usr/bin/env python3
"""Validate curriculum JSON: schema, referential integrity, prerequisite cycles, resource roles.
Usage: validate_curriculum.py <curriculum-dir>   (exit 1 on any problem)"""
import json, sys, glob, os
try:
    import jsonschema
except ImportError:
    print("jsonschema missing: use ~/.venvs/tools/bin/python"); sys.exit(2)

d = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/systems-lab/curriculum")
errs = []
def err(m): errs.append(m)
load = lambda p: json.load(open(p))

schema = load(f"{d}/schema/module.schema.json")
mods = {}
for f in sorted(glob.glob(f"{d}/modules/*.json")):
    doc = load(f)
    try:
        jsonschema.validate(doc, schema)
    except jsonschema.ValidationError as e:
        err(f"{os.path.basename(f)}: schema: {e.message} at {list(e.absolute_path)}")
        continue
    for m in doc["modules"]:
        if m["id"] in mods: err(f"duplicate module id {m['id']}")
        mods[m["id"]] = m

res = {r["id"] for r in load(f"{d}/resources.json")["resources"]}
chs = {c["id"]: c for c in load(f"{d}/challenges.json")["challenges"]}
projs = {p["id"]: p for p in load(f"{d}/projects.json")["projects"]}
phases = {p["id"]: p for p in load(f"{d}/phases.json")["phases"]}

for m in mods.values():
    i = m["id"]
    if m["phase"] not in phases: err(f"{i}: unknown phase")
    for p in m["prerequisites"]:
        if p not in mods: err(f"{i}: unknown prerequisite {p}")
        elif mods[p]["optional"] and not m["optional"]: err(f"{i}: core module depends on optional {p}")
    if m["next"] and m["next"] not in mods: err(f"{i}: unknown next {m['next']}")
    for r in m["resources"]:
        if r["id"] not in res: err(f"{i}: unknown resource {r['id']}")
    if not any(r["role"] == "required" for r in m["resources"]): err(f"{i}: no required resource")
    for c in m["challenges"]:
        if c not in chs: err(f"{i}: unknown challenge {c}")
        elif chs[c]["module"] != i: err(f"{i}: challenge {c} belongs to {chs[c]['module']}")
    if m["project"] and m["project"] not in projs: err(f"{i}: unknown project {m['project']}")
    if m["optional"] and m["weight"] != 0: err(f"{i}: optional module must have weight 0")
    if not m["optional"] and m["weight"] <= 0: err(f"{i}: core module needs positive weight")
    ids = [x["id"] for x in m["missions"]]
    if len(set(ids)) != len(ids): err(f"{i}: duplicate mission ids")
    for x in m["missions"]:
        if x["verify"]["type"] == "challenges":
            for c in x["verify"]["ids"]:
                if c not in chs: err(f"{x['id']}: unknown challenge {c}")
for c in chs.values():
    if c["module"] not in mods: err(f"{c['id']}: unknown module")
    elif c["id"] not in mods[c["module"]]["challenges"]: err(f"{c['id']}: module {c['module']} does not list it")
    if len(c["hints"]) != 3: err(f"{c['id']}: need exactly 3 progressive hints")
for r in load(f"{d}/resources.json")["resources"]:
    if not r["url"].startswith("https://"): err(f"{r['id']}: non-https url")

# cycle detection (iterative DFS, colours)
WHITE, GREY, BLACK = 0, 1, 2
colour = {k: WHITE for k in mods}
def visit(start):
    stack = [(start, iter(mods[start]["prerequisites"]))]
    colour[start] = GREY; path = [start]
    while stack:
        node, it = stack[-1]
        for nxt in it:
            if nxt not in mods: continue
            if colour[nxt] == GREY:
                err("prerequisite cycle: " + " -> ".join(path[path.index(nxt):] + [nxt]))
                for n, _ in stack: colour[n] = BLACK   # leave no half-visited nodes behind
                return
            if colour[nxt] == WHITE:
                colour[nxt] = GREY; path.append(nxt); stack.append((nxt, iter(mods[nxt]["prerequisites"]))); break
        else:
            colour[node] = BLACK; path.pop(); stack.pop()
for k in mods:
    if colour[k] == WHITE: visit(k)

core = [m for m in mods.values() if not m["optional"]]
print(f"modules={len(mods)} core={len(core)} optional={len(mods)-len(core)} "
      f"missions={sum(len(m['missions']) for m in mods.values())} competencies={sum(len(m['competencies']) for m in mods.values())} "
      f"challenges={len(chs)} resources={len(res)} projects={len(projs)} core_weight={sum(m['weight'] for m in core)}")
if errs:
    print(f"{len(errs)} PROBLEM(S):"); [print(" -", e) for e in errs]; sys.exit(1)
print("curriculum OK: schema valid, references resolve, no prerequisite cycles")
