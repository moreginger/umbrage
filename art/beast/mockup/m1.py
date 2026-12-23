import sys; sys.path.insert(0,'.')
import pickle; from view import *
from w1 import rc
import spirit as Z
C={(1,i,'c'):rc(Z.claw(Z.FINAL,i)) for i in range(6)}
R=dict(pickle.load(open('final.pkl','rb'))); R.update(pickle.load(open('react.pkl','rb'))); R.update({('claw',q[1]):a for q,a in C.items() if q[0]==1 and q[2]=='c'})
for q,a in R.items():
    if q[0] in('r','p','sap'): continue
    y,x=np.where(a==2); t=len(x); best=max((((x>=c)&(x<c+16)).sum(),-c) for c in range(x.min(),x.max()+1)); print(q,'bone',t,'box',int(np.ptp(x))+1,int(np.ptp(y))+1,'best 16-wide column holds',round(100*best[0]/t),'%')
b=[a[0] for q,a in R.items() if q[0] in('r','p')]
for a in b: y,x=np.where(a==2); print('bro',np.ptp(x)+1,np.ptp(y)+1,end='; ')
