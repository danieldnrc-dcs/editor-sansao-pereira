import json,subprocess,glob,os
U='/root/.claude/uploads/b27a2940-9f87-5314-a7bf-b1552c711212'; D3='/tmp/claude-0/s/952569266837/scratchpad/drive3'
W='/tmp/claude-0/s/952569266837/scratchpad/edicao'
def src(n):
    if n=='mapa': return W+'/mapa_carrinho.mov'
    g=sorted(glob.glob(f'{U}/*IMG_{n}.mov'),key=os.path.getmtime)
    return g[-1] if g else f'{D3}/IMG_{n}.MOV'
def C(a,b,s,g): return (a,b,[["s",s],["g",g]])
# (clip, in, out, som, broll[(clip, ss, offset, dur)], legendas (t0,t1 no bruto), titulo do trecho)
S=[('5142',0.6,11.55,1,[('mapa',0,0.0,7.95)],
     [C(0.75,2.45,"do extremo leste","ao extremo sul"),C(2.5,5.6,"saímos de casa","às 6 horas da manhã"),
      C(5.85,8.5,"agora, por volta","das 17 horas"),C(8.85,11.5,"ainda estamos aqui no","extremo sul, ouvindo as pessoas")],None),
   ('5114',0.2,3.0,0,[],[],("hook",[["m","Natal Solidário no"],["o","Jardim"],["o","Ganhembu"]])),
   ('5105',1.5,4.5,0,[],[],None),
   ('5106',1.0,4.0,0,[],[],None),
   ('5123',1.0,4.3,0,[],[],("ao lado dos","voluntários do projeto")),
   ('5116',0.2,2.7,0,[],[],("presentes","para as crianças")),
   ('5117',0.5,3.4,0,[],[],("entrega","dos presentes")),
   ('5118',0.5,4.0,0,[],[],("e a visita do","Papai Noel")),
   ('5135',0.3,3.5,0,[],[],None),
   ('5110',3.5,7.0,0,[],[],("um Natal","de mais alegria")),
   ('5142',11.75,29.35,1,[('5134',0.2,0.1,1.75),('5121',0.5,3.75,2.7),('5127',0.8,6.45,2.9),('5119',2.0,9.35,3.2)],
     [C(11.9,13.6,"já participamos de","diversos eventos"),C(13.9,15.4,"é nisso que","nós acreditamos"),
      C(15.75,18.15,"estar perto das pessoas","da comunidade, da periferia"),C(18.3,20.95,"conversando, ouvindo","os problemas, ajudando"),
      C(21.25,24.2,"naquilo que está dentro das","nossas possibilidades"),C(24.7,26.4,"então, conte","conosco sempre"),
      C(26.7,29.2,"esse vereador amigo","Sansão Pereira. Forte abraço!")],None),
   ('5141',0.5,4.5,0,[],[],("end",[["m","parceiros de quem"],["o","faz o bem"]]))]
t=0; lst=open('list_natal_feed2.txt','w'); br=[]; TT=[]; cuts=[]; segs=[]
for i,(n,a,b,s,bro,caps,ti) in enumerate(S):
    o=f'c14/{i:02d}_{n}.mov'; d=b-a
    af=f"loudnorm=I=-20:TP=-2,aresample=48000,afade=t=in:d=0.04,afade=t=out:st={d-0.06:.3f}:d=0.06" if s else "volume=0,aresample=48000"
    if not os.path.exists(o):
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(a),'-t',f'{d:.3f}','-i',src(n),'-vf','fps=30000/1001,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,format=yuv422p10le','-af',af,'-ac','2','-c:v','prores_ks','-profile:v','2','-c:a','pcm_s16le',o],check=True)
    lst.write(f"file '{os.path.abspath(o)}'\n")
    real=float(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=duration','-of','csv=p=0',o],capture_output=True,text=True).stdout)
    cuts.append(round(t,4)); segs.append((t,real))
    for bn,ss,off,du in bro: br.append({"file":src(bn),"ss":ss,"at":round(t+off,3),"dur":du})
    for c0,c1,ln in caps: TT.append({"from":round(t+c0-a,3),"to":round(t+c1-a,3),"cy":1400,"step":0.1,"lines":ln})
    t+=real
lst.close(); subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i','list_natal_feed2.txt','-c','copy','montagem_natal_feed2.mov'],check=True)
for i,x in enumerate(S):
    ti=x[6]; s0,dur=segs[i]
    if not ti: continue
    if ti[0]=="hook": TT.append({"from":round(s0+0.15,2),"to":round(s0+dur*2-0.2,2),"cy":1330,"lines":ti[1]})
    elif ti[0]=="end": TT.append({"from":round(s0+0.2,2),"to":round(t-0.3,2),"cy":1380,"lines":ti[1]})
    else: TT.append({"from":round(s0+0.2,2),"to":round(s0+dur-0.1,2),"cy":1420,"lines":[["s",ti[0]],["g",ti[1]]]})
flash={cuts[1],cuts[10],cuts[11]}
P={"name":"natalfeed2","main":"montagem_natal_feed2.mov","fps":"30000/1001","sharpen":0.25,"broll":br,
 "shots":[[round(c+0.01,3),(1.0 if k%2==0 else 1.08),"flash" if c in flash else "soft"] for k,c in enumerate(cuts) if c>0],
 "titles":TT,"audio":{"lufs":-15}}
json.dump(P,open('projeto_natal_feed2.json','w'),ensure_ascii=False,indent=1)
print('total',round(t,2)); print('cortes',cuts)
