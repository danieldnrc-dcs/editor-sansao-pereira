"""Motor de edição do padrão Sansão Pereira. Tudo sai de um projeto.json (formato em references/projeto.md).
Uso (rodar de dentro de WORK, com PATH apontando para WORK/bin):
  editor.py projeto.json check                 lista as frases com tempos e marca as curtas
  editor.py projeto.json frames 0.5,7.3 a.jpg  quadros de teste (tempos da linha do tempo final)
  editor.py projeto.json audio                 monta audio/<nome>_mix.wav
  editor.py projeto.json render saida.mp4      renderiza (rode `audio` antes) e gera saida-celular.mp4
"""
import json,os,subprocess,sys,wave,re,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
P=json.load(open(sys.argv[1])); CMD=sys.argv[2]; NAME=P.get("name","video")
SKD=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FONTS=SKD+"/assets/fonts/"
MAIN=P["main"]; W,H=1080,1920; SR=48000; FPS=eval(str(P.get("fps","30000/1001"))); LOOK=P.get("look",True)
def probe_dur(p): return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p],capture_output=True,text=True).stdout.strip())
SEGS=[tuple(s) for s in P.get("segs",[])] or [(0.0,probe_dur(MAIN))]
NF=[int(round((b-a)*FPS)) for a,b in SEGS]; CUM=np.concatenate([[0],np.cumsum(NF)]); TOTAL=int(CUM[-1]); DUR=TOTAL/FPS; SEGTL=[float(c/FPS) for c in CUM]
def tl(src):
    """tempo do bruto principal -> tempo da linha do tempo final (None se caiu num corte)"""
    for (a,b),s0 in zip(SEGS,SEGTL):
        if a-0.02<=src<=b+0.02: return s0+min(max(src,a),b)-a
    return None
def T(x):   # aceita número (tempo do bruto) ou {"tl": tempo final}
    return x["tl"] if isinstance(x,dict) else tl(x)
# ---------- abertura com foco / óculos
FOCT=[(tl(a),b) for a,b in P.get("focus",{}).get("points",[]) if tl(a) is not None]; FEND=FOCT[-1][0] if FOCT else -1; BMAX=max([b for _,b in FOCT],default=1)
def blur_at(t): return float(np.interp(t,[a for a,_ in FOCT],[b for _,b in FOCT])) if FOCT and t<FEND else 0.0
G0=tl(P["focus"]["glasses_from"]) if FOCT and P.get("focus",{}).get("glasses_from") is not None else None
def glasses(t):
    if G0 is None or not(G0<=t<FEND+0.22): return None
    u=(t-G0)/(FEND-G0)
    if u<=1: e=u*u*(3-2*u); sc=0.42*np.exp(np.log(2.75/0.42)*e**1.6); a=min(1,(t-G0)/0.25); cy=980-200*e
    else: q=(t-FEND)/0.22; sc=2.75*(1+1.6*q); a=1-q; cy=780
    cx=540+10*np.sin(u*5.0)*(1-min(u,1))
    lens=Image.new("L",(W,H),0); rim=Image.new("L",(W,H),0); dl=ImageDraw.Draw(lens); dr=ImageDraw.Draw(rim)
    hw,hh,off,rad,th=150*sc,112*sc,186*sc,58*sc,max(3,15*sc)
    for sgn in (-1,1):
        x0,y0,x1,y1=cx+sgn*off-hw,cy-hh,cx+sgn*off+hw,cy+hh
        dl.rounded_rectangle((x0,y0,x1,y1),rad,fill=255)
        dr.rounded_rectangle((x0-th/2,y0-th/2,x1+th/2,y1+th/2),rad+th/2,outline=255,width=int(round(th)))
        ex=cx+sgn*(off+hw+th/2); dr.line((ex,cy-hh*0.55,ex+sgn*120*sc,cy-hh*0.75),fill=255,width=int(round(th*0.95)))
    dr.arc((cx-(off-hw)-th,cy-hh*0.62,cx+(off-hw)+th,cy+hh*0.10),200,340,fill=255,width=int(round(th*0.9)))
    f=lambda im,sg:cv2.GaussianBlur(np.asarray(im).astype(np.float32)/255,(0,0),sg)[...,None]
    return f(lens,2.0),f(rim,1.2)*a,a
# ---------- cobertura, fotos, planos
BR=[]
for b in P.get("broll",[]):
    t0=T(b["at"])
    if t0 is None: continue
    BR.append(dict(file=b["file"],ss=b.get("ss",0),sp=b.get("speed",1),t0=t0,d=b["dur"],p=None,last=None,f0=int(round(t0*FPS)),f1=int(round((t0+b["dur"])*FPS))))
PH=[dict(file=p["file"],label=p.get("label",""),a=T(p["from"]),b=T(p["to"])) for p in P.get("photos",[]) if T(p["from"]) is not None and T(p["to"]) is not None]   # o que cai num corte é ignorado
PHF=[(int(round(p["a"]*FPS)),int(round(p["b"]*FPS))) for p in PH]
SH=[(0.0,1.0,None)]+sorted([(T(s[0]),s[1],s[2]) for s in P.get("shots",[]) if T(s[0]) and T(s[0])>0.2])
SHF=[int(round(a*FPS)) for a,_,_ in SH]
def covered(a,b): return sum(max(0,min(b,x["t0"]+x["d"])-max(a,x["t0"])) for x in BR)+sum(max(0,min(b,p["b"])-max(a,p["a"])) for p in PH)
# ---------- texto
def sans(sz,wt=700):
    f=ImageFont.truetype(FONTS+"InstrumentSans.ttf",sz); f.set_variation_by_axes([100,wt]); return f
serif=lambda sz,wt=0:ImageFont.truetype(FONTS+"InstrumentSerif-400i.ttf",sz)
LIME=tuple(P.get("accent",[200,242,10])); WHITE=(255,255,255); CREAM=(252,246,232)
# classe: (fonte, corpo, cor, entrelinha, entreletra). s pequena · m média · t título branco · b título grande · o destaque grande · g destaque médio · v versículo · r referência · x crédito
C={"x":(sans,38,WHITE,1.40,0.0),"s":(sans,50,WHITE,1.30,-0.02),"m":(sans,76,WHITE,1.16,-0.035),"t":(sans,100,WHITE,1.06,-0.04),"b":(sans,140,WHITE,0.99,-0.045),
   "o":(sans,154,LIME,0.98,-0.045),"g":(sans,112,LIME,1.05,-0.04),"v":(serif,76,CREAM,1.14,0.0),"r":(sans,34,LIME,1.5,0.14)}
BIG="mtbogv"; MAXW=P.get("maxw",940); CY_V=P.get("cy_main",1270); CY_B=P.get("cy_cover",1320); MINW=P.get("min_word",0.75); HALO=P.get("halo",0.36)
ZONES=[(T(z[0]) or 0,T(z[1]) or DUR,z[2]) for z in P.get("zones",[])]   # faixas de tempo com altura própria do texto
def cy_for(a,b):
    if covered(a,b)>0.5*(b-a): return CY_B
    best=max(ZONES,key=lambda z:max(0,min(b,z[1])-max(a,z[0])),default=None)
    return best[2] if best and min(b,best[1])-max(a,best[0])>0.5*(b-a) else CY_V
def tlen(txt,font,tr): return sum(font.getlength(c)+tr for c in txt)-tr
BL=[0,2,4,7,11,16]
def sprite(txt,font,col,track=0):
    l,t,rr,b=font.getbbox(txt); pad=70; rr=l+int(np.ceil(tlen(txt,font,track)))+4; size=(rr-l+2*pad,b-t+2*pad)
    m=Image.new("L",size,0); dr=ImageDraw.Draw(m); x=pad-l
    for c in txt: dr.text((x,pad-t),c,font=font,fill=255); x+=font.getlength(c)+track
    halo=m.filter(ImageFilter.GaussianBlur(28)).point(lambda v:int(min(255,v*1.5)*HALO)); res=[]   # sombra: só um halo difuso
    for bl in BL:
        mm=m.filter(ImageFilter.GaussianBlur(bl)) if bl else m
        im=Image.new("RGBA",size,(0,0,0,0)); im.paste((0,0,0,255),mask=halo); im.paste(col+(255,),mask=mm); res.append(np.asarray(im).astype(np.float32)/255)
    return res,(l,t,pad)
def layout(cls,words):
    mk,sz,col,lhr,trk=C[cls]
    while True:
        font=mk(sz,600 if cls=="x" else 700); tr=trk*sz; gap=font.getlength(" ")*1.05+tr; wd=[tlen(w,font,tr) for w in words]; tot=sum(wd)+gap*(len(words)-1)
        if tot<=MAXW: return font,col,sz*lhr,tr,gap,wd,tot
        sz=int(sz*0.95)
def build(lines,cy,start,end,minw):
    L=[layout(c,[x["t"] for x in ws]) for c,ws in lines]; y=cy-sum(l[2] for l in L)/2; items=[]
    for (cls,ws),(font,col,lh,tr,gap,wd,tot) in zip(lines,L):
        x=(W-tot)/2; asc=font.getmetrics()[0]; base=y+lh*0.5+font.size*0.36
        for tk,w_ in zip(ws,wd):
            spr,(l,t,pad)=sprite(tk["t"],font,col,tr); items.append(dict(spr=spr,x=int(round(x+l-pad)),y=int(round(base-asc+t-pad)),s=tk["s"],big=cls in BIG,w=tk["t"])); x+=w_+gap
        y+=lh
    lim=end-minw
    for it in reversed(items): it["s"]=max(start,min(it["s"],lim)); lim=it["s"]-0.06
    for a_,b_ in zip(items,items[1:]): b_["s"]=max(b_["s"],a_["s"]+0.05)
    return dict(items=items,start=start,end=end)
groups=[]
if P.get("words"):
    r=json.load(open(P["words"])); WS=[w for s in r["segments"] for w in s["words"]]
    FIX={int(k):v for k,v in P.get("fix",{}).items()}; EMP={int(k):v for k,v in P.get("emp",{}).items()}; ENDS=set(P.get("ends",[])); KEEP=set(P.get("keepcap",[]))|{"Deus","Jesus","Senhor","Sansão","Pereira","São","Paulo"}
    cls_of={}
    for k,(n,c) in EMP.items():
        for j in range(k,k+n): cls_of[j]=(k,c)
    toks=[]; i=P.get("first",0)
    while i<len(WS):
        w=WS[i]; raw=w["word"].strip(); n=1; txt=raw
        if i in FIX: txt,n=FIX[i]
        t0=tl(w["start"]); t1=tl(WS[min(i+n,len(WS))-1]["end"]) if t0 is not None else None
        if t0 is not None and t1 is None: t1=t0+0.3
        brk=raw[-1:] in ".,?!" or (i+n<len(WS) and WS[i+n]["start"]-WS[i+n-1]["end"]>0.35)
        if txt is not None and t0 is not None:
            d=txt.rstrip(".,"); d0=d.rstrip("?!"); d=d if (d0 in KEEP or d[:1].isdigit()) else d[:1].lower()+d[1:]
            toks.append(dict(t=d,s=t0,e=t1,i=i,brk=brk,emp=cls_of.get(i)))
        i+=n
    phr=[]; cur=[]
    for a,tk in enumerate(toks):
        cur.append(tk); nxt=toks[a+1] if a+1<len(toks) else None
        same=nxt is not None and tk["emp"] and nxt["emp"] and tk["emp"][0]==nxt["emp"][0]
        end=(tk["i"] in ENDS) if ENDS else (not same and (tk["brk"] or len(cur)>=6))
        if nxt is None or end or nxt["s"]-tk["e"]>1.2: phr.append(cur); cur=[]
    st=[max(0,p[0]["s"]-0.08) for p in phr]; en=[min(p[-1]["e"]+0.9,phr[k+1][0]["s"]-0.06) if k+1<len(phr) else min(DUR-0.2,p[-1]["e"]+0.9) for k,p in enumerate(phr)]
    for k in range(len(phr)-1):      # frase com destaque fica mais tempo, atrasando um pouco a seguinte
        if any(t["emp"] for t in phr[k]):
            want=phr[k][-1]["s"]+1.25
            if en[k]<want:
                ne=min(want,en[k]+0.30,en[k+1]-0.95)
                if ne>en[k]: en[k]=ne; st[k+1]=ne+0.02
    for k,p in enumerate(phr):
        lines=[]; cur=[]; key=None
        def flush():
            global cur
            if not cur: return
            c=key[0]
            if c=="s":
                ln=[]
                for tk in cur:
                    if ln and len(" ".join(x["t"] for x in ln+[tk]))>24: lines.append(("s",ln)); ln=[]
                    ln.append(tk)
                if ln: lines.append(("s",ln))
            elif c in "bo" and len(cur)>=2 and len(" ".join(x["t"] for x in cur))>11:   # título longo empilha em duas linhas
                h=(len(cur)+1)//2; lines.append((c,cur[:h])); lines.append((c,cur[h:]))
            else: lines.append((c,cur))
            cur=[]
        for tk in p:
            kk=(tk["emp"][1],tk["emp"][0]) if tk["emp"] else ("s",None)
            if kk!=key: flush(); key=kk
            cur.append(tk)
        flush(); groups.append(build(lines,cy_for(st[k],en[k]),st[k],en[k],MINW))
TITLES=[]      # títulos fixos: gancho, crédito, versículo, texto sem fala
for t_ in P.get("titles",[]):
    a=T(t_["from"]) if t_.get("from") is not None else 0.0; b=T(t_["to"]) if t_.get("to") is not None else DUR-0.2
    if a is None or b is None: print("aviso: título fora dos trechos mantidos, ignorado:",t_["lines"][0][1]); continue
    step=t_.get("step",0.14); k=0; lines=[]
    for cls,txt in t_["lines"]:
        ws=[]
        for w in txt.split(): ws.append(dict(t=w,s=(a-1.0 if t_.get("ready") else a+k))); k+=0.04 if cls=="x" else step
        lines.append((cls,ws))
    g=build(lines,t_.get("cy",CY_V),a-1.0 if t_.get("ready") else a,b,0); g["dark"]=t_.get("dark",False); TITLES.append(g)
if TITLES and groups:     # a fala não disputa com um título fixo grande: some enquanto ele está na tela
    for tg in TITLES:
        if tg["dark"]: groups=[g for g in groups if not(g["start"]<tg["end"]-0.3 and g["end"]>tg["start"]+0.3)]
def report():
    bad=0
    for g in groups:
        vis=min(g["end"]-it["s"] for it in g["items"]); d=g["end"]-g["start"]; f=d<0.85 or vis<0.65; bad+=f
        print(f"{g['start']:6.2f}-{g['end']:6.2f} {d:.2f} {vis:.2f} {' '.join(('['+it['w']+']') if it['big'] else it['w'] for it in g['items'])}{'  <-- curto' if f else ''}")
    print(f"duração {DUR:.2f}s · {len(groups)} frases · {bad} curtas · cobertura {len(BR)} · fotos {len(PH)}")
ease=lambda u:1-(1-min(max(u,0),1))**3
def blit(fr,spr,x,y,a):
    h,w=spr.shape[:2]; x0,y0=max(x,0),max(y,0); x1,y1=min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0 or a<=0.003: return
    s_=spr[y0-y:y1-y,x0-x:x1-x]; al=s_[...,3:4]*a; fr[y0:y1,x0:x1]=fr[y0:y1,x0:x1]*(1-al)+s_[...,:3]*al
def pick(sprs,b): return sprs[int(np.argmin([abs(b-x) for x in BL]))]
def draw(fr,g,t):
    if not(g["start"]<=t<g["end"]+0.01): return
    o=ease((t-(g["end"]-0.16))/0.16)
    for it in g["items"]:      # cada palavra entra desfocada e sobe até focar
        d=0.34 if it["big"] else 0.24; e=ease((t-it["s"]+0.06)/d)
        blit(fr,pick(it["spr"],16*(1-e)**1.3+10*o),it["x"],it["y"]+int((22 if it["big"] else 14)*(1-e)),min(1,e*1.4)*(1-o))
# ---------- som
def lufs(p):
    rr=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",p,"-af","ebur128","-f","null","-"],capture_output=True,text=True).stderr; return float(re.findall(r"I:\s+(-?[\d.]+) LUFS",rr)[-1])
def ld(p):
    w=wave.open(p); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float64)/32768; return a.reshape(-1,w.getnchannels()).mean(1)
def audio():
    A=P.get("audio",{}); os.makedirs("audio",exist_ok=True); fc=""
    for i,((a,b),n) in enumerate(zip(SEGS,NF)):
        d=n/FPS; fc+=f"[0:a]atrim=start={a}:duration={d:.5f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={d-0.03:.5f}:d=0.03[a{i}];"
    fc+="".join(f"[a{i}]" for i in range(len(SEGS)))+f"concat=n={len(SEGS)}:v=0:a=1[o]"
    raw=f"audio/{NAME}_raw.wav"; subprocess.run(["ffmpeg","-y","-v","error","-i",MAIN,"-filter_complex",fc,"-map","[o]","-ac","1","-ar",str(SR),"-c:a","pcm_s16le",raw],check=True)
    if A.get("isolate"):       # menos reverb: voz isolada misturada com um pouco do original para não ficar seca
        subprocess.run(["iso",raw,f"audio/{NAME}_iso.wav"],check=True,capture_output=True)
        subprocess.run(["ffmpeg","-y","-v","error","-i",f"audio/{NAME}_iso.wav","-ac","1","-ar",str(SR),"-c:a","pcm_s16le",f"audio/{NAME}_iso2.wav"],check=True)
        r_=ld(raw); x_=ld(f"audio/{NAME}_iso2.wav"); L_=min(len(r_),SR*20); N_=2*L_; c_=np.fft.irfft(np.fft.rfft(x_[:L_],N_)*np.conj(np.fft.rfft(r_[:L_],N_))); lag=int(np.argmax(c_)); lag=lag-N_ if lag>N_//2 else lag; lag=max(lag,0)
        x_=x_[lag:lag+len(r_)]; x_=np.pad(x_,(0,len(r_)-len(x_))); wet=float(A["isolate"]) if A["isolate"] is not True else 0.9
        bl=wet*x_*np.sqrt((r_**2).mean())/max(1e-6,np.sqrt((x_**2).mean()))+(1-wet)*r_; bl=bl/np.abs(bl).max()*0.5
        with wave.open(raw,"wb") as w_: w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(SR); w_.writeframes((bl*32767).astype(np.int16).tobytes())
        print("voz isolada, atraso compensado %.0f ms"%(lag/SR*1000))
    g=6.0; tgt=A.get("lufs",-14)
    for _ in range(6):
        subprocess.run(["ffmpeg","-y","-v","error","-i",raw,"-af",f"highpass=f=85,acompressor=threshold=-24dB:ratio=2.5:attack=12:release=160:makeup=3dB,volume={g}dB,alimiter=limit=0.87:attack=4:release=60:level=false","-c:a","pcm_s16le",f"audio/{NAME}_voice.wav"],check=True)
        I=lufs(f"audio/{NAME}_voice.wav")
        if abs(I-tgt)<0.2: break
        g+=tgt-I
    v=ld(f"audio/{NAME}_voice.wav"); n=len(v); t=np.arange(n)/SR; rng=np.random.default_rng(4); db=lambda q:10**(q/20)
    def bp(xx,lo,hi):
        X=np.fft.rfft(xx); f=np.fft.rfftfreq(len(xx),1/SR); return np.fft.irfft(X/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4),len(xx))
    if FOCT:   # som abafado enquanto a imagem está fora de foco
        m=int((FEND+0.1)*SR); muff=bp(v[:m],60,700); k=(np.interp(np.arange(m),np.arange(0,m,480),np.array([blur_at(q) for q in t[:m:480]]))/BMAX)**0.7; v[:m]=v[:m]*(1-0.8*k)+muff*k*1.5
    norm=lambda xx,d:xx/np.max(np.abs(xx))*db(d); L=v.copy(); R=v.copy()
    def put(buf,xx,at):
        i=int(at*SR)
        if i<0: xx=xx[-i:]; i=0
        e=min(len(buf),i+len(xx))
        if e>i: buf[i:e]+=xx[:e-i]
    def whoosh(dur,lo,hi,level,peak=0.8):
        mm=int(dur*SR); u=np.arange(mm)/mm; env=np.where(u<peak,(u/peak)**2.2,((1-u)/(1-peak))**1.5); return norm(bp(rng.standard_normal(mm),lo,hi)*env,level),int(peak*mm)/SR
    def boom(level,f0=58):
        mm=int(1.3*SR); ti=np.arange(mm)/SR; return norm(np.sin(2*np.pi*(f0*ti-9*ti*ti*np.exp(-ti*2)))*np.exp(-ti/0.33)*np.minimum(1,ti/0.006)+0.25*bp(rng.standard_normal(mm),80,900)*np.exp(-ti/0.05),level)
    def tone(f,dur,level):
        mm=int(dur*SR); ti=np.arange(mm)/SR; return norm(np.sin(2*np.pi*f*ti)*np.exp(-ti/(dur/4))*np.minimum(1,ti/0.004),level)
    if A.get("sfx",True) and LOOK:
        if FOCT:
            xx,pk=whoosh(1.5 if G0 else 0.7,250,4500,-18,0.95); put(L,xx,FEND-pk); put(R,np.roll(xx,200),FEND-pk); b_=boom(-13); put(L,b_,FEND); put(R,b_,FEND); put(L,tone(1760,0.6,-24),FEND); put(R,tone(1760,0.6,-24),FEND)
        if any(tg.get("ready") for tg in TITLES): b_=boom(-15); put(L,b_,0.05); put(R,b_,0.05)
        for a_,z_,t_ in SH[1:]:
            xx,pk=whoosh(0.4,700,5000,-30,0.75); put(L,xx,a_-pk); put(R,xx*0.8,a_-pk)
            if t_=="flash": xx,pk=whoosh(0.55,500,7000,-22); put(L,xx,a_-pk); put(R,np.roll(xx,200),a_-pk); b_=boom(-14); put(L,b_,a_); put(R,b_,a_)
        for q in [b["t0"] for b in BR]+[p["a"] for p in PH]:
            xx,pk=whoosh(0.38,900,6000,-28,0.75); put(L,xx*0.8,q-pk); put(R,xx,q-pk)
    if A.get("music"):        # trilha enviada pelo usuário: baixa sob a voz, com fade
        subprocess.run(["ffmpeg","-y","-v","error","-ss",str(A.get("music_at",0)),"-i",A["music"],"-t",str(DUR+1),"-ac","2","-ar",str(SR),"-c:a","pcm_s16le",f"audio/{NAME}_mus.wav"],check=True)
        w=wave.open(f"audio/{NAME}_mus.wav"); mu=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float64).reshape(-1,2)/32768; mu=np.pad(mu,((0,max(0,n-len(mu))),(0,0)))[:n]
        mu*=db(A.get("music_db",-27))/max(1e-6,np.sqrt((mu**2).mean())); env=np.minimum(1,t/1.0)*np.clip((DUR-t)/1.5,0,1); L+=mu[:,0]*env; R+=mu[:,1]*env
    fo=np.clip((DUR-t)/0.5,0,1); L*=fo*db(-2.3); R*=fo*db(-2.3)       # voz mono nos dois canais mede +3 dB
    with wave.open(f"audio/{NAME}_mix.wav","wb") as w2:
        w2.setnchannels(2); w2.setsampwidth(2); w2.setframerate(SR); w2.writeframes((np.clip(np.stack([L,R],1),-1,1)*32767).astype(np.int16).tobytes())
    print("mix",lufs(f"audio/{NAME}_mix.wav"),"LUFS · duração",round(n/SR,2))
# ---------- imagem
def plate(path,label):
    im=cv2.cvtColor(cv2.imread(path),cv2.COLOR_BGR2RGB).astype(np.float32)/255; h,w=im.shape[:2]
    s=max(W/w,H/h)*1.08; bg=cv2.resize(im,(int(w*s),int(h*s))); y0=(bg.shape[0]-H)//2; x0=(bg.shape[1]-W)//2; bg=cv2.GaussianBlur(bg[y0:y0+H,x0:x0+W],(0,0),28)*0.34
    cw=1000; card=cv2.resize(im,(cw,int(h*cw/w)),interpolation=cv2.INTER_AREA); ch=min(card.shape[0],760); oy=(card.shape[0]-ch)//2; card=card[oy:oy+ch]
    m=Image.new("L",(cw,ch),0); ImageDraw.Draw(m).rounded_rectangle((0,0,cw-1,ch-1),28,fill=255); m=np.asarray(m).astype(np.float32)[...,None]/255; cx,cyc=(W-cw)//2,640-ch//2
    sh=np.zeros((H,W),np.float32); sh[cyc+18:cyc+ch+18,cx:cx+cw]=m[...,0]; sh=cv2.GaussianBlur(sh,(0,0),30)[...,None]*0.55
    fr=bg*(1-sh); fr[cyc:cyc+ch,cx:cx+cw]=fr[cyc:cyc+ch,cx:cx+cw]*(1-m)+card*m
    if label: f=sans(30); spr,(l,t,pad)=sprite(label.upper(),f,LIME,0.14*30); blit(fr,spr[0],(W-spr[0].shape[1])//2,cyc+ch+34-pad,1)
    return fr
def render(out,only=None):
    PL=[plate(p["file"],p["label"]) for p in PH]
    x=np.linspace(-1,1,W)[None,:]; y=np.linspace(-1,1,H)[:,None]
    r2=np.sqrt((x/1.05)**2+((y+0.05)/1.15)**2); v=np.clip((r2-0.55)/0.7,0,1); v=v*v*(3-2*v); vig=(1-P.get("vignette",0.24)*v).astype(np.float32)[...,None]
    low=(1-P.get("text_shade",0.30)*np.clip((np.arange(H)-950)/700,0,1)**1.2).astype(np.float32)[:,None,None]
    hookg=(1-0.5*np.clip((np.arange(H)-1000)/500,0,1)**1.3).astype(np.float32)[:,None,None]; FL=np.array([1.0,0.975,0.93],np.float32); ZC=P.get("zoom_center_y",700)
    eq=P.get("eq","contrast=1.07:saturation=1.08:gamma=1.02"); us=f"unsharp=5:5:{P['sharpen']}," if P.get("sharpen") else ""
    VF=f"fps={FPS},scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,"+(us+f"eq={eq}," if LOOK else "")+"format=rgb24"
    def reader(path,ss,dur,sp=1.0): return subprocess.Popen(["ffmpeg","-v","error","-ss",f"{ss:.4f}","-t",f"{dur*sp+0.6:.4f}","-i",path,"-vf",(f"setpts={1/sp}*PTS," if sp!=1 else "")+VF,"-f","rawvideo","-"],stdout=subprocess.PIPE)
    def rd(p):
        buf=p.stdout.read(W*H*3); return np.frombuffer(buf,np.uint8).reshape(H,W,3) if len(buf)==W*H*3 else None
    enc=None
    if only is None:
        enc=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"audio/{NAME}_mix.wav"]+(["-vf","noise=alls=3:allf=t"] if LOOK else [])+
          ["-c:v","libx264","-preset","slow","-crf","19","-maxrate","12M","-bufsize","24M","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",out],stdin=subprocess.PIPE)
    want=set(int(round(q*FPS)) for q in only) if only else None; shots=[]; n=0
    for (a,b),nf in zip(SEGS,NF):
        p=reader(MAIN,a,nf/FPS); lastm=None
        for j in range(nf):
            f=rd(p); lastm=f if f is not None else lastm; t=n/FPS
            br=next((q for q in BR if q["f0"]<=n<q["f1"]),None); img=lastm
            if br is not None:
                if br["p"] is None: br["p"]=reader(br["file"],br["ss"],br["d"],br["sp"])
                f2=rd(br["p"]); br["last"]=f2 if f2 is not None else br["last"]; img=br["last"] if br["last"] is not None else lastm
            if (want is None or n in want) and img is not None:
                fr=img.astype(np.float32)/255
                if LOOK:
                    bl=blur_at(t); k=max(i for i,c in enumerate(SHF) if n>=c); zb,tr=SH[k][1],SH[k][2]; f0=SHF[k]; f1=SHF[k+1] if k+1<len(SHF) else TOTAL
                    if br is not None: zb=1.0; f0,f1=br["f0"],br["f1"]; tr="soft"
                    z=zb+0.04*(n-f0)/max(1,f1-f0)+0.06*bl/BMAX
                    M=np.float32([[z,0,(1-z)*540],[0,z,(1-z)*ZC]]); fr=cv2.warpAffine(fr,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); sharp=fr
                    if bl>0.4:
                        sm=cv2.resize(fr,(W//4,H//4),interpolation=cv2.INTER_AREA); sm=cv2.GaussianBlur(sm,(0,0),bl/4); fr=cv2.resize(sm,(W,H),interpolation=cv2.INTER_LINEAR)*(1+0.10*bl/BMAX)
                    gl=glasses(t)
                    if gl is not None:      # através das lentes a imagem já está nítida
                        lm,rm,ga=gl; lm=lm*np.clip(1-rm*3,0,1); fr=fr*(1-lm*ga)+np.clip(sharp*1.04+0.015,0,1)*lm*ga
                        hl=np.clip(1-np.abs((np.arange(W)[None,:,None]+np.arange(H)[:,None,None]*0.6-(600+900*((t-G0)/(FEND-G0))))/160.0),0,1)
                        fr=fr+lm*ga*hl*0.10; fr=fr*(1-rm*0.94)+np.array([0.05,0.045,0.04],np.float32)*rm*0.94
                    fr=fr*vig*low; dn=n-f0
                    if n>5:
                        if tr=="flash":
                            if dn==0: fr=np.ones_like(fr)*FL
                            elif dn<=7: fr=fr*(1+0.7*(1-dn/7)**2)+0.14*(1-dn/7)**2
                        elif tr=="soft" and dn<=6: fr=fr*(1+0.45*(1-dn/6)**2)+0.06*(1-dn/6)**2
                        if k+1<len(SH) and SH[k+1][2]=="flash" and f1-n==1 and br is None: fr=fr*1.5+0.12
                    if FOCT and 0<=t-FEND<=0.35: q=1-(t-FEND)/0.35; fr=fr*(1+0.5*q*q)+0.10*q*q
                    pi=next((i for i,(a_,b_) in enumerate(PHF) if a_<=n<b_),None)
                    if pi is not None:      # foto em placa sobre ela mesma desfocada
                        a_,b_=PHF[pi]; zz=1.0+0.05*(n-a_)/max(1,b_-a_); pf=cv2.warpAffine(PL[pi],np.float32([[zz,0,(1-zz)*540],[0,zz,(1-zz)*640]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
                        al=1.0
                        if pi==0 or PHF[pi-1][1]!=a_: al=min(al,ease((n-a_+1)/5))
                        if pi==len(PHF)-1 or PHF[pi+1][0]!=b_: al=min(al,ease((b_-n)/5))
                        d2=n-a_
                        if d2<=6: pf=pf*(1+0.5*(1-d2/6)**2)+0.05*(1-d2/6)**2
                        fr=fr*(1-al)+pf*al
                    for tg in TITLES:
                        if tg["dark"] and tg["start"]-0.1<=t<tg["end"]+0.2: fr=fr*(1-(1-hookg)*(1-ease((t-(tg["end"]-0.25))/0.4)))
                for g in groups: draw(fr,g,t)
                for tg in TITLES: draw(fr,tg,t)
                if LOOK: fr*=max(0,min(1,(DUR-t)/0.45))
                o=(np.clip(fr,0,1)*255+0.5).astype(np.uint8)
                if enc: enc.stdin.write(o.tobytes())
                else: shots.append(cv2.cvtColor(o,cv2.COLOR_RGB2BGR))
            n+=1
        p.kill()
    if enc:
        enc.stdin.close(); enc.wait(); cel=out[:-4]+"-celular.mp4"; br_=max(1200,min(5000,int(27e6*8/DUR/1000)-160))   # versão leve, abaixo de ~30 MB
        subprocess.run(["ffmpeg","-y","-v","error","-i",out,"-c:v","libx264","-preset","medium","-crf","23","-maxrate",f"{br_}k","-bufsize",f"{2*br_}k","-c:a","aac","-b:a","128k","-movflags","+faststart",cel],check=True)
        print("ok",out,"e",cel)
    else: cv2.imwrite(out,cv2.resize(np.hstack(shots),None,fx=0.4,fy=0.4,interpolation=cv2.INTER_AREA)); print("quadros",out)
if CMD=="check": report()
elif CMD=="audio": audio()
elif CMD=="frames": render(sys.argv[4],[float(x) for x in sys.argv[3].split(",")])
elif CMD=="render":
    if not os.path.exists(f"audio/{NAME}_mix.wav"): audio()
    report(); render(sys.argv[3])
