"""Sketches of the trail on the ground under the beast's racing skull: mist, thorns, lightning and swooshes. The game has the thorns for now, and Tim likes the mist best (2026-12-29).
python3 trails.py OUT.gif [ROOM.png]: all four, moving. ROOM: a 312x224 picture of the game to put behind them, otherwise a plain wall. The ground is line 181."""
import math, sys; import numpy as np; from PIL import Image, ImageDraw
from spirit import bare_skull, FINAL, OX, OY
PAL = {1: (17, 0, 17), 2: (255, 238, 204), 3: (187, 136, 85), 4: (136, 153, 187), 5: (51, 34, 85), 6: (102, 68, 34), 7: (221, 51, 17), 9: (238, 187, 102)}
INK,LIT,TAN,STEEL,DARK,WOOD,RED,GOLD,CREAM=(17,0,17),(255,238,204),(187,136,85),(136,153,187),(51,34,85),(102,68,34),(221,51,17),(238,187,102),(255,238,204)
BAY=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16
GROUND=181
SN = [bare_skull(FINAL, j, h) for j, h in ((74, -32), (48, -26), (18, -14), (48, -26))]
rnd=lambda i,s=0:(math.sin(i*127.1+s*311.7)*43758.5453)%1
def px(im,x,y,c):
    x,y=int(round(x)),int(round(y))
    if 0<=x<im.shape[1] and 0<=y<im.shape[0]: im[y,x]=c
def env(d,top=36,long=34):                       # how high it stands d pixels behind the skull's jaw
    if d<-9: return 0
    return top*math.sin(math.pi/2*(d+9)/15)**1.6 if d<6 else top*math.exp(-(d-6)/long)
def mist(im,hx,k):
    """Billows: round puffs that swell up under the skull, and sink, thin out and break up behind it."""
    puffs=[]
    for i in range(int(hx-112)//7,int(hx+4)//7+1):
        x0=i*7+rnd(i)*4; d=hx-x0; e=env(d,34,34)
        if e<1.5: continue
        for m in range(1+int(e//9)): r=(3.5+4.5*rnd(i,m+1))*(.55+.6*min(1,e/26)); puffs.append((d,x0+(rnd(i,m+7)-.5)*7-m*1.5,min(e-r*.6,m*8+2+2*rnd(i,m+4)),r))
    puffs.sort(key=lambda p:-p[0]-p[2]*.6)
    for d,x0,y0,r in puffs:
        thin=min(1,max(0,d-22)/80)
        for y in range(int(y0-r),int(y0+r)+2):
            for x in range(int(x0-r),int(x0+r)+2):
                q=math.hypot(x-x0,y-y0)/r
                if q>1 or y<0: continue
                yy=GROUND-1-y; b=BAY[yy%4][x%4]
                if thin*1.25>b+.12: continue
                l=((y-y0)*.8+(x-x0)*.45)/r+(b-.5)*.35
                px(im,x,yy,LIT if l>.62 and d<34 else STEEL if l>.05 else DARK)
def thorns(im,hx,k):
    for i in sorted(range(int(hx-105)//5,int(hx+14)//5+1),key=lambda i:rnd(i,3)):
        x0=i*5+rnd(i)*3; d=hx-x0; e=env(d,40,27)*(.55+.6*rnd(i,1)); lean=.42+.35*rnd(i,2); w=1.6+2.2*min(1,e/26)
        if e<3: continue
        for h in range(int(e)):
            u=h/e; ww=w*(1-u)**.8; c=x0+lean*h*(.35+.65*u)
            for j in range(int(math.floor(c-ww)),int(math.ceil(c+ww))+1):
                q=(j-c)/max(ww,.6)
                if abs(q)>1.15: continue
                px(im,j,GROUND-1-h,INK if q<-.75 else WOOD if q<-.05 else (LIT if u>.6 and d<24 else TAN) if q<.8 else (LIT if d<24 else TAN))
def bolts(im,hx,k):
    def line(p,q,c,s,jag):
        n=max(2,int(math.hypot(q[0]-p[0],q[1]-p[1])/6)); pts=[(p[0]+(q[0]-p[0])*i/n+(0<i<n)*(rnd(i*3+k*17+s,1)-.5)*jag,p[1]+(q[1]-p[1])*i/n+(0<i<n)*(rnd(i*5+k*13+s,2)-.5)*jag) for i in range(n+1)]
        for a,b in zip(pts,pts[1:]):
            m=int(max(abs(b[0]-a[0]),abs(b[1]-a[1])))+1
            for t in range(m+1):
                x,y=a[0]+(b[0]-a[0])*t/m,min(GROUND-1,a[1]+(b[1]-a[1])*t/m)
                if c[1] is not None: px(im,x-1,y,c[1]); px(im,x,min(GROUND-1,y+1),c[1])
                px(im,x,y,c[0])
        return pts
    for s in range(4):
        f=line((hx-3+s*2,GROUND-42),(hx-20+s*11+6*rnd(k,s),GROUND-1),(LIT,STEEL),s*31,11)
        a=f[len(f)//2]; line(a,(a[0]-9-8*rnd(k,s+9),a[1]+9),(STEEL,None),s*7+3,6)
    x=hx-10
    for s in range(9):
        L=10+8*rnd(s,4); top=GROUND-1-env(hx-x+L/2,20,30)*(.5+.6*rnd(s+k,5)); 
        if rnd(s+k*3,6)>.12*s-.1: line((x,GROUND-1),(x-L/2,top),((LIT,STEEL) if s<3 else (STEEL,DARK) if s<6 else (DARK,None)),s*11,4); line((x-L/2,top),(x-L,GROUND-1),((LIT,STEEL) if s<3 else (STEEL,DARK) if s<6 else (DARK,None)),s*13,4)
        x-=L
def ribbons(im,hx,k):
    """Torn swooshes that sweep in along the ground and curl up towards the jaw."""
    for i,(l,top,off,w) in enumerate(((70,40,4,2.4),(62,33,-13,2.2),(56,25,-29,1.9),(50,16,-46,1.6),(44,8,-64,1.3))):
        n=260; wob=k*.9+i*1.7
        for q in range(n):
            u=q/n; x=hx+off-l*(1-u)**1.15*1.0; h=1+top*(u**2.5)+1.6*math.sin(u*9+wob)*u*(1-u)*2.2; t=w*math.sin(math.pi*min(1,.10+u*.93))**.7*(.35+.9*u)
            for a in range(-7,8):
                r=a/2
                if abs(r)>t: continue
                X,Y=x-r*(.25+.75*u**2),GROUND-1-max(0,h+r*(1-.7*u**2)); b=BAY[int(Y)%4][int(X)%4]
                if u<.42 and (.42-u)*2.1>b: continue
                px(im,X,Y,(LIT if r>-.4 else STEEL) if u>.62 else (STEEL if r>-.4 else DARK) if u>.3 else DARK)
def streaks(im,hx,k):
    for i,(y,off,l) in enumerate(((56,14,26),(51,13,38),(46,9,22),(41,4,30))):
        o=int(8*rnd(k,i)); 
        for d in range(l-o//2):
            if d>l*.55 and (d+k)%3==0: continue
            px(im,hx-off-o-d,GROUND-y,LIT if d<l*.35 else STEEL)
STYLES = (('mist', mist), ('thorns', thorns), ('lightning', bolts), ('swooshes', ribbons))
def scene(room, fn, hx, k):
    im = room.copy(); fn(im, hx, k); streaks(im, hx, k); a = SN[k % 4]
    for y, x in zip(*np.where(a > 0)): px(im, x-OX+hx-13, y-OY+GROUND, PAL[int(a[y, x])])
    return im[95:200]
if __name__ == '__main__':
    if len(sys.argv) > 2: room = np.array(Image.open(sys.argv[2]).convert('RGB'))
    else: room = np.full((224, 312, 3), (102, 85, 102), np.uint8); room[GROUND:] = DARK
    frames = []
    for k in range(20):
        o = Image.new('RGB', (248*4+8, 2*(210+16)), INK); d = ImageDraw.Draw(o)
        for i, (n, f) in enumerate(STYLES): x, y = i % 2*(248*2+8), i//2*226; d.text((x+4, y+2), n, fill=LIT); o.paste(Image.fromarray(scene(room, f, 60+13*k, k)[:, 60:308]).resize((496, 210), 0), (x, y+16))
        frames.append(o)
    frames[0].save(sys.argv[1], save_all=True, append_images=frames[1:], duration=100, loop=0)
