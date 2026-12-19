// Software textured/vertex-colour mesh rasterizer (wave4a proof renderer).
// Same route as kevin_render.c / splat_dive.c: real evaluated mesh exported
// from Blender per frame, rendered here because Eevee has no GPU on this VM
// and Cycles CPU is ~80s/frame. Input dir: meta.txt, tri.bin, frames.bin
// (per frame: pos f32 NV*3, col f32 NV*3, nrm f32 NV*3), cam.txt
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define W 640
#define H 480
static float img[W*H*3]; static float zbuf[W*H];
int main(int argc,char**argv){
 char path[512]; FILE*f;
 snprintf(path,sizeof path,"%s/meta.txt",argv[1]); f=fopen(path,"r");
 int NV,NT,NF; if(fscanf(f,"%d %d %d",&NV,&NT,&NF)!=3)return 1; fclose(f);
 double cam[3],tgt[3],lens,bg[3];
 snprintf(path,sizeof path,"%s/cam.txt",argv[1]); f=fopen(path,"r");
 if(fscanf(f,"%lf %lf %lf %lf %lf %lf %lf %lf %lf %lf",&cam[0],&cam[1],&cam[2],&tgt[0],&tgt[1],&tgt[2],&lens,&bg[0],&bg[1],&bg[2])!=10)return 1; fclose(f);
 int*tri=malloc(sizeof(int)*NT*3);
 snprintf(path,sizeof path,"%s/tri.bin",argv[1]); f=fopen(path,"rb");
 if(fread(tri,4,NT*3,f)!=(size_t)(NT*3))return 2; fclose(f);
 snprintf(path,sizeof path,"%s/frames.bin",argv[1]); FILE*ff=fopen(path,"rb");
 float*pos=malloc(4*NV*3),*col=malloc(4*NV*3),*nrm=malloc(4*NV*3);
 snprintf(path,sizeof path,"%s/cols.bin",argv[1]); f=fopen(path,"rb");
 if(fread(col,4,NV*3,f)!=(size_t)(NV*3))return 2; fclose(f);
 double fw[3],fl=0; for(int i=0;i<3;i++){fw[i]=tgt[i]-cam[i];fl+=fw[i]*fw[i];} fl=sqrt(fl);
 for(int i=0;i<3;i++)fw[i]/=fl;
 double up[3]={0,0,1},rt[3]={fw[1]*up[2]-fw[2]*up[1],fw[2]*up[0]-fw[0]*up[2],fw[0]*up[1]-fw[1]*up[0]};
 double rl=sqrt(rt[0]*rt[0]+rt[1]*rt[1]+rt[2]*rt[2]); for(int i=0;i<3;i++)rt[i]/=rl;
 double up2[3]={rt[1]*fw[2]-rt[2]*fw[1],rt[2]*fw[0]-rt[0]*fw[2],rt[0]*fw[1]-rt[1]*fw[0]};
 double focal=W*0.5/(18.0/lens);
 double lights[3][4]={{-1.2,-2.2,1.4,1.1},{1.4,-1.8,0.6,0.5},{0,1.8,1.5,0.8}};
 // scale lights relative to camera distance for Kevin-scale scenes
 double cd=fl; for(int L=0;L<3;L++){lights[L][0]=cam[0]+(lights[L][0])*cd*0.5;lights[L][1]=cam[1]+(lights[L][1]+2.9)*cd*0.5-0.0;lights[L][2]=tgt[2]+(lights[L][2]-0.36)*cd*0.5;}
 for(int fr=0;fr<NF;fr++){
  if(fread(pos,4,NV*3,ff)!=(size_t)(NV*3))return 3;
  if(fread(nrm,4,NV*3,ff)!=(size_t)(NV*3))return 3;
  for(int i=0;i<W*H;i++){zbuf[i]=1e9;img[i*3]=bg[0];img[i*3+1]=bg[1];img[i*3+2]=bg[2];}
  for(int t=0;t<NT;t++){
   float*A=&pos[tri[t*3]*3],*B=&pos[tri[t*3+1]*3],*C=&pos[tri[t*3+2]*3];
   double sx[3],sy[3],sz[3]; int bad=0; float*P[3]={A,B,C};
   for(int k=0;k<3;k++){double d[3]={P[k][0]-cam[0],P[k][1]-cam[1],P[k][2]-cam[2]};
    sz[k]=d[0]*fw[0]+d[1]*fw[1]+d[2]*fw[2]; if(sz[k]<0.03)bad=1;
    double x=d[0]*rt[0]+d[1]*rt[1]+d[2]*rt[2],y=d[0]*up2[0]+d[1]*up2[1]+d[2]*up2[2];
    sx[k]=W/2.0+focal*x/sz[k]; sy[k]=H/2.0-focal*y/sz[k];}
   if(bad)continue;
   int x0=fmin(sx[0],fmin(sx[1],sx[2])),x1=fmax(sx[0],fmax(sx[1],sx[2]));
   int y0=fmin(sy[0],fmin(sy[1],sy[2])),y1=fmax(sy[0],fmax(sy[1],sy[2]));
   if(x1<0||x0>=W||y1<0||y0>=H)continue;
   if(x0<0)x0=0; if(y0<0)y0=0; if(x1>=W)x1=W-1; if(y1>=H)y1=H-1;
   double den=(sy[1]-sy[2])*(sx[0]-sx[2])+(sx[2]-sx[1])*(sy[0]-sy[2]); if(fabs(den)<1e-9)continue;
   // per-vertex shading
   double sh[3];
   for(int k=0;k<3;k++){float*n=&nrm[tri[t*3+k]*3]; double s=0.42;
    double view[3]={cam[0]-P[k][0],cam[1]-P[k][1],cam[2]-P[k][2]};
    double sgn=(n[0]*view[0]+n[1]*view[1]+n[2]*view[2]<0)?-1:1;
    for(int L=0;L<3;L++){double ld[3]={lights[L][0]-P[k][0],lights[L][1]-P[k][1],lights[L][2]-P[k][2]};
     double ll=sqrt(ld[0]*ld[0]+ld[1]*ld[1]+ld[2]*ld[2]);
     double dif=sgn*(n[0]*ld[0]+n[1]*ld[1]+n[2]*ld[2])/ll; if(dif>0)s+=lights[L][3]*dif/(1+ll*ll*0.25);}
    sh[k]=s;}
   for(int py=y0;py<=y1;py++)for(int px=x0;px<=x1;px++){
    double a=((sy[1]-sy[2])*(px-sx[2])+(sx[2]-sx[1])*(py-sy[2]))/den;
    double b=((sy[2]-sy[0])*(px-sx[2])+(sx[0]-sx[2])*(py-sy[2]))/den;
    double c=1-a-b; if(a<0||b<0||c<0)continue;
    double z=a*sz[0]+b*sz[1]+c*sz[2]; int pi=py*W+px;
    if(z>=zbuf[pi])continue; zbuf[pi]=z;
    double s=a*sh[0]+b*sh[1]+c*sh[2];
    for(int ch=0;ch<3;ch++){
     double cc=a*col[tri[t*3]*3+ch]+b*col[tri[t*3+1]*3+ch]+c*col[tri[t*3+2]*3+ch];
     img[pi*3+ch]=cc>1.5?cc:cc*s*0.55; // emissive colours >1.5 pass unshaded
    }
   }
  }
  snprintf(path,sizeof path,"%s/f%04d.ppm",argv[2],fr+1);
  FILE*o=fopen(path,"wb"); fprintf(o,"P6\n%d %d\n255\n",W,H);
  for(int i=0;i<W*H*3;i++){float v=img[i]; v=v<=0.0031308f?v*12.92f:1.055f*powf(v,1/2.4f)-0.055f; if(v<0)v=0; if(v>1)v=1; fputc((int)(v*255),o);}
  fclose(o); printf("FRAME %d/%d\n",fr+1,NF); fflush(stdout);
 }
 return 0;
}
