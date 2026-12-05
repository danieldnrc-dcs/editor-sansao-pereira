import json,math,os,sys
from PIL import Image,ImageDraw,ImageFilter,ImageFont,ImageChops
M='/tmp/claude-0/s/952569266837/scratchpad/mapa/distritos.geojson'
FACE='/root/.claude/uploads/b27a2940-9f87-5314-a7bf-b1552c711212/c0f3cd77-image.jpg'
FONT='/home/user/editor-sansao-pereira/assets/fonts/InstrumentSans.ttf'
OUT=sys.argv[1]; ONLY=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else None
LIME=(200,242,10); COS=math.cos(math.radians(23.6))
D=json.load(open(M))['features']
LON0,LAT0,LON1,LAT1=-46.84,-23.34,-46.35,-24.02
KB=6000
PAD=2600
def P(lon,lat,k=KB): return ((lon-LON0)*COS*k+PAD, (LAT0-lat)*k+PAD)
BW,BH=[int(v)+PAD+1 for v in P(LON1,LAT1)]
def polys(f):
    g=f['geometry']; cs=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    return [[P(x,y) for x,y in p[0]] for p in cs]
def cent(name):
    f=[f for f in D if f['properties']['ds_nome']==name][0]; ps=max(polys(f),key=len)
    a=cx=cy=0
    for (x0,y0),(x1,y1) in zip(ps,ps[1:]+ps[:1]):
        c=x0*y1-x1*y0; a+=c; cx+=(x0+x1)*c; cy+=(y0+y1)*c
    return (cx/(3*a),cy/(3*a))
def base(hl):
    im=Image.new('RGB',(BW+PAD,BH+PAD),(9,14,11)); d=ImageDraw.Draw(im)
    for f in D:
        for p in polys(f): d.polygon(p,fill=(24,34,28))
    for f in D:
        if f['properties']['ds_nome'] in hl:
            for p in polys(f): d.polygon(p,fill=(150,182,10))
    for f in D:
        for p in polys(f): d.line(p+[p[0]],fill=(52,68,58),width=4)
    return im
B0=base([]); B1=base(['ITAIM PAULISTA']); B2=base(['ITAIM PAULISTA','SAO MIGUEL'])
P0=cent('ITAIM PAULISTA'); P1=cent('SAO MIGUEL'); G=P(-46.690,-23.755); CT=cent('SE')
def bez(a,c,b,u): return ((1-u)**2*a[0]+2*(1-u)*u*c[0]+u*u*b[0],(1-u)**2*a[1]+2*(1-u)*u*c[1]+u*u*b[1])
C1=P(-46.47,-23.71)
path=[ (P0[0]+(P1[0]-P0[0])*i/40, P0[1]+(P1[1]-P0[1])*i/40) for i in range(41)] + [bez(P1,C1,G,i/200) for i in range(1,201)]
L=[0]
for a,b in zip(path,path[1:]): L.append(L[-1]+math.dist(a,b))
seg1=L[40]
def at(dist):
    for i in range(1,len(L)):
        if L[i]>=dist:
            u=(dist-L[i-1])/max(L[i]-L[i-1],1e-9); a,b=path[i-1],path[i]; return (a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u),i
    return path[-1],len(path)-1
ease=lambda u:0 if u<=0 else 1 if u>=1 else u*u*(3-2*u)
lerp=lambda a,b,u:a+(b-a)*u
def dist_at(t):
    if t<0.5: return 0
    if t<1.6: return seg1*ease((t-0.5)/1.1)
    return seg1+(L[-1]-seg1)*ease((t-1.6)/3.9)
# camera keyframes: (t, cx, cy, k) k = screen px per base px
mid=((P0[0]+P1[0])/2,(P0[1]+P1[1])/2); cityc=((BW*0.52),(BH*0.47))
CAM=[(0,P0[0]-40,P0[1]+60,0.95),(1.6,P1[0],P1[1]+60,0.85),(3.4,cityc[0],cityc[1],0.36),(5.6,G[0],G[1]+60,0.62),(8.0,G[0],G[1]+60,0.70)]
def cam(t):
    for (t0,*a),(t1,*b) in zip(CAM,CAM[1:]):
        if t<=t1: u=ease((t-t0)/(t1-t0)); return [lerp(x,y,u) for x,y in zip(a,b)]
    return CAM[-1][1:]
FX,FY=540,800
# sprites
def font(sz,w='Bold'):
    f=ImageFont.truetype(FONT,sz)
    try: f.set_variation_by_name(w)
    except Exception: pass
    return f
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
CAR=car_sprite()
F1=font(54); F2=font(36,'SemiBold'); F3=font(40,'Bold')
def pin(d,x,y,txt,sub,pop,side=0,out=99):
    if pop<=0: return
    s=ease(min(pop/0.35,1))*(1-ease((pop-out)/0.3)); r=16*s
    d.ellipse((x-r-8,y-r-8,x+r+8,y+r+8),fill=(255,255,255)); d.ellipse((x-r,y-r,x+r,y+r),fill=LIME)
    tw=max(d.textlength(txt,font=F1),d.textlength(sub,font=F2) if sub else 0); bw=tw+60; bh=(128 if sub else 84)
    bx=x-bw/2+side*(bw/2-50); by=y+48+(1-s)*30; a=int(255*s)
    d.polygon([(x-16,by+1),(x+16,by+1),(x,by-20)],fill=(255,255,255,a))
    d.rounded_rectangle((bx,by,bx+bw,by+bh),radius=24,fill=(255,255,255,a))
    d.text((bx+bw/2,by+16),txt,font=F1,fill=(14,22,18,a),anchor='mt')
    if sub: d.text((bx+bw/2,by+78),sub,font=F2,fill=(90,110,20,a),anchor='mt')
N=int(8.0*30000/1001)
for fr in range(N):
    if ONLY and fr not in ONLY: continue
    t=fr*1001/30000; cx,cy,k=cam(t)
    w,h=1080/k,1920/k; x0,y0=cx-FX/k,cy-FY/k
    def blend(a,b,u): return Image.blend(a,b,u) if 0<u<1 else (b if u>=1 else a)
    box=(int(x0),int(y0),int(x0+w),int(y0+h))
    bg=blend(B0.crop(box),B1.crop(box),(t-0.15)/0.4)
    if t>1.45: bg=blend(bg,B2.crop(box),(t-1.45)/0.4)
    im=bg.resize((1080,1920),Image.BILINEAR).convert('RGBA')
    S=lambda p:((p[0]-x0)*k,(p[1]-y0)*k)
    dd=dist_at(t); pos,idx=at(dd)
    pts=[S(p) for p in path[:idx]]+[S(pos)]
    lay=Image.new('RGBA',(1080,1920),(0,0,0,0)); dl=ImageDraw.Draw(lay)
    if len(pts)>1: dl.line(pts,fill=LIME+(255,),width=14,joint='curve')
    glow=lay.filter(ImageFilter.GaussianBlur(14)); im.alpha_composite(glow); im.alpha_composite(lay)
    # faint area labels
    dt=ImageDraw.Draw(im)
    for name,(lx,ly) in (('ZONA LESTE',P(-46.50,-23.56)),('CENTRO',CT),('ZONA SUL',P(-46.70,-23.86))):
        sx,sy=S((lx,ly)); dt.text((sx,sy),name,font=F3,fill=(110,130,118,255),anchor='mm')
    pl=Image.new('RGBA',(1080,1920),(0,0,0,0)); dp=ImageDraw.Draw(pl)
    if t>3.6:
        gx,gy=S(G)
        for j in range(2):
            u=((t-3.6)/1.3+j/2)%1; r=20+90*u; dp.ellipse((gx-r,gy-r,gx+r,gy+r),outline=LIME+(int(200*(1-u)),),width=5)
    for p,txt,sub,t0,sd,ot in ((P0,'Itaim Paulista','extremo leste',0.2,0,1.0),(P1,'São Miguel Paulista','',1.45,0,1.0),(G,'Jd. Ganhembu','extremo sul',5.4,0,99)):
        x,y=S(p); pin(dp,x,y,txt,sub,t-t0,sd,ot)
    im.alpha_composite(pl)
    sx,sy=S(pos); bounce=6*abs(math.sin(t*9)) if 0.5<t<5.5 else 0
    sc=1.0; c=CAR
    im.alpha_composite(c,(int(sx-150),int(sy-270-bounce)))
    im.convert('RGB').save(f'{OUT}/{fr:04d}.png')
print('frames',N)
