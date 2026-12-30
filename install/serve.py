#!/usr/bin/env python3
"""The StegNode participation install's serving program.

Serves the faces this install carries, each derived at access from
the filed record beside it — nothing is resident between acts and no
surface in its path depends on the coordinator VM:

  GET /messaging            303 to /messaging/ (the standing form)
  GET /messaging/...        the StegMessage face, from the package
                            carried at faces/stegmessage (its own
                            manifest-bound payload)
  GET /node/sandbox/docket  the Sandbox docket face, folded at access
                            from faces/docket/record (?format=json
                            for the machine form)
  GET /node/kv/<id>         a KV attachment projection read, from
                            projection/node/kv/<id>/index.json
  GET /<NodeID>             the node's projection, derived at access
                            by replaying projection/<NodeID>/chain.json
                            and folding its filed determination
  GET /<NodeID>/<Capability>  that capability's presentation, where
                            the determination establishes it;
                            a stated 404 where it does not

Born by the act that needs it: run it directly
(`python3 serve.py --port 8833`) or under the socket unit in units/,
which demand-instantiates it; --idle-exit N dismisses it after N
seconds without an act. Standard library only."""
import hashlib, html, json, os, re, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "faces", "docket"))
import fold_docket  # noqa: E402

NODE_RE = re.compile(r"^SV-NODE-[0-9a-f]+$")
CT = {".html": "text/html; charset=utf-8", ".js": "text/javascript",
      ".css": "text/css", ".json": "application/json",
      ".cjs": "text/javascript"}
LAST_ACT = [time.time()]

def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":")).encode()

def esc(x):
    return html.escape(str(x if x is not None else ""))

# ---------------------------------------------------------- projection
def derive_projection(nodeid):
    """Replay the node's filed chain and fold its determination.
    Returns (view, None) or (None, stated_status)."""
    pdir = os.path.join(HERE, "projection", nodeid)
    chain_p = os.path.join(pdir, "chain.json")
    det_p = os.path.join(pdir, "determination.json")
    if not os.path.exists(chain_p):
        return None, ("no chain filed in the record this install "
                      "derives from")
    doc = json.load(open(chain_p))
    det = json.load(open(det_p)) if os.path.exists(det_p) else {}
    if doc.get("form") == "anchor-form-1":
        es = doc["entries"]; prev = "GENESIS"; kv = None
        for e in es:
            body = {"seq": e["seq"], "prev": e["prev"],
                    "payload": e["payload"]}
            if e["prev"] != prev or \
                    hashlib.sha256(canon(body)).hexdigest() != e["hash"]:
                return None, "chain replay NON_MATCH at seq %s" % e["seq"]
            prev = e["hash"]
            if e["payload"].get("act") == "KV_ATTACHMENT":
                kv = e["payload"]
        if doc.get("head") != prev:
            return None, "chain head mismatch"
        view = {"entries": len(es), "head": prev, "state": None,
                "kv_attachment": kv}
    elif doc.get("schema") == "stegos.node_physical_evidence_export.v1":
        recs = [r for rs in doc["sections"].values() for r in rs]
        recs.sort(key=lambda r: r["receipt_number"])
        prev = "GENESIS"
        for r in recs:
            if r["continuity_parent"] != prev:
                return None, ("continuity NON_MATCH at receipt %s"
                              % r["receipt_number"])
            prev = r["receipt_sha256"]
        head = doc["local_receipt_head"]["receipt_sha256"]
        if prev != head:
            return None, "continuity head mismatch"
        view = {"entries": len(recs), "head": prev,
                "state": recs[-1].get("resulting_state"),
                "kv_attachment": None}
    else:
        return None, "unrecognized chain form"
    view.update({"node": nodeid, "label": det.get("label"),
                 "capabilities": det.get("capabilities", []),
                 "basis": det.get("basis"),
                 "replay": "MATCH",
                 "form": "projection-derived-at-access"})
    return view, None

def projection_html(v):
    caps = "".join("<li>%s</li>" % esc(c) for c in v["capabilities"])
    state = ("<p>State: %s</p>" % esc(v["state"])) if v["state"] else ""
    kv = ""
    if v["kv_attachment"]:
        kv = "<p>KnowledgeVault: ATTACHED (%s)</p>" % esc(
            v["kv_attachment"].get("kv_id", ""))
    button = ""
    if "StegMessage" in v["capabilities"]:
        button = ('<p><a href="/messaging"><button>Open My Messenger'
                  "</button></a></p>"
                  "<p>Messages cross at this node's messenger, "
                  "receipted under the node's chain.</p>")
    return ("<!DOCTYPE html><html><head><meta charset='utf-8'>"
            "<title>%s</title></head><body>"
            "<h1>%s</h1><p>%s</p>"
            "<p>Derived at access by replay: %s, %d entries, head %s</p>"
            "%s%s<p>Capabilities:</p><ul>%s</ul>%s"
            "</body></html>") % (
        esc(v["node"]), esc(v["node"]), esc(v["label"] or ""),
        v["replay"], v["entries"], esc(str(v["head"])[:16]) + "...",
        state, kv, caps, button)

def capability_html(nodeid, cap, v):
    if cap == "StegMessage":
        body = ("<p>Messages cross at this node's messenger, receipted "
                "under the node's chain.</p>"
                '<p><a href="/messaging"><button>Open My Messenger'
                "</button></a></p>")
    elif cap == "KnowledgeVault":
        body = ('<p>The node\'s KnowledgeVault projection is read at '
                '<a href="/node/kv/StegVerse">/node/kv/StegVerse</a> '
                "where the KV is attached to this node.</p>")
    else:
        body = "<p>Established for this node by its filed determination.</p>"
    return ("<!DOCTYPE html><html><head><meta charset='utf-8'>"
            "<title>%s / %s</title></head><body>"
            "<h1>%s</h1><p>Node: <a href='/%s'>%s</a> (%s)</p>%s"
            "<p>Basis: %s</p></body></html>") % (
        esc(nodeid), esc(cap), esc(cap), esc(nodeid), esc(nodeid),
        esc(v["label"] or ""), body, esc(v["basis"] or ""))

# -------------------------------------------------------------- docket
def docket_html(view):
    rows = []
    for m in view["matters"]:
        det = ""
        if m["determination"]:
            det = "<br>Determination: %s" % esc(m["determination"])
        pos = "".join(
            "<li>#%s %s: %s</li>" % (p["seq"], esc(p["party"]),
                                     esc(p["text"]))
            for p in m["positions_detail"])
        pos = ("<details><summary>%d positions</summary><ul>%s</ul>"
               "</details>" % (m["positions"], pos)) if m["positions"] \
            else "0 positions"
        rows.append(
            "<li><strong>%s</strong> [%s]<br>%s<br>"
            "Opened by %s. %s%s</li>" % (
                esc(m["matter_id"]), esc(m["state"]),
                esc(m["question"]), esc(m["opened_by"]), pos, det))
    ch = view["chamber"]
    return ("<!DOCTYPE html><html><head><meta charset='utf-8'>"
            "<title>Sandbox docket</title></head><body>"
            "<h1>Sandbox docket</h1>"
            "<p>%d open, %d determined. Chamber record: %s, complete "
            "through seq %s, terminal anchor %s.</p>"
            "<ul>%s</ul></body></html>") % (
        view["open"], view["determined"], esc(ch["verdict"]),
        ch["through_seq"], esc(str(ch["terminal_anchor"])[:16]) + "...",
        "".join(rows))

# -------------------------------------------------------------- server
class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="text/html; charset=utf-8",
              headers=None):
        data = body.encode() if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def _json(self, code, obj):
        self._send(code, json.dumps(obj, indent=1, sort_keys=True),
                   "application/json")

    def _stated_404(self, what):
        self._json(404, {"status": "not established", "for": what})

    def do_GET(self):
        LAST_ACT[0] = time.time()
        u = urlparse(self.path)
        path, qs = u.path, parse_qs(u.query)
        fmt_json = qs.get("format", [""])[0] == "json"
        try:
            self.route(path, fmt_json)
        except Exception as e:  # a stated failure, never a bare hang
            self._json(500, {"status": "derivation failed",
                             "error": str(e)})

    def route(self, path, fmt_json):
        if path == "/":
            man = json.load(open(os.path.join(HERE,
                                              "install_manifest.json")))
            self._send(200,
                       "<!DOCTYPE html><html><head><meta charset='utf-8'>"
                       "<title>StegNode participation install</title>"
                       "</head><body><h1>StegNode participation install"
                       "</h1><p>Faces served by derivation from the "
                       "filed record:</p><ul>"
                       "<li><a href='/messaging'>/messaging</a> — the "
                       "StegMessage face</li>"
                       "<li><a href='/node/sandbox/docket'>"
                       "/node/sandbox/docket</a> — the Sandbox docket "
                       "face</li>"
                       "<li>/<i>NodeID</i> — a node's projection, "
                       "derived at access</li>"
                       "<li>/node/kv/<i>id</i> — a KV attachment "
                       "projection read</li></ul>"
                       "<p>Install table digest: %s</p>"
                       "</body></html>" % esc(man["table_digest"]))
            return
        if path == "/messaging":
            self._send(303, "", headers={"Location": "/messaging/"})
            return
        if path.startswith("/messaging/"):
            rel = path[len("/messaging/"):] or "index.html"
            pkg = os.path.join(HERE, "faces", "stegmessage")
            full = os.path.normpath(os.path.join(pkg, rel))
            if not full.startswith(pkg) or not os.path.isfile(full) \
                    or not (rel == "index.html"
                            or rel.startswith("dist/")):
                self._stated_404(path)
                return
            self._send(200, open(full, "rb").read(),
                       CT.get(os.path.splitext(full)[1],
                              "application/octet-stream"))
            return
        if path == "/node/sandbox/docket":
            view = fold_docket.sandbox_view(
                os.path.join(HERE, "faces", "docket", "record"))
            view["as_of"] = time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                          time.gmtime())
            if fmt_json:
                self._json(200, view)
            else:
                self._send(200, docket_html(view))
            return
        if path.startswith("/node/kv/"):
            kv_id = path[len("/node/kv/"):]
            p = os.path.join(HERE, "projection", "node", "kv",
                             kv_id, "index.json")
            if "/" in kv_id or not os.path.exists(p):
                self._stated_404(path)
                return
            self._json(200, json.load(open(p)))
            return
        parts = [p for p in path.split("/") if p]
        if parts and NODE_RE.match(parts[0]):
            nodeid = parts[0]
            v, err = derive_projection(nodeid)
            if v is None:
                self._json(404, {"status": "no projection derivable",
                                 "node": nodeid, "reason": err})
                return
            if len(parts) == 1:
                if fmt_json:
                    self._json(200, v)
                else:
                    self._send(200, projection_html(v))
                return
            if len(parts) == 2:
                cap = parts[1]
                if cap in v["capabilities"]:
                    self._send(200, capability_html(nodeid, cap, v))
                else:
                    self._json(404, {
                        "status": "capability not established",
                        "node": nodeid, "capability": cap})
                return
        self._stated_404(path)

def main():
    args = sys.argv[1:]
    port = 8833
    host = "127.0.0.1"
    idle = 0
    for i, a in enumerate(args):
        if a == "--port":
            port = int(args[i + 1])
        elif a == "--host":
            host = args[i + 1]
        elif a == "--idle-exit":
            idle = int(args[i + 1])
    if os.environ.get("LISTEN_FDS") == "1":
        import socket
        sock = socket.fromfd(3, socket.AF_INET, socket.SOCK_STREAM)
        srv = ThreadingHTTPServer((host, port), Handler,
                                  bind_and_activate=False)
        srv.socket = sock
        srv.server_address = sock.getsockname()
    else:
        srv = ThreadingHTTPServer((host, port), Handler)
    if idle:
        def watch():
            while True:
                time.sleep(5)
                if time.time() - LAST_ACT[0] > idle:
                    srv.shutdown()
                    return
        threading.Thread(target=watch, daemon=True).start()
    print("stegnode participation install serving on %s:%d"
          % (host, port), flush=True)
    srv.serve_forever()

if __name__ == "__main__":
    main()
