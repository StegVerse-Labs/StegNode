#!/usr/bin/env python3
"""Export the Sandbox docket record from the chamber chain.

Usage: python3 export_record.py <chamber_chain.jsonl> <record_dir>

The docket face derives from the chamber's receipt chain, folded at
query time. This exporter carries the fold's basis out of the chamber
chain into this repository: every assistant-side entry of the three
kinds the fold consumes (matter_opened, position_filed, determination),
verbatim, in chain order, packed into segments. Each exported entry
keeps its full-chain seq, prev_hash and hash; an entry's hash is
SHA-256 over the canonical JSON of the entry minus the hash field
(the chamber chain's own form), so every exported entry re-verifies
standalone, and completeness against the source chain is checkable by
comparing seq sets. The index names the source chain, the export rule,
the source head the export is complete through, and each segment's
size and SHA-256.

Re-running this exporter against a longer chamber chain and committing
the result is the establishment act that advances the record.
Standard library only."""
import hashlib, json, os, sys

KINDS = ("matter_opened", "position_filed", "determination")
SEGMENT_MAX = 72000

def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode()

def entry_hash(e):
    return hashlib.sha256(
        canon({k: v for k, v in e.items() if k != "hash"})).hexdigest()

def main():
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    lines = [l for l in open(src) if l.strip()]
    entries = [json.loads(l) for l in lines]
    head = entries[-1]
    picked = []
    for raw, e in zip(lines, entries):
        if e.get("side") == "assistant" and e.get("kind") in KINDS:
            if entry_hash(e) != e["hash"]:
                print("SOURCE ENTRY HASH MISMATCH at seq", e["seq"])
                return 1
            picked.append(raw if raw.endswith("\n") else raw + "\n")
    segments, cur, cur_n = [], [], 0
    for raw in picked:
        b = len(raw.encode())
        if cur and cur_n + b > SEGMENT_MAX:
            segments.append(cur); cur, cur_n = [], 0
        cur.append(raw); cur_n += b
    if cur:
        segments.append(cur)
    seg_meta = []
    for i, seg in enumerate(segments, 1):
        name = "segment-%04d.jsonl" % i
        data = "".join(seg).encode()
        open(os.path.join(out, name), "wb").write(data)
        seg_meta.append({"file": name, "bytes": len(data),
                         "entries": len(seg),
                         "sha256": hashlib.sha256(data).hexdigest()})
    index = {
        "form": "stegnode-docket-record-1",
        "source": {
            "chain": "knowledge-chamber Sandbox chamber chain "
                     "(kv_assistant_chain.jsonl)",
            "kv_id": "Sandbox",
            "entries": len(entries),
            "head_seq": head["seq"],
            "head_hash": head["hash"],
        },
        "export_rule": "side == 'assistant' and kind in "
                       "{matter_opened, position_filed, determination}; "
                       "entries verbatim, chain order",
        "entries": len(picked),
        "seqs": [json.loads(r)["seq"] for r in picked],
        "segments": seg_meta,
    }
    with open(os.path.join(out, "index.json"), "w") as f:
        json.dump(index, f, indent=1, sort_keys=True)
        f.write("\n")
    print("exported", len(picked), "entries in", len(seg_meta),
          "segments; source head seq", head["seq"], head["hash"])
    return 0

if __name__ == "__main__":
    sys.exit(main())
