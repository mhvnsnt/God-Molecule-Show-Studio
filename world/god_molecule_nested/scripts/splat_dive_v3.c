// Software Gaussian-splat dive renderer for God Molecule nested world.
// Real material: the landed 1,113,883-splat world (pos/col/scale/opa binary).
// Camera path = render_world.py waypoints, log-distance interpolation.
// Each splat drawn as alpha disc, far-to-near, radius from its scale.
// Usage: splat_dive <splats.bin> <outdir> [first last]  (640x360 PPM frames)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
typedef struct { float x,y,z,r,g,b,s,o; } Splat;
static Splat *S; static int N;
static double HC[3]={0,0.15,0.425}, FEET[3]={0.01,0.138,0.325}, KH[3]={0.010172546030068348,0.1373560494491406,0.361};
static double C2[3]={0.010172546030068348,0.1377560494491406,0.3612}, C3[3]={0.010937546030068348,0.1377560494491406,0.3612}, C4[3]={0.010937546030068348,0.1377560494491406,0.3612};
static double R2=0.0009,R3=8.634400743083283e-05,S4=4.796889301712935e-06;
// waypoint pos/target offsets computed in main
static double WP[10][3], WT[10][3]; static int WN[9]={36,30,24,36,30,24,24,30,30};
#define W 960
#define H 540
static float img[W*H*3]; static float *depth; static int *idx;
static int cmp(const void*a,const void*b){ float da=depth[*(int*)a],db=depth[*(int*)b]; return da<db?1:-1; }
int main(int argc,char**argv){
 FILE*f=fopen(argv[1],"rb"); fseek(f,0,SEEK_END); long sz=ftell(f); fseek(f,0,SEEK_SET);
 N=sz/sizeof(Splat); S=malloc(sz); if(fread(S,1,sz,f)!=(size_t)sz)return 1; fclose(f);
 depth=malloc(N*4); idx=malloc(N*4);
 double wp[10][3]={{HC[0],HC[1]-2.6,HC[2]+0.25},{HC[0],HC[1]-0.95,HC[2]+0.12},{HC[0],HC[1]-0.52,HC[2]+0.16},
  {HC[0],HC[1]-0.22,HC[2]+0.02},{FEET[0]-0.01,FEET[1]-0.075,FEET[2]+0.03},{KH[0],KH[1]-0.012,KH[2]+0.001},
  {KH[0],KH[1]-0.0019,KH[2]+0.0002},{C2[0],C2[1]-R2*1.25,C2[2]+R2*0.3},{C3[0],C3[1]-R3*1.05,C3[2]+R3*0.25},
  {C4[0],C4[1]-S4*7,C4[2]+S4*1.5}};
 double wt[10][3]={{HC[0],HC[1],HC[2]+0.02},{HC[0],HC[1],HC[2]+0.10},{HC[0],HC[1],HC[2]+0.10},
  {FEET[0],FEET[1],FEET[2]+0.01},{FEET[0]+0.015,FEET[1],FEET[2]+0.018},{KH[0],KH[1],KH[2]},{KH[0],KH[1],KH[2]},
  {C2[0],C2[1],C2[2]},{C3[0],C3[1],C3[2]},{C4[0],C4[1],C4[2]}};
 memcpy(WP,wp,sizeof wp); memcpy(WT,wt,sizeof wt);
 int F0=argc>3?atoi(argv[3]):0, F1=argc>4?atoi(argv[4]):100000;
 int frame=0;
 for(int seg=0;seg<9;seg++) for(int k=0;k<WN[seg];k++,frame++){
  if(frame<F0||frame>F1) continue;
  double u=(double)k/WN[seg]; u=u*u*(3-2*u);
  double o0[3],o1[3],l0=0,l1=0;
  for(int i=0;i<3;i++){o0[i]=WP[seg][i]-WT[seg][i];o1[i]=WP[seg+1][i]-WT[seg+1][i];l0+=o0[i]*o0[i];l1+=o1[i]*o1[i];}
  l0=sqrt(l0);l1=sqrt(l1);
  double L=exp((1-u)*log(l0)+u*log(l1)), dir[3],dl=0;
  for(int i=0;i<3;i++){dir[i]=(1-u)*o0[i]/l0+u*o1[i]/l1;dl+=dir[i]*dir[i];} dl=sqrt(dl);
  double tt[3],cam[3],frac=fabs(l0-l1)>1e-12?(L-l1)/(l0-l1):u;
  for(int i=0;i<3;i++){tt[i]=WT[seg][i]+(WT[seg+1][i]-WT[seg][i])*(1-frac);cam[i]=tt[i]+dir[i]/dl*L;}
  // camera basis: forward = tt-cam, up ~ +Z
  double fw[3],fl=0; for(int i=0;i<3;i++){fw[i]=tt[i]-cam[i];fl+=fw[i]*fw[i];} fl=sqrt(fl);
  for(int i=0;i<3;i++)fw[i]/=fl;
  double up[3]={0,0,1},rt[3]={fw[1]*up[2]-fw[2]*up[1],fw[2]*up[0]-fw[0]*up[2],fw[0]*up[1]-fw[1]*up[0]},rl=sqrt(rt[0]*rt[0]+rt[1]*rt[1]+rt[2]*rt[2]);
  if(rl<1e-9){rt[0]=1;rt[1]=0;rt[2]=0;rl=1;} for(int i=0;i<3;i++)rt[i]/=rl;
  double up2[3]={rt[1]*fw[2]-rt[2]*fw[1],rt[2]*fw[0]-rt[0]*fw[2],rt[0]*fw[1]-rt[1]*fw[0]};
  double focal=(H/2.0)/tan(0.5*2*atan(12.0/32.0)); // 32mm lens, 24mm sensor height approx
  focal=H*0.5/(12.0/32.0);
  int m=0;
  for(int i=0;i<N;i++){
   double d[3]={S[i].x-cam[0],S[i].y-cam[1],S[i].z-cam[2]};
   double z=d[0]*fw[0]+d[1]*fw[1]+d[2]*fw[2];
   if(z<=L*0.005) continue;
   double x=d[0]*rt[0]+d[1]*rt[1]+d[2]*rt[2], y=d[0]*up2[0]+d[1]*up2[1]+d[2]*up2[2];
   double sx=W/2.0+focal*x/z, sy=H/2.0-focal*y/z;
   if(sx<-40||sx>W+40||sy<-40||sy>H+40) continue;
   if(focal*S[i].s/z<0.22 && z>L*0.6) continue; depth[i]=z; idx[m++]=i;
   // stash screen pos in img-independent arrays via depth sign trick not needed; recompute in draw
   (void)sx;(void)sy;
  }
  qsort(idx,m,4,cmp);
  memset(img,0,sizeof img);
  for(int j=0;j<m;j++){ int i=idx[j];
   double d[3]={S[i].x-cam[0],S[i].y-cam[1],S[i].z-cam[2]};
   double z=depth[i];
   double x=d[0]*rt[0]+d[1]*rt[1]+d[2]*rt[2], y=d[0]*up2[0]+d[1]*up2[1]+d[2]*up2[2];
   double sx=W/2.0+focal*x/z, sy=H/2.0-focal*y/z;
   double rad=focal*S[i].s*1.35/z; if(rad<0.85)rad=0.85; if(rad>64)rad=64;
   float a=S[i].o; a=1.0f-(1.0f-a)*(1.0f-a)*(1.0f-a); if(a>1)a=1; if(a<0.02)continue;
   int x0=(int)(sx-rad),x1=(int)(sx+rad),y0=(int)(sy-rad),y1=(int)(sy+rad);
   if(x0<0)x0=0; if(y0<0)y0=0; if(x1>=W)x1=W-1; if(y1>=H)y1=H-1;
   double r2=rad*rad;
   for(int py=y0;py<=y1;py++)for(int px=x0;px<=x1;px++){
    double dx=px-sx,dy=py-sy,dd=dx*dx+dy*dy; if(dd>r2)continue;
    float t=dd/r2; float fall=t<0.35f?1.0f:1.0f-(t-0.35f)/0.65f; fall=fall*fall*(3-2*fall); float al=a*fall; if(al<0.01)continue;
    float*pxl=&img[(py*W+px)*3];
    pxl[0]=S[i].r*al+pxl[0]*(1-al); pxl[1]=S[i].g*al+pxl[1]*(1-al); pxl[2]=S[i].b*al+pxl[2]*(1-al);
   }
  }
  char path[512]; snprintf(path,sizeof path,"%s/f%04d.ppm",argv[2],frame+1);
  FILE*o=fopen(path,"wb"); fprintf(o,"P6\n%d %d\n255\n",W,H);
  for(int i=0;i<W*H*3;i++){ float v=img[i]; v=v<=0.0031308f?v*12.92f:1.055f*powf(v,1/2.4f)-0.055f; if(v<0)v=0; if(v>1)v=1; fputc((int)(v*255),o); }
  fclose(o); printf("FRAME %d splats %d\n",frame+1,m); fflush(stdout);
 }
 return 0;
}
