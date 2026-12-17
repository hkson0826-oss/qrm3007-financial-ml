from pathlib import Path
import numpy as np,pandas as pd,xgboost as xgb
root=Path(__file__).resolve().parents[1];out=root/'models'
d=pd.read_csv(out/'vintage.csv',index_col=0)
y=pd.read_csv(root/'data/USREC.csv',parse_dates=[0],index_col=0).USREC
y.index=y.index.to_period('M')
for year in range(2007,2025):
    part=d[d.index.str.startswith(str(year))]
    model=xgb.XGBClassifier(n_jobs=1);model.load_model(out/f'{year}.json')
    x=part[['T10Y3M','BAA10Y','UNRATE','INDPRO','PERMIT']]
    assert np.allclose(model.predict_proba(x)[:,1],part.XGB)
    for date,row in part.iterrows():
        t=pd.Period(date,freq='M')
        assert row.event==y.loc[t+1:t+12].max()
        assert pd.Period(row.trainEnd,freq='M')+37<pd.Period(str(year)+'-01',freq='M')
print('Verified all labels, training cutoffs and stored XGBoost forecasts')
