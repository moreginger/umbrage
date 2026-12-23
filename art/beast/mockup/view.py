import sys; sys.path[:0]=[__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'../..',d) for d in ('beast','forest','heroine','placeholder')]
import numpy as np, forest as F
from PIL import Image, ImageDraw, ImageFont
import beast as B
FNT=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15) if __import__('os').path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf') else ImageFont.load_default(15)
SECS=F.sections(); _,SEEN=F.front_lines(); BK=F.back(); PAL_B=np.array([F.SKY[:240+0] if 0 else F.SKY,F.BACK_A,F.BACK_B,F.BACK_C])*17
def glow(stops):
    ys=[s[0] for s in stops]; c=np.array([F.hx(s[1]) for s in stops]); y=np.arange(-90,1); g=np.stack([np.interp(y,ys,c[:,k]) for k in range(3)],1)
    g=g[(y-(y%2))+90-0] if 1 else g                                    # it changes on every other line; the lines between are left to the scenery
    return np.floor(g+.5).clip(0,15)*17                                   # index 90 = the ground line
def scene(sec,x0,figs,stops=None,ground=None,w=320,top=16,heroine=None,scroll=60,pulse=None):
    """figs: (pic, ox, oy, x, flip) of front layer colours."""
    front=np.concatenate([SECS[i].dressed() if 0 else SECS[i].pic for i in sec],1)[:, x0:x0+w].copy()
    low=np.concatenate([SECS[i].dressed() for i in sec],1)[:, x0:x0+w]; edges=np.concatenate([np.repeat(0,256) for i in sec])
    pal=SEEN.copy(); front=low.copy()
    for a,ox,oy,x,y,flip in figs:
        if flip: a=a[:,::-1]; ox=a.shape[1]-1-ox
        for j,i in zip(*np.where(a>0)):
            X,Y=x+i-ox,y+j-oy
            if 0<=X<w and 0<=Y<256: front[Y,X]=a[j,i]
    if stops is not None:
        a,ox,oy,x,y,flip=figs[0]; g=glow(stops)
        for k in range(91):
            if 0<=y-90+k<256: pal[y-90+k,2]=g[k] if pulse is None else np.floor(g[k]/17*pulse+.5).clip(0,15)*17
    q=np.clip(np.arange(256)-8-0,0,F.BACK_H-1); far=PAL_B[BK[q][:, (scroll+np.arange(w))%F.BACK_W], q[:,None]]
    img=np.where(front[...,None]>0,pal[np.arange(256)[:,None],front],far).astype(np.uint8)
    if heroine:
        import heroine as H
        a,x,y=heroine
        for j,i in zip(*np.where((a>=0))):
            X,Y=x+i-H.OX,y+j-H.OY
            if 0<=X<w and 0<=Y<256: img[Y,X]=H.PALETTE[a[j,i]]
    return img[top:top+240]
def label(img,t,k=3,h=26):
    im=Image.fromarray(img).resize((img.shape[1]*k,img.shape[0]*k),Image.NEAREST); o=Image.new('RGB',(im.width,im.height+h),(24,22,30)); o.paste(im,(0,h)); ImageDraw.Draw(o).text((8,4),t,fill=(240,235,225),font=FNT); return o
def grid(ims,n,gap=8):
    w=max(i.width for i in ims); h=max(i.height for i in ims); r=(len(ims)+n-1)//n; o=Image.new('RGB',(n*w+(n-1)*gap,r*h+(r-1)*gap),(24,22,30))
    for k,i in enumerate(ims): o.paste(i,(k%n*(w+gap),k//n*(h+gap)))
    return o

# honest colours: between lines 140 and 229 the even lines belong to the beast, so the scenery only changes colour on the odd ones
def shared():
    w=F.wanted(); now=np.array([F.hx(F.FIXED.get(r) or F.STOPS[r][0][1]) if r else F.hx('000') for r in range(8)]); seen=[]
    for y in range(256):
        if not (140<=y<230 and y%2==0):
            goal=np.floor(w[y]+(.75 if y%4>1 else .25)); err=((goal-now)**2*[3,4,2]).sum(1); err[2]=0; r=int(err[1:].argmax())+1; now[r]=goal[r].clip(0,15)
        seen.append(now.copy())
    return np.array(seen)*17
SHARED=shared()
def colours(stops,gy,pulse=1.):
    pal=SHARED.copy(); ys=[s[0] for s in stops]; c=np.array([F.hx(s[1]) for s in stops]); cur=pal[140,2]/17
    for y in range(140,256):
        if y%2==0 and y<230: cur=np.floor(np.array([np.interp(y-gy,ys,c[:,k]) for k in range(3)])*pulse+.5).clip(0,15)
        pal[y,2]=cur*17
    return pal
def world(sec): return np.concatenate([SECS[i].dressed() for i in sec],1)
def paste(front,a,ox,oy,x,y,flip=False):
    if flip: a=a[:,::-1]; ox=a.shape[1]-1-ox
    j,i=np.where(a>0); X=x+i-ox; Y=y+j-oy; k=(X>=0)&(X<front.shape[1])&(Y>=0)&(Y<256); front[Y[k],X[k]]=a[j[k],i[k]]
def render(front,pal,bx):
    w=front.shape[1]; q=np.clip(np.arange(256)-8,0,F.BACK_H-1); far=PAL_B[BK[q][:,(bx+np.arange(w))%F.BACK_W],q[:,None]]
    return np.where(front[...,None]>0,pal[np.arange(256)[:,None],front],far).astype(np.uint8)
def her(img,a,x,y=228):
    import heroine as H
    j,i=np.where((a>=0)&(a<15)); X=x+i-H.OX; Y=y+j-H.OY; k=(X>=0)&(X<img.shape[1]); img[Y[k],X[k]]=H.PALETTE[a[j[k],i[k]]]
