"""Capa 1080x1920 a partir de uma foto ou de um quadro. Uso:
  capa.py <imagem> <saida.jpg> "linha em destaque" "linha branca" [centro_x 0-1]
A primeira linha sai no verde-limão, a segunda em branco; ambas grandes, centralizadas, na parte de baixo."""
import sys,os,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
src,out,l1,l2=sys.argv[1:5]; cxr=float(sys.argv[5]) if len(sys.argv)>5 else 0.5
F=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/assets/fonts/InstrumentSans.ttf"; W,H=1080,1920
im=Image.open(src).convert("RGB"); w,h=im.size
if w/h>9/16: cw=int(h*9/16); x0=max(0,min(w-cw,int(w*cxr)-cw//2)); im=im.crop((x0,0,x0+cw,h))
else: ch=int(w*16/9); y0=max(0,(h-ch)//3); im=im.crop((0,y0,w,y0+ch))
a=np.asarray(im.resize((W,H),Image.LANCZOS)).astype(np.float32)/255; a=np.clip((a-0.5)*1.06+0.5,0,1)
y=np.arange(H)[:,None,None]; a*=1-0.72*np.clip((y-1050)/520,0,1)**1.2
im=Image.fromarray((a*255).astype(np.uint8))
def line(txt,col,cy):
    sz=148
    while True:
        f=ImageFont.truetype(F,sz); f.set_variation_by_axes([100,700]); tr=-0.045*sz; wd=sum(f.getlength(c)+tr for c in txt)-tr
        if wd<=960: break
        sz=int(sz*0.95)
    x=(W-wd)/2; m=Image.new("L",(W,H),0); d=ImageDraw.Draw(m)
    for c in txt: d.text((x,cy),c,font=f,fill=255,anchor="ls"); x+=f.getlength(c)+tr
    im.paste((0,0,0),mask=m.filter(ImageFilter.GaussianBlur(30)).point(lambda v:int(min(255,v*1.5)*0.4))); im.paste(col,mask=m)
line(l1,(200,242,10),1420); line(l2,(255,255,255),1570); im.save(out,quality=93); print("ok",out)
