"""make_layout.py BUILDING RULE TRAFFIC BLOCK FILE -- input file of one ns-3 run. TRAFFIC: heavy (200 Mb/s), 100, 50 or evening."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'model'))
import numpy as np, buildings as B
s, rule, tr, b, out = int(sys.argv[1]), sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
ch, _, L = B.select(s, rule); ids = np.where(ch == b)[0]
if not len(ids): sys.exit('no router on this block')
ix = np.r_[ids, [40 + 2 * h + q for h in ids for q in (0, 1)]]
rate = np.where(B.downloads(s)[ids], 1200, 10) if tr == 'evening' else np.full(len(ids), 200 if tr == 'heavy' else int(tr))
with open(out, 'w') as h: h.write(f'{len(ids)} 2\n' + ' '.join(map(str, rate)) + '\n'); np.savetxt(h, L[np.ix_(ix, ix)], fmt='%.2f')
print('homes', *ids)
