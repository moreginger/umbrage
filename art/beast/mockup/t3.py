from view import *
import pickle, heroine as H, draw as d, dual as DD, zlib, lzma, subprocess
R=pickle.load(open('frames.pkl','rb')); print([ (s.name,max(s.edges)) for s in SECS]); print(H.INDEX.keys(), np.abs(SHARED[:,[1,3,4,5,6,7]]-SEEN[:,[1,3,4,5,6,7]]).max()/17)
ids=[d.IDX[n] for n in('ink','fire1','hide2','hide3','hide1','wood1','leaf1')]; code=np.zeros(len(d.NAMES)+1,int); code[ids]=np.arange(1,8)
conv=lambda f: code[DD.dither(f.a,ids)]
fire=((-90,'fa2'),(0,'fa2')); hl=H.sunlit(H.FRAMES[0][1],True)
def flipped(a):
    return a[:,::-1]
bro=d.person('bro',**dict(d.BRO)['ward off']); BRO=(conv(bro),bro.ox,bro.oy)
def pack(fr):
    b=b''
    for a in fr:
        ys,xs=np.where(a>0); q=a[ys.min():ys.max()+1,xs.min():xs.max()+1]; q=np.pad(q,((0,0),(0,-q.shape[1]%16)))
        b+=b''.join(np.packbits(((q>>p)&1).astype(np.uint8),axis=1).T.tobytes() for p in range(3))
    return len(b),len(lzma.compress(b,format=lzma.FORMAT_RAW,filters=[{'id':lzma.FILTER_LZMA2,'preset':9}]))
print('now',pack([conv(d.beast('prowl',walk=i/8)) for i in range(8)]+[conv(d.beast(p)) for p in('prowl','swipe','recoil')]))
for n in B.DESIGNS: print(n,pack([R[(n,'w',i)] for i in range(8)]+[R[(n,'a',i)] for i in range(3)]))
def her_l(img,a,x):
    j,i=np.where((a>=0)&(a<15)); X=x+i-(95-H.OX); Y=228+j-H.OY; k=(X>=0)&(X<img.shape[1]); img[Y[k],X[k]]=H.PALETTE[a[j[k],i[k]]]
def shot(sec,x0,a,ox,oy,stops,x,w=320,bx=60,hx=60,broat=None,herleft=False,pulse=1.):
    f=world(sec)[:,x0:x0+w].copy()
    if broat is not None: paste(f,*BRO,broat,228)
    paste(f,a,ox,oy,x,228); g=render(f,colours(stops,228,pulse),bx); her_l(g,hl,hx) if herleft else her(g,H.sunlit(H.FRAMES[0][1]),hx); return g
T={'now':'Now','old goat':'A. Old goat: sunset light on a shaggy black coat','skull':'B. Bone face: bare skull, gaunt, ram\'s horns','upright':'C. Upright: walks like a man, long claws','burnt':'D. Burnt: scars that glow and pulse'}
if __name__=='__main__':
    old=d.beast('prowl'); ims=[]
    for n in T:
        a,ox,oy,st=(conv(old),old.ox,old.oy,fire) if n=='now' else (R[(n,'s',0)],B.OX,B.OY,B.GLOW[n])
        ims.append(label(shot([6,10],212,a,ox,oy,st,58,w=176,hx=128,herleft=True,bx=100)[114:240],T[n],4,28))
    grid(ims,2).save('t3.png'); ims=[]
    for n in ('now','old goat','skull','burnt'):
        a,ox,oy,st=(conv(old),old.ox,old.oy,fire) if n=='now' else (R[(n,'w',2)],B.OX,B.OY,B.GLOW[n]); ims.append(label(shot([4,3],50,a,ox,oy,st,90,w=176,hx=150,herleft=True,bx=0)[114:240],T[n].split(':')[0]+(', in front of rocks'),4,28))
    grid(ims,2).save('t3b.png')
    ims=[label(shot([5,0],100,R[(n,'s',0)],B.OX,B.OY,B.GLOW[n],150,hx=232,broat=66,herleft=True)[8:240],T[n].split(':')[0]+', whole screen',3) for n in ('old goat','skull')]; grid(ims,2).save('t3c.png')
