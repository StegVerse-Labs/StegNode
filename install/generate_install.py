#!/usr/bin/env python3
"""Generate a StegNode participation install from this repository.

Usage: python3 generate_install.py <repo_root> <target_dir>

The install is generated, not hand-assembled: the install's own node
is emitted from the GEN 05 transition table alone by the repository's
generator and born with a genesis act naming the faces it serves; the
serving program and the face packages are copied from the repository;
and an install manifest binds every member by SHA-256 — the table
digest, the StegMessage package's manifest hash, and the docket
record's index hash among them. Any holder can regenerate the same
install from the same repository state and check it the same way.
Standard library only."""
import hashlib, json, os, shutil, subprocess, sys

BIRTH = ("participation install birth: StegMessage face, Sandbox "
         "docket face, KV projection reads (StegVerse-Labs/StegNode)")

def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

def main():
    repo, target = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    os.makedirs(target, exist_ok=True)
    node_dir = os.path.join(target, "node")
    out = subprocess.run(
        [sys.executable, os.path.join(repo, "generate_node.py"),
         os.path.join(repo, "table", "TRANSITION__TABLE__GEN05.json"),
         node_dir], capture_output=True, text=True)
    if out.returncode:
        print(out.stdout, out.stderr); return 1
    node_py = os.path.join(node_dir, "node.py")
    for args in (["genesis", BIRTH], ["read"]):
        out = subprocess.run([sys.executable, node_py] + args,
                             capture_output=True, text=True)
        if out.returncode or "refused" in out.stdout:
            print("node act failed:", args, out.stdout, out.stderr)
            return 1
        print("node", args[0] + ":", out.stdout.strip()[:120])
    shutil.copyfile(os.path.join(repo, "install", "serve.py"),
                    os.path.join(target, "serve.py"))
    for name in ("faces", "projection"):
        dst = os.path.join(target, name)
        if os.path.exists(dst):
            shutil.rmtree(dst)
        shutil.copytree(os.path.join(repo, name), dst)
    members = {}
    for base, _, files in os.walk(target):
        for f in files:
            p = os.path.join(base, f)
            rel = os.path.relpath(p, target)
            if rel != "install_manifest.json":
                members[rel] = sha(p)
    table = json.load(open(os.path.join(
        repo, "table", "TRANSITION__TABLE__GEN05.json")))
    man = {
        "form": "stegnode-participation-install-1",
        "table_digest": table["table_digest"],
        "node_manifest": json.load(open(os.path.join(
            node_dir, "manifest.json"))),
        "stegmessage_manifest_sha256": sha(os.path.join(
            target, "faces", "stegmessage", "manifest.json")),
        "docket_record_index_sha256": sha(os.path.join(
            target, "faces", "docket", "record", "index.json")),
        "members": members,
    }
    with open(os.path.join(target, "install_manifest.json"), "w") as f:
        json.dump(man, f, indent=1, sort_keys=True)
        f.write("\n")
    print("participation install generated at", target,
          "| members:", len(members),
          "| table:", table["table_digest"])
    return 0

if __name__ == "__main__":
    sys.exit(main())
