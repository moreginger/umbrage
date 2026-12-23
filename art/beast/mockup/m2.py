import sys; sys.path.insert(0,'.')
import pickle; from view import *; import draw as d
R=pickle.load(open('final.pkl','rb')); FB=[]
for lean,size in((-30,1.1),(-12,1.3),(-34,1.25),(-18,1.0)):
    f=d.Fig(16,20,7,14); d.flame(f,(0,0),size*1.1,lean); y,x=np.where(np.isin(f.a,[d.IDX[n] for n in('fire0','fire1','fire2')])); FB.append((int(y.max())-f.oy,int(np.ptp(x))+1))
print('flame lowest row from the torch tip, width',FB)
for q,v in R.items():
    if q[0] in('r','p'): a,t=v; y,x=np.where(a==2); print(q,'shirt top',int(y.min())-B.OY,'flame bottom',round(float(t[1]))+max(f[0] for f in FB))
