import subprocess,sys,math,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
S='/tmp/claude-0/s/952569266837/scratchpad'; SRC=S+'/vm2_dl/BM5B%s.MP4'; FONT='/home/user/editor-sansao-pereira/assets/fonts/InstrumentSans.ttf'; OUT=sys.argv[1]
LIME=(200,242,10); X=0.6; D=3.2
# (clipe, inicio na fonte, duracao na saida) - tudo em camera lenta 50% (fonte 60 fps)
SH=[('0794',0.1,4.2),('0805',0.3,D),('0264',0.3,D),('0263',0.3,D),('0267',0.5,D),('0268',0.5,D),('0573',0.3,D),('0458',0.5,D),('0455',0.3,D),('0588',8.0,D),
    ('0402',0.5,D),('0383',0.5,D),('0382',1.0,D),('0592',0.5,D),('0649',0.5,D),('0597',1.5,D),('0598',1.0,D),('0648',0.3,D),('0650',11.0,D),('0755',0.5,D),('0792',4.0,D),('0805',5.9,4.2)]
def font(sz,w):
    f=ImageFont.truetype(FONT,sz); f.set_variation_by_name(w); return f
def shadow(im,blur,k):
    sh=Image.new('RGBA',im.size,(0,0,0,0)); sh.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(blur)).point(lambda v:min(255,int(v*k)))); return Image.alpha_composite(sh,im)
def card(lines,y,x=540,anchor='ms'):
    im=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(im)
    for txt,sz,w,col,adv in lines: y+=adv; d.text((x,y),txt,font=font(sz,w),fill=col+(255,),anchor=anchor)
    return shadow(im,14,0.8)
W=(255,255,255)
def lower():
    im=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((90,1408,98,1516),4,fill=LIME+(255,))
    d.text((124,1446),"Bispo",font=font(44,'SemiBold'),fill=W+(255,),anchor='ls'); d.text((122,1512),"Sansão Pereira",font=font(72,'Bold'),fill=W+(255,),anchor='ls')
    return shadow(im,14,0.8)
if 'prep' in sys.argv:
    for i,(n,ss,d) in enumerate(SH):
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(ss),'-t',f'{d/2+0.1:.3f}','-i',SRC%n,'-an','-vf',f"setpts=2*PTS,fps=30,scale=2160:3840:flags=lanczos,zoompan=z='1+0.09*on/{int(d*30)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,eq=contrast=1.06:saturation=1.08,format=yuv420p",'-t',f'{d:.3f}','-c:v','libx264','-preset','fast','-crf','14',f'vm2/s{i:02d}.mp4'],check=True)
# tempos de transicao
st=[0.0]
for n,ss,d in SH[:-1]: st.append(st[-1]+d-X)
T=st[-1]+SH[-1][2]; mids=[s+X/2 for s in st[1:]]; print('total',T)
# vazamento de luz: mancha quente que cruza o quadro em cada transicao
p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','54x96','-r','30','-i','-','-vf','scale=1080:1920:flags=bicubic,gblur=sigma=40,format=yuv420p','-c:v','libx264','-preset','fast','-crf','12','vm2/leak.mp4'],stdin=subprocess.PIPE)
yy,xx=np.mgrid[0:96,0:54].astype(np.float32); col=np.array([255,214,160],np.float32)
for f in range(int(T*30)):
    t=f/30; fr=np.zeros((96,54),np.float32)
    for k,m in enumerate(mids):
        u=(t-m)/0.55
        if abs(u)<2.2:
            e=math.exp(-u*u); sgn=1 if k%2==0 else -1; cx=27+sgn*u*30; cy=30+(k%3)*18-u*6
            fr+=e*(0.85*np.exp(-(((xx-cx)/26)**2+((yy-cy)/38)**2))+0.12)
    if t<0.8: fr+=(1-t/0.8)**2*0.9
    if t>T-0.9: fr*=1
    p.stdin.write((np.clip(fr,0,1)[...,None]*col).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
cards=[(card([("Domingo dos",44,'SemiBold',W,0),("Herdeiros",104,'Bold',LIME,106),("de Deus",104,'Bold',LIME,100),("Universal Vila Marieta",40,'SemiBold',W,70)],840),0.5,3.9,'t'),
       (card([("Universal",58,'SemiBold',W,0),("Vila Marieta",120,'Bold',LIME,120)],1330),st[-1]+0.9,T,'e')]
args=[]; ch=''
for i in range(len(SH)): args+=['-i',f'vm2/s{i:02d}.mp4']
cur='0:v'
for i in range(1,len(SH)): ch+=f"[{cur}][{i}:v]xfade=transition=fade:duration={X}:offset={st[i]:.3f}[x{i}];"; cur=f'x{i}'
n=len(SH); args+=['-i','vm2/leak.mp4']; ch+=f"[{cur}]format=gbrp[a];[{n}:v]format=gbrp[b];[a][b]blend=all_mode=screen,format=yuv420p[m0];"; cur='m0'
for j,(im,a,b,tag) in enumerate(cards):
    im.save(f'vm2/card{j}.png'); args+=['-loop','1','-t',f'{T:.3f}','-i',f'vm2/card{j}.png']
    fo='' if tag=='e' else f",fade=t=out:st={b-0.5:.3f}:d=0.5:alpha=1"
    ch+=f"[{n+1+j}:v]format=rgba,fade=t=in:st={a:.3f}:d=0.6:alpha=1{fo}[c{j}];[{cur}][c{j}]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})'[m{j+1}];"; cur=f'm{j+1}'
ch+=f"[{cur}]fade=t=out:st={T-0.7:.3f}:d=0.7[v]"
args+=['-f','lavfi','-t',f'{T:.3f}','-i','anullsrc=r=48000:cl=stereo']
subprocess.run(['ffmpeg','-nostdin','-v','error','-y']+args+['-filter_complex',ch,'-map','[v]','-map',f'{n+1+len(cards)}:a','-c:v','libx264','-preset','slow','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart','-t',f'{T:.3f}',OUT],check=True)
