import json,subprocess,os,math
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
SRC='/tmp/claude-0/s/952569266837/scratchpad/ev_dl/ev.mov'; FONT='/home/user/editor-sansao-pereira/assets/fonts/InstrumentSans.ttf'
OUT=__import__('sys').argv[1]
M=json.load(open('ev_keep.json')); M[-1][1]=51.8; M[0][0]=1.0
LIME=(200,242,10)
cas=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
cap=cv2.VideoCapture(SRC)
def face(t):
    cap.set(cv2.CAP_PROP_POS_MSEC,t*1000); ok,fr=cap.read()
    if not ok: return None
    g=cv2.cvtColor(cv2.resize(fr,(960,540)),cv2.COLOR_BGR2GRAY); fs=cas.detectMultiScale(g,1.1,5,minSize=(50,50))
    if not len(fs): return None
    x,y,w,h=max(fs,key=lambda f:f[2]*f[3]); return (x+w/2)*2,(y+h)*2,h*2
def run(a): subprocess.run(['ffmpeg','-nostdin','-v','error','-y']+a,check=True)
# 1) trechos com zoom alternado centrado no rosto
t=0; segs=[]; L=open('evh/list.txt','w')
for i,(a,b) in enumerate(M):
    fs=[f for f in (face(a+(b-a)*k/4) for k in (1,2,3)) if f]
    fx=np.median([f[0] for f in fs]) if fs else 960; fy=np.median([f[1] for f in fs]) if fs else 400; fh=np.median([f[2] for f in fs]) if fs else 200
    z=1.0 if i%2==0 else 1.10
    cw,ch=1920/z,1080/z; cx=min(max(fx-cw/2,0),1920-cw); cy=min(max(fy-0.45*ch,0),1080-ch)
    o=f'evh/{i:02d}.mov'; d=b-a
    if not os.path.exists(o): run(['-ss',f'{a:.3f}','-t',f'{d:.3f}','-i',SRC,'-vf',f'crop={cw:.0f}:{ch:.0f}:{cx:.0f}:{cy:.0f},scale=1920:1080:flags=lanczos,fps=30,eq=contrast=1.05:saturation=1.08,unsharp=5:5:0.4,setsar=1,format=yuv422p10le',
         '-af',f'aresample=48000,afade=t=in:d=0.015,afade=t=out:st={d-0.02:.3f}:d=0.02','-ac','2','-c:v','prores_ks','-profile:v','2','-c:a','pcm_s16le',o])
    real=float(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=duration','-of','csv=p=0',o],capture_output=True,text=True).stdout)
    # pescoço na saída
    neck=((fy-cy)*z+0.42*fh*z) if fs else 600
    segs.append((a,b,t,real,neck)); L.write(f"file '{os.path.abspath(o)}'\n"); t+=real
L.close(); os.path.exists('evh/corte.mov') or run(['-f','concat','-safe','0','-i','evh/list.txt','-c','copy','evh/corte.mov'])
TOT=t
def nt(x):  # tempo original -> tempo novo
    for a,b,s,r,_ in segs:
        if a-0.05<=x<=b+0.05: return s+min(max(x-a,0),r)
    best=min(segs,key=lambda g:min(abs(x-g[0]),abs(x-g[1]))); return best[2] if x<best[0] else best[2]+best[3]
def neck_at(x):
    for a,b,s,r,n in segs:
        if a-0.05<=x<=b+0.05: return n
    return 620
def font(sz,w):
    f=ImageFont.truetype(FONT,sz)
    try: f.set_variation_by_name(w)
    except Exception: pass
    return f
ST={'s':(font(46,'SemiBold'),(255,255,255)),'g':(font(68,'Bold'),LIME),'m':(font(60,'SemiBold'),(255,255,255)),'o':(font(96,'Bold'),LIME),'x':(font(36,'Medium'),(225,230,235))}
def card(lines,x,y,align):
    im=Image.new('RGBA',(1920,1080),(0,0,0,0)); d=ImageDraw.Draw(im); hs=[]
    for k,s in lines:
        f=ST[k][0]; b=d.textbbox((0,0),s,font=f); hs.append(b[3]-b[1]+ (14 if k in 'sm' else 10))
    yy=y-sum(hs)/2
    for (k,s),hh in zip(lines,hs):
        f,c=ST[k]; anc='ma' if align=='c' else 'la'
        d.text((x,yy),s,font=f,fill=c+(255,),anchor=anc); yy+=hh
    sh=Image.new('RGBA',im.size,(0,0,0,0)); sh.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(10)).point(lambda v:min(255,int(v*0.85))))
    out=Image.alpha_composite(sh,im); return out
C=lambda a,b,s,g:(a,b,[('s',s),('g',g)])
CAPS=[C(1.11,3.85,"olá, Deus ilumine e","abençoe a todos vocês"),C(3.85,5.46,"parabéns","a vocês"),C(5.85,8.08,"jovens que estão","fazendo 15 anos"),
 C(8.46,11.2,"também quero aqui cumprimentar","todos os familiares"),C(11.2,13.33,"pais, mães,","irmãos"),C(13.73,15.05,"filhos,","enfim"),
 C(15.28,17.49,"todos aqueles que","fazem parte dessa"),C(18.01,20.81,"inclusive, a","associação beneficente"),C(21.07,22.84,"de leste a oeste","de São Paulo"),
 C(23.37,26.9,"queria muito","estar presente"),C(26.9,28.18,"mas eu tive","aqui a CPI"),C(28.46,30.67,"diversos outros compromissos,","não foi possível"),
 C(31.0,34.26,"mas recebam o meu abraço,","recebam o meu respeito"),C(34.71,37.52,"conte sempre com seu amigo,","o vereador Sansão Pereira"),
 C(37.78,39.77,"um abraço para todos,","um abraço para você, Alex"),C(40.23,41.79,"para todos aí","que estão"),C(42.06,45.56,"participando, contribuindo,","colaborando"),
 C(46.30,48.0,"com esse evento","maravilhoso"),C(48.0,50.36,"conte sempre com esse vereador","Sansão Pereira"),C(51.0,51.8,"um","abraço!")]
TIT=[(0.15,nt(8.08)-0.1,[('s','parabéns aos'),('o','jovens de'),('o','15 anos')]),
     (nt(48.0),TOT-0.1,[('s','conte sempre com o'),('o','vereador'),('o','Sansão Pereira')])]
inputs=[]; flt=[]; k=0
for a,b,ln in CAPS:
    A,B=nt(a),nt(b); y=min(max(neck_at((a+b)/2)+70,520),900)
    p=f'evh/cap{k:02d}.png'; card(ln,960,y,'c').save(p); inputs.append((p,A,B)); k+=1
for a,b,ln in TIT:
    p=f'evh/tit{k:02d}.png'; card(ln,90,290,'l').save(p); inputs.append((p,a,b)); k+=1
args=['-i','evh/corte.mov']; chain='[0:v]null[v0]'; cur='v0'
for j,(p,A,B) in enumerate(inputs):
    args+=['-loop','1','-t',f'{TOT:.3f}','-i',p]
    chain+=f';[{j+1}:v]format=rgba,fade=t=in:st={A:.3f}:d=0.12:alpha=1,fade=t=out:st={max(A,B-0.12):.3f}:d=0.12:alpha=1[o{j}];[{cur}][o{j}]overlay=0:0:enable=\'between(t,{A:.3f},{B:.3f})\'[v{j+1}]'; cur=f'v{j+1}'
run(args+['-filter_complex',chain,'-map',f'[{cur}]','-map','0:a','-af','loudnorm=I=-15:TP=-1.5','-c:v','libx264','-preset','slow','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-t',f'{TOT:.3f}',OUT])
print('total',round(TOT,2),'trechos',len(segs))
json.dump({'segs':segs,'caps':[(nt(a),nt(b)) for a,b,_ in CAPS]},open('evh/mapa.json','w'))
