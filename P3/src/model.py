"""Frozen allocation rules. The input contains only trailing returns."""
import numpy as np
from scipy.cluster.hierarchy import linkage,leaves_list,cut_tree
from scipy.spatial.distance import squareform
from scipy.optimize import minimize

def clean(c,n=252):
    sd=np.sqrt(c.diagonal())
    r=c/np.outer(sd,sd)
    val,vec=np.linalg.eigh(r)
    # Unit variance MP upper edge. Preserve the trace of the noise subspace.
    noise=val <= (1+np.sqrt(len(c)/n))**2
    if noise.any(): val[noise]=val[noise].mean()
    a=(vec*val)@vec.T
    scale=sd/np.sqrt(a.diagonal())
    return a*np.outer(scale,scale)

def gmv(c):
    if len(c)==1:return np.ones(1)
    c=c/c.diagonal().mean()
    res=minimize(lambda w:w@c@w,np.ones(len(c))/len(c),jac=lambda w:2*c@w,
        constraints={'type':'eq','fun':lambda w:w.sum()-1,'jac':lambda w:np.ones(len(w))},
        bounds=[(0,1)]*len(c),method='SLSQP',options={'ftol':1e-12,'maxiter':500})
    if not res.success:raise ValueError(res.message)
    w=res.x.clip(0)
    return w/w.sum()

def tree(c):
    s=np.sqrt(c.diagonal())
    dist=np.sqrt(np.clip((1-c/np.outer(s,s))/2,0,1))
    return linkage(squareform(dist,checks=False),method='single')

def hrp(c,z):
    def risk(ids):
        w=1/c.diagonal()[ids]
        w=w/w.sum()
        return w@c[np.ix_(ids,ids)]@w
    w=np.ones(len(c))
    def split(ids):
        if len(ids)<2:return
        a,b=ids[:len(ids)//2],ids[len(ids)//2:]
        va,vb=risk(a),risk(b)
        w[a]*=vb/(va+vb)
        w[b]*=va/(va+vb)
        split(a);split(b)
    split(leaves_list(z))
    return w

def nco(c,z):
    k=max(2,round(np.sqrt(len(c))))
    clusters=cut_tree(z,n_clusters=k).ravel()
    inside=np.zeros((len(c),k))
    for i in range(k):
        ids=np.flatnonzero(clusters==i)
        inside[ids,i]=gmv(c[np.ix_(ids,ids)])
    return inside@gmv(inside.T@c@inside)

def alloc(c):
    z=tree(c)
    return np.array([np.full(len(c),1/len(c)),gmv(c),hrp(c,z),nco(c,z)])

def all_rules(c):
    return np.vstack((alloc(c),alloc(clean(c))[1:]))

rules=['1/N','GMV','HRP','NCO','GMV + RMT','HRP + RMT','NCO + RMT']
