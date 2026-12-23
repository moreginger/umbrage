from t3 import *
import subprocess, math
import multiprocessing
VW,PH=176,126; HOLD=[8,14,4,14,10]; PAR=H.FRAMES[H.INDEX['parry'][0]][1]; IDL=H.FRAMES[0][1]
LOOPS=3; WALK=72; AFTER=16; CYC=WALK+sum(HOLD)+AFTER; WD=[6,8,0,5]; W0=world(WD); hl2=H.sunlit(PAR,True)
def frame(n,t):
    D=B.DESIGNS[n]; sp=D['stride']/.62/24; lap,u=divmod(t,CYC); far=lap*WALK*sp+min(u,WALK)*sp; X0=int(round(far)); parry=False
    if u<WALK: a=R[(n,'w',(-(u//3)*-1)%8)]
    elif u<WALK+sum(HOLD):
        q=u-WALK; k=0
        while q>=HOLD[k]: q-=HOLD[k]; k+=1
        a=R[(n,'a',k)]; parry=k in(2,3)
    else: a=R[(n,'s',0)]
    f=W0[:,130+X0:130+X0+VW].copy(); paste(f,a,B.OX,B.OY,58,228)
    pulse=1+.38*math.sin(t*2*math.pi/45)-.1 if n=='burnt' else 1.
    g=render(f,colours(B.GLOW[n],228,pulse),100+X0//4)
    for l in range(LOOPS+1): her_l(g,hl2 if parry and l==lap else hl,int(round((l+1)*WALK*sp))-X0+58+56)
    return g[114:114+PH]
def full(t): return np.asarray(grid([label(frame(n,t),T[n],4,28) for n in B.DESIGNS],2))
if __name__=='__main__':
    N=LOOPS*CYC; im=full(0); h,w=im.shape[:2]; h2,w2=h//2*2,w//2*2
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w2}x{h2}','-r','30','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','15','-movflags','+faststart','beast-designs.mp4'],stdin=subprocess.PIPE)
    with multiprocessing.get_context('fork').Pool(14) as q:
        for im in q.imap(full,range(N),4): p.stdin.write(im[:h2,:w2].tobytes())
    p.stdin.close(); p.wait(); print(w2,h2,N/30)
