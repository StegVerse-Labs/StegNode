#!/usr/bin/env python3
"""GEN 05 table checker: everything the GEN 04 checker enforces, plus the
declaration layer - exit declarations must exactly mirror the row exits of
every from-state, and every terminal state must carry a binding that
resolves. Usage: check_table_gen05.py [table.json]"""
import hashlib, json, sys
def canon(o): return json.dumps(o, sort_keys=True, separators=(',', ':'), ensure_ascii=False)
path = sys.argv[1] if len(sys.argv) > 1 else '/home/hatch/workspace/language-build/TRANSITION__TABLE__GEN05.json'
t = json.load(open(path))
blocks = ["B1 GENESIS", "B2 INGRESS", "B3 STATE", "B4 CROSSING", "B5 STANDING", "B6 RELEASE"]
ok = True
def gate(name, good):
    global ok; ok &= bool(good); print(("PASS" if good else "FAIL"), name)
covered = {r["block"] for a in t["aspects"] for r in a["rows"]}
for b in blocks: gate("coverage " + b, b in covered)
for a in t["aspects"]:
    rows = a["rows"]; states = {r["from"] for r in rows} | {r["to"] for r in rows}
    for r in rows:
        body = {k: r[k] for k in ("aspect", "block", "element", "from", "to", "guard", "receipt")}
        gate(f"row digest {a['aspect']} {r['from']}->{r['to']}",
             "sha256:" + hashlib.sha256(canon(body).encode()).hexdigest() == r["row_digest"])
        gate(f"closure {a['aspect']} {r['to']}", r["to"] in states)
    gate(f"initial has exit {a['aspect']}", any(r["from"] == a["initial"] for r in rows))
    reach, frontier = {a["initial"]}, [a["initial"]]
    while frontier:
        s = frontier.pop()
        for r in rows:
            if r["from"] == s and r["to"] not in reach: reach.add(r["to"]); frontier.append(r["to"])
    for s in sorted(states): gate(f"from-reachable {a['aspect']} {s}", s in reach)
    for s in sorted(states):
        seen, frontier = {s}, [s]; found = s in a["terminals"]
        while frontier and not found:
            x = frontier.pop()
            for r in rows:
                if r["from"] == x:
                    if r["to"] in a["terminals"]: found = True; break
                    if r["to"] not in seen: seen.add(r["to"]); frontier.append(r["to"])
        gate(f"terminal-reachable {a['aspect']} {s}", found)
    # --- GEN 05 declaration layer ---
    decls = a.get("exit_declarations")
    gate(f"exit declarations present {a['aspect']}", isinstance(decls, list))
    if isinstance(decls, list):
        row_froms = {r["from"] for r in rows}
        gate(f"declarations cover every from-state {a['aspect']}",
             {d["from"] for d in decls} == row_froms and len(decls) == len(row_froms))
        for d in decls:
            targets = sorted({r["to"] for r in rows if r["from"] == d["from"]})
            gate(f"declared exits mirror rows {a['aspect']} {d['from']}",
                 d["aspect"] == a["aspect"] and sorted(d["required_to"]) == targets)
    binds = a.get("terminal_bindings")
    gate(f"terminal bindings present {a['aspect']}", isinstance(binds, list))
    if isinstance(binds, list):
        gate(f"every terminal bound exactly once {a['aspect']}",
             sorted(b["state"] for b in binds) == sorted(a["terminals"]))
        for b in binds:
            if b["exits"] == "declared":
                gate(f"bound terminal has declared exits {a['aspect']} {b['state']}",
                     isinstance(decls, list) and any(d["from"] == b["state"] for d in decls)
                     and any(r["from"] == b["state"] for r in rows))
            elif b["exits"] == "none":
                gate(f"bound sink has no exits {a['aspect']} {b['state']}",
                     not any(r["from"] == b["state"] for r in rows))
            else:
                gate(f"binding kind known {a['aspect']} {b['state']}", False)
td = "sha256:" + hashlib.sha256(canon({"aspects": [
    {"aspect": a["aspect"], "initial": a["initial"], "terminals": a["terminals"],
     "exit_declarations": a["exit_declarations"], "terminal_bindings": a["terminal_bindings"],
     "rows": [r["row_digest"] for r in a["rows"]]} for a in t["aspects"]]}).encode()).hexdigest()
gate("table digest", td == t["table_digest"])
print("TABLE", "CONFORMANT" if ok else "NON_CONFORMANT", "-", sum(len(a["rows"]) for a in t["aspects"]), "rows,", len(t["aspects"]), "aspects")
sys.exit(0 if ok else 1)
