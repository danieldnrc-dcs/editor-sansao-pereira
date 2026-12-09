from PIL import Image,ImageDraw,ImageFont,ImageEnhance
import numpy as np
FONT='/home/user/editor-sansao-pereira/assets/fonts/InstrumentSans.ttf'
def font(sz,w='Bold'):
    f=ImageFont.truetype(FONT,sz)
    try: f.set_variation_by_name(w)
    except Exception: pass
    return f
LIME=(200,242,10)
src=Image.open('thc/5051_3.5.png').convert('RGB')
src=ImageEnhance.Contrast(ImageEnhance.Color(src).enhance(1.12)).enhance(1.06)
s=1.0; im=src.resize((int(1080*s),int(1920*s)),Image.LANCZOS)
x0=(im.width-1080)//2; im=im.crop((x0,0,x0+1080,1920))
canvas=Image.new('RGB',(1080,1920),(8,18,44)); canvas.paste(im,(0,0))
# degradê azul-escuro de baixo
a=np.clip((np.arange(1920)-880)/520,0,1)**1.3*0.97
top=np.clip((260-np.arange(1920))/260,0,1)**1.5*0.75
alpha=np.maximum(a,top)
ov=Image.new('RGB',(1080,1920),(8,18,44)); m=Image.fromarray((alpha[:,None]*255*np.ones((1,1080))).astype(np.uint8))
canvas.paste(ov,(0,0),m)
d=ImageDraw.Draw(canvas)
fp=font(40,'SemiBold'); tag='ESPORTE É SAÚDE'; tw=d.textlength(tag,font=fp)
d.rounded_rectangle((540-tw/2-30,1150,540+tw/2+30,1218),radius=34,fill=LIME); d.text((540,1184),tag,font=fp,fill=(10,20,16),anchor='mm')
d.text((540,1300),'final da Copa do',font=font(104,'SemiBold'),fill=(255,255,255),anchor='mm')
d.text((540,1440),'Piscinão Ninica',font=font(132),fill=LIME,anchor='mm')
d.text((540,1565),'campeão: Fluminense',font=font(38,'Medium'),fill=(200,214,235),anchor='mm')
canvas.save('/home/user/editor-sansao-pereira/edicao/final-copa-piscinao-ninica-capa.jpg',quality=95)
c=canvas.crop((0,285,1080,1635)); c.save('test/capa45.jpg')
