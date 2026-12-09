import json,subprocess,os
S='/tmp/claude-0/s/952569266837/scratchpad'; J=S+'/natal_jpg'; V=S+'/natal_dl'
VID={'wv1':'WhatsApp_Video_2026-12-06_at_07.20.37.mp4','wv2':'WhatsApp_Video_2026-12-06_at_07.21.38.mp4','wv3':'WhatsApp_Video_2026-12-06_at_07.21.40.mp4','wv4':'WhatsApp_Video_2026-12-06_at_07.21.44.mp4'}
W=lambda s:f'WhatsApp_Image_2026-12-06_at_{s}'
# (tipo, fonte, inicio/pan, dur)
S_=[('v','wv2',0.2,3.2),('v','wv3',9.0,3.0),('f',W('07.20.40__2_'),'lr',2.0),('f',W('07.20.32'),'c',2.0),
    ('v','wv1',0.3,3.4),('f','IMG_3109','lr',2.0),('f','IMG_3093','rl',1.9),('f',W('07.20.38__3_'),'lr',1.9),
    ('f',W('07.20.40'),'rl',1.9),('f','IMG_3105','lr',1.9),('v','wv2',9.0,3.2),('f',W('07.21.46__1_'),'rl',2.0),
    ('f',W('07.21.41'),'c',1.8),('f',W('07.20.41__1_'),'c',1.8),('f',W('07.21.42'),'c',1.7),('f',W('07.20.41__2_'),'lr',1.9),
    ('v','wv4',0.2,4.2),('f',W('07.21.48'),'c',2.2),('f',W('07.21.47__1_'),'lr',3.6)]
VF='fps=30000/1001,setsar=1,format=yuv422p10le'
def run(a): subprocess.run(['ffmpeg','-nostdin','-v','error','-y']+a,check=True)
t=0; c=[]; L=open('list_nfotos.txt','w')
for i,(k,s,a,d) in enumerate(S_):
    o=f'c21/{i:02d}.mov'; enc=['-af','volume=0,aresample=48000','-ac','2','-c:v','prores_ks','-profile:v','2','-c:a','pcm_s16le',o]
    if not os.path.exists(o):
        if k=='v':
            run(['-ss',str(a),'-t',str(d),'-i',f'{V}/{VID[s]}','-vf','scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,'+VF]+enc)
        else:
            f=f'{J}/{s}.jpg'; from PIL import Image; w,h=Image.open(f).size; n=int(d*30000/1001)+1
            if a=='fit':  # horizontal: fundo desfocado + foto inteira
                fc=(f"[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3,eq=brightness=-0.08[b];"
                    f"[0:v]scale=1080:-2:flags=lanczos[f];[b][f]overlay=(W-w)/2:(H-h)/2,{VF}")
                run(['-loop','1','-t',str(d),'-i',f,'-f','lavfi','-t',str(d),'-i','anullsrc=r=48000:cl=stereo','-filter_complex',fc,'-map','1:a']+enc[:0]+['-c:v','prores_ks','-profile:v','2','-c:a','pcm_s16le','-shortest',o])
            else:
                x={'lr':f"(iw-1080)*n/{n}",'rl':f"(iw-1080)*(1-n/{n})",'c':"(iw-1080)/2"}[a]
                run(['-loop','1','-t',str(d),'-i',f,'-f','lavfi','-t',str(d),'-i','anullsrc=r=48000:cl=stereo','-filter_complex',
                     f"[0:v]scale=-2:1920:flags=lanczos,crop=1080:1920:'{x}':0,{VF}",'-map','1:a','-c:v','prores_ks','-profile:v','2','-c:a','pcm_s16le','-shortest',o])
    L.write(f"file '{os.path.abspath(o)}'\n"); c.append(round(t,4))
    t+=float(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=duration','-of','csv=p=0',o],capture_output=True,text=True).stdout)
L.close(); run(['-f','concat','-safe','0','-i','list_nfotos.txt','-c','copy','montagem_nfotos.mov'])
def T(a,b,lines,cy=1420): return {"from":round(a,2),"to":round(b,2),"cy":cy,"lines":lines}
titles=[{"ready":True,"dark":True,"to":c[2]-0.15,"cy":1330,"lines":[["m","Natal Solidário no"],["o","Jardim"],["o","Ganhembu"]]},
 T(c[4]+0.2,c[5]-0.1,[["s","presentes"],["g","para as crianças"]]),
 T(c[10]+0.2,c[11]-0.1,[["s","e a visita do"],["g","Papai Noel"]]),
 T(c[16]+0.2,c[18]-0.1,[["s","um Natal"],["g","de mais alegria"]]),
 T(c[18]+0.2,t-0.3,[["m","parceiros de quem"],["o","faz o bem"]],1380)]
flash={c[2],c[4],c[10],c[16],c[18]}
P={"name":"nfotos","main":"montagem_nfotos.mov","fps":"30000/1001","sharpen":0.2,
 "shots":[[round(x+0.01,3),(1.0 if k%2==0 else 1.06),"flash" if x in flash else "soft"] for k,x in enumerate(c) if x>0],
 "titles":titles,"audio":{"lufs":-16}}
json.dump(P,open('projeto_nfotos.json','w'),ensure_ascii=False,indent=1); print('total',round(t,2)); print(c)
