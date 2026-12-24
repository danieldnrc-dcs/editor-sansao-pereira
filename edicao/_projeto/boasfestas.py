# Boas festas vertical: IMG_5548 (sem a largada falsa) + emenda IMG_5550, legendas e trilha de piano
import json,subprocess,re,sys
S='/tmp/claude-0/s/952569266837/scratchpad'; D=S+'/bf_dl/IMG_%s.MOV'; MUS=S+'/bf_dl/trilha.mp3'
T0=9.30; A=80.0-T0; E0=0.10; B=14.25-E0
SEG=[('5548',T0,A),('5550',E0,B)]
args=[]; ch=''
for i,(n,ss,d) in enumerate(SEG):
    args+=['-ss',str(ss),'-t',f'{d}','-i',D%n]
    ch+=f"[{i}:v]fps=30,scale=1080:1920:flags=lanczos,setsar=1,format=yuv422p10le,setpts=PTS-STARTPTS[v{i}];[{i}:a]highpass=f=90,afftdn=nf=-26,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.06,afade=t=out:st={d-0.15}:d=0.15,asetpts=PTS-STARTPTS[a{i}];"
ch+='[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]'
subprocess.run(['ffmpeg','-nostdin','-v','error','-y']+args+['-filter_complex',ch,'-map','[v]','-map','[a]','-c:v','prores_ks','-profile:v','2','-c:a','pcm_s16le','montagem_bf.mov'],check=True)
CY=1330
C1=[(12.35,14.0,"período de festas,","Natal"),(14.0,16.0,"uma correria","tremenda"),(16.0,19.0,"vamos esquecer","as coisas negativas"),(19.0,21.6,"as coisas ruins","que aconteceram"),(21.6,23.4,"e vamos pensar","nas coisas boas"),
 (23.4,25.9,"vamos ter fé,","vamos crer"),(25.9,29.1,"que o poder de Deus","vai se materializar"),(29.1,31.8,"na sua vida, na sua casa,","na sua família"),(31.8,33.4,"","nos seus negócios"),
 (33.6,36.5,"para isso há necessidade","que você se volte"),(36.5,38.2,"para Ele, que você","busque a Ele"),(38.3,40.2,"mas olha,","boas festas pra você"),(40.2,41.9,"pra toda","a sua família"),
 (41.9,44.2,"muita saúde,","muita paz"),(44.2,46.6,"muito sucesso,","muita prosperidade"),(46.6,49.8,"que a bênção e","o poder de Deus"),(49.8,51.7,"estejam","no seu lar"),(51.7,55.5,"e aonde quer que você coloque","a planta dos pés ou as mãos"),
 (55.6,58.0,"boas festas,","um forte abraço"),(58.0,59.7,"desse seu amigo","Sansão Pereira"),(59.8,62.6,"um forte abraço da minha esposa","Helena Pereira"),(62.6,63.8,"","tudo de bom pra vocês"),
 (63.8,66.1,"e continua","contando conosco"),(66.1,69.6,"com esse amigo,","vereador Sansão Pereira"),(69.7,72.2,"nem tudo a gente","consegue fazer"),(72.2,74.9,"mas estamos aqui","pra lutar, se esforçar"),
 (74.9,77.2,"em favor da","nossa cidade"),(77.2,79.9,"em favor da sua vida,","da sua família")]
C2=[(0.2,2.4,"aquilo que estava dando errado","na sua vida"),(2.4,4.6,"creia que neste ano de","2027"),(4.6,7.1,"","tudo vai se resolver"),(7.1,9.2,"","tenha fé"),(9.2,11.2,"essa é a","certeza absoluta"),(11.2,14.1,"você não está só,","Deus é com você")]
def C(a,b,s,g): return {"from":round(a,2),"to":round(b,2),"cy":CY,"step":0.1,"lines":([["s",s]] if s else [])+[["g",g]]}
TT=[C(a-T0,b-T0,s,g) for a,b,s,g in C1]+[C(a+A-E0,b+A-E0,s,g) for a,b,s,g in C2]
TT.append({"from":0.0,"to":3.0,"cy":1330,"ready":True,"dark":True,"lines":[["o","Boas"],["o","Festas!"]]})
# segundo celular (IMG_45xx), sincronizado por correlacao de audio: (clipe, inicio do clipe na tomada principal, trecho do clipe usado)
D2=S+'/bf2_dl/IMG_%s.MOV'
ANG=[('4538',11.344,1.0,5.5,0),('4539',28.498,0.3,5.5,0),('4540',41.888,0.3,4.5,0),('4541',52.751,0.3,5.7,0),('4542',64.225,1.5,6.0,0),('4542',64.225,10.975,4.8,0),('4543',0.437,2.0,5.0,1),('4543',0.437,10.0,3.4,1)]
BR=[{"file":D2%n,"ss":ss,"at":round((off+ss-T0) if not e else (A+off+ss-E0),3),"dur":du} for n,off,ss,du,e in ANG]
json.dump({"name":"bf","main":"montagem_bf.mov","fps":"30/1","sharpen":0.3,"broll":BR,"titles":TT,"audio":{"lufs":-15}},open('projeto_bf.json','w'),ensure_ascii=False,indent=1)
