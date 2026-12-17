"""Freeze adjusted closes from Yahoo Finance. Use --yf to try yfinance first."""
import pandas as pd, requests, sys, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
root=Path(__file__).resolve().parents[1]/'data'
root.mkdir(exist_ok=True)
names="XLB XLE XLF XLI XLK XLP XLU XLV XLY SPY EFA EEM IEF TLT LQD HYG GLD DBC VNQ SHY".split()
def get(k):
 p=root/(k+'.csv')
 if p.exists():return pd.read_csv(p,index_col=0,parse_dates=True)[k]
 for n in range(4):
  try:
   if '--yf' in sys.argv and n==0:
    import yfinance as yf
    s=yf.Ticker(k).history(start='2004-01-01',end='2026-01-01',auto_adjust=True)['Close']
    s.index=s.index.tz_localize(None)
   else:
    u=f'https://query{1+n%2}.finance.yahoo.com/v8/finance/chart/{k}?period1=1072915200&period2=1767225600&interval=1d'
    r=requests.get(u,headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'},timeout=35)
    r.raise_for_status()
    a=r.json()['chart']['result'][0]
    assert a['meta']['symbol']==k
    s=pd.Series(a['indicators']['adjclose'][0]['adjclose'],index=pd.to_datetime(a['timestamp'],unit='s').normalize())
   assert len(s)>4500 and s.index[-1]==pd.Timestamp('2025-12-31') and s.index.is_unique and s.dropna().min()>0
   s.name=k;s.to_csv(p);print(k,len(s),flush=True);return s
  except Exception as e:print(k,str(e)[:120],flush=True);time.sleep(2+n)
 raise RuntimeError(k)
if __name__=='__main__':
 with ThreadPoolExecutor(4) as pool:d=pd.concat(list(pool.map(get,names)),axis=1).sort_index()
 d.to_csv(root/'prices.csv')
 print(d.describe().loc['count']);print(d.apply(lambda s:(str(s.first_valid_index().date()),int(s.loc[s.first_valid_index():].isna().sum()))).T)
