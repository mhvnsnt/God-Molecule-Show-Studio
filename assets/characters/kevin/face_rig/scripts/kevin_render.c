// Software textured mesh renderer for Kevin talking clip.
// Real material: exported rigged mesh + shape keys + per-frame bone matrices
// from kevin_face_c.blend via kevin_export.py; voice/Rhubarb cues drive pose.
// Camera/lights match kevin_perform.py. Usage: kevin_render <dir> <outdir>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define W 640
#define H 480
static float *pos,*uv,*wgt,*skd,*rest,*boneM,*skv; static int *tri,*bidx;
static int NV,NT,NB,NSK,NF; static unsigned char *tex; static int TW,TH;
static float img[W*H*3]; static float zbuf[W*H];
static float *vp; // posed verts xyz
static void skin(int f){
 for(int i=0;i<NV;i++){
  float p[3]={pos[i*3],pos[i*3+1],pos[i*3+2]};
  for(int j=0;j<NSK;j++){ float v=skv[f*NSK+j]; if(v){ float*d=&skd[(i*NSK+j)*3]; p[0]+=v*d[0];p[1]+=v*d[1];p[2]+=v*d[2]; } }
  float o[3]={0,0,0};
  for(int k=0;k<2;k++){ float wt=wgt[i*2+k]; if(!wt)continue; int b=bidx[i*2+k];
   float*m=&boneM[(f*NB+b)*16]; // pose * inv(rest) precomputed, row-major
   o[0]+=wt*(m[0]*p[0]+m[1]*p[1]+m[2]*p[2]+m[3]);
   o[1]+=wt*(m[4]*p[0]+m[5]*p[1]+m[6]*p[2]+m[7]);
   o[2]+=wt*(m[8]*p[0]+m[9]*p[1]+m[10]*p[2]+m[11]);
  }
  vp[i*3]=o[0];vp[i*3+1]=o[1];vp[i*3+2]=o[2];
 }
}
int main(int argc,char**argv){
 char path[512]; FILE*f;
 snprintf(path,sizeof path,"%s/kevin_bin_meta.txt",argv[1]); f=fopen(path,"r");
 if(fscanf(f,"%d %d %d %d %d %d %d",&NV,&NT,&NB,&NSK,&NF,&TW,&TH)!=7)return 1; fclose(f);
 #define LOAD(name,ptr,type,count) snprintf(path,sizeof path,"%s/%s",argv[1],name); f=fopen(path,"rb"); ptr=malloc(sizeof(type)*(count)); if(fread(ptr,sizeof(type),count,f)!=(size_t)(count))return 2; fclose(f);
 LOAD("k_pos.bin",pos,float,NV*3) LOAD("k_uv.bin",uv,float,NV*2)
 LOAD("k_tri.bin",tri,int,NT*3) LOAD("k_w.bin",wgt,float,NV*2)
 LOAD("k_bi.bin",bidx,int,NV*2) LOAD("k_sk.bin",skd,float,NV*NSK*3)
 LOAD("k_bone.bin",boneM,float,NF*NB*16) LOAD("k_skv.bin",skv,float,NF*NSK)
 LOAD("k_tex.bin",tex,unsigned char,TW*TH*3)
 vp=malloc(NV*3*4);
 double cam[3]={1.45,-0.38,1.68}, tgt[3]={0,0,1.645};
 double fw[3],fl=0; for(int i=0;i<3;i++){fw[i]=tgt[i]-cam[i];fl+=fw[i]*fw[i];} fl=sqrt(fl);
 for(int i=0;i<3;i++)fw[i]/=fl;
 double up[3]={0,0,1},rt[3]={fw[1]*up[2]-fw[2]*up[1],fw[2]*up[0]-fw[0]*up[2],fw[0]*up[1]-fw[1]*up[0]};
 double rl=sqrt(rt[0]*rt[0]+rt[1]*rt[1]+rt[2]*rt[2]); for(int i=0;i<3;i++)rt[i]/=rl;
 double up2[3]={rt[1]*fw[2]-rt[2]*fw[1],rt[2]*fw[0]-rt[0]*fw[2],rt[0]*fw[1]-rt[1]*fw[0]};
 double focal=W*0.5/(18.0/85.0); // 85mm, 36mm sensor width
 double lights[3][4]={{1.6,-1.0,2.2,1.0},{1.5,1.4,1.5,0.35},{-1.2,0.6,2.1,0.7}};
 for(int fr=0;fr<NF;fr++){
  skin(fr);
  for(int i=0;i<W*H;i++){zbuf[i]=1e9;img[i*3]=0.012;img[i*3+1]=0.014;img[i*3+2]=0.022;}
  for(int t=0;t<NT;t++){
   float *A=&vp[tri[t*3]*3],*B=&vp[tri[t*3+1]*3],*C=&vp[tri[t*3+2]*3];
   double sx[3],sy[3],sz[3]; int bad=0;
   float*P[3]={A,B,C};
   for(int k=0;k<3;k++){ double d[3]={P[k][0]-cam[0],P[k][1]-cam[1],P[k][2]-cam[2]};
    sz[k]=d[0]*fw[0]+d[1]*fw[1]+d[2]*fw[2]; if(sz[k]<0.05)bad=1;
    double x=d[0]*rt[0]+d[1]*rt[1]+d[2]*rt[2], y=d[0]*up2[0]+d[1]*up2[1]+d[2]*up2[2];
    sx[k]=W/2.0+focal*x/sz[k]; sy[k]=H/2.0-focal*y/sz[k]; }
   if(bad)continue;
   double e1[3]={B[0]-A[0],B[1]-A[1],B[2]-A[2]},e2[3]={C[0]-A[0],C[1]-A[1],C[2]-A[2]};
   double n[3]={e1[1]*e2[2]-e1[2]*e2[1],e1[2]*e2[0]-e1[0]*e2[2],e1[0]*e2[1]-e1[1]*e2[0]};
   double nl=sqrt(n[0]*n[0]+n[1]*n[1]+n[2]*n[2]); if(nl<1e-12)continue; for(int i=0;i<3;i++)n[i]/=nl;
   double cen[3]={(A[0]+B[0]+C[0])/3,(A[1]+B[1]+C[1])/3,(A[2]+B[2]+C[2])/3};
   double view[3]={cam[0]-cen[0],cam[1]-cen[1],cam[2]-cen[2]};
   if(n[0]*view[0]+n[1]*view[1]+n[2]*view[2]<0){n[0]=-n[0];n[1]=-n[1];n[2]=-n[2];}
   double shade=0.48;
   for(int L=0;L<3;L++){ double ld[3]={lights[L][0]-cen[0],lights[L][1]-cen[1],lights[L][2]-cen[2]};
    double ll=sqrt(ld[0]*ld[0]+ld[1]*ld[1]+ld[2]*ld[2]);
    double dif=(n[0]*ld[0]+n[1]*ld[1]+n[2]*ld[2])/ll; if(dif>0)shade+=lights[L][3]*dif/(1+ll*ll*0.4); }
   int x0=fmin(sx[0],fmin(sx[1],sx[2])),x1=fmax(sx[0],fmax(sx[1],sx[2]));
   int y0=fmin(sy[0],fmin(sy[1],sy[2])),y1=fmax(sy[0],fmax(sy[1],sy[2]));
   if(x1<0||x0>=W||y1<0||y0>=H)continue;
   if(x0<0)x0=0; if(y0<0)y0=0; if(x1>=W)x1=W-1; if(y1>=H)y1=H-1;
   double den=(sy[1]-sy[2])*(sx[0]-sx[2])+(sx[2]-sx[1])*(sy[0]-sy[2]); if(fabs(den)<1e-9)continue;
   for(int py=y0;py<=y1;py++)for(int px=x0;px<=x1;px++){
    double a=((sy[1]-sy[2])*(px-sx[2])+(sx[2]-sx[1])*(py-sy[2]))/den;
    double b=((sy[2]-sy[0])*(px-sx[2])+(sx[0]-sx[2])*(py-sy[2]))/den;
    double c=1-a-b; if(a<0||b<0||c<0)continue;
    double z=a*sz[0]+b*sz[1]+c*sz[2]; int pi=py*W+px;
    if(z>=zbuf[pi])continue; zbuf[pi]=z;
    double u=a*uv[tri[t*3]*2]+b*uv[tri[t*3+1]*2]+c*uv[tri[t*3+2]*2];
    double v=a*uv[tri[t*3]*2+1]+b*uv[tri[t*3+1]*2+1]+c*uv[tri[t*3+2]*2+1];
    int tx=((int)(u*TW)%TW+TW)%TW, ty=((int)((1-v)*TH)%TH+TH)%TH;
    unsigned char*tc=&tex[(ty*TW+tx)*3];
    for(int ch=0;ch<3;ch++){ float s=tc[ch]/255.0f; s=powf(s,2.2f); img[pi*3+ch]=s*shade; }
   }
  }
  snprintf(path,sizeof path,"%s/f%04d.ppm",argv[2],fr+1);
  FILE*o=fopen(path,"wb"); fprintf(o,"P6\n%d %d\n255\n",W,H);
  for(int i=0;i<W*H*3;i++){ float v=img[i]; v=v<=0.0031308f?v*12.92f:1.055f*powf(v,1/2.4f)-0.055f; if(v<0)v=0; if(v>1)v=1; fputc((int)(v*255),o); }
  fclose(o); printf("FRAME %d\n",fr+1); fflush(stdout);
 }
 return 0;
}
