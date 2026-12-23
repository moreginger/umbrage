from s1 import *
from c1 import pal2, conv_run
import subprocess, math
R=pickle.load(open('mix.pkl','rb')); VW,PH=300,170; HOLD=[10,16,6,12]; WALK=64; AFTER=24; CYC=WALK+sum(HOLD)+AFTER; LAPS=3; W0=world([6,8,0,5,4]); SX=46; HX=175
run=[H.sunlit(H.FRAMES[H.INDEX['run'][0]+i][1]) for i in range(H.INDEX['run'][1] if isinstance(H.INDEX['run'][1],int) else len(H.INDEX['run'][1]))]
idl=H.sunlit(H.FRAMES[0][1],True); par=H.sunlit(H.FRAMES[H.INDEX['parry'][0]][1],True)
def shots(f,n,k):
    """What it throws, k updates after it lets go."""
    def dot(x,y,c=B.OWN):
        x,y=int(round(x)),int(round(y))
        if 0<=x<VW and 0<=y<256: f[y,x]=c
    X0,Y0=SX+34,228-54; X1,Y1=HX-10,228-27
    for i in range(3 if n in('sap','shroud') else 1):
        T=(22,24,38,26)[0*1+1]; q=(k-i*4)/T
        if not 0<=q<=1: continue
        x=X0+(X1-X0)*q; y=Y0+(Y1-Y0)*q-(10*math.sin(math.pi*q) if n!='sap' else 0)
        if n=='goatman':                                       # a spinning curved horn
            for j in range(-6,7): a=k*.7+j*.22; dot(x+4*math.cos(a),y+4*math.sin(a),B.OWN if j%3 else B.WOOD); dot(x+3*math.cos(a),y+3*math.sin(a),B.INK)
        if n=='sap':                                          # thorns
            y+=i*7-7
            for j in range(9): dot(x-j,y-j*.35,B.OWN if j<4 else B.WOOD); dot(x-j,y+1-j*.35,B.INK)
        if n=='shroud':                                        # cold lights that wander
            y+=6*math.sin(q*9+i*2)
            for dx in range(-3,4):
                for dy in range(-3,4):
                    if dx*dx+dy*dy<7: dot(x+dx,y+dy,B.OWN if dx*dx+dy*dy<4 or (dx+dy+k)%2 else B.LIT)
            for j in range(4,11): 
                if (j+k)%2: dot(x-j,y-2*math.sin(q*9+i*2-j*.2)+2*math.sin(q*9+i*2))
        if n=='hollow':                                        # an ember with sparks
            for dx in range(-3,4):
                for dy in range(-3,4):
                    if dx*dx+dy*dy<6 or (dx*dx+dy*dy<11 and (dx+dy+k)%2): dot(x+dx,y+dy)
            r=np.random.RandomState(k)
            for j in range(9): d=r.uniform(3,16); dot(x-d,y-d*.3+r.uniform(-3,3))
def frame(n,t):
    lap,u=divmod(t,CYC); X0=int(round((lap*WALK+min(u,WALK))*1.9)); hit=0
    if u<WALK: a=R[(n,'w',u//2%8)]; h=run[u//2%len(run)]
    elif u<WALK+sum(HOLD):
        q=u-WALK; k=0
        while q>=HOLD[k]: q-=HOLD[k]; k+=1
        a=R[(n,'a',k)]; h=idl
    else: a=R[(n,'s',0)]; h=idl
    k=u-WALK-HOLD[0]-HOLD[1]
    if 14<=k<44: h=par
    f=W0[:,120+X0:120+X0+VW].copy(); paste(f,a,B.OX,B.OY,SX,228); b=conv_run[u//2%8] if u<WALK else conv_run[8]; paste(f,*b,HX+58,228)
    if k>=0: shots(f,n,k)
    pulse=1.05+.16*math.sin(t/7) if n=='hollow' else 1.
    g=render(f,pal2(n,228),100+X0//4); her(g,h,HX) if u<WALK else her_l(g,h,HX); return g[72:72+PH]
def full(t): return np.asarray(Image.fromarray(frame('sap',t)).resize((VW*4,PH*4),0))
if __name__=='__main__':
    im=full(WALK+30); h,w=im.shape[0]//2*2,im.shape[1]//2*2
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','30','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','16','-movflags','+faststart','beast-combined.mp4'],stdin=subprocess.PIPE)
    with multiprocessing.get_context('fork').Pool(14) as q:
        for im in q.imap(full,range(LAPS*CYC),4): p.stdin.write(im[:h,:w].tobytes())
    p.stdin.close(); p.wait(); print(w,h,LAPS*CYC/30)
