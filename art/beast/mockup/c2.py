from f1 import *
from w1 import rc
def job(q): return rc(Z.claw(dict(Z.FINAL,clawc=8 if q[0] else 2),q[1])) if q[2]=='c' else rc(Z.stand(dict(Z.FINAL,clawc=8 if q[0] else 2),walk=q[1]/12)) if q[2]=='w' else rc(Z.stand(dict(Z.FINAL,clawc=8 if q[0] else 2)))
Q=[(g,i,'c') for g in(1,0) for i in range(6)]+[(g,i,'w') for g in(1,0) for i in range(12)]+[(g,0,'s') for g in(1,0)]
with multiprocessing.get_context('fork').Pool(14) as p: A=dict(zip(Q,p.map(job,Q,1)))
C=[c[0] for c in Z.CLAW]; T0=45; WK=48; END=26; LAP=WK+sum(C)+END
hits=[H.sunlit(H.FRAMES[H.INDEX['hit'][0]+i][1],True) for i in range(3)]
BG=world([6,8,0,5,4,3,2,1,7]); OF=min(range(0,BG.shape[1]-300,4),key=lambda o:(BG[145:222,o+80:o+250]>0).sum())
def shot(t):
    lap,u=divmod(t,LAP); g=1-lap%2; hx=196; x=int(round(hx-50-max(0,WK-u)*SP))
    k=5; v=u-WK
    if v<0: a=A[(g,u//2%12,'w')]
    else:
        k=0
        while k<6 and v>=C[k]: v-=C[k]; k+=1
        a=A[(g,k,'c')] if k<6 else A[(g,0,'s')]
    f=BG[:,OF+44:OF+344].copy(); paste(f,a,B.OX,B.OY,x,228); img=screen(f,120,'copper'); s=u-WK-C[0]-C[1]
    h=par if g and -3<=s<16 else hits[min(2,(s-2)//4)] if not g and 2<=s<16 else idl
    her_l(img,h,hx+(min(8,(s-2)*2) if not g and s>=2 else 0)); return img[74:250]
def shotx(t): return np.asarray(Image.fromarray(shot(t)).resize((1200,704),0))
if __name__=='__main__':
    print([tuple(int(np.ptp(v)+1) for v in np.where(A[(1,i,'c')]>0)[::-1]) for i in range(6)])
    pp=PAL[138:138+B.H]
    im=lambda a: np.where(a[...,None]>0,pp[np.arange(B.H)[:,None],a],(112,120,140)).astype(np.uint8)
    a=np.concatenate([np.concatenate([im(A[(g,i,'c')])[:,30:128] for i in range(6)],1) for g in(1,0)]); Image.fromarray(a).resize((a.shape[1]*3,a.shape[0]*3),0).save('c2a.png')
    vid('beast-claw.mp4',shotx,LAP*2)
    s=WK+C[0]; Image.fromarray(np.concatenate([np.concatenate([shot(t)[60:,90:260] for t in(s+5,s+C[1]+1,s+C[1]+3,s+C[1]+7)],1),np.concatenate([shot(LAP+t)[60:,90:260] for t in(s+5,s+C[1]+1,s+C[1]+3,s+C[1]+7)],1)])).resize((2040,696),0).save('c2b.png')
