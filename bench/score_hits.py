#!/usr/bin/env python3
"""Session-level score of a recall-eval hits file, such as the ones funes publishes.
usage: score_hits.py QUESTIONS HITS"""
import json, sys, statistics as st
Q = {q['id']: {g['session_id'] for g in q['gold']} for q in map(json.loads, open(sys.argv[1]))}; r, c = [], []
for h in map(json.loads, open(sys.argv[2])):
    s = list(dict.fromkeys(m['session_id'] for hit in h['hits'] for m in hit)); r.append(next((i + 1 for i, x in enumerate(s) if x in Q[h['id']]), 99)); c.append(h['chars'])
n = len(r); print(f"{n} questions  first {100 * sum(x == 1 for x in r) / n:.0f}%  top5 {100 * sum(x <= 5 for x in r) / n:.0f}%  tokens {st.median(c) / 4:.0f}")
