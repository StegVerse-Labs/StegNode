#!/usr/bin/env python3
"""The production StegNode run: the generator emits the node from the
GEN 05 table alone; the emitted node is then driven through its full
trajectory including the held crossing - denied, HELD, re-presented,
admitted - then claimed, stood by replay of its own chain, and released.
Nothing is resident after the release; what stands is this record."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = os.path.join(HERE, 'table', 'TRANSITION__TABLE__GEN05.json')
INST = os.path.join(HERE, 'instance')
NODE = os.path.join(INST, 'node.py')
def sh(*a): return subprocess.run([sys.executable, *a], capture_output=True, text=True).stdout.strip()
print(sh(os.path.join(HERE, 'generate_node.py'), TABLE, INST))
def run(*a): return sh(NODE, *a)
print('genesis:', run('genesis', 'production birth, StegVerse-Labs/StegNode'))
print('ingress:', run('ingress', json.dumps({'act': 'production crossing'})))
print('read:', run('read'))
print('cross denied:', run('cross', 'deny', 'production destination'))
print('cross admitted on re-presentation:', run('cross', 'admit', 'production destination'))
print('claim:', run('claim', 'the production node stands'))
print('standing:', run('standing'))
print('release:', run('release'))
