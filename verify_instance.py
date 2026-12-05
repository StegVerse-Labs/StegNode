#!/usr/bin/env python3
"""Verify the production instance: the chain replays, every entry is a row
of the GEN 05 table, the trajectory passes through HELD and ends STANDING,
and the identity binding is the derivation the table digest and the birth
act determine. Standard library only."""
import json, hashlib, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
def canon(o): return json.dumps(o, sort_keys=True, separators=(',', ':')).encode()
es = [json.loads(l) for l in open(os.path.join(HERE, 'instance', 'chain.jsonl')) if l.strip()]
table = json.load(open(os.path.join(HERE, 'table', 'TRANSITION__TABLE__GEN05.json')))
prev, v = 'GENESIS', 'MATCH'
for e in es:
    if e['prev'] != prev or e['hash'] != hashlib.sha256(e['prev'].encode() + canon(e['content'])).hexdigest(): v = 'NON_MATCH'
    prev = e['hash']
rows = {(a['aspect'], r['from'], r['to']) for a in table['aspects'] for r in a['rows']}
st = {a['aspect']: a['initial'] for a in table['aspects']}
held = False; conf = True
for e in es:
    c = e['content']
    if (c['aspect'], c['from'], c['to']) not in rows: conf = False
    if c.get('index_in_pair') == 1: continue
    if c['from'] != st[c['aspect']]: conf = False
    st[c['aspect']] = c['to']
    if c['aspect'] == 'CROSSING' and c['to'] == 'HELD': held = True
ident = [e['content']['member']['identity'] for e in es if e['content'].get('member', {}).get('form') == 'identity_binding']
expect = hashlib.sha256((table['table_digest'] + '|' + 'production birth, StegVerse-Labs/StegNode').encode()).hexdigest()
ok = v == 'MATCH' and conf and held and st['STANDING'] == 'STANDING' and ident == [expect]
print('chain replay:', v, '| trajectory conformant:', conf, '| held crossing traversed:', held, '| ends STANDING:', st['STANDING'] == 'STANDING', '| identity is the derivation:', ident == [expect])
print('PRODUCTION INSTANCE:', 'CONFORMANT' if ok else 'NON_CONFORMANT')
sys.exit(0 if ok else 1)
