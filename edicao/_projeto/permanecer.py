# "Permanecer" v1 - montagem aleatoria e rapida dele servindo ao longo do ano, um corte por batida
# Trilha: "Sacrificio" (Banda Universos), 2o refrao "O que eu tenho eu dou..." (120.72s da faixa) + trecho forte
# Titulo fixo em 2 linhas no topo. Uso: permanecer.py saida.mp4 [final]
import subprocess,sys,random,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont,ImageFilter
S='/tmp/claude-0/s/952569266837/scratchpad'; FONT='/home/user/editor-sansao-pereira/assets/fonts/InstrumentSans.ttf'; OUT=sys.argv[1]
LIME=(200,242,10); W=(255,255,255); MUS=S+'/perm_mus/sacrificio.mp3'; S0=120.72; SFIM=166.00; TAIL=0.5
P={'pn':S+'/perm_dl/%s','vm':S+'/vm2_dl/BM5B%s.MP4','vs':S+'/vs_dl/IMG_%s.MOV','v2':S+'/vs_dl2/IMG_%s.MOV','dr':S+'/drive/IMG_%s.MOV','d2':S+'/drive2/IMG_%s.MOV','d3':S+'/drive3/IMG_%s.MOV',
   'ea':S+'/ea_dl/IMG_%s.MOV','es':S+'/es_dl/IMG_%s.MOV','bf':S+'/bf2_dl/IMG_%s.MOV'}
Z6=dict(z=1.5,ay=0.0)   # BM5B6580: ele pequeno no alto do quadro -> aproxima e desce o rosto, para o titulo nao cobrir
ABRE=('pn','BM5B6633.MP4',0.8,{}); FECHA=('ph','14e6d101-cab8-4292-ad4e-7ab4a9a4ed83.jpg',0,dict(H=1920,x0=698))
POOL=[# ---- pasta "permanecer" (igreja, altar, esposa, EVG, outras camisas, fotos)
 ('pn','BM5B6633.MP4',7.0,{}),('pn','BM5B6580.MP4',3.0,dict(Z6,ax=.85)),('pn','BM5B6580.MP4',13.0,dict(Z6,ax=.62)),('pn','BM5B6580.MP4',17.0,dict(Z6,ax=.62)),
 ('pn','BM5B7773.MP4',79.0,{}),('pn','BM5B7773.MP4',97.0,{}),('pn','IMG_9427.MOV',43.0,{}),('pn','BM5B6580.MP4',21.0,dict(Z6,ax=.62)),('pn','BM5B7773.MP4',61.0,{}),('pn','BM5B7773.MP4',65.0,{}),
 ('pn','BM5B7773.MP4',88.0,{}),('pn','BM5B7773.MP4',106.0,{}),('pn','BM5B7773.MP4',124.0,{}),
 ('pn','BM5B9707.MP4',3.0,{}),('pn','BM5B9707.MP4',9.0,{}),('pn','BM5B9707.MP4',17.0,{}),('pn','BM5B9707.MP4',23.0,{}),('pn','BM5B9707.MP4',27.0,{}),('pn','BM5B9707.MP4',31.0,{}),('pn','BM5B9707.MP4',35.0,{}),('pn','BM5B9707.MP4',38.6,{}),
 ('pn','IMG_2732.MOV',2.5,{}),('pn','IMG_2732.MOV',4.6,{}),('pn','IMG_2763.MOV',1.0,{}),('pn','IMG_2793.MOV',0.8,{}),('pn','IMG_2793.MOV',3.0,{}),('pn','IMG_2797.MOV',1.0,{}),
 ('pn','IMG_2807.MOV',0.8,{}),('pn','IMG_2807.MOV',3.4,{}),('pn','IMG_2807.MOV',6.0,{}),('pn','IMG_2813.MOV',0.8,{}),('pn','IMG_2813.MOV',3.0,{}),('pn','IMG_2821.MOV',0.8,{}),('pn','IMG_2821.MOV',3.0,{}),
 ('pn','IMG_5749.MOV',0.5,{}),('pn','IMG_5795.MOV',0.8,dict(z=1.2,ay=0.0)),
 ('pn','IMG_9427.MOV',2.6,{}),('pn','IMG_9427.MOV',5.0,{}),('pn','IMG_9427.MOV',11.0,{}),('pn','IMG_9427.MOV',21.0,{}),('pn','IMG_9427.MOV',37.0,{}),
 ('ph','BM5B7633.jpg',0,dict(H=1920,x0=612)),('ph','IMG_9978.JPG',0,dict(H=2112,x0=410)),('ph','_M5B2422.JPG',0,dict(H=1920,x0=655)),('ph','_M5B2595.JPG',0,dict(H=1920,x0=760)),
 # ---- Drive: Herdeiros (igreja), Encontro da Amizade, esposa, Virada Solidaria, Copa, Saude
 ('vm','0592',0.8,{}),('vm','0588',3.5,{}),('vm','0755',1.2,{}),('vm','0805',3.6,{}),('vm','0573',9.4,{}),('vm','0792',3.4,{}),('vm','0594',0.8,{}),('vm','0805',5.6,{}),
 ('ea','5976',7.4,{}),('ea','5980',6.6,{}),('ea','5946',7.6,{}),('ea','5948',8.4,{}),('ea','5981',5.6,{}),('ea','5973',6.2,{}),('ea','5931',43.5,{}),('ea','5974',11.4,{}),
 ('bf','4540',1.0,{}),('bf','4538',0.8,{}),('bf','4543',3.6,{}),('bf','4542',6.4,{}),('v2','5866',0.8,{}),('vs','5800',2.6,{}),
 ('vs','5819',0.8,{}),('vs','5823',5.3,{}),('vs','5827',2.6,{}),('vs','5820',3.6,{}),('vs','5831',6.3,{}),
 ('v2','5917',0.6,{}),('v2','5919',3.4,{}),('v2','5921',0.7,{}),('v2','5923',2.6,{}),
 ('vs','5806',0.6,{}),('vs','5834',3.4,{}),('v2','5852',3.4,{}),('v2','5874',0.8,{}),('v2','5863',0.8,{}),
 ('dr','5044',3.4,{}),('dr','5048',5.3,{}),('dr','5050',5.4,{}),('dr','5057',6.4,{}),('dr','5066',3.4,{}),('dr','5078',7.8,{}),('d2','5089',0.6,{}),('d3','5140',39.5,{}),
 ('es','5987',0.8,{}),('es','6003',23.0,{}),('es','6012',0.8,{}),('es','5988',0.6,{}),
 ('v2','5891',3.6,{}),('v2','5898',1.2,{}),('v2','5901',0.8,{})]
def grupo(s):
    if s[0] in('pn','ph'): return s[1][:8]
    return {'vs':'v','v2':'v'}.get(s[0],s[0]+s[1] if s[0] in('dr','d2','d3') else s[0])
random.seed(11); ordem=[]; resto=POOL[:]
while resto:
    c=[x for x in resto if not ordem or grupo(x)!=grupo(ordem[-1])] or resto
    x=random.choice(c); ordem.append(x); resto.remove(x)
# grade de batidas (librosa) -> quadros a 30 fps
B=np.load(S+'/perm_mus/beats.npy'); B=B[(B>=S0-0.01)&(B<=SFIM+0.01)]-S0; NB=len(B)-1
livres=NB-2-3; extra=len(ordem)-livres; assert extra>=0,(len(ordem),livres)
# 'extra' batidas viram duas meias-batidas (rajadas), todas no trecho forte (ultimo terco)
ini=2+int(livres*0.62); meias=set(range(ini,ini+extra*3,3)[:extra]) if extra else set()
assert not meias or max(meias)<NB-3
cortes=[0.0]; i=2; cortes.append(B[2])
while i<NB-3:
    if i in meias: cortes+= [ (B[i]+B[i+1])/2, B[i+1] ]
    else: cortes.append(B[i+1])
    i+=1
T=B[-1]+TAIL; cortes.append(T)
fr=[int(round(c*30)) for c in cortes]
SH=[ABRE]+ordem+[FECHA]; assert len(SH)==len(fr)-1,(len(SH),len(fr)-1)
NF=[fr[k+1]-fr[k] for k in range(len(SH))]; print('planos',len(SH),'batidas',NB,'meias',len(meias)*2,'total',round(T,2),'menor plano',min(NF),'quadros')
def font(sz,w):
    f=ImageFont.truetype(FONT,sz); f.set_variation_by_name(w); return f
def titulo():
    im=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.text((540,216),"Permanecer",font=font(92,'Bold'),fill=LIME+(255,),anchor='ms')
    d.text((540,270),"servindo a Deus é a maior vitória de 2026",font=font(38,'SemiBold'),fill=W+(255,),anchor='ms')
    sh=Image.new('RGBA',im.size,(0,0,0,0)); sh.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(13)).point(lambda v:min(255,int(v*1.0))))
    g=Image.new('RGBA',(1080,1920),(0,0,0,0)); px=g.load()
    for y in range(0,520):
        a=int(125*(1-y/520)**1.4)
        for x in range(1080): px[x,y]=(0,0,0,a)
    return Image.alpha_composite(Image.alpha_composite(g,sh),im)
titulo().save('perm3/titulo.png')
GR="eq=contrast=1.05:saturation=1.08,unsharp=5:5:0.3,format=yuv420p"
def seg(i):
    k,n,ss,o=SH[i]; nf=NF[i]; d=nf/30; out=f'perm3/s{i:03d}.mp4'
    if k=='ph':
        H=o.get('H',1920); x0=o.get('x0',0)
        a=['-loop','1','-framerate','30','-t',f'{d+0.3:.3f}','-i',P['pn']%n]
        vf=f"scale=-2:{H}:flags=lanczos,crop=1080:1920:x='{x0}+24*t/{max(d,0.1):.3f}':y=0,setsar=1,{GR},trim=end_frame={nf},setpts=PTS-STARTPTS"
    else:
        z=o.get('z',1.0); ax=o.get('ax',0.5); ay=o.get('ay',0.5)
        a=['-ss',f'{ss:.3f}','-t',f'{d+0.4:.3f}','-i',P[k]%n]
        vf=(f"fps=30,scale={int(1080*z/2)*2}:{int(1920*z/2)*2}:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920:x='(iw-1080)*{ax}':y='(ih-1920)*{ay}',setsar=1,{GR},trim=end_frame={nf},setpts=PTS-STARTPTS")
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y']+a+['-an','-vf',vf,'-r','30','-c:v','libx264','-preset','veryfast','-crf','12','-g','10',out],check=True)
if len(sys.argv)<3 or sys.argv[2]!='final':
    with ThreadPoolExecutor(5) as e: list(e.map(seg,range(len(SH))))
open('perm3/lista.txt','w').write(''.join(f"file 's{i:03d}.mp4'\n" for i in range(len(SH))))
open('perm3/cortes.txt','w').write(' '.join(str(x) for x in fr))
# trilha: mede o trecho e leva a -14 LUFS
af0=f"atrim={S0}:{S0+T:.3f},asetpts=PTS-STARTPTS"
r=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-i',MUS,'-af',af0+',ebur128','-f','null','-'],capture_output=True,text=True).stderr
I=float([l for l in r.splitlines() if l.strip().startswith('I:')][-1].split()[1]); g=-14-I; print('trilha I',I,'ganho',round(g,1))
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i','perm3/lista.txt','-loop','1','-i','perm3/titulo.png','-i',MUS,
  '-filter_complex',f"[1:v]format=rgba,fade=t=in:st=0:d=0.3:alpha=1[t];[0:v][t]overlay=0:0:shortest=1,fade=t=out:st={T-0.45:.3f}:d=0.45[v];"
   f"[2:a]{af0},volume={g:.2f}dB,afade=t=in:d=0.12,afade=t=out:st={T-1.3:.3f}:d=1.3,alimiter=limit=0.89:level=false[a]",
  '-map','[v]','-map','[a]','-t',f'{T:.3f}','-c:v','libx264','-preset','slow','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',OUT],check=True)
