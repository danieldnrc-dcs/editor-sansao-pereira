import json,subprocess,glob,os
U='/root/.claude/uploads/b27a2940-9f87-5314-a7bf-b1552c711212'
src=lambda n:sorted(glob.glob(f'{U}/*IMG_{n}.mov'),key=os.path.getmtime)[-1]
S=[('5114',0.2,3.0),('5105',1.5,4.5),('5112',0.3,3.0),('5118',0.5,4.0),('5116',0.2,2.7),('5117',0.5,3.4),('5119',2.0,5.0),('5110',3.5,7.0),('5113',0.2,3.3),('5120',2.5,6.5)]
t=0; cuts=[]; L=open('list_natal_st.txt','w')
for i,(n,a,b) in enumerate(S):
    o=f'c10/{i:02d}_{n}.mov'
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(a),'-t',f'{b-a:.3f}','-i',src(n),'-vf','fps=30000/1001,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,format=yuv422p10le','-af','volume=0,aresample=48000','-ac','2','-c:v','prores_ks','-profile:v','2','-c:a','pcm_s16le',o],check=True)
    L.write(f"file '{os.path.abspath(o)}'\n"); cuts.append(round(t,4))
    t+=float(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=duration','-of','csv=p=0',o],capture_output=True,text=True).stdout)
L.close(); subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i','list_natal_st.txt','-c','copy','montagem_natal_st.mov'],check=True)
c=cuts; flash={c[3],c[5]}
P={"name":"natalst","main":"montagem_natal_st.mov","fps":"30000/1001","sharpen":0.25,
 "shots":[[round(x+0.01,3),(1.0 if k%2==0 else 1.08),"flash" if x in flash else "soft"] for k,x in enumerate(c) if x>0],
 "titles":[{"ready":True,"dark":True,"to":c[1]-0.15,"cy":1330,"lines":[["m","Natal Solidário no"],["o","Jardim"],["o","Ganhembu"]]},
  {"from":c[1]+0.2,"to":c[2]-0.1,"cy":1420,"lines":[["s","extremo sul"],["g","de São Paulo"]]},
  {"from":c[3]+0.2,"to":c[4]-0.1,"cy":1420,"lines":[["s","Papai Noel"],["g","e presentes"]]},
  {"from":c[5]+0.2,"to":c[6]+1.5,"cy":1420,"lines":[["s","entrega"],["g","dos presentes"]]},
  {"from":c[9]+0.2,"to":round(t-0.3,2),"cy":1380,"lines":[["m","parceiros de quem"],["o","faz o bem"]]}],
 "audio":{"lufs":-16}}
json.dump(P,open('projeto_natal_st.json','w'),ensure_ascii=False,indent=1); print(round(t,2),cuts)
