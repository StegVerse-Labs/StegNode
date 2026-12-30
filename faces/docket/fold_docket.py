#!/usr/bin/env python3
"""Fold the Sandbox docket record into the docket view.

Usage: python3 fold_docket.py [record_dir]

The fold is the chamber's own derivation (Chamber._matters / docket /
the node host's sandbox_view shaping), carried with the record so any
holder recomputes the docket from the record alone: every exported
entry's hash is recomputed (SHA-256 over canonical JSON of the entry
minus its hash field, the chamber chain's form); a single mismatch
fails the fold. Standing is derived here, at query time, never stored.
Standard library only."""
import hashlib, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))

def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode()

def entry_hash(e):
    return hashlib.sha256(
        canon({k: v for k, v in e.items() if k != "hash"})).hexdigest()

def load_record(record_dir):
    index = json.load(open(os.path.join(record_dir, "index.json")))
    entries = []
    for seg in index["segments"]:
        path = os.path.join(record_dir, seg["file"])
        data = open(path, "rb").read()
        if len(data) != seg["bytes"] or \
                hashlib.sha256(data).hexdigest() != seg["sha256"]:
            raise ValueError("segment mismatch: " + seg["file"])
        entries.extend(json.loads(l) for l in
                       data.decode().splitlines() if l.strip())
    if len(entries) != index["entries"]:
        raise ValueError("record entry count mismatch")
    return index, entries

def fold(record_dir):
    """Returns (docket, provenance). Raises ValueError on any
    entry whose hash does not recompute."""
    index, entries = load_record(record_dir)
    matters = {}
    for e in entries:
        if entry_hash(e) != e["hash"]:
            raise ValueError("entry hash mismatch at seq %s" % e.get("seq"))
        if e.get("side") != "assistant":
            continue
        kind, mid = e.get("kind"), e.get("matter_id")
        if kind == "matter_opened":
            matters[mid] = {
                "matter_id": mid, "question": e.get("question"),
                "scope": e.get("scope"), "opened_by": e.get("opened_by"),
                "state": "OPEN", "positions": [],
                "determination": None, "opened_seq": e["seq"]}
        elif kind == "position_filed" and mid in matters:
            matters[mid]["positions"].append({
                "party": e.get("party"), "position": e.get("position"),
                "refs": e.get("refs", []), "tag": e.get("tag"),
                "seq": e["seq"]})
        elif kind == "determination" and mid in matters:
            matters[mid]["state"] = "DETERMINED"
            matters[mid]["determination"] = {
                "outcome": e.get("outcome"),
                "basis_refs": e.get("basis_refs", []),
                "determined_by": e.get("determined_by"),
                "on_record_alone": e.get("on_record_alone", False),
                "seq": e["seq"]}
    ordered = [matters[k] for k in
               sorted(matters, key=lambda k: matters[k]["opened_seq"])]
    docket = {"chamber_kv": index["source"]["kv_id"], "matters": ordered,
              "open": sum(1 for m in ordered if m["state"] == "OPEN"),
              "determined": sum(1 for m in ordered
                                if m["state"] == "DETERMINED")}
    provenance = {"verdict": "MATCH", "entries": len(entries),
                  "source_entries": index["source"]["entries"],
                  "through_seq": index["source"]["head_seq"],
                  "terminal_anchor": index["source"]["head_hash"]}
    return docket, provenance

def sandbox_view(record_dir):
    """The node host's sandbox_view shape, derived from the record."""
    docket, provenance = fold(record_dir)
    matters = []
    for m in docket["matters"]:
        det = m.get("determination") or {}
        matters.append({
            "matter_id": m["matter_id"],
            "state": m.get("state"),
            "question": m.get("question") or "",
            "opened_by": m.get("opened_by"),
            "positions": len(m.get("positions", [])),
            "parties": sorted({p.get("party") for p in
                               m.get("positions", []) if p.get("party")}),
            "determination": det.get("outcome")
                if isinstance(det, dict) else det,
            "positions_detail": [
                {"seq": p.get("seq"), "party": p.get("party"),
                 "text": p.get("position") or ""}
                for p in m.get("positions", [])],
        })
    matters.sort(key=lambda m: (m["state"] != "OPEN", m["matter_id"]))
    return {"matters": matters, "open": docket["open"],
            "determined": docket["determined"],
            "chamber": provenance}

if __name__ == "__main__":
    rec = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "record")
    view = sandbox_view(rec)
    print(json.dumps({"open": view["open"],
                      "determined": view["determined"],
                      "chamber": view["chamber"]}, indent=1))
