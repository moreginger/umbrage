from f1 import *
A=pickle.load(open('react.pkl','rb')); BG=world([6,8,0,5,4,3,2,1,7]); OF=min(range(0,BG.shape[1]-300,4),key=lambda o:(BG[145:222,o+80:o+250]>0).sum())+44
i0,n=H.INDEX['sickle level']; cut=[H.sunlit(H.FRAMES[i0+i][1],True) for i in range(n)]
WK=48; LAP=(WK+50,WK+80)
def pick(P,v):
    for i,(c,_) in enumerate(P):
        if v<c: return i
        v-=c
def shot(t):
    lap=t>=LAP[0]; u=t-LAP[0]*lap; v=u-WK; hx=196; w=max(0,-v)*SP; x=hx-(38 if not lap else 62)-w; h=idl; bro=None
    a=R[('w',u//2%12)] if v<0 else R[('s',0)]
    if not lap:
        if 0<=v<15: h=cut[min(n-1,v//3)]
        k=pick(Z.HURT,v-9) if v>=9 else None
        if v>=9: x-=min(12,(v-9)*2)
        if k is not None: a=A[('HURT',k)]
    else:
        bx=hx+(-6 if v>=0 else 20-0*v); bro,tip=R[('p','ward')] if v>=-6 else R[('p','idle')]; bx=hx+20-min(26,max(0,v+6)*4)
        if v>=2:
            k=pick(Z.FEAR,v-2); k=k if k is not None else 2+(v//5)%2; a=A[('FEAR',k)]; x-=min(26,(v-2)//3*2)
    f=BG[:,OF:OF+300].copy()
    if bro is not None: paste(f,bro,B.OX,B.OY,bx,228,True)
    paste(f,a,B.OX,B.OY,int(round(x)),228); img=screen(f,120,'copper'); her_l(img,h,hx+(34 if lap else 0))
    if bro is not None: flame(img,bx-tip[0]-1,228+tip[1],t//3)
    return img[74:250]
def big(t): return np.asarray(Image.fromarray(shot(t)).resize((1200,704),0))
if __name__=='__main__':
    vid('beast-hurt-and-afraid.mp4',big,sum(LAP))
    L=LAP[0]+WK; Image.fromarray(np.concatenate([np.concatenate([shot(t)[60:,70:240] for t in T],1) for T in((WK+7,WK+10,WK+14,WK+20),(L-10,L+3,L+9,L+40))])).resize((2040,696),0).save('h2.png')
