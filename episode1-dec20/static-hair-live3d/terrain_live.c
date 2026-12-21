// God Molecule LIVE 3D terrain rasterizer Dec 20. Per-frame camera from stdin: t camx camy camz yaw pitch. No plate, no parallax warp.
// Real heightfield mesh, per-pixel dual-scale anti-tile PBR sampling
// (grass/forest planar + rock triplanar), instanced real fern/grass
// geometry, violet water, fog, birds, rain. Mountains far background.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define W 854
#define Hh 480
static unsigned char img[W*Hh*3];
static float zbuf[W*Hh];
static int HN, NV, NT, NTEX, NFERN, NGRASS;
static float *verts, *norms, *Hgrid;
static int *tris;
static unsigned char *tex[8];
static unsigned char *mip[8][6];
static float cur_lod=0;
#define TS 1024
typedef struct { int nv, ni; float *pos, *uv; int *idx; } Mesh;
static Mesh fern[8], grass[20];
static float camx, camy, camz, yaw, pitch;
static float SUN[3] = {-0.55f, 0.72f, -0.42f};

static float clampf(float v,float a,float b);
static float hash21(float x, float y){ float s = sinf(x*127.1f+y*311.7f)*43758.5453f; return s-floorf(s); }
static float vnoise(float x, float y){
    float ix=floorf(x), iy=floorf(y), fx=x-ix, fy=y-iy;
    float ux=fx*fx*(3-2*fx), uy=fy*fy*(3-2*fy);
    return (hash21(ix,iy)*(1-ux)+hash21(ix+1,iy)*ux)*(1-uy)
         + (hash21(ix,iy+1)*(1-ux)+hash21(ix+1,iy+1)*ux)*uy;
}
static void sample_tex(int t, float u, float v, float *rgb){
    int lod=(int)clampf(cur_lod,0,5);
    int S=TS>>lod;
    u -= floorf(u); v -= floorf(v);
    float x = u*(S-1), y = v*(S-1);
    int x0=(int)x, y0=(int)y, x1=(x0+1)%S, y1=(y0+1)%S;
    float fx=x-x0, fy=y-y0;
    const unsigned char *T = mip[t][lod];
    for(int c=0;c<3;c++){
        float a=T[(y0*S+x0)*3+c], b=T[(y0*S+x1)*3+c];
        float d=T[(y1*S+x0)*3+c], e=T[(y1*S+x1)*3+c];
        rgb[c]=((a*(1-fx)+b*fx)*(1-fy)+(d*(1-fx)+e*fx)*fy)/255.0f;
    }
}
static float height_at(float x, float yd){
    float fx=(x+340)/680*(HN-1), fy=(yd+50)/530*(HN-1);
    if(fx<0)fx=0; if(fy<0)fy=0; if(fx>HN-1.001f)fx=HN-1.001f; if(fy>HN-1.001f)fy=HN-1.001f;
    int ix=(int)fx, iy=(int)fy; float tx=fx-ix, ty=fy-iy;
    return Hgrid[iy*HN+ix]*(1-tx)*(1-ty)+Hgrid[iy*HN+ix+1]*tx*(1-ty)
         + Hgrid[(iy+1)*HN+ix]*(1-tx)*ty+Hgrid[(iy+1)*HN+ix+1]*tx*ty;
}
// project world -> screen; returns depth (forward dist), fills sx,sy
static float focal = 760.0f;
static int project(float x,float y,float z,float *sx,float *sy){
    float dx=x-camx, dy=y-camy, dz=z-camz;
    float cy=cosf(yaw), syaw=sinf(yaw);
    float rx=dx*cy-dz*syaw, rz=dx*syaw+dz*cy;
    float cp=cosf(pitch), sp=sinf(pitch);
    float ry=dy*cp-rz*sp, fz=dy*sp+rz*cp;
    if(fz<1.2f) return 0;
    *sx=W*0.5f+rx/fz*focal; *sy=Hh*0.5f-ry/fz*focal;
    return fz;
}
static float clampf(float v,float a,float b){return v<a?a:(v>b?b:v);}
static float sstep(float a,float b,float v){float t=clampf((v-a)/(b-a),0,1);return t*t*(3-2*t);}

// generic textured triangle with per-vertex world pos/normal/uv + shade mode
// mode 0 terrain shader, 1 plant uv tex idx in texid, 2 flat color
static void tri_render(float P[3][3], float Nrm[3][3], float UV[3][2], int mode, int texid, float flat[3], float time_){
    float sx[3], sy[3], dep[3];
    for(int i=0;i<3;i++){ dep[i]=project(P[i][0],P[i][1],P[i][2],&sx[i],&sy[i]); if(dep[i]==0) return; }
    float minx=fminf(sx[0],fminf(sx[1],sx[2])), maxx=fmaxf(sx[0],fmaxf(sx[1],sx[2]));
    float miny=fminf(sy[0],fminf(sy[1],sy[2])), maxy=fmaxf(sy[0],fmaxf(sy[1],sy[2]));
    if(maxx<0||minx>=W||maxy<0||miny>=Hh) return;
    int x0=(int)fmaxf(0,floorf(minx)), x1=(int)fminf(W-1,ceilf(maxx));
    int y0=(int)fmaxf(0,floorf(miny)), y1=(int)fminf(Hh-1,ceilf(maxy));
    float area=(sx[1]-sx[0])*(sy[2]-sy[0])-(sx[2]-sx[0])*(sy[1]-sy[0]);
    if(fabsf(area)<1e-6f) return;
    for(int y=y0;y<=y1;y++) for(int x=x0;x<=x1;x++){
        float w0=((sx[1]-x)*(sy[2]-y)-(sx[2]-x)*(sy[1]-y))/area;
        float w1=((sx[2]-x)*(sy[0]-y)-(sx[0]-x)*(sy[2]-y))/area;
        float w2=1-w0-w1;
        if(w0<-0.001f||w1<-0.001f||w2<-0.001f) continue;
        float iw=w0/dep[0]+w1/dep[1]+w2/dep[2];
        float d=1.0f/iw;
        int pi=y*W+x;
        if(d>=zbuf[pi]) continue;
        cur_lod = mode==1 ? clampf(log2f(d/14.0f),0,5) : clampf(log2f(d/16.0f),0,5);
        float a0=w0/dep[0]*d, a1=w1/dep[1]*d, a2=w2/dep[2]*d;
        float wp[3], wn[3];
        for(int c=0;c<3;c++){
            wp[c]=P[0][c]*a0+P[1][c]*a1+P[2][c]*a2;
            wn[c]=Nrm[0][c]*a0+Nrm[1][c]*a1+Nrm[2][c]*a2;
        }
        float nl=sqrtf(wn[0]*wn[0]+wn[1]*wn[1]+wn[2]*wn[2])+1e-9f;
        wn[0]/=nl; wn[1]/=nl; wn[2]/=nl;
        float col[3];
        if(mode==0){
            float mm=vnoise(wp[0]*0.016f,wp[2]*0.016f)*0.65f+vnoise(wp[0]*0.11f,wp[2]*0.11f)*0.35f;
            float g1[3],g2[3],f1[3],f2[3];
            sample_tex(0,wp[0]*0.11f,wp[2]*0.11f,g1);
            sample_tex(0,(wp[0]+37)*0.049f,(wp[2]+26)*0.049f,g2);
            sample_tex(1,wp[0]*0.09f,wp[2]*0.09f,f1);
            sample_tex(1,(wp[0]+37)*0.035f,(wp[2]+26)*0.035f,f2);
            float grass[3],forest[3],rock[3]={0,0,0};
            for(int c=0;c<3;c++){
                grass[c]=(g1[c]*(1-mm)+g2[c]*mm);
                forest[c]=(f1[c]*(1-mm)+f2[c]*mm);
            }
            grass[0]*=0.62f;grass[1]*=0.88f;grass[2]*=0.55f;
            forest[0]*=0.62f;forest[1]*=0.72f;forest[2]*=0.78f;
            float hf=sstep(2,26,wp[1]);
            for(int c=0;c<3;c++) col[c]=grass[c]*(1-hf)+forest[c]*hf;
            float sf=fmaxf(sstep(0.92f,0.62f,wn[1]),sstep(20,48,wp[1])*0.85f);
            if(sf>0.003f){
                // rock triplanar dual-scale
                float wgt[3]={powf(fabsf(wn[0]),4),powf(fabsf(wn[1]),4),powf(fabsf(wn[2]),4)};
                float ws=wgt[0]+wgt[1]+wgt[2]+1e-9f;
                float s1[3],s2[3];
                float scales[2]={0.055f,0.0064f};
                for(int k=0;k<2;k++){
                    float acc[3]={0,0,0}, tmp[3];
                    float ox=k?37:0, oz=k?26:0;
                    sample_tex(2,(wp[2]+oz)*scales[k],wp[1]*scales[k],tmp);
                    for(int c=0;c<3;c++)acc[c]+=tmp[c]*wgt[0]/ws;
                    sample_tex(2,(wp[0]+ox)*scales[k],(wp[2]+oz)*scales[k],tmp);
                    for(int c=0;c<3;c++)acc[c]+=tmp[c]*wgt[1]/ws;
                    sample_tex(2,(wp[0]+ox)*scales[k],wp[1]*scales[k],tmp);
                    for(int c=0;c<3;c++)acc[c]+=tmp[c]*wgt[2]/ws;
                    if(k==0)memcpy(s1,acc,12);else memcpy(s2,acc,12);
                }
                rock[0]=(s1[0]*(1-mm)+s2[0]*mm)*0.80f;
                rock[1]=(s1[1]*(1-mm)+s2[1]*mm)*0.76f;
                rock[2]=(s1[2]*(1-mm)+s2[2]*mm)*0.95f;
                for(int c=0;c<3;c++) col[c]=col[c]*(1-sf)+rock[c]*sf;
            }
            float snow=sstep(64,94,wp[1])*sstep(0.35f,0.72f,wn[1]);
            col[0]=col[0]*(1-snow)+0.93f*snow;
            col[1]=col[1]*(1-snow)+0.95f*snow;
            col[2]=col[2]*(1-snow)+1.0f*snow;
            float detail=0.88f+0.24f*vnoise(wp[0]*2.6f,wp[2]*2.6f);
            for(int c=0;c<3;c++)col[c]*=detail;
        } else if(mode==1){
            float u=UV[0][0]*a0+UV[1][0]*a1+UV[2][0]*a2;
            float v=UV[0][1]*a0+UV[1][1]*a1+UV[2][1]*a2;
            sample_tex(texid,u,1.0f-v,col);
            if(col[0]<0.09f&&col[1]<0.11f&&col[2]<0.09f) continue; // alpha-key plant cutout
            col[0]*=1.05f;col[1]*=1.22f;col[2]*=0.95f;
        } else if(mode==3){ // water
            float w1=vnoise(wp[0]*0.55f+time_*0.55f,wp[2]*0.55f+time_*0.34f);
            float w2=vnoise(wp[0]*1.7f-time_*0.8f,wp[2]*1.7f-time_*0.2f);
            float m=w1*0.7f+w2*0.3f;
            col[0]=0.13f+(0.42f-0.13f)*m; col[1]=0.08f+(0.22f-0.08f)*m; col[2]=0.36f+(0.72f-0.36f)*m;
            float spec=powf(clampf(w2,0,1),6)*0.55f;
            col[0]+=spec*0.9f;col[1]+=spec*0.75f;col[2]+=spec;
        } else {
            col[0]=flat[0];col[1]=flat[1];col[2]=flat[2];
        }
        float dif=clampf(wn[0]*SUN[0]+wn[1]*SUN[1]+wn[2]*SUN[2],0,1);
        float light=0.26f+1.12f*dif;
        // violet-pink atmosphere fog, mountains far = atmospheric depth
        float fog=1.0f-expf(-d*0.00052f);
        float fogc[3]={0.68f,0.66f,0.84f};
        for(int c=0;c<3;c++){
            float v=col[c]*light;
            v=v*(1-fog)+fogc[c]*fog*0.92f;
            // filmic-ish + saturation restore colorful atmosphere
            v=v/(v+0.55f)*1.55f;
            img[pi*3+c]=(unsigned char)(clampf(v,0,1)*255);
        }
        // saturation boost
        float r=img[pi*3]/255.0f,g=img[pi*3+1]/255.0f,b=img[pi*3+2]/255.0f;
        float lum=0.299f*r+0.587f*g+0.114f*b;
        img[pi*3]=(unsigned char)(clampf(lum+(r-lum)*1.30f,0,1)*255);
        img[pi*3+1]=(unsigned char)(clampf(lum+(g-lum)*1.30f,0,1)*255);
        img[pi*3+2]=(unsigned char)(clampf(lum+(b-lum)*1.30f,0,1)*255);
        zbuf[pi]=d;
    }
}

static unsigned rng_state=7771;
static float frand(){ rng_state=rng_state*1664525u+1013904223u; return (rng_state>>8)/16777216.0f; }

typedef struct { float x,y,z,s,rot; int mesh, kind; } Inst;
static Inst insts[4000]; static int ninst=0;
static void build_instances(){
    rng_state=7771;
    // grass kind1 tex4, fern kind0 tex3
    for(int i=0;i<1500 && ninst<3900;i++){
        float x=(frand()*2-1)*215, yd=35+frand()*205;
        float z=height_at(x,yd);
        if(z<-0.2f||z>34) continue;
        insts[ninst++]=(Inst){x,z-0.05f,yd,8.0f+frand()*7.0f,frand()*6.283f,(int)(frand()*NGRASS)%NGRASS,1};
    }
    for(int i=0;i<260 && ninst<3950;i++){
        float x=(frand()*2-1)*220, yd=40+frand()*200;
        float z=height_at(x,yd);
        if(z<-0.2f||z>34) continue;
        insts[ninst++]=(Inst){x,z-0.05f,yd,6.0f+frand()*5.0f,frand()*6.283f,(int)(frand()*NFERN)%NFERN,0};
    }
    for(int i=0;i<1100 && ninst<3900;i++){
        float x=(frand()*2-1)*130, yd=-28+frand()*95;
        float z=height_at(x,yd);
        if(z<-0.2f||z>20) continue;
        insts[ninst++]=(Inst){x,z-0.05f,yd,2.6f+frand()*3.2f,frand()*6.283f,(int)(frand()*NGRASS)%NGRASS,1};
    }
    for(int i=0;i<220 && ninst<3950;i++){
        float x=(frand()*2-1)*130, yd=-20+frand()*85;
        float z=height_at(x,yd);
        if(z<-0.2f||z>20) continue;
        insts[ninst++]=(Inst){x,z-0.05f,yd,2.2f+frand()*2.6f,frand()*6.283f,(int)(frand()*NFERN)%NFERN,0};
    }
    fprintf(stderr,"instances %d\n",ninst);
}

int main(int argc,char**argv){
    FILE*f=fopen(argv[1],"rb");
    int hdr[6]; fread(hdr,4,6,f);
    HN=hdr[0];NV=hdr[1];NT=hdr[2];NTEX=hdr[3];NFERN=hdr[4];NGRASS=hdr[5];
    verts=malloc(NV*12);fread(verts,4,NV*3,f);
    norms=malloc(NV*12);fread(norms,4,NV*3,f);
    tris=malloc(NT*12);fread(tris,4,NT*3,f);
    Hgrid=malloc(HN*HN*4);fread(Hgrid,4,HN*HN,f);
    for(int i=0;i<NTEX;i++){tex[i]=malloc(TS*TS*3);fread(tex[i],1,TS*TS*3,f);}
    for(int k=0;k<2;k++){
        int nm=k?NGRASS:NFERN;
        for(int i=0;i<nm;i++){
            Mesh*m=k?&grass[i]:&fern[i];
            int h2[2];fread(h2,4,2,f);m->nv=h2[0];m->ni=h2[1];
            m->pos=malloc(m->nv*12);fread(m->pos,4,m->nv*3,f);
            m->uv=malloc(m->nv*8);fread(m->uv,4,m->nv*2,f);
            m->idx=malloc(m->ni*4);fread(m->idx,4,m->ni,f);
        }
    }
    fclose(f);
    for(int i=0;i<NTEX;i++){
        mip[i][0]=tex[i];
        for(int l=1;l<6;l++){
            int S=TS>>l, PS=S*2;
            mip[i][l]=malloc(S*S*3);
            for(int y=0;y<S;y++)for(int x=0;x<S;x++)for(int ch=0;ch<3;ch++){
                int s2=mip[i][l-1][((y*2)*PS+x*2)*3+ch]+mip[i][l-1][((y*2)*PS+x*2+1)*3+ch]
                      +mip[i][l-1][((y*2+1)*PS+x*2)*3+ch]+mip[i][l-1][((y*2+1)*PS+x*2+1)*3+ch];
                mip[i][l][(y*S+x)*3+ch]=s2/4;
            }
        }
    }
    build_instances();
    int fr=0; float t;
    while(scanf("%f %f %f %f %f %f",&t,&camx,&camy,&camz,&yaw,&pitch)==6){ fr++;
        // sky gradient + sun glow
        for(int y=0;y<Hh;y++){
            float v=y/(float)Hh;
            float top[3]={0.16f,0.28f,0.62f}, hor[3]={0.82f,0.62f,0.78f}, bot[3]={0.24f,0.30f,0.48f};
            float c[3];
            float m=sstep(0.05f,0.52f,v);
            for(int k=0;k<3;k++)c[k]=top[k]*(1-m)+hor[k]*m;
            float m2=sstep(0.52f,0.85f,v);
            for(int k=0;k<3;k++)c[k]=c[k]*(1-m2)+bot[k]*m2;
            for(int x=0;x<W;x++){
                float dx=(x-W*0.30f)/W, dy=(y-Hh*0.30f)/Hh;
                float glow=expf(-(dx*dx+dy*dy)*7.0f)*0.55f;
                int pi=y*W+x; zbuf[pi]=1e9f;
                img[pi*3]=(unsigned char)(clampf(c[0]+glow,0,1)*255);
                img[pi*3+1]=(unsigned char)(clampf(c[1]+glow*0.62f,0,1)*255);
                img[pi*3+2]=(unsigned char)(clampf(c[2]+glow*0.78f,0,1)*255);
            }
        }
        // terrain
        for(int i=0;i<NT;i++){
            float P[3][3],Nrm[3][3],UV[3][2]={{0,0},{0,0},{0,0}};
            for(int k=0;k<3;k++){
                int vi=tris[i*3+k];
                memcpy(P[k],&verts[vi*3],12); memcpy(Nrm[k],&norms[vi*3],12);
            }
            tri_render(P,Nrm,UV,0,0,NULL,t);
        }
        // water grid
        for(int gz=0;gz<24;gz++)for(int gx=0;gx<24;gx++){
            float x0=-300+gx*25,x1=x0+25,z0=112+gz*8,z1=z0+8;
            float P[3][3]={{x0,0.35f,z0},{x1,0.35f,z0},{x1,0.35f,z1}};
            float P2[3][3]={{x0,0.35f,z0},{x1,0.35f,z1},{x0,0.35f,z1}};
            float Nrm[3][3]={{0,1,0},{0,1,0},{0,1,0}};
            float UV[3][2]={{0,0},{0,0},{0,0}};
            tri_render(P,Nrm,UV,3,0,NULL,t);
            tri_render(P2,Nrm,UV,3,0,NULL,t);
        }
        // plants instanced real geometry
        for(int ii=0;ii<ninst;ii++){
            Inst*in=&insts[ii];
            Mesh*m=in->kind?&grass[in->mesh]:&fern[in->mesh];
            float dx=in->x-camx,dz=in->z-camz;
            if(dz<-4||dx*dx+dz*dz>170*170) continue;
            float cr=cosf(in->rot),sr=sinf(in->rot);
            for(int i=0;i<m->ni;i+=3){
                float P[3][3],Nrm[3][3]={{0,1,0},{0,1,0},{0,1,0}},UV[3][2];
                for(int k=0;k<3;k++){
                    int vi=m->idx[i+k];
                    float px=m->pos[vi*3]*in->s,py=m->pos[vi*3+1]*in->s,pz=m->pos[vi*3+2]*in->s;
                    P[k][0]=in->x+px*cr-pz*sr;
                    P[k][1]=in->y+py;
                    P[k][2]=in->z+px*sr+pz*cr;
                    UV[k][0]=m->uv[vi*2];UV[k][1]=m->uv[vi*2+1];
                }
                tri_render(P,Nrm,UV,1,in->kind?4:3,NULL,t);
            }
        }
        // birds far background
        for(int i=0;i<16;i++){
            float ph=i*0.7f;
            float bx=-195+t*27+14*sinf(ph), by=98+9*sinf(ph+t*0.23f), bz=305+26*sinf(ph*2+t*0.11f);
            float flap=sinf(t*7+ph)*1.1f;
            float P[3][3]={{bx,by,bz-1.7f},{bx-3.0f,by+flap,bz+0.8f},{bx,by+0.25f,bz+0.45f}};
            float P2[3][3]={{bx,by,bz-1.7f},{bx,by+0.25f,bz+0.45f},{bx+3.0f,by+flap,bz+0.8f}};
            float Nrm[3][3]={{0,1,0},{0,1,0},{0,1,0}};
            float UV[3][2]={{0,0},{0,0},{0,0}};
            float flat[3]={0.06f,0.05f,0.11f};
            tri_render(P,Nrm,UV,2,0,flat,t);
            tri_render(P2,Nrm,UV,2,0,flat,t);
        }
        fwrite(img,1,W*Hh*3,stdout);
        if(fr%96==0)fprintf(stderr,"live terrain frame %d\n",fr); fflush(stdout);
    }
    return 0;
}
