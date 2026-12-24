# Herdeiros de Deus (Vila Marieta) - feed cinematico com trechos da pregacao (audio do culto)
import subprocess,sys,math,re,numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFont,ImageFilter
S='/tmp/claude-0/s/952569266837/scratchpad'; SRC=S+'/vm2_dl/BM5B%s.MP4'; AUD=S+'/vm2_aud/culto.m4a'; FONT='/home/user/editor-sansao-pereira/assets/fonts/InstrumentSans.ttf'; OUT=sys.argv[1]
LIME=(200,242,10); W=(255,255,255); X=0.6
# trechos da pregacao (inicio, fim no audio do culto)
SEG=[(62.1,76.3),(404.6,419.9),(426.9,439.4),(571.5,586.0),(704.64,729.2),(737.5,747.9)]
# legendas: (inicio, fim no audio do culto, linha pequena, linha destaque)
CAP=[(63.2,68.6,"Deus deu aquilo que era","de mais precioso"),(69.8,71.4,"Ele não deu","anjo"),(72.5,74.2,"Ele não deu","profeta"),(74.4,76.2,"Ele deu","o próprio Filho"),
 (404.7,409.4,"amar é","você perdoar"),(410.1,414.0,"amar é","você se dar"),(414.8,417.5,"é não estar preocupado","em receber"),(417.5,419.8,"mas estar preocupado","em dar"),
 (427.0,430.5,"na hora certa,","se você se entregar"),(432.3,435.8,"você vai receber","o Espírito Santo"),(435.8,439.3,"você vai receber","a herança"),
 (571.6,574.1,"nós estamos","exatamente"),(574.1,576.2,"na","Fogueira Santa"),(576.2,579.0,"dos","Herdeiros de Deus"),(579.2,582.5,"para que você venha","tomar posse"),(582.5,585.9,"você precisa estar","bem com Deus"),
 (704.7,707.7,"Ele quer te encher","de certeza"),(707.8,710.0,"de que Ele está","contigo"),(710.1,713.1,"","de segurança"),(713.2,716.3,"Ele quer","te levantar"),(716.4,719.0,"Ele quer","te libertar"),(720.7,724.2,"de si mesmo,","de você mesmo"),
 (724.3,726.3,"mas depende","de você"),(726.3,729.1,"se entregar","completamente para Ele"),(737.6,743.2,"Ele quer que você venha","tomar posse"),(744.9,747.8,"da herança que Ele tem","para você")]
# planos (clipe, inicio na fonte) - camera lenta 50%
SH=[('0794',0.1),('0588',12.0),('0588',15.5),('0573',5.0),('0455',0.3),('0456',0.3),('0458',0.5),('0457',0.3),('0452',0.3),('0588',19.5),('0401',0.3),('0402',0.5),('0382',1.0),
    ('0805',0.3),('0792',4.0),('0755',0.5),('0268',0.5),('0592',0.5),('0267',0.5),('0649',0.5),('0597',1.5),('0598',1.0),('0648',0.3),('0691',0.5),('0599',4.5),('0600',0.3),('0650',11.0),('0805',5.9)]
def font(sz,w):
    f=ImageFont.truetype(FONT,sz); f.set_variation_by_name(w); return f
def shadow(im,blur,k):
    sh=Image.new('RGBA',im.size,(0,0,0,0)); sh.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(blur)).point(lambda v:min(255,int(v*k)))); return Image.alpha_composite(sh,im)
def card(lines,y):
    im=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(im)
    for txt,sz,w,col,adv in lines:
        y+=adv
        if txt: d.text((540,y),txt,font=font(sz,w),fill=col+(255,),anchor='ms')
    return shadow(im,14,0.9)
# ---------- audio: ajusta cortes ao vale de energia, nivela cada trecho ----------
a,sr=sf.read(S+'/edicao/audio/culto.wav',dtype='float32'); h=int(sr*0.02)
db=20*np.log10(np.array([np.sqrt((a[i:i+h]**2).mean()) for i in range(0,len(a)-h,h)])+1e-6)
def snap(t,w=0.25):
    lo=int((t-w)/0.02); hi=int((t+w)/0.02); return (lo+int(np.argmin(db[lo:hi])))*0.02
SEG=[(snap(x),snap(y)) for x,y in SEG]; print('seg',[(round(x,2),round(y,2)) for x,y in SEG])
off=[0.0]
for x,y in SEG: off.append(off[-1]+(y-x))
T=off[-1]+0.5; N=len(SH); D=(T+(N-1)*X)/N; print('total',round(T,2),'plano',round(D,2))
def tmap(t):
    for (x,y),o in zip(SEG,off):
        if x-0.3<=t<=y+0.3: return o+min(max(t,x),y)-x
if 'audio' in sys.argv or 'all' in sys.argv:
    PRE="highpass=f=90,afftdn=nf=-28,aresample=48000,aformat=channel_layouts=stereo"
    ch='';args=[]
    for i,(x,y) in enumerate(SEG):
        r=subprocess.run(['ffmpeg','-nostdin','-ss',f'{x:.3f}','-t',f'{y-x:.3f}','-i',AUD,'-af',PRE+',ebur128','-f','null','-'],capture_output=True,text=True).stderr
        I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1]); g=-16-I; print('trecho',i,'I',I,'ganho',round(g,1))
        args+=['-ss',f'{x:.3f}','-t',f'{y-x:.3f}','-i',AUD]
        ch+=f"[{i}:a]{PRE},volume={g:.1f}dB,afade=t=in:d=0.08,afade=t=out:st={y-x-0.12:.3f}:d=0.12,asetpts=PTS-STARTPTS[a{i}];"
    ch+=''.join(f'[a{i}]' for i in range(len(SEG)))+f"concat=n={len(SEG)}:v=0:a=1,apad=pad_dur=0.5,alimiter=limit=0.84:level=false[a]"
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y']+args+['-filter_complex',ch,'-map','[a]','-c:a','pcm_s16le','vm3/fala.wav'],check=True)
if 'prep' in sys.argv or 'all' in sys.argv:
    for i,(n,ss) in enumerate(SH):
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(ss),'-t',f'{D/2+0.1:.3f}','-i',SRC%n,'-an','-vf',f"setpts=2*PTS,fps=30,scale=2160:3840:flags=lanczos,zoompan=z='1+0.09*on/{int(D*30)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,eq=contrast=1.09:saturation=1.04:gamma=0.97,colorbalance=rs=0.03:bs=-0.03:rh=0.02:bh=-0.02,vignette=PI/5,format=yuv420p",'-t',f'{D:.3f}','-c:v','libx264','-preset','fast','-crf','14',f'vm3/s{i:02d}.mp4'],check=True)
st=[i*(D-X) for i in range(N)]; mids=[s+X/2 for s in st[1:]]
p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','54x96','-r','30','-i','-','-vf','scale=1080:1920:flags=bicubic,gblur=sigma=40,format=yuv420p','-c:v','libx264','-preset','fast','-crf','12','vm3/leak.mp4'],stdin=subprocess.PIPE)
yy,xx=np.mgrid[0:96,0:54].astype(np.float32); col=np.array([255,214,160],np.float32)
for f in range(int(T*30)):
    t=f/30; fr=np.zeros((96,54),np.float32)
    for k,m in enumerate(mids):
        u=(t-m)/0.55
        if abs(u)<2.2:
            e=math.exp(-u*u); sgn=1 if k%2==0 else -1; cx=27+sgn*u*30; cy=30+(k%3)*18-u*6
            fr+=e*(0.7*np.exp(-(((xx-cx)/26)**2+((yy-cy)/38)**2))+0.10)
    if t<0.8: fr+=(1-t/0.8)**2*0.9
    p.stdin.write((np.clip(fr,0,1)[...,None]*col).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
cards=[(card([("Domingo dos",44,'SemiBold',W,0),("Herdeiros",104,'Bold',LIME,106),("de Deus",104,'Bold',LIME,100),("Universal Vila Marieta",40,'SemiBold',W,70)],560),0.3,3.4)]
for x,y,s,g in CAP: cards.append((card([(s,50,'SemiBold',W,0),(g,86,'Bold',LIME,88)],1380),tmap(x),tmap(y)))
args=[]; ch=''
for i in range(N): args+=['-i',f'vm3/s{i:02d}.mp4']
cur='0:v'
for i in range(1,N): ch+=f"[{cur}][{i}:v]xfade=transition=fade:duration={X}:offset={st[i]:.3f}[x{i}];"; cur=f'x{i}'
args+=['-i','vm3/leak.mp4']; ch+=f"[{cur}]format=gbrp[a];[{N}:v]format=gbrp[b];[a][b]blend=all_mode=screen,format=yuv420p[m0];"; cur='m0'
for j,(im,a0,b0) in enumerate(cards):
    im.save(f'vm3/card{j}.png'); args+=['-loop','1','-t',f'{T:.3f}','-i',f'vm3/card{j}.png']
    ch+=f"[{N+1+j}:v]format=rgba,fade=t=in:st={a0:.3f}:d=0.2:alpha=1,fade=t=out:st={b0-0.2:.3f}:d=0.2:alpha=1[c{j}];[{cur}][c{j}]overlay=0:0:enable='between(t,{a0:.3f},{b0:.3f})'[m{j+1}];"; cur=f'm{j+1}'
ch+=f"[{cur}]fade=t=in:d=0.5,fade=t=out:st={T-0.7:.3f}:d=0.7[v]"
args+=['-i','vm3/fala.wav']
subprocess.run(['ffmpeg','-nostdin','-v','error','-y']+args+['-filter_complex',ch,'-map','[v]','-map',f'{N+1+len(cards)}:a','-c:v','libx264','-preset','slow','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-t',f'{T:.3f}',OUT],check=True)
