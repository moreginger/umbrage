from view import *
import spirit as Z, heroine as H, draw as d, multiprocessing
from s1 import her_l
INK,OWN,MID,LIT,DARK,WOOD,LEAF=range(1,8); TAN=MID
BY=np.tile(B.BAYER,(64,64))
def mix(shape,a,b,f): return np.where(BY[:shape[0],:shape[1]]<f,b,a)
def recast(a,k):
    """The beast in the fixed colours only. k: how many there are."""
    o=a.copy(); s=a.shape
    if k==4: M={MID:mix(s,WOOD,WOOD,0),LIT:mix(s,WOOD,OWN,.45),LEAF:mix(s,WOOD,DARK,.5)}
    else: M={MID:mix(s,WOOD,TAN,.55),LIT:mix(s,TAN,OWN,.15),LEAF:mix(s,WOOD,DARK,.5)}
    for c,m in M.items(): o[a==c]=m[a==c]
    return o
def brother(f,k):
    a=f.a; o=np.zeros_like(a); s=a.shape; T=TAN if k==5 else None
    M={'ink':INK,'skin0':WOOD,'wood0':DARK,'wood1':WOOD,'bone0':WOOD,'bone1':OWN,'bone2':OWN,'far':DARK,'hide3':WOOD}
    M.update({'skin1':TAN,'skin2':TAN,'leaf0':WOOD,'leaf1':mix(s,WOOD,TAN,.5),'leaf2':mix(s,TAN,OWN,.5),'leaf3':OWN,'fire0':TAN,'fire1':TAN,'fire2':OWN} if k==5 else
             {'skin1':mix(s,WOOD,OWN,.5),'skin2':mix(s,WOOD,OWN,.7),'leaf0':DARK,'leaf1':mix(s,WOOD,DARK,.35),'leaf2':mix(s,WOOD,OWN,.5),'leaf3':OWN,'fire0':mix(s,WOOD,OWN,.5),'fire1':OWN,'fire2':OWN})
    for n,c in M.items():
        m=a==d.IDX[n]; o[m]=(c[m] if isinstance(c,np.ndarray) else c)
    assert not ((a>=0)&(o==0)).any(),[d.NAMES[i] for i in np.unique(a[(a>=0)&(o==0)])]
    return o,f.ox,f.oy
def scenery(f,k):
    """With five fixed colours the scenery has one stone colour in place of two."""
    if k==5: m=f==MID; m[:112]=False; q=np.where((np.add.outer(np.arange(f.shape[0]),np.arange(f.shape[1]))%2)==0,DARK,LIT); f=np.where(m,q,f)
    return f
def palette(k,stage=None,bone='eed',tan='b85'):
    p=SEEN.copy() if stage is None else SEEN.copy(); top=60
    if stage:
        for r,c in stage.items(): p[60:232,r]=F.hx(c)*17
    p[60:256,OWN]=F.hx(bone)*17
    if k==5: p[104:232,TAN]=F.hx(tan)*17
    p[104:232,DARK]=F.hx('325')*17; p[60:232,WOOD]=F.hx('642')*17; p[60:232,INK]=F.hx('101')*17
    return p
def strip(img,p,regs,y0):
    for y in range(img.shape[0]):
        for i,r in enumerate(regs): img[y,img.shape[1]-6*len(regs)+i*6:img.shape[1]-6*len(regs)+i*6+5]=p[y+y0,r]
    return img
def job(q):
    D=dict(Z.WOODEN,lift=.12,rim=.5,edge=LIT if q[0]==5 else WOOD,ramp=[INK,INK,DARK,WOOD,WOOD,MID],coat=[INK,INK,DARK,WOOD,WOOD,MID]); n,k,i=q
    return recast(Z.stand(D,walk=i/8) if k=='w' else Z.cast(D,i) if k=='a' else Z.stand(D),n)
BRO=d.person('bro',**dict(d.BRO)['ward off']); hl=H.sunlit(H.FRAMES[0][1],True)

def flame_off(o,f):
    o=o[0].copy(); a=f.a; m=np.isin(a,[d.IDX[n] for n in('fire0','fire1','fire2')]); g=np.zeros_like(m)
    for dy in(-1,0,1):
        for dx in(-1,0,1): g|=np.roll(m,(dy,dx),(0,1))
    o[g&((a==d.IDX['ink'])|m)]=0; return o,f.ox,f.oy
def sprite(img,f,x,y):
    for n,c in(('fire0','f84'),('fire1','fb8'),('fire2','fec')):
        j,i=np.where(f.a==d.IDX[n]); X=x+i-f.ox; Y=y+j-f.oy; q=(X>=0)&(X<img.shape[1]); img[Y[q],X[q]]=F.hx(c)*17
STAGES={'forest':(None,None),'village':({MID:'533',LIT:'866',LEAF:'a42'},np.array([[.75,.25,0],[.25,.35,.05],[.15,.2,.35]])),'tower':({MID:'346',LIT:'79a',LEAF:'465'},np.array([[.25,.15,.25],[.2,.35,.35],[.2,.3,.75]]))}
def stage(name,k,spr=False,beast=None,w=250,x0=0):
    free,M=STAGES[name]; f=scenery(world([4,3])[:,x0:x0+w].copy(),k)
    top=48; o=brother(BRO,k); o=flame_off(o,BRO) if spr else o
    p=palette(k,free)
    if k==5: p[164:232,LIT]=np.minimum(p[164:232,LIT],F.hx('87a')*17) if free else F.hx('769')*17
    paste(f,*o,BX,228-BH); paste(f,beast,B.OX,B.OY,RX,228-RH)
    q=np.clip(np.arange(256)-8,0,F.BACK_H-1); pb=PAL_B@M.T if M is not None else PAL_B; far=np.clip(pb,0,255)[BK[q][:,np.arange(w)%F.BACK_W],q[:,None]]
    far=np.round(far/17)*17
    g=np.where(f[...,None]>0,p[np.arange(256)[:,None],f],far).astype(np.uint8)
    if spr: sprite(g,BRO,BX,228-BH)
    her_l(g,hl,225); return g,p
S4=SECS[4]; print(S4.boxes)
RX,RH=112,int([b for b in S4.boxes if b[2]>50][0][2]) if any(b[2]>50 for b in S4.boxes) else 64; BX,BH=22,0
if __name__=='__main__':
    be={k:job((k,'s',0)) for k in(4,5)}; rows=[]
    for k,spr,t in((4,False,'4 fixed'),(5,False,'5 fixed'),(5,True,'5 fixed, and the flame a sprite')):
        for n in STAGES:
            g,p=stage(n,k,spr,be[k]); g=g[84:240].copy(); bar=np.zeros((g.shape[0],50,3),np.uint8)+24
            for i,r in enumerate((INK,DARK,WOOD,OWN,TAN,LIT,LEAF)): bar[:,3+i*6+(4 if i>=k else 0):8+i*6+(4 if i>=k else 0)]=p[84:240,r][:,None]
            rows.append(label(np.concatenate([g,bar],1),t+(', forest' if n=='forest' else f', stand-in {n} colours'),2,26))
    grid(rows,3).save('k2.png'); a=grid([rows[0],rows[3]],2); a.save('k2b.png')
    ims=[]
    for k,spr in((4,False),(5,True)): ims.append(label(stage('forest',k,spr,be[k])[0][84:240,:180],('4 fixed colours' if k==4 else '5 fixed colours, flame as a sprite'),5,28))
    grid(ims,2).save('k3.png')
