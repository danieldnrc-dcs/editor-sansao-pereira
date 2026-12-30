# "Permanecer" v2 - 1 minuto, mais suave: planos de 2-3 batidas, trecho mais firme de cada clipe (perm_tools/estab.py),
# camera lenta leve nos clipes 60p, aproximacao lenta, transicao de luz so em alguns cortes, titulo mais baixo. Sem a Copa.
# Trilha: "Sacrificio" (Banda Universos) a partir do 2o refrao (120.72 s). Uso: permanecer2.py saida.mp4 [final]
import subprocess,sys,random,json,math,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont,ImageFilter
S='/tmp/claude-0/s/952569266837/scratchpad'; FONT='/home/user/editor-sansao-pereira/assets/fonts/InstrumentSans.ttf'; OUT=sys.argv[1]
LIME=(200,242,10); W=(255,255,255); MUS=S+'/perm_mus/sacrificio.mp3'; S0=120.72; SFIM=181.2; TAIL=0.9; XF=12  # quadros da fusao
P={'pn':S+'/perm_dl/%s','vm':S+'/vm2_dl/BM5B%s.MP4','vs':S+'/vs_dl/IMG_%s.MOV','v2':S+'/vs_dl2/IMG_%s.MOV','d2':S+'/drive2/IMG_%s.MOV','d3':S+'/drive3/IMG_%s.MOV','ea':S+'/ea_dl/IMG_%s.MOV','es':S+'/es_dl/IMG_%s.MOV','bf':S+'/bf2_dl/IMG_%s.MOV'}
EST={(r['k'],r['n'],r['ss']):r for r in json.load(open(S+'/perm4/estab.json'))}
Zt=dict(ay=0.0)  # aproxima ancorado no topo: desce o rosto para baixo do titulo
ABRE=('pn','BM5B6633.MP4',0.8,dict(z=1.22,ay=0.6,ax=0.55))
FECHA=('ph','14e6d101-cab8-4292-ad4e-7ab4a9a4ed83.jpg',0,dict(H=1920,x0=698,dy=190))
POOL=[('pn','BM5B6633.MP4',7.0,dict(z=1.22,ay=0.6,ax=0.55)),('pn','BM5B6580.MP4',21.0,dict(Zt,z=1.5,ax=.8)),('pn','BM5B7773.MP4',65.0,dict(Zt,z=1.12)),('pn','BM5B7773.MP4',79.0,dict(Zt,z=1.12)),
 ('pn','BM5B7773.MP4',97.0,dict(Zt,z=1.08)),('pn','BM5B7773.MP4',124.0,{}),
 ('pn','BM5B9707.MP4',3.0,{}),('pn','BM5B9707.MP4',17.0,{}),('pn','BM5B9707.MP4',27.0,{}),('pn','BM5B9707.MP4',31.0,{}),
 ('pn','IMG_2732.MOV',2.5,{}),('pn','IMG_2763.MOV',1.0,{}),('pn','IMG_2793.MOV',0.8,{}),('pn','IMG_2807.MOV',6.0,{}),('pn','IMG_2813.MOV',3.0,{}),('pn','IMG_2821.MOV',0.8,{}),
 ('pn','IMG_5795.MOV',0.8,dict(Zt,z=1.38,ax=.85)),('pn','IMG_9427.MOV',2.6,{}),('pn','IMG_9427.MOV',21.0,{}),('pn','IMG_9427.MOV',37.0,{}),
 ('ph','BM5B7633.jpg',0,dict(H=1920,x0=612,dy=190)),('ph','IMG_9978.JPG',0,dict(H=2112,x0=410,dy=240)),('ph','_M5B2422.JPG',0,dict(H=1920,x0=655,dy=290)),('ph','_M5B2595.JPG',0,dict(H=1920,x0=760,dy=210)),
 ('vm','0588',3.5,dict(Zt,z=1.12)),('vm','0755',1.2,dict(Zt,z=1.12)),('vm','0792',3.4,{}),
 ('ea','5976',7.4,{}),('ea','5980',6.6,dict(Zt,z=1.2)),('ea','5948',8.4,dict(Zt,z=1.2,ax=.3)),
 ('bf','4540',1.0,{}),('bf','4543',3.6,dict(Zt,z=1.2)),('bf','4542',6.4,dict(Zt,z=1.12)),
 ('vs','5820',3.6,dict(Zt,z=1.12)),('vs','5819',0.8,{}),('vs','5831',6.3,{}),('v2','5917',0.6,{}),('v2','5919',3.4,{}),('v2','5921',0.7,{}),
 ('v2','5852',3.4,{}),('v2','5863',0.8,{}),('v2','5874',0.8,{}),('d3','5140',39.5,dict(Zt,z=1.2)),('es','5987',0.8,{}),('es','5988',0.6,{}),
 ('v2','5891',3.6,dict(Zt,z=1.2)),('v2','5898',1.2,{})]
def grupo(s):
    if s[0] in('pn','ph'): return 'ph' if s[0]=='ph' else s[1][:8]
    return {'vs':'v','v2':'v'}.get(s[0],s[0])
random.seed(23); ordem=[]; resto=POOL[:]
while resto:
    c=[x for x in resto if not ordem or grupo(x)!=grupo(ordem[-1])] or resto
    x=random.choice(c); ordem.append(x); resto.remove(x)
SH=[ABRE]+ordem+[FECHA]; N=len(SH)
B=np.load(S+'/perm_mus/beats.npy'); B=B[(B>=S0-0.01)&(B<=SFIM+0.01)]-S0; NB=len(B)-1
# batidas por plano: abre 4, fecha 4, o resto alterna 3 e 2 ate fechar a conta
meio=NB-8; n=N-2; tres=meio-2*n; assert 0<=tres<=n,(meio,n)
nb=[3]*tres+[2]*(n-tres); random.seed(5); random.shuffle(nb); nb=[4]+nb+[4]
ib=np.cumsum([0]+nb); cortes=[float(B[i]) for i in ib]; T=cortes[-1]+TAIL
fr=[int(round(c*30)) for c in cortes]; fr[-1]=int(round(T*30)); NF=[fr[k+1]-fr[k] for k in range(N)]
# transicao de luz em ~1 a cada 4 cortes (corte k = entre plano k-1 e k)
FUS=set(range(4,N-1,4))|{N-1}
print('planos',N,'batidas',NB,'de 3:',tres,'total',round(T,2),'fusoes',sorted(FUS))
def font(sz,w):
    f=ImageFont.truetype(FONT,sz); f.set_variation_by_name(w); return f
def titulo():
    im=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.text((540,372),"Permanecer",font=font(96,'Bold'),fill=LIME+(255,),anchor='ms')
    d.text((540,430),"servindo a Deus é a maior vitória de 2026",font=font(40,'SemiBold'),fill=W+(255,),anchor='ms')
    sh=Image.new('RGBA',im.size,(0,0,0,0)); sh.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(14)).point(lambda v:min(255,int(v*1.1))))
    g=Image.new('RGBA',(1080,1920),(0,0,0,0)); px=g.load()
    for y in range(0,760):
        a=int(120*math.exp(-((y-350)/230)**2))
        for x in range(1080): px[x,y]=(0,0,0,a)
    return Image.alpha_composite(Image.alpha_composite(g,sh),im)
titulo().save('perm5/titulo.png')
def foto(n,o,out):
    im=Image.open(P['pn']%n).convert('RGB'); H=o['H']; w=int(im.width*H/im.height); im=im.resize((w,H),Image.LANCZOS).crop((o['x0'],0,o['x0']+1080,H))
    dy=o.get('dy',0); cv=Image.new('RGB',(1080,1920)); cv.paste(im,(0,dy))
    if dy:
        top=im.crop((0,0,1080,60)).resize((1080,dy+80)).filter(ImageFilter.GaussianBlur(40)); m=Image.new('L',(1080,dy+80),255); md=ImageDraw.Draw(m)
        for y in range(80): md.line([0,dy+y,1080,dy+y],fill=int(255*(1-y/80)))
        cv.paste(top,(0,0),m)
    cv.save(out,quality=95)
GR="eq=contrast=1.05:saturation=1.08,unsharp=5:5:0.3,format=yuv420p"
def seg(i):
    k,n,ss,o=SH[i]; pre=XF//2 if i in FUS else 0; pos=XF//2 if (i+1) in FUS else 0; nf=NF[i]+pre+pos; d=nf/30; out=f'perm5/s{i:02d}.mp4'
    zz=f"(1+0.04*n/{nf})"
    if k=='ph':
        foto(n,o,f'perm5/f{i:02d}.jpg'); a=['-loop','1','-framerate','30','-t',f'{d+0.3:.3f}','-i',f'perm5/f{i:02d}.jpg']; pref=''; W0,H0=1080,1920; ax=0.5; ay=0.5
    else:
        r=EST[(k,n,ss)]; sp=0.625 if r['f60'] else 1.0; t0=max(0,min(r['best']-pre/30*sp, r['du']-d*sp-0.05))
        a=['-ss',f'{t0:.3f}','-t',f'{d*sp+0.5:.3f}','-i',P[k]%n]; pref=(f"setpts={1/sp:.3f}*PTS," if sp!=1 else '')+'fps=30,'
        z=o.get('z',1.0); ax=o.get('ax',0.5); ay=o.get('ay',0.5); W0=int(1080*z/2)*2; H0=int(1920*z/2)*2
    base=f"scale={W0}:{H0}:force_original_aspect_ratio=increase:flags=lanczos,crop={W0}:{H0}," if k!='ph' else ''
    vf=(pref+base+f"scale=w='trunc({W0}*{zz}/2)*2':h='trunc({H0}*{zz}/2)*2':eval=frame:flags=bicubic,crop=1080:1920:x='(iw-1080)*{ax}':y='(ih-1920)*{ay}',setsar=1,{GR},trim=end_frame={nf},setpts=PTS-STARTPTS")
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y']+a+['-an','-vf',vf,'-r','30','-c:v','libx264','-preset','veryfast','-crf','12','-g','15',out],check=True)
    q=subprocess.run(['ffprobe','-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=nb_read_frames','-of','csv=p=0',out],capture_output=True,text=True).stdout.strip()
    assert int(q)==nf,(i,SH[i][:3],q,nf)
if len(sys.argv)>3:
    for i in range(N):
        if SH[i][1] in sys.argv[3].split(','): seg(i); print('refeito',i,SH[i][:3])
elif len(sys.argv)<3 or sys.argv[2]!='final':
    with ThreadPoolExecutor(5) as e: list(e.map(seg,range(N)))
open('perm5/cortes.txt','w').write(' '.join(str(x) for x in fr))
# luz: clarao quente passando no meio de cada fusao
mids=[fr[k]/30 for k in sorted(FUS)]
p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','54x96','-r','30','-i','-','-vf','scale=1080:1920:flags=bicubic,gblur=sigma=40,format=yuv420p','-c:v','libx264','-preset','fast','-crf','14','perm5/leak.mp4'],stdin=subprocess.PIPE)
yy,xx=np.mgrid[0:96,0:54].astype(np.float32); col=np.array([255,214,160],np.float32)
for f in range(fr[-1]):
    t=f/30; im=np.zeros((96,54),np.float32)
    for k,m in enumerate(mids):
        u=(t-m)/0.30
        if abs(u)<2.2:
            e=math.exp(-u*u); sg=1 if k%2==0 else -1; cx=27+sg*u*30; cy=34+(k%3)*18-u*6
            im+=e*(0.75*np.exp(-(((xx-cx)/26)**2+((yy-cy)/38)**2))+0.10)
    p.stdin.write(np.clip(im[...,None]*col,0,255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
# blocos unidos por corte seco; entre blocos, fusao
args=[]; 
for i in range(N): args+=['-i',f'perm5/s{i:02d}.mp4']
blocos=[]; cur=[0]
for i in range(1,N):
    if i in FUS: blocos.append(cur); cur=[i]
    else: cur.append(i)
blocos.append(cur); ch=''
for b,bl in enumerate(blocos):
    if len(bl)==1: ch+=f"[{bl[0]}:v]settb=AVTB,fps=30,format=yuv420p[b{b}];"
    else: ch+=''.join(f'[{i}:v]' for i in bl)+f"concat=n={len(bl)}:v=1:a=0,settb=AVTB,fps=30,format=yuv420p[b{b}];"
prev='b0'; acc=sum(NF[i] for i in blocos[0])+XF//2     # quadros do bloco 0 (com a sobra da fusao)
for b in range(1,len(blocos)):
    off=(acc-XF)/30; ch+=f"[{prev}][b{b}]xfade=transition=fade:duration={XF/30:.4f}:offset={off:.4f}[x{b}];"; prev=f'x{b}'
    acc+=sum(NF[i] for i in blocos[b])+ (XF if b<len(blocos)-1 else XF//2) - XF
af0=f"atrim={S0}:{S0+T:.3f},asetpts=PTS-STARTPTS"
r=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-i',MUS,'-af',af0+',ebur128','-f','null','-'],capture_output=True,text=True).stderr
I=float([l for l in r.splitlines() if l.strip().startswith('I:')][-1].split()[1]); g=-14-I; print('trilha I',I,'ganho',round(g,1))
ch+=(f"[{prev}]format=gbrp[va];[{N}:v]settb=AVTB,fps=30,format=gbrp[vb];[va][vb]blend=all_mode=screen,format=yuv420p[m];[{N+1}:v]format=rgba,fade=t=in:st=0:d=0.4:alpha=1[t];"
     f"[m][t]overlay=0:0:shortest=1,fade=t=out:st={T-0.7:.3f}:d=0.7[v];[{N+2}:a]{af0},volume={g:.2f}dB,afade=t=in:d=0.12,afade=t=out:st={T-1.8:.3f}:d=1.8,alimiter=limit=0.89:level=false[a]")
subprocess.run(['ffmpeg','-nostdin','-v','error','-y']+args+['-i','perm5/leak.mp4','-loop','1','-i','perm5/titulo.png','-i',MUS,'-filter_complex',ch,
  '-map','[v]','-map','[a]','-t',f'{T:.3f}','-r','30','-c:v','libx264','-preset','slow','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',OUT],check=True)
