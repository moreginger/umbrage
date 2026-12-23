from view import *
import spirit as Z, brother as J, heroine as H, draw as d, pickle, subprocess, math, multiprocessing
from k1 import palette
from s1 import her_l
R=pickle.load(open('final.pkl','rb')); PAL=palette(5); PAL[164:232,4]=F.hx('769')*17
FL=[]
for lean,size in((-30,1.1),(-12,1.3),(-34,1.25),(-18,1.0)): f=d.Fig(16,20,7,14); d.flame(f,(0,0),size*1.1,lean); FL.append(f)
def flame(img,x,y,k,top=0):
    f=FL[k%4]
    for n,c in(('fire0','f84'),('fire1','fb8'),('fire2','fec')):
        j,i=np.where(f.a==d.IDX[n]); X=int(round(x))+i-f.ox; Y=int(round(y))+j-f.oy-top; q=(X>=0)&(X<img.shape[1])&(Y>=0)&(Y<img.shape[0]); img[Y[q],X[q]]=F.hx(c)*17
def thorns(f,x0,y0,x1,y1,k,w):
    for i in range(3):
        q=(k-i*3)/20
        if not 0<=q<=1: continue
        x=x0+(x1-x0)*q; y=y0+(y1-y0)*q+i*6-6
        for j in range(12):
            for c,dy in((7,0),(1,1)):
                X,Y=int(round(x-j)),int(round(y-j*.3))+dy
                if 0<=X<w: f[Y,X]=2 if j==0 and c==7 else c if j<9 else 6 if c==7 else 1
            if 3<j<8:
                X,Y=int(round(x-j)),int(round(y-j*.3))-1
                if 0<=X<w: f[Y,X]=7
SKYT=F.moon_and_sun(); SC=np.array([F.hx(c)*17 for c in('000','f84','fb8','fec')])
def sun(kind):
    """The sky's picture: colour and where. kind: 'sprites' as now, 'copper' drawn with the sky's own colour, in steps of 4 pixels."""
    img=np.zeros((240,320,3)); on=np.zeros((240,320),bool)
    if kind=='sprites': on=SKYT>0; img=SC[SKYT]
    else:
        on=SKYT>0; on[130:]=False; img=SC[SKYT]; ys=(140,150,158,166); cs=np.array([F.hx(c) for c in('fec','fda','fb7','f95')])
        for y in range(int(F.SUN_Y-F.SUN_R)+1,164):
            h=math.sqrt(max(0,F.SUN_R**2-(y+.5-F.SUN_Y)**2)); a=int(round((F.SUN_X-h)/4))*4; b=int(round((F.SUN_X+h)/4))*4
            if b-a>=8: on[y,a:b]=True; img[y,a:b]=np.floor(np.array([np.interp(y,ys,cs[:,k]) for k in range(3)])+(.75 if y%2 else .25)).clip(0,15)*17
    return img,on
def screen(f,bx,kind):
    w=f.shape[1]; g=render(f,PAL,bx); q=np.clip(np.arange(256)-8,0,F.BACK_H-1); clear=(f==0)&(BK[q][:,(bx+np.arange(w))%F.BACK_W]==0); img,on=sun(kind); m=clear[16:]&on[:,:w]; v=g[16:]; v[m]=img[:,:w][m]; return g
VW,PH=300,176; HOLD=[10,18,6,16]; WALK=96; AFTER=16; CYC=WALK+sum(HOLD)+AFTER; LAPS=3; W0=world([6,8,0,5,4,3]); SX=48; HX=178; SP=21/.60/24
run=[H.sunlit(H.FRAMES[H.INDEX['run'][0]+i][1]) for i in range(8)]; idl=H.sunlit(H.FRAMES[0][1],True); par=H.sunlit(H.FRAMES[H.INDEX['parry'][0]][1],True)
def frame(t):
    lap,u=divmod(t,CYC); X0=int(round((lap*WALK+min(u,WALK))*SP)); on=u<WALK
    if on: a=R[('w',u//2%12)]; b,tip=R[('r',u//3%8)]
    else:
        q=u-WALK; k=0
        while k<4 and q>=HOLD[k]: q-=HOLD[k]; k+=1
        a=R[('a',k)] if k<4 else R[('s',0)]; b,tip=R[('p','ward')]
    f=W0[:,120+X0:120+X0+VW].copy(); fb=not on; paste(f,b,B.OX,B.OY,HX+62,228,fb); paste(f,a,B.OX,B.OY,SX,228); k=u-WALK-HOLD[0]-HOLD[1]
    if k>=0: thorns(f,SX+36,170,HX-8,202,k,VW)
    g=screen(f,100+X0//4,'copper'); (her(g,run[u//3%8],HX) if on else her_l(g,par if 14<=k<34 else idl,HX)); flame(g,HX+62+(-tip[0]-1 if fb else tip[0]),228+tip[1],t//3); return g[74:74+PH]
def full(t): return np.asarray(Image.fromarray(frame(t)).resize((VW*4,PH*4),0))
def vid(name,fn,n):
    im=fn(0); h,w=im.shape[0]//2*2,im.shape[1]//2*2
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','30','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','16','-movflags','+faststart',name],stdin=subprocess.PIPE)
    with multiprocessing.get_context('fork').Pool(14) as q:
        for im in q.imap(fn,range(n),4): p.stdin.write(im[:h,:w].tobytes())
    p.stdin.close(); p.wait()
OLD=pickle.load(open('mix.pkl','rb')); from k1 import recast
def both(t):
    out=[]
    for old in(True,False):
        X0=int(round(t*(14/.62/16 if old else SP))); a=recast(OLD[('plain','w',t//2%8)],5) if old else R[('w',t//2%12)]
        f=W0[:,430+X0:430+X0+130].copy(); paste(f,a,B.OX,B.OY,60,228); out.append(label(render(f,PAL,X0//4)[134:240],'Before: 8 frames' if old else 'Now: 12 frames',5,28))
    return np.asarray(grid(out,2))
if __name__=='__main__':
    vid('beast-stalk.mp4',full,LAPS*CYC); vid('beast-walk-before-after.mp4',both,240)
    q=np.clip(np.arange(256)-8,0,F.BACK_H-1); on=sun('sprites')[1]
    bx=max(range(0,384,2),key=lambda b:(on[125:]&(BK[q][:,(b+np.arange(320))%F.BACK_W]==0)[16:][125:]).sum()); ims=[]
    for kind,t in(('sprites','The sun now, from both spare sprites'),('copper','The sun drawn by the copper, with the flame at its height')):
        f=world([5,4])[:,20:340].copy(); b,tip=R[('p','ward')]; x=196; h=32
        paste(f,b,B.OX,B.OY,x,228-h); g=screen(f,bx,kind)
        if kind=='copper': flame(g,x+tip[0],228-h+tip[1],0)
        ims.append(label(g[110:236,150:320],t,5,28))
    grid(ims,2).save('f1.png'); a=full(30); Image.fromarray(np.concatenate([a,full(CYC+WALK+44)],0)).save('f2.png')
