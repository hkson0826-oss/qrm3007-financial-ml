"""Retrieve the monthly predictor history as stored by ALFRED at each forecast origin."""
from download import root
import requests,pandas as pd,io,time,sys
from concurrent.futures import ThreadPoolExecutor
folder=root/'vintages';folder.mkdir(exist_ok=True)
def fetch(dates):
    keys=['UNRATE','INDPRO','PERMIT']
    file=folder/(dates[0]+'.csv')
    if file.exists():return
    u='https://alfred.stlouisfed.org/graph/alfredgraph.csv?id='+','.join(keys*len(dates))+'&vintage_date='+','.join(d for d in dates for k in keys)
    for n in range(3):
        try:
            r=requests.get(u,timeout=55);r.raise_for_status()
            x=pd.read_csv(io.BytesIO(r.content),index_col=0,parse_dates=[0],na_values='.')
            assert len(x.columns)==len(keys)*len(dates),len(x.columns)
            rows=[]
            for d in dates:
                t=pd.Timestamp(d).to_period('M')
                row={'date':str(t)}
                for k in keys:
                    s=x[k+'_'+d.replace('-','')].dropna()
                    for lag in ([1] if k=='UNRATE' else [1,13]):
                        row[k+str(lag)]=s.get((t-lag).to_timestamp(),float('nan'))
                rows.append(row)
            out=pd.DataFrame(rows);out.to_csv(file,index=False);print(dates[0],len(out.dropna()),flush=True)
            time.sleep(.8);return
        except Exception as e:print(dates[0],str(e)[:110],flush=True);time.sleep(2*(n+1))
if __name__=='__main__':
    ds=pd.date_range('2007-01-31','2024-12-31',freq='ME').strftime('%Y-%m-%d').tolist()
    chunks=[ds[i:i+3] for i in range(0,len(ds),3)]
    chunks.sort(key=lambda c:(c[0][:4] not in ('2007','2019','2024'),c[0]))
    with ThreadPoolExecutor(4) as pool:list(pool.map(fetch,chunks))


