// Real-3D promo rasterizer: evaluated-rig mesh (numpy skinning, validated vs
// Blender) -> z-buffer raster -> geometry-alpha composite over dive bg.
// Static dir: meta.txt (NV NL NT NT_MARS), tri.bin (loop idx), lv.bin, cols.bin
// stdin per frame: header 20 floats [cam3 tgt3 lens tint3 gradeMul3 gradeAdd3 sat kevinFlag]
//   then bg RGB24 (W*H*3), then pos f32 NVmars*3, nrm f32 NVmars*3,
//   if kevinFlag: pos/nrm for remaining verts. stdout: raw RGB24 frames.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define W 854
#define H 480
static float img[W*H*3]; static float zbuf[W*H]; static unsigned char alpha[W*H];
static unsigned char bg[W*H*3]; static unsigned char out[W*H*3];
static float srgb2lin[256];
int main(int argc,char**argv){
 char path[512]; FILE*f;
 for(int i=0;i<256;i++){float c=i/255.0f; srgb2lin[i]=c<=0.04045f?c/12.92f:powf((c+0.055f)/1.055f,2.4f);}
 snprintf(path,sizeof path,"%s/meta.txt",argv[1]); f=fopen(path,"r");
 int NV,NL,NT,NTM,NVM,NTKT; if(fscanf(f,"%d %d %d %d %d %d",&NV,&NL,&NT,&NTM,&NVM,&NTKT)!=6)return 1; fclose(f);
 int*tri=malloc(4*NT*3); int*lv=malloc(4*NL);
 snprintf(path,sizeof path,"%s/tri.bin",argv[1]); f=fopen(path,"rb"); if(fread(tri,4,NT*3,f)!=(size_t)(NT*3))return 2; fclose(f);
 snprintf(path,sizeof path,"%s/lv.bin",argv[1]); f=fopen(path,"rb"); if(fread(lv,4,NL,f)!=(size_t)NL)return 2; fclose(f);
 float*col=malloc(4*NL*3);
 snprintf(path,sizeof path,"%s/cols.bin",argv[1]); f=fopen(path,"rb"); if(fread(col,4,NL*3,f)!=(size_t)(NL*3))return 2; fclose(f);
 float*pos=malloc(4*NV*3),*nrm=malloc(4*NV*3);
 // skin data
 snprintf(path,sizeof path,"%s/skin.bin",argv[1]); f=fopen(path,"rb");
 int shdr[7]; if(fread(shdr,4,7,f)!=7)return 2;
 int SNV=shdr[0],NB=shdr[1],NKEY=shdr[2],NPART=shdr[3],NW=shdr[4],NDELTA=shdr[5],NKV=shdr[6];
 float*basis=malloc(4*SNV*3),*vn=malloc(4*SNV*3);
 if(fread(basis,4,SNV*3,f)!=(size_t)(SNV*3))return 2;
 if(fread(vn,4,SNV*3,f)!=(size_t)(SNV*3))return 2;
 int*woff=malloc(4*(SNV+1)); if(fread(woff,4,SNV+1,f)!=(size_t)(SNV+1))return 2;
 unsigned char*wbone=malloc(NW+4); if(fread(wbone,1,NW,f)!=(size_t)NW)return 2;
 int pad=(4-NW%4)%4; if(pad&&fread(wbone+NW,1,pad,f)!=(size_t)pad)return 2;
 float*wval=malloc(4*NW); if(fread(wval,4,NW,f)!=(size_t)NW)return 2;
 typedef struct{int vs,ve,parent,rig; float mw[16];} Part;
 Part*parts=malloc(sizeof(Part)*NPART);
 for(int i=0;i<NPART;i++){int t[4]; if(fread(t,4,4,f)!=4)return 2;
   parts[i].vs=t[0];parts[i].ve=t[1];parts[i].parent=t[2];parts[i].rig=t[3];
   if(fread(parts[i].mw,4,16,f)!=16)return 2;}
 int*keys=malloc(4*NKEY*4); if(fread(keys,4,NKEY*4,f)!=(size_t)(NKEY*4))return 2;
 int*kidx=malloc(4*NDELTA); if(fread(kidx,4,NDELTA,f)!=(size_t)NDELTA)return 2;
 float*kdelta=malloc(4*NDELTA*3); if(fread(kdelta,4,NDELTA*3,f)!=(size_t)(NDELTA*3))return 2;
 float*rest_inv=malloc(4*NB*16); if(fread(rest_inv,4,NB*16,f)!=(size_t)(NB*16))return 2;
 fclose(f);
 float*pose=malloc(4*NB*16),*skinm=malloc(4*NB*16),*keyvals=malloc(4*NKV),kevmodel[16];
 float*shaped=malloc(4*SNV*3);
 float*sx=malloc(4*NV),*sy=malloc(4*NV),*sz=malloc(4*NV),*sh=malloc(4*NV);
 float hdr[20];
 while(fread(hdr,4,20,stdin)==20){
  if(fread(bg,1,W*H*3,stdin)!=(size_t)(W*H*3))return 3;
  if(fread(pose,4,NB*16,stdin)!=(size_t)(NB*16))return 3;
  if(fread(keyvals,4,NKV,stdin)!=(size_t)NKV)return 3;
  if(fread(kevmodel,4,16,stdin)!=16)return 3;
  int kev=(int)(hdr[19]+0.5f);
  // skin matrices pose @ rest_inv (row-major 4x4)
  for(int b=0;b<NB;b++){float*A=&pose[b*16],*B=&rest_inv[b*16],*C=&skinm[b*16];
   for(int r=0;r<4;r++)for(int c=0;c<4;c++){float v=0;for(int k=0;k<4;k++)v+=A[r*4+k]*B[k*4+c];C[r*4+c]=v;}}
  int vend=kev?NV:NVM;
  memcpy(shaped,basis,4*vend*3);
  for(int k=0;k<NKEY;k++){
   float v=keyvals[keys[k*4+3]]; if(v==0)continue;
   int start=keys[k*4],cnt=keys[k*4+1],base=keys[k*4+2];
   if(base>=vend)continue;
   for(int j=0;j<cnt;j++){int vi=base+kidx[start+j];
    shaped[vi*3]+=v*kdelta[(start+j)*3];shaped[vi*3+1]+=v*kdelta[(start+j)*3+1];shaped[vi*3+2]+=v*kdelta[(start+j)*3+2];}
  }
  for(int pi2=0;pi2<NPART;pi2++){
   Part*P=&parts[pi2]; if(P->vs>=vend)continue;
   float mw[16];
   if(P->parent>=0){float*A=&skinm[P->parent*16];
    for(int r=0;r<4;r++)for(int c=0;c<4;c++){float v=0;for(int k=0;k<4;k++)v+=A[r*4+k]*P->mw[k*4+c];mw[r*4+c]=v;}
   } else memcpy(mw,P->mw,64);
   float model[16]; if(P->rig==1)memcpy(model,kevmodel,64);
   else{memset(model,0,64);model[0]=model[5]=model[10]=model[15]=1;}
   // combined = model @ mw
   float comb[16];
   for(int r=0;r<4;r++)for(int c=0;c<4;c++){float v=0;for(int k=0;k<4;k++)v+=model[r*4+k]*mw[k*4+c];comb[r*4+c]=v;}
   for(int vi=P->vs;vi<P->ve;vi++){
    float px=shaped[vi*3],py=shaped[vi*3+1],pz=shaped[vi*3+2];
    float nx=vn[vi*3],ny=vn[vi*3+1],nz=vn[vi*3+2];
    float ox=0,oy=0,oz=0,onx=0,ony=0,onz=0;
    int ws=woff[vi],we=woff[vi+1];
    if(ws==we){ox=px;oy=py;oz=pz;onx=nx;ony=ny;onz=nz;}
    else for(int w=ws;w<we;w++){float*M=&skinm[wbone[w]*16];float wv=wval[w];
     ox+=wv*(M[0]*px+M[1]*py+M[2]*pz+M[3]);
     oy+=wv*(M[4]*px+M[5]*py+M[6]*pz+M[7]);
     oz+=wv*(M[8]*px+M[9]*py+M[10]*pz+M[11]);
     onx+=wv*(M[0]*nx+M[1]*ny+M[2]*nz);
     ony+=wv*(M[4]*nx+M[5]*ny+M[6]*nz);
     onz+=wv*(M[8]*nx+M[9]*ny+M[10]*nz);}
    pos[vi*3]  =comb[0]*ox+comb[1]*oy+comb[2]*oz+comb[3];
    pos[vi*3+1]=comb[4]*ox+comb[5]*oy+comb[6]*oz+comb[7];
    pos[vi*3+2]=comb[8]*ox+comb[9]*oy+comb[10]*oz+comb[11];
    float tx=comb[0]*onx+comb[1]*ony+comb[2]*onz;
    float ty=comb[4]*onx+comb[5]*ony+comb[6]*onz;
    float tz=comb[8]*onx+comb[9]*ony+comb[10]*onz;
    float il=1.0f/sqrtf(tx*tx+ty*ty+tz*tz+1e-18f);
    nrm[vi*3]=tx*il;nrm[vi*3+1]=ty*il;nrm[vi*3+2]=tz*il;
   }
  }
  float cam[3]={hdr[0],hdr[1],hdr[2]},tgt[3]={hdr[3],hdr[4],hdr[5]},lens=hdr[6];
  float fw[3],fl=0; for(int i=0;i<3;i++){fw[i]=tgt[i]-cam[i];fl+=fw[i]*fw[i];} fl=sqrtf(fl);
  for(int i=0;i<3;i++)fw[i]/=fl;
  float up[3]={0,0,1},rt[3]={fw[1]*up[2]-fw[2]*up[1],fw[2]*up[0]-fw[0]*up[2],fw[0]*up[1]-fw[1]*up[0]};
  float rl=sqrtf(rt[0]*rt[0]+rt[1]*rt[1]+rt[2]*rt[2]); for(int i=0;i<3;i++)rt[i]/=rl;
  float up2[3]={rt[1]*fw[2]-rt[2]*fw[1],rt[2]*fw[0]-rt[0]*fw[2],rt[0]*fw[1]-rt[1]*fw[0]};
  float focal=W*0.5f/(18.0f/lens);
  // lights relative to camera target (wave4a 3-light rig, scaled by distance)
  float cd=fl;
  float lights[3][4]={{-0.6f,-1.1f,0.52f,1.1f},{0.7f,-0.9f,0.12f,0.5f},{0,0.9f,0.57f,0.8f}};
  for(int L=0;L<3;L++){lights[L][0]=tgt[0]+lights[L][0]*cd;lights[L][1]=tgt[1]+lights[L][1]*cd;lights[L][2]=tgt[2]+lights[L][2]*cd;}
  int nl=kev?NV:NVM;
  for(int i=0;i<nl;i++){
   float*p=&pos[i*3]; float*n=&nrm[i*3];
   float d[3]={p[0]-cam[0],p[1]-cam[1],p[2]-cam[2]};
   float z=d[0]*fw[0]+d[1]*fw[1]+d[2]*fw[2]; sz[i]=z;
   float x=d[0]*rt[0]+d[1]*rt[1]+d[2]*rt[2],y=d[0]*up2[0]+d[1]*up2[1]+d[2]*up2[2];
   float iz=z>0.03f?1.0f/z:0;
   sx[i]=W/2.0f+focal*x*iz; sy[i]=H/2.0f-focal*y*iz;
   float s=0.42f;
   float view[3]={cam[0]-p[0],cam[1]-p[1],cam[2]-p[2]};
   float sgn=(n[0]*view[0]+n[1]*view[1]+n[2]*view[2]<0)?-1:1;
   for(int L=0;L<3;L++){float ld[3]={lights[L][0]-p[0],lights[L][1]-p[1],lights[L][2]-p[2]};
    float ll=sqrtf(ld[0]*ld[0]+ld[1]*ld[1]+ld[2]*ld[2]);
    float dif=sgn*(n[0]*ld[0]+n[1]*ld[1]+n[2]*ld[2])/ll;
    if(dif>0)s+=lights[L][3]*dif/(1+ll*ll*0.25f/(cd*cd*0.25f));}
   sh[i]=s;
  }
  for(int i=0;i<W*H;i++){zbuf[i]=1e9f;alpha[i]=0;}
  int nt=kev==0?NTM:(kev==1?NTKT:NT);
  for(int t=0;t<nt;t++){
   int l0=tri[t*3],l1=tri[t*3+1],l2=tri[t*3+2];
   int i0=lv[l0],i1=lv[l1],i2=lv[l2];
   if(sz[i0]<0.03f||sz[i1]<0.03f||sz[i2]<0.03f)continue;
   float x0f=fminf(sx[i0],fminf(sx[i1],sx[i2])),x1f=fmaxf(sx[i0],fmaxf(sx[i1],sx[i2]));
   float y0f=fminf(sy[i0],fminf(sy[i1],sy[i2])),y1f=fmaxf(sy[i0],fmaxf(sy[i1],sy[i2]));
   if(x1f<0||x0f>=W||y1f<0||y0f>=H)continue;
   int x0=x0f<0?0:(int)x0f,x1=x1f>=W?W-1:(int)x1f;
   int y0=y0f<0?0:(int)y0f,y1=y1f>=H?H-1:(int)y1f;
   float den=(sy[i1]-sy[i2])*(sx[i0]-sx[i2])+(sx[i2]-sx[i1])*(sy[i0]-sy[i2]);
   if(fabsf(den)<1e-9f)continue;
   float iden=1.0f/den;
   for(int py=y0;py<=y1;py++){
    float arow=((sy[i1]-sy[i2])*(0-sx[i2])+(sx[i2]-sx[i1])*(py-sy[i2]))*iden;
    float brow=((sy[i2]-sy[i0])*(0-sx[i2])+(sx[i0]-sx[i2])*(py-sy[i2]))*iden;
    float da=(sy[i1]-sy[i2])*iden, db=(sy[i2]-sy[i0])*iden;
    for(int px=x0;px<=x1;px++){
     float a=arow+da*px,b=brow+db*px,c=1-a-b;
     if(a<0||b<0||c<0)continue;
     float z=a*sz[i0]+b*sz[i1]+c*sz[i2]; int pi=py*W+px;
     if(z>=zbuf[pi])continue; zbuf[pi]=z; alpha[pi]=255;
     float s=(a*sh[i0]+b*sh[i1]+c*sh[i2])*0.55f;
     for(int ch=0;ch<3;ch++){
      float cc=a*col[l0*3+ch]+b*col[l1*3+ch]+c*col[l2*3+ch];
      img[pi*3+ch]=(cc>1.5f?cc:cc*s)*hdr[7+ch];
     }
    }
   }
  }
  // composite: alpha feather 3x3, bg grade, linear->sRGB
  float gm[3]={hdr[10],hdr[11],hdr[12]},ga[3]={hdr[13],hdr[14],hdr[15]},sat=hdr[16];
  // hdr[17],hdr[18] reserved (vignette, bg dim)
  float vig=hdr[17],bgdim=hdr[18];
  for(int py=0;py<H;py++)for(int px=0;px<W;px++){
   int pi=py*W+px;
   int asum=0,acnt=0;
   for(int dy=-1;dy<=1;dy++){int yy=py+dy; if(yy<0||yy>=H)continue;
    for(int dx=-1;dx<=1;dx++){int xx=px+dx; if(xx<0||xx>=W)continue; asum+=alpha[yy*W+xx]; acnt++;}}
   float a=(asum/(float)acnt)/255.0f;
   // sharpen interior: a=1 where centre covered and neighbours mostly covered
   if(alpha[pi])a=fminf(1.0f,a*1.6f);
   float bgl[3];
   for(int ch=0;ch<3;ch++)bgl[ch]=srgb2lin[bg[pi*3+ch]]*gm[ch]*bgdim+ga[ch];
   float lum=0.2126f*bgl[0]+0.7152f*bgl[1]+0.0722f*bgl[2];
   float vx=(px-W/2.0f)/(W/2.0f),vy=(py-H/2.0f)/(H/2.0f);
   float vf=1.0f-vig*(vx*vx+vy*vy)*0.5f;
   for(int ch=0;ch<3;ch++){
    float b=(lum+(bgl[ch]-lum)*sat)*vf;
    float v=img[pi*3+ch]*a+b*(1-a);
    v=v<=0.0031308f?v*12.92f:1.055f*powf(v,1/2.4f)-0.055f;
    if(v<0)v=0; if(v>1)v=1;
    out[pi*3+ch]=(unsigned char)(v*255);
   }
  }
  fwrite(out,1,W*H*3,stdout); fflush(stdout);
 }
 return 0;
}
