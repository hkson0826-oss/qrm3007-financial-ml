import pandas as pd,requests,time,io
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
root=Path(__file__).resolve().parents[1]/'data';root.mkdir(exist_ok=True)
def get(code):
 p=root/(code+'.csv')
 if p.exists():return
 for i in range(4):
  try:
   u='https://fred.stlouisfed.org/graph/fredgraph.csv?id='+code
   r=requests.get(u,timeout=40);r.raise_for_status()
   s=pd.read_csv(io.BytesIO(r.content),parse_dates=[0],index_col=0,na_values='.')[code].loc['1970':'2025']
   assert s.index[-1]>=pd.Timestamp('2025-12-01')
   s.to_csv(p);print(code,s.index[[0,-1]],flush=True);return
  except Exception as e:print(str(e)[:100],flush=True);time.sleep(3)
 raise RuntimeError(code)
if __name__=='__main__':
 with ThreadPoolExecutor(3) as pool:list(pool.map(get,'T10Y3M BAA10Y UNRATE INDPRO PERMIT USREC'.split()))
