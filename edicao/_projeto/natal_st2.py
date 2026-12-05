import json,subprocess,glob,os
U='/root/.claude/uploads/b27a2940-9f87-5314-a7bf-b1552c711212'
src=lambda n:sorted(glob.glob(f'{U}/*IMG_{n}.mov'),key=os.path.getmtime)[-1]
S=[('5114',0.2,3.0),('5105',1.5,4.5),('5106',1.0,4.0),('5112',0.3,3.0),('5121',0.5,4.0),('5123',1.0,4.3),
   ('5134',0.2,3.2),('5116',0.2,2.7),('5117',0.5,3.4),('5119',2.0,5.0),
   ('5118',0.5,4.0),('5135',0.3,3.5),('5126',0.2,2.9),('5127',0.8,4.6),
   ('5110',3.5,7.0),('5138',0.1,2.1),('5139',0.3,3.0),('5141',0.5,4.5),('5120',2.5,6.5)]
t=0; c=[]; L=open('list_natal_st2.txt','w')
for i,(n,a,b) in enumerate(S):
    o=f'c13/{i:02d}_{n}.mov'
    if not os.path.exists(o):
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(a),'-t',f'{b-a:.3f}','-i',src(n),'-vf','fps=30000/1001,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,format=yuv422p10le','-af','volume=0,aresample=48000','-ac','2','-c:v','prores_ks','-profile:v','2','-c:a','pcm_s16le',o],check=True)
    L.write(f"file '{os.path.abspath(o)}'\n"); c.append(round(t,4))
    t+=float(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=duration','-of','csv=p=0',o],capture_output=True,text=True).stdout)
L.close(); subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i','list_natal_st2.txt','-c','copy','montagem_natal_st2.mov'],check=True)
def T(a,b,lines,cy=1420): return {"from":round(a,2),"to":round(b,2),"cy":cy,"lines":lines}
titles=[{"ready":True,"dark":True,"to":c[1]-0.15,"cy":1330,"lines":[["m","Natal Solidário no"],["o","Jardim"],["o","Ganhembu"]]},
 T(c[1]+0.2,c[3]-0.1,[["s","extremo sul"],["g","de São Paulo"]]),
 T(c[4]+0.2,c[6]-0.1,[["s","ao lado dos"],["g","voluntários do projeto"]]),
 T(c[6]+0.2,c[7]-0.1,[["s","presentes"],["g","para as crianças"]]),
 T(c[8]+0.2,c[10]-0.1,[["s","entrega"],["g","dos presentes"]]),
 T(c[10]+0.2,c[12]-0.1,[["s","e a visita do"],["g","Papai Noel"]]),
 T(c[14]+0.2,c[16]-0.1,[["s","um Natal"],["g","de mais alegria"]]),
 T(c[18]+0.2,t-0.3,[["m","parceiros de quem"],["o","faz o bem"]],1380)]
flash={c[6],c[10],c[13],c[18]}
P={"name":"natalst2","main":"montagem_natal_st2.mov","fps":"30000/1001","sharpen":0.25,
 "shots":[[round(x+0.01,3),(1.0 if k%2==0 else 1.08),"flash" if x in flash else "soft"] for k,x in enumerate(c) if x>0],
 "titles":titles,"audio":{"lufs":-16}}
json.dump(P,open('projeto_natal_stories2.json','w'),ensure_ascii=False,indent=1); print('total',round(t,2)); print(c)
