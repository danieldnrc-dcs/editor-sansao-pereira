import json,subprocess,glob,os
U='/root/.claude/uploads/b27a2940-9f87-5314-a7bf-b1552c711212'
def src(n):
    g=sorted(glob.glob(f'{U}/*IMG_{n}.mov'),key=os.path.getmtime)
    return g[-1] if g else f'/tmp/claude-0/s/952569266837/scratchpad/drive/IMG_{n}.MOV'
S=[('4971',1.0,3.5),('4970',0.1,2.3),('4979',0.3,3.6),('4980',0.1,2.0),('4981',0.5,4.0),
   ('5001',0.2,3.1),('5005',0.2,4.0),('5002',0.2,3.0),('5007',0.2,3.6),('5010',0.2,3.4),
   ('5061',0.0,4.5),('5048',0.0,3.0),('5073',5.5,11.0)]
t=0; c=[]; L=open('list_chefe2.txt','w')
for i,(n,a,b) in enumerate(S):
    o=f'c20/{i:02d}_{n}.mov'
    if not os.path.exists(o):
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(a),'-t',f'{b-a:.3f}','-i',src(n),'-vf','fps=30000/1001,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,format=yuv422p10le','-af','volume=0,aresample=48000','-ac','2','-c:v','prores_ks','-profile:v','2','-c:a','pcm_s16le',o],check=True)
    L.write(f"file '{os.path.abspath(o)}'\n"); c.append(round(t,4))
    t+=float(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=duration','-of','csv=p=0',o],capture_output=True,text=True).stdout)
L.close(); subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i','list_chefe2.txt','-c','copy','montagem_chefe2.mov'],check=True)
def T(a,b,lines,cy=1420): return {"from":round(a,2),"to":round(b,2),"cy":cy,"lines":lines}
titles=[{"ready":True,"dark":True,"to":c[1]-0.15,"cy":1330,"lines":[["m","visita ao"],["o","Itaim"],["o","Paulista"]]},
 T(c[2]+0.2,c[4]-0.1,[["s","no"],["g","Jardim das Oliveiras"]]),
 T(c[5]+0.2,c[7]-0.1,[["s","visita ao"],["g","telecentro"]]),
 T(c[9]+0.2,c[10]-0.1,[["m","conhecendo"],["o","de perto"]],1380),
 T(c[10]+0.2,c[12]-0.1,[["s","final da Copa do"],["g","Piscinão Ninica"]])]
flash={c[2],c[5],c[9],c[10]}
P={"name":"chefe2","main":"montagem_chefe2.mov","fps":"30000/1001","sharpen":0.25,
 "shots":[[round(x+0.01,3),(1.0 if k%2==0 else 1.08),"flash" if x in flash else "soft"] for k,x in enumerate(c) if x>0],
 "titles":titles,"audio":{"lufs":-16}}
json.dump(P,open('projeto_chefe2.json','w'),ensure_ascii=False,indent=1); print('total',round(t,2)); print(c)
