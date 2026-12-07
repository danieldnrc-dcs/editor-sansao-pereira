import json,subprocess,glob,os
import cv2,numpy as np
cas=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
def neck_cy(clip,t0,t1):
    cap=cv2.VideoCapture(clip); bs=[]
    for tt in np.linspace(t0,t1,6):
        cap.set(cv2.CAP_PROP_POS_MSEC,tt*1000); ok,fr=cap.read()
        if not ok: continue
        g=cv2.cvtColor(cv2.resize(fr,(540,960)),cv2.COLOR_BGR2GRAY); fs=cas.detectMultiScale(g,1.1,5,minSize=(70,70))
        if len(fs): x,y,w,h=max(fs,key=lambda f:f[2]*f[3]); bs.append(((y+h)*2,h*2))
    if len(bs)<2: return None
    b=np.median([v[0] for v in bs]); h=np.median([v[1] for v in bs]); return int(min(1500,b+0.42*h+80))
U='/root/.claude/uploads/b27a2940-9f87-5314-a7bf-b1552c711212'; D='/tmp/claude-0/s/952569266837/scratchpad/drive'
def src(n):
    g=sorted(glob.glob(f'{U}/*IMG_{n}.mov'),key=os.path.getmtime)
    return g[-1] if g else f'{D}/IMG_{n}.MOV'
FX={'5045':'hflip,vflip,','5080':'transpose=1,'}
# (clip, in, out, som, [(broll clip, ss, offset no segmento, dur)], [(t0,t1,linhas) relativos ao bruto])
S=[('5076',24.0,27.3,1,[],[]),
   ('5032',0.2,2.8,0,[],[]),
   ('5033',0.2,2.8,0,[],[]),
   ('5040',5.5,10.5,1,[],[]),
   ('5041',0.2,3.2,0,[],[]),
   ('5045',6.8,15.0,1,[('5042',4.5,0.9,2.5),('5046',0.5,3.4,2.3),('5044',2.0,5.7,2.5)],
     [(6.9,9.35,[["s","é um vereador que está"],["g","junto com a gente"]]),(9.4,11.2,[["s","junto com a comunidade"],["g","ajudando todo mundo"]]),
      (11.25,13.05,[["s","ajudando a ONG"],["g","e o piscinão"]]),(13.1,14.9,[["s","ajudando"],["g","a comunidade"]])]),
   ('5072',6.0,21.4,1,[('5051',2.0,3.6,2.8),('5052',2.0,6.4,2.8),('5061',0.5,9.2,2.4),('5068',0.2,11.6,2.6)],
     [(6.8,8.5,[["s","esporte"],["g","é saúde"]]),(8.55,10.9,[["s","esporte é isso aí"],["g","é para nós mesmos"]]),
      (10.95,14.0,[["s","o que puder, tiver ao nosso alcance"],["g","conta com a gente"]]),(14.05,17.6,[["s","a primeira Copa do"],["g","Piscinão aqui do Ninica"]]),
      (17.65,21.3,[["s","pode contar com nós"],["g","aqui, família"]])]),
   ('5072',22.1,28.2,1,[('5057',1.0,2.0,2.2)],
     [(22.2,24.2,[["s","uma bela festa"],["g","um belo campeonato"]]),(24.25,26.0,[["s","espero que"],["g","tenha mais"]]),(26.1,28.1,[["s","agradecer"],["g","o vereador"]])]),
   ('5075',2.5,6.5,0,[],[]),
   ('5080',0.0,7.9,1,[('5076',12.0,2.5,5.4)],
     [(0.2,2.4,[["s","Deus ilumine e abençoe"],["g","a todos vocês"]]),(2.45,4.95,[["s","quero parabenizar"],["g","o Fluminense"]]),(5.0,7.8,[["s","o campeão Fluminense"],["g","em primeiro lugar"]])]),
   ('5076',17.4,20.4,0,[],[]),
   ('5077',0.3,5.3,0,[],[])]
t=0; lst=open('list_feed2.txt','w'); B=[]; TT=[]; cuts=[]; br=[]
for i,(n,a,b,s,bro,caps) in enumerate(S):
    o=f'c16/{i:02d}_{n}.mov'; d=b-a
    af=f"loudnorm=I=-20:TP=-2,aresample=48000,afade=t=in:d=0.04,afade=t=out:st={d-0.06:.3f}:d=0.06" if s else "volume=0,aresample=48000"
    if not os.path.exists(o):
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(a),'-t',f'{d:.3f}','-i',src(n),'-vf',FX.get(n,'')+'fps=30000/1001,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,format=yuv422p10le','-af',af,'-ac','2','-c:v','prores_ks','-profile:v','2','-c:a','pcm_s16le',o],check=True)
    lst.write(f"file '{os.path.abspath(o)}'\n")
    real=float(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=duration','-of','csv=p=0',o],capture_output=True,text=True).stdout)
    cuts.append(round(t,4))
    for bn,ss,off,du in bro: br.append({"file":src(bn),"ss":ss,"at":round(t+off,3),"dur":du})
    for c0,c1,ln in caps:
        A,B=t+c0-a,t+c1-a; cov=any(x["at"]<B-0.3 and x["at"]+x["dur"]>A+0.3 for x in br)
        cy=None if cov else (neck_cy(o,c0-a,c1-a) or (1130 if n=='5072' else None))
        print(n,c0,'cobertura' if cov else 'rosto',cy)
        TT.append({"from":round(A,3),"to":round(B,3),"cy":cy or 1400,"step":0.1,"lines":ln})
    t+=real
lst.close(); subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i','list_feed2.txt','-c','copy','montagem_feed2.mov'],check=True)
print('total',round(t,2)); print('cortes',cuts)
flash={cuts[1],cuts[3],cuts[8],cuts[10]}
P={"name":"feed2","main":"montagem_feed2.mov","fps":"30000/1001","sharpen":0.25,"broll":br,
 "shots":[[0.01,1.12,"flash"]]+[[round(c+0.01,3),(1.0 if k%2==0 else 1.08),"flash" if c in flash else "soft"] for k,c in enumerate(cuts) if c>0],
 "titles":[{"ready":True,"dark":True,"to":round(cuts[1]-0.1,2),"cy":1330,"lines":[["m","final da Copa do"],["o","Piscinão"],["o","Ninica"]]}]+TT+
  [{"from":round(cuts[11]+0.2,2),"to":round(t-0.3,2),"cy":1380,"lines":[["m","parabéns a todos os"],["o","atletas"]]}],
 "audio":{"lufs":-15}}
json.dump(P,open('projeto_feed2.json','w'),ensure_ascii=False,indent=1)
print(json.dumps(br,ensure_ascii=False)[:600])
