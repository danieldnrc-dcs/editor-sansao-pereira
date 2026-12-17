import json,subprocess,os,cv2
SRC='/root/.claude/uploads/b27a2940-9f87-5314-a7bf-b1552c711212/8c717dfa-6d99b02f-f478-4847-851f-36a903f1580f.mov'
def C(a,b,s,g): return (a,b,[["s",s],["g",g]])
S=[(0.2,5.0,[C(2.45,4.95,"acabou agora a votação","do orçamento")]),
   (5.55,10.75,[C(5.6,6.95,"o orçamento","de 2027"),(7.05,10.7,[["o","R$ 147 bi"],["m","em favor de São Paulo"]])]),
   (10.78,20.8,[C(10.8,12.2,"para investir","na saúde"),C(12.2,14.2,"para investir","na educação"),C(14.2,15.5,"na","infraestrutura"),C(15.5,16.7,"para cuidar","das pessoas"),
                C(16.7,18.2,"mais dignidade","para você"),C(18.2,19.8,"e para toda","a sua família"),C(19.8,20.78,"duas","horas e")]),
   (21.4,23.15,[C(21.45,22.4,"dois","minutos"),C(22.4,23.12,"aqui na","cidade")]),
   (24.55,30.1,[C(24.6,26.3,"de São Paulo,","aqui na Câmara"),C(26.4,30.05,"acabamos agora","a votação")]),
   (30.4,33.7,[C(30.45,32.3,"conte sempre com este","amigo vereador"),C(32.3,33.65,"Sansão","Pereira")]),
   (34.25,34.98,[C(34.3,34.95,"forte","abraço")]),
   (35.55,37.1,[C(35.6,37.0,"Deus abençoe","a todos")])]
cas=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
def face_cy(t):
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',f'{t:.2f}','-i',SRC,'-frames:v','1','-vf','scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920','c23/f.jpg'])
    g=cv2.cvtColor(cv2.imread('c23/f.jpg'),cv2.COLOR_BGR2GRAY); fs=cas.detectMultiScale(g,1.1,5,minSize=(200,200))
    if not len(fs): return 1420
    x,y,w,h=max(fs,key=lambda f:f[2]*f[3]); return int(min(max(y+h+0.30*h+60,1280),1540))
os.makedirs('c23',exist_ok=True)
t=0; L=open('list_orc.txt','w'); TT=[]; cuts=[]
for i,(a,b,caps) in enumerate(S):
    o=f'c23/{i:02d}.mov'; d=b-a
    if not os.path.exists(o):
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',f'{a:.3f}','-t',f'{d:.3f}','-i',SRC,'-vf','fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,format=yuv422p10le',
            '-af',f'highpass=f=90,afftdn=nf=-22,aresample=48000,afade=t=in:d=0.03,afade=t=out:st={d-0.05:.3f}:d=0.05','-ac','2','-c:v','prores_ks','-profile:v','2','-c:a','pcm_s16le',o],check=True)
    L.write(f"file '{os.path.abspath(o)}'\n")
    real=float(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=duration','-of','csv=p=0',o],capture_output=True,text=True).stdout)
    cuts.append(round(t,4))
    for c0,c1,ln in caps:
        TT.append({"from":round(t+c0-a,3),"to":round(t+c1-a,3),"cy":face_cy((c0+c1)/2),"step":0.1,"lines":ln})
    t+=real
L.close(); subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i','list_orc.txt','-c','copy','montagem_orc.mov'],check=True)
TT.append({"from":0.0,"to":2.2,"cy":1500,"ready":True,"dark":True,"lines":[["m","2h02 da manhã"],["o","Orçamento"],["o","2027"]]})
P={"name":"orcamento","main":"montagem_orc.mov","fps":"30/1","sharpen":0.35,
 "shots":[[round(c+0.01,3),(1.0 if k%2==0 else 1.07),"soft"] for k,c in enumerate(cuts) if c>0],"titles":TT,"audio":{"lufs":-15}}
json.dump(P,open('projeto_orc.json','w'),ensure_ascii=False,indent=1); print('total',round(t,2),[x["cy"] for x in TT])
