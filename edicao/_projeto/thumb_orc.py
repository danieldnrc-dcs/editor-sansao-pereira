from PIL import Image,ImageDraw,ImageFont,ImageEnhance,ImageFilter
import numpy as np
FONT='/home/user/editor-sansao-pereira/assets/fonts/InstrumentSans.ttf'
def font(sz,w='Bold'):
    f=ImageFont.truetype(FONT,sz)
    try: f.set_variation_by_name(w)
    except Exception: pass
    return f
LIME=(200,242,10)
src=Image.open('thc/orc_36.3.png').convert('RGB')
src=ImageEnhance.Sharpness(ImageEnhance.Contrast(ImageEnhance.Color(src).enhance(1.08)).enhance(1.06)).enhance(1.4)
im=Image.new('RGB',(1080,1920),(0,0,0)); im.paste(src,(0,-400))
bl=im.filter(ImageFilter.GaussianBlur(16)); bm=np.clip((np.arange(1920)-960)/320,0,1)
im.paste(bl,(0,0),Image.fromarray((bm[:,None]*255*np.ones((1,1080))).astype(np.uint8)))
x=np.clip((np.arange(1920)-700)/700,0,1); a=x*x*(3-2*x)
im.paste(Image.new('RGB',(1080,1920),(0,0,0)),(0,0),Image.fromarray((a[:,None]*255*np.ones((1,1080))).astype(np.uint8)))
d=ImageDraw.Draw(im)
d.text((540,1215),'Orçamento 2027',font=font(96,'SemiBold'),fill=(255,255,255),anchor='mm')
d.text((540,1365),'aprovado!',font=font(176),fill=LIME,anchor='mm')
d.text((540,1505),'R$ 147 bi para São Paulo',font=font(54,'Medium'),fill=(235,238,242),anchor='mm')
im.save('/home/user/editor-sansao-pereira/edicao/orcamento-2027-capa.jpg',quality=95)
im.crop((0,285,1080,1635)).resize((540,675)).save('test/orc_capa45.jpg'); im.resize((540,960)).save('test/orc_capa.jpg')
