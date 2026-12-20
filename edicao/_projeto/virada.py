import subprocess,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
S='/tmp/claude-0/s/952569266837/scratchpad'; SRC=S+'/vs_dl/IMG_%s.MOV'; FONT='/home/user/editor-sansao-pereira/assets/fonts/InstrumentSans.ttf'; OUT=sys.argv[1]
LIME=(200,242,10); W=(255,255,255)
# (clipe, inicio, duracao)
SH=[('5800',0.3,3.9),('5801',0.6,3.0),('5805',0.4,2.0),('5806',1.2,3.2),('5804',0.0,2.0),('5814',0.0,1.8),('5815',3.0,4.0),('5817',0.2,3.2),('5819',4.8,4.2),
    ('5820',4.0,3.6),('5823',3.6,3.6),('5824',0.0,3.4),('5827',3.2,4.0),('5830',0.6,3.2),('5831',7.6,3.6),('5832',0.6,3.2),('5821',0.0,2.7)]
def font(sz,w):
    f=ImageFont.truetype(FONT,sz); f.set_variation_by_name(w); return f
def shadow(im,blur,k):
    sh=Image.new('RGBA',im.size,(0,0,0,0)); sh.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(blur)).point(lambda v:min(255,int(v*k)))); return Image.alpha_composite(sh,im)
def card(lines,y):
    im=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(im)
    for txt,sz,w,col,adv in lines: y+=adv; d.text((540,y),txt,font=font(sz,w),fill=col+(255,),anchor='ms')
    return shadow(im,14,0.85)
T=sum(d for _,_,d in SH); print('total',T)
card([("chegando na",46,"SemiBold",W,0),("Virada",120,"Bold",LIME,120),("Solidária",120,"Bold",LIME,112),("São Mateus",50,"SemiBold",W,80)],1330).save('vs/t0.png')
args=[]; ch=''
for i,(n,ss,d) in enumerate(SH):
    args+=['-ss',str(ss),'-t',f'{d:.3f}','-i',SRC%n]
    ch+=f"[{i}:v]fps=30,scale=1080:1920:flags=lanczos,setsar=1,eq=contrast=1.05:saturation=1.10,unsharp=5:5:0.3,format=yuv420p,setpts=PTS-STARTPTS[v{i}];[{i}:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.08,afade=t=out:st={d-0.1:.3f}:d=0.1,asetpts=PTS-STARTPTS[a{i}];"
n=len(SH); ch+=''.join(f'[v{i}][a{i}]' for i in range(n))+f"concat=n={n}:v=1:a=1[vc][ac];"
args+=['-loop','1','-t',f'{T:.3f}','-i','vs/t0.png']
ch+=f"[{n}:v]format=rgba,fade=t=in:st=0.15:d=0.3:alpha=1,fade=t=out:st=3.3:d=0.4:alpha=1[t0];[vc][t0]overlay=0:0:enable='between(t,0.15,3.7)',fade=t=out:st={T-0.4:.3f}:d=0.4[v];[ac]loudnorm=I=-18:TP=-1.5,afade=t=out:st={T-0.5:.3f}:d=0.5[a]"
subprocess.run(['ffmpeg','-nostdin','-v','error','-y']+args+['-filter_complex',ch,'-map','[v]','-map','[a]','-c:v','libx264','-preset','slow','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-ar','48000','-movflags','+faststart','-t',f'{T:.3f}',OUT],check=True)
