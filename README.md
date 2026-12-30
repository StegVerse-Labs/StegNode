# StegNode

The production StegNode: a node generated from its transition table alone,
in the ecosystem, under the generation discipline. This repository is the
node's production home. The SDK Demo Library (StegVerse-org/StegVerse-SDK)
holds the demo segments; this repo holds the component itself - its table
of record, its generator, its checker, and the record of its production
runs.

A node does not run. It is born by the act that needs it, gone between acts;
its continuity is its chain, not a process. Its identity is a derivation -
the table digest and the birth act determine it - so the same act under the
same table re-materializes the same node on any surface, byte for byte.
Nothing about the node is minted at runtime.

## Contents

- `table/TRANSITION__TABLE__GEN05.json` - the table of record, GEN 05
  (13 rows, 5 aspects, exit declarations and terminal bindings in force;
  digest sha256:c96bb790ad7cef1f81ea005d5ec780808991a0265503dcccbf4ef0faf4d7a5ca).
- `table/STEGNODE__TRANSITION__TABLE__GEN05.md` - the table's filed form.
- `check_table_gen05.py` - the table checker. Expected: TABLE CONFORMANT.
- `generate_node.py` - the generator. Emits a node program from the table
  alone; the emitted program acts only by row lookup - no row, no act.
- `run_production.py` - the production run: birth, ingress, query, the held
  crossing (denied, HELD, re-presented, admitted), claim, standing by
  replay, release.
- `verify_instance.py` - verifies the production instance record.
  Expected: PRODUCTION INSTANCE: CONFORMANT.
- `instance/` - the production run's record: the generated program, its
  manifest, and its chain.
- `projection/` - the filed projection records the stegverse.me
  derivation reads: each node's chain and determination, and the
  ecosystem KV attachment.
- `faces/stegmessage/` - the StegMessage face as a standalone package
  (manifest-bound inventory, its own review entry), carried in-repo
  as the offload program's Leg 9/B3 build.
- `faces/docket/` - the Sandbox docket face: the fold and the chamber
  chain record it derives from, so any install serves the docket by
  derivation instead of from a resident host.
- `install/` - the StegNode participation install: the generator,
  serving program, units and clean-room verifier that carry the
  StegMessage face, the docket face and KV projection reads onto any
  surface, with no dependency on the coordinator VM.

## Reproduce

```
python3 check_table_gen05.py table/TRANSITION__TABLE__GEN05.json
python3 run_production.py
python3 verify_instance.py
python3 install/verify_install.py
```

Standard library only, no network. A clean re-run regenerates the instance
chain byte-identically (SHA-256
703a9f21957a5345cb0fec0bae2be2530ac38dfafc32b62b75289cf037c81697, 11 entries)
- that reproducibility is the node's standing test, and it is the same test
any lane can run.
