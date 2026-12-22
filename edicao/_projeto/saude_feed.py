import json,subprocess,os
D='/tmp/claude-0/s/952569266837/scratchpad/es_dl/IMG_%s.MOV'
def C(a,b,s,g): return {"from":a,"to":b,"cy":1400,"step":0.1,"lines":[["s",s],["g",g]]}
END=48.95
SEG=[('6003',0,END,'highpass=f=100,afftdn=nf=-24,'),('6013',0.05,4.2,''),('6012',0.05,3.2,'')]
args=[]; ch=''
for i,(n,ss,d,af) in enumerate(SEG):
    args+=['-ss',str(ss),'-t',f'{d}','-i',D%n]
    ch+=f"[{i}:v]fps=30,scale=1080:1920:flags=lanczos,setsar=1,format=yuv422p10le,setpts=PTS-STARTPTS[v{i}];[{i}:a]{af}aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.08,afade=t=out:st={d-0.3}:d=0.3,asetpts=PTS-STARTPTS[a{i}];"
ch+=''.join(f'[v{i}][a{i}]' for i in range(3))+'concat=n=3:v=1:a=1[v][a]'
subprocess.run(['ffmpeg','-nostdin','-v','error','-y']+args+['-filter_complex',ch,'-map','[v]','-map','[a]','-c:v','prores_ks','-profile:v','2','-c:a','pcm_s16le','montagem_saude2.mov'],check=True)
TT=[C(3.1,5.1,"para esse grupo aqui:","GSU"),C(5.2,7.6,"Grupo da Saúde","Universal"),C(9.2,10.4,"eu tenho","certeza"),C(10.4,13.4,"que Deus abençoa","vocês"),C(13.6,15.6,"porque o","Senhor Jesus"),C(15.7,17.2,"ia até","os doentes"),
    C(17.3,19.0,"vocês estão","fazendo"),C(19.0,20.6,"o que Ele","fazia"),C(20.6,22.3,"o que Ele faz","através de vocês"),C(22.4,24.2,"ia até","os doentes"),C(24.3,25.8,"ia até","os aflitos"),C(25.8,27.4,"ia até os","necessitados"),
    C(27.5,29.7,"e dava","uma palavra"),C(29.8,32.4,"e essa palavra fazia","o milagre acontecer"),C(34.5,36.2,"e essa palavra","despertava fé"),C(36.3,38.0,"é o que vocês","têm feito"),C(38.1,39.9,"Deus abençoe","vocês"),
    C(40.0,41.6,"de uma maneira","extraordinária"),C(41.7,43.8,"gloriosa,","grandiosa"),{"from":43.9,"to":45.3,"cy":1400,"step":0.1,"lines":[["g","portentosa"]]},C(45.4,46.4,"a","vocês"),C(46.5,48.9,"e todos os","seus familiares")]
TT.append({"from":0.0,"to":3.0,"cy":1330,"ready":True,"dark":True,"lines":[["m","Encontro do"],["o","Grupo da"],["o","Saúde"],["m","Universal"]]})
B=[(0.0,'5985',0.3,1.5),(1.5,'5987',0.5,1.5),(3.0,'5990',0.5,2.2),(5.2,'5996',0.3,1.2),(6.4,'5995',0.5,1.3),(7.7,'5989',1.0,2.0),(9.7,'6004',0.5,1.8),(11.5,'5997',2.0,2.0),(13.5,'5988',0.3,2.2),(15.7,'5991',0.5,1.6),
   (24.3,'5994',0.5,1.5),(25.8,'5992',0.5,1.7),(29.8,'5999',0.2,1.5),(31.3,'6001',0.5,1.6),(32.9,'6002',0.5,1.6),(38.1,'5998',0.5,2.0),(40.1,'6006',0.3,1.6),(41.7,'6007',0.5,1.6),(43.3,'6008',0.5,1.6),(44.9,'6005',0.3,1.5),(46.4,'5997',0.0,1.9)]
P={"name":"saude2","main":"montagem_saude2.mov","fps":"30/1","sharpen":0.3,"broll":[{"file":D%n,"ss":ss,"at":at,"dur":du} for at,n,ss,du in B],"titles":TT,"audio":{"lufs":-15}}
json.dump(P,open('projeto_saude2.json','w'),ensure_ascii=False,indent=1)
