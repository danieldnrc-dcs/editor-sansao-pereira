import json,subprocess,os,cv2
SRC='/tmp/claude-0/s/952569266837/scratchpad/f5_dl/IMG_5395.MOV'
def C(a,b,s,g): return (a,b,[["s",s],["g",g]])
# (in, out, legendas em tempo do bruto, cobertura [(ss, deslocamento, dur)])
S=[(12.1,18.9,[C(12.15,14.3,"olá! sábado,","estamos aqui"),C(14.3,15.9,"no Grupo Jovem","da Força Jovem"),C(15.9,17.4,"está aqui com o","pastor Felipe"),C(17.5,18.9,"está aqui com","o Daniel")],[(0.2,2.2,2.2)]),
   (23.32,26.84,[C(23.35,26.8,"já estivemos no","jejum dos impossíveis")],[]),
   (27.14,34.1,[C(27.15,29.6,"depois estive ali na","reunião dos grupos"),C(29.6,32.0,"e agora, distraindo","um pouquinho"),C(32.0,34.05,"porque é sábado, né?","tem que aproveitar")],[(3.5,2.4,4.2)]),
   (35.35,36.85,[C(35.4,36.8,"e ganhando,","né?")],[]),
   (43.12,51.7,[C(43.15,45.1,"sábado, daqui a pouquinho","vou indo pra casa"),C(45.3,47.6,"ficar com meus bichinhos,","com a minha esposa"),C(47.6,49.6,"então hoje tem que","dar uma relaxada"),C(49.6,51.65,"senão não aguenta todo dia,","de segunda a segunda")],[(37.6,4.4,3.4)]),
   (52.28,56.62,[C(52.3,54.5,"Deus abençoe o seu sábado,","o seu domingo"),C(54.5,56.6,"a sua","família")],[]),
   (57.08,62.7,[C(57.1,58.4,"tudo de bom","para vocês"),C(58.4,61.6,"muita paz, saúde,","prosperidade, sucesso"),C(61.6,62.7,"e fiquem","abençoados")],[]),
   (63.22,64.74,[C(63.25,64.7,"neste","sábado")],[]),
   (65.04,71.16,[C(65.05,66.2,"e até","amanhã"),C(66.2,68.1,"buscando o Espírito Santo","nesse propósito"),C(68.1,71.1,"do Pai,","dos herdeiros de Deus")],[]),
   (71.42,74.6,[C(71.45,74.55,"na Universal do Reino de Deus","mais próxima da sua casa")],[])]
cas=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
def face_cy(t):
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',f'{t:.2f}','-i',SRC,'-frames:v','1','-vf','scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920','c22/f.jpg'])
    g=cv2.cvtColor(cv2.imread('c22/f.jpg'),cv2.COLOR_BGR2GRAY); fs=[f for f in cas.detectMultiScale(g,1.1,6,minSize=(110,110)) if f[1]<1250]
    if not len(fs): return 1200
    x,y,w,h=max(fs,key=lambda f:f[2]*f[3]); return int(min(max(y+h+0.42*h+80,1000),1380))
os.makedirs('c22',exist_ok=True)
t=0; L=open('list_fj.txt','w'); br=[]; TT=[]; cuts=[]
for i,(a,b,caps,bro) in enumerate(S):
    o=f'c22/{i:02d}.mov'; d=b-a
    if not os.path.exists(o):
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',f'{a:.3f}','-t',f'{d:.3f}','-i',SRC,'-vf','fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,format=yuv422p10le',
            '-af',f'highpass=f=80,afftdn=nf=-25,aresample=48000,afade=t=in:d=0.03,afade=t=out:st={d-0.05:.3f}:d=0.05','-ac','2','-c:v','prores_ks','-profile:v','2','-c:a','pcm_s16le',o],check=True)
    L.write(f"file '{os.path.abspath(o)}'\n")
    real=float(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=duration','-of','csv=p=0',o],capture_output=True,text=True).stdout)
    cuts.append(round(t,4))
    for ss,off,du in bro: br.append({"file":SRC,"ss":ss,"at":round(t+off,3),"dur":du})
    for c0,c1,ln in caps:
        A,B=t+c0-a,t+c1-a
        if A<2.5: continue
        cov=any(x["at"]<B-0.3 and x["at"]+x["dur"]>A+0.3 for x in br)
        TT.append({"from":round(A,3),"to":round(B,3),"cy":1400 if cov else face_cy((c0+c1)/2),"step":0.1,"lines":ln})
    t+=real
L.close(); subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i','list_fj.txt','-c','copy','montagem_fj.mov'],check=True)
TT.append({"from":0.0,"to":2.5,"cy":1330,"ready":True,"dark":True,"lines":[["m","um sábado com a"],["o","Força"],["o","Jovem"]]})
P={"name":"forcajovem","main":"montagem_fj.mov","fps":"30/1","sharpen":0.25,"broll":br,
 "shots":[[round(c+0.01,3),(1.0 if k%2==0 else 1.08),"soft"] for k,c in enumerate(cuts) if c>0],"titles":TT,"audio":{"lufs":-15}}
json.dump(P,open('projeto_fj.json','w'),ensure_ascii=False,indent=1); print('total',round(t,2))
