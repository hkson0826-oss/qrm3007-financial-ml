from run import *
app=base/'app';app.mkdir(exist_ok=True)
def replay(start,end):
    x=p.loc[start:end]
    assert not x.isna().any().any()
    return (x/x.iloc[0]).round(7).values.tolist()
archive=np.load(out/'covs.npz')
data={'assets':names,'cov':{d:(archive[d]*252).round(12).tolist() for d in archive.files if d>='2020-12-31'},
      'stress':[replay('2007-12-31','2008-12-31'),replay('2020-02-19','2020-03-23')]}
(app/'snapshot.js').write_text('const snapshot='+json.dumps(data,separators=(',',':'),allow_nan=False)+';',encoding='utf8')
print(len(data['cov']))
