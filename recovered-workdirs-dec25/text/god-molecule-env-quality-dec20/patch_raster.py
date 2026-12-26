import re
s = open('/home/hatch/workspace/god-molecule-env-quality-dec20/terrain_raster_v1_ref.c').read()
def rep(a, b, n=1):
    global s
    assert a in s, a[:80]
    s = s.replace(a, b, n)

rep("static int HN, NV, NT, NTEX, NFERN, NGRASS;",
    "static int HN, NV, NT, NTEX, NFERN, NGRASS, NTREE;")
rep("typedef struct { int nv, ni; float *pos, *uv; int *idx; } Mesh;\nstatic Mesh fern[8], grass[20];",
    "typedef struct { int nv, ni, tex; float *pos, *uv; int *idx; } Mesh;\nstatic Mesh fern[8], grass[20], tree[4];")
# sun in-scene upper-left, visible disc + rays; direction TO sun
rep("static float SUN[3] = {-0.55f, 0.72f, -0.42f};",
    "static float SUN[3] = {-0.42f, 0.34f, 0.84f};\nstatic float sun_sx=240, sun_sy=110, g_time=0;")
# fbm helper after vnoise
rep("static void sample_tex",
    """static float fbm(float x,float y){ float a=0.55f,s2=0; for(int o=0;o<4;o++){ s2+=a*vnoise(x,y); x=x*2.03f+17.3f; y=y*2.03f+9.1f; a*=0.5f;} return s2; }
static void sample_tex""")

# ---- terrain/plant/water shading upgrades inside tri_render ----
# ground: patch variation + rotated sample + cloud shadow + valley AO (after detail line)
rep("""            float detail=0.88f+0.24f*vnoise(wp[0]*2.6f,wp[2]*2.6f);
            for(int c=0;c<3;c++)col[c]*=detail;""",
"""            float detail=0.82f+0.36f*vnoise(wp[0]*2.6f,wp[2]*2.6f);
            float patch=fbm(wp[0]*0.021f+40,wp[2]*0.021f);
            float moss=sstep(0.45f,0.75f,patch)*(1-sf);
            col[0]*=detail*(1.0f-0.35f*moss); col[1]*=detail*(1.0f+0.10f*moss); col[2]*=detail*(1.0f-0.30f*moss);
            float dry=sstep(0.62f,0.85f,fbm(wp[0]*0.013f-60,wp[2]*0.013f+20))*(1-sf)*(1-hf);
            col[0]=col[0]*(1-dry*0.5f)+0.42f*dry*0.5f; col[1]=col[1]*(1-dry*0.5f)+0.34f*dry*0.5f; col[2]*=(1-dry*0.6f);
            // strata banding + detail-normal rock shading on mountains
            float strata=0.90f+0.20f*sinf(wp[1]*0.55f+fbm(wp[0]*0.05f,wp[2]*0.05f)*6.0f);
            for(int c=0;c<3;c++)col[c]*=(1-sf)+sf*strata;
            // broken snow line
            float sn2=sstep(58,92,wp[1]+(fbm(wp[0]*0.08f,wp[2]*0.08f)-0.5f)*36.0f)*sstep(0.30f,0.66f,wn[1]);
            col[0]=col[0]*(1-sn2)+0.96f*sn2; col[1]=col[1]*(1-sn2)+0.93f*sn2; col[2]=col[2]*(1-sn2)+1.0f*sn2;
            // valley AO + drifting cloud shadows (weather)
            float ao=0.62f+0.38f*sstep(-2,30,wp[1]);
            float csh=0.72f+0.28f*sstep(0.35f,0.75f,fbm(wp[0]*0.008f+g_time*0.010f,wp[2]*0.008f));
            for(int c=0;c<3;c++)col[c]*=ao*csh;""")
# plant tint via flat[]
rep("""            sample_tex(texid,u,1.0f-v,col);
            col[0]*=1.05f;col[1]*=1.22f;col[2]*=0.95f;""",
"""            sample_tex(texid,u,1.0f-v,col);
            if(flat){col[0]*=flat[0];col[1]*=flat[1];col[2]*=flat[2];}
            else {col[0]*=1.05f;col[1]*=1.22f;col[2]*=0.95f;}""")
# water: sky reflection + sun glitter
rep("""            float m=w1*0.7f+w2*0.3f;
            col[0]=0.13f+(0.42f-0.13f)*m; col[1]=0.08f+(0.22f-0.08f)*m; col[2]=0.36f+(0.72f-0.36f)*m;
            float spec=powf(clampf(w2,0,1),6)*0.55f;
            col[0]+=spec*0.9f;col[1]+=spec*0.75f;col[2]+=spec;""",
"""            float m=w1*0.7f+w2*0.3f;
            col[0]=0.10f+(0.38f-0.10f)*m; col[1]=0.07f+(0.20f-0.07f)*m; col[2]=0.34f+(0.68f-0.34f)*m;
            float spec=powf(clampf(w2,0,1),6)*0.55f;
            col[0]+=spec*0.9f;col[1]+=spec*0.75f;col[2]+=spec;
            // sun glitter path toward sun azimuth (left) + pink sky reflection
            float path=expf(-powf((wp[0]+0.42f*wp[2]+30)*0.012f,2.0f));
            float glit=path*powf(clampf(vnoise(wp[0]*2.2f+time_*1.4f,wp[2]*2.2f-time_),0,1),8)*1.6f;
            col[0]+=glit*1.0f; col[1]+=glit*0.62f; col[2]+=glit*0.45f;
            col[0]+=0.10f*m; col[2]+=0.06f*m;""")
# lighting: hemisphere + warm sun + backscatter rim; height fog; richer grade
rep("""        float dif=clampf(wn[0]*SUN[0]+wn[1]*SUN[1]+wn[2]*SUN[2],0,1);
        float light=0.26f+1.12f*dif;
        // violet-pink atmosphere fog, mountains far = atmospheric depth
        float fog=1.0f-expf(-d*0.00085f);
        float fogc[3]={0.80f,0.58f,0.82f};
        for(int c=0;c<3;c++){
            float v=col[c]*light;
            v=v*(1-fog)+fogc[c]*fog*0.92f;
            // filmic-ish + saturation restore colorful atmosphere
            v=v/(v+0.55f)*1.55f;
            img[pi*3+c]=(unsigned char)(clampf(v,0,1)*255);
        }""",
"""        // detail normal perturbation (mountain/rock relief, no flat shading)
        if(mode==0){
            float e=0.35f;
            float n0=fbm(wp[0]*0.35f,wp[2]*0.35f);
            float nx=fbm((wp[0]+e)*0.35f,wp[2]*0.35f)-n0;
            float nz=fbm(wp[0]*0.35f,(wp[2]+e)*0.35f)-n0;
            float amp=0.55f+1.5f*sstep(18,60,wp[1]);
            wn[0]-=nx*amp; wn[2]-=nz*amp;
            float l2=sqrtf(wn[0]*wn[0]+wn[1]*wn[1]+wn[2]*wn[2])+1e-9f;
            wn[0]/=l2; wn[1]/=l2; wn[2]/=l2;
        }
        float dif=clampf(wn[0]*SUN[0]+wn[1]*SUN[1]+wn[2]*SUN[2],0,1);
        float hemi=0.5f+0.5f*wn[1];
        float amb[3]={0.30f+0.22f*hemi,0.24f+0.20f*hemi,0.42f+0.26f*hemi};
        float sunc[3]={1.25f,0.72f,0.48f};
        // backscatter rim toward sun (atmosphere glow on ridges/foliage)
        float rim=powf(clampf(1.0f-fabsf(wn[2]),0,1),3)*0.35f;
        float fog=1.0f-expf(-d*0.00105f);
        float hfog=expf(-fmaxf(wp[1],0)*0.045f)*sstep(30,160,d)*0.35f;
        fog=clampf(fog+hfog,0,0.92f);
        float fogc[3]={0.86f,0.55f,0.78f};
        for(int c=0;c<3;c++){
            float v=col[c]*(amb[c]+sunc[c]*dif)+rim*sunc[c]*0.5f;
            v=v*(1-fog)+fogc[c]*fog*0.95f;
            v=v/(v+0.50f)*1.60f;
            img[pi*3+c]=(unsigned char)(clampf(v,0,1)*255);
        }""")
rep("lum+(r-lum)*1.30f", "lum+(r-lum)*1.38f")
rep("lum+(g-lum)*1.30f", "lum+(g-lum)*1.38f")
rep("lum+(b-lum)*1.30f", "lum+(b-lum)*1.38f")

# ---- instances: trees ----
rep("static Inst insts[4000]; static int ninst=0;",
    "static Inst insts[6000]; static int ninst=0;\nstatic Inst trees[400]; static int ntree=0;")
rep('    fprintf(stderr,"instances %d\\n",ninst);',
"""    for(int i=0;i<900 && ntree<380;i++){
        float x=(frand()*2-1)*260, yd=52+frand()*225;
        float z=height_at(x,yd);
        if(z<0.2f||z>36) continue;
        if(fbm(x*0.012f+90,yd*0.012f)<0.42f) continue; // clustered forest
        trees[ntree++]=(Inst){x,z-0.3f,yd,11.0f+frand()*10.0f,frand()*6.283f,0,2};
    }
    fprintf(stderr,"instances %d trees %d\\n",ninst,ntree);""")
rep("for(int i=0;i<1500 && ninst<3900;i++)", "for(int i=0;i<2100 && ninst<5900;i++)")
rep("for(int i=0;i<260 && ninst<3950;i++)", "for(int i=0;i<340 && ninst<5950;i++)")

# ---- load tree meshes ----
rep("    int hdr[6]; fread(hdr,4,6,f);\n    HN=hdr[0];NV=hdr[1];NT=hdr[2];NTEX=hdr[3];NFERN=hdr[4];NGRASS=hdr[5];",
    "    int hdr[7]; fread(hdr,4,7,f);\n    HN=hdr[0];NV=hdr[1];NT=hdr[2];NTEX=hdr[3];NFERN=hdr[4];NGRASS=hdr[5];NTREE=hdr[6];")
rep("    fclose(f);",
"""    for(int i=0;i<NTREE;i++){
        Mesh*m=&tree[i]; int h3[3]; fread(h3,4,3,f); m->nv=h3[0];m->ni=h3[1];m->tex=h3[2];
        m->pos=malloc(m->nv*12);fread(m->pos,4,m->nv*3,f);
        m->uv=malloc(m->nv*8);fread(m->uv,4,m->nv*2,f);
        m->idx=malloc(m->ni*4);fread(m->idx,4,m->ni,f);
    }
    fclose(f);""")
rep("static unsigned char *tex[8];", "static unsigned char *tex[10];")
rep("static unsigned char *mip[8][6];", "static unsigned char *mip[10][6];")

# ---- sky: sun disc, clouds, god-ray streaks, stars ----
old_sky = s[s.index("        // sky gradient + sun glow"):s.index("        // terrain")]
new_sky = """        // sky: rich dusk gradient, sun disc+halo, lit clouds, god rays, stars
        g_time=t;
        { float ssx,ssy; float sd=project(camx+SUN[0]*600,camy+SUN[1]*600,camz+SUN[2]*600,&ssx,&ssy);
          if(sd>0){sun_sx=ssx;sun_sy=ssy;} }
        for(int y=0;y<Hh;y++){
            float v=y/(float)Hh;
            float top[3]={0.13f,0.09f,0.42f}, mid[3]={0.55f,0.24f,0.62f}, hor[3]={1.0f,0.52f,0.48f}, bot[3]={0.34f,0.18f,0.44f};
            float c[3];
            float m=sstep(0.02f,0.34f,v);
            for(int k=0;k<3;k++)c[k]=top[k]*(1-m)+mid[k]*m;
            float m2=sstep(0.34f,0.54f,v);
            for(int k=0;k<3;k++)c[k]=c[k]*(1-m2)+hor[k]*m2;
            float m3=sstep(0.54f,0.85f,v);
            for(int k=0;k<3;k++)c[k]=c[k]*(1-m3)+bot[k]*m3;
            for(int x=0;x<W;x++){
                float dx=(x-sun_sx), dy=(y-sun_sy);
                float dist=sqrtf(dx*dx+dy*dy);
                float halo=expf(-dist*0.006f)*0.85f+expf(-dist*0.022f)*0.9f;
                float disc=sstep(34,26,dist)*1.6f;
                // god-ray angular streaks radiating from sun
                float ang=atan2f(dy,dx);
                float streak=powf(0.5f+0.5f*sinf(ang*14.0f+fbm(x*0.01f,y*0.01f)*4.0f),3.0f);
                float rays=streak*expf(-dist*0.0035f)*0.38f*sstep(20,90,dist);
                // clouds: fbm band, pink-lit toward sun, violet shadow tops
                float cu=fbm(x*0.0045f+t*0.006f, y*0.011f+30);
                float cloud=sstep(0.52f,0.78f,cu)*sstep(0.62f,0.30f,v)*sstep(0.0f,0.10f,v);
                float clit=expf(-dist*0.004f);
                float cc[3]={0.42f+0.55f*clit,0.26f+0.30f*clit,0.52f+0.18f*clit};
                int pi=y*W+x; zbuf[pi]=1e9f;
                float add=halo+disc+rays;
                img[pi*3]  =(unsigned char)(clampf((c[0]*(1-cloud)+cc[0]*cloud)+add*1.0f,0,1)*255);
                img[pi*3+1]=(unsigned char)(clampf((c[1]*(1-cloud)+cc[1]*cloud)+add*0.58f,0,1)*255);
                img[pi*3+2]=(unsigned char)(clampf((c[2]*(1-cloud)+cc[2]*cloud)+add*0.42f,0,1)*255);
                if(v<0.30f && hash21(x,y)>0.9985f){ img[pi*3]=230;img[pi*3+1]=230;img[pi*3+2]=255; }
            }
        }
"""
s = s.replace(old_sky, new_sky)

# ---- trees render + plant sway: insert before birds ----
rep("        // birds far background",
"""        // trees: real fir geometry (Poly Haven fir_sapling CC0, decimated), clustered
        for(int ii=0;ii<ntree;ii++){
            Inst*in=&trees[ii];
            float dx=in->x-camx,dz=in->z-camz;
            if(dx*dx+dz*dz>330*330) continue;
            float cr=cosf(in->rot),sr=sinf(in->rot);
            float sway=sinf(t*0.9f+in->x*0.15f+in->z*0.1f)*0.012f;
            for(int mi=0;mi<NTREE;mi++){
                Mesh*m=&tree[mi];
                float tint[3]={0.55f,0.85f,0.60f};
                if(mi==0){tint[0]=0.8f;tint[1]=0.65f;tint[2]=0.55f;}
                for(int i=0;i<m->ni;i+=3){
                    float P[3][3],Nrm[3][3]={{0,1,0},{0,1,0},{0,1,0}},UV[3][2];
                    for(int k=0;k<3;k++){
                        int vi=m->idx[i+k];
                        float px=m->pos[vi*3]*in->s,py=m->pos[vi*3+1]*in->s,pz=m->pos[vi*3+2]*in->s;
                        P[k][0]=in->x+px*cr-pz*sr+sway*py;
                        P[k][1]=in->y+py;
                        P[k][2]=in->z+px*sr+pz*cr;
                        UV[k][0]=m->uv[vi*2];UV[k][1]=m->uv[vi*2+1];
                    }
                    tri_render(P,Nrm,UV,1,m->tex,tint,t);
                }
            }
        }
        // birds far background""")
# birds: V flock, closer/bigger, body+tail
old_birds = s[s.index("        // birds far background"):s.index("        // rain streaks")]
new_birds = """        // birds: V flock crossing mid-background, flapping wings + body/tail
        for(int i=0;i<21;i++){
            int row=(i+1)/2, side=(i%2)?1:-1; if(i==0){row=0;side=0;}
            float ph=i*0.9f;
            float bx=-230+t*30-row*7.0f, by=86+row*1.6f+2.2f*sinf(t*0.7f+ph), bz=235+side*row*6.5f+8*sinf(t*0.21f+ph);
            float flap=sinf(t*8.5f+ph)*1.5f;
            float flat[3]={0.05f,0.04f,0.10f};
            float Nrm[3][3]={{0,1,0},{0,1,0},{0,1,0}};
            float UV[3][2]={{0,0},{0,0},{0,0}};
            float P[3][3]={{bx+2.2f,by,bz},{bx-0.6f,by+flap,bz-4.6f},{bx-1.2f,by+0.3f,bz}};
            float P2[3][3]={{bx+2.2f,by,bz},{bx-1.2f,by+0.3f,bz},{bx-0.6f,by+flap,bz+4.6f}};
            float P3[3][3]={{bx+2.6f,by,bz},{bx-2.4f,by+0.15f,bz-0.7f},{bx-2.4f,by+0.15f,bz+0.7f}};
            tri_render(P,Nrm,UV,2,0,flat,t);
            tri_render(P2,Nrm,UV,2,0,flat,t);
            tri_render(P3,Nrm,UV,2,0,flat,t);
        }
"""
s = s.replace(old_birds, new_birds)
# rain subtler + mist bands + god-ray post + vignette before fwrite
rep("        for(int i=0;i<340;i++){", "        for(int i=0;i<230;i++){")
old_rain_tail = """                img[pi*3]=img[pi*3]*0.55f+175*0.45f;
                img[pi*3+1]=img[pi*3+1]*0.55f+220*0.45f;
                img[pi*3+2]=img[pi*3+2]*0.55f+255*0.45f;"""
rep(old_rain_tail, """                img[pi*3]=img[pi*3]*0.72f+175*0.28f;
                img[pi*3+1]=img[pi*3+1]*0.72f+220*0.28f;
                img[pi*3+2]=img[pi*3+2]*0.72f+255*0.28f;""")
rep("        fwrite(img,1,W*Hh*3,stdout);",
"""        // post: radial god rays (bright sky sampled toward sun, occluded by terrain depth)
        {
            static unsigned char src[W*Hh*3]; memcpy(src,img,W*Hh*3);
            for(int y=0;y<Hh;y++)for(int x=0;x<W;x++){
                float acc=0,wsum=0;
                for(int k=1;k<=14;k++){
                    float f=k/14.0f*0.55f;
                    int sx=(int)(x+(sun_sx-x)*f), sy=(int)(y+(sun_sy-y)*f);
                    if(sx<0||sx>=W||sy<0||sy>=Hh) continue;
                    int si=sy*W+sx;
                    float bright=(src[si*3]+src[si*3+1]*0.7f)/255.0f;
                    float sky=zbuf[si]>400?1.0f:0.25f;
                    float w=1.0f-f; acc+=bright*sky*w; wsum+=w;
                }
                float ray=wsum>0?acc/wsum:0;
                ray=powf(clampf(ray-0.42f,0,1),1.6f)*0.55f;
                int pi=y*W+x;
                // drifting mist band over shore/water
                float mist=sstep(0.55f,0.72f,y/(float)Hh)*sstep(0.95f,0.78f,y/(float)Hh)
                          *(0.5f+0.5f*fbm(x*0.006f-t*0.02f,y*0.03f))*0.20f;
                float vig=1.0f-0.22f*(powf((x-W/2.0f)/(W/2.0f),2)+powf((y-Hh/2.0f)/(Hh/2.0f),2))*0.5f;
                img[pi*3]  =(unsigned char)(clampf((src[pi*3]/255.0f+ray*1.0f+mist*0.85f)*vig,0,1)*255);
                img[pi*3+1]=(unsigned char)(clampf((src[pi*3+1]/255.0f+ray*0.55f+mist*0.62f)*vig,0,1)*255);
                img[pi*3+2]=(unsigned char)(clampf((src[pi*3+2]/255.0f+ray*0.40f+mist*0.85f)*vig,0,1)*255);
            }
        }
        fwrite(img,1,W*Hh*3,stdout);""")
open('/home/hatch/workspace/god-molecule-env-quality-dec20/terrain_raster2.c', 'w').write(s)
print("written", len(s))
