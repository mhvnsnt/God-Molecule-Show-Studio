// God Molecule world v4 renderer (own code, Dec 21 2026)
// v4: per-planet physics wired (planet_physics.py): gravity levels, wind,
// Gerstner/dispersion waves, atmosphere composition (Rayleigh/scale height),
// weather precipitation by type, fog, flora/fauna/bird motion scaled by g.
// Modes: orbital | surface | splat. Reads raw float data exported by export_raw.py
// Features: chunked LOD terrain + frustum/distance culling, CC0 PBR detail
// (diffuse/normal/rough, two-scale rotated blend = no square tiling seams),
// sun shadow map + AO, GGX-ish specular, water fresnel/glint/foam, aerial
// perspective fog, volumetric-look cloud layers, instanced flora billboards
// with wind + LOD culling, 3D rock/crystal cones, atmosphere scattering rim,
// rings with shadow, true 3DGS covariance splatting front-to-back with
// transmittance early-out, bloom + god rays + ACES + saturation (no-flatten).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <omp.h>
#define W 1280
#define H 720
typedef struct{float x,y,z;} V3;
static V3 v3(float x,float y,float z){V3 a={x,y,z};return a;}
static V3 add(V3 a,V3 b){return v3(a.x+b.x,a.y+b.y,a.z+b.z);}
static V3 sub(V3 a,V3 b){return v3(a.x-b.x,a.y-b.y,a.z-b.z);}
static V3 mul(V3 a,float s){return v3(a.x*s,a.y*s,a.z*s);}
static float dot(V3 a,V3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static V3 cross(V3 a,V3 b){return v3(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static float len(V3 a){return sqrtf(dot(a,a));}
static V3 norm(V3 a){float l=len(a)+1e-9f;return mul(a,1/l);}
static float clampf(float x,float a,float b){return x<a?a:x>b?b:x;}
static float lerpf(float a,float b,float u){return a+(b-a)*u;}
static float smooth(float u){u=clampf(u,0,1);return u*u*(3-2*u);}
static float *img,*zb; // HDR rgb, depth
// v4 physics params (order = export_raw.py PHYS_ORDER), earthlike defaults
static float phys[20]={1,6,0.6f,0.5f,18,1.8f,0.01f,0,9,4,0.002f,5,0.3f,0.8f,2.2f,1,8.5f,1.2f,4,0.4f};
#define P_GREL phys[0]
#define P_WIND phys[1]
#define P_WDIR phys[2]
#define P_WAMP phys[3]
#define P_WLEN phys[4]
#define P_WOMEGA phys[5]
#define P_WCAP phys[6]
#define P_PTYPE ((int)phys[7])
#define P_PFALL phys[8]
#define P_PRATE phys[9]
#define P_FOGEXT phys[10]
#define P_CDRIFT phys[11]
#define P_FLORAHZ phys[12]
#define P_STRIDEHZ phys[13]
#define P_FLAPHZ phys[14]
#define P_RAY phys[15]
#define P_SCALEHT phys[16]
#define P_AIRDENS phys[17]
#define P_BEAUFORT phys[18]
#define P_GUST phys[19]
static float fog_k(void){return clampf(0.0027f*(0.55f+0.45f*clampf(P_RAY,0.2f,2.2f))*(1.0f+clampf(P_PRATE,0,20)*0.018f)+clampf(P_FOGEXT*0.030f,0,0.0006f),0.0013f,0.0062f);}
static float fbm2(float,float);
static float gust_now(float t){return 1.0f+clampf(P_GUST,0,1.2f)*0.45f*(fbm2(t*0.55f,3.31f)-0.5f)*2.0f;}
static long long stat_tri=0,stat_tri_culled=0,stat_flora=0,stat_flora_culled=0,stat_splat=0,stat_splat_culled=0;
static float *loadf(const char*p,long n){FILE*f=fopen(p,"rb");if(!f){fprintf(stderr,"missing %s\n",p);exit(1);}float*b=malloc(n*4);if(fread(b,4,n,f)!=(size_t)n){fprintf(stderr,"short %s\n",p);exit(1);}fclose(f);return b;}
static unsigned char *loadu(const char*p,long n){FILE*f=fopen(p,"rb");if(!f){fprintf(stderr,"missing %s\n",p);exit(1);}unsigned char*b=malloc(n);if(fread(b,1,n,f)!=(size_t)n){fprintf(stderr,"short %s\n",p);exit(1);}fclose(f);return b;}
// bilinear periodic sample rgb float tex
static V3 texrgb(float*t,int tw,int th,float u,float v){
 u=u-floorf(u);v=clampf(v,0,0.9999f);float x=u*tw-0.5f,y=v*th-0.5f;
 int x0=(int)floorf(x),y0=(int)floorf(y);float fx=x-x0,fy=y-y0;
 int xa=((x0%tw)+tw)%tw,xb=(xa+1)%tw,ya=((y0%th)+th)%th,yb=(ya+1)%th;
 V3 c=v3(0,0,0);
 for(int k=0;k<3;k++){float a=t[(ya*tw+xa)*3+k],b=t[(ya*tw+xb)*3+k],d=t[(yb*tw+xa)*3+k],e=t[(yb*tw+xb)*3+k];
  float val=lerpf(lerpf(a,b,fx),lerpf(d,e,fx),fy); if(k==0)c.x=val;else if(k==1)c.y=val;else c.z=val;}
 return c;}
static V3 texrgb_n(float*t,int tw,int th,float u,float v){
 int x=((int)(u*tw)%tw+tw)%tw,y=((int)(v*th)%th+th)%th;float*q=&t[(y*tw+x)*3];return v3(q[0],q[1],q[2]);}
static float tex1_n(float*t,int tw,int th,float u,float v){
 int x=((int)(u*tw)%tw+tw)%tw,y=((int)(v*th)%th+th)%th;return t[y*tw+x];}
static float tex1(float*t,int tw,int th,float u,float v){
 u=u-floorf(u);v=v-floorf(v);float x=u*tw-0.5f,y=v*th-0.5f;
 int x0=(int)floorf(x),y0=(int)floorf(y);float fx=x-x0,fy=y-y0;
 int xa=((x0%tw)+tw)%tw,xb=(xa+1)%tw,ya=((y0%th)+th)%th,yb=(ya+1)%th;
 return lerpf(lerpf(t[ya*tw+xa],t[ya*tw+xb],fx),lerpf(t[yb*tw+xa],t[yb*tw+xb],fx),fy);}
static float hash2(int x,int y){unsigned h=x*374761393u+y*668265263u;h=(h^(h>>13))*1274126177u;return (h^(h>>16))/4294967295.0f;}
// smooth value noise + fbm (v3 water domain warp / sky breakup, no sine stripes)
static float vnoise(float x,float y){
 int ix=(int)floorf(x),iy=(int)floorf(y);float fx=x-ix,fy=y-iy;
 fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);
 return lerpf(lerpf(hash2(ix,iy),hash2(ix+1,iy),fx),lerpf(hash2(ix,iy+1),hash2(ix+1,iy+1),fx),fy);}
static float fbm2(float x,float y){
 return vnoise(x,y)*0.55f+vnoise(x*2.13f+7.3f,y*2.13f+2.9f)*0.30f+vnoise(x*4.41f+13.7f,y*4.41f+9.1f)*0.15f;}
// ---- post: bloom + god rays + ACES + saturation + vignette
static void post(float sunx,float suny,float godray){
 // v3: bright-pass blur + god rays at 320x180, bilinear upsample in composite
 #define BW 320
 #define BH 180
 float *blur=malloc(BW*BH*3*4);
 #pragma omp parallel for schedule(static)
 for(int y=0;y<BH;y++)for(int x=0;x<BW;x++){float acc[3]={0,0,0};
  for(int dy=0;dy<4;dy++)for(int dx=0;dx<4;dx++){int i=(y*4+dy)*W+(x*4+dx);
   float l=0.2126f*img[i*3]+0.7152f*img[i*3+1]+0.0722f*img[i*3+2];
   float b=smooth((l-0.75f)/0.9f);for(int k=0;k<3;k++)acc[k]+=img[i*3+k]*b;}
  for(int k=0;k<3;k++)blur[(y*BW+x)*3+k]=acc[k]/16.0f;}
 for(int pass=0;pass<3;pass++){float*src=malloc(BW*BH*3*4);memcpy(src,blur,BW*BH*3*4);int r=1<<pass;
  #pragma omp parallel for schedule(static)
  for(int y=0;y<BH;y++)for(int x=0;x<BW;x++){float sm[3]={0,0,0};int n=0;
   for(int dy=-r;dy<=r;dy++)for(int dx=-r;dx<=r;dx++){int xx=clampf(x+dx,0,BW-1),yy=clampf(y+dy,0,BH-1);
    for(int k=0;k<3;k++)sm[k]+=src[(yy*BW+xx)*3+k];n++;}
   for(int k=0;k<3;k++)blur[(y*BW+x)*3+k]=sm[k]/n;}
  free(src);}
 float *rays=calloc(BW*BH*3,4);
 if(godray>0&&sunx>-0.2f&&sunx<1.2f&&suny>-0.2f&&suny<1.2f){
  #pragma omp parallel for schedule(static)
  for(int y=0;y<BH;y++)for(int x=0;x<BW;x++){
   float px=x/(float)BW,py=y/(float)BH;float sm[3]={0,0,0};float decay=1;
   for(int i=0;i<24;i++){float u=i/24.0f;float qx=lerpf(px,sunx,u*0.85f),qy=lerpf(py,suny,u*0.85f);
    int ix=clampf(qx*BW,0,BW-1),iy=clampf(qy*BH,0,BH-1);
    for(int k=0;k<3;k++)sm[k]+=blur[(iy*BW+ix)*3+k]*decay;decay*=0.92f;}
   for(int k=0;k<3;k++)rays[(y*BW+x)*3+k]=sm[k]/24.0f;}}
 #pragma omp parallel for schedule(static)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){int i=y*W+x;float c[3];
  float bx=x*0.25f-0.5f,by=y*0.25f-0.5f;
  int x0=clampf(floorf(bx),0,BW-1),y0=clampf(floorf(by),0,BH-1);
  int x1=x0<BW-1?x0+1:x0,y1=y0<BH-1?y0+1:y0;
  float fx=clampf(bx-x0,0,1),fy=clampf(by-y0,0,1);
  for(int k=0;k<3;k++){
   float bl=lerpf(lerpf(blur[(y0*BW+x0)*3+k],blur[(y0*BW+x1)*3+k],fx),
                  lerpf(blur[(y1*BW+x0)*3+k],blur[(y1*BW+x1)*3+k],fx),fy);
   float ry=lerpf(lerpf(rays[(y0*BW+x0)*3+k],rays[(y0*BW+x1)*3+k],fx),
                  lerpf(rays[(y1*BW+x0)*3+k],rays[(y1*BW+x1)*3+k],fx),fy);
   c[k]=img[i*3+k]+bl*0.55f+ry*godray*1.9f;}
  float l=0.2126f*c[0]+0.7152f*c[1]+0.0722f*c[2];
  float cmax=fmaxf(c[0],fmaxf(c[1],c[2])),cmin=fminf(c[0],fminf(c[1],c[2]));
  float vib=1.38f+0.20f*clampf(1-(cmax-cmin)*2.6f,0,1); // v3 vibrance
  for(int k=0;k<3;k++)c[k]=l+(c[k]-l)*vib;
  float vx=(x/(float)W-0.5f)*2,vy=(y/(float)H-0.5f)*2;
  float vig=1-0.28f*(vx*vx+vy*vy)*0.5f;
  for(int k=0;k<3;k++){float v=c[k]*0.82f*vig;
   v=clampf(v*(2.51f*v+0.03f)/(v*(2.43f*v+0.59f)+0.14f),0,1);
   img[i*3+k]=powf(v,0.88f)+(hash2(x*3+k,y*5)-0.5f)*(1.6f/255.0f);}} // v3 dither
 free(blur);free(rays);}
static void write_frame(FILE*out){
 unsigned char *row=malloc(W*3);
 for(int y=0;y<H;y++){for(int x=0;x<W;x++)for(int k=0;k<3;k++)
   row[x*3+k]=(unsigned char)(clampf(img[(y*W+x)*3+k],0,1)*255);
  fwrite(row,1,W*3,out);}
 free(row);}
// ================= ORBITAL =================
static float *alb,*hgt,*wat,*cld,*pal; static int ring_flag;
static void orbital_frame(float t,float rot){
 V3 deep=v3(pal[0],pal[1],pal[2]),atmo=v3(pal[27],pal[28],pal[29]),skyT=v3(pal[30],pal[31],pal[32]),skyH=v3(pal[33],pal[34],pal[35]);
 V3 sun=norm(v3(-0.55f,0.35f,0.76f));
 float cx=W*0.5f+sinf(t*0.7f)*18,cy=H*0.52f,r=H*0.40f*(1+0.03f*sinf(t*0.5f));
 float sunx=cx+sun.x*r*2.6f,suny=cy-sun.y*r*2.6f;
 #pragma omp parallel for schedule(dynamic,16)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  float u=x/(float)W,v=y/(float)H;
  float nx=(x-cx)/r,ny=(cy-y)/r,d2=nx*nx+ny*ny;
  V3 c=v3(0,0,0);
  if(d2>0.98f){ // v3: sky only where planet does not cover it
  c=add(mul(skyT,1-v),mul(skyH,v));c=mul(c,0.34f);
  float neb=0;for(int o=0;o<4;o++){int s=4<<o;float gx=u*s,gy=v*s*0.56f;
   int ix=(int)gx,iy=(int)gy;float fx=gx-ix,fy=gy-iy;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);
   neb+=lerpf(lerpf(hash2(ix,iy),hash2(ix+1,iy),fx),lerpf(hash2(ix,iy+1),hash2(ix+1,iy+1),fx),fy)/(o+2);}
  c=add(c,mul(atmo,powf(clampf(neb-0.35f,0,1),2)*0.55f));
  float st=hash2(x,y);if(st>0.9985f)c=add(c,mul(v3(0.9f,0.95f,1), (st-0.9985f)*500*(1-v*0.5f)));
  // sun glow
  float dx=(x-sunx)/(W*0.42f),dy=(y-suny)/(H*0.42f);float g=expf(-(dx*dx+dy*dy)*5.5f);
  c=add(c,mul(v3(1,0.9f,0.72f),g*0.5f+expf(-(dx*dx+dy*dy)*260)*1.2f));
  // ring back
  if(ring_flag){float tilt=0.32f;float ex=nx,ey=ny/tilt;float rad=sqrtf(ex*ex+ey*ey);
   if(rad>1.18f&&rad<2.05f&&ny>-0.06f){float bands=0.5f+0.5f*sinf(rad*34+2.6f*sinf(rad*9)+ (vnoise(nx*3.1f+9,ny*3.1f)-0.5f)*2.2f); bands=bands*bands*(3-2*bands);
    float a=smooth((rad-1.22f)*4.5f)*smooth((2.02f-rad)*3.5f)*(0.30f+0.42f*bands)*smooth((fabsf(ny)+0.02f)*14);
    V3 rc=add(mul(v3(pal[6],pal[7],pal[8]),0.9f),mul(atmo,0.35f));
    c=add(mul(c,1-a),mul(rc,a*1.15f));}}
  } // end sky-only
  if(d2<=1.0f){
   float nz=sqrtf(1-d2);V3 n=v3(nx,ny,nz);
   float lat=asinf(clampf(ny,-1,1)),lon=atan2f(nx,fmaxf(nz,1e-4f));
   float tu=(lon+rot)/(2*M_PI)+0.5f,tv=0.5f-lat/M_PI;
   V3 a=texrgb(alb,2048,1024,tu,tv);float w=tex1(wat,2048,1024,tu,tv);
   // bump normal from height gradient
   float e=0.0015f;float hx=tex1(hgt,2048,1024,tu+e,tv)-tex1(hgt,2048,1024,tu-e,tv);
   float hy=tex1(hgt,2048,1024,tu,tv+e)-tex1(hgt,2048,1024,tu,tv-e);
   V3 bn=norm(add(n,add(mul(v3(1,0,0),-hx*2.2f*(1-w)),mul(v3(0,1,0),hy*2.2f*(1-w)))));
   float dif=clampf(dot(bn,sun),0,1);float term=smooth((dif-0.02f)/0.25f);
   float shade=0.05f+1.05f*powf(dif,0.85f);
   // cloud shadow: sample cloud offset toward sun
   float csh=tex1(cld,2048,1024,tu+0.012f,tv-0.006f);
   V3 col=mul(a,shade*(1-csh*0.45f*term));
   V3 hv=norm(add(sun,v3(0,0,1)));
   float spec=powf(clampf(dot(bn,hv),0,1),110)*w*term;
   col=add(col,mul(v3(0.9f,0.95f,1),spec*1.1f));
   float cu=tu+rot*0.018f+0.02f+t*(0.0006f+clampf(P_CDRIFT,0,30)*0.00045f); // v4 wind cloud drift
   float ca=tex1(cld,2048,1024,cu,tv)*(0.2f+0.85f*dif);
   // cloud self shading by second sample
   float ca2=tex1(cld,2048,1024,cu+0.004f,tv);
   V3 cloudc=mul(v3(1,0.99f,0.97f),shade*(0.75f+0.35f*ca));
   cloudc=mul(cloudc,1-clampf(ca-ca2,0,1)*0.5f);
   col=add(mul(col,1-ca*0.85f),mul(cloudc,ca*0.85f));
   // Rayleigh-ish fresnel atmosphere
   float fres=powf(1-nz,clampf(22.0f/fmaxf(P_SCALEHT,2.0f),1.5f,4.2f)); // v4 rim thickness = scale height
   col=add(col,mul(atmo,fres*(0.3f+0.9f*term)*0.95f*clampf(0.55f+0.45f*P_RAY,0.5f,1.6f)));
   // night side city-less: keep faint atmo only
   c=col;
  } else {
   float halo=powf(clampf(1.30f+clampf(P_SCALEHT,2,20)*0.012f-sqrtf(d2),0,1),2.2f)*0.65f*clampf(0.55f+0.45f*P_RAY,0.5f,1.6f); // v4 halo = scale height x Rayleigh
   float sunface=clampf(0.5f+ (nx*sun.x+ny*sun.y)*0.9f,0.05f,1);
   c=add(mul(c,1-halo),mul(atmo,halo*sunface*1.3f));
  }
  if(ring_flag){float tilt=0.32f;float ex=nx,ey=ny/tilt;float rad=sqrtf(ex*ex+ey*ey);
   if(rad>1.18f&&rad<2.05f&&ny<0.06f){float bands=0.5f+0.5f*sinf(rad*34+2.6f*sinf(rad*9)+ (vnoise(nx*3.1f+9,ny*3.1f)-0.5f)*2.2f); bands=bands*bands*(3-2*bands);
    float a=smooth((rad-1.22f)*4.5f)*smooth((2.02f-rad)*3.5f)*(0.30f+0.42f*bands)*smooth((fabsf(ny)+0.02f)*14);
    // planet shadow on ring
    float sh=lerpf(0.35f,1.0f,smooth((nx+0.25f)*2.2f)*smooth((sqrtf(d2)-0.95f)*3.0f));
    V3 rc=add(mul(v3(pal[6],pal[7],pal[8]),0.9f),mul(atmo,0.35f));
    c=add(mul(c,1-a),mul(rc,a*1.2f*sh));}}
  int i=(y*W+x)*3;img[i]=c.x;img[i+1]=c.y;img[i+2]=c.z;zb[y*W+x]=1e9f;
 }
 post(sunx/W,suny/H,0.35f);
}
// ================= SURFACE =================
static float *sh_,*salb,*shadowm,*aom,*detD,*detN,*detR,*detDisp,*sprite,*sprite2,*inst,*rocks,*fauna; static int nfauna;
static int ninst,nrocks; static float sea_h;
#define TILE 240.0f
#define NGRID 512
static float height_at(float x,float z){
 float u=x/TILE,v=z/TILE;return tex1(sh_,NGRID,NGRID,u,v)*26.0f;}
typedef struct{float sx,sy,depth;V3 wp;} Vert;
static V3 cam_pos,cam_fwd,cam_right,cam_up;static float focal;
static int project(V3 p,Vert*o){
 V3 rel=sub(p,cam_pos);float d=dot(rel,cam_fwd);if(d<0.6f)return 0;
 o->sx=W/2+focal*dot(rel,cam_right)/d;o->sy=H/2-focal*dot(rel,cam_up)/d;o->depth=d;o->wp=p;return 1;}
static V3 sun_dir;static float cur_t;
static V3 shade_terrain(V3 wp){
 float u=wp.x/TILE,v=wp.z/TILE;
 V3 base=texrgb(salb,NGRID,NGRID,u,v);
 float e=0.9f;float hx=height_at(wp.x+e,wp.z)-height_at(wp.x-e,wp.z);
 float hz=height_at(wp.x,wp.z+e)-height_at(wp.x,wp.z-e);
 V3 n=norm(v3(-hx/(2*e),1,-hz/(2*e)));
 // CC0 PBR detail, two scales, second rotated 37deg + warped: no square seams
 float warp=tex1_n(sh_,NGRID,NGRID,u*3+0.37f,v*3)*0.6f;
 float disp=tex1_n(detDisp,1024,1024,wp.x*0.055f,wp.z*0.055f);
 warp+=(disp-0.5f)*0.14f; // parallax-occlusion approx from CC0 displacement
 V3 d1=texrgb_n(detD,1024,1024,wp.x*0.055f+warp,wp.z*0.055f);
 float ca=0.8f,sa=0.6f;
 V3 d2=texrgb_n(detD,1024,1024,(wp.x*ca-wp.z*sa)*0.013f+0.41f,(wp.x*sa+wp.z*ca)*0.013f+warp*0.3f);
 V3 detail=mul(add(mul(d1,0.62f),mul(d2,0.38f)),1.55f);
 float dlum=0.2126f*detail.x+0.7152f*detail.y+0.0722f*detail.z;
 V3 albedo=v3(base.x*lerpf(dlum,detail.x,0.38f),base.y*lerpf(dlum,detail.y,0.38f),base.z*lerpf(dlum,detail.z,0.38f));
 // v3: saturation restore on albedo (detail multiply washed 20263 out in v2)
 {float al=0.2126f*albedo.x+0.7152f*albedo.y+0.0722f*albedo.z;
  albedo=v3(al+(albedo.x-al)*1.14f,al+(albedo.y-al)*1.14f,al+(albedo.z-al)*1.14f);}
 // normal detail (tangent approx: perturb xz)
 V3 nd=texrgb_n(detN,1024,1024,wp.x*0.055f+warp,wp.z*0.055f);
 n=norm(add(n,v3((nd.x-0.5f)*0.85f,0,(nd.y-0.5f)*0.85f)));
 float rough=tex1_n(detR,1024,1024,wp.x*0.055f,wp.z*0.055f);
 float shad=tex1(shadowm,NGRID,NGRID,u,v);
 float ao=tex1(aom,NGRID,NGRID,u,v);
 V3 atmo=v3(pal[27],pal[28],pal[29]),skyH=v3(pal[33],pal[34],pal[35]);
 float dif=clampf(dot(n,sun_dir),0,1);
 V3 view=norm(sub(cam_pos,wp));V3 hv=norm(add(sun_dir,view));
 float spec=powf(clampf(dot(n,hv),0,1),lerpf(90,8,rough))*(1-rough)*0.35f;
 V3 col=mul(albedo,(0.32f+1.15f*dif*shad)*ao);
 col=add(col,mul(skyH,0.07f*ao)); // hemisphere ambient
 col=add(col,mul(v3(1,0.93f,0.8f),spec*shad));
 // wet shore darkening + sheen
 float wet=smooth((sea_h*26+0.7f-wp.y)/1.4f);
 col=mul(col,1-wet*0.3f);
 float caust=powf(clampf(sinf(wp.x*2.2f+cur_t*2.0f)*sinf(wp.z*1.9f-cur_t*1.6f),0,1),3)*wet;
 col=add(col,mul(v3(0.75f,0.95f,1),caust*0.35f*shad));col=add(col,mul(v3(0.9f,0.95f,1),wet*powf(clampf(dot(n,hv),0,1),60)*0.4f));
 float dist=len(sub(wp,cam_pos));
 float fog=1-expf(-dist*fog_k()); // v4 fog from atmosphere/weather
 V3 fogc=add(mul(skyH,0.72f),mul(atmo,0.42f));
 {float fl=0.2126f*fogc.x+0.7152f*fogc.y+0.0722f*fogc.z;
  fogc=v3(fl+(fogc.x-fl)*1.30f,fl+(fogc.y-fl)*1.30f,fl+(fogc.z-fl)*1.30f);} // v4 saturated fog, no wash
 return add(mul(col,1-fog),mul(fogc,fog));}
static void tri(Vert a,Vert b,Vert c,int mode,V3 flatcol){
 float minx=fminf(a.sx,fminf(b.sx,c.sx)),maxx=fmaxf(a.sx,fmaxf(b.sx,c.sx));
 float miny=fminf(a.sy,fminf(b.sy,c.sy)),maxy=fmaxf(a.sy,fmaxf(b.sy,c.sy));
 if(maxx<0||minx>=W||maxy<0||miny>=H){stat_tri_culled++;return;}
 int x0=clampf(minx,0,W-1),x1=clampf(maxx,0,W-1),y0=clampf(miny,0,H-1),y1=clampf(maxy,0,H-1);
 float den=(b.sy-c.sy)*(a.sx-c.sx)+(c.sx-b.sx)*(a.sy-c.sy);if(fabsf(den)<1e-6f)return;
 stat_tri++;
 for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
  float w0=((b.sy-c.sy)*(x-c.sx)+(c.sx-b.sx)*(y-c.sy))/den;
  float w1=((c.sy-a.sy)*(x-c.sx)+(a.sx-c.sx)*(y-c.sy))/den;
  float w2=1-w0-w1;if(w0<0||w1<0||w2<0)continue;
  float iz=w0/a.depth+w1/b.depth+w2/c.depth;float depth=1/iz;
  int idx=y*W+x;if(depth>=zb[idx])continue;
  V3 wp=mul(add(add(mul(a.wp,w0/a.depth),mul(b.wp,w1/b.depth)),mul(c.wp,w2/c.depth)),depth);
  V3 col;
  if(mode==0){col=shade_terrain(wp);zb[idx]=depth;}
  else if(mode==1){ // water
   if(depth>zb[idx]+1.2f)continue; // v3 overdraw reject (near water drawn first)
   float t=cur_t;
   float dist=len(sub(wp,cam_pos));
   // v3: domain-warped fbm height field, gradient by finite difference.
   // No directional sine sum, so no regular striping at distance; high
   // frequency octaves fade out with distance (anti-aliasing).
   float wvx=cosf(P_WDIR)*P_WIND*0.011f*gust_now(t),wvz=sinf(P_WDIR)*P_WIND*0.011f*gust_now(t); // v4 wind advection
   float warp1=fbm2(wp.x*0.045f+t*wvx,wp.z*0.045f+t*wvz)-0.5f;
   float warp2=fbm2(wp.x*0.045f+31.7f-t*wvz,wp.z*0.045f+17.3f+t*wvx)-0.5f;
   float px=wp.x+warp1*7.0f,pz=wp.z+warp2*7.0f;
   float fade_hi=clampf(30.0f/(dist+6.0f),0.06f,1.0f);   // high-freq distance fade
   float fade_mid=clampf(70.0f/(dist+10.0f),0.18f,1.0f);
   #define WH(X,Z) ((vnoise((X)*0.055f+t*wvx*1.4f,(Z)*0.055f+t*wvz*1.4f)*0.72f \
     + vnoise((X)*0.16f+t*wvx*3.0f,(Z)*0.16f+t*wvz*3.0f)*0.28f)*fade_mid \
     + vnoise((X)*0.42f+t*wvx*9.0f,(Z)*0.42f+t*wvz*9.0f)*0.30f*fade_hi \
     + vnoise((X)*1.3f+t*wvx*18.0f,(Z)*1.3f+t*wvz*18.0f)*0.11f*fade_hi*fade_hi)
   float eps=0.55f;
   float chop=clampf(0.22f+P_WIND*0.045f,0.25f,1.05f)*clampf(1.15f-P_GREL*0.25f,0.7f,1.25f); // v4 wind chop, low-g steeper
   float gx=(WH(px+eps,pz)-WH(px-eps,pz))/(2*eps)*chop;
   float gz=(WH(px,pz+eps)-WH(px,pz-eps))/(2*eps)*chop;
   V3 n=norm(v3(-gx,1,-gz));
   V3 view=norm(sub(cam_pos,wp));
   float fres=0.035f+0.965f*powf(1-clampf(dot(n,view),0,1),5);
   V3 deep=v3(pal[0],pal[1],pal[2]),shal=v3(pal[3],pal[4],pal[5]),skyH=v3(pal[33],pal[34],pal[35]);
   float th=height_at(wp.x,wp.z);float depthw=clampf((sea_h*26-th)/4.0f,0,1);
   V3 body=add(mul(shal,1-depthw),mul(deep,depthw));
   // richer body colour (v3): saturate shallow/deep blend
   {float bl=0.2126f*body.x+0.7152f*body.y+0.0722f*body.z;
    body=v3(bl+(body.x-bl)*1.14f,bl+(body.y-bl)*1.14f,bl+(body.z-bl)*1.14f);}
   V3 hv=norm(add(sun_dir,view));
   float glint=(powf(clampf(dot(n,hv),0,1),260)*2.0f+powf(clampf(dot(n,hv),0,1),42)*0.30f)*fade_mid;
   // reflection approximation v3: reflected sky gradient + mirrored terrain
   // tint sampled along reflection dir at two distances + broad sun disc +
   // horizon haze so distant water melts into sky instead of striping.
   V3 refl_dir=norm(v3(-view.x+2*n.x*dot(n,view),fabsf(2*n.y*dot(n,view)-view.y),-view.z+2*n.z*dot(n,view)));
   V3 skyT2=v3(pal[30],pal[31],pal[32]),atmo2=v3(pal[27],pal[28],pal[29]);
   float ry=clampf(refl_dir.y*1.7f,0,1);ry=ry*ry*(3-2*ry);
   V3 refl=add(mul(skyH,1-ry),mul(skyT2,ry));
   refl=add(refl,mul(atmo2,powf(1-ry,2)*0.30f));
   float mir_h=height_at(wp.x+refl_dir.x*20,wp.z+refl_dir.z*20);
   V3 mir=texrgb(salb,NGRID,NGRID,(wp.x+refl_dir.x*20)/TILE,(wp.z+refl_dir.z*20)/TILE);
   float mir2_h=height_at(wp.x+refl_dir.x*46,wp.z+refl_dir.z*46);
   V3 mir2=texrgb(salb,NGRID,NGRID,(wp.x+refl_dir.x*46)/TILE,(wp.z+refl_dir.z*46)/TILE);
   refl=add(mul(refl,0.66f),add(mul(mir,smooth((mir_h-sea_h*26)/6.0f)*0.34f),
                                  mul(mir2,smooth((mir2_h-sea_h*26)/8.0f)*0.22f)));
   refl=add(refl,mul(v3(1,0.9f,0.72f),powf(clampf(dot(refl_dir,sun_dir),0,1),140)*2.2f
                                        +powf(clampf(dot(refl_dir,sun_dir),0,1),18)*0.22f));
   col=add(mul(body,0.74f),mul(refl,clampf(fres*1.05f,0,1)));
   col=add(col,mul(v3(1,0.93f,0.78f),glint));
   // foam: warped noise threshold at shore, no sine product grid
   float fn=fbm2(px*0.55f+t*0.35f,pz*0.55f-t*0.28f);
   float foam=fmaxf(smooth((0.5f-depthw*3.6f))*smooth((fn-0.52f)*3.2f),
     smooth((fn-(0.86f-clampf(P_WCAP,0,0.5f)*0.9f))*4.0f)*clampf(P_WCAP*2.2f,0,0.85f)); // v4 whitecaps by wind/gravity
   col=add(col,mul(v3(0.95f,0.98f,1),clampf(foam,0,1)*0.38f*fade_mid));
   float fog=1-expf(-dist*fog_k());
   V3 wfogc=add(mul(skyH,0.8f),mul(atmo2,0.3f));
   {float fl=0.2126f*wfogc.x+0.7152f*wfogc.y+0.0722f*wfogc.z;
    wfogc=v3(fl+(wfogc.x-fl)*1.35f,fl+(wfogc.y-fl)*1.35f,fl+(wfogc.z-fl)*1.35f);}
   col=add(mul(col,1-fog),mul(wfogc,fog)); // v4 saturated water fog
   float alpha=0.84f;
   img[idx*3]=img[idx*3]*(1-alpha)+col.x*alpha;
   img[idx*3+1]=img[idx*3+1]*(1-alpha)+col.y*alpha;
   img[idx*3+2]=img[idx*3+2]*(1-alpha)+col.z*alpha;
   if(depth<zb[idx])zb[idx]=depth;
   continue;
  } else { // flat shaded (rocks/crystals) with fog
   float dist=len(sub(wp,cam_pos));float fog=1-expf(-dist*fog_k()*1.25f);
   V3 skyH=v3(pal[33],pal[34],pal[35]);
   col=add(mul(flatcol,1-fog),mul(skyH,fog*0.9f));zb[idx]=depth;}
  img[idx*3]=col.x;img[idx*3+1]=col.y;img[idx*3+2]=col.z;
 }}
static void surface_frame(float t,float camz){
 cur_t=t;
 float camx=120+sinf(t*0.35f)*16;
 float ground=height_at(camx,camz);
 cam_pos=v3(camx,fmaxf(ground,sea_h*26)+7.5f+sinf(t*0.6f)*0.8f,camz);
 V3 target=v3(camx+sinf(t*0.35f+0.4f)*10,cam_pos.y-3.2f,camz+60);
 cam_fwd=norm(sub(target,cam_pos));
 cam_right=norm(cross(cam_fwd,v3(0,1,0)));cam_up=cross(cam_right,cam_fwd);
 focal=H*0.5f/tanf(27.5f*M_PI/180);
 sun_dir=norm(v3(0.55f,0.62f,0.45f));
 // sky
 V3 skyT=v3(pal[30],pal[31],pal[32]),skyH=v3(pal[33],pal[34],pal[35]),atmo=v3(pal[27],pal[28],pal[29]);
 float sun_sx=0,sun_sy=0;{Vert sv;V3 sp=add(cam_pos,mul(sun_dir,400));
  V3 rel=sub(sp,cam_pos);float d=dot(rel,cam_fwd);
  sun_sx=(W/2+focal*dot(rel,cam_right)/d)/W;sun_sy=(H/2-focal*dot(rel,cam_up)/d)/H;}
 #pragma omp parallel for schedule(dynamic,16)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  float nx=(x-W/2)/focal,ny=(H/2-y)/focal;
  V3 dir=norm(add(cam_fwd,add(mul(cam_right,nx),mul(cam_up,ny))));
  float h=clampf(dir.y*1.6f+0.12f,0,1);h=h*h*(3-2*h); // v3 smoothstep sky gradient
  V3 c=mul(add(mul(skyH,1-h),mul(skyT,h)),0.78f);
  c=add(c,mul(atmo,(fbm2(dir.x*3.2f+5,dir.y*3.2f+dir.z*2.0f)-0.5f)*0.10f*(1-h))); // breakup
  float sd=clampf(dot(dir,sun_dir),0,1);
  c=add(c,mul(v3(1,0.9f,0.72f),powf(sd,350)*3.0f+powf(sd,24)*0.35f+powf(sd,4)*0.12f));
  // two cloud layers projected on dome planes
  if(dir.y>0.015f){
   for(int L=0;L<2;L++){
    float dist=(L?130:70)/dir.y;V3 p=add(cam_pos,mul(dir,dist));
    float cu=p.x*0.0016f+t*clampf(P_CDRIFT,0,30)*0.00042f*(L+1)*cosf(P_WDIR),cv=p.z*0.0016f+t*clampf(P_CDRIFT,0,30)*0.00042f*(L+1)*sinf(P_WDIR); // v4 cloud drift = wind
    float cl=tex1(cld,2048,1024,cu,cv*0.5f);
    float a=smooth((cl-0.42f)*1.55f)*(L?0.30f:0.46f)*smooth(dir.y*6);
    float shade=0.72f+0.45f*powf(sd,3);
    V3 cc=mul(add(mul(v3(1,0.99f,0.97f),0.85f),mul(skyH,0.25f)),shade);cc=add(cc,mul(v3(1,0.9f,0.75f),powf(sd,18)*0.35f*a));
    c=add(mul(c,1-a),mul(cc,a));}}
  // ring arc in sky
  if(ring_flag){float rc=dir.y-0.34f-dir.x*0.12f+(fbm2(dir.x*4.0f+11,dir.z*4.0f)-0.5f)*0.045f;
   float band=expf(-powf(rc*7.5f,2));
   float stripes=0.72f+0.28f*sinf(rc*95.0f+2.4f*sinf(dir.x*7.0f)); // v3 soft, warped stripes
   stripes=stripes*stripes*(3-2*stripes);
   c=add(c,mul(add(mul(v3(pal[6],pal[7],pal[8]),0.8f),mul(atmo,0.3f)),band*stripes*0.34f*smooth(dir.y*5)));}
  // distant peaks haze handled by fog; stars faint up top
  float st=hash2(x,y);if(st>0.9992f&&dir.y>0.35f)c=add(c,mul(v3(0.9f,0.95f,1),(st-0.9992f)*300*(dir.y-0.35f)));
  int i=(y*W+x);img[i*3]=c.x;img[i*3+1]=c.y;img[i*3+2]=c.z;zb[i]=1e9f;}
 // terrain chunks with LOD: chunk 30u, step by distance; frustum cull by chunk centre
 for(int cz=-1;cz<6;cz++)for(int cx=-3;cx<=3;cx++){
  float wx0=camx+cx*30-15,wz0=camz+cz*30;
  V3 centre=v3(wx0+15,height_at(wx0+15,wz0+15),wz0+15);
  V3 rel=sub(centre,cam_pos);float dist=len(rel);
  if(dot(rel,cam_fwd)<-20){stat_tri_culled+=100;continue;}
  int step=dist<45?1:dist<85?2:dist<140?4:8;
  float cell=TILE/NGRID*step;
  int n=(int)(30/cell);
  for(int j=0;j<n;j++)for(int i=0;i<n;i++){
   float x0=wx0+i*cell,z0=wz0+j*cell;
   V3 p00=v3(x0,height_at(x0,z0),z0),p10=v3(x0+cell,height_at(x0+cell,z0),z0);
   V3 p01=v3(x0,height_at(x0,z0+cell),z0+cell),p11=v3(x0+cell,height_at(x0+cell,z0+cell),z0+cell);
   Vert a,b,c2,d;
   if(project(p00,&a)&&project(p10,&b)&&project(p01,&c2))tri(a,b,c2,0,v3(0,0,0));
   if(project(p10,&b)&&project(p11,&d)&&project(p01,&c2))tri(b,d,c2,0,v3(0,0,0));
  }}
 // water plane (segmented for waves/foam interpolation)
 float wy=sea_h*26;
 // v4 Gerstner-sum vertex waves: 4 components around wind dir, wavelength/
 // amplitude from Pierson-Moskowitz-style Hs, phase speed from deep-water
 // dispersion omega=sqrt(g*k) (planet_physics.py). Scene scale: amp x0.35.
 float wamp=clampf(P_WAMP*0.35f,0.03f,0.60f)*gust_now(cur_t);
 float wlen=clampf(P_WLEN,7.0f,64.0f);
 for(int j=0;j<40;j++)for(int i=0;i<32;i++){
  float x0=camx-120+i*7.5f,z0=camz-15+j*6.0f;
  #define WY(X,Z) (wy \
   +wamp*0.55f*sinf((6.28318f/wlen)*(cosf(P_WDIR)*(X)+sinf(P_WDIR)*(Z))-P_WOMEGA*cur_t) \
   +wamp*0.28f*sinf((6.28318f/(wlen*0.52f))*(cosf(P_WDIR+0.42f)*(X)+sinf(P_WDIR+0.42f)*(Z))-P_WOMEGA*1.39f*cur_t+1.7f) \
   +wamp*0.17f*sinf((6.28318f/(wlen*0.27f))*(cosf(P_WDIR-0.55f)*(X)+sinf(P_WDIR-0.55f)*(Z))-P_WOMEGA*1.93f*cur_t+4.1f))
  V3 p00=v3(x0,WY(x0,z0),z0),p10=v3(x0+7.5f,WY(x0+7.5f,z0),z0),p01=v3(x0,WY(x0,z0+6.0f),z0+6.0f),p11=v3(x0+7.5f,WY(x0+7.5f,z0+6.0f),z0+6.0f);
  Vert a,b,c2,d;
  if(project(p00,&a)&&project(p10,&b)&&project(p01,&c2))tri(a,b,c2,1,v3(0,0,0));
  if(project(p10,&b)&&project(p11,&d)&&project(p01,&c2))tri(b,d,c2,1,v3(0,0,0));}
 // rocks / crystals: 3D cones, 6 sides
 V3 rockc=v3(pal[18],pal[19],pal[20]),flora=v3(pal[36],pal[37],pal[38]);
 for(int i=0;i<nrocks;i++){
  float x=rocks[i*5],y=rocks[i*5+1],z=rocks[i*5+2],s=rocks[i*5+3],kind=rocks[i*5+4];
  // wrap z into view window
  float zz=z;while(zz<camz-10)zz+=TILE;while(zz>camz+TILE-10)zz-=TILE;
  float xx=x;while(xx<camx-130)xx+=TILE;while(xx>camx+130)xx-=TILE;
  V3 base=v3(xx,y-0.2f,zz);float dist=len(sub(base,cam_pos));
  if(dist>150||dot(sub(base,cam_pos),cam_fwd)<0)continue;
  float hh=s*(kind>0.86f?2.6f:1.1f);
  V3 apex=v3(xx,y+hh,zz);
  for(int k=0;k<6;k++){float a0=k*M_PI/3+i,a1=(k+1)*M_PI/3+i;
   V3 b0=v3(xx+cosf(a0)*s,y-0.2f,zz+sinf(a0)*s),b1=v3(xx+cosf(a1)*s,y-0.2f,zz+sinf(a1)*s);
   V3 n=norm(cross(sub(b1,b0),sub(apex,b0)));if(n.y<0)n=mul(n,-1);
   float dif=0.3f+1.05f*clampf(dot(n,sun_dir),0,1);
   V3 col=mul(kind>0.86f?flora:rockc,dif*(kind>0.86f?1.15f:0.8f));
   Vert va,vb,vc;if(project(b0,&va)&&project(b1,&vb)&&project(apex,&vc))tri(va,vb,vc,2,col);}}
 // flora billboards far-to-near via simple depth buckets (sort indices by dist desc, sampled)
 int *order=malloc(ninst*sizeof(int));float *dists=malloc(ninst*sizeof(float));
 for(int i=0;i<ninst;i++){order[i]=i;
  float zz=inst[i*5+2];while(zz<camz-10)zz+=TILE;while(zz>camz+TILE-10)zz-=TILE;
  dists[i]=zz-camz;}
 // insertion via qsort_r substitute: simple shell sort on order by dists
 for(int gap=ninst/2;gap>0;gap/=2)for(int i=gap;i<ninst;i++){int tmp=order[i];int j=i;
  while(j>=gap&&dists[order[j-gap]]<dists[tmp]){order[j]=order[j-gap];j-=gap;}order[j]=tmp;}
 for(int oi=0;oi<ninst;oi++){int i=order[oi];if(fmodf(i*0.61803f,1.0f)>0.36f){stat_flora_culled++;continue;}
  float x=inst[i*5],y=inst[i*5+1],z=inst[i*5+2],s=inst[i*5+3],kind=inst[i*5+4];
  float zz=z;while(zz<camz-10)zz+=TILE;while(zz>camz+TILE-10)zz-=TILE;
  float xx=x;while(xx<camx-130)xx+=TILE;while(xx>camx+130)xx-=TILE;
  V3 base=v3(xx,y,zz);V3 rel=sub(base,cam_pos);float dist=len(rel);
  if(dist>145||dot(rel,cam_fwd)<2){stat_flora_culled++;continue;}
  Vert vb;if(!project(base,&vb)){stat_flora_culled++;continue;}
  float size=focal*s/dist;if(size<2){stat_flora_culled++;continue;}
  size=fminf(size,260);
  float sway=(sinf(t*6.28318f*fmaxf(P_FLORAHZ,0.05f)+i*1.7f)*0.6f+0.4f*(fbm2(t*0.8f,i*0.37f)-0.5f)*2.0f)*size*clampf(0.012f+P_WIND*0.0045f*gust_now(t),0.015f,0.11f)*(s/3)* (cosf(P_WDIR)>=0?1.0f:-1.0f); // v4 wind sway, pendulum freq sqrt(g/L)
  float *spr=kind>0.45f?sprite:sprite2;
  int x0=vb.sx-size/2,x1=vb.sx+size/2,y1=vb.sy,y0=vb.sy-size;
  float fog=1-expf(-dist*fog_k()*1.25f);V3 skyH2=v3(pal[33],pal[34],pal[35]);
  stat_flora++;
  int blk=size>150?2:1;
  for(int yy=fmaxf(y0,0);yy<fminf(y1,H-1);yy+=blk)for(int xx2=fmaxf(x0,0);xx2<fminf(x1,W-1);xx2+=blk){
   float u=(xx2-x0)/(float)(x1-x0);float v=(yy-y0)/(float)(y1-y0);
   u-=sway/size*(1-v);
   if(u<0||u>=1)continue;
   int tx=u*255,ty=v*255;float *px=&spr[(ty*256+tx)*4];
   if(px[3]<0.16f)continue;
   int idx=yy*W+xx2;if(vb.depth>=zb[idx])continue;
   // v3 volume: cylindrical wrap shading + sun-side gradient + base AO
   float wrap=0.62f+0.55f*sinf(3.14159f*clampf(u,0,1));
   float sunside=0.82f+0.36f*u;
   float shade=(0.30f+0.82f*(1-v))*wrap*sunside*(0.55f+0.45f*smooth(v*3.5f));
   float tint=0.88f+0.24f*fmodf(i*0.61803f,1.0f); // per-instance variation
   V3 basec=mul(v3(px[0],px[1],px[2]),tint);
   V3 col=mul(basec,shade);
   col=add(col,mul(basec,0.20f*(1-v))); // backlit leaf glow
   // rim light where alpha falls off toward sprite edge
   int txr=tx<254?tx+2:tx;float rim=clampf(px[3]-spr[(ty*256+txr)*4+3],0,1);
   col=add(col,mul(v3(1,0.94f,0.8f),rim*0.55f*(1-v)));
   col=add(mul(col,1-fog),mul(skyH2,fog*0.9f));
   float al=clampf((px[3]-0.14f)/0.52f,0,1); // v3 crisper alpha edge
   for(int by2=0;by2<blk;by2++)for(int bx2=0;bx2<blk;bx2++){
    int jdx=(yy+by2)*W+(xx2+bx2);if(yy+by2>=H||xx2+bx2>=W)continue;
    if(vb.depth>=zb[jdx])continue;
    img[jdx*3]=img[jdx*3]*(1-al)+col.x*al;
    img[jdx*3+1]=img[jdx*3+1]*(1-al)+col.y*al;
    img[jdx*3+2]=img[jdx*3+2]*(1-al)+col.z*al;
    if(al>0.55f)zb[jdx]=vb.depth;}}}
 free(order);free(dists);
 // fauna: animated quadrupeds (body/head/legs/tail, gait) + grazers, own geometry
 for(int i=0;i<nfauna;i++){
  float fx=fauna[i*6],fy=fauna[i*6+1],fz=fauna[i*6+2],fs=fauna[i*6+3]*1.35f,fk=fauna[i*6+4],ph=fauna[i*6+5]; // v3 scale up
  float zz=fz+sinf(t*0.11f*sqrtf(fmaxf(P_GREL,0.2f))+ph)*6; // v4 Froude wander speed sqrt(g)while(zz<camz-10)zz+=TILE;while(zz>camz+TILE-10)zz-=TILE;
  float xx=fx+cosf(t*0.09f*sqrtf(fmaxf(P_GREL,0.2f))+ph)*6;while(xx<camx-130)xx+=TILE;while(xx>camx+130)xx-=TILE;
  float gy=height_at(xx,zz);if(gy<sea_h*26)continue;
  V3 base=v3(xx,gy,zz);float dist=len(sub(base,cam_pos));
  if(dist>120||dot(sub(base,cam_pos),cam_fwd)<2)continue;
  float hd=ph+t*0.05f;V3 fwd2=v3(sinf(hd),0,cosf(hd));V3 side=v3(fwd2.z,0,-fwd2.x);
  float gait=6.28318f*fmaxf(P_STRIDEHZ,0.1f); // v4 stride freq sqrt(g/L)
  float bob=fabsf(sinf(t*gait+ph))*0.08f*fs*clampf(1.0f/fmaxf(P_GREL,0.3f),0.6f,1.9f); // low-g bound higher
  V3 bodyc=mul(add(mul(flora,0.85f),mul(rockc,0.55f)),fk>0.5f?1.08f:0.88f); // v3 contrast accent
  // body ellipsoid as 6-sided prism + head cone + 4 legs gait + tail
  V3 c0=add(base,v3(0,0.85f*fs+bob,0));
  for(int k=0;k<6;k++){float a0=k*M_PI/3,a1=(k+1)*M_PI/3;
   V3 r0=add(mul(side,cosf(a0)*0.34f*fs),v3(0,sinf(a0)*0.34f*fs,0));
   V3 r1=add(mul(side,cosf(a1)*0.34f*fs),v3(0,sinf(a1)*0.34f*fs,0));
   V3 A=add(add(c0,mul(fwd2,-0.75f*fs)),r0),B=add(add(c0,mul(fwd2,-0.75f*fs)),r1);
   V3 C=add(add(c0,mul(fwd2,0.75f*fs)),r1),D=add(add(c0,mul(fwd2,0.75f*fs)),r0);
   V3 n=norm(cross(sub(B,A),sub(D,A)));float dif=0.35f+1.0f*clampf(dot(n,sun_dir),0,1);
   Vert va,vb,vc,vd;
   float dorsal=(sinf(a0)+sinf(a1))*0.5f>0.55f?1.28f:1.0f; // v3 bright dorsal stripe
   if(project(A,&va)&&project(B,&vb)&&project(C,&vc))tri(va,vb,vc,2,mul(bodyc,dif*dorsal));
   if(project(A,&va)&&project(C,&vc)&&project(D,&vd))tri(va,vc,vd,2,mul(bodyc,dif*dorsal));}
  V3 head=add(add(c0,mul(fwd2,1.15f*fs)),v3(0,0.28f*fs+sinf(t*1.7f+ph)*0.06f,0));
  for(int k=0;k<6;k++){float a0=k*M_PI/3,a1=(k+1)*M_PI/3;
   V3 b0=add(add(c0,mul(fwd2,0.75f*fs)),add(mul(side,cosf(a0)*0.24f*fs),v3(0,0.18f*fs+sinf(a0)*0.24f*fs,0)));
   V3 b1=add(add(c0,mul(fwd2,0.75f*fs)),add(mul(side,cosf(a1)*0.24f*fs),v3(0,0.18f*fs+sinf(a1)*0.24f*fs,0)));
   Vert va,vb,vc;if(project(b0,&va)&&project(b1,&vb)&&project(head,&vc))tri(va,vb,vc,2,mul(add(mul(bodyc,0.7f),mul(flora,0.55f)),1.15f));}
  for(int leg=0;leg<4;leg++){
   float lx=(leg<2?0.5f:-0.5f)*fs,lz=(leg%2?0.22f:-0.22f)*fs;
   float swing=sinf(t*gait+ph+(leg==0||leg==3?0:M_PI))*0.28f*fs;
   V3 hip=add(add(base,mul(fwd2,lx)),add(mul(side,lz),v3(0,0.7f*fs,0)));
   V3 foot=add(add(base,mul(fwd2,lx+swing)),mul(side,lz));
   Vert va,vb;if(project(hip,&va)&&project(foot,&vb)){
    int steps=22;for(int q=0;q<steps;q++){float u=q/(float)steps;
     int x=lerpf(va.sx,vb.sx,u),y=lerpf(va.sy,vb.sy,u);
     int lw=vb.depth<42?2:1;for(int o=-lw;o<=lw;o++){int xx2=x+o;if(xx2<0||xx2>=W||y<0||y>=H)continue;
      int idx=y*W+xx2;float dep=lerpf(va.depth,vb.depth,u);
      if(dep<zb[idx]){img[idx*3]=bodyc.x*0.7f;img[idx*3+1]=bodyc.y*0.7f;img[idx*3+2]=bodyc.z*0.7f;zb[idx]=dep;}}}}}}
 // birds
 for(int i=0;i<7;i++){
  float bx=camx+sinf(t*0.23f+i*2.4f)*38+cosf(P_WDIR)*P_WIND*0.35f*sinf(t*0.4f+i),bz=camz+55+i*9,by=cam_pos.y+9+sinf(t*0.9f+i)*2*clampf(1.0f/fmaxf(P_GREL,0.3f),0.6f,1.8f); // v4 wind drift, low-g soar
  Vert vb;if(!project(v3(bx,by,bz),&vb))continue;
  float flap=sinf(t*6.28318f*fmaxf(P_FLAPHZ,0.2f)+i*1.3f)*8; int sz=focal*1.7f/vb.depth; // v4 flap freq sqrt(g)
  for(int k=-sz;k<=sz;k++){int x=vb.sx+k,y=vb.sy-fabsf(k)*flap/fmaxf(sz,1)*0.6f;
   if(x<0||x>=W||y<0||y>=H)continue;int idx=y*W+x;
   img[idx*3]*=0.25f;img[idx*3+1]*=0.25f;img[idx*3+2]*=0.3f;}}
 // v4 weather precipitation: type by planet (0 rain 1 dust 2 mist
 // 3 crystal_dust 4 ash 5 snow), fall speed = terminal velocity from
 // drag balance at this gravity/air density, drift = wind + gusts.
 {
  int ptype=P_PTYPE;
  float rate=clampf(P_PRATE,0,24);
  if(ptype==2){ // mist: large soft drifting banks
   for(int i=0;i<26;i++){
    float hx=hash2(i*7+1,13),hy=hash2(i*7+2,29);
    float cxp=fmodf(hx+t*0.008f*P_WIND*cosf(P_WDIR)*gust_now(t),1.2f)-0.1f;
    float cyp=0.35f+hy*0.6f;
    int R=70+(int)(hx*130);
    for(int y=fmaxf(0,(cyp*H)-R);y<fminf(H-1,(cyp*H)+R);y+=3)
     for(int x=fmaxf(0,(cxp*W)-R);x<fminf(W-1,(cxp*W)+R);x+=3){
      float dx=(x-cxp*W)/R,dy=(y-cyp*H)/(R*0.45f);float d2=dx*dx+dy*dy;if(d2>1)continue;
      float a=0.055f*(1-d2)*(0.5f+rate*0.06f);int idx=y*W+x;
      img[idx*3]=img[idx*3]*(1-a)+0.82f*a;img[idx*3+1]=img[idx*3+1]*(1-a)+0.88f*a;img[idx*3+2]=img[idx*3+2]*(1-a)+0.95f*a;}}
  } else if(rate>0.05f){
   float rate_vis=(ptype==0?rate:rate*4.5f); // dust/ash/snow mm-equiv understates particle count
   int N=(int)clampf(350+rate_vis*240,350,5200);
   float fall_cyc=clampf(P_PFALL/14.0f,0.07f,0.9f); // screen cycles/sec
   float drift=cosf(P_WDIR)*P_WIND*0.011f*gust_now(t);
   for(int i=0;i<N;i++){
    float hx=hash2(i*3+1,101),hy=hash2(i*3+2,211),hz=hash2(i*3+3,307);
    float depth_s=0.35f+hz*0.65f; // near particles faster/bigger
    float yy=fmodf(hy+t*fall_cyc*depth_s,1.0f);
    float sway=(ptype==5||ptype==4)?sinf(t*(1.2f+hz)+i)*0.012f:0.0f;
    float xx=fmodf(hx+t*drift*depth_s+sway+1.0f,1.0f);
    int x=(int)(xx*W),y=(int)(yy*H);
    if(x<2||x>=W-2||y<2||y>=H-2)continue;
    float tw=0.55f+0.45f*sinf(t*9.0f+i*2.39f); // crystal sparkle
    V3 pc;float alpha;int len_px=1,wid=1,horiz=0;
    if(ptype==0){pc=v3(0.75f,0.85f,1.0f);alpha=0.20f*depth_s;len_px=7+(int)(P_PFALL*1.1f*depth_s);}
    else if(ptype==1){pc=v3(0.92f,0.72f,0.45f);alpha=0.20f*depth_s;len_px=10+(int)(P_WIND*1.3f*depth_s);horiz=1;}
    else if(ptype==3){pc=v3(0.65f,0.95f,1.0f);alpha=0.75f*tw*depth_s;len_px=2;wid=2;}
    else if(ptype==4){pc=v3(0.42f,0.36f,0.32f);alpha=0.62f*depth_s;len_px=2;wid=2;}
    else{pc=v3(0.97f,0.98f,1.0f);alpha=0.85f*depth_s;len_px=2+(hz>0.7f?1:0);wid=len_px;} // snow
    for(int q=0;q<len_px;q++)for(int o=0;o<wid;o++){
     int px=horiz?x+q:x+o-(wid/2),py=horiz?y+o:y+q;
     if(px<0||px>=W||py<0||py>=H)continue;int idx=py*W+px;
     float a=alpha*(horiz||ptype==0?1.0f-q/(float)len_px*0.6f:1.0f);
     img[idx*3]=img[idx*3]*(1-a)+pc.x*a;img[idx*3+1]=img[idx*3+1]*(1-a)+pc.y*a;img[idx*3+2]=img[idx*3+2]*(1-a)+pc.z*a;}}
  }
 }
 post(sun_sx,sun_sy,0.95f);
}
// ================= SPLAT (true 3DGS) =================
static float *spos,*scol,*sscale,*squat,*sopa;static unsigned char *slevel;static int nsplat;
typedef struct{float depth;int idx;} SItem;
static int cmp_s(const void*a,const void*b){float d=((SItem*)a)->depth-((SItem*)b)->depth;return d<0?-1:d>0?1:0;}
static void splat_frame(float t,float dist,float az,float el){
 V3 tgt=v3(0,0.3f,0.3f);V3 cam=add(tgt,v3(dist*cosf(el)*sinf(az),dist*sinf(el),dist*cosf(el)*cosf(az)));
 V3 fwd=norm(sub(tgt,cam));V3 right=norm(cross(fwd,v3(0,1,0)));V3 up=cross(right,fwd);
 float f=H*0.5f/tanf(27.5f*M_PI/180);
 // nested level focus: fade levels by distance (LOD streaming)
 float focus=clampf((19-dist)/17.85f,0,1)*4.0f;
 #pragma omp parallel for schedule(dynamic,16)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){int i=y*W+x;
  float v=y/(float)H;V3 c=add(mul(v3(0.015f,0.02f,0.06f),1-v),mul(v3(0.05f,0.03f,0.10f),v));
  float st=hash2(x,y);if(st>0.9988f)c=add(c,mul(v3(0.9f,0.95f,1),(st-0.9988f)*600));
  img[i*3]=c.x;img[i*3+1]=c.y;img[i*3+2]=c.z;zb[i]=1;}
 float *trans=malloc(W*H*4);for(int i=0;i<W*H;i++)trans[i]=1;
 SItem *items=malloc(nsplat*sizeof(SItem));int n=0;
 for(int i=0;i<nsplat;i++){
  V3 p=v3(spos[i*3],spos[i*3+1],spos[i*3+2]);V3 rel=sub(p,cam);
  float d=dot(rel,fwd);if(d<0.8f){stat_splat_culled++;continue;}
  float sx=W/2+f*dot(rel,right)/d,sy=H/2-f*dot(rel,up)/d;
  if(sx<-40||sx>W+40||sy<-40||sy>H+40){stat_splat_culled++;continue;}
  items[n].depth=d;items[n].idx=i;n++;}
 qsort(items,n,sizeof(SItem),cmp_s); // front to back
 for(int ii=0;ii<n;ii++){int i=items[ii].idx;float d=items[ii].depth;
  V3 p=v3(spos[i*3],spos[i*3+1],spos[i*3+2]);V3 rel=sub(p,cam);
  float sx=W/2+f*dot(rel,right)/d,sy=H/2-f*dot(rel,up)/d;
  // 3D covariance from quat+scale, project Jacobian
  float qx=squat[i*4],qy=squat[i*4+1],qz=squat[i*4+2],qw=squat[i*4+3];
  float R[9]={1-2*(qy*qy+qz*qz),2*(qx*qy-qz*qw),2*(qx*qz+qy*qw),
              2*(qx*qy+qz*qw),1-2*(qx*qx+qz*qz),2*(qy*qz-qx*qw),
              2*(qx*qz-qy*qw),2*(qy*qz+qx*qw),1-2*(qx*qx+qy*qy)};
  float s0=sscale[i*3],s1=sscale[i*3+1],s2=sscale[i*3+2];
  // Sigma = R diag(s^2) R^T ; camera axes right/up/fwd
  float axes[3][3]={{right.x,right.y,right.z},{up.x,up.y,up.z},{fwd.x,fwd.y,fwd.z}};
  float cov[3][3];
  for(int a=0;a<3;a++)for(int b=0;b<3;b++){float sum=0;
   for(int k=0;k<3;k++){float va=0,vb=0;float sc=k==0?s0:k==1?s1:s2;
    for(int m=0;m<3;m++){va+=axes[a][m]*R[m*3+k];vb+=axes[b][m]*R[m*3+k];}
    sum+=va*vb*sc*sc;}
   cov[a][b]=sum;}
  float j=f/d;
  float c00=cov[0][0]*j*j+1.35f,c01=cov[0][1]*j*j,c11=cov[1][1]*j*j+1.35f;
  float det=c00*c11-c01*c01;if(det<1e-6f)continue;
  float rad=3*sqrtf(fmaxf(c00,c11));rad=clampf(rad,2.4f,30);
  float lvlw=expf(-powf(slevel[i]-focus,2)*0.22f); // nested LOD emphasis, never removes level
  float alpha0=sopa[i]*lvlw;
  if(alpha0<0.01f){stat_splat_culled++;continue;}
  stat_splat++;
  float ic00=c11/det,ic01=-c01/det,ic11=c00/det;
  int x0=clampf(sx-rad,0,W-1),x1=clampf(sx+rad,0,W-1),y0=clampf(sy-rad,0,H-1),y1=clampf(sy+rad,0,H-1);
  V3 col=v3(scol[i*3],scol[i*3+1],scol[i*3+2]);
  col=mul(col,1.12f); // held colours dark; lift without flattening hue
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
   int idx=y*W+x;if(trans[idx]<0.012f)continue;
   float dx=x-sx,dy=y-sy;
   float power=-0.5f*(ic00*dx*dx+2*ic01*dx*dy+ic11*dy*dy);
   if(power<-9)continue;
   float a=clampf(alpha0*expf(power),0,0.99f);
   float w=trans[idx]*a;
   img[idx*3]+=col.x*w;img[idx*3+1]+=col.y*w;img[idx*3+2]+=col.z*w;
   trans[idx]*=(1-a);}}
 free(items);free(trans);
 post(0.78f,0.22f,0.25f);
}
int main(int argc,char**argv){
 img=malloc(W*H*3*4);zb=malloc(W*H*4);
 char path[1024];
 if(!strcmp(argv[1],"planet")){
  const char*dir=argv[2];int seed=atoi(argv[3]);int frames=atoi(argv[4]);
  snprintf(path,sizeof path,"%s/p%d_alb.raw",dir,seed);alb=loadf(path,2048*1024*3);
  snprintf(path,sizeof path,"%s/p%d_height.raw",dir,seed);hgt=loadf(path,2048*1024);
  snprintf(path,sizeof path,"%s/p%d_water.raw",dir,seed);wat=loadf(path,2048*1024);
  snprintf(path,sizeof path,"%s/p%d_cloud.raw",dir,seed);cld=loadf(path,2048*1024);
  snprintf(path,sizeof path,"%s/p%d_pal.raw",dir,seed);pal=loadf(path,39);
  snprintf(path,sizeof path,"%s/p%d_meta.raw",dir,seed);float*meta=loadf(path,4);sea_h=meta[1];ring_flag=(int)meta[2];
  snprintf(path,sizeof path,"%s/p%d_phys.raw",dir,seed);
  {FILE*pf=fopen(path,"rb");if(pf){if(fread(phys,4,20,pf)!=20)fprintf(stderr,"phys short, defaults kept\n");fclose(pf);}
   fprintf(stderr,"phys seed %d g_rel %.2f wind %.1f beaufort %.0f wave_amp %.2f len %.1f omega %.2f precip_type %d fall %.1f ray %.2f scaleht %.1f\n",
    seed,P_GREL,P_WIND,P_BEAUFORT,P_WAMP,P_WLEN,P_WOMEGA,P_PTYPE,P_PFALL,P_RAY,P_SCALEHT);}
  snprintf(path,sizeof path,"%s/p%d_sh.raw",dir,seed);sh_=loadf(path,NGRID*NGRID);
  snprintf(path,sizeof path,"%s/p%d_salb.raw",dir,seed);salb=loadf(path,NGRID*NGRID*3);
  snprintf(path,sizeof path,"%s/p%d_shadow.raw",dir,seed);shadowm=loadf(path,NGRID*NGRID);
  snprintf(path,sizeof path,"%s/p%d_ao.raw",dir,seed);aom=loadf(path,NGRID*NGRID);
  snprintf(path,sizeof path,"%s/p%d_detD.raw",dir,seed);detD=loadf(path,1024*1024*3);
  snprintf(path,sizeof path,"%s/p%d_detN.raw",dir,seed);detN=loadf(path,1024*1024*3);
  snprintf(path,sizeof path,"%s/p%d_detR.raw",dir,seed);detR=loadf(path,1024*1024);
  snprintf(path,sizeof path,"%s/p%d_detDisp.raw",dir,seed);detDisp=loadf(path,1024*1024);
  snprintf(path,sizeof path,"%s/p%d_fauna.raw",dir,seed);
  {FILE*f=fopen(path,"rb");fseek(f,0,SEEK_END);long sz=ftell(f);fclose(f);nfauna=sz/24;fauna=loadf(path,(long)nfauna*6);}
  snprintf(path,sizeof path,"%s/p%d_sprite.raw",dir,seed);sprite=loadf(path,256*256*4);
  snprintf(path,sizeof path,"%s/p%d_sprite2.raw",dir,seed);sprite2=loadf(path,256*256*4);
  ninst=(int)meta[3];
  snprintf(path,sizeof path,"%s/p%d_inst.raw",dir,seed);inst=loadf(path,(long)ninst*5);
  snprintf(path,sizeof path,"%s/p%d_rocks.raw",dir,seed);
  {FILE*f=fopen(path,"rb");fseek(f,0,SEEK_END);long sz=ftell(f);fclose(f);nrocks=sz/20;rocks=loadf(path,(long)nrocks*5);}
  int orb=frames*2/5;
  for(int fr=0;fr<frames;fr++){
   if(fr<orb)orbital_frame(fr/24.0f,0.6f+fr*0.006f);
   else{float u=(fr-orb)/(float)(frames-orb);surface_frame(u*3.0f,20+u*55);}
   write_frame(stdout);}
  fprintf(stderr,"seed %d tri %lld culled %lld flora %lld flora_culled %lld\n",seed,stat_tri,stat_tri_culled,stat_flora,stat_flora_culled);
 } else if(!strcmp(argv[1],"splat")){
  const char*dir=argv[2];int frames=atoi(argv[3]);
  snprintf(path,sizeof path,"%s/splat_meta.raw",dir);float*meta=loadf(path,1);nsplat=(int)meta[0];
  snprintf(path,sizeof path,"%s/splat_pos.raw",dir);spos=loadf(path,(long)nsplat*3);
  snprintf(path,sizeof path,"%s/splat_col.raw",dir);scol=loadf(path,(long)nsplat*3);
  snprintf(path,sizeof path,"%s/splat_scale.raw",dir);sscale=loadf(path,(long)nsplat*3);
  snprintf(path,sizeof path,"%s/splat_quat.raw",dir);squat=loadf(path,(long)nsplat*4);
  snprintf(path,sizeof path,"%s/splat_opa.raw",dir);sopa=loadf(path,nsplat);
  snprintf(path,sizeof path,"%s/splat_level.raw",dir);slevel=loadu(path,nsplat);
  for(int fr=0;fr<frames;fr++){float u=fr/(float)(frames-1);
   float ease=u*u*(3-2*u);
   float dist=lerpf(19,1.15f,ease),az=lerpf(-0.6f,0.9f,ease),el=lerpf(0.30f,0.05f,ease);
   splat_frame(fr/24.0f,dist,az,el);write_frame(stdout);}
  fprintf(stderr,"splat drawn %lld culled %lld total %d\n",stat_splat,stat_splat_culled,nsplat);
 }
 return 0;}
