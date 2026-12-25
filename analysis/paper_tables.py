"""Tables and tests of the paper from the stored runs. Run tools/unpack.sh first, then: python3 paper_tables.py > ../results/paper_tables.txt"""
import sys, os, re, numpy as np
from scipy import stats
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'model')); import buildings as B
W = os.path.join(D, '..', 'work') + '/'; S = range(9000, 9030)
def res(p):
    t=open(p).read(); return [float(x) for x in re.search(r'^RESULT,(.*)$',t,re.M)[1].split(',')]
def old(c,s,tr='heavy'):
    v=np.full(40,np.nan); d='G' if c=='5c' else 'F'
    for b in range(6):
        p=f'{W}{d}/{s}_{c}_{tr}_{b}.out'
        if os.path.exists(p): v[[int(x) for x in open(p).readline().split(',')[1:]]]=res(p)
    assert not np.isnan(v).any(); return v
_ch={}
def new(tag,c,s):
    if (c,s) not in _ch: _ch[c,s]=B.select(s,c)[0]
    v=np.full(40,np.nan)
    for b in range(6):
        i=np.where(_ch[c,s]==b)[0]
        if len(i): x=res(f'{W}extra/{tag}-{c}-{s}-{b}.out'); assert len(x)==len(i); v[i]=x
    return v
def q10(V): return np.quantile(V,.1,axis=1)
def ci(d): n=len(d); return d.mean(),stats.t.ppf(.975,n-1)*d.std(ddof=1)/n**.5
def wil(d):
    # exact two-sided signed rank, Pratt, by convolution
    d=np.asarray(d); a=abs(d); r=stats.rankdata(a); k=d!=0; r2=np.rint(2*r[k]).astype(int); w=r2[d[k]>0].sum(); t=np.zeros(r2.sum()+1); t[0]=1
    for x in r2: t[x:]+=t[:-x].copy() if x else 0
    t/=t.sum(); return min(1,2*min(t[:w+1].sum(),t[w:].sum()))
def holm(p):
    o=np.argsort(p); m=len(p); r=np.zeros(m); c=0
    for k,i in enumerate(o): c=max(c,(m-k)*p[i]); r[i]=min(1,c)
    return r
def rec(x,h,o):
    rg=np.random.default_rng(1); B=rg.integers(len(x),size=(10000,len(x))); f=lambda i:(x[i].mean(-1)-h[i].mean(-1))/(o[i].mean(-1)-h[i].mean(-1))
    return 100*f(np.arange(len(x))),*np.percentile(100*f(B),[2.5,97.5])
def loss(o,h,name):
    m,w=ci(o-h); b=o.mean(); print(f'{name}: one by one {b:.1f}, after the cut {h.mean():.1f}, loss {100*m/b:.1f}% ({100*(m-w)/b:.1f} to {100*(m+w)/b:.1f}), worse in {(o>h).sum()} of {len(o)}, p={wil(o-h):.2g}')
def table(M,h,o,name):
    ks=list(M); p=[wil(M[k]-h) for k in ks]; hp=holm(p)
    for k,q in zip(ks,hp):
        m,w=ci(M[k]-h); r=rec(M[k],h,o); v='solves it' if r[0]>=90 and r[1]>200/3 else 'helps' if q<.05 and r[0]>=100/3 else 'worse' if q<.05 and r[0]<0 else 'no clear help'
        print(f'{name} {k}: {M[k].mean():.1f}, minus least busy block {m:+.1f} ({m-w:+.1f} to {m+w:+.1f}), Holm p={q:.2g}, recovery {r[0]:.0f}% ({r[1]:.0f} to {r[2]:.0f}) -> {v}')

C='0 1 2 3 4 5 5c 6 7'.split(); V={c:np.array([old(c,s) for s in S]) for c in C}; E={c:np.array([old(c,s,'evening')[B.downloads(s)] for s in S]) for c in C}
M={'S10':{c:q10(V[c]) for c in C},'mean':{c:V[c].mean(1) for c in C},'below20':{c:100*(V[c]<20).mean(1) for c in C},'downloads':{c:E[c].mean(1) for c in C}}
P={h:np.array([new('r200',f'p{h}',s) for s in S]) for h in (25,50,75)}
def main():
    n=0
    for c in C:
        for s in S:
            ch=B.select(s,c)[0]
            for b in range(6):
                i=list(np.where(ch==b)[0]); p=f"{W}{'G' if c=='5c' else 'F'}/{s}_{c}_heavy_{b}.out"
                assert (len(i)>0)==os.path.exists(p)
                if i: assert [int(x) for x in open(p).readline().split(',')[1:]]==i; n+=1
    print('channel selection of the model equals the stored runs:',n,'blocks')
    loss(M['S10']['0'],M['S10']['1'],'S10, 200 Mb/s'); loss(M['mean']['0'],M['mean']['1'],'mean speed, 200 Mb/s'); loss(M['downloads']['0'],M['downloads']['1'],'evening downloads')
    for k in M:
        print('\n'+k); print('  least busy block %.2f'%M[k]['1'].mean()); table({c:M[k][c] for c in ('0','2','3','4','5','6','7')},M[k]['1'],M[k]['0'],' '); print('  added:'); table({'5c':M[k]['5c']},M[k]['1'],M[k]['0'],' ')
    d=M['S10']['7']-M['S10']['6']; print('\nsecond look minus random wait: %.2f +- %.2f'%ci(d))
    print('median home',{c:round(float(np.median(V[c],axis=1).mean()),1) for c in C}); print('slowest download',{c:round(float(E[c].min(1).mean()),0) for c in C})
    print('minutes without Wi-Fi, mean',{c:round(float(np.mean([B.select(s,c)[1].mean() for s in S])),1) for c in C})
    R={c:np.array([[(B.select(s,c)[0]==b).sum() for b in range(6)] for s in S]) for c in ('0','1','5')}; print('routers per block',{c:R[c].mean(0).round(1).tolist() for c in R},'fullest',{c:round(float(R[c].max(1).mean()),1) for c in R},'emptiest',{c:round(float(R[c].min(1).mean()),1) for c in R})
    print('home values that are exactly zero:',sum(int((V[c]==0).sum()) for c in C)+sum(int((old(c,s,'evening')==0).sum()) for c in C for s in S),'of',2*len(C)*1200)
    print('\nLower load (added)')
    for tag,cs in(('r100',('0','1','5c','6','7')),('r50',('0','1'))):
        X={c:np.array([new(tag,c,s) for s in S]) for c in cs}; loss(q10(X['0']),q10(X['1']),tag+' S10'); loss(X['0'].mean(1),X['1'].mean(1),tag+' mean')
        if tag=='r100': table({c:q10(X[c]) for c in('5c','6','7')},q10(X['1']),q10(X['0']),tag)
    print('\nShare of homes that select again (added)'); table({h:q10(P[h]) for h in P},M['S10']['1'],M['S10']['0'],'%')
    for h in P:
        k=40*h//100; o=[B.home_order(s) for s in S]; f=lambda X,i:np.quantile(X[i][o[i][k:]],.1); d=np.array([f(P[h],i)-f(V['1'],i) for i in range(30)]); print(f'{h}%: homes that keep their block, S10 +'+'%.1f +- %.1f'%ci(d))
    Z=np.array([[np.quantile([v for b in range(6) for p in [f'{W}pilot/{s}_{c}_heavy_{b}.out'] if os.path.exists(p) for v in res(p)],.1) for c in ('one-by-one','power-cut')] for s in range(7500,7520)]); loss(Z[:,0],Z[:,1],'\npilot test, 20 other buildings, S10')
if __name__=='__main__': main()
