# The StegNode participation install

The conversion of census item B3: the StegMessage face, the Sandbox
docket face, and KV projection reads serve from a StegNode
participation install generated from this repository — not from the
coordinator VM's resident host. The install is the designated form
from the issue #5 supply: a StegNode install generated from this
repo's transition table. A node does not run; the install is born by
the act that needs it, serves by derivation from the filed record,
and is gone between acts.

## What an install carries

`generate_install.py <repo_root> <target_dir>` materializes:

- `node/` — the install's own node, emitted from the GEN 05
  transition table alone by `generate_node.py` and born with a
  genesis act naming the faces it serves; its chain is the install's
  continuity.
- `serve.py` — the serving program (standard library only). Routes:
  `/messaging` (303 to `/messaging/`, the StegMessage face from the
  package at `faces/stegmessage`), `/node/sandbox/docket` (the
  docket face, folded at access from `faces/docket/record`),
  `/node/kv/<id>` (a KV attachment projection read), `/<NodeID>`
  (the node's projection, derived at access by replaying its filed
  chain and folding its determination), `/<NodeID>/<Capability>`
  (that capability's presentation where the determination
  establishes it; a stated 404 where it does not).
- `faces/` and `projection/` — the face packages and the filed
  projection records, copied from the repository.
- `install_manifest.json` — every member bound by SHA-256, with the
  table digest, the StegMessage package's manifest hash, and the
  docket record's index hash named on its face.

## Install path

```
install/install.sh [target_dir]     # default /opt/stegnode-participation
```

Generates the install, installs the units in `units/` (a socket on
the standing StegNode port 8833, demand-instantiated, idle-dismissed
after 120 s), and enables the socket. On a host without systemd:
`python3 <target_dir>/serve.py --port 8833`.

## Verify

```
python3 install/verify_install.py
```

Clean-room: generates an install from the repository alone, replays
its node chain, checks every manifest member, runs the StegMessage
package's own review, and reads every face end-to-end on loopback.
Expected: PARTICIPATION INSTALL: CONFORMANT.

## What the absence window still needs

This build is the discharge surface the coordinator grades: source
and install path in the repository, faces deriving from the filed
record. The B3 predicate itself — the faces answering with the
coordinator VM verifiably down — is graded by the coordinator seat
from an install on a surface that is not this VM, in the bracket
form of the discharged legs. Two acts belong to that window, not to
this build: standing the install up on its non-VM surface, and
pointing the public names (stegverse.me/messaging,
stegverse.me/node/sandbox/docket) at it. The /<NodeID> projection
derivation already serves from this repository's record through the
stegverse.me Worker; the install carries the same derivation in
install form.
