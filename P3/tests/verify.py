import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from run import *
L=pd.read_csv(out/'ledger.csv');W=pd.read_csv(out/'weights.csv')
assert np.allclose(W[names].sum(axis=1),1) and W[names].min().min()>=0
N=pd.read_csv(out/'net.csv',index_col='Date',parse_dates=[0])
for t in ['2010-12-31','2019-12-31','2024-12-31']:
    past=p.loc[:t].tail(253).pct_change(fill_method=None).iloc[1:]
    assert np.allclose(all_rules(past.cov().to_numpy()),W.loc[W.Date==t,names])
for (split,method),g in L.groupby(['split','Strategy']):
    prev=np.zeros(20)
    for row in g.itertuples():
        assert p.index[p.index.get_loc(row.Signal)+1]==pd.Timestamp(row.Trade)
        w=W.loc[(W.Strategy==method)&(W.Date==row.Signal),names].values[0]
        mult=(p.loc[row.End]/p.loc[row.Trade]).fillna(1).values
        prevCost=.0005*sum(abs(w-prev))
        assert abs(prevCost-row.Cost)<1e-10
        assert abs(w@mult-1-row.Gross)<1e-9
        prev=w*mult/(w@mult)
        path=N.loc[row.Trade:row.End,method]
        path=path[path.index>pd.Timestamp(row.Trade)]
        assert abs((1+path).prod()-(1-row.Cost)*(1+row.Gross))<1e-9
print('All ledger rows and three truncated histories passed')
