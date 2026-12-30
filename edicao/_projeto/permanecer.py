# "Permanecer" - montagem rapida dele servindo (igreja orando > cadeiras > cestas > cumprimentando > esposa > oracao)
# Titulo fixo o video todo. Sem trilha por enquanto (aguardando a musica); os cortes serao reajustados na batida.
import subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont,ImageFilter
S='/tmp/claude-0/s/952569266837/scratchpad'; FONT='/home/user/editor-sansao-pereira/assets/fonts/InstrumentSans.ttf'; OUT=sys.argv[1]
LIME=(200,242,10); W=(255,255,255)
P={'vm':S+'/vm2_dl/BM5B%s.MP4','vs':S+'/vs_dl/IMG_%s.MOV','v2':S+'/vs_dl2/IMG_%s.MOV','dr':S+'/drive/IMG_%s.MOV','d2':S+'/drive2/IMG_%s.MOV','d3':S+'/drive3/IMG_%s.MOV',
   'ea':S+'/ea_dl/IMG_%s.MOV','es':S+'/es_dl/IMG_%s.MOV','bf':S+'/bf2_dl/IMG_%s.MOV'}
# (pasta, clipe, inicio, duracao)
SH=[# abre: ele na igreja orando
 ('vm','0592',0.8,1.6),('vm','0588',3.5,1.3),('vm','0593',1.0,1.2),('vm','0755',1.2,1.2),('vm','0805',3.6,1.2),
 # arrumando as cadeiras
 ('vs','5814',0.2,.65),('vs','5816',0.8,.65),('vs','5819',0.8,.65),('vs','5817',0.8,.65),('vs','5823',5.3,.65),('vs','5827',2.6,.65),('vs','5820',3.6,.65),('vs','5829',0.8,.65),('vs','5830',0.7,.65),('vs','5831',6.3,.65),
 # cestas basicas
 ('vs','5810',0.1,.7),('vs','5812',0.8,.7),('v2','5916',3.6,.7),('v2','5917',0.6,.7),('v2','5919',3.4,.7),('v2','5921',0.7,.7),('v2','5923',2.6,.7),('v2','5922',0.8,.7),
 # eventos externos, cumprimentando pessoas
 ('vs','5800',0.4,.6),('vs','5804',0.8,.6),('vs','5806',0.6,.6),('vs','5834',3.4,.6),('vs','5836',0.8,.6),('v2','5852',3.4,.6),('v2','5857',0.8,.6),('v2','5874',0.8,.6),('v2','5863',0.8,.6),
 ('dr','5044',3.4,.6),('dr','5048',5.3,.6),('dr','5050',5.4,.6),('dr','5057',6.4,.6),('dr','5066',3.4,.6),('dr','5078',7.8,.6),('dr','5072',6.4,.6),('d2','5089',0.6,.6),('d3','5140',39.5,.6),
 ('es','5987',0.8,.6),('es','6003',23.0,.6),('es','6012',0.8,.6),
 ('ea','5946',7.6,.6),('ea','5948',8.4,.6),('ea','5981',5.6,.6),('ea','5973',6.2,.6),('ea','5957',6.6,.6),('ea','5931',43.5,.6),('ea','5980',6.6,.6),
 # com a esposa
 ('bf','4540',1.0,.8),('bf','4538',0.8,.8),('v2','5866',0.8,.8),('bf','4543',3.6,.8),
 # oracao nos eventos
 ('v2','5891',3.6,.7),('v2','5892',0.8,.7),('v2','5898',1.2,.7),('v2','5901',0.8,.7),('v2','5915',0.8,.7),('es','5997',3.2,.7),('es','5988',0.6,.7),
 # fecha
 ('vm','0794',1.5,1.0),('vm','0805',5.6,2.2)]
T=sum(s[3] for s in SH); print('planos',len(SH),'total',round(T,2))
def font(sz,w):
    f=ImageFont.truetype(FONT,sz); f.set_variation_by_name(w); return f
def titulo():
    im=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(im)
    sz=176
    while d.textlength("Permanecer",font=font(sz,'Bold'))>930: sz-=2
    d.text((540,1400),"Permanecer",font=font(sz,'Bold'),fill=LIME+(255,),anchor='ms')
    f=font(56,'SemiBold')
    d.text((540,1482),"servindo a Deus é a",font=f,fill=W+(255,),anchor='ms'); d.text((540,1550),"maior vitória de 2026",font=f,fill=W+(255,),anchor='ms')
    sh=Image.new('RGBA',im.size,(0,0,0,0)); sh.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(16)).point(lambda v:min(255,int(v*1.0))))
    g=Image.new('RGBA',(1080,1920),(0,0,0,0)); px=g.load()
    for y in range(1080,1920):
        a=int(150*min(1,((y-1080)/420))**1.6)
        for x in range(1080): px[x,y]=(0,0,0,a)
    return Image.alpha_composite(Image.alpha_composite(g,sh),im)
titulo().save('perm/titulo.png')
def seg(i):
    k,n,ss,d=SH[i]; o=f'perm/s{i:02d}.mp4'
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',f'{ss:.3f}','-t',f'{d+0.2:.3f}','-i',P[k]%n,'-an','-vf',
      f"fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,eq=contrast=1.05:saturation=1.08,unsharp=5:5:0.3,format=yuv420p,trim=duration={d:.4f},setpts=PTS-STARTPTS",
      '-c:v','libx264','-preset','veryfast','-crf','12','-g','15',o],check=True)
    return o
if len(sys.argv)<3 or sys.argv[2]!='final':
    with ThreadPoolExecutor(5) as e: list(e.map(seg,range(len(SH))))
open('perm/lista.txt','w').write(''.join(f"file 's{i:02d}.mp4'\n" for i in range(len(SH))))
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i','perm/lista.txt','-loop','1','-i','perm/titulo.png','-f','lavfi','-i','anullsrc=r=48000:cl=stereo',
  '-filter_complex',f"[1:v]format=rgba,fade=t=in:st=0:d=0.4:alpha=1[t];[0:v][t]overlay=0:0:shortest=1,fade=t=out:st={T-0.5:.3f}:d=0.5[v]",
  '-map','[v]','-map','2:a','-t',f'{T:.3f}','-c:v','libx264','-preset','slow','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart',OUT],check=True)
