// lz MODE in out : z = ZX0-style optimal parse (bit-level Elias codes), 4 = LZ4-style optimal parse (byte aligned). Packs, unpacks to check, prints size.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned char u8; typedef unsigned u32;
static u8 *in,*out,*chk; static int n,on;
static int eg(int v){int b=1; while(v>>=1) b+=2; return b;}
// ---- z ----
typedef struct B{struct B*prev;int bits,index,off,refs;}B; static B*freeb;
static B*mk(int bits,int index,int off,B*p){B*b=freeb; if(b){freeb=b->prev;} else {static B*pool;static int left; if(!left){pool=malloc(sizeof(B)*(left=100000));} b=pool++; left--; } b->bits=bits;b->index=index;b->off=off;b->prev=p; if(p)p->refs++; b->refs=0; return b;}
static void drop(B*b){while(b&&--b->refs==0){B*p=b->prev; b->prev=freeb; freeb=b; b=p;}}
static void set(B**s,B*b){b->refs++; drop(*s); *s=b;}
static int bitpos=-1,bitn; static void bit(int b){ if(!bitn){bitpos=on;out[on++]=0;bitn=8;} bitn--; out[bitpos]|=b<<bitn; }
static void gamma_(int v){int t=1; while(t*2<=v)t*=2; while(t>1){t>>=1; bit(0); bit((v&t)!=0);} bit(1);}  // 0 b 0 b ... 1
static int ip,rb,rn; static int gb(void){ if(!rn){rb=out[ip++];rn=8;} return rb>>--rn&1; }
static int gg(void){int v=1; while(!gb()) v=v*2+gb(); return v;}
static int zpack(int lim){
  B**ll=calloc(lim+1,8),**lm=calloc(lim+1,8),**op=calloc(n+1,8); int*ml=calloc(lim+1,4),*bl=malloc(4*(n+2)); bl[2]=2;
  int *eb=malloc(4*(n+2)); for(int i=1;i<n+2;i++)eb[i]=eg(i);
  set(&lm[1],mk(-1,-1,1,0));
  for(int i=0;i<n;i++){int bs=2,mo=i<1?1:(i<lim?i:lim);
    for(int o=1;o<=mo;o++){
      if(i&&i>=o&&in[i]==in[i-o]){
        if(ll[o]){int l=i-ll[o]->index,b=ll[o]->bits+1+eb[l]; set(&lm[o],mk(b,i,o,ll[o])); if(!op[i]||op[i]->bits>b)set(&op[i],lm[o]);}
        if(++ml[o]>1){ if(bs<ml[o]){int b=op[i-bl[bs]]->bits+eb[bl[bs]-1]; do{bs++; int b2=op[i-bs]?op[i-bs]->bits+eb[bs-1]:1<<30; if(b2<=b){bl[bs]=bs;b=b2;}else bl[bs]=bl[bs-1];}while(bs<ml[o]);}
          int l=bl[ml[o]],b=op[i-l]->bits+8+eb[(o-1)/128+1]+eb[l-1];
          if(!lm[o]||lm[o]->index!=i||lm[o]->bits>b){set(&lm[o],mk(b,i,o,op[i-l])); if(!op[i]||op[i]->bits>b)set(&op[i],lm[o]);}}
      } else { ml[o]=0; if(lm[o]){int l=i-lm[o]->index,b=lm[o]->bits+1+eb[l]+l*8; B*x=mk(b,i,0,lm[o]); set(&ll[o],x); if(!op[i]||op[i]->bits>b)set(&op[i],x);} }
    }}
  int cnt=0; for(B*b=op[n-1];b;b=b->prev)cnt++; B**seq=malloc(8*cnt); int k=cnt; for(B*b=op[n-1];b;b=b->prev)seq[--k]=b;
  int last=1,pos=0,toks=0; for(k=1;k<cnt;k++){B*b=seq[k];int l=b->index-seq[k-1]->index; toks++;
    if(!b->off){ if(k>1)bit(0); gamma_(l); memcpy(out+on,in+pos,l); on+=l; }
    else if(!seq[k-1]->off&&b->off==last&&0){}
    else if(!seq[k-1]->off&&b->off==last){ bit(0); gamma_(l); }
    else { bit(1); gamma_((b->off-1)/128+1); int e=l-1,first=(e==1); out[on++]=((127-(b->off-1)%128)<<1)|first; if(!first){int t=1; while(t*2<=e)t*=2; t>>=1; bit((e&t)!=0); while(t>1){t>>=1; bit(0); bit((e&t)!=0);} bit(1);} last=b->off; }
    pos+=l; }
  bit(1); gamma_(256);
  // unpack
  ip=0;rn=0; int q=0,off=1,l; 
  lit: l=gg(); while(l--)chk[q++]=out[ip++]; if(gb())goto neu; l=gg(); while(l--){chk[q]=chk[q-off];q++;} if(gb())goto neu; goto lit;
  neu: {int m=gg(); if(m==256)goto end; int b=out[ip++]; off=m*128-(b>>1); l=1; if(!(b&1)){ do l=l*2+gb(); while(!gb()); } l++; while(l--){chk[q]=chk[q-off];q++;} if(gb())goto neu; goto lit;}
  end: if(q!=n||memcmp(chk,in,n)){fprintf(stderr,"BAD z %d %d\n",q,n);exit(1);} return toks;
}
// ---- LZ4: token, [lit ext], literals, 16-bit offset, [match ext] ----
static int ext(int v,int cap){return v<cap?0:1+(v-cap)/255;}
static int l4pack(void){ int W=65535; int*bestl=calloc(n+1,4),*besto=calloc(n+1,4);
  static int head[65536]; memset(head,-1,sizeof head); int*prv=malloc(4*n);
  for(int i=0;i+3<n;i++){ u32 h=((in[i]|in[i+1]<<8|in[i+2]<<16|(u32)in[i+3]<<24)*2654435761u)>>16; for(int j=head[h];j>=0&&i-j<=W;j=prv[j]){int l=0; while(i+l<n&&in[i+l]==in[j+l])l++; if(l>bestl[i]){bestl[i]=l;besto[i]=i-j;}} prv[i]=head[h];head[h]=i; }
  // cost[i] = bytes from i when a token starts at i; choose literal run then match
  int*c=malloc(4*(n+1)),*cl=malloc(4*(n+1)),*cm=malloc(4*(n+1)); c[n]=0; int*mc=malloc(4*(n+1)),*mm=malloc(4*(n+1));
  for(int i=n-1;i>=0;i--){ mc[i]=1<<29; for(int l=4;l<=bestl[i];l++){int v=2+ext(l-4,15)+c[i+l]; if(v<mc[i]||(v==mc[i]&&l>mm[i])){mc[i]=v;mm[i]=l;}}
    c[i]=1+(n-i)+ext(n-i,15); cl[i]=n-i; cm[i]=0; for(int r=0;i+r<n&&r<3000;r++){int v=1+r+ext(r,15)+mc[i+r]; if(v<c[i]){c[i]=v;cl[i]=r;cm[i]=mm[i+r];}} }
  int toks=0; for(int i=0;i<n;){int r=cl[i],m=cm[i],a=r<15?r:15,b=m?(m-4<15?m-4:15):0; out[on++]=a<<4|b; if(a==15){int v=r-15; while(v>=255){out[on++]=255;v-=255;} out[on++]=v;} memcpy(out+on,in+i,r); on+=r; i+=r; if(m){int o=besto[i]; out[on++]=o; out[on++]=o>>8; if(b==15){int v=m-19; while(v>=255){out[on++]=255;v-=255;} out[on++]=v;} i+=m;} toks++;}
  int q=0,p=0; while(p<on){int t=out[p++],r=t>>4,x; if(r==15)do{x=out[p++];r+=x;}while(x==255); while(r--)chk[q++]=out[p++]; if(p>=on)break; int o=out[p]|out[p+1]<<8; p+=2; r=t&15; if(r==15)do{x=out[p++];r+=x;}while(x==255); r+=4; while(r--){chk[q]=chk[q-o];q++;}}
  if(q!=n||memcmp(chk,in,n)){fprintf(stderr,"BAD 4 %d %d\n",q,n);exit(1);} return toks; }
int main(int c,char**v){FILE*f=fopen(v[2],"rb"); in=malloc(1<<21); n=fread(in,1,1<<21,f); fclose(f); out=calloc(1,1<<21);chk=malloc(1<<21); int t=v[1][0]=='z'?zpack(c>4?atoi(v[4]):32640):l4pack(); f=fopen(v[3],"wb"); fwrite(out,1,on,f); fclose(f); printf("%d %d\n",on,t);}
