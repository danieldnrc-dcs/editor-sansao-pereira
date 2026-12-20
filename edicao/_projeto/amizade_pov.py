import subprocess,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
S='/tmp/claude-0/s/952569266837/scratchpad'; SRC=S+'/ea_dl/IMG_%s.MOV'; FONT='/home/user/editor-sansao-pereira/assets/fonts/InstrumentSans.ttf'; OUT=sys.argv[1]
LIME=(200,242,10); W=(255,255,255)
# (clipe, inicio, duracao) - audio original de cada trecho
SH=[('5930',0.8,2.5),('5948',5.0,5.0),('5968',2.0,4.0),('5931',0.5,3.0),('5931',24.0,3.0),('5931',34.0,7.0),('5946',6.5,2.5),('5946',16.0,7.0),('5957',4.5,2.5),('5965',0.5,3.0),('5965',18.0,7.0),
    ('5959',2.5,3.0),('5973',6.0,3.0),('5935',2.6,2.4),('5984',1.5,4.0),('5976',2.0,4.0),('5977',2.0,3.0),('5980',4.0,4.0),('5978',1.0,2.5),('5981',3.5,3.5),('5983',0.2,2.0)]
def font(sz,w):
    f=ImageFont.truetype(FONT,sz); f.set_variation_by_name(w); return f
def shadow(im,blur,k):
    sh=Image.new('RGBA',im.size,(0,0,0,0)); sh.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(blur)).point(lambda v:min(255,int(v*k)))); return Image.alpha_composite(sh,im)
def card(lines,y):
    im=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(im)
    for txt,sz,w,col,adv in lines: y+=adv; d.text((540,y),txt,font=font(sz,w),fill=col+(255,),anchor='ms')
    return shadow(im,14,0.9)
T=sum(d for _,_,d in SH); print('total',T)
def pov():
    im=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(im); f=font(54,'Bold')
    p,r="POV: ","você me encontrou"; w0=d.textlength(p,font=f); w1=d.textlength(r,font=f); x=540-(w0+w1)/2
    d.text((x,300),p,font=f,fill=LIME+(255,),anchor='ls'); d.text((x+w0,300),r,font=f,fill=W+(255,),anchor='ls')
    d.text((540,366),"no Encontro da Amizade",font=f,fill=W+(255,),anchor='ms')
    return shadow(im,12,0.9)
pov().save('ea/p0.png')
card([("juntos e",130,'Bold',LIME,0),("misturados",130,'Bold',LIME,120)],1380).save('ea/p1.png')
args=[]; ch=''
for i,(n,ss,d) in enumerate(SH):
    args+=['-ss',str(ss),'-t',f'{d:.3f}','-i',SRC%n]
    ch+=f"[{i}:v]fps=30,scale=1080:1920:flags=lanczos,setsar=1,eq=contrast=1.05:saturation=1.10,unsharp=5:5:0.3,format=yuv420p,setpts=PTS-STARTPTS[v{i}];[{i}:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.06,afade=t=out:st={d-0.08:.3f}:d=0.08,asetpts=PTS-STARTPTS[a{i}];"
n=len(SH); ch+=''.join(f'[v{i}][a{i}]' for i in range(n))+f"concat=n={n}:v=1:a=1[vc][ac];"
E0=T-SH[-1][2]+0.2
args+=['-loop','1','-t',f'{T:.3f}','-i','ea/p0.png','-loop','1','-t',f'{T:.3f}','-i','ea/p1.png']
ch+=(f"[{n}:v]format=rgba,fade=t=in:st=0.1:d=0.25:alpha=1[t0];[{n+1}:v]format=rgba,fade=t=in:st={E0:.3f}:d=0.3:alpha=1[t1];"
     f"[vc][t0]overlay=0:0:enable='gte(t,0.1)'[x];[x][t1]overlay=0:0:enable='gte(t,{E0:.3f})',fade=t=out:st={T-0.4:.3f}:d=0.4[v];[ac]loudnorm=I=-15:TP=-1.5:LRA=11,afade=t=out:st={T-0.6:.3f}:d=0.6[a]")
subprocess.run(['ffmpeg','-nostdin','-v','error','-y']+args+['-filter_complex',ch,'-map','[v]','-map','[a]','-c:v','libx264','-preset','slow','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-t',f'{T:.3f}',OUT],check=True)
