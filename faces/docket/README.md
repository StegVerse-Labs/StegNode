# The Sandbox docket face

The Sandbox docket — every chamber matter with its state — as a face
any StegNode participation install serves by derivation from a filed
record, instead of from the coordinator VM's resident host.

## The derivation

`fold_docket.py` folds the record at query time, with the chamber's
own semantics (Chamber._matters / docket, and the node host's
sandbox_view shaping): a matter opens, positions file against it, a
determination closes it. Standing is derived here, never stored.
Every exported entry's hash is recomputed during the fold (SHA-256
over the canonical JSON of the entry minus its hash field — the
chamber chain's form); one mismatch fails the fold.

## The record

`record/` is an export of the chamber chain
(`knowledge-chamber` Sandbox KV, `kv_assistant_chain.jsonl`), made by
`export_record.py`: every assistant-side entry of the three kinds the
fold consumes — matter_opened, position_filed, determination —
verbatim, in chain order, packed into segments named in
`record/index.json`. The index names the source chain, the export
rule, and the source head the export is complete through.

At this filing: 404 entries in 19 segments, complete through source
seq 1319, head `eb30b73d030883521ff8b114aae0cb4bebf5196f6d2adad8d89a7748d0b0b8ea`;
the fold gives 49 matters, 11 open, 38 determined — equal to the
chamber's own fold over the live chain, verified at build time.

Each entry keeps its full-chain seq and prev_hash, so completeness
against the source chain is checkable by comparing seq sets, and any
single entry re-verifies standalone.

## Advancing the record

The chamber chain grows by acts. The establishment act for this face
is: re-run `export_record.py` against the current chamber chain,
commit the new segments and index. The face then derives the new
standing at the next access; nothing else changes.

## Verify

```
python3 fold_docket.py record/
```

Expected: verdict MATCH, 49 matters, 11 open, 38 determined (at this
filing's record).
