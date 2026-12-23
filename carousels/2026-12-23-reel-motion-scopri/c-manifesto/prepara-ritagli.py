#!/usr/bin/env python3
"""Finishes the owner's cut-outs: contrast, printed halftone, white scissor border, soft shadow.
   python3 prepara-ritagli.py            -> assets/cut/<name>.png (RGBA), <name>-s.png (shadow), meta.json, logo pieces
   All textures are baked at K x the 2048 px original, with a margin M around it (texture px)."""
import json, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
import os
H=os.path.dirname(os.path.abspath(__file__))+'/'; A=H+'assets/'; O=A+'cut/'
K=1440/2048; M=90; BORDER=13; DOT=7.0
rng=np.random.default_rng(7)

def loops(mask):
    """pixel-boundary loops of a boolean mask"""
    m=np.pad(mask,1); nxt={}
    ys,xs=np.nonzero(m)
    for y,x in zip(ys,xs):
        if not m[y-1,x]: nxt.setdefault((x,y),[]).append((x+1,y))
        if not m[y,x+1]: nxt.setdefault((x+1,y),[]).append((x+1,y+1))
        if not m[y+1,x]: nxt.setdefault((x+1,y+1),[]).append((x,y+1))
        if not m[y,x-1]: nxt.setdefault((x,y+1),[]).append((x,y))
    out=[]
    while nxt:
        s=next(iter(nxt)); p=s; L=[]
        while True:
            L.append(p); q=nxt[p].pop(); 
            if not nxt[p]: del nxt[p]
            p=q
            if p==s or p not in nxt: break
        out.append(np.array(L,float)-1)
    return out
def dp(P,eps):
    if len(P)<3: return P
    a,b=P[0],P[-1]; d=b-a; n=np.hypot(*d)
    dist=np.hypot(*(P-a).T) if n<1e-6 else np.abs(d[0]*(P[:,1]-a[1])-d[1]*(P[:,0]-a[0]))/n
    i=int(dist.argmax())
    if dist[i]<eps: return np.array([a,b])
    return np.vstack([dp(P[:i+1],eps)[:-1],dp(P[i:],eps)])
def scissors(al,grow=BORDER,eps=3.2,close=16,thin=0):
    """polygonal white paper silhouette around the alpha: short straight cuts"""
    solid=al>.35; S=4
    lab,n=nd.label(solid); sz=nd.sum(solid,lab,range(1,n+1)); solid=np.isin(lab,1+np.nonzero(sz>1500)[0])
    if thin: solid=nd.distance_transform_edt(~(nd.distance_transform_edt(solid)>thin))<=thin   # drops whiskers
    d=nd.distance_transform_edt(~solid); c=d<close+grow; e=nd.distance_transform_edt(c); shp=(e>close)   # closing, then border
    small=shp[::S,::S]; W=Image.new('L',(al.shape[1]*2,al.shape[0]*2),0); dr=ImageDraw.Draw(W)
    L=[l for l in loops(small) if len(l)>40]
    def area(l): x,y=l.T; return .5*np.sum(x*np.roll(y,-1)-y*np.roll(x,-1))
    for l in sorted(L,key=lambda l:-abs(area(l))):
        ar=area(l)
        if ar<0 and -ar*S*S<2600: continue
        k=len(l)//2; P=np.vstack([dp(l[:k+1],eps*4/S/1.0)[:-1],dp(np.vstack([l[k:],l[:1]]),eps*4/S)[:-1]])
        P=P+rng.normal(0,.35,P.shape)
        dr.polygon([tuple(p) for p in (P*S*2)],fill=255 if ar>0 else 0)
    return np.asarray(W.resize((al.shape[1],al.shape[0]),Image.LANCZOS),np.float32)/255
def halftone(g,amt=.62):
    h,w=g.shape; y,x=np.mgrid[0:h,0:w].astype(np.float32); f=2*np.pi/DOT; c=np.cos(np.pi/4)
    s=(np.cos((x+y)*c*f)+np.cos((x-y)*c*f))/4+.5                   # 45 degrees screen
    soft=nd.gaussian_filter(g,2.2); mid=np.clip(1-np.abs(soft-.5)*2,0,1)**.7
    detail=np.clip(np.abs(g-soft)*5,0,1)                              # keep fine detail readable
    return np.clip(g+amt*mid*(1-.55*detail)*(s-.5),0,1)
def tone(g,lo=.03,hi=.93,gam=1.0,con=.35):
    g=np.clip((g-lo)/(hi-lo),0,1)**gam; return g*(1-con)+con*(g*g*(3-2*g))
def bake(name,rgba,thin=0,**kw):
    n=round(2048*K); im=rgba.resize((n,n),Image.LANCZOS); a=np.pad(np.asarray(im)[...,3].astype(np.float32)/255,M)
    g=np.pad(np.asarray(im.convert('RGB').convert('L')).astype(np.float32)/255,M,mode='edge'); g=halftone(tone(g,**kw))
    W=np.maximum(scissors(a,thin=thin),0); edge=nd.gaussian_filter(W,1.2)
    white=.985-.10*np.clip(edge-np.roll(np.roll(edge,3,0),3,1),0,1)*0+0; white=np.full_like(g,.985)
    rim=np.clip(W-np.roll(np.roll(W,-2,0),-2,1),0,1); white=white-.30*rim                     # cut thickness, lower right side
    white-=.012*nd.gaussian_filter(rng.normal(0,1,g.shape),1.1)
    out=white*(1-a)+g*a; al=W if thin else np.maximum(W,a*(W>.02))
    out=np.where(al>.02,out,.985); u=(np.clip(out,0,1)*255).astype(np.uint8)
    im=Image.fromarray(np.dstack([u,u,u,(al*255).astype(np.uint8)])); im.save(O+name+'.png',optimize=False)
    s=.62*nd.gaussian_filter(al,20)+.38*nd.gaussian_filter(al,6); s=Image.fromarray((np.clip(s,0,1)*255).astype(np.uint8)).resize((im.size[0]//2,im.size[1]//2),Image.BILINEAR); s.save(O+name+'-s.png')
    print(name,im.size,flush=True); return im
want=sys.argv[1:]
def on(n): return not want or n in want
if on('coniglio'):
    # the rabbit becomes its own cut-out, the laptop is repaired behind it
    im=Image.open(A+'coniglio.png').convert('RGBA'); x0,y0=780,480
    m=np.zeros((2048,2048),np.float32); r=np.asarray(Image.open(O+'_maschera-coniglio.png'),np.float32)/255; m[y0:y0+r.shape[0],x0:x0+r.shape[1]]=r
    lab,n=nd.label(m>.5); big=1+np.argmax(nd.sum(m>.5,lab,range(1,n+1))); keep=nd.binary_dilation(lab==big,iterations=5); m=np.clip((m*keep-.15)/.7,0,1); m0=m; m=np.minimum(m,np.minimum(np.roll(m,-13,1),np.roll(m,-6,1))); m=nd.gaussian_filter(m,.8)   # right contour eroded: no dark fringe
    rb=im.copy(); al=np.asarray(im.getchannel('A'),np.float32)/255; rb.putalpha(Image.fromarray((m*al*255).astype(np.uint8))); m=m0; bake('coniglio',rb,thin=9,lo=.10,hi=.99,gam=1.25,con=.25)
    g=np.asarray(im.convert('RGB').convert('L'),np.float32); hole=nd.binary_dilation(m>.05,iterations=14); hole[:1200]|=nd.binary_dilation((m>.05),iterations=26)[:1200]
    yy,xx=np.mgrid[0:2048,0:2048]; f=g.copy(); q=slice(None,None,4); G=g[q,q].copy(); Hq=hole[q,q]; valid=~Hq&(al[q,q]>.9)
    idx=nd.distance_transform_edt(~valid,return_distances=False,return_indices=True); G=G[idx[0],idx[1]]
    for _ in range(900): B=nd.uniform_filter(G,3); G=np.where(Hq,B,G)
    F=np.asarray(Image.fromarray(G).resize((2048,2048),Image.BICUBIC)); w=nd.gaussian_filter(hole.astype(np.float32),4); f=g*(1-w)+F*w
    lp=Image.fromarray(np.dstack([np.clip(f,0,255).astype(np.uint8)]*3)).convert('RGBA'); lp.putalpha(im.getchannel('A')); bake('portatile',lp,gam=.9)
P={'cane-robot':dict(gam=1.05,con=.45),'piccione':dict(gam=.82,con=.4),'lente':dict(gam=.95),'lumaca':dict(gam=.85),'mano':dict(lo=.05,hi=.97,gam=1.15,con=.25)}
def poly(im,pts,inv=False):
    m=Image.new('L',im.size,0); ImageDraw.Draw(m).polygon([tuple(p) for p in pts],fill=255); m=np.asarray(m,np.float32)/255; m=1-m if inv else m
    a=np.asarray(im.getchannel('A'),np.float32)*m; o=im.copy(); o.putalpha(Image.fromarray(a.astype(np.uint8))); return o
T=lambda q:[((x*2.16-M)/K,(y*2.16-M)/K) for x,y in q]          # points read on a 750 px view of the baked picture
for n,kw in P.items():
    if on(n):
        im=Image.open(A+n+'.png').convert('RGBA')
        if n=='lumaca':                                           # the smoke ends in a cloud cut by hand, not in a straight edge
            sm=T([(92,268),(70,262),(58,284),(43,300),(56,322),(44,346),(60,368),(58,392),(80,404),(96,425),(210,425),(210,240),(110,240)])
            a=np.asarray(im.getchannel('A'),np.float32); k=np.zeros((2048,2048),np.float32); k[:,int(T([(200,0)])[0][0]):]=1
            mk=Image.new('L',im.size,0); ImageDraw.Draw(mk).polygon(sm,fill=255); k=np.maximum(k,np.asarray(mk,np.float32)/255); src=im.copy(); im.putalpha(Image.fromarray((a*k).astype(np.uint8)))
        bake(n,im,**kw)
        if n=='mano':
            hand=T([(290,374),(326,379),(337,372),(334,352),(338,336),(352,330),(380,331),(392,340),(393,352),(383,366),(384,384),(402,392),(432,392),(452,384),(462,360),(740,360),(740,20),(290,20)])
            bake('mano-sola',poly(im,hand),**kw); bake('coperchio',poly(im,hand,True),**kw)
if on('lumaca') or on('sbuffi'):                                  # two torn paper puffs of the same smoke
    im=Image.open(A+'lumaca.png').convert('RGBA'); g=np.asarray(im.convert('RGB').convert('L'),np.float32)
    for i,(cx,cy,r) in enumerate([(92,345,58),(150,350,50)]):
        c=T([(cx,cy)])[0]; R_=r*2.16/K; z=int(R_*1.12); n=440; src=im.crop((int(c[0]-z),int(c[1]-z),int(c[0]+z),int(c[1]+z))).resize((n,n),Image.LANCZOS)
        q=np.random.default_rng(31+i); an=np.sort((np.arange(11)+q.uniform(-.3,.3,11))/11*6.283); rr=q.uniform(.60,.80,11)*n/2; pts=[(n/2+np.cos(t)*u,n/2+np.sin(t)*u*.86) for t,u in zip(an,rr)]
        def pm(k):
            m=Image.new('L',(n*2,n*2),0); ImageDraw.Draw(m).polygon([(n+(x-n/2)*2*k,n+(y-n/2)*2*k) for x,y in pts],fill=255); return np.asarray(m.resize((n,n),Image.LANCZOS),np.float32)/255
        a_=np.asarray(src.getchannel('A'),np.float32)/255; g_=np.asarray(src.convert('L'),np.float32)/255; g_=np.where(a_>.9,g_,nd.gaussian_filter(g_*a_,30)/np.maximum(nd.gaussian_filter(a_,30),.02)); g_=halftone(tone(np.clip(g_,0,1),gam=.85)); inn=pm(1); W=pm(1.13)
        o=.985*(1-inn)+g_*inn; u=(np.clip(o,0,1)*255).astype(np.uint8); Image.fromarray(np.dstack([u,u,u,(W*255).astype(np.uint8)])).save(O+f'sbuffo{i}.png')
        Image.fromarray((nd.gaussian_filter(W,14)*255).astype(np.uint8)).resize((n//2,n//2)).save(O+f'sbuffo{i}-s.png')
if on('logo'):
    L=Image.open(H+'../../../brand/logo/ufficiale/logo-bianco.png').convert('RGBA'); al=np.asarray(L.getchannel('A')).copy()
    lid=np.zeros_like(al); lid[:233,1100:]=al[:233,1100:]; base=al.copy(); base[:233,1100:]=0
    w=np.full_like(base,255); Image.fromarray(np.dstack([w,w,w,base])).save(O+'logo-base.png')
    x0,y0,x1,y1=1140,0,1538,236; c=Image.fromarray(lid).crop((x0,y0,x1,y1)); S=4; c=c.resize((c.width*S,c.height*S),Image.BICUBIC).filter(ImageFilter.GaussianBlur(2.2))
    a=np.clip((np.asarray(c,np.float32)/255-.5)*3.2+.5,0,1); Image.fromarray((a*255).astype(np.uint8)).save(O+'logo-lid.png')
    s=nd.gaussian_filter(np.pad(a,120),18); Image.fromarray((s*255).astype(np.uint8)).resize(((a.shape[1]+240)//2,(a.shape[0]+240)//2)).save(O+'logo-lid-s.png'); print('logo')
json.dump({'K':K,'M':M,'size':round(2048*K)+2*M},open(O+'meta.json','w'))
