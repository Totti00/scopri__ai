# foglio.py dir out.jpg cols thumbW frames...   contact sheet
import sys,os,re; from PIL import Image,ImageDraw
d,o,c,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); fr=[]
for s in ','.join(sys.argv[5:]).split(','):
    m=re.match(r'(\d+)(?:-(\d+))?(?::(\d+))?$',s); fr+=range(int(m[1]),int(m[2] or m[1])+1,int(m[3] or 1))
fr=[f for f in fr if os.path.exists(f'{d}/f_{f:05d}.jpg')]; h=w*16//9; r=(len(fr)+c-1)//c; S=Image.new('RGB',(c*(w+4),r*(h+4)))
for i,f in enumerate(fr):
    im=Image.open(f'{d}/f_{f:05d}.jpg'); im.draft('RGB',(w,h)); im=im.resize((w,h),Image.LANCZOS); ImageDraw.Draw(im).text((4,h-14),str(f),fill=(255,255,255)); S.paste(im,((i%c)*(w+4),(i//c)*(h+4)))
S.save(o,quality=88)
