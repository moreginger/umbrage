from f1 import *
from w1 import rc
def job(q): return rc(Z.act(Z.FINAL,getattr(Z,q[0]),q[1]))
Q=[('HURT',i) for i in range(3)]+[('FEAR',i) for i in range(4)]
if __name__=='__main__':
    with multiprocessing.get_context('fork').Pool(8) as p: A=dict(zip(Q,p.map(job,Q,1)))
    pickle.dump(A,open('react.pkl','wb')); print([tuple(int(np.ptp(v)+1) for v in np.where(A[q]>0)[::-1]) for q in Q]); pp=PAL[138:138+B.H]
    im=lambda a: np.where(a[...,None]>0,pp[np.arange(B.H)[:,None],a],(112,120,140)).astype(np.uint8)
    a=np.concatenate([im(A[q])[10:,24:112] for q in Q],1); Image.fromarray(a).resize((a.shape[1]*3,a.shape[0]*3),0).save('h1.png')
