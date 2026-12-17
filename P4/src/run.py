"""Expanding-window probability forecasts. No parameters selected on evaluation data."""
from pathlib import Path
import pandas as pd,numpy as np,json
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import brier_score_loss,average_precision_score
import xgboost as xgb
base=Path(__file__).resolve().parents[1];root=base/'data';out=base/'models';out.mkdir(exist_ok=True)
features=['T10Y3M','BAA10Y','UNRATE','INDPRO','PERMIT']
names=['Rate','Curve','Logit','XGB']
def load(code):
    s=pd.read_csv(root/(code+'.csv'),index_col=0,parse_dates=[0])
    return s.groupby(s.index.to_period('M')).mean()
def inputs():
    raw=pd.concat([load(k) for k in features+['USREC']],axis=1)
    def transform(t):
        x=t.shift(1).copy()
        for k in features[-2:]:
            x[k]=(t[k]/t[k].shift(12)-1).shift(1)*100
        return x
    latest=transform(raw[features]).loc['1986-02':'2024-12']
    vintage=latest.copy()
    early=transform(load('base2006'))
    # Early training history uses the single vintage actually available before first refit.
    vintage.loc[:'2006-11',features[2:]]=early.reindex(vintage.loc[:'2006-11'].index)[features[2:]]
    vintage.loc['2006-12':,features[2:]]=np.nan
    vs=pd.concat(pd.read_csv(f) for f in sorted((root/'vintages').glob('*.csv'))).set_index('date')
    vs.index=pd.PeriodIndex(vs.index,freq='M')
    assert vs.index.is_unique
    vintage.loc[vs.index,'UNRATE']=vs.UNRATE1
    for k in features[-2:]:
        vintage.loc[vs.index,k]=(vs[k+'1']/vs[k+'13']-1)*100
    print('vintages',len(vs),'missing',list(map(str,vintage.loc['2007':].index[vintage.loc['2007':].isna().any(axis=1)])))
    y=raw.USREC.rolling(12).max().shift(-12)
    return vintage,latest,y,raw.USREC
def predict(x,y,tag):
    rows=[];configs={}
    for year in range(2007,2025):
        jan=pd.Period(str(year)+'-01',freq='M')
        # Require a complete 12m label, a further 24 months and a one-month gap.
        train=x.loc[:jan-38].dropna();test=x[x.index.year==year].dropna()
        assert train.index.max()+12+24<jan-1
        if test.empty: continue
        yt=y.loc[train.index].astype(int)
        scaler=StandardScaler().fit(train)
        a,b=scaler.transform(train),scaler.transform(test)
        pred=[np.repeat(yt.mean(),len(b))]
        linear=[]
        for size in [1,5]:
            fit=LogisticRegression(C=.2,max_iter=500).fit(a[:,:size],yt)
            pred.append(fit.predict_proba(b[:,:size])[:,1])
            linear.append([fit.intercept_[0],*fit.coef_[0]])
        model=xgb.XGBClassifier(n_estimators=60,max_depth=2,learning_rate=.05,
             reg_lambda=3,min_child_weight=4,n_jobs=1,random_state=3007)
        model.fit(train,yt);pred.append(model.predict_proba(test)[:,1])
        shap=model.get_booster().predict(xgb.DMatrix(test),pred_contribs=True)
        assert np.allclose(1/(1+np.exp(-shap.sum(1))),pred[-1],atol=1e-6)
        if tag=='vintage':
            model.save_model(out/f'{year}.json')
            configs[year]=dict(mean=scaler.mean_.tolist(),scale=scaler.scale_.tolist(),models=linear)
        for i,t in enumerate(test.index):
            rows.append([str(t),int(y[t]),len(train),str(train.index[-1]),*test.loc[t].values,*[p[i] for p in pred],*shap[i]])
    df=pd.DataFrame(rows,columns=['date','event','N','trainEnd']+features+names+['s'+k for k in features]+['bias']).set_index('date')
    df.to_csv(out/(tag+'.csv'))
    if tag=='vintage':(out/'linear.json').write_text(json.dumps(configs))
    return df
def evaluate(v,l):
    rows=[];cal=[]
    for sample,a in [('all',v),('test',v.loc['2016':]),('latest matched',l.loc[v.loc['2016':].index]),('pre 2016',v.loc[:'2015-12'])]:
        for k in names:
            y=a.event;p=a[k]
            rows.append([sample,k,len(y),y.sum(),brier_score_loss(y,p),average_precision_score(y,p),sum((p>=.3)&(y==0)),sum((p<.3)&(y==1))])
            for lo,hi in [(0,.1),(.1,.3),(.3,.5),(.5,1.01)]:
                mask=(p>=lo)&(p<hi)
                if mask.sum():cal.append([sample,k,lo,hi,mask.sum(),p[mask].mean(),y[mask].mean()])
    scores=pd.DataFrame(rows,columns='sample model months positive Brier AP false_alarm missed'.split())
    print(scores.to_string(index=False));scores.to_csv(out/'scores.csv',index=False)
    pd.DataFrame(cal,columns='sample model lo hi n predicted actual'.split()).to_csv(out/'calibration.csv',index=False)
    a=v.loc['2016':];delta=(a.XGB-a.event)**2-(a.Logit-a.event)**2
    rng=np.random.default_rng(3007);n=len(delta)
    indices=(rng.integers(n,size=(2000,(n+11)//12,1))+np.arange(12))%n
    ci=np.quantile(delta.to_numpy()[indices.reshape(2000,-1)[:,:n]].mean(1),[.025,.975])
    print('XGB-Logit Brier CI',ci,'non-event delta',delta[a.event==0].mean())
    pd.DataFrame([dict(lo=ci[0],hi=ci[1],non_event=delta[a.event==0].mean())]).to_csv(out/'uncertainty.csv',index=False)
if __name__=='__main__':
    x,z,y,rec=inputs();v=predict(x,y,'vintage');l=predict(z,y,'latest')
    evaluate(v,l)
    print(v.reindex(['2007-06','2019-12']).T)
    app=base/'app';app.mkdir(exist_ok=True)
    data=dict(v=v.to_dict('index'),latest=l.XGB.to_dict(),keys=features)
    (app/'snapshot.js').write_text('const macro='+json.dumps(data,allow_nan=False,separators=(',',':'))+';',encoding='utf8')
