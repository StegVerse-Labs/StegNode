#!/usr/bin/env python3
"""Verify a StegNode participation install, clean-room.

Usage: python3 verify_install.py [repo_root]

Generates an install from the repository alone into a scratch
directory, replays the generated node's chain, checks every install
manifest member, runs the StegMessage package's own review where
node is available, then serves the install on loopback and reads
every face end-to-end: the messaging face's bytes against the
package manifest, the docket face against the record's fold, the
node projections against their filed chains, and the stated 404s.
Prints PARTICIPATION INSTALL: CONFORMANT when every check passes.
This is the check any holder can run; the coordinator's VM-down
absence window grades the same faces from an install not on the
coordinator VM. Standard library only."""
import hashlib, json, os, shutil, socket, subprocess, sys, tempfile
import time, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else \
    os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "faces", "docket"))
import fold_docket  # noqa: E402

FAIL = []

def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name +
          ((" | " + detail) if detail else ""))
    if not ok:
        FAIL.append(name)

def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":")).encode()

def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]; s.close(); return p

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a):
        return None

def get(port, path, opener):
    try:
        with opener.open("http://127.0.0.1:%d%s" % (port, path),
                         timeout=10) as r:
            return r.status, r.read(), r.headers
    except urllib.error.HTTPError as e:
        return e.code, e.read(), e.headers

def main():
    tmp = tempfile.mkdtemp(prefix="stegnode-install-")
    inst = os.path.join(tmp, "install")
    out = subprocess.run(
        [sys.executable, os.path.join(HERE, "generate_install.py"),
         REPO, inst], capture_output=True, text=True)
    check("install generates from the repository alone",
          out.returncode == 0, out.stdout.strip().splitlines()[-1]
          if out.stdout.strip() else out.stderr[:200])
    if out.returncode:
        return 1
    man = json.load(open(os.path.join(inst, "install_manifest.json")))
    bad = [rel for rel, h in man["members"].items()
           if hashlib.sha256(open(os.path.join(inst, rel), "rb")
                             .read()).hexdigest() != h]
    check("install manifest members verify", not bad,
          "%d members" % len(man["members"]))
    # the generated node's chain replays under the engine's own rule
    chain_p = os.path.join(inst, "node", "chain.jsonl")
    es = [json.loads(l) for l in open(chain_p) if l.strip()]
    prev, ok = "GENESIS", True
    for e in es:
        if e["prev"] != prev or hashlib.sha256(
                prev.encode() + canon(e["content"])).hexdigest() \
                != e["hash"]:
            ok = False
        prev = e["hash"]
    check("generated node chain replays MATCH", ok,
          "%d entries" % len(es))
    # the StegMessage package's own review, where node is available
    if shutil.which("node"):
        out = subprocess.run(
            ["node", "review.cjs"], cwd=os.path.join(
                inst, "faces", "stegmessage"),
            capture_output=True, text=True)
        check("StegMessage package review passes",
              "PASS payload integrity" in out.stdout
              and "Independent suite PASS" in out.stdout)
    else:
        print("SKIP StegMessage package review (node not available)")
    # the docket fold over the install's record
    view = fold_docket.sandbox_view(os.path.join(
        inst, "faces", "docket", "record"))
    check("docket fold over the install record",
          view["chamber"]["verdict"] == "MATCH" and view["matters"],
          "%d open, %d determined" % (view["open"], view["determined"]))
    # serve and read every face end-to-end
    port = free_port()
    srv = subprocess.Popen(
        [sys.executable, os.path.join(inst, "serve.py"),
         "--host", "127.0.0.1", "--port", str(port)],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    opener = urllib.request.build_opener(NoRedirect)
    plain = urllib.request.build_opener()
    try:
        deadline = time.time() + 15
        up = False
        while time.time() < deadline:
            try:
                code, _, _ = get(port, "/", plain)
                up = code == 200
                break
            except Exception:
                time.sleep(0.3)
        check("install serves on loopback", up)
        if not up:
            return 1
        code, _, hdrs = get(port, "/messaging", opener)
        check("/messaging answers 303 to /messaging/",
              code == 303 and hdrs.get("Location") == "/messaging/")
        pkg_man = json.load(open(os.path.join(
            inst, "faces", "stegmessage", "manifest.json")))
        by_path = {f["path"]: f["sha256"] for f in pkg_man["files"]}
        code, body, _ = get(port, "/messaging/", plain)
        check("messaging face serves the package index",
              code == 200 and hashlib.sha256(body).hexdigest()
              == by_path["index.html"])
        code, body, _ = get(port, "/messaging/dist/messaging.js", plain)
        check("messaging face serves package payload bytes",
              code == 200 and hashlib.sha256(body).hexdigest()
              == by_path["dist/messaging.js"])
        code, body, _ = get(port, "/node/sandbox/docket?format=json",
                            plain)
        dv = json.loads(body) if code == 200 else {}
        check("docket face serves the record's fold",
              code == 200 and dv.get("open") == view["open"]
              and dv.get("determined") == view["determined"]
              and len(dv.get("matters", [])) == len(view["matters"]))
        code, body, _ = get(
            port, "/SV-NODE-9fdb116d9520079e71a7f82b?format=json", plain)
        pv = json.loads(body) if code == 200 else {}
        check("device node projection derives at access",
              code == 200 and pv.get("replay") == "MATCH"
              and "StegMessage" in pv.get("capabilities", []),
              "%s entries" % pv.get("entries"))
        code, body, _ = get(
            port, "/SV-NODE-9fdb116d9520079e71a7f82b", plain)
        check("device projection carries the messenger door",
              code == 200 and b"Open My Messenger" in body)
        code, _, _ = get(
            port, "/SV-NODE-9fdb116d9520079e71a7f82b/StegMessage", plain)
        check("established capability presentation answers 200",
              code == 200)
        code, _, _ = get(
            port, "/SV-NODE-92fdab5416365c943679ef3f8d0123fa/StegMessage",
            plain)
        check("unestablished capability answers a stated 404",
              code == 404)
        code, body, _ = get(port, "/node/kv/StegVerse", plain)
        kv = json.loads(body) if code == 200 else {}
        check("KV projection read serves the attachment record",
              code == 200 and kv.get("state") == "ATTACHED")
        code, _, _ = get(
            port, "/SV-NODE-00000000000000000000000000000000", plain)
        check("unknown NodeID answers a stated 404", code == 404)
    finally:
        srv.terminate()
        try:
            srv.wait(timeout=5)
        except Exception:
            srv.kill()
    shutil.rmtree(tmp, ignore_errors=True)
    if FAIL:
        print("PARTICIPATION INSTALL: NON_CONFORMANT —", ", ".join(FAIL))
        return 1
    print("PARTICIPATION INSTALL: CONFORMANT")
    return 0

if __name__ == "__main__":
    sys.exit(main())
