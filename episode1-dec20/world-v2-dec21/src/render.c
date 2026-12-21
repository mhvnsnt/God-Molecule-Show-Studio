// God Molecule world v2 renderer (own code, Dec 21 2026; v1 Dec 20 base)
// v2: soft clouds, multi-wave water + sky/sun reflection + broken foam,
// soft ring shadow/edges, flora soft-alpha sun/backlight, per-seed
// no-flatten saturation, warmer god rays, sharper/more solid splats.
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
static int cur_seed=0; static float sat_boost=1.38f;
static float hash2e(int x,int y){unsigned h=x*374761393u+y*668265263u;h=(h^(h>>13))*1274126177u;return (h^(h>>16))/4294967295.0f;}
static float vnoise(float x,float z){int ix=(int)floorf(x),iz=(int)floorf(z);float fx=x-ix,fz=z-iz;fx=fx*fx*(3-2*fx);fz=fz*fz*(3-2*fz);return lerpf(lerpf(hash2e(ix,iz),hash2e(ix+1,iz),fx),lerpf(hash2e(ix,iz+1),hash2e(ix+1,iz+1),fx),fz);}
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
// ---- post: bloom + god rays + ACES + saturation + vignette
static void post(float sunx,float suny,float godray){
 float *blur=malloc(W*H*3*4);
 // downsample blur x2 passes on bright pass
 for(int i=0;i<W*H;i++){float l=0.2126f*img[i*3]+0.7152f*img[i*3+1]+0.0722f*img[i*3+2];
  float b=smooth((l-0.66f)/0.85f);for(int k=0;k<3;k++)blur[i*3+k]=img[i*3+k]*b;}
 for(int pass=0;pass<3;pass++){float*src=malloc(W*H*3*4);memcpy(src,blur,W*H*3*4);int r=4<<pass;
  #pragma omp parallel for schedule(static)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){float s[3]={0,0,0};int n=0;
   for(int dy=-r;dy<=r;dy+=r/2+1)for(int dx=-r;dx<=r;dx+=r/2+1){int xx=clampf(x+dx,0,W-1),yy=clampf(y+dy,0,H-1);
    for(int k=0;k<3;k++)s[k]+=src[(yy*W+xx)*3+k];n++;}
   for(int k=0;k<3;k++)blur[(y*W+x)*3+k]=s[k]/n;}
  free(src);}
 // god rays: radial accumulation of bright pass toward sun
 float *rays=calloc(W*H*3,4);
 if(godray>0&&sunx>-0.2f&&sunx<1.2f&&suny>-0.2f&&suny<1.2f){
  #pragma omp parallel for schedule(static)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){
   float px=x/(float)W,py=y/(float)H;float s[3]={0,0,0};float decay=1;
   for(int i=0;i<40;i++){float u=i/40.0f;float qx=lerpf(px,sunx,u*0.85f),qy=lerpf(py,suny,u*0.85f);
    int ix=clampf(qx*W,0,W-1),iy=clampf(qy*H,0,H-1);
    for(int k=0;k<3;k++)s[k]+=blur[(iy*W+ix)*3+k]*decay;decay*=0.94f;}
   rays[(y*W+x)*3]=s[0]/40.0f;rays[(y*W+x)*3+1]=s[1]/40.0f*0.92f;rays[(y*W+x)*3+2]=s[2]/40.0f*0.78f;}}
 #pragma omp parallel for schedule(static)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){int i=y*W+x;float c[3];
  for(int k=0;k<3;k++)c[k]=img[i*3+k]+blur[i*3+k]*0.62f+rays[i*3+k]*godray*1.55f;
  // saturation boost (no-flatten: keep colour richer than before plate)
  float l=0.2126f*c[0]+0.7152f*c[1]+0.0722f*c[2];
  for(int k=0;k<3;k++)c[k]=l+(c[k]-l)*sat_boost;
  float vx=(x/(float)W-0.5f)*2,vy=(y/(float)H-0.5f)*2;
  float vig=1-0.28f*(vx*vx+vy*vy)*0.5f;
  for(int k=0;k<3;k++){float v=c[k]*0.82f*vig; // ACES approx
   v=clampf(v*(2.51f*v+0.03f)/(v*(2.43f*v+0.59f)+0.14f),0,1);
   img[i*3+k]=powf(v,0.88f)+(hash2e(x,y)-0.5f)*0.011f;}} // fine dither, anti banding
 free(blur);free(rays);}
static void write_frame(FILE*out){
 unsigned char *row=malloc(W*3);
 for(int y=0;y<H;y++){for(int x=0;x<W;x++)for(int k=0;k<3;k++)
   row[x*3+k]=(unsigned char)(clampf(img[(y*W+x)*3+k],0,1)*255);
  fwrite(row,1,W*3,out);}
 free(row);}
// ================= ORBITAL =================
static float *alb,*hgt,*wat,*cld,*pal; static int ring_flag;
static float hash2(int x,int y){unsigned h=x*374761393u+y*668265263u;h=(h^(h>>13))*1274126177u;return (h^(h>>16))/4294967295.0f;}
static void orbital_frame(float t,float rot){
 sat_boost=cur_seed==20265?1.72f:cur_seed==20266?1.80f:1.46f;
 V3 deep=v3(pal[0],pal[1],pal[2]),atmo=v3(pal[27],pal[28],pal[29]),skyT=v3(pal[30],pal[31],pal[32]),skyH=v3(pal[33],pal[34],pal[35]);
 V3 sun=norm(v3(-0.55f,0.35f,0.76f));
 float cx=W*0.5f+sinf(t*0.7f)*18,cy=H*0.52f,r=H*0.40f*(1+0.03f*sinf(t*0.5f));
 float sunx=cx+sun.x*r*2.6f,suny=cy-sun.y*r*2.6f;
 #pragma omp parallel for schedule(dynamic,16)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  float u=x/(float)W,v=y/(float)H;
  // space sky: gradient + nebula fbm-ish (hash value noise layers) + stars
  V3 c=add(mul(skyT,1-v),mul(skyH,v));c=mul(c,0.34f);
  float neb=0;for(int o=0;o<4;o++){int s=4<<o;float gx=u*s,gy=v*s*0.56f;
   int ix=(int)gx,iy=(int)gy;float fx=gx-ix,fy=gy-iy;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);
   neb+=lerpf(lerpf(hash2(ix,iy),hash2(ix+1,iy),fx),lerpf(hash2(ix,iy+1),hash2(ix+1,iy+1),fx),fy)/(o+2);}
  c=add(c,mul(atmo,powf(clampf(neb-0.35f,0,1),2)*0.55f));
  float st=hash2(x,y);if(st>0.9985f)c=add(c,mul(v3(0.9f,0.95f,1), (st-0.9985f)*500*(1-v*0.5f)));
  // sun glow
  float dx=(x-sunx)/(W*0.42f),dy=(y-suny)/(H*0.42f);float g=expf(-(dx*dx+dy*dy)*5.5f);
  c=add(c,mul(v3(1,0.9f,0.72f),g*0.5f+expf(-(dx*dx+dy*dy)*260)*1.2f));
  float nx=(x-cx)/r,ny=(cy-y)/r,d2=nx*nx+ny*ny;
  // ring back
  if(ring_flag){float tilt=0.32f;float ex=nx,ey=ny/tilt;float rad=sqrtf(ex*ex+ey*ey);
   if(rad>1.22f&&rad<2.02f&&ny>0){float bands=0.5f+0.5f*sinf(rad*64+2.3f*sinf(rad*17)+vnoise(rad*40,3.7f)*2.0f);
    float gap=1-0.75f*expf(-powf((rad-1.62f)*14,2));
    float a=smooth((rad-1.22f)*3.2f)*smooth((2.02f-rad)*2.8f)*(0.13f+0.52f*bands)*gap;
    V3 rc=add(mul(v3(pal[6],pal[7],pal[8]),lerpf(1.05f,0.72f,(rad-1.22f)/0.8f)),mul(atmo,0.38f));
    c=add(mul(c,1-a),mul(rc,a*1.15f));}}
  if(d2<=1.0f){
   float nz=sqrtf(1-d2);V3 n=v3(nx,ny,nz);
   float lat=asinf(clampf(ny,-1,1)),lon=atan2f(nx,fmaxf(nz,1e-4f));
   float tu=(lon+rot)/(2*M_PI)+0.5f,tv=0.5f-lat/M_PI;
   V3 a=texrgb(alb,1024,512,tu,tv);float w=tex1(wat,1024,512,tu,tv);
   // bump normal from height gradient
   float e=0.0015f;float hx=tex1(hgt,1024,512,tu+e,tv)-tex1(hgt,1024,512,tu-e,tv);
   float hy=tex1(hgt,1024,512,tu,tv+e)-tex1(hgt,1024,512,tu,tv-e);
   V3 bn=norm(add(n,add(mul(v3(1,0,0),-hx*2.2f*(1-w)),mul(v3(0,1,0),hy*2.2f*(1-w)))));
   float dif=clampf(dot(bn,sun),0,1);float term=smooth((dif-0.02f)/0.25f);
   float shade=0.05f+1.05f*powf(dif,0.85f);
   // cloud shadow: sample cloud offset toward sun
   float csh=tex1(cld,1024,512,tu+0.012f,tv-0.006f);
   V3 col=mul(a,shade*(1-csh*0.45f*term));
   V3 hv=norm(add(sun,v3(0,0,1)));
   float spec=powf(clampf(dot(bn,hv),0,1),110)*w*term;
   col=add(col,mul(v3(0.9f,0.95f,1),spec*1.1f));
   float cu=tu+rot*0.018f+0.02f+t*0.002f;
   float ca=(tex1(cld,1024,512,cu,tv)+tex1(cld,1024,512,cu+0.0035f,tv)
            +tex1(cld,1024,512,cu,tv+0.0035f)+tex1(cld,1024,512,cu-0.0035f,tv))*0.25f;
   ca=powf(ca,1.25f)*(0.18f+0.82f*dif);
   float ca2=tex1(cld,1024,512,cu+0.006f,tv);
   V3 cloudc=mul(v3(1,0.99f,0.97f),shade*(0.78f+0.32f*ca));
   cloudc=mul(cloudc,1-clampf(ca-ca2,0,1)*0.45f);
   cloudc=add(cloudc,mul(v3(1,0.9f,0.72f),clampf(ca2-ca,0,1)*term*0.55f)); // silver lining
   float calpha=clampf(ca*0.74f,0,0.74f);
   col=add(mul(col,1-calpha),mul(cloudc,calpha));
   // Rayleigh-ish fresnel atmosphere
   float fres=powf(1-nz,2.6f);
   col=add(col,mul(atmo,fres*(0.3f+0.9f*term)*0.95f));
   // night side city-less: keep faint atmo only
   c=col;
  } else {
   float halo=powf(clampf(1.38f-sqrtf(d2),0,1),2.2f)*0.65f;
   float sunface=clampf(0.5f+ (nx*sun.x+ny*sun.y)*0.9f,0.05f,1);
   c=add(mul(c,1-halo),mul(atmo,halo*sunface*1.3f));
  }
  if(ring_flag){float tilt=0.32f;float ex=nx,ey=ny/tilt;float rad=sqrtf(ex*ex+ey*ey);
   if(rad>1.22f&&rad<2.02f&&ny<=0){float bands=0.5f+0.5f*sinf(rad*64+2.3f*sinf(rad*17)+vnoise(rad*40,3.7f)*2.0f);
    float gap=1-0.75f*expf(-powf((rad-1.62f)*14,2));
    float a=smooth((rad-1.22f)*3.2f)*smooth((2.02f-rad)*2.8f)*(0.13f+0.52f*bands)*gap;
    // soft planet shadow: smooth in both axes, no rectangular edge
    float sh=1-0.68f*smooth((nx+0.15f)/1.1f)*smooth((2.1f-d2)/1.2f);
    V3 rc=add(mul(v3(pal[6],pal[7],pal[8]),lerpf(1.05f,0.72f,(rad-1.22f)/0.8f)),mul(atmo,0.38f));
    c=add(mul(c,1-a),mul(rc,a*1.2f*sh));}}
  int i=(y*W+x)*3;img[i]=c.x;img[i+1]=c.y;img[i+2]=c.z;zb[y*W+x]=1e9f;
 }
 post(sunx/W,suny/H,0.35f);
}
// ================= SURFACE =================
static float *sh_,*salb,*shadowm,*aom,*detD,*detN,*detR,*sprite,*sprite2,*inst,*rocks;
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
 V3 d1=texrgb_n(detD,512,512,wp.x*0.055f+warp,wp.z*0.055f);
 float ca=0.8f,sa=0.6f;
 V3 d2=texrgb_n(detD,512,512,(wp.x*ca-wp.z*sa)*0.013f+0.41f,(wp.x*sa+wp.z*ca)*0.013f+warp*0.3f);
 V3 detail=mul(add(mul(d1,0.62f),mul(d2,0.38f)),1.55f);
 V3 albedo=v3(base.x*detail.x,base.y*detail.y,base.z*detail.z);
 float slope=1-clampf(n.y,0,1);
 V3 rockc2=v3(pal[18],pal[19],pal[20]);
 albedo=add(mul(albedo,1-smooth((slope-0.18f)*2.4f)*0.55f),
            mul(v3(rockc2.x*detail.x,rockc2.y*detail.y,rockc2.z*detail.z),smooth((slope-0.18f)*2.4f)*0.55f));
 // normal detail (tangent approx: perturb xz)
 V3 nd=texrgb_n(detN,512,512,wp.x*0.055f+warp,wp.z*0.055f);
 n=norm(add(n,v3((nd.x-0.5f)*0.85f,0,(nd.y-0.5f)*0.85f)));
 float rough=tex1_n(detR,512,512,wp.x*0.055f,wp.z*0.055f);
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
 col=mul(col,1-wet*0.3f);col=add(col,mul(v3(0.9f,0.95f,1),wet*powf(clampf(dot(n,hv),0,1),60)*0.4f));
 float dist=len(sub(wp,cam_pos));
 float fog=1-expf(-dist*0.0034f);
 V3 fogc=add(mul(skyH,0.85f),mul(atmo,0.25f));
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
   float t=cur_t;
   // 5 directional waves (analytic slope) + 2-scale value-noise detail:
   // no regular stripes; crest height kept for foam
   float gx=0,gz=0,crest=0;
   const float wd[5][4]={{0.31f,0.18f,0.055f,1.5f},{-0.22f,0.41f,0.042f,1.9f},
     {0.83f,-0.57f,0.026f,2.6f},{-1.35f,-0.92f,0.016f,3.4f},{2.4f,1.7f,0.009f,4.6f}};
   for(int wi=0;wi<5;wi++){float ph=wp.x*wd[wi][0]+wp.z*wd[wi][1]+t*wd[wi][3];
    float cph=cosf(ph)*wd[wi][2]*0.55f;gx+=cph*wd[wi][0];gz+=cph*wd[wi][1];crest+=sinf(ph)*wd[wi][2];}
   float e2=0.35f;
   float nh=vnoise(wp.x*0.9f+t*0.35f,wp.z*0.9f-t*0.22f);
   gx+=(vnoise(wp.x*0.9f+e2+t*0.35f,wp.z*0.9f-t*0.22f)-nh)*0.30f;
   gz+=(vnoise(wp.x*0.9f+t*0.35f,wp.z*0.9f+e2-t*0.22f)-nh)*0.30f;
   float nh2=vnoise(wp.x*3.1f-t*0.8f,wp.z*3.1f+t*0.5f);
   gx+=(vnoise(wp.x*3.1f+e2-t*0.8f,wp.z*3.1f+t*0.5f)-nh2)*0.07f;
   gz+=(vnoise(wp.x*3.1f-t*0.8f,wp.z*3.1f+e2+t*0.5f)-nh2)*0.07f;
   V3 n=norm(v3(-gx,1,-gz));
   V3 view=norm(sub(cam_pos,wp));
   float fres=0.025f+0.975f*powf(1-clampf(dot(n,view),0,1),5); // Schlick
   V3 deep=v3(pal[0],pal[1],pal[2]),shal=v3(pal[3],pal[4],pal[5]);
   V3 skyH=v3(pal[33],pal[34],pal[35]),skyT=v3(pal[30],pal[31],pal[32]),atmo=v3(pal[27],pal[28],pal[29]);
   float th=height_at(wp.x,wp.z);float depthw=clampf((sea_h*26-th)/4.0f,0,1);
   V3 body=add(mul(shal,1-depthw),mul(deep,depthw));
   // true sky reflection: reflect view ray, sample sky gradient + sun disc
   V3 refl=sub(mul(n,2*dot(n,view)),view);
   float rh=clampf(refl.y*1.7f+0.10f,0,1);
   V3 skyrefl=add(mul(add(mul(skyH,1-rh),mul(skyT,rh)),0.92f),mul(atmo,0.16f*(1-rh)));
   float rs=clampf(dot(refl,sun_dir),0,1);
   skyrefl=add(skyrefl,mul(v3(1,0.9f,0.72f),powf(rs,700)*3.2f+powf(rs,42)*0.38f+powf(rs,6)*0.10f));
   if(ring_flag){float band=expf(-powf((refl.y-0.34f-refl.x*0.12f)*9,2));
    skyrefl=add(skyrefl,mul(v3(pal[6],pal[7],pal[8]),band*0.30f));} // ring reflected
   V3 hv=norm(add(sun_dir,view));
   float glint=powf(clampf(dot(n,hv),0,1),320)*2.6f+powf(clampf(dot(n,hv),0,1),48)*0.30f;
   // shallow caustic sparkle from ridged noise
   float caus=powf(1-fabsf(2*vnoise(wp.x*1.9f+t*0.6f,wp.z*1.9f-t*0.4f)-1),6)*(1-depthw)*0.35f;
   col=add(mul(body,0.72f+caus),mul(skyrefl,clampf(fres*1.15f,0,0.92f)));
   col=add(col,mul(v3(1,0.93f,0.78f),glint));
   // broken foam: shore band x animated noise threshold + crest foam
   float shore=smooth((0.16f-depthw)/0.16f);
   float fnoise=vnoise(wp.x*1.6f+t*0.55f,wp.z*1.6f-t*0.35f)*0.6f
               +vnoise(wp.x*4.5f-t*0.9f,wp.z*4.5f+t*0.6f)*0.4f;
   float foam=shore*smooth((fnoise-0.42f)*3.2f)*0.85f
             +smooth((crest-0.085f)*22)*smooth((fnoise-0.55f)*3.0f)*0.4f;
   col=add(col,mul(v3(0.96f,0.98f,1),clampf(foam,0,1)*0.55f));
   float dist=len(sub(wp,cam_pos));float fog=1-expf(-dist*0.0034f);
   col=add(mul(col,1-fog),mul(skyH,fog*0.9f));
   float alpha=lerpf(0.66f,0.93f,depthw); // shallow shows bed, deep opaque
   img[idx*3]=img[idx*3]*(1-alpha)+col.x*alpha;
   img[idx*3+1]=img[idx*3+1]*(1-alpha)+col.y*alpha;
   img[idx*3+2]=img[idx*3+2]*(1-alpha)+col.z*alpha;
   continue;
  } else { // flat shaded (rocks/crystals) with fog
   float dist=len(sub(wp,cam_pos));float fog=1-expf(-dist*0.0034f);
   V3 skyH=v3(pal[33],pal[34],pal[35]);
   col=add(mul(flatcol,1-fog),mul(skyH,fog*0.9f));zb[idx]=depth;}
  img[idx*3]=col.x;img[idx*3+1]=col.y;img[idx*3+2]=col.z;
 }}
static void surface_frame(float t,float camz){
 cur_t=t;
 sat_boost=cur_seed==20262?1.70f:cur_seed==20266?1.68f:cur_seed==20263?1.54f:1.48f;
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
  float h=clampf(dir.y*1.6f+0.12f,0,1);
  V3 c=mul(add(mul(skyH,1-h),mul(skyT,h)),0.78f);
  float sd=clampf(dot(dir,sun_dir),0,1);
  c=add(c,mul(v3(1,0.9f,0.72f),powf(sd,350)*3.0f+powf(sd,24)*0.35f+powf(sd,4)*0.12f));
  // two cloud layers projected on dome planes
  if(dir.y>0.015f){
   for(int L=0;L<2;L++){
    float dist=(L?150:85)/dir.y;V3 p=add(cam_pos,mul(dir,dist));
    float cu=p.x*0.0013f+t*0.0011f*(L+1),cv=p.z*0.0026f;
    float cl=(tex1(cld,1024,512,cu,cv*0.5f)+tex1(cld,1024,512,cu+0.006f,cv*0.5f+0.003f))*0.5f;
    float a=smooth((cl-0.46f)*1.5f)*(L?0.20f:0.32f)*smooth(dir.y*4.5f);
    float shade=0.70f+0.42f*powf(sd,3);
    V3 cc=mul(add(mul(v3(1,0.99f,0.97f),0.85f),mul(skyH,0.25f)),shade);
    cc=add(cc,mul(v3(1,0.88f,0.68f),powf(sd,10)*0.45f)); // silver lining
    c=add(mul(c,1-a),mul(cc,a));}}
  // ring arc in sky
  if(ring_flag){float band=expf(-powf((dir.y-0.34f-dir.x*0.12f)*6.5f,2));
   float stripes=0.86f+0.14f*sinf(dir.y*85+vnoise(dir.x*6,dir.y*6)*3.0f);
   c=add(c,mul(add(mul(v3(pal[6],pal[7],pal[8]),0.8f),mul(atmo,0.3f)),band*stripes*0.20f*smooth(dir.y*5)));}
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
 for(int j=0;j<24;j++)for(int i=0;i<16;i++){
  float x0=camx-120+i*15,z0=camz-15+j*10;
  V3 p00=v3(x0,wy,z0),p10=v3(x0+15,wy,z0),p01=v3(x0,wy,z0+10),p11=v3(x0+15,wy,z0+10);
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
 for(int oi=0;oi<ninst;oi++){int i=order[oi];if(fmodf(i*0.61803f,1.0f)>0.58f){stat_flora_culled++;continue;}
  float x=inst[i*5],y=inst[i*5+1],z=inst[i*5+2],s=inst[i*5+3],kind=inst[i*5+4];
  float zz=z;while(zz<camz-10)zz+=TILE;while(zz>camz+TILE-10)zz-=TILE;
  float xx=x;while(xx<camx-130)xx+=TILE;while(xx>camx+130)xx-=TILE;
  V3 base=v3(xx,y,zz);V3 rel=sub(base,cam_pos);float dist=len(rel);
  if(dist>145||dot(rel,cam_fwd)<2){stat_flora_culled++;continue;}
  Vert vb;if(!project(base,&vb)){stat_flora_culled++;continue;}
  float size=focal*s/dist;if(size<2){stat_flora_culled++;continue;}
  size=fminf(size,420);
  float sway=sinf(t*1.6f+i*1.7f)*size*0.03f*(s/3);
  float *spr=kind>0.45f?sprite:sprite2;
  int x0=vb.sx-size/2,x1=vb.sx+size/2,y1=vb.sy,y0=vb.sy-size;
  float fog=1-expf(-dist*0.0034f);V3 skyH2=v3(pal[33],pal[34],pal[35]);
  stat_flora++;
  for(int yy=fmaxf(y0,0);yy<fminf(y1,H-1);yy++)for(int xx2=fmaxf(x0,0);xx2<fminf(x1,W-1);xx2++){
   float u=(xx2-x0)/(float)(x1-x0);float v=(yy-y0)/(float)(y1-y0);
   u-=sway/size*(1-v);
   if(u<0||u>=1)continue;
   int tx=u*255,ty=v*255;float *px=&spr[(ty*256+tx)*4];
   float fa=smooth((px[3]-0.16f)/0.55f); // soft alpha edge, no hard cutout
   if(fa<0.02f)continue;
   int idx=yy*W+xx2;if(vb.depth>=zb[idx])continue;
   float shade=(0.34f+0.66f*(1-v))*(0.78f+0.40f*u); // sun-side gradient
   float jit=0.86f+0.28f*hash2e(i,77);
   V3 col=mul(v3(px[0]*jit,px[1]*(2-jit)*0.96f,px[2]),shade);
   col=add(col,mul(v3(1,0.82f,0.55f),(1-v)*0.10f)); // warm translucency
   col=add(mul(col,1-fog),mul(skyH2,fog*0.9f));
   float alpha=fa*(1-smooth((dist-105)/40)*0.55f); // far fade into haze
   img[idx*3]=img[idx*3]*(1-alpha)+col.x*alpha;
   img[idx*3+1]=img[idx*3+1]*(1-alpha)+col.y*alpha;
   img[idx*3+2]=img[idx*3+2]*(1-alpha)+col.z*alpha;
   if(fa>0.6f)zb[idx]=vb.depth;}}
 free(order);free(dists);
 // birds
 for(int i=0;i<9;i++){
  float side=(i%2?1:-1)*((i+1)/2);
  float bx=camx+sinf(t*0.23f)*34+side*4.5f,bz=camz+62+fabsf(side)*5+i*1.5f,by=cam_pos.y+10+sinf(t*0.9f+i)*1.4f+fabsf(side)*0.7f;
  Vert vb;if(!project(v3(bx,by,bz),&vb))continue;
  float flap=sinf(t*7.5f+i*1.1f);int sz=fmaxf(3,focal*1.15f/vb.depth);
  for(int k=-sz;k<=sz;k++)for(int th2=0;th2<2;th2++){
   int x=vb.sx+k,y=vb.sy-(int)(fabsf(k)*flap*0.55f)+th2;
   if(x<0||x>=W||y<0||y>=H)continue;int idx=y*W+x;
   float dk=k==0?0.16f:0.30f; // dark body, lighter wings
   img[idx*3]*=dk;img[idx*3+1]*=dk;img[idx*3+2]*=dk+0.06f;}}
 post(sun_sx,sun_sy,0.55f);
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
  float c00=cov[0][0]*j*j+0.85f,c01=cov[0][1]*j*j,c11=cov[1][1]*j*j+0.85f;
  float det=c00*c11-c01*c01;if(det<1e-6f)continue;
  float rad=3*sqrtf(fmaxf(c00,c11));rad=clampf(rad,2.0f,24);
  float lvlw=expf(-powf(slevel[i]-focus,2)*0.22f); // nested LOD emphasis, never removes level
  float alpha0=sopa[i]*lvlw*(slevel[i]==0?1.45f:1.18f); // outer level more solid
  if(alpha0<0.01f){stat_splat_culled++;continue;}
  stat_splat++;
  float ic00=c11/det,ic01=-c01/det,ic11=c00/det;
  int x0=clampf(sx-rad,0,W-1),x1=clampf(sx+rad,0,W-1),y0=clampf(sy-rad,0,H-1),y1=clampf(sy+rad,0,H-1);
  V3 col=v3(scol[i*3],scol[i*3+1],scol[i*3+2]);
  col=mul(col,1.20f); // held colours dark; lift without flattening hue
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
 sat_boost=1.46f;post(0.78f,0.22f,0.30f);
}
int main(int argc,char**argv){
 img=malloc(W*H*3*4);zb=malloc(W*H*4);
 char path[1024];
 if(!strcmp(argv[1],"planet")){
  const char*dir=argv[2];int seed=atoi(argv[3]);int frames=atoi(argv[4]);cur_seed=seed;
  snprintf(path,sizeof path,"%s/p%d_alb.raw",dir,seed);alb=loadf(path,1024*512*3);
  snprintf(path,sizeof path,"%s/p%d_height.raw",dir,seed);hgt=loadf(path,1024*512);
  snprintf(path,sizeof path,"%s/p%d_water.raw",dir,seed);wat=loadf(path,1024*512);
  snprintf(path,sizeof path,"%s/p%d_cloud.raw",dir,seed);cld=loadf(path,1024*512);
  snprintf(path,sizeof path,"%s/p%d_pal.raw",dir,seed);pal=loadf(path,39);
  snprintf(path,sizeof path,"%s/p%d_meta.raw",dir,seed);float*meta=loadf(path,4);sea_h=meta[1];ring_flag=(int)meta[2];
  snprintf(path,sizeof path,"%s/p%d_sh.raw",dir,seed);sh_=loadf(path,NGRID*NGRID);
  snprintf(path,sizeof path,"%s/p%d_salb.raw",dir,seed);salb=loadf(path,NGRID*NGRID*3);
  snprintf(path,sizeof path,"%s/p%d_shadow.raw",dir,seed);shadowm=loadf(path,NGRID*NGRID);
  snprintf(path,sizeof path,"%s/p%d_ao.raw",dir,seed);aom=loadf(path,NGRID*NGRID);
  snprintf(path,sizeof path,"%s/p%d_detD.raw",dir,seed);detD=loadf(path,512*512*3);
  snprintf(path,sizeof path,"%s/p%d_detN.raw",dir,seed);detN=loadf(path,512*512*3);
  snprintf(path,sizeof path,"%s/p%d_detR.raw",dir,seed);detR=loadf(path,512*512);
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
