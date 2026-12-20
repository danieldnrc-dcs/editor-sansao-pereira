from PIL import Image,ImageDraw,ImageFont,ImageEnhance,ImageFilter
import numpy as np
FONT='/home/user/editor-sansao-pereira/assets/fonts/InstrumentSans.ttf'
def font(sz,w='Bold'):
    f=ImageFont.truetype(FONT,sz); f.set_variation_by_name(w); return f
LIME=(200,242,10)
src=Image.open('thc/vs.png').convert('RGB')
src=ImageEnhance.Sharpness(ImageEnhance.Contrast(ImageEnhance.Color(src).enhance(1.08)).enhance(1.06)).enhance(1.4)
im=Image.new('RGB',(1080,1920),(0,0,0)); im.paste(src,(0,-400))
bl=im.filter(ImageFilter.GaussianBlur(16)); bm=np.clip((np.arange(1920)-1120)/300,0,1)
im.paste(bl,(0,0),Image.fromarray((bm[:,None]*255*np.ones((1,1080))).astype(np.uint8)))
x=np.clip((np.arange(1920)-900)/560,0,1); a=x*x*(3-2*x)
im.paste(Image.new('RGB',(1080,1920),(0,0,0)),(0,0),Image.fromarray((a[:,None]*255*np.ones((1,1080))).astype(np.uint8)))
d=ImageDraw.Draw(im)
d.text((540,1300),'Virada',font=font(160),fill=LIME,anchor='mm')
d.text((540,1455),'Solidária',font=font(160),fill=LIME,anchor='mm')
d.text((540,1582),'em São Mateus',font=font(70,'SemiBold'),fill=(255,255,255),anchor='mm')
im.save('/home/user/editor-sansao-pereira/edicao/virada-solidaria-sao-mateus-capa.jpg',quality=95)
a=im.resize((540,960)); b=im.crop((0,285,1080,1635)).resize((540,675)); o=Image.new('RGB',(1090,960)); o.paste(a,(0,0)); o.paste(b,(550,0)); o.save('test/vs_capa.jpg')
