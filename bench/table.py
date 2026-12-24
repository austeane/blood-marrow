#!/usr/bin/env python3
"""Print the totals of saved results. usage: python3 table.py [RESULTS_DIR]     (default: results/, the published ones)"""
import glob, json, os, statistics as st, sys
R = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)) + '/results'
for f in sorted(glob.glob(R + '/**/*.json', recursive=True)):
    x = json.load(open(f)); name = os.path.relpath(f, R)[:-5]; share = lambda r, c: f'{100 * sum(map(c, r)) / len(r):3.0f}%'
    if 'styles' in x:
        for style, r in x['styles'].items():
            print(f"{name:34} {style:8} first {share(r, lambda q: q['rank'] == 1)}  top 5 {share(r, lambda q: q['rank'] <= 5)}  answer shown {share(r, lambda q: q['seen'])}  after opening {share(r, lambda q: q['opened'])}  tokens {st.median(q['chars'] for q in r) / 4:5.0f} / {st.median(q['chars_opened'] for q in r) / 4:5.0f}")
    elif 'rows' in x:
        r = x['rows']; n = lambda g: sum(q['grade'] == g for q in r); d = [q['dollars'] for q in r if q['dollars']]
        print(f"{name:34} right {n('CORRECT')}  partly {n('PARTLY')}  wrong {n('WRONG')}  not found {n('NOTFOUND')}  of {len(r)}   tokens read {st.median(q['read'] for q in r):6.0f}   cents, median {100 * st.median(d):5.1f}   dollars in all {sum(d):.2f}")
    elif 'totals' in x: print(f"{name:34} {x['totals']}")
    else:
        for way, r in x.items(): print(f"{name:34} {way:13} answer shown {share(r, lambda q: q['shown'])}  tokens {st.median(q['tokens'] for q in r):5.0f}")
