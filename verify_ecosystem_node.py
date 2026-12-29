#!/usr/bin/env python3
"""Verify the StegVerse ecosystem node chain and its projection.
Usage: python3 verify_ecosystem_node.py [repo_root]
Recomputes the chain from genesis (entry hash = SHA-256 over canonical JSON
{seq, prev, payload}, sorted keys, separators (',',':')), checks the segment
close, and checks the projection artifacts against the chain record.
Standard library only."""
import hashlib, json, os, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))

def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":")).encode()

def main():
    proj = os.path.join(ROOT, "projection")
    nodes = [d for d in os.listdir(proj) if d.startswith("SV-NODE-")]
    eco = None
    for n in nodes:
        p = os.path.join(proj, n, "chain.json")
        if os.path.exists(p):
            doc = json.load(open(p))
            if doc.get("form") == "anchor-form-1" and any(
                    e["payload"].get("act") == "GENESIS" and
                    e["payload"].get("label", {}).get("labeled_by") for e in doc["entries"]):
                eco = (n, doc)
    if eco is None:
        print("ECOSYSTEM NODE: NOT FOUND"); return 1
    nodeid, doc = eco
    es = doc["entries"]; prev = "GENESIS"
    for e in es:
        body = {"seq": e["seq"], "prev": e["prev"], "payload": e["payload"]}
        if e["prev"] != prev or hashlib.sha256(canon(body)).hexdigest() != e["hash"]:
            print("ECOSYSTEM NODE: NON_MATCH at seq", e["seq"]); return 1
        prev = e["hash"]
    close = es[-1]["payload"]
    if close.get("act") != "SEGMENT_CLOSE":
        print("ECOSYSTEM NODE: NO SEGMENT CLOSE"); return 1
    digest = hashlib.sha256(canon(close["entries"])).hexdigest()
    if digest != close["segment_digest"] or close["entries"] != [e["hash"] for e in es[:-1]]:
        print("ECOSYSTEM NODE: SEGMENT CLOSE MISMATCH"); return 1
    if doc["head"] != prev:
        print("ECOSYSTEM NODE: HEAD MISMATCH"); return 1
    kv = json.load(open(os.path.join(proj, "node", "kv", "StegVerse", "index.json")))
    if kv.get("attached_to") != nodeid or kv.get("state") != "ATTACHED":
        print("ECOSYSTEM NODE: KV ATTACHMENT MISMATCH"); return 1
    gen = es[0]["payload"]
    material = {"birth_act": "ESTABLISH_ECOSYSTEM_NODE",
                "device_head": gen["label"]["device_chain_head"],
                "device_nodeid": gen["label"]["labeled_by"], "form": gen["form"]}
    derived = "SV-NODE-" + hashlib.sha256(canon(material)).hexdigest()[:32]
    if derived != nodeid:
        print("ECOSYSTEM NODE: LABEL DERIVATION MISMATCH"); return 1
    print("ECOSYSTEM NODE: CONFORMANT")
    print("node", nodeid, "| entries", len(es), "| head", prev, "| replay MATCH")
    return 0

if __name__ == "__main__":
    sys.exit(main())
