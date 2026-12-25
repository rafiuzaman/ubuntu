"""Buildings, start of the routers and channel selection (event model). 40 homes, 5 floors, six 80 MHz blocks."""
import heapq, numpy as np
DW = .11                      # time per channel in a scan, s
CFG80=dict(nb=6,first=[0,4,8,12,16,20],sub=4,tot=25,sil=[0,60,60,60,60,0],beacon=.4,free=(0,5))

def building(seed,n=40,sh=6.,expo=30.,floor=13.):
    k=2; rg=np.random.default_rng(seed); fl=np.arange(n)//8; cx=(np.arange(n)%8)//2*10.; cy=(np.arange(n)%8)%2*10.
    ap=np.c_[cx+10*rg.random(n),cy+10*rg.random(n),3*fl+1.]; st=np.repeat(np.c_[cx,cy,3*fl+1.],k,0)+np.c_[10*rg.random((n*k,2)),np.zeros(n*k)]
    p=np.r_[ap,st]; f=np.r_[fl,np.repeat(fl,k)]; d=np.maximum(1,np.linalg.norm(p[:,None]-p[None],axis=2)); L=20*np.log10(5210)-28+expo*np.log10(d)+floor*abs(f[:,None]-f[None]); S=np.triu(sh*rg.standard_normal(L.shape),1); return L+S+S.T

def boots(seed,n=40,lo=30.,hi=90.):
    rg=np.random.default_rng([seed,1]); md=rg.integers(3,size=n); mt=rg.uniform(lo,hi,3); return mt[md]+5*rg.random(n), rg.permutation(n)*1000.

def restart(rg,H,boot,rule,on0=None,ch0=None,tend=None,wait=600.,looks=3,w2=60.,bg=240.,period=900.,nfsd=1.,rules=None,cfg=None,phase=False):
    """Event model. rule: acs, nodfs, random, bgmove, again, wait, second. Returns channel, minutes without Wi-Fi, number of changes after the first choice.
    rules: optional list with one rule per router (mixed products); on0/ch0: routers that never lost power keep channel ch0."""
    cfg=cfg or CFG80; NB,FI,SUB,TOT,SIL,BB,FREE=[cfg[k] for k in "nb first sub tot sil beacon free".split()]; TS=5*TOT*DW; n=len(boot); R=[rule]*n if rules is None else list(rules)
    u=rg.random(n); nf=np.round(-95+nfsd*rg.standard_normal((n,TOT))); rnd=rg.integers(NB,size=n); u2=rg.random((n,looks+1)); base=10**(nf/5); rg2=np.random.default_rng(int(rnd.sum())+77)
    boot=boot+np.array([wait*u[i] if R[i]=='wait' else 0. for i in range(n)]); lost=np.array([wait*u[i] if R[i]=='wait' else 0. for i in range(n)])
    seg=[[] for _ in range(n)]                     # [block, on from, on until]
    if on0 is not None:
        for i in np.where(on0)[0]: seg[i].append([int(ch0[i]),-1e9,np.inf]); lost[i]=0
    nb=[np.where(H[i])[0] for i in range(n)]; changes=np.zeros(n,int); done={}
    def look(i,t0,allow=None):                 # factors of the six blocks from a look that starts at t0 (called at its end)
        fac=np.full(NB,np.inf); allow=range(NB) if allow is None else allow
        for q in allow:
            s=0.
            for v in range(SUB):
                c=FI[q]+v; busy=0.
                if v==0:
                    tm=t0+DW*(c+TOT*np.arange(5)); m=np.zeros(5)
                    for j in nb[i]:
                        for b,x,y in seg[j]:
                            if b==q: m+=(tm>=x)&(tm<y)
                    for z in m: busy+=min(1,BB/110*z)/5
                s+=base[i,c]+busy
            fac[q]=s
        return fac
    ev=[]; cnt=0
    def push(t,i,what,arg=None):
        nonlocal cnt; heapq.heappush(ev,(t,cnt,i,what,arg)); cnt+=1
    for i in np.argsort(boot,kind='stable'):
        if on0 is not None and on0[i]: continue
        if R[i]=='random': b=rnd[i]; seg[i].append([b,boot[i]+SIL[b],np.inf]); lost[i]+=SIL[b]
        elif R[i]=='fixed': seg[i].append([0,boot[i],np.inf])
        elif R[i]=='bgmove': seg[i].append([0,boot[i],np.inf]); push(boot[i]+bg+TS,i,'move',boot[i]+bg)
        else: push(boot[i]+TS,i,'first',boot[i])
    end=tend if tend is not None else np.inf
    while ev:
        t,_,i,what,t0=heapq.heappop(ev)
        if t>end: break
        if what=='first':
            b=int(np.argmin(look(i,t0,FREE if R[i]=='nodfs' else None))); lost[i]+=TS
            if R[i]=='second' and SIL[b]: lost[i]+=SIL[b]; done[i]=[b,1]; d=w2*u2[i,0]; lost[i]+=d; push(t+SIL[b]+d+TS,i,'second',t+SIL[b]+d)
            else: seg[i].append([b,t+SIL[b],np.inf]); lost[i]+=SIL[b]
            if R[i]=='again': ph=period*(rg2.random() if phase else 1); push(boot[i]+max(ph,200)+TS,i,'again',boot[i]+max(ph,200))
        elif what=='second':                       # second look after the silent minute; at most `looks` of them
            f=look(i,t0); lost[i]+=TS; b,m=done[i]; q=int(np.argmin(f))
            if f[q]>=f[b] or q==b: seg[i].append([b,t,np.inf])
            elif not SIL[q]: seg[i].append([q,t,np.inf])
            elif m>=looks: seg[i].append([q,t+SIL[q],np.inf]); lost[i]+=SIL[q]
            else: d=w2*u2[i,m]; lost[i]+=SIL[q]+d; done[i]=[q,m+1]; push(t+SIL[q]+d+TS,i,'second',t+SIL[q]+d)
        elif what in('move','again'):
            f=look(i,t0); b=seg[i][-1][0]; q=int(np.argmin(f))
            if f[q]<f[b]:
                seg[i][-1][2]=t; s=0 if what=='move' else SIL[q]; seg[i].append([q,t+s,np.inf]); lost[i]+=s; changes[i]+=1
            if what=='again': push(t0+period+TS,i,'again',t0+period)
    return np.array([s[-1][0] for s in seg]),lost/60,changes

RULES = {'0': 'one by one', '1': 'least busy block', '2': 'no radar blocks', '3': 'random block', '4': 'start on 36-48', '5': 'periodic, in step',
         '5c': 'periodic, random', '6': 'random wait', '7': 'second look', 'p25': '25% choose again', 'p50': '50% choose again', 'p75': '75% choose again'}
def home_order(s):                     # nested draws: the first 10 homes are the 25%, the first 20 the 50%, ...
    return np.random.default_rng([s, 31]).permutation(40)
def downloads(s):                      # evening case: the ten homes that download
    a = np.zeros(40, bool); a[np.random.default_rng([s, 4]).choice(40, 10, False)] = True; return a
def select(s, rule):
    """Block of every router, minutes without Wi-Fi in the first hour, and the loss matrix (40 routers, then 80 clients)."""
    L = building(s); H = (23 - L[:40, :40] >= -82); np.fill_diagonal(H, 0); cut, single = boots(s); g = np.random.default_rng([s, 2 if rule == '0' else 3])
    if rule == '0': r = restart(g, H, single, 'acs')
    elif rule == '1': r = restart(g, H, cut, 'acs')
    elif rule == '2': r = restart(g, H, cut, 'nodfs')
    elif rule == '3': r = restart(g, H, cut, 'random')
    elif rule == '4': r = restart(g, H, cut, 'bgmove')
    elif rule == '5': r = restart(g, H, cut, 'again', tend=3600.)
    elif rule == '5c': r = restart(g, H, cut, 'again', tend=3600., phase=True)
    elif rule == '6': r = restart(g, H, cut, 'wait', wait=600.)
    elif rule == '7': r = restart(g, H, cut, 'second', w2=30., looks=3)
    else:
        k = ['acs'] * 40
        for i in home_order(s)[:40 * int(rule[1:]) // 100]: k[i] = 'again'
        r = restart(g, H, cut, None, tend=3600., rules=k, phase=True)
    return r[0], r[1], L
