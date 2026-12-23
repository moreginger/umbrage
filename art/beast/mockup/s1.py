from view import *
import spirit as Z, pickle, heroine as H, multiprocessing
def job(q):
    n,k,i=q; D=Z.SPIRITS[n]; return Z.stand(D,walk=i/8) if k=='w' else Z.cast(D,i) if k=='a' else Z.stand(D)
def her_l(img,a,x):
    j,i=np.where((a>=0)&(a<15)); X=x+i-(95-H.OX); Y=228+j-H.OY; k=(X>=0)&(X<img.shape[1]); img[Y[k],X[k]]=H.PALETTE[a[j[k],i[k]]]
TT={'goatman':'E. Goat-man: gaunt, hoofed, lit by the sunset','root':'F. Root-walker: living wood, a goat skull, antlers','shroud':'G. Shroud: no legs, thins out into the mist','hollow':'H. Hollow: a fire kept behind its ribs'}
if __name__=='__main__':
    ns=list(Z.SPIRITS); Q=[(n,k,i) for n in ns for k,c in(('w',8),('a',4),('s',1)) for i in range(c)]
    with multiprocessing.get_context('fork').Pool(14) as p: R=dict(zip(Q,p.map(job,Q,1)))
    pickle.dump(R,open('spirits.pkl','wb')); hl=H.sunlit(H.FRAMES[0][1],True); ims=[]
    rows=[]
    for n in ns:
        g=[]
        for q in Q:
            if q[0]==n: ys,xs=np.where(R[q]>0); g.append((q[1],xs.max()-xs.min()+1,ys.max()-ys.min()+1))
        print(n,'walk',max(x for k,x,_ in g if k=='w'),max(y for k,_,y in g if k=='w'),'cast',max(x for k,x,_ in g if k=='a'),max(y for k,_,y in g if k=='a'))
        f=world([6,10])[:,212:388].copy(); paste(f,R[(n,'s',0)],B.OX,B.OY,58,228); g=render(f,colours(Z.SHINE[n],228),100); her_l(g,hl,128); ims.append(label(g[114:240],TT[n],4,28))
        pal=colours(Z.SHINE[n],B.OY+140)[140:140+B.H]; rows.append(np.concatenate([np.where(R[q][...,None]>0,np.where((R[q]==2)[...,None],pal[:,None,2],SHARED[200][R[q]]),(112,120,140))[2:,38:112] for q in Q if q[0]==n],1))
    grid(ims,2).save('s1.png'); a=np.concatenate(rows).astype(np.uint8); Image.fromarray(a).resize((a.shape[1]*2,a.shape[0]*2),0).save('s2.png')
