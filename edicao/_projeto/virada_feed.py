import json,subprocess,os
D='/tmp/claude-0/s/952569266837/scratchpad/'
def src(n): return D+('vs_dl2' if int(n)>=5847 else 'vs_dl')+f'/IMG_{n}.MOV'
def C(a,b,s,g): return (a,b,[["s",s],["g",g]])
# (fonte, in, out, cy da legenda no rosto, legendas em tempo do bruto)
S=[('5876',0.0,12.75,1120,[C(5.1,7.3,"da Unisocial,","da EVG"),C(7.35,8.6,"diversos","grupos"),C(8.6,10.9,"quero parabenizar","a todos aqueles"),C(10.9,12.7,"que estão","ajudando")]),
   ('5876',13.02,34.95,1120,[C(13.05,15.2,"os","voluntários"),C(15.25,17.45,"que estão unidos","em trazer"),C(17.5,19.5,"não somente","uma ceia"),C(19.55,21.0,"não somente o","alimento físico"),C(21.0,22.6,"mas também o","alimento espiritual"),
        C(24.4,26.6,"quem está","tirando pressão"),C(26.7,28.4,"vendo a questão","da glicose"),C(28.4,29.9,"a parte","de saúde"),C(29.9,31.2,"corte de","cabelo"),C(31.25,33.5,"e preparando","alimentação"),C(33.5,34.9,"para aqueles","que necessitam")]),
   ('5876',35.05,41.25,1120,[C(35.1,36.3,"daqui a","pouquinho"),C(36.35,38.4,"uma oração,","uma palavra de fé"),C(38.45,41.2,"para trazer ânimo,","força, vida")]),
   ('5877',10.2,33.57,1100,[C(10.3,12.0,"quero inclusive","já te agradecer"),C(12.05,14.6,"por ter cedido","o espaço"),C(14.6,15.6,"muito","obrigado"),C(15.7,17.5,"eu que","agradeço"),C(17.6,19.3,"de coração,","de verdade"),C(19.4,21.7,"por esse trabalho","maravilhoso"),
        C(21.7,24.0,"que vocês fazem com a gente","há muitos anos"),C(24.0,25.6,"a gente acompanha","o trabalho de vocês"),C(25.6,27.1,"e mais","um, né?"),C(27.2,28.8,"com esse","sucesso todo"),C(28.8,30.3,"a população","toda agradece"),C(30.4,32.9,"que venha","mais e mais"),C(33.0,33.55,"graças","a Deus")]),
   ('5876',44.2,54.9,1120,[C(44.25,46.1,"conte sempre com","esse amigo"),C(46.1,47.3,"Sansão","Pereira"),C(47.4,49.25,"nós enviamos","recursos públicos"),C(49.3,51.1,"para trazer","essa estrutura"),C(51.15,53.5,"para que esse evento","acontecesse"),C(53.6,54.85,"forte","abraço")])]
# cobertura em tempo final: (inicio, [(clipe, ss, dur), ...])
B=[(0.0,[('5819',6.5,.6),('5823',5.5,.6),('5830',2.0,.6),('5921',1.8,.6),('5917',1.0,.6),('5863',1.2,.6),('5857',1.5,.6),('5852',5.5,.6),('5806',2.0,.6),('5923',3.0,.6)]),
   (9.0,[('5839',1.5,1.3),('5843',1.0,1.3),('5838',0.8,1.15)]),
   (15.0,[('5801',1.0,1.1),('5802',0.8,1.1),('5809',0.5,1.0),('5811',1.0,1.0),('5855',1.0,1.5),('5898',1.0,1.7)]),
   (24.1,[('5867',1.0,1.1),('5870',1.0,1.1),('5860',1.0,1.8),('5854',1.0,1.5)]),
   (30.9,[('5837',0.3,2.3),('5895',0.5,1.48)]),
   (35.9,[('5900',0.5,1.0),('5892',1.5,1.1),('5914',0.1,1.4),('5915',0.5,1.48)]),
   (44.9,[('5889',2.0,1.35),('5890',0.8,1.35)]),
   (50.0,[('5893',1.0,1.4),('5894',2.0,1.4),('5913',2.5,1.4),('5911',0.8,1.4)]),
   (57.8,[('5846',1.5,1.4),('5882',1.0,1.4),('5888',1.5,1.4)]),
   (67.47,[('5822',0.3,1.5),('5807',1.5,1.5),('5845',0.5,1.5),('5808',0.8,1.5)])]
os.makedirs('c30',exist_ok=True)
t=0; L=open('list_virada.txt','w'); TT=[]; cuts=[]; br=[]
for at,cl in B:
    for n,ss,du in cl: br.append({"file":src(n),"ss":ss,"at":round(at,3),"dur":du}); at+=du
for i,(n,a,b,cyf,caps) in enumerate(S):
    o=f'c30/{i:02d}.mov'; d=b-a
    if not os.path.exists(o):
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',f'{a:.3f}','-t',f'{d:.3f}','-i',src(n),'-vf','fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,format=yuv422p10le',
            '-af',f'highpass=f=90,afftdn=nf=-24,aresample=48000,afade=t=in:d=0.03,afade=t=out:st={d-0.05:.3f}:d=0.05','-ac','2','-c:v','prores_ks','-profile:v','2','-c:a','pcm_s16le',o],check=True)
    L.write(f"file '{os.path.abspath(o)}'\n")
    real=float(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=duration','-of','csv=p=0',o],capture_output=True,text=True).stdout)
    cuts.append(round(t,4))
    for c0,c1,ln in caps:
        A,Bq=t+c0-a,t+c1-a
        cov=sum(max(0,min(Bq,x["at"]+x["dur"])-max(A,x["at"])) for x in br)>(Bq-A)/2
        TT.append({"from":round(A,3),"to":round(Bq,3),"cy":1400 if cov else cyf,"step":0.1,"lines":ln})
    t+=real
L.close(); subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i','list_virada.txt','-c','copy','montagem_virada.mov'],check=True)
TT.append({"from":0.0,"to":3.0,"cy":1330,"ready":True,"dark":True,"lines":[["o","Virada"],["o","Solidária"],["m","em São Mateus"]]})
P={"name":"viradafeed","main":"montagem_virada.mov","fps":"30/1","sharpen":0.3,"broll":br,
 "shots":[[round(c+0.01,3),(1.0 if k%2==0 else 1.07),"soft"] for k,c in enumerate(cuts) if c>0],"titles":TT,"audio":{"lufs":-15}}
json.dump(P,open('projeto_virada.json','w'),ensure_ascii=False,indent=1); print('total',round(t,2),cuts)
