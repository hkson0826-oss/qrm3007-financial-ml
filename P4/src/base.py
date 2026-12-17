import requests,io,pandas as pd
from download import root
def snapshot():
    key='2006-12-31'
    codes=['UNRATE','INDPRO','PERMIT']
    url='https://alfred.stlouisfed.org/graph/alfredgraph.csv?id='+','.join(codes)+'&vintage_date='+','.join([key]*3)
    r=requests.get(url,timeout=100);r.raise_for_status()
    df=pd.read_csv(io.BytesIO(r.content),index_col=0,parse_dates=[0])
    print(df.tail());df.columns=codes;df.loc['1984':].to_csv(root/'base2006.csv')
if __name__=='__main__':snapshot()
