import json,math,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
M='/tmp/claude-0/s/952569266837/scratchpad/mapa/distritos.geojson'
FACE='/root/.claude/uploads/b27a2940-9f87-5314-a7bf-b1552c711212/c0f3cd77-image.jpg'
FONT='/home/user/editor-sansao-pereira/assets/fonts/InstrumentSans.ttf'
OUT=sys.argv[1]; ONLY=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else None
LIME=(200,242,10); SS=2; WW,HH=1080,1920
LON0,LAT0=-46.63,-23.60; COS=math.cos(math.radians(23.6))
def wp(lon,lat): return np.array([(lon-LON0)*COS*111320,(lat-LAT0)*111320,0.0])
D=json.load(open(M))['features']
DIST={}
for f in D:
    g=f['geometry']; cs=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    ps=[]
    for p in cs:
        r=p[0]; st=max(1,len(r)//90); pts=np.array([wp(x,y) for x,y in r[::st]]); ps.append(pts)
    DIST[f['properties']['ds_nome']]=ps
def centroid(name):
    p=max(DIST[name],key=len)[:,:2]; x,y=p[:,0],p[:,1]; xs,ys=np.roll(x,-1),np.roll(y,-1)
    c=x*ys-xs*y; a=c.sum()/2; return np.array([((x+xs)*c).sum()/(6*a),((y+ys)*c).sum()/(6*a),0])
P0=centroid('ITAIM PAULISTA'); P1=centroid('SAO MIGUEL'); G=wp(-46.690,-23.755)
C1=wp(-46.47,-23.71)
path=[P0+(P1-P0)*i/40 for i in range(41)]+[(1-u)**2*P1+2*(1-u)*u*C1+u*u*G for u in np.linspace(0,1,201)[1:]]
path=np.array(path); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]); seg1=L[40]
ease=lambda u:0 if u<=0 else 1 if u>=1 else u*u*(3-2*u)
def dist_at(t):
    if t<0.45: return 0
    if t<1.55: return seg1*ease((t-0.45)/1.1)
    return seg1+(L[-1]-seg1)*ease((t-1.55)/3.95)
def at(d):
    i=int(np.searchsorted(L,d)); i=max(1,min(i,len(L)-1)); u=(d-L[i-1])/max(L[i]-L[i-1],1e-9)
    return path[i-1]+(path[i]-path[i-1])*min(max(u,0),1),i
# camera keyframes: t, dist, pitch, yaw(deg, 0 = olhando para o norte)
CK=[(0,10500,42,292),(1.5,11500,46,275),(3.3,30000,58,232),(5.5,12500,44,208),(8.0,10000,38,192)]
def cam(t):
    for (t0,*a),(t1,*b) in zip(CK,CK[1:]):
        if t<=t1: u=ease((t-t0)/(t1-t0)); return [x+(y-x)*u for x,y in zip(a,b)]
    return CK[-1][1:]
FOC=1250; CX,CY=540,880
def setup(t):
    dist,pitch,yaw=cam(t); T,_=at(dist_at(t)); T=T.copy()
    if t>5.5: T=G.copy()
    p,y=math.radians(pitch),math.radians(yaw); h=np.array([math.sin(y),math.cos(y),0])
    C=T-h*dist*math.cos(p)+np.array([0,0,dist*math.sin(p)])
    f=(T-C)/np.linalg.norm(T-C); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f)
    return C,r,u,f
NEAR=200
def tocam(P,cm):
    C,r,u,f=cm; d=P-C; return np.stack([d@r,d@u,d@f],axis=-1)
def proj(Q): return np.stack([CX+FOC*Q[...,0]/Q[...,2],CY-FOC*Q[...,1]/Q[...,2]],axis=-1)*SS
def clip(Q):
    out=[]; n=len(Q)
    for i in range(n):
        a,b=Q[i],Q[(i+1)%n]; ia,ib=a[2]>=NEAR,b[2]>=NEAR
        if ia: out.append(a)
        if ia!=ib: u=(NEAR-a[2])/(b[2]-a[2]); out.append(a+(b-a)*u)
    return np.array(out)
BG0=np.array([6,14,36]); BG1=np.array([14,30,66])
def fogc(col,z,far=60000): k=min(max((z-3000)/far,0),0.85); return tuple(int(c*(1-k)+b*k) for c,b in zip(col,BG1))
def font(sz,w='Bold'):
    f=ImageFont.truetype(FONT,sz)
    try: f.set_variation_by_name(w)
    except Exception: pass
    return f
F1=font(54); F2=font(36,'SemiBold'); F3=font(40)
fc=Image.open(FACE).convert('RGB'); R=250; fc=fc.crop((555-R,350-R,555+R,350+R)).resize((170,170),Image.LANCZOS)
mk=Image.new('L',(170,170),0); ImageDraw.Draw(mk).ellipse((0,0,169,169),fill=255)
def car_sprite():
    s=Image.new('RGBA',(300,300),(0,0,0,0)); d=ImageDraw.Draw(s)
    d.rounded_rectangle((20,190,280,262),radius=30,fill=LIME)
    d.polygon([(70,192),(100,150),(210,150),(240,192)],fill=LIME)
    d.polygon([(88,190),(110,160),(150,160),(150,190)],fill=(20,30,25)); d.polygon([(160,190),(160,160),(200,160),(225,190)],fill=(20,30,25))
    d.rounded_rectangle((22,205,48,222),radius=6,fill=(255,250,210))
    for x in (85,215): d.ellipse((x-30,235,x+30,295),fill=(15,18,16)); d.ellipse((x-14,251,x+14,279),fill=(170,170,170))
    ring=Image.new('RGBA',(186,186),(0,0,0,0)); ImageDraw.Draw(ring).ellipse((0,0,185,185),fill=(255,255,255))
    s.alpha_composite(ring,(57,0)); f=fc.convert('RGBA'); f.putalpha(mk); s.alpha_composite(f,(65,8))
    return s
CAR=car_sprite(); CARL=CAR.transpose(Image.FLIP_LEFT_RIGHT)
def pin(d,x,y,txt,sub,pop,out=99):
    if pop<=0: return
    s=ease(min(pop/0.35,1))*(1-ease((pop-out)/0.3))
    if s<=0: return
    tw=max(d.textlength(txt,font=F1),d.textlength(sub,font=F2) if sub else 0); bw=tw+60; bh=(128 if sub else 84)
    bx=x-bw/2; by=y-bh-30-(1-s)*30; a=int(255*s)
    d.rounded_rectangle((bx,by,bx+bw,by+bh),radius=24,fill=(255,255,255,a))
    d.polygon([(x-16,by+bh-1),(x+16,by+bh-1),(x,by+bh+20)],fill=(255,255,255,a))
    d.text((bx+bw/2,by+16),txt,font=F1,fill=(14,22,18,a),anchor='mt')
    if sub: d.text((bx+bw/2,by+78),sub,font=F2,fill=(90,110,20,a),anchor='mt')
EXT={'ITAIM PAULISTA':0.15,'SAO MIGUEL':1.4}
HMAX=480
bgimg=Image.new('RGB',(WW*SS,HH*SS)); gd=np.linspace(0,1,HH*SS)[:,None]*(BG1-BG0)+BG0
bgimg=Image.fromarray(np.repeat(gd[:,None,:],WW*SS,axis=1).astype(np.uint8))
N=int(8.0*30000/1001)
for fr in range(N):
    if ONLY and fr not in ONLY: continue
    t=fr*1001/30000; cm=setup(t)
    im=bgimg.copy(); d=ImageDraw.Draw(im,'RGBA')
    # malha quadriculada no chao
    gl=Image.new('RGBA',im.size,(0,0,0,0)); dg=ImageDraw.Draw(gl)
    for k in range(-30,31):
        for a,b in ((np.array([k*1500,-45000,0.]),np.array([k*1500,45000,0.])),(np.array([-45000,k*1500,0.]),np.array([45000,k*1500,0.]))):
            qa,qb=tocam(np.array([a,b]),cm)
            if qa[2]<NEAR and qb[2]<NEAR: continue
            if qa[2]<NEAR: qa=qa+(qb-qa)*(NEAR-qa[2])/(qb[2]-qa[2])
            if qb[2]<NEAR: qb=qb+(qa-qb)*(NEAR-qb[2])/(qa[2]-qb[2])
            sa,sb=proj(np.array([qa,qb])); dg.line([tuple(sa),tuple(sb)],fill=(90,130,200,38),width=2*SS)
    im.paste(gl.convert('RGB'),(0,0),gl)
    # chao
    for name,ps in DIST.items():
        for P in ps:
            Q=clip(tocam(P,cm))
            if len(Q)<3: continue
            z=Q[:,2].mean(); S=[tuple(v) for v in proj(Q)]
            d.polygon(S,fill=fogc((26,46,88),z),outline=fogc((66,96,146),z),width=2*SS)
    # rota no chao
    dd=dist_at(t); pos,idx=at(dd)
    rp=np.vstack([path[:idx],pos[None]]); rp=rp+np.array([0,0,5])
    Q=tocam(rp,cm); Q=Q[Q[:,2]>NEAR]
    lay=Image.new('RGBA',im.size,(0,0,0,0)); dl=ImageDraw.Draw(lay)
    if len(Q)>1: dl.line([tuple(v) for v in proj(Q)],fill=LIME+(255,),width=11*SS,joint='curve')
    im.paste(lay.filter(ImageFilter.GaussianBlur(12*SS)).convert('RGB'),(0,0),lay.filter(ImageFilter.GaussianBlur(12*SS)))
    im.paste(lay.convert('RGB'),(0,0),lay)
    # distritos que sobem
    d=ImageDraw.Draw(im,'RGBA'); walls=[]; tops=[]
    for name,t0 in EXT.items():
        h=HMAX*ease((t-t0)/0.6)*(1+0.12*math.sin(min(max(t-t0-0.6,0),1)*math.pi))
        if h<=1: continue
        for P in DIST[name]:
            Pt=P+np.array([0,0,h]); n=len(P)
            for i in range(n):
                a,b=P[i],P[(i+1)%n]; q=np.array([a,b,b+[0,0,h],a+[0,0,h]]); Qc=tocam(q,cm)
                if (Qc[:,2]<NEAR).any(): continue
                e=b-a; nrm=np.array([e[1],-e[0],0]); lit=0.55+0.45*abs(nrm[0]/(np.linalg.norm(nrm)+1e-9))
                walls.append((Qc[:,2].mean(),[tuple(v) for v in proj(Qc)],tuple(int(c*lit*0.62) for c in LIME)))
            Qt=clip(tocam(Pt,cm))
            if len(Qt)>2: tops.append([tuple(v) for v in proj(Qt)])
    for z,S,c in sorted(walls,key=lambda w:-w[0]): d.polygon(S,fill=c)
    for S in tops: d.polygon(S,fill=LIME,outline=(235,255,120),width=2*SS)
    # feixe no Ganhembu
    if t>3.8:
        a=ease((t-3.8)/0.8); q=tocam(np.array([G,G+[0,0,1500*a]]),cm)
        if (q[:,2]>NEAR).all():
            S=proj(q); bl=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(bl).line([tuple(v) for v in S],fill=LIME+(220,),width=16*SS)
            g=bl.filter(ImageFilter.GaussianBlur(16*SS)); im.paste(g.convert('RGB'),(0,0),g); im.paste(bl.convert('RGB'),(0,0),bl)
            gx,gy=S[0]; 
            for j in range(2):
                u=((t-3.8)/1.2+j/2)%1; r=(30+150*u)*SS; ImageDraw.Draw(im,'RGBA').ellipse((gx-r,gy-r*0.45,gx+r,gy+r*0.45),outline=LIME+(int(220*(1-u)),),width=5*SS)
    im=im.resize((WW,HH),Image.LANCZOS).convert('RGBA')
    ov=Image.new('RGBA',(WW,HH),(0,0,0,0)); do=ImageDraw.Draw(ov)
    def sp(P):
        q=tocam(np.array([P]),cm)[0]; 
        return None if q[2]<NEAR else proj(q[None])[0]/SS
    for name,P in (('ZONA LESTE',wp(-46.50,-23.555)),('CENTRO',wp(-46.634,-23.548)),('ZONA SUL',wp(-46.70,-23.85))):
        s=sp(P)
        if s is not None: do.text(tuple(s),name,font=F3,fill=(150,170,158,200),anchor='mm')
    # carro
    s=sp(pos); s2=sp(at(min(dd+300,L[-1]))[0])
    if s is not None:
        left= s2 is not None and s2[0]<s[0]-0.5
        sh=Image.new('RGBA',(WW,HH),(0,0,0,0)); ImageDraw.Draw(sh).ellipse((s[0]-120,s[1]-18,s[0]+120,s[1]+18),fill=(0,0,0,150))
        ov=Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)),ov)
        bounce=7*abs(math.sin(t*10)) if 0.45<t<5.5 else 0
        ov.alpha_composite(CARL if not left else CAR,(int(s[0]-150),int(s[1]-285-bounce)))
    do=ImageDraw.Draw(ov)
    for P,txt,sub,t0,ot,hh in ((P0,'Itaim Paulista','extremo leste',0.25,1.0,HMAX),(P1,'São Miguel Paulista','',1.5,1.1,HMAX),(G,"Jd. Ganhembu","extremo sul",5.2,99,1500)):
        s=sp(P)
        if s is not None: pin(do,s[0],s[1]-395,txt,sub,t-t0,ot)
    im.alpha_composite(ov)
    im.convert('RGB').save(f'{OUT}/{fr:04d}.png')
print('ok',N)
