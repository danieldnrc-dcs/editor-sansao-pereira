# colagem em carrossel: duas faixas de fotos andando em sentidos opostos sobre fundo desfocado
import sys,subprocess,math,numpy as np
from PIL import Image,ImageFilter,ImageOps,ImageEnhance
J='/tmp/claude-0/s/952569266837/scratchpad/natal_jpg'
def P(n): return f'{J}/{n}.jpg' if n.startswith('IMG') else f'{J}/WhatsApp_Image_2026-12-06_at_{n}.jpg'
def make(out,dur,rows,hero=None,fps=30000/1001,W=1080,H=1920):
    first=Image.open(P(rows[0][0])).convert('RGB')
    bg=ImageOps.fit(first,(W,H)).filter(ImageFilter.GaussianBlur(40)); bg=ImageEnhance.Brightness(bg).enhance(0.42)
    bg=Image.blend(bg,Image.new('RGB',(W,H),(8,20,48)),0.35)
    RH=[560,560]; CY=[520,1110]; SP=[-120,120]
    strips=[]
    for r,names in enumerate(rows):
        cards=[]
        for k,n in enumerate(names):
            im=ImageOps.exif_transpose(Image.open(P(n))).convert('RGB'); h=RH[r]-28; w=int(im.width*h/im.height)
            c=Image.new('RGBA',(w+28,h+28),(255,255,255,255)); c.paste(im.resize((w,h),Image.LANCZOS),(14,14))
            ang=(-2.5,2.0,-1.5,2.8,-2.2,1.6)[k%6]; c=c.rotate(ang,resample=Image.BICUBIC,expand=True)
            sh=Image.new('RGBA',(c.width+60,c.height+60),(0,0,0,0)); a=Image.new('L',sh.size,0); a.paste(c.getchannel('A'),(30,38))
            sh.putalpha(a.filter(ImageFilter.GaussianBlur(14)).point(lambda v:int(v*0.6))); sh.alpha_composite(c,(30,30)); cards.append(sh)
        strips.append(cards)
    N=int(round(dur*fps)); p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-',
        '-f','lavfi','-t',f'{dur:.3f}','-i','anullsrc=r=48000:cl=stereo','-shortest','-c:v','prores_ks','-profile:v','2','-pix_fmt','yuv422p10le','-c:a','pcm_s16le',out],stdin=subprocess.PIPE)
    for f in range(N):
        t=f/fps; fr=bg.copy().convert('RGBA')
        z=1.0+0.04*t/dur
        for r,cards in enumerate(strips):
            tot=sum(c.width-30 for c in cards)
            x0=(SP[r]*t) % tot if SP[r]>0 else -((-SP[r]*t) % tot)
            x=x0-tot+(40 if r==0 else -160)
            while x<W:
                for c in cards:
                    if x+c.width>0 and x<W: fr.alpha_composite(c,(int(x),int(CY[r]-c.height/2)))
                    x+=c.width-30
                    if x>=W: break
        if z!=1.0:
            fr=fr.resize((int(W*z),int(H*z)),Image.BILINEAR); ox=(fr.width-W)//2; oy=(fr.height-H)//2; fr=fr.crop((ox,oy,ox+W,oy+H))
        p.stdin.write(fr.convert('RGB').tobytes())
    p.stdin.close(); p.wait()
if __name__=='__main__':
    import json; a=json.loads(sys.argv[1]); make(a['out'],a['dur'],a['rows'])
