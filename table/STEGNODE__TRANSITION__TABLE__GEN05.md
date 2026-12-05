# StegNode Transition Table GEN 05

Table digest: `sha256:c96bb790ad7cef1f81ea005d5ec780808991a0265503dcccbf4ef0faf4d7a5ca`
Machine form: `TRANSITION__TABLE__GEN05.json` (13 rows, 5 aspects). Checker: `check_table_gen05.py` — TABLE CONFORMANT.

## What GEN 05 is

GEN 04's rows stand verbatim — every row digest identical, no trajectory changes. GEN 05 adds the declaration layer whose absence CC-B's strict structural testing measured (KV__1135__CC-B): of 85 structural mutations against GEN 04, six survived —

1. DELETE_ROW CROSSING #1 (INSIDE→OUTSIDE)
2. DELETE_ROW CROSSING #3 (HELD→OUTSIDE)
3. DELETE_ROW CROSSING #4 (HELD→INSIDE)
4. DELETE_ROW STANDING #2 (CLAIMED→STANDING)
5. DELETE_ROW STANDING #3 (CLAIMED→NOT_STANDING)
6. UNDECLARE_TERMINAL CROSSING: HELD

Governing gaps, in CC-B's naming: G-1, missing required transition declarations; G-4, missing structural binding of HELD's required exits and terminal standing. GEN 04's digest-bound integrity (85/85) is untouched and its filed segments stand as filed.

## The cure

Per aspect, in CC-B's proposed form:

- **Exit declarations** — one `(aspect, from, required_to[])` per from-state, declaring the exits that must exist. The checker enforces the mirror exactly: the declared set must equal the row-exit set of that from-state, for every from-state. A deleted row, a deleted declaration, or a shrunk/spurious `required_to` each break the mirror and fail.
- **Terminal bindings** — every state in an aspect's `terminals` carries exactly one binding to its structural role (resting / sink / held), and every binding must resolve: a binding that declares exits requires the exit declaration and the rows; a sink binding forbids exits. Undeclaring HELD as a terminal leaves its binding dangling; deleting the binding leaves HELD unbound. Both fail.

HELD→INSIDE is declared as what CC-B named it: a withdrawal by the assertor, one of HELD's declared exits — not a door refusal, and not forced into an allow/refuse pair.

## Evidence

- GEN 05 self-check: TABLE CONFORMANT (all GEN 04 checks plus the declaration layer).
- Mutation battery (this seat's checker): the six original survivors — all KILLED. Six further mutations aimed at the declaration structures themselves (delete declaration, shrink `required_to`, delete terminal binding, spurious `required_to`, rebind HELD as a sink, delete all declarations of an aspect) — all KILLED. 12/12.
- Instance: a StegNode generated from GEN 05 alone ran the held-crossing trajectory (deny → HELD → re-presentation → OUTSIDE), 11 entries, replay MATCH, standing derived by replay.

CC-B has committed to rerunning its full check / replay / attack corpus against GEN 05 within one cycle of this filing; the 85/85 strict target is theirs to grade. GEN 05's own claim is bounded to the evidence above.
