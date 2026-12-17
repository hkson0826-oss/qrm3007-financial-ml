from model import *
from pathlib import Path
import pandas as pd, json
from scipy.stats import norm,skew,kurtosis
from threadpoolctl import threadpool_limits
base=Path(__file__).resolve().parents[1]
out=base/'models';out.mkdir(exist_ok=True)
p=pd.read_csv(base/'data/prices.csv',index_col=0,parse_dates=True)
r=p.pct_change(fill_method=None)
names=list(p.columns)
idx=np.flatnonzero(p.index.month[:-1]!=p.index.month[1:])
idx=idx[idx>=252]
def fit():
    fitted=[]
    for i in list(idx)+[len(p)-1]:
        t=r.iloc[i-251:i+1].dropna(axis=1)
        assert len(t)==252
        c=t.cov().to_numpy()
        w=np.zeros((7,20))
        w[:,p.columns.get_indexer(t.columns)]=all_rules(c)
        assert np.allclose(w.sum(1),1) and w.min()>=0
        fitted.append((i,w,c,list(t.columns)))
    return fitted

def score(ret,turn,concentration):
    # DSR uses daily Sharpe estimates, the observed dispersion over seven rules,
    # and seven trials even when the rules are correlated. IID approximation.
    v=ret.std(ddof=1);sr=ret.mean()/v
    n=len(ret); wealth=(1+ret).cumprod()
    dd=wealth/wealth.cummax().clip(lower=1)-1
    benchmark=sr.std(ddof=1)*(.422784*norm.ppf(1-1/7)+.577216*norm.ppf(1-1/(7*np.e)))
    dsr=norm.cdf((sr-benchmark)*np.sqrt(n-1)/np.sqrt(1-skew(ret)*sr+(kurtosis(ret,fisher=False)-1)*sr**2/4))
    return pd.DataFrame(dict(CAGR=wealth.iloc[-1]**(252/n)-1,Vol=v*np.sqrt(252),Sharpe=sr*np.sqrt(252),MDD=dd.min(),Turnover=turn,HHI=concentration,DSR=dsr))

def simulate(fits):
    records=[];ledger=[];weights=[];daily=[]
    for i,w,_,_ in fits:
        for lab,a in zip(rules,w):weights.append([p.index[i].date(),lab,*a])
    for label,lo,hi in [('development',2005,2015),('validation',2016,2019),('test',2020,2025)]:
        # A full holding interval runs after execution close through next execution close.
        # Drop cross-boundary and incomplete intervals. Restart each split in cash.
        prev=np.zeros((7,20));rets=[];costs=[];turn=[];hhi=[]
        for (i,w,_,_), (j,*_) in zip(fits,fits[1:]):
            a=i+1;b=j+1
            if b>=len(p) or p.index[a].year<lo or p.index[b].year>hi:continue
            assert not p.iloc[a:b+1,np.flatnonzero(w.sum(0)>0)].isna().any().any()
            path=(p.iloc[a:b+1]/p.iloc[a]).fillna(1).to_numpy()
            values=path@w.T
            trades=abs(w-prev).sum(1)
            dif=values[1:]/values[:-1]-1
            rets.append(pd.DataFrame(dif,index=p.index[a+1:b+1],columns=rules))
            cost=np.zeros_like(dif);cost[0]=trades
            costs.append(cost)
            if len(rets)>1:turn.append(trades/2)
            hhi.append((w**2).sum(1))
            for k,name in enumerate(rules):
                ledger.append([label,name,p.index[i].date(),p.index[a].date(),p.index[b].date(),trades[k],trades[k]*.0005,values[-1,k]-1])
            prev=w*path[-1]/values[-1,:,None]
        gross=pd.concat(rets);cost=np.vstack(costs)
        for bp in (0,5,10):
            net=(gross+1)*(1-cost*bp/10000)-1
            s=score(net,np.mean(turn,axis=0),np.mean(hhi,axis=0))
            s.index.name='Strategy';s['split']=label;s['bp']=bp
            records.append(s.reset_index())
            if bp==5:
                daily.append(net)
                print(label,net.index[0],net.index[-1],len(net),len(rets),s.round(4).to_string())
                if label=='test':bootstrap(net)
    pd.concat(records).to_csv(out/'metrics.csv',index=False)
    pd.concat(daily).to_csv(out/'net.csv',index_label='Date')
    pd.DataFrame(weights,columns=['Date','Strategy']+names).to_csv(out/'weights.csv',index=False)
    pd.DataFrame(ledger,columns=['split','Strategy','Signal','Trade','End','Traded','Cost','Gross']).to_csv(out/'ledger.csv',index=False)

def bootstrap(net):
    rng=np.random.default_rng(3007);n=len(net);a=net.to_numpy()
    samples=[]
    for _ in range(2000):
        starts=rng.integers(0,n,(n+20)//21)
        sample=a[((starts[:,None]+np.arange(21))%n).ravel()[:n]]
        vols=sample.std(axis=0,ddof=1)*np.sqrt(252)
        samples.append([vols[2]-vols[0],vols[2]-vols[1],vols[5]-vols[2]])
    ci=pd.DataFrame(samples,columns=['HRP-EW','HRP-GMV','RMT-HRP']).quantile([.025,.975])
    print(ci);ci.to_csv(out/'paired_ci.csv')

if __name__=='__main__':
    with threadpool_limits(limits=1):
        fits=fit()
        simulate(fits)
        np.savez_compressed(out/'covs.npz',**{str(p.index[i].date()):c for i,w,c,cols in fits if len(cols)==20})
