import json,subprocess,glob,os,cv2,numpy as np,soundfile as sf
U='/root/.claude/uploads/b27a2940-9f87-5314-a7bf-b1552c711212'; D3='/tmp/claude-0/s/952569266837/scratchpad/drive3'; ND='/tmp/claude-0/s/952569266837/scratchpad/natal_dl'
WA={'wa37':'07.20.37','wa38':'07.21.38','wa40':'07.21.40','wa44':'07.21.44'}
def src(n):
    if n in WA: return f'{ND}/WhatsApp_Video_2026-12-06_at_{WA[n]}.mp4'
    g=sorted(glob.glob(f'{U}/*IMG_{n}.mov'),key=os.path.getmtime)
    return g[-1] if g else f'{D3}/IMG_{n}.MOV'
# começo da frase "é o senhor mesmo": menor energia entre 78.1 e 78.8
a,sr=sf.read('audio/IMG_5140.wav',dtype='float32'); h=sr//100
ts=np.arange(78.1,78.8,0.01); I0=float(ts[np.argmin([np.sqrt((a[int(t*sr):int(t*sr)+h]**2).mean()) for t in ts])])
def C(a,b,s,g): return (a,b,[["s",s],["g",g]])
V='5140'
S=[(V,0.95,3.05,1,[],[C(1.0,3.0,"olá, estou aqui","com a Andreza")]),
   (V,3.6,4.8,1,[],[C(3.65,4.75,"com a","dona Sônia")]),
   (V,5.25,9.35,1,[],[C(5.3,7.2,"no Natal Solidário,","38 anos, Andreza?"),C(7.2,9.3,"38 anos","deste evento")]),
   (V,9.55,12.55,1,[],[C(9.6,10.6,"quantas","crianças?")]),
   (V,19.2,26.8,1,[],[C(19.25,21.0,"e aí, dona Sônia,","como é que foi?"),C(21.0,23.3,"eu não tenho nem","o que falar"),C(23.3,26.75,"essa festa para mim é o meu Natal,","é a minha vida, é tudo")]),
   (V,27.05,31.2,1,[],[C(27.1,29.2,"sem eu fazer esse Natal,","para mim não existe Natal"),C(29.2,31.15,"não existe","ano novo")]),
   (V,32.5,39.4,1,[],[C(32.55,35.2,"ajudar as pessoas","faz bem, né?"),C(35.4,37.6,"e como faz,","Deus sabe"),C(37.6,39.35,"tá feliz?","muito!")]),
   (V,68.15,72.6,1,[],[C(68.2,70.3,"então, obrigada","pela sua ajuda"),C(70.5,72.55,"por tudo que o senhor","faz pela gente")]),
   (V,I0,87.0,1,[],[C(I0,80.6,"é o senhor","mesmo"),C(80.6,82.6,"é o Senhor que está","no céu"),C(82.6,84.4,"e o senhor ajudando","aqui na terra"),C(84.65,86.95,"e aí, Andreza,","como é que foi?")]),
   (V,87.3,91.0,1,[],[C(87.35,89.1,"graças a Deus","a gente conseguiu"),C(89.1,90.95,"a cada ano a gente está","atendendo mais crianças")]),
   (V,91.45,96.05,1,[],[C(91.5,93.85,"a nossa ideia mesmo,","Bispo"),C(94.35,96.0,"é crescer mais, porque a","gente tem uma comunidade")]),
   (V,96.45,99.5,1,[],[C(96.5,99.45,"que tem cerca de","503 barracos")]),
   (V,99.9,103.15,1,[],[C(99.95,103.1,"e as menores famílias","são de 5 pessoas")]),
   (V,103.8,111.5,1,[],[C(103.85,106.0,"então, 300 crianças hoje","ainda não estão nem perto"),C(106.0,109.45,"do que a gente quer","alcançar e ir pra frente"),C(110.15,111.45,"e eu conto com","o seu apoio")]),
   (V,111.6,113.8,1,[],[C(111.65,113.75,"Deus continue","te abençoando")]),
   (V,114.0,125.3,1,[],[C(114.05,116.8,"a senhora também, dona Sônia,","a Associação"),C(117.05,121.05,"Comunitária Nova Esperança,","dos moradores aqui do"),C(121.05,122.35,"Jardim","Ganhembu"),C(122.65,125.25,"e todos os colaboradores","que estão aí participando")]),
   (V,127.95,131.05,1,[],[C(128.0,129.6,"continue contando","com a gente"),C(129.6,131.0,"com esse vereador","Sansão Pereira")]),
   (V,131.05,134.8,1,[],[C(131.1,133.0,"com certeza eu vou","continuar contando"),C(133.0,134.75,"não tenho","dúvida")]),
   (V,135.6,137.4,1,[],[C(135.65,137.35,"e com meus parceiros","ali também")]),
   ('5141',1.9,4.9,0,[],[])]
cas=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
def face_cy(t):
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',f'{t:.2f}','-i',src(V),'-frames:v','1','-vf','scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920','c15/f.jpg'])
    g=cv2.cvtColor(cv2.imread('c15/f.jpg'),cv2.COLOR_BGR2GRAY); fs=[f for f in cas.detectMultiScale(g,1.1,6,minSize=(100,100)) if f[1]<1300]
    if not len(fs): return 1120
    ys=[y+h+0.42*h+80 for x,y,w,h in fs]; return int(min(max(max(ys),980),1330))
os.makedirs('c15',exist_ok=True)
import colagem
COL={'cA':(4.0,[['07.20.40__2_','IMG_3092','07.20.38__3_','IMG_3109','07.20.35__3_'],['IMG_3114','07.20.40__3_','IMG_2990','07.20.41__3_','IMG_3004']]),
 'cB':(5.2,[['07.21.47__1_','07.21.41__1_','07.21.46__1_'],['07.21.41__2_','07.21.48','07.21.46','07.21.40']]),
 'cC':(6.5,[['07.20.41__2_','IMG_3021','07.20.42','IMG_3007','07.20.40'],['07.20.32','IMG_2981','07.20.39__3_','IMG_3103','07.20.36__1_']]),
 'cD':(4.4,[['07.20.32','07.21.48','07.20.41__4_'],['07.21.47__1_','07.20.40__3_','IMG_3092']])}
for k,(d,rows) in COL.items():
    if not os.path.exists(f'col/{k}.mov'): colagem.make(f'col/{k}.mov',d,rows)
# (trecho, deslocamento, fonte, ss, dur)
BA=[(2,1.9,'5112',0.0,3.1),(3,0.9,'wa40',1.0,4.5),(4,3.3,'cA',0,4.0),(6,0.15,'5110',1.0,4.0),(7,0.4,'5114',0.3,3.6),
    (9,0.6,'wa40',9.0,4.3),(10,2.4,'cB',0,5.2),(13,0.2,'cC',0,6.5),(15,2.9,'5123',0.8,3.4),(15,8.0,'wa44',0.3,3.3),(18,0.0,'cD',0,4.4)]
t=0; lst=open('list_natal_feed3.txt','w'); br=[]; TT=[]; cuts=[]; segs=[]
for i,(n,a,b,s,bro,caps) in enumerate(S):
    o=f'c15/{i:02d}_{n}.mov'; d=b-a
    af=f"highpass=f=90,loudnorm=I=-20:TP=-2,aresample=48000,afade=t=in:d=0.03,afade=t=out:st={d-0.05:.3f}:d=0.05" if s else "volume=0,aresample=48000"
    if not os.path.exists(o):
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',f'{a:.3f}','-t',f'{d:.3f}','-i',src(n),'-vf','fps=30000/1001,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,format=yuv422p10le','-af',af,'-ac','2','-c:v','prores_ks','-profile:v','2','-c:a','pcm_s16le',o],check=True)
    lst.write(f"file '{os.path.abspath(o)}'\n")
    real=float(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=duration','-of','csv=p=0',o],capture_output=True,text=True).stdout)
    cuts.append(round(t,4)); segs.append((t,real))
    t+=real
for i,(n,a,b,s_,bro,caps) in enumerate(S):
    for (j,off,bn,ss,du) in BA:
        if j==i: br.append({"file":(f'col/{bn}.mov' if bn.startswith('c') else src(bn)),"ss":ss,"at":round(segs[i][0]+off,3),"dur":du,"col":bn.startswith('c')})
for i,(n,a,b,s_,bro,caps) in enumerate(S):
    t0=segs[i][0]
    for c0,c1,ln in caps:
        A,B=t0+c0-a,t0+c1-a
        cov=any(x["at"]<B-0.3 and x["at"]+x["dur"]>A+0.3 for x in br)
        if A<2.8: continue
        TT.append({"from":round(A,3),"to":round(B,3),"cy":1400 if cov else face_cy((c0+c1)/2),"step":0.1,"lines":ln})
lst.close(); subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i','list_natal_feed3.txt','-c','copy','montagem_natal_feed3.mov'],check=True)
s3=segs[3][0]
TT.append({"from":0.0,"to":2.9,"cy":1300,"ready":True,"dark":True,"lines":[["s","há 38 anos"],["o","Natal"],["o","Solidário"],["m","no Jardim Ganhembu"]]})
TT.append({"from":round(s3+1.15,2),"to":round(s3+2.95,2),"cy":1400,"lines":[["s","esse ano,"],["o","301"],["m","crianças"]]})
TT.append({"from":round(segs[-1][0],2),"to":round(t-0.2,2),"cy":1560,"lines":[["m","parceiros de quem"],["o","faz o bem"]]})
for x in br: x.pop("col")
P={"name":"natalfeed3","main":"montagem_natal_feed3.mov","fps":"30000/1001","sharpen":0.25,"broll":br,
 "shots":[[round(c+0.01,3),(1.0 if k%2==0 else 1.08),"soft"] for k,c in enumerate(cuts) if c>0],
 "titles":TT,"audio":{"lufs":-15}}
json.dump(P,open('projeto_natal_feed3.json','w'),ensure_ascii=False,indent=1)
print('inicio frase',round(I0,2),'total',round(t,2))
