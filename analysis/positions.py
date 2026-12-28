"""Distribution of the speeds and position of the slow homes (Section 5.1, 5.2 and 5.4 of the paper). Descriptive, made after the results were known.
Run tools/unpack.sh first, then: python3 positions.py > ../results/positions.txt"""
from paper_tables import *
HEAR=-76.; PTX=23.                                              # carrier sensing level and transmit power of a router, dBm
def groups(c):
    """0: the router hears no router on its block; 1: it hears one or more which all hear each other; 2: at least two of them do not hear each other"""
    g=np.zeros((30,40),int)
    for n,s in enumerate(S):
        h=PTX-B.building(s)[:40,:40]>=HEAR; ch=B.select(s,c)[0]
        for i in range(40):
            nb=[j for j in range(40) if j!=i and h[i,j] and ch[j]==ch[i]]
            g[n,i]=0 if not nb else 2 if any(not h[a,b] for a in nb for b in nb if a<b) else 1
    return g
if __name__=='__main__':
    for c in C:
        g=groups(c); v=V[c]; n=np.array([np.bincount(B.select(s,c)[0],minlength=6) for s in S]); e=E[c]
        print(f'{c}: homes in groups 0/1/2',*[f'{100*(g==k).mean():.1f}%' for k in range(3)],'mean speed',*[f'{v[g==k].mean():.0f}' if (g==k).any() else '-' for k in range(3)],
              f'| below 100 Mb/s {100*(v<100).mean():.1f}%, of these in the middle {100*(g[v<100]==2).mean():.0f}% | below 20: {(v<20).sum()}, in the middle {(g[v<20]==2).sum()}',
              '| routers per block',n.mean(0).round(1),f'fullest {n.max(1).mean():.1f} emptiest {n.min(1).mean():.1f}',f'| evening mean {e.mean():.0f} slowest {e.min(1).mean():.0f} fastest {e.max(1).mean():.0f} below 100 {100*(e<100).mean():.1f}%')
    d=V['0']-V['1']; print(f'same home, one by one minus common start: more than 50 lost {100*(d>50).mean():.0f}%, more than 50 gained {100*(d<-50).mean():.0f}%, at most 10 changed {100*(abs(d)<=10).mean():.0f}%')
    r=(M['S10']['0']-M['S10']['1'])/M['S10']['0']; print(f'loss of S10 by building: {100*r.min():.0f} to {100*r.max():.0f}%'); f=np.arange(40)//8
    print('tenth percentile of the homes of a floor after the common start',[round(float(np.quantile(V['1'][:,f==k],.1))) for k in range(5)])
