from PIL import Image,ImageDraw,ImageFont,ImageEnhance
import numpy as np
FONT='/home/user/editor-sansao-pereira/assets/fonts/InstrumentSans.ttf'
def font(sz,w='Bold'):
    f=ImageFont.truetype(FONT,sz)
    try: f.set_variation_by_name(w)
    except Exception: pass
    return f
LIME=(200,242,10); BG=(8,18,44)
src=Image.open('thc/pd_17.8.png').convert('RGB')
src=ImageEnhance.Contrast(ImageEnhance.Color(src).enhance(1.05)).enhance(1.05)
z=1.32; cw,ch=int(1080/z),int(1920/z); cx=600; x0=min(max(cx-cw//2,0),1080-cw)
ph=src.crop((x0,10,x0+cw,10+ch)).resize((1080,1920),Image.LANCZOS)
from PIL import ImageFilter
OFF=240; col=tuple(int(v) for v in np.asarray(ph.crop((0,0,1080,40))).reshape(-1,3).mean(0)); im=Image.new('RGB',(1080,OFF+200),col)
canvas=Image.new('RGB',(1080,1920)); canvas.paste(im,(0,0)); canvas.paste(ph.crop((0,0,1080,1920-OFF)),(0,OFF))
mask=Image.fromarray((np.clip((np.arange(200)/200.0),0,1)[:,None]**1.5*255*np.ones((1,1080))).astype(np.uint8)); canvas.paste(Image.new('RGB',(1080,200),col),(0,OFF),Image.fromarray(255-np.asarray(mask))); im=canvas
a=np.clip((np.arange(1920)-900)/520,0,1)**1.3*0.96
m=Image.fromarray((a[:,None]*255*np.ones((1,1080))).astype(np.uint8)); im.paste(Image.new('RGB',(1080,1920),BG),(0,0),m)
d=ImageDraw.Draw(im)
fp=font(40,'SemiBold'); tag='PALAVRA DE FÉ'; tw=d.textlength(tag,font=fp)
d.rounded_rectangle((540-tw/2-30,1160,540+tw/2+30,1228),radius=34,fill=LIME); d.text((540,1194),tag,font=fp,fill=(10,20,16),anchor='mm')
d.text((540,1320),'o perdão',font=font(150),fill=(255,255,255),anchor='mm')
d.text((540,1470),'cura e liberta',font=font(118),fill=LIME,anchor='mm')
im.save('/home/user/editor-sansao-pereira/edicao/perdao-capa.jpg',quality=95)
im.crop((0,285,1080,1635)).resize((540,675)).save('test/pd_capa45.jpg'); im.resize((540,960)).save('test/pd_capa.jpg')
