# Second pass on assets/gen/ (run AFTER prepara-asset.py): rigid arms, clean plates, side extensions, paper field, blink patch, healings.
# The owner's originals are never modified. px = 2160-wide pictures, u = px/2.   usage: python3 rifinitura.py [arm w1arm paper ext blink heal moon depth]
import numpy as np, sys, os, json
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets')); G='gen/'
which=set(sys.argv[1:]) or {'depth','heal','arm','w1arm','paper','moon','ext','blink'}
load=lambda f:np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
def save(a,f,**k): Image.fromarray(np.clip(a+.5,0,255).astype(np.uint8)).save(f,**({'quality':94,'subsampling':0} if f.endswith('jpg') else {}))
rng=np.random.default_rng(11); H,W=3838,2160
def poly(pts,blur=0,size=(W,H)):
    m=Image.new('L',size,0); ImageDraw.Draw(m).polygon([tuple(p) for p in pts],fill=255)
    return np.asarray(m.filter(ImageFilter.GaussianBlur(blur)) if blur else m).astype(np.float32)/255
g3=lambda a,s:np.stack([nd.gaussian_filter(a[...,c],s,mode='nearest') for c in range(3)],-1)
def fill(crop,hole,sg=(40,20,10,5),it=10):     # diffusion fill of a boolean hole
    idx=nd.distance_transform_edt(hole,return_distances=False,return_indices=True); f=crop[tuple(idx)].copy()
    for s in sg:
        for _ in range(it): b=g3(f,s); f[hole]=b[hole]
    return f
def grainlike(ref,shape): n=ref.mean(-1); n=n-nd.gaussian_filter(n,4); s=float(np.std(n)); q=nd.gaussian_filter(rng.normal(0,1,shape),.9); return (q/q.std()*s)[...,None]
def smooth(a,b,x): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)

if 'depth' in which:   # the wall behind w5 (and w4) is one flat plane: tiles and shelves stay straight
    for k,thr,yb in (('w5',34,1430),('w4',30,1330)):
        d=np.asarray(Image.open(k+'-depth.png').convert('L').resize((540,960),Image.LANCZOS)).astype(np.float32)
        yy,xx=np.mgrid[0:960,0:540].astype(np.float32); wall=(d<thr)&(yy<yb/2); near=nd.binary_dilation(d>=thr+6,iterations=5)
        s=wall&~near; X=np.stack([np.ones(s.sum()),xx[s],yy[s]],-1); co,*_=np.linalg.lstsq(X,d[s],rcond=None); pl=co[0]+co[1]*xx+co[2]*yy
        d=np.where(wall,pl,d); d=nd.maximum_filter(d,5); d=np.where(wall&~near,pl,d); save(nd.gaussian_filter(d,2.4),G+k+'-d.png'); print(k,'wall',co)

if 'heal' in which:
    a=load(G+'w5-clean.jpg'); 
    for box in ((985,3040,1062,3125),(1025,3135,1068,3190)):          # leftover tag under the sock and a stray mark on the wood
        x0,y0,x1,y1=[b+s*40 for b,s in zip(box,(-1,-1,1,1))]; c=a[y0:y1,x0:x1].copy(); h=np.zeros(c.shape[:2],bool); 
        sock=(c[...,2]>c[...,0]-14)&(c.mean(-1)<150); lab,n=nd.label(nd.binary_dilation(sock,iterations=1)); 
        h[40:-40,40:-40]=True; yy,xx=np.mgrid[y0:y1,x0:x1]
        if box[1]<3100: h&=~((yy<3052+ (xx-985)*.62))                  # stay below the sole of the sock
        src=np.roll(a,-110,1)[y0:y1,x0:x1] if box[1]>3100 else a[y0:y1,x0-150:x1-150]
        m=nd.gaussian_filter(h.astype(np.float32),3)[...,None]*h[...,None]; lf=fill(c,h,(12,6),8); src=src-g3(src,9)
        a[y0:y1,x0:x1]=c*(1-m)+(lf+src)*m
    save(a,G+'w5-clean.jpg')
    a=load('w4.jpg')                                                   # grey ghosts of the fingers seen through the dish
    for ox,pts in ((560,[(104,92),(118,80),(150,82),(164,100),(166,126),(152,136),(134,142),(120,150),(110,130)]),(1300,[(108,192),(112,164),(130,148),(156,140),(166,150),(150,172),(130,196)])):
        x0,y0=ox,2080; c=a[y0-30:y0+260,x0:x0+340].copy(); h=poly([(x*1.03,y*1.03) for x,y in pts],0,(340,290))>.5; h=nd.binary_dilation(h,iterations=2); lum=c.mean(-1); skin=(c[...,0]-c[...,2]>22)&(lum>120)&~nd.binary_dilation(h,iterations=1)
        yy=np.mgrid[0:290,0:340][0]; tmp=c.copy(); hh=nd.binary_dilation(h,iterations=7)&~nd.binary_dilation(skin,iterations=1); src=nd.binary_dilation(skin,iterations=5)|hh
        f=fill(tmp,src,(10,5),8); m=nd.gaussian_filter(hh.astype(np.float32),2)[...,None]*(~skin)[...,None]; a[y0-30:y0+260,x0:x0+340]=c*(1-m)+(f+rng.normal(0,1.5,h.shape+(1,)))*m
    save(a,G+'w4-clean.jpg')

if 'arm' in which:     # the robot's waving arm: two rigid sprites (spring, glove) + plates without the arm
    r=load('robot.jpg'); x0,y0,x1,y1=60,1330,720,2120; c=r[y0:y1,x0:x1]; P=lambda pts:[(60+x*1.667-x0,1350+y*1.667-y0) for x,y in pts]
    sz=(x1-x0,y1-y0); glove=poly(P([(8,-8),(200,-8),(215,60),(262,66),(290,100),(285,150),(240,225),(232,268),(196,279),(150,283),(110,287),(60,292),(40,262),(6,170)]),0,sz)>.5
    spring=poly(P([(98,276),(192,272),(200,300),(250,342),(325,342),(334,338),(338,352),(336,400),(322,440),(300,448),(200,438),(120,375),(92,300)]),0,sz)>.5
    away=nd.binary_dilation(glove|spring,iterations=6); bodyh=poly(P([(320,-10),(500,-10),(500,560),(300,560),(322,460),(345,330)]),0,sz)>.5
    bg=fill(c,away|bodyh,(60,40,20),8); key=lambda q:q[...,2]-q[...,0]
    al=1-np.clip((key(c)-8)/np.maximum(key(bg)-26,1),0,1); al=np.clip((al-.03)/.94,0,1)
    fg=np.where(al[...,None]>.05,(c-(1-al[...,None])*bg)/np.maximum(al[...,None],.05),c); fg=np.clip(fg,0,255)
    solid=nd.binary_erosion(al>.9,iterations=2); idx=nd.distance_transform_edt(~solid,return_distances=False,return_indices=True); fg=np.where((al<.75)[...,None],.5*fg+.5*fg[tuple(idx)],fg)
    ga=al*glove*smooth(70,125,nd.gaussian_filter(c.mean(-1),1.2)+60*(np.mgrid[0:sz[1],0:sz[0]][0]<(1350+262*1.667-y0))); core=nd.binary_fill_holes(ga>.55); ga=np.where(nd.binary_erosion(core,iterations=4),1,ga); save(np.dstack([fg,ga*255]),G+'robot-glove.png')
    sa=al*nd.gaussian_filter(spring.astype(np.float32),1.2)*(1-ga); sf=fg.copy(); cor=nd.binary_fill_holes(sa>.6); sa=np.where(nd.binary_erosion(cor,iterations=3),1,sa)
    cuff=poly(P([(100,277),(188,273),(192,292),(104,298)]),0,sz)>.5     # the spring continues inside the glove: the first coil repeated upwards
    for dy,dx in ((-26,-2),(-48,-3)):
        s2=np.roll(np.roll(sa*0+sa,dy,0),dx,1); f2=np.roll(np.roll(sf,dy,0),dx,1); yy=np.mgrid[0:sz[1],0:sz[0]][0]; k=(s2*(yy<(1350+286*1.667-y0))*(yy>(1350+246*1.667-y0)))*(1-sa)
        sf=np.where((k>.02)[...,None],(sf*sa[...,None]+f2*k[...,None])/np.maximum(sa+k,.01)[...,None],sf); sa=np.clip(sa+k,0,1)
    save(np.dstack([sf,sa*255]),G+'robot-spring.png')
    ax=poly(P([(0,0),(326,0),(326,560),(0,560)]),2.0,sz); hole=nd.gaussian_filter(nd.binary_dilation((al>.04)&(glove|spring),iterations=7).astype(np.float32),2.5)*ax
    for src,out in (('robot.jpg','robot-noarm.jpg'),('extra/robot-capelli.jpg','robot-hair-noarm.jpg')):
        q=load(src); cc=q[y0:y1,x0:x1]; b=fill(cc,away|bodyh,(60,40,20),8)+grainlike(cc[300:420,20:60] if 0 else cc[640:780,60:200],sz[::-1]); q[y0:y1,x0:x1]=cc*(1-hole[...,None])+b*hole[...,None]; save(q,G+out)

if 'w1arm' in which:
    r=load(G+'w1-clean.jpg'); x0,y0,x1,y1=540,2560,780,2920; c=r[y0:y1,x0:x1]; o=(380-x0,2380-y0); P=lambda pts:[(x+o[0],y+o[1]) for x,y in pts]; sz=(x1-x0,y1-y0)
    lum=c.mean(-1); gp=poly(P([(236,262),(262,215),(310,204),(356,220),(378,262),(374,305),(350,338),(312,350),(262,342),(236,300)]),0,sz)>.5
    ga=smooth(70,120,nd.gaussian_filter(c[...,0],.7))*gp; lab,n=nd.label(ga>.4); big=lab==(np.argmax(nd.sum(ga>.4,lab,range(1,n+1)))+1); big=nd.binary_opening(nd.binary_fill_holes(big),iterations=5); ga=np.maximum(ga*nd.binary_dilation(big,iterations=5),nd.gaussian_filter(big.astype(np.float32),1.1))
    sp=poly(P([(260,330),(314,344),(300,378),(270,420),(240,465),(216,516),(205,516),(168,472),(198,430),(230,385)]),1.6,sz); sp=sp*np.clip(nd.gaussian_filter(1-smooth(20,46,nd.gaussian_filter(c[...,2]-c[...,0],1.5)),1.2)*1.4,0,1); a=np.maximum(ga,sp)
    save(np.dstack([c,a*255]),G+'w1-arm.png')
    ax=poly(P([(0,150),(400,150),(400,520),(214,520),(176,466),(0,300)]),2,sz); hole=nd.binary_dilation(a>.03,iterations=8); b=fill(c,hole,(30,16,8),8)+rng.normal(0,2.2,sz[::-1]+(1,)); m=(nd.gaussian_filter(hole.astype(np.float32),2.5)*ax)[...,None]
    r[y0:y1,x0:x1]=c*(1-m)+b*m; save(r,G+'w1-plate.jpg')

if 'paper' in which:   # endless paper: smooth field without the floor shadow + window where the photograph is used
    a=load('robot.jpg')[::8,::8]; al=np.maximum(np.asarray(Image.open('extra/robot-cut.png').split()[3])[::8,::8],np.asarray(Image.open('extra/robot-capelli-cut.png').split()[3])[::8,::8])>10
    h,w=a.shape[:2]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); pad,top,bot=170,330,40
    bad=nd.binary_dilation(al,iterations=8)|((yy>365)&(yy<436)&(xx>70)); s=~bad
    B=lambda x,y:np.stack([np.ones_like(x),x,y,x*x,x*y,y*y,x**3,x*x*y,x*y*y,y**3],-1)
    co,*_=np.linalg.lstsq(B(xx[s]/w-.5,yy[s]/h-.5),a[s],rcond=None)
    Y,X=np.mgrid[0:h+top+bot,0:w+2*pad].astype(np.float32); X=(X-pad)/w-.5; Y=(Y-top)/h-.5
    soft=lambda v,l:np.where(np.abs(v)<l,v,np.sign(v)*(l+.10*np.tanh((np.abs(v)-l)/.10)))      # outside the photo the tones level off
    save(B(soft(X,.46),soft(Y,.46))@co,G+'robot-bg.png'); print('fit err',np.abs(B(xx[s]/w-.5,yy[s]/h-.5)@co-a[s]).mean(0))
    A=np.maximum(np.asarray(Image.open('extra/robot-cut.png').split()[3])[::2,::2],np.asarray(Image.open('extra/robot-capelli-cut.png').split()[3])[::2,::2]).astype(np.float32)
    lab,n=nd.label(A>60); A=np.where(lab==(np.argmax(nd.sum(A>60,lab,range(1,n+1)))+1),255,0); arm=poly([(0,1300),(470,1300),(640,1900),(600,2120),(0,2120)])[::2,::2]>.5; A[arm]=0
    A=np.clip(nd.gaussian_filter(nd.binary_dilation(A>0,iterations=9).astype(np.float32),5)*1.15,0,1); yy,xx=np.mgrid[0:A.shape[0],0:A.shape[1]].astype(np.float32)
    win=smooth(0,230,xx)*smooth(1079,860,xx)*smooth(0,260,yy)*smooth(1918,1745,yy); save(np.maximum(A,win)*255,G+'robot-win.png')

if 'moon' in which:    # the Moon alone (paws painted out with the opposite rim): it can leave the paws
    a=load('w1.jpg'); cx,cy,rx,ry=1086,1294,573,562; x0,y0,x1,y1=486,706,1686,1882; c=a[y0:y1,x0:x1].copy(); yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32); r=np.hypot((xx-cx)/rx,(yy-cy)/ry)
    hole=((yy>1690)&((xx<900)|(xx>1360)))|((yy>1640)&(xx>1360)); m=nd.gaussian_filter(hole.astype(np.float32),10)[...,None]
    fy=np.clip(2*cy-yy-y0,0,y1-y0-1).astype(int); fl=c[fy,(xx-x0).astype(int)]; good=(~nd.binary_dilation(hole,iterations=30))&(r<.96)&(r>.7)&(yy>cy+100); gain=c[good].mean(0)/fl[good].mean(0); print('moon gain',gain)
    save(c*(1-m)+fl*gain*m,G+'w1-moon.jpg')

if 'ext' in which:     # what is around each picture: quiet, out-of-focus continuation (1 px per u; origin -280,-140)
    PX,PT=280,140
    for k in ('w1','w2','w3','w4','w5'):
        a=np.asarray(Image.open({'w1':G+'w1-plate.jpg','w4':G+'w4-clean.jpg','w5':G+'w5-clean.jpg'}.get(k,k+'.jpg')).convert('RGB').resize((1080,1919),Image.LANCZOS)).astype(np.float32)
        e=np.pad(a,((PT,21),(PX,PX),(0,0)),mode='edge'); hh,ww=e.shape[:2]; yy,xx=np.mgrid[0:hh,0:ww].astype(np.float32); d=np.maximum(np.maximum(PX-xx,xx-(PX+1079)),0)
        for x,side in ((a[:,:26].mean(1),0),(a[:,-26:].mean(1),1)):
            if k=='w1':                                               # no lit windows and no plant dragged sideways: only wall and roofs
                rw=np.arange(len(x)); odd=(rw>900)&(((x[:,0]>120)&(x[:,2]<x[:,0]*.62))|(x[:,1]>x[:,0]+6)&(x[:,2]<x[:,1])|(x.mean(1)>125)); odd=nd.binary_dilation(odd,iterations=8)
                for c in range(3): x[odd,c]=np.interp(rw[odd],rw[~odd],x[~odd,c])
            col=np.pad(x,((PT,21),(0,0)),mode='edge'); sl=slice(0,PX) if side==0 else slice(PX+1080,None); dd=d[:,sl][...,None]; w0=np.exp(-(dd/40)**2); e[:,sl]=e[:,sl]*w0+col[:,None]*(1-w0)
            if k=='w1':
                lim=PT+(1030 if side==0 else 1075); q=col.copy(); rows=np.arange(hh); sky=(col[:,2]-col[:,0]>150)&(rows<lim)&(rows>PT); bad=~nd.binary_erosion(sky,iterations=22)&(rows<lim); ok=(~bad)&(rows<lim)
                for c in range(3): p=np.polyfit(rows[ok],col[ok,c],3); q[rows<lim,c]=np.polyval(p,rows[rows<lim].clip(rows[ok].min(),rows[ok].max()))
                s=smooth(lim,lim-60,rows)[:,None,None]; w1=np.exp(-(dd/55)**2); sk=q[:,None]*(1-w1)+e[:,sl]*w1; e[:,sl]=sk*s+e[:,sl]*(1-s); e[:,sl]=np.where((rows<PT)[:,None,None],q[PT][None,None],e[:,sl])
        top=np.pad(a[:44].mean(0),((PX,PX),(0,0)),mode='edge'); hf=a[60:200,330:830]-g3(a[60:200,330:830],5); hf=np.block([[[hf],[hf[:,::-1]],[hf],[hf[:,::-1]]]])[:PT,:ww] if hf.shape[1]*4>=ww else 0; e[:PT]=top[None]+hf*(1 if k=='w1' else .7)
        out=e.copy(); 
        for s,a0,b0 in ((4,4,30),(11,40,120),(24,120,280)):
            b=g3(e,(s)); w1=smooth(a0,b0,d)[...,None]; out=out*(1-w1)+b*w1
        n=rng.normal(0,1.4,(hh,ww,1)); out=(out+n*(d>0)[...,None])*(1-.22*smooth(20,280,d))[...,None]; save(out,G+k+'-ext.jpg')

if 'blink' in which:   # robot's closed eyes: same skin tone all around, no smoky halo
    T=json.load(open('extra/toppe.json'))['robot-blink']; p=np.asarray(Image.open('extra/robot-blink.png').convert('RGBA')).astype(np.float32); c,al=p[...,:3].copy(),p[...,3]/255
    b=load('extra/robot-capelli.jpg')[T['y']:T['y']+T['h'],T['x']:T['x']+T['w']]; h,w=al.shape; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); sc=w/490
    comp=c*al[...,None]+b*(1-al[...,None]); out=comp.copy(); na=al.copy()*0
    for cx,cy,rx,ry in ((112,128,84,88),(370,178,82,88)):
        r=np.hypot((xx/sc-cx)/rx,(yy/sc-cy)/ry); ins=r<1; line=nd.binary_dilation(nd.gaussian_filter(comp.mean(-1),1)<118,iterations=5)&ins
        base=fill(comp,ins,(40,24),8); wt=(~line).astype(np.float32); lf=g3(comp*wt[...,None],11)/np.maximum(nd.gaussian_filter(wt,11,mode='nearest'),.02)[...,None]
        ratio=np.clip(comp/np.maximum(lf,1),0,1.12); ratio=np.where(line[...,None],ratio,1+(ratio-1)*.8); m=smooth(1,.80,r)[...,None]; out=out*(1-m)+base*ratio*m; na=np.maximum(na,smooth(1.0,.86,r))
    save(np.dstack([out,np.maximum(na,0)*255]),G+'robot-blink.png')
