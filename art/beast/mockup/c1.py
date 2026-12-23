from view import *
import spirit as Z, pickle, heroine as H, multiprocessing, draw as d, dual as DD
from s1 import her_l
NM=list(Z.MIXES)
def job(q):
    n,k,i=q; D=Z.MIXES[n]; return Z.stand(D,walk=i/8) if k=='w' else Z.cast(D,i) if k=='a' else Z.stand(D)
def pal2(n,gy,pulse=1.):
    p=colours(Z.SHINE[n],gy,pulse)
    if n=='two':
        ys=[a for a,_ in Z.BARKLIGHT]; c=np.array([F.hx(b) for _,b in Z.BARKLIGHT]); cur=None
        for y in range(146,188):
            if y%4==1: cur=np.floor(np.array([np.interp(y-gy,ys,c[:,k]) for k in range(3)])+.5)
            if cur is not None: p[y,7]=cur*17
    return p
ids=[d.IDX[n] for n in('ink','fire1','hide2','hide3','hide1','wood1','leaf1')]; code=np.zeros(len(d.NAMES)+1,int); code[ids]=np.arange(1,8)
bro=d.person('bro',**dict(d.BRO)['ward off']); BRO=(code[DD.dither(bro.a,ids)],bro.ox,bro.oy)
_c=lambda f:(code[DD.dither(f.a,ids)],f.ox,f.oy)
conv_run=[_c(d.run('bro',i)) for i in range(8)]+[_c(d.person('bro',**dict(d.BRO)['idle']))]
TT={'plain':'1. Own colour on the skull and edges only','sap':'2. Own colour used all over: bone, amber, rust','two':'3. As 2, and borrowing the leaf green above the waist'}
def swatch(img,p):
    for y in range(img.shape[0]):
        for i,r in enumerate((2,7)): img[y,img.shape[1]-14+i*7:img.shape[1]-8+i*7]=p[y+114,r]
    return img
if __name__=='__main__':
    Q=[(n,k,i) for n in NM for k,c in(('w',8),('a',4),('s',1)) for i in range(c)]
    with multiprocessing.get_context('fork').Pool(14) as p: R=dict(zip(Q,p.map(job,Q,1)))
    pickle.dump(R,open('mix.pkl','wb')); hl=H.sunlit(H.FRAMES[0][1],True); ims=[]
    z=[]
    for q in Q:
        if q[0]=='sap': ys,xs=np.where(R[q]>0); z.append((q[1],q[2],xs.max()-xs.min()+1,ys.max()-ys.min()+1))
    print(z)
    for sec,x0,bx in (([6,10],212,100),([4,3],50,0)):
        for n in NM:
            f=world(sec)[:,x0:x0+176].copy(); paste(f,*BRO,30,228); paste(f,R[(n,'s',0)],B.OX,B.OY,88,228); pp=pal2(n,228); g=render(f,pp,bx); her_l(g,hl,140); ims.append(label(swatch(g[114:240].copy(),pp),TT[n],4,28))
    grid(ims,3).save('c1.png'); g=[]
    for n in NM:
        pp=pal2(n,B.OY+138)[138:138+B.H]; g.append(np.concatenate([np.where(R[q][...,None]>0,pp[np.arange(B.H)[:,None],R[q]],(112,120,140))[8:,34:112] for q in Q if q[0]==n],1))
    a=np.concatenate(g).astype(np.uint8); Image.fromarray(a).resize((a.shape[1]*2,a.shape[0]*2),0).save('c2.png')
