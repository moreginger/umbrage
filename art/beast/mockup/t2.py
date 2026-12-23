from view import *
from multiprocessing import Pool
def job(q):
    n,kind,i=q; D=B.DESIGNS[n]
    return B.quad(D,walk=i/8) if kind=='w' else B.strike(D,i) if kind=='a' else B.quad(D)
if __name__=='__main__':
    names=sys.argv[1:] or list(B.DESIGNS); Q=[(n,k,i) for n in names for k,c in (('w',8),('a',5),('s',1)) for i in range(c)]
    with Pool(14) as p: R=p.map(job,Q,1)
    import pickle; pickle.dump(dict(zip(Q,R)),open('frames.pkl','wb'))
    rows=[]
    for n in names:
        f=[R[Q.index(q)] for q in Q if q[0]==n]; g=[]
        for a in f:
            ys,xs=np.where(a>0); g.append((xs.max()-xs.min()+1,ys.max()-ys.min()+1))
        print(n,'max',max(x for x,_ in g),max(y for _,y in g),'bytes',sum((x+15)//16*2*y*3 for x,y in g)); gl=glow(B.GLOW[n]); out=[]
        for a in f:
            pal=np.repeat(SEEN[200:201],B.H,0); pal[:B.OY+1,2]=gl[90-B.OY:91]; pal[B.OY:,2]=gl[90]; img=np.where(a[...,None]>0,pal[np.arange(B.H)[:,None],a],(112,120,140)); out.append(img[8:,18:])
        rows.append(np.concatenate([np.concatenate(out[k:k+7],1) for k in (0,7)],0))
    Image.fromarray(np.concatenate(rows).astype(np.uint8)).resize((rows[0].shape[1]*2,sum(x.shape[0] for x in rows)*2),0).save('t2.png')
