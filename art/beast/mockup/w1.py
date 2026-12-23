from view import *
import spirit as Z, brother as J, multiprocessing, pickle
from k1 import recast, palette
def rc(a): o=recast(a,5); o[a==8]=7; return o
def job(q):
    k,i=q
    if k=='w': return rc(Z.stand(Z.FINAL,walk=i/Z.STEPS))
    if k=='a': return rc(Z.cast(Z.FINAL,i))
    if k=='s': return rc(Z.stand(Z.FINAL))
    if k=='sap': return rc(Z.stand(dict(Z.FINAL,sap=True,sapc=8)))
    if k=='r': a,t=J.run(i); return recast(a,5),t
    a,t=J.lad(**J.POSES[i]); return recast(a,5),t
Q=[('w',i) for i in range(Z.STEPS)]+[('a',i) for i in range(4)]+[('s',0),('sap',0)]+[('r',i) for i in range(8)]+[('p',n) for n in J.POSES]
if __name__=='__main__':
    with multiprocessing.get_context('fork').Pool(14) as p: R=dict(zip(Q,p.map(job,Q,1)))
    pickle.dump(R,open('final.pkl','wb')); pp=palette(5)[138:138+B.H]; pp[:,7]=F.hx('6a4')*17
    im=lambda a: np.where(a[...,None]>0,pp[np.arange(B.H)[:,None],a],(112,120,140)).astype(np.uint8)
    for k in('w','a'): print(k,[tuple(int(np.ptp(v)+1) for v in np.where(R[q]>0)[::-1]) for q in Q if q[0]==k])
    a=np.concatenate([np.concatenate([im(R[q])[6:,30:114] for q in Q[:9]],1),np.concatenate([im(R[q])[6:,30:114] for q in Q[9:18]],1)]); Image.fromarray(a).resize((a.shape[1]*5//2,a.shape[0]*5//2),0).save('w1.png')
    b=np.concatenate([im(R[q][0])[38:,44:98] for q in Q[18:]],1); Image.fromarray(b).resize((b.shape[1]*3,b.shape[0]*3),0).save('w2.png')
