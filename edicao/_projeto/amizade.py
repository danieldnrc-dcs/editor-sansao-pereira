import subprocess,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
S='/tmp/claude-0/s/952569266837/scratchpad'; SRC=S+'/ea_dl/IMG_%s.MOV'; FONT='/home/user/editor-sansao-pereira/assets/fonts/InstrumentSans.ttf'; OUT=sys.argv[1]
LIME=(200,242,10); W=(255,255,255); BED=('5931',1.0)   # som ambiente continuo do proprio evento
SH=[('5930',0.8,2.6),('5936',0.2,2.0),('5931',4.5,2.0),('5931',36.0,2.5),('5946',23.0,3.0),('5935',2.6,2.4),('5947',3.5,2.5),('5948',7.0,2.5),('5948',10.3,1.8),('5957',4.5,2.4),
    ('5965',20.5,3.0),('5965',26.0,2.0),('5942',4.5,2.2),('5944',1.0,2.2),('5968',5.0,2.2),('5973',5.5,2.2),('5974',9.0,2.5),('5976',2.0,2.5),('5977',2.5,2.5),('5980',6.0,3.0),('5984',2.0,3.0),('5983',0.2,2.0)]
def font(sz,w):
    f=ImageFont.truetype(FONT,sz); f.set_variation_by_name(w); return f
def shadow(im,blur,k):
    sh=Image.new('RGBA',im.size,(0,0,0,0)); sh.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(blur)).point(lambda v:min(255,int(v*k)))); return Image.alpha_composite(sh,im)
def card(lines,y):
    im=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(im)
    for txt,sz,w,col,adv in lines: y+=adv; d.text((540,y),txt,font=font(sz,w),fill=col+(255,),anchor='ms')
    return shadow(im,14,0.9)
T=sum(d for _,_,d in SH); print('total',T)
card([("Encontro da Amizade",50,'SemiBold',W,0),("juntos e",140,'Bold',LIME,140),("misturados",140,'Bold',LIME,128),("FJU + FTU",54,'SemiBold',W,90)],1210).save('ea/t0.png')
args=[]; ch=''
for i,(n,ss,d) in enumerate(SH):
    args+=['-ss',str(ss),'-t',f'{d:.3f}','-i',SRC%n]
    ch+=f"[{i}:v]fps=30,scale=1080:1920:flags=lanczos,setsar=1,eq=contrast=1.05:saturation=1.10,unsharp=5:5:0.3,format=yuv420p,setpts=PTS-STARTPTS[v{i}];"
n=len(SH); ch+=''.join(f'[v{i}]' for i in range(n))+f"concat=n={n}:v=1:a=0[vc];"
args+=['-loop','1','-t',f'{T:.3f}','-i','ea/t0.png','-ss',str(BED[1]),'-t',f'{T:.3f}','-i',SRC%BED[0]]
ch+=f"[{n}:v]format=rgba,fade=t=in:st=0.15:d=0.3:alpha=1,fade=t=out:st=3.6:d=0.4:alpha=1[t0];[vc][t0]overlay=0:0:enable='between(t,0.15,4.0)',fade=t=out:st={T-0.4:.3f}:d=0.4[v];[{n+1}:a]aresample=48000,loudnorm=I=-16:TP=-1.5,afade=t=in:d=0.15,afade=t=out:st={T-0.8:.3f}:d=0.8[a]"
subprocess.run(['ffmpeg','-nostdin','-v','error','-y']+args+['-filter_complex',ch,'-map','[v]','-map','[a]','-c:v','libx264','-preset','slow','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-ar','48000','-movflags','+faststart','-t',f'{T:.3f}',OUT],check=True)
