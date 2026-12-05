import json,subprocess,glob,os
import cv2,numpy as np
U='/root/.claude/uploads/b27a2940-9f87-5314-a7bf-b1552c711212'; S0='/tmp/claude-0/s/952569266837/scratchpad'
W=S0+'/edicao'; DS=[S0+'/drive3',S0+'/drive',S0+'/drive2']
def src(n):
    if n=='mapa': return W+'/mapa3d.mov'
    g=sorted(glob.glob(f'{U}/*IMG_{n}.mov'),key=os.path.getmtime)
    if g: return g[-1]
    for d in DS:
        if os.path.exists(f'{d}/IMG_{n}.MOV'): return f'{d}/IMG_{n}.MOV'
    raise SystemExit('falta '+n)
FX={'5045':'hflip,vflip,','5080':'transpose=1,'}
def C(a,b,s,g,rosto=False): return (a,b,[["s",s],["g",g]],rosto)
S=[('5142',0.6,13.65,1,[('mapa',0,0.0,7.95)],
     [C(0.75,2.45,"do extremo leste","ao extremo sul"),C(2.5,5.6,"saímos de casa","às 6 horas da manhã"),
      C(5.85,8.5,"agora, por volta","das 17 horas"),C(8.85,11.5,"ainda estamos aqui no","extremo sul, ouvindo as pessoas",1),
      C(11.9,13.6,"já participamos de","diversos eventos",1)],None),
   ('4955',0.5,3.0,0,[],[],("de manhã no","Itaim Paulista",1)),
   ('4969',0.3,2.8,0,[],[],("Vila Curuça e","Jardim das Oliveiras",2)),
   ('4971',0.2,2.8,0,[],[],None),
   ('5005',0.2,3.4,0,[],[],("visita ao","telecentro",1)),
   ('5032',0.2,2.6,0,[],[],("final da Copa do","Piscinão Ninica",2)),
   ('5040',6.0,9.0,0,[],[],None),
   ('5072',6.0,10.9,1,[],[C(6.8,8.5,"esporte","é saúde",1130),C(8.55,10.85,"esporte é isso aí","é para nós mesmos",1130)],None),
   ('5076',12.0,15.8,0,[],[],None),
   ('5090',0.2,3.9,0,[],[],("cultura e esporte","no bairro",2,"Instituto Iasme · Associação Esportiva Mascote")),
   ('5091',0.5,3.0,0,[],[],None),
   ('5114',0.2,3.0,0,[],[],("à tarde, Natal Solidário no","Jardim Ganhembu",1)),
   ('5118',0.5,4.0,0,[],[],("e a visita do","Papai Noel",1)),
   ('5117',0.5,3.4,0,[],[],("presentes","para as crianças",1)),
   ('5142',13.75,29.35,1,[('5121',0.5,1.75,2.7),('5127',0.8,4.45,2.9),('5119',2.0,7.35,3.2)],
     [C(13.9,15.4,"é nisso que","nós acreditamos",1),
      C(15.75,18.15,"estar perto das pessoas","da comunidade, da periferia"),C(18.3,20.95,"conversando, ouvindo","os problemas, ajudando"),
      C(21.25,24.2,"naquilo que está dentro das","nossas possibilidades"),C(24.7,26.4,"então, conte","conosco sempre",1),
      C(26.7,29.2,"esse vereador amigo","Sansão Pereira. Forte abraço!",1)],None)]
cas=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
def neck_cy(clip,t0,t1):
    cap=cv2.VideoCapture(clip); bs=[]
    for tt in np.linspace(t0,t1,6):
        cap.set(cv2.CAP_PROP_POS_MSEC,tt*1000); ok,fr=cap.read()
        if not ok: continue
        g=cv2.cvtColor(cv2.resize(fr,(540,960)),cv2.COLOR_BGR2GRAY)
        fs=cas.detectMultiScale(g,1.1,5,minSize=(80,80))
        if len(fs): x,y,w,h=max(fs,key=lambda f:f[2]*f[3]); bs.append(((y+h)*2,h*2))
    if not bs: return 1400
    b=np.median([v[0] for v in bs]); h=np.median([v[1] for v in bs])
    return int(min(1500,b+0.42*h+80))
t=0; lst=open('list_comp.txt','w'); br=[]; TT=[]; cuts=[]; segs=[]
for i,(n,a,b,s,bro,caps,ti) in enumerate(S):
    o=f'c15/{i:02d}_{n}.mov'; d=b-a
    af=f"loudnorm=I=-20:TP=-2,aresample=48000,afade=t=in:d=0.04,afade=t=out:st={d-0.06:.3f}:d=0.06" if s else "volume=0,aresample=48000"
    if not os.path.exists(o):
        tmp=o if i else o+'.sem.mov'
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(a),'-t',f'{d:.3f}','-i',src(n),'-vf',FX.get(n,'')+'fps=30000/1001,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,format=yuv422p10le','-af',af,'-ac','2','-c:v','prores_ks','-profile:v','2','-c:a','pcm_s16le',tmp],check=True)
        if i==0:  # efeitos do mapa, abaixando quando ele fala
            subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',tmp,'-i','sfx_mapa.wav','-filter_complex',
              '[1:a]volume=0.55,apad[fx];[0:a]asplit[v1][v2];[fx][v2]sidechaincompress=threshold=0.04:ratio=3:attack=20:release=250[fxd];[v1][fxd]amix=inputs=2:normalize=0:duration=first[a]',
              '-map','0:v','-map','[a]','-c:v','copy','-c:a','pcm_s16le',o],check=True)
    lst.write(f"file '{os.path.abspath(o)}'\n")
    real=float(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=duration','-of','csv=p=0',o],capture_output=True,text=True).stdout)
    cuts.append(round(t,4)); segs.append((t,real))
    for bn,ss,off,du in bro: br.append({"file":src(bn),"ss":ss,"at":round(t+off,3),"dur":du})
    for c0,c1,ln,ro in caps:
        cy=(ro if ro>1 else neck_cy(o,c0-a,c1-a)) if ro else 1400
        TT.append({"from":round(t+c0-a,3),"to":round(t+c1-a,3),"cy":cy,"step":0.1,"lines":ln})
        if ro: print(n,c0,'cy',cy)
    t+=real
lst.close(); subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i','list_comp.txt','-c','copy','montagem_comp.mov'],check=True)
for i,x in enumerate(S):
    ti=x[6]; s0,dur=segs[i]
    if not ti: continue
    end=segs[i+ti[2]-1][0]+segs[i+ti[2]-1][1]
    ln=[["s",ti[0]],["g",ti[1]]]+([["x",ti[3]]] if len(ti)>3 else [])
    TT.append({"from":round(s0+0.2,2),"to":round(end-0.15,2),"cy":1420,"lines":ln})
flash={cuts[1],cuts[4],cuts[5],cuts[9],cuts[11],cuts[14]}
P={"name":"compilado","main":"montagem_comp.mov","fps":"30000/1001","sharpen":0.25,"broll":br,
 "shots":[[round(c+0.01,3),(1.0 if k%2==0 else 1.08),"flash" if c in flash else "soft"] for k,c in enumerate(cuts) if c>0],
 "titles":TT,"audio":{"lufs":-15}}
json.dump(P,open('projeto_compilado.json','w'),ensure_ascii=False,indent=1)
print('total',round(t,2)); print('cortes',cuts)
