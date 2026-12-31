"""Result plots of the paper (speed per behavior; load and share of routers): python3 paper_figures.py [OUTDIR]"""
import sys, os
import paper_tables as Fk
import numpy as np, matplotlib as mpl; mpl.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, FancyArrowPatch, Ellipse
mpl.rcParams.update({'font.family':'Liberation Sans','font.size':8,'axes.linewidth':.6,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,'xtick.major.width':.6,'ytick.major.width':.6})
INK='#1c2733'; MUT='#5b6773'; BL='#1f5fa8'; LB='#d6e4f3'; OR='#c8571b'; LO='#f6dfd0'; GR='#c9ced4'; LG='#eef0f2'; W=174/25.4
OUT=sys.argv[1] if len(sys.argv)>1 else '../results'
# ---- Fig 4 results per behavior
N={'0':'One by one\n(no cut)','1':'Least busy\nblock','2':'No radar\nblocks','3':'Random\nblock','4':'Start on\n36\u201348','5':'Periodic,\nin step','5c':'Periodic,\nrandom','6':'Random\nwait','7':'Second\nlook'}
o=['0','1','2','3','4','5','5c','6','7']; m=Fk.M['S10']
f,ax=plt.subplots(figsize=(W,2.5)); f.subplots_adjust(.075,.19,.995,.96); rg=np.random.default_rng(3)
for i,c in enumerate(o):
    v=m[c]; col=GR if c=='0' else (OR if c in('1','2','5') else BL); a,w=Fk.ci(v); ax.bar(i,a,.62,color={GR:GR,OR:LO,BL:LB}[col],ec={GR:MUT,OR:OR,BL:BL}[col],lw=.9,zorder=1,hatch='////' if c=='5c' else None)
    ax.scatter(i+rg.uniform(-.2,.2,30),v,s=4,c=MUT,alpha=.55,lw=0,zorder=2); ax.errorbar(i,a,w,c=INK,lw=1.1,capsize=2.5,capthick=1,zorder=3); ax.text(i+.35,a+(4 if c=='7' else 2.5)+(9 if c=='7' else 0),f'{a:.0f}',fontsize=8,color=INK,ha='left',va='bottom',zorder=4)
ax.axhline(m['0'].mean(),c=MUT,lw=.7,ls=(0,(4,3)),zorder=0); ax.set_xticks(range(9)); ax.set_xticklabels([N[c] for c in o],fontsize=7.5); ax.set_ylabel('Tenth-percentile speed (Mb/s)'); ax.set_ylim(0,212); ax.set_xlim(-.5,8.75); ax.tick_params(axis='x',length=0)
f.savefig(OUT+'/fig3.pdf'); plt.close(f)
# ---- Fig 5 load and share
S=range(9000,9030); nw=lambda t,c: Fk.q10(np.array([Fk.new(t,c,s) for s in S]))
f,(a1,a2)=plt.subplots(1,2,figsize=(W,2.35)); f.subplots_adjust(.075,.185,.99,.9,wspace=.25)
L=[50,100,200]; z=[nw('r50','0'),nw('r100','0'),m['0']]; h=[nw('r50','1'),nw('r100','1'),m['1']]
for k,(y,l,c,fc) in enumerate(((z,'one by one',MUT,GR),(h,'together after a cut',OR,LO))):
    for i in range(3):
        a,w=Fk.ci(y[i]); a1.bar(i+(k-.5)*.36,a,.34,color=fc,ec=c,lw=.9,label=l if i==0 else None); a1.errorbar(i+(k-.5)*.36,a,w,c=INK,lw=1,capsize=2.5)
for i in range(3): a1.text(i,(171,115,65)[2-i],'loss %.1f%%'%(100*(z[i]-h[i]).mean()/z[i].mean()),ha='center',fontsize=8,color=INK)
a1.set_xticks(range(3)); a1.set_xticklabels(L); a1.set_xlabel('Demand of every home (Mb/s)'); a1.set_ylabel('Tenth-percentile speed (Mb/s)'); a1.set_ylim(0,195); a1.legend(frameon=False,fontsize=8,loc='upper left',handlelength=1.2); a1.set_title('(a) Load',fontsize=8.5,loc='left',pad=3)
sh=[0,25,50,75,100]; y=[m['1'],nw('r200','p25'),nw('r200','p50'),nw('r200','p75'),m['5c']]; A=[Fk.ci(v) for v in y]
a2.errorbar(sh,[a for a,_ in A],[w for _,w in A],c=BL,lw=1.6,marker='o',ms=5,capsize=3,label='all homes')
pm=[Fk.B.home_order(s) for s in S]; B=[Fk.ci(np.array([np.quantile(Fk.V['1'][i],.1) for i in range(30)]))]; 
for q in (25,50,75):
    P=np.array([Fk.new('r200',f'p{q}',s) for s in S]); B.append(Fk.ci(np.array([np.quantile(P[i][pm[i][40*q//100:]],.1) for i in range(30)])))
a2.errorbar(np.array(sh[:4])+1.5,[b for b,_ in B],[w for _,w in B],c=OR,lw=1.3,ls='--',marker='s',ms=4.5,mfc='white',capsize=3,label='homes that keep their first choice')
a2.axhline(m['0'].mean(),c=MUT,lw=.8,ls=(0,(4,3))); a2.text(101,m['0'].mean()+2,'one by one',fontsize=7.5,color=MUT,ha='right',va='bottom') if False else a2.text(0,m['0'].mean()+3,'one-by-one start',fontsize=8,color=MUT,va='bottom')
a2.set_xticks(sh); a2.set_xlabel('Homes that choose again at a random moment (%)'); a2.set_ylim(0,195); a2.legend(frameon=False,fontsize=8,loc='lower right'); a2.set_title('(b) Share of homes, 200 Mb/s',fontsize=8.5,loc='left',pad=3)
f.savefig(OUT+'/fig5.pdf'); plt.close(f)
