#!/usr/bin/env python3
"""Draws the placeholder art. A planning aid only, not game code.
Every colour is a 12-bit Amiga colour and everything shares one 32-colour palette."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.dirname(os.path.abspath(__file__))
S = 6  # supersampling used while drawing, removed before saving

PAL = {  # name: 12-bit hex
 'ink':'101',
 'hide0':'213','hide1':'325','hide2':'547','hide3':'87a',
 'bone0':'754','bone1':'b97','bone2':'edb',
 'skin0':'953','skin1':'d85','skin2':'fb8',
 'hair0':'511','hair1':'922','hair2':'d53',
 'blue0':'124','blue1':'247','blue2':'47a','blue3':'7ac',
 'wood0':'321','wood1':'642',
 'leaf0':'132','leaf1':'253','leaf2':'484','leaf3':'8b5',
 'fire0':'e51','fire1':'fa2','fire2':'fe9',
 'sky0':'115','sky2':'637','sky3':'a47','sky4':'d66',
 'far':'436',
}
NAMES = list(PAL); IDX = {n:i for i,n in enumerate(NAMES)}
assert len(NAMES) <= 32, len(NAMES)
RGB = np.array([[int(c,16)*17 for c in PAL[n]] for n in NAMES], np.uint8)
def R(*names): return [IDX[n] for n in names]
HIDE=R('hide0','hide1','hide2','hide3'); FARHIDE=R('ink','hide0','hide1')
BONE=R('bone0','bone1','bone2'); SKIN=R('skin0','skin1','skin2')
HAIR=R('hair0','hair1','hair2'); BLUE=R('blue0','blue1','blue2','blue3')
WOOD=R('wood0','wood1','bone0'); LEAF=R('leaf0','leaf1','leaf2','leaf3')
INK=IDX['ink']
BAYER=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16

def pol(a, r): a=math.radians(a); return (r*math.cos(a), r*math.sin(a))
def add(p, q): return (p[0]+q[0], p[1]+q[1])
def hull(pts):
    pts=sorted(set(pts))
    def half(ps):
        h=[]
        for p in ps:
            while len(h)>1 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(p[0]-h[-2][0])<=0: h.pop()
            h.append(p)
        return h[:-1]
    return half(pts)+half(pts[::-1])

class Fig:
    def __init__(s,w,h,ox,oy):
        s.w,s.h,s.ox,s.oy=w,h,ox,oy; s.a=np.full((h,w),-1,int)
        s.wisp=np.zeros((h,w),bool)  # see-through hair: never outlined or filled in
    def _pt(s,p): return ((p[0]+s.ox+.5)*S,(p[1]+s.oy+.5)*S)
    def mask(s,shapes):
        im=Image.new('L',(s.w*S,s.h*S)); d=ImageDraw.Draw(im)
        for sh in shapes:
            if sh[0]=='poly': d.polygon([s._pt(p) for p in sh[1]],fill=255)
            elif sh[0]=='ell':
                x,y=s._pt((sh[1],sh[2])); d.ellipse([x-sh[3]*S,y-sh[4]*S,x+sh[3]*S,y+sh[4]*S],fill=255)
            else:
                _,p,q,r0,r1=sh; n=max(2,int(math.dist(p,q)*2))
                for i in range(n+1):
                    t=i/n; x,y=s._pt((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t)); r=(r0+(r1-r0)*t)*S
                    d.ellipse([x-r,y-r,x+r,y+r],fill=255)
        return im
    def part(s,shapes,ramp,soft=2.2,bias=0.0,edge=True,clip=None):
        im=s.mask(shapes); m=np.asarray(im,float)/255
        b=np.asarray(im.filter(ImageFilter.GaussianBlur(soft*S)),float)/255
        gy,gx=np.gradient(b); v=(gx*.55+gy*.83)*soft*S*2.2
        f=lambda z:z.reshape(s.h,S,s.w,S).mean((1,3))
        cov=f(m)>.48; lev=f(v)
        if clip is not None: cov&=clip
        n=len(ramp); k=np.clip(((lev*.5+.5+bias)*n).astype(int),0,n-1)
        if edge:
            g=np.zeros_like(cov); g[1:]|=cov[:-1]; g[:-1]|=cov[1:]; g[:,1:]|=cov[:,:-1]; g[:,:-1]|=cov[:,1:]
            s.a[g&~cov&(s.a>=0)]=ramp[0]
        s.a[cov]=np.array(ramp)[k][cov]; s.wisp[cov]=False
        return cov
    def strand(s,shapes,ramp,start=.35,most=.5,soft=1.3):
        """Hair: solid at the root, then dithered with clear pixels towards the tip and edges."""
        was=s.a.copy(); cov=s.part(shapes,ramp,soft); n=len(shapes)
        for j,i in zip(*np.where(cov)):
            x,y=i-s.ox,j-s.oy; best=(9e9,0,1)
            for m,(_,p,q,r0,r1) in enumerate(shapes):  # nearest point along the strand
                dx,dy=q[0]-p[0],q[1]-p[1]; t=min(1,max(0,((x-p[0])*dx+(y-p[1])*dy)/(dx*dx+dy*dy)))
                best=min(best,(math.hypot(x-p[0]-dx*t,y-p[1]-dy*t),(m+t)/n,r0+(r1-r0)*t))
            dist,along,r=best; far=(along-start)/(1-start)
            if far<=0: continue
            s.wisp[j,i]=True
            if min(most,far*(.12+.75*min(1,dist/max(r,.5))))>BAYER[j%4,i%4]: s.a[j,i]=was[j,i]
    def px(s,x,y,c):
        x,y=int(round(x+s.ox)),int(round(y+s.oy))
        if 0<=x<s.w and 0<=y<s.h: s.a[y,x]=c; s.wisp[y,x]=False
    def line(s,p,q,c):
        n=int(max(abs(p[0]-q[0]),abs(p[1]-q[1])))+1
        for i in range(n+1): s.px(p[0]+(q[0]-p[0])*i/n,p[1]+(q[1]-p[1])*i/n,c)
    def outline(s,c=INK):
        e=s.a>=0; f=e&~s.wisp; g=np.zeros_like(f); g[1:]|=f[:-1]; g[:-1]|=f[1:]; g[:,1:]|=f[:,:-1]; g[:,:-1]|=f[:,1:]
        s.a[g&~e&~s.wisp]=c; return s

def flame(f,p,size=1.0,lean=-25):
    d=pol(-90+lean,1)
    for r,l,c in ((3.1,6.5,'fire0'),(2.1,4.5,'fire1'),(1.2,2.2,'fire2')):
        r*=size;l*=size
        f.part([('cap',p,add(p,(d[0]*l,d[1]*l)),r,.4)],[IDX[c]],edge=False)

def person(kind='her',thigh=(6,-6),flex=(4,4),torso=4,arm=((20,25),(-15,10)),hair=(98,4),wave=0,
           trail=0,weapon=None,aim=0,lift=0,hipdrop=None,w=72,h=64,ox=34,oy=58,head=0,tuck=0):
    """Angles in degrees. Legs and arms: 0 is straight down, positive is forwards. Faces right."""
    her=kind=='her'; k=1.0 if her else .93
    f=Fig(w,h,ox,oy)
    def chain(o,a,b,l1,l2):
        j=add(o,(math.sin(math.radians(a))*l1,math.cos(math.radians(a))*l1))
        return j,add(j,(math.sin(math.radians(b))*l2,math.cos(math.radians(b))*l2))
    legs0=[chain((0,0),t,t-x,9*k,9*k) for t,x in zip(thigh,flex)]
    hy=-max(l[1][1] for l in legs0)-1.5-lift if hipdrop is None else -hipdrop
    hip=(0,hy); legs=[(add(hip,a),add(hip,b)) for a,b in legs0]
    tr=math.radians(torso); up=lambda d:add(hip,(math.sin(tr)*d,-math.cos(tr)*d))
    waist,sh,neck=up(4*k),up(12.5*k),up(14.5*k)
    hd=add(neck,pol(-90+torso*.6+head,4.6*k))
    near,far=0,1
    arms=[chain(sh,a,b,6.8*k,6.6*k) for a,b in arm]
    sleeve=BONE if her else R('leaf0','leaf1','leaf2')
    def drawarm(i):
        e,hn=arms[i]; f.part([('cap',sh,e,2.1,1.8),('cap',e,hn,1.8,1.3)],sleeve,1.3); f.part([('ell',*hn,1.5,1.5)],SKIN,1)
    def drawleg(i):
        kn,ft=legs[i]
        if not her: f.part([('cap',hip,kn,2.7,2.1),('cap',kn,ft,2.1,1.5)],WOOD,1.4)
        else: f.part([('cap',kn,ft,1.8,1.4)],SKIN,1.2)
        f.part([('cap',add(ft,(-.6,.2)),add(ft,(2.4,.5)),1.6,1.1)],R('ink','wood0','wood1'),1)
    # bow or torch in the far hand sits behind the body
    drawarm(far)
    fh=arms[far][1]
    if weapon=='torch':
        tip=add(fh,pol(-70,8)); f.line(add(fh,pol(110,3)),tip,IDX['wood1']); f.line(add(add(fh,pol(110,3)),(1,0)),add(tip,(1,0)),IDX['wood0']); flame(f,tip,1.15,lean=wave)
    if weapon in('bow','carrybow'):
        a=aim; c=fh; pts=[]
        for t in range(-10,11):
            u=t/10; q=add(pol(a,2.2-5.2*u*u),pol(a+90,10.5*u)); pts.append(add(c,q))
        ends=(pts[0],pts[-1])
        nock=arms[near][1] if weapon=='bow' else None
        if nock: f.line(ends[0],nock,IDX['bone1']); f.line(nock,ends[1],IDX['bone1'])
        else: f.line(*ends,IDX['bone1'])
        for p,q in zip(pts,pts[1:]): f.line(p,q,IDX['wood1']); 
        for p in pts[6:15]: f.px(p[0]-pol(a,1)[0],p[1]-pol(a,1)[1],IDX['wood0'])
    drawleg(far)
    if her:  # trailing hair: a chain of shapes, each following the last
        ang,curl=hair; rad=(2.5,2.7,2.9,2.9,2.7,2.3,1.8,1.1)
        for da,n,k0,ramp in((-11,6,.62,R('hair0','hair0','hair1')),(7,8,1,HAIR)):
            p=add(hd,(-1.8,.6)); sh_=[]
            for i in range(n):
                q=add(p,pol(ang+da+curl*i+(6+3.2*i)*math.sin(wave-i*.75),2.3)); j=i+8-n
                sh_.append(('cap',p,q,rad[j]*k0+.2,rad[min(j+1,7)]*k0+.1)); p=q
            f.strand(sh_,ramp)
    drawleg(near)
    # dress or tunic hangs over the legs
    reach=.62 if her else 0
    pts=[add(waist,(-2.8,0)),add(waist,(2.8,0)),add(hip,(-4.2,1)),add(hip,(4,1))]
    for kn,ft in legs:
        if her:
            m=(kn[0]+(ft[0]-kn[0])*reach,kn[1]+(ft[1]-kn[1])*reach)
            pts+=[add(kn,(-3,0)),add(kn,(3,0)),add(m,(-3,0)),add(m,(3,0))]
        else:
            m=(hip[0]+(kn[0]-hip[0])*.72,hip[1]+(kn[1]-hip[1])*.72); pts+=[add(m,(-3.4,0)),add(m,(3.4,0))]
    if her and trail: lo=max(p[1] for p in pts); pts.append((min(p[0] for p in pts)-trail,lo-2))
    ramp=BLUE if her else LEAF
    sk=f.part([('poly',hull(pts))],ramp,3.2,bias=.02)
    ys=max(p[1] for p in pts); xs=[p[0] for p in pts if p[1]>ys-5] or [0]
    for u in ((.3,.62) if her else (.45,)):
        f.part([('cap',add(hip,(u*4-2,0)),(min(xs)+(max(xs)-min(xs))*u,ys),.35,.7)],[ramp[0] if her else ramp[1]],edge=False,clip=sk)
    f.part([('cap',waist,sh,3.0,3.3)],ramp,2)
    f.part([('cap',add(waist,(-2.6,0)),add(waist,(2.6,0)),.8,.8)],[IDX['wood0'] if her else IDX['wood0']],edge=False)
    f.part([('cap',sh,neck,1.6,1.5)],SKIN,1,edge=False)
    f.part([('ell',hd[0]+.5,hd[1],3.5*k,3.9*k)],SKIN,1.6)
    cap=f.mask
    f.part([('cap',add(hd,(-2.4,1.0)),add(hd,(-1.6,-1.8)),2.2,2.5),('cap',add(hd,(-1.6,-2.2)),add(hd,(1.8,-3.0)),2.2,1.3)],
           HAIR if her else R('wood0','wood1','bone0'),1.4,edge=False)
    f.px(hd[0]+2.3,hd[1]-.2,INK)
    drawarm(near)
    nh=arms[near][1]
    if weapon=='bow':
        f.line(nh,add(nh,pol(aim,17)),IDX['bone2']); t=add(nh,pol(aim,17)); f.px(*t,IDX['bone0']); f.px(*add(t,pol(aim,1)),IDX['bone0'])
    if weapon=='fork':
        d=aim; a=add(nh,pol(d+180,15)); b=add(nh,pol(d,9)); f.line(a,b,IDX['bone0']); f.line(add(a,(0,1)),add(b,(0,1)),IDX['wood0'])
        for o in(-3,0,3): q=add(b,pol(d+90,o)); f.line(q,add(q,pol(d,6)),IDX['bone2'])
        f.line(add(b,pol(d+90,-3)),add(b,pol(d+90,3)),IDX['bone1']); f.part([('ell',*nh,1.6,1.6)],SKIN,1,edge=False)
    if weapon=='stone': f.part([('ell',nh[0]+.8,nh[1]-1.5,1.7,1.5)],R('far','hide3'),1)
    if her: f.a[f.a==IDX['wood1']]=IDX['bone0']  # one brown fewer, so she fits a sprite's 15 colours
    return f.outline()

def run(kind,i,n=8):
    ph=2*math.pi*i/n; th=[];fx=[]
    for o in(0,math.pi): th.append(38*math.sin(ph+o)+10); fx.append(14+72*max(0,math.cos(ph+o)))
    sw=math.sin(ph)
    if kind=='her':
        return person('her',th,fx,torso=14,arm=((-38*sw-5,-38*sw+50),(26*sw+20,26*sw+62)),hair=(152,2),wave=ph*2,trail=2.5+1.5*math.sin(ph*2),weapon='carrybow',aim=-12,lift=1.5*abs(math.cos(ph)))
    return person('bro',th,fx,torso=13,arm=((-42*sw-5,-42*sw+55),(70+10*sw,125)),weapon='torch',wave=-48+8*math.sin(ph*2),lift=1.5*abs(math.cos(ph)))

HER=[('idle',dict(weapon='carrybow',aim=-8,arm=((-8,8),(22,48)))),
 ('jump',dict(thigh=(62,-18),flex=(82,38),torso=8,arm=((-50,-20),(70,95)),hair=(128,6),weapon='carrybow',aim=-30,lift=9,trail=3)),
 ('slide',dict(thigh=(80,76),flex=(8,128),torso=-38,arm=((-40,-65),(30,70)),hair=(150,-3),wave=1,trail=2,weapon='carrybow',aim=0,hipdrop=8,head=26)),
 ('aim level',dict(thigh=(24,-24),flex=(14,6),torso=-2,arm=((-92,78),(90,90)),weapon='bow',aim=0,hair=(112,5))),
 ('aim up',dict(thigh=(22,-24),flex=(12,6),torso=-12,arm=((-60,112),(135,135)),weapon='bow',aim=-45,hair=(104,3),head=-10)),
 ('strike',dict(thigh=(46,-34),flex=(44,6),torso=20,arm=((48,86),(72,92)),weapon='fork',aim=2,hair=(176,4),wave=2,trail=3)),
 ('parry',dict(thigh=(14,-22),flex=(22,10),torso=-12,arm=((40,120),(75,130)),weapon='fork',aim=-72,hair=(80,8),wave=1)),
]
BRO=[('idle',dict(weapon='torch',wave=-8,arm=((-8,10),(48,112)))),
 ('throw',dict(thigh=(34,-28),flex=(20,8),torso=-10,arm=((-118,-165),(60,100)),weapon='stone')),
 ('ward off',dict(thigh=(30,-32),flex=(34,8),torso=-10,arm=((-30,10),(88,104)),weapon='torch',wave=-14)),
]

def beast(pose='prowl', walk=None):
    """A gaunt, bear-like thing with goat horns. No tail, and every pose fits a small rectangle.
    walk: 0 to 1, how far through a walking step to draw it."""
    f=Fig(112,80,46,74)
    P={'prowl':dict(head=(26,-35),jaw=9,fa=((24,-20),(21,-4)),na=((5,-20),(12,-4)),sh=(9,-38)),
       'swipe':dict(head=(25,-42),jaw=28,fa=((19,-21),(15,-4)),na=((20,-25),(36,-27)),sh=(7,-39)),
       'recoil':dict(head=(16,-43),jaw=22,fa=((20,-25),(32,-35)),na=((6,-21),(1,-4)),sh=(1,-38))}[pose]
    hip=(-20,-31); step=lambda ph:(0,0)
    if walk is not None:  # each foot swings and lifts in turn
        step=lambda ph:(5*math.cos(2*math.pi*(walk+ph)),-5*max(0,math.sin(2*math.pi*(walk+ph))))
        bob=(0,-1.2*abs(math.sin(2*math.pi*walk)))
        for k,ph in(('fa',.75),('na',.25)):
            e,h=P[k]; q=step(ph); P[k]=(add(e,(q[0]*.4,q[1]*.5)),add(h,q))
        P['sh'],P['head'],hip=add(P['sh'],bob),add(P['head'],bob),add(hip,bob)
    sh=P['sh']; hd=P['head']
    def claws(p,c,up):
        for o in(-2.4,0,2.4):
            q=add(p,(o+1.2,1)); f.part([('poly',[add(q,(-.9,-1)),add(q,(.9,-1)),add(q,(3.8,2.6) if not up else (5.2,1.4))])],c,1,edge=False)
    def arm(a,ramp,k,up):
        e,h=a; f.part([('cap',sh,e,7.4*k,4.2*k),('cap',e,h,4.0*k,2.9*k),('cap',add(h,(-1,.8)),add(h,(3,1.4)),3.1*k,2.4*k)],ramp,2.4)
        f.part([('poly',[add(e,(-3.4,-3)),add(e,(-2.6,2.6)),add(e,(-6.4,1.6))])],ramp[:2],1.2)  # ragged elbow
        claws(add(h,(4,1.2)),BONE if ramp is HIDE else R('bone0'),up)
    def leg(o,ramp,k,ph):
        q=step(ph); kn=(hip[0]+9+o+q[0]*.5,-19+q[1]*.5); a=(hip[0]-2+o+q[0]*.9,-10+q[1]*.9); t=(hip[0]+1+o+q[0],-3.4+q[1])
        f.part([('cap',(hip[0]+o*.4,hip[1]),kn,7.2*k,4.4*k),('cap',kn,a,4.4*k,2.8*k),('cap',a,t,2.8*k,2.6*k),('cap',t,add(t,(6,.9)),2.7*k,2.1*k)],ramp,2.6)
        claws(add(t,(6.4,.6)),BONE if ramp is HIDE else R('bone0'),False)
    def horn(o,ramp,k=1):  # goat horn: up, then sweeping back over the neck
        p=add(hd,(-2+o,-4)); pts=[p]+[add(p,(x*k,y*k)) for x,y in((-1.5,-7),(-6.5,-12.5),(-13.5,-14.5),(-20,-11.5))]
        f.part([('cap',a,b,2.5-.5*i,2.0-.5*i if i<3 else .3) for i,(a,b) in enumerate(zip(pts,pts[1:]))],ramp,1.5)
        for q in pts[1:4]: f.px(q[0],q[1]+.5,ramp[0])  # ridges
        return pts
    leg(12,FARHIDE,.9,.5); horn(5,R('wood0','bone0'),.92); arm(P['fa'],FARHIDE,.9,pose=='recoil')
    for i,b in enumerate([add(sh,(-21,-4)),add(sh,(-16,-8)),add(sh,(-10,-11)),add(sh,(-4,-12.5)),add(sh,(2,-11.5))]):
        f.part([('poly',[add(b,(-3,3)),add(b,(3,3)),add(b,(-6,-3.5-i*.5))])],R('ink','hide0','hide1'),1.4)
    f.part([('cap',(hip[0]+1,hip[1]-1),(-7,-34),7.6,8.4),('cap',(-7,-34),sh,8.6,12)],HIDE,4,bias=.03)
    for i in range(4):  # ribs, half starved
        x=-13+i*4.4; f.part([('cap',(x,-36),(x+2.4,-28.5+i*.2),.5,.8)],R('hide1'),edge=False)
    for i in range(5):  # ragged belly
        b=(-13+i*4.4,-27+i*.4); f.part([('poly',[add(b,(-2,-2)),add(b,(2,-2)),add(b,(-2,4))])],R('hide0','hide1'),1.2,edge=False)
    leg(0,HIDE,1,0)
    f.part([('cap',add(sh,(3,-2)),add(hd,(-3,1)),9,5.6)],HIDE,3,bias=.02)
    j=math.radians(P['jaw']); jr=lambda x,y:add(hd,(x*math.cos(j)-y*math.sin(j),x*math.sin(j)+y*math.cos(j)))
    f.part([('poly',[jr(-3,2),jr(6,3.4),jr(15,2.8),jr(14,5),jr(4,6.6),jr(-4,4.6)])],HIDE,1.8)
    for x in(6,9,12): f.part([('poly',[jr(x-.9,3.6),jr(x+.9,3.6),jr(x+.3,.2)])],R('bone2'),1,edge=False)
    f.part([('ell',*hd,6.4,5.4),('poly',[add(hd,(0,-5.2)),add(hd,(6,-3.6)),add(hd,(15,-.6)),add(hd,(17,1.4)),add(hd,(15,3.4)),add(hd,(2,4.6))])],HIDE,2.2,bias=.04)
    for x in(7,10,13.5): f.part([('poly',[add(hd,(x-.9,2.6)),add(hd,(x+.9,2.6)),add(hd,(x+.1,6.4))])],R('bone2'),1,edge=False)
    f.line(add(hd,(1,-3.2)),add(hd,(6.4,-1.2)),INK); f.line(add(hd,(2.4,-1)),add(hd,(5,0)),INK)  # heavy brow
    f.px(*add(hd,(3.4,-1.2)),IDX['fire2']); f.px(*add(hd,(4.4,-1)),IDX['fire1'])
    f.px(*add(hd,(16,.6)),INK)
    h=horn(-1,BONE); c=h[3]  # something hangs from the horn: an ornament, or something it ran into?
    f.line(c,add(c,(0,5)),IDX['wood1']); f.part([('cap',add(c,(0,6)),add(c,(0,8)),1.1,1.4)],R('bone1','bone2'),1)
    arm(P['na'],HIDE,1,pose=='swipe')
    for i in range(6):  # mane hanging over the near shoulder
        b=add(sh,(-9+i*3.6,-5+abs(i-2.5)*1.1)); f.part([('poly',[add(b,(-2.2,-3)),add(b,(2.2,-3)),add(b,(-3,7.5))])],R('hide0','hide1','hide2'),1.2,edge=False)
    return f.outline()

def image(a,bg=None):
    im=Image.new('P',(a.shape[1],a.shape[0])); b=a.copy()
    p=RGB.flatten().tolist(); p+=[0]*(768-len(p))
    b[b<0]=len(NAMES) if bg is None else bg
    if bg is None: p[len(NAMES)*3:len(NAMES)*3+3]=[112,120,128]; im.info['transparency']=len(NAMES)
    im.putpalette(p); im.putdata(b.flatten().astype(int).tolist()); return im
def save(a,name,scale=1,bg=None):
    im=image(a,bg); kw={'transparency':len(NAMES)} if bg is None and scale==1 else {}
    if scale>1: im=im.resize((im.width*scale,im.height*scale),Image.NEAREST)
    im.save(os.path.join(OUT,name),**kw); return im
def row(figs):
    h=max(f.h for f in figs); out=np.full((h,sum(f.w for f in figs)),-1,int); x=0
    for f in figs: out[h-f.h:h,x:x+f.w]=f.a; x+=f.w
    return out
def stack(rows):
    w=max(r.shape[1] for r in rows); return np.vstack([np.pad(r,((0,0),(0,w-r.shape[1])),constant_values=-1) for r in rows])

def put(scene,f,x,y,flip=False):
    a=f.a[:,::-1] if flip else f.a; ox=f.w-1-f.ox if flip else f.ox
    for j,i in zip(*np.where(a>=0)):
        X,Y=x+i-ox,y+j-f.oy
        if 0<=X<scene.shape[1] and 0<=Y<scene.shape[0]: scene[Y,X]=a[j,i]
def wobble(rng,n,amp,step):
    k=[rng.uniform(-amp,amp) for _ in range(n//step+3)]
    return [k[i//step]+(k[i//step+1]-k[i//step])*(i%step)/step for i in range(n)]
def blobs(rng,a,n,xs,ys,rs,ramp):
    f=Fig(320,256,0,0)
    for _ in range(n):
        f.part([('ell',rng.uniform(*xs),rng.uniform(*ys),rng.uniform(*rs),rng.uniform(*rs)*.6)],ramp,2,bias=-.12,edge=False)
    a[f.a>=0]=f.a[f.a>=0]
def mock():
    W,H,G=320,256,210; rng=random.Random(7); a=np.zeros((H,W),int)
    sky=R('sky0','hide1','sky2','sky3','sky4','skin1'); y=np.arange(H)[:,None]; x=np.arange(W)[None]
    t=np.clip(y/178,0,.999)**1.15*(len(sky)-1); lo=t.astype(int)
    a[:]=np.array(sky)[np.minimum(lo+((t-lo)>BAYER[y%4,x%4]),len(sky)-1)]
    a[(x-232)**2+(y-92)**2<30**2]=IDX['skin2']; a[((x-232)**2+(y-92)**2<30**2)&((x-226)**2+(y-87)**2<27**2)]=IDX['fire2']
    for base,amp,step,c in((138,16,38,'sky2'),(160,10,22,'far')):  # two hill layers
        w=wobble(rng,W,amp,step)
        for X in range(W): a[int(base+w[X]):,X]=IDX[c]
    def trunk(X,wd,c,rim):
        l=wobble(rng,H,1.6,14); r=wobble(rng,H,1.6,11)
        for Y in range(H):
            fl=max(0,(Y-G+26)/26)**2*wd*.45
            p,q=int(X-wd/2+l[Y]-fl),int(X+wd/2+r[Y]+fl)
            for i in range(max(p,0),min(q,W)): a[Y,i]=IDX[rim] if i>=q-2 else IDX[c]
    for X in(34,88,141,176,262,306): trunk(X,rng.uniform(5,8),'hide1','sky2')
    blobs(rng,a,26,(0,W),(184,206),(10,22),R('hide0','hide1'))
    for X,w_ in((6,26),(112,20),(292,24)): trunk(X,w_,'hide0','hide2')
    blobs(rng,a,50,(-10,W+10),(-8,30),(16,34),R('ink','leaf0','leaf0','leaf1'))
    top=wobble(rng,W,2,16)
    for X in range(W):
        g=int(G+top[X]*.6)
        for Y in range(g,H):
            d=Y-g; a[Y,X]=IDX['leaf2'] if d<1 else IDX['leaf1'] if d<4+(X*7%3) else IDX['leaf0'] if d<8+(X*5%4) else IDX['wood0'] if (d<30 or (X+Y)%2) else IDX['ink']
        if rng.random()<.5:
            for k in range(rng.randint(1,4)): a[g-k,X]=IDX['leaf2' if k<2 else 'leaf3']
    for _ in range(46):  # stones in the earth
        X,Y=rng.randint(2,W-6),rng.randint(G+14,H-4); a[Y,X:X+rng.randint(2,5)]=IDX['wood1']
    her=person('her',**dict(HER)['aim level']); bro=person('bro',**dict(BRO)['ward off'])
    put(a,beast('recoil'),246,G+1,True); put(a,bro,158,G+1); put(a,her,58,G+1)
    for i in range(16): a[173,108+i]=IDX['bone2']
    a[172:175,108]=IDX['bone1']; a[173,124]=IDX['ink']
    return a

if __name__=='__main__':
    her=[person('her',**k) for _,k in HER]; bro=[person('bro',**k) for _,k in BRO]
    hr=[run('her',i) for i in range(8)]; br=[run('bro',i) for i in range(8)]
    for f in her+hr:  # she is drawn with hardware sprites
        x=np.where((f.a>=0).any(0))[0]; assert x[-1]-x[0]<48,'a heroine pose is wider than 48 pixels'
    assert len(np.unique([f.a for f in her+hr]))-1<=15,'the heroine uses more than 15 colours'
    bs=[beast(p) for p in('prowl','swipe','recoil')]
    save(stack([row(her),row(hr)]),'heroine.png'); save(stack([row(bro),row(br)]),'brother.png'); save(row(bs),'beast.png')
    save(stack([row(her),row(hr),row(bro),row(br)]),'people-x3.png',3); save(row(bs),'beast-x3.png',3)
    fr=[image(np.hstack([a.a,b.a]),None).convert('RGB').resize((144*4,64*4),Image.NEAREST) for a,b in zip(br,hr)]
    fr[0].save(os.path.join(OUT,'run-x4.gif'),save_all=True,append_images=fr[1:],duration=80,loop=0)
    m=mock(); save(m,'mock-screen.png',1,0); save(m,'mock-screen-x3.png',3,0); print('colours on mock screen',len(np.unique(m)))
    def ht(f): ys=np.where((f.a>=0).any(1))[0]; return ys[-1]-ys[0]+1
    print('heights: her',ht(her[0]),'brother',ht(person('bro')),'beast',ht(bs[0]),'| palette',len(NAMES))
