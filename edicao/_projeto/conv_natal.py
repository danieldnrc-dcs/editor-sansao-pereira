import sys,os,glob
from PIL import Image,ImageOps,ImageDraw
import pillow_heif; pillow_heif.register_heif_opener()
src,dst=sys.argv[1],sys.argv[2]
fs=sorted(f for f in glob.glob(src+'/*') if not f.endswith('.mp4'))
th=[]
for f in fs:
    b=os.path.splitext(os.path.basename(f))[0]; o=f'{dst}/{b}.jpg'
    if not os.path.exists(o):
        im=ImageOps.exif_transpose(Image.open(f)).convert('RGB'); im.thumbnail((2400,2400)); im.save(o,quality=92)
    th.append((b,o))
per=40
for p in range(0,len(th),per):
    out=Image.new('RGB',(10*200,4*230),(25,25,25)); d=ImageDraw.Draw(out)
    for k,(b,o) in enumerate(th[p:p+per]):
        im=Image.open(o); im.thumbnail((196,196)); x=(k%10)*200; y=(k//10)*230
        out.paste(im,(x+2,y+2)); d.text((x+3,y+205),b.replace('WhatsApp_Image_2026-12-06_at_','W'),fill='white')
    out.save(f'{dst}/_sheet{p//per}.jpg',quality=85)
print(len(th))
