# Builds everything in assets/gen/ from the owner's pictures (never modifies the originals).
# Coordinates named "px" are in the 2160-wide pictures, "u" = px/2 (1080-wide units, the ones used by worlds.json).
import numpy as np, sys, subprocess, os
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets'))
G='gen/'; which=set(sys.argv[1:]) or {'depth','w1','w5','robot','masks'}
load=lambda f:np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
save=lambda a,f,**k:Image.fromarray(np.clip(a+0.5,0,255).astype(np.uint8)).save(f,**k)
rng=np.random.default_rng(7)
def poly(size,pts,blur=0,ss=1):
    m=Image.new('L',size,0); ImageDraw.Draw(m).polygon([tuple(p) for p in pts],fill=255)
    return np.asarray(m.filter(ImageFilter.GaussianBlur(blur)) if blur else m).astype(np.float32)/255

if 'depth' in which:   # near edges grow a little and are softened, so silhouettes never tear
    for k in ['w1','w2','w3','w4','w5','robot']:
        d=np.asarray(Image.open(k+'-depth.png').convert('L').resize((540,960),Image.LANCZOS)).astype(np.float32)
        if k=='w1':   # the hanging stars move: they live on the plane of the sky
            for x,y in ((44,204),(121,140),(490,224)): d[:y+22,x-24:x+24]=np.minimum(d[:y+22,x-24:x+24],d[2,270])
        d=nd.maximum_filter(d,5); d=nd.gaussian_filter(d,2.2); save(d,G+k+'-d.png')

if 'w1' in which:      # sky without the Moon + matte of the paws in front of it
    a=load('w1.jpg'); H,W=a.shape[:2]; yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    cx,cy,rx,ry=1086,1294,573,562
    r=np.hypot((xx-cx)/rx,(yy-cy)/ry)
    blue=np.clip((a[...,2]-a[...,0]-60)/70,0,1)                      # 1 = sky
    paws=np.maximum(poly((W,H),[(640,1735),(700,1731),(745,1726),(770,1730),(800,1737),(820,1755),(826,1772),(828,1787),(850,1797),(885,1814),(905,2000),(640,2000)],1.6),
                    poly((W,H),[(1405,1759),(1426,1746),(1432,1730),(1445,1722),(1470,1707),(1490,1690),(1512,1676),(1530,1672),(1660,1690),(1660,1990),(1390,1990)],1.6))
    # sky model: cubic fit on sky pixels far from the Moon
    sel=(blue>.98)&(r>1.62)&(yy<1750); sy,sx=np.where(sel[::12,::12]); sy*=12; sx*=12
    B=lambda x,y:np.stack([np.ones_like(x),x,y,x*x,x*y,y*y,y**3,x*x*y],-1)
    X=B(sx/W-.5,sy/H-.3); co,*_=np.linalg.lstsq(X,a[sy,sx],rcond=None)
    sky=np.empty_like(a)
    for y0 in range(0,H,256): sky[y0:y0+256]=B(xx[y0:y0+256]/W-.5,yy[y0:y0+256]/H-.3)@co
    n=a[40:240,1150:1700].mean(-1); n=n-nd.gaussian_filter(n,14); tile=np.tile(np.block([[n,n[:,::-1]],[n[::-1],n[::-1,::-1]]]),(H//400+1,W//1100+1))[:H,:W]
    sky+=tile[...,None]
    fg=np.where(r<1.004,paws,np.where((yy>1650)|(r>1.5),1-blue,0)); fg=np.where((yy>1980)&(r>1.004),np.maximum(fg,1-blue),fg)
    w=np.clip((2.35-r)/.75,0,1); w=w*w*(3-2*w); w*=np.clip((2360-yy)/420,0,1)
    st=np.zeros((H,W),np.float32)
    for x,y in ((177,815),(484,560),(1961,895)): st=np.maximum(st,poly((W,H),[(x-60,0),(x+60,0),(x+60,y+55),(x-60,y+55)],8))
    w=w*(1-st*(1-np.clip((1.45-r)/.2,0,1)))
    k=(w*(1-fg))[...,None]; clean=a*(1-k)+sky*k
    save(clean,G+'w1-clean.jpg',quality=93,subsampling=0)
    save((paws*np.clip((1.012-r)/.012,0,1))[::2,::2]*255,G+'w1-paws.png')

if 'w5' in which:
    a=load('w5.jpg'); H,W=a.shape[:2]
    m=poly((W,H),[(2042,2905),(2090,2908),(2160,2990),(2160,3135),(2040,3125)],7)[...,None]   # fake label on the detergent
    sub=a[2850:2900,2080:2140].mean((0,1)); yy=np.mgrid[0:H,0:W][0].astype(np.float32)
    fill=sub*(1-.22*np.clip((yy-2900)/300,0,1))[...,None]+rng.normal(0,2,(H,W,1)); a=a*(1-m)+fill*m
    # the sock leaves the drum: cut-out + clean drum
    x0,y0,x1,y1=900,1850,1380,2330
    crop=a[y0:y1,x0:x1]; Image.fromarray(crop.astype(np.uint8)).save('/tmp/sock-in.png')
    R,Gc,Bc=crop[...,0],crop[...,1],crop[...,2]
    red=(R>95)&(R-Bc>38); red=nd.binary_opening(red,iterations=2)
    cl=lambda n:nd.binary_closing(np.pad(red,80),iterations=n)[80:-80,80:-80]
    hull=cl(24)|(cl(52)&nd.binary_dilation(cl(24),iterations=16)&(crop.mean(-1)>118)); hull=nd.binary_closing(np.pad(hull,40),iterations=9)[40:-40,40:-40]; hull=nd.gaussian_filter(hull.astype(np.float32),5)>.5
    lab,nn=nd.label(hull); big=np.argmax(nd.sum(hull,lab,range(1,nn+1)))+1; s=lab==big; s=nd.binary_fill_holes(s)
    s=nd.gaussian_filter(nd.binary_erosion(s,iterations=1).astype(np.float32),1.6)
    Image.fromarray(np.dstack([crop,s*255]).astype(np.uint8)).save(G+'w5-sock.png')
    hole=nd.gaussian_filter(nd.binary_dilation(s>.02,iterations=20).astype(np.float32),3)
    Hh=nd.binary_dilation(hole>.01,iterations=2); f=crop.copy()
    # diffusion fill
    idx=nd.distance_transform_edt(Hh,return_distances=False,return_indices=True); f[Hh]=crop[tuple(i[Hh] for i in idx)]
    for sg in (40,24,12,6):
        for _ in range(12):
            g=np.stack([nd.gaussian_filter(f[...,c],sg) for c in range(3)],-1); f[Hh]=g[Hh]
    f+=rng.normal(0,1.6,f.shape[:2]+(1,)); a[y0:y1,x0:x1]=crop*(1-hole[...,None])+f*hole[...,None]
    save(a,G+'w5-clean.jpg',quality=93,subsampling=0)

if 'robot' in which:   # endless blue paper behind the robot (low-res colour field; the shader adds paper grain)
    a=load('robot.jpg')[::8,::8]; al=np.asarray(Image.open('extra/robot-cut.png').split()[3])[::8,::8]>8
    H,W=a.shape[:2]; pad=170; top=330; bot=40
    bad=nd.binary_dilation(al,iterations=9); f=np.zeros((H+top+bot,W+2*pad,3),np.float32); k=np.zeros(f.shape[:2],bool)
    f[top:top+H,pad:pad+W]=a; k[top:top+H,pad:pad+W]=~bad; k[top:top+H,pad:pad+4]=True; k[top:top+H,pad+W-4:pad+W]=True
    idx=nd.distance_transform_edt(~k,return_distances=False,return_indices=True); g=f[tuple(idx)]
    for sg in (60,40,24,14,8):
        for _ in range(8):
            b=np.stack([nd.gaussian_filter(g[...,c],sg,mode='nearest') for c in range(3)],-1); g[~k]=b[~k]
    # outside the picture: the border tones simply continue (progressively softer), no jump of colour
    ph=g[top:top+H,pad:pad+W]; ph=np.stack([nd.gaussian_filter(ph[...,c],2.5,mode='nearest') for c in range(3)],-1)
    ex=np.pad(ph,((top,bot),(pad,pad),(0,0)),mode='edge'); yy,xx=np.mgrid[0:ex.shape[0],0:ex.shape[1]]; dist=np.maximum.reduce([pad-xx,xx-(pad+W-1),top-yy,yy-(top+H-1),0*xx]).astype(np.float32)
    g=ex.copy()
    for s,a0 in ((6,3),(14,14),(30,45)):
        b=np.stack([nd.gaussian_filter(ex[...,c],s,mode='nearest') for c in range(3)],-1); w=np.clip(dist/a0,0,1)[...,None]; g=g*(1-w)+b*w
    save(g,G+'robot-bg.png'); print('robot-bg',g.shape,'pad(px/8)',pad,top)

if 'robot' in which:   # the lid as it is WORN: without the inside that the head hides
    c=np.asarray(Image.open('extra/coperchio.png')).astype(np.float32); r=load('robot.jpg')[680:1780,300:2060]
    df=nd.gaussian_filter(np.abs(c[...,:3]-r).max(-1),2.0); same=(df<26)&(c[...,3]>40)
    same=nd.binary_closing(np.pad(same,30),iterations=8)[30:-30,30:-30]; lab,nn=nd.label(same); same=lab==(np.argmax(nd.sum(same,lab,range(1,nn+1)))+1); same=nd.binary_opening(same,iterations=3)
    al=np.minimum(c[...,3],255*nd.gaussian_filter(same.astype(np.float32),1.5)); save(np.dstack([c[...,:3],al]),G+'lid-worn.png')

if 'masks' in which:   # soft masks of the moving parts, 8 per world, units u/2 (540x960)
    U=2.16/2  # from the 500-px-wide contact pictures to mask px
    def E(d,c,r,f=255): d.ellipse([(c[0]-r[0])*U,(c[1]-r[1])*U,(c[0]+r[0])*U,(c[1]+r[1])*U],fill=f)
    def P(d,pts,f=255): d.polygon([(x*U,y*U) for x,y in pts],fill=f)
    def C(d,p,q,r):
        d.line([p[0]*U,p[1]*U,q[0]*U,q[1]*U],fill=255,width=int(2*r*U)); E(d,p,(r,r)); E(d,q,(r,r))
    M={
     'w1':[[('C',(41,-9),(41,190),25,4)],[('C',(112,-9),(112,128),28,4)],[('C',(454,-9),(454,206),26,4)],
           [('G',[(140,388),(214,388),(222,455),(232,520),(150,520)],448,496,4)],   # cat: left paw (fades down the forearm)
           [('P',[(22,650),(30,600),(60,585),(112,592),(126,615),(122,660),(104,669),(60,670)],3)],   # robot head
           [('P',[(236,560),(215,520),(228,470),(262,440),(275,424),(300,440),(350,448),(385,455),(425,448),(415,500),(385,540),(330,572),(280,580)],6)],  # cat head
           [('E',(28,396),(48,30),6),('E',(484,337),(26,24),5)],
           [('E',(468,408),(26,40),7)],[('G',[(312,376),(384,376),(388,470),(318,470)],432,464,4)]],
     'w2':[[('P',[(615,430),(612,380),(650,300),(640,215),(720,225),(790,238),(860,240),(912,255),(895,320),(905,400),(880,440),(860,425),(845,405),(775,385),(705,405),(672,440)],9)],
           [('P',[(532,640),(534,610),(560,585),(600,575),(646,595),(650,630),(640,655),(600,664),(556,662)],3)],
           [('C',(652,692),(664,709),13,3),('C',(664,709),(706,757),13,3)],
           [('E',(940,310),(24,36),6)],[('P',[(510,400),(530,365),(560,350),(600,380),(632,440),(600,452),(515,455)],5)],[],[],[]],
     'w3':[[('P',[(1030,440),(1060,360),(1150,335),(1200,300),(1240,285),(1310,300),(1340,345),(1440,350),(1440,290),(1520,280),(1520,420),(1440,500),(1460,615),(1420,625),(1300,585),(1290,635),(1200,625),(1090,555),(1060,520)],10)],
           [('E',(1117,665),(66,37),4)],
           [('P',[(1255,735),(1280,650),(1330,635),(1375,660),(1385,700),(1412,700),(1405,750),(1390,815),(1320,815),(1290,760)],6)],
           [('E',(1057,592),(34,22),5)],[('E',(1444,664),(40,24),5)],[('E',(1466,562),(26,16),4)],
           [('C',(1040,755),(1045,650),20,8),('C',(1465,760),(1470,690),24,8)],
           [('E',(1053,335),(26,60),7),('E',(1412,310),(20,40),6),('E',(1040,480),(22,80),7)]],
     'w4':[[('P',[(180,655),(170,610),(200,565),(250,550),(310,565),(335,610),(330,650),(300,672),(210,675)],7)],
           [('P',[(50,655),(55,640),(90,624),(125,630),(157,650),(150,665),(140,695),(80,698),(66,672)],3)],
           [('C',(28,640),(100,790),16,4)],[('C',(160,720),(162,765),13,3)],[],[],[],[]],
     'w5':[[('P',[(512,215),(530,195),(590,195),(604,240),(585,290),(520,290)],5)],
           [('P',[(915,340),(935,298),(1005,298),(1005,400),(935,402)],5)],
           [('P',[(495,400),(570,400),(577,512),(495,512)],5)],
           [('P',[(566,635),(575,608),(620,585),(670,598),(702,612),(695,640),(690,665),(600,672),(590,648)],3)],
           [('C',(700,680),(722,655),12,3),('C',(732,640),(738,705),19,4)],
           [('P',[(822,600),(830,540),(860,515),(935,520),(942,560),(920,608),(880,625),(845,622)],5)],
           [('C',(815,665),(852,665),17,4)],[]],
     'robot':[[('P',[(1078,250),(1100,215),(1230,170),(1330,170),(1400,230),(1460,340),(1448,385),(1397,396),(1372,414),(1340,421),(1310,420),(1230,405),(1185,398),(1150,386),(1122,360),(1124,280)],2.4)],
           [('P',[(1008,330),(1040,300),(1100,305),(1131,345),(1120,400),(1108,424),(1045,430),(1010,400)],5)],
           [('C',(1068,430),(1084,460),17,5)],
           [('P',[(1386,500),(1420,474),(1475,560),(1475,690),(1388,700),(1386,640)],5)],[],[],[],[]],
    }
    off={'w1':0,'w2':500,'w3':1000,'w4':0,'w5':500,'robot':1000}
    for k,parts in M.items():
        ch=[]
        for p in parts:
            acc=np.zeros((960,540),np.float32); o=off[k]; s=lambda q:(q[0]-o,q[1])
            for sh in p:
                im=Image.new('L',(540,960),0); d=ImageDraw.Draw(im)
                if sh[0]=='E': E(d,s(sh[1]),sh[2])
                if sh[0]=='P': P(d,[s(q) for q in sh[1]])
                if sh[0]=='C': C(d,s(sh[1]),s(sh[2]),sh[3])
                if sh[0]=='G': P(d,[s(q) for q in sh[1]])
                g=np.asarray(im.filter(ImageFilter.GaussianBlur(sh[-1]*.8))).astype(np.float32)
                if sh[0]=='G': g=g*np.clip((sh[3]-np.arange(960)/U)/(sh[3]-sh[2]),0,1)[:,None]
                acc=np.maximum(acc,g)
                if 0: acc=np.maximum(acc,np.asarray(im.filter(ImageFilter.GaussianBlur(sh[-1]*.8))).astype(np.float32))
            ch.append(acc)
        # RGB only (no alpha channel: browsers premultiply); 3 pictures side by side = 9 slots
        ch+=[np.zeros((960,540),np.float32)]*(9-len(ch)); save(np.hstack([np.dstack(ch[i:i+3]) for i in (0,3,6)]),G+k+'-m.png')
    # view
    s=Image.new('RGB',(1500,890)); 
    for i,k in enumerate(M):
        a=np.asarray(Image.open(k+'.jpg').resize((250,444))).astype(float); m=np.asarray(Image.open(G+k+'-m.png').resize((750,444))).astype(float)
        m=m.reshape(444,3,250,3).max((1,3)) if 0 else np.maximum.reduce([m[:,j*250:(j+1)*250].max(-1) for j in range(3)])
        s.paste(Image.fromarray((a*(.25+.75*m[...,None]/255)).astype(np.uint8)).resize((500,888)) if 0 else Image.fromarray((a*(.25+.75*m[...,None]/255)).astype(np.uint8)),((i%6)*250,(i//6)*444))
    s=s.crop((0,0,1500,444)); s.save('/tmp/claude-0/s/338458521755/scratchpad/motion/v2/lavoro-a/test/masks.jpg',quality=88)
