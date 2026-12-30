# para uma posicao de titulo (linha de base yb), acha por plano o menor zoom/deslocamento que deixa os rostos fora do texto
import json,sys,itertools
S='/tmp/claude-0/s/952569266837/scratchpad'
R=json.load(open(S+'/perm6/rostos.json'))
def rects(yb): return [(245,yb-80,835,yb+10),(135,yb+20,945,yb+74)]
def prot(fs):   # rostos protegidos, com folga para testa/cabelo
    o=[]
    for f in fs:
        for x0,y0,x1,y1,sc in f:
            w=x1-x0
            if w>=MINW and sc>=0.55 and y1<1900: o.append((x0-0.05*w,y0-0.22*(y1-y0),x1+0.05*w,y1+0.04*(y1-y0)))
    return o
MINW=110
ZS=[1.0,1.04,1.08,1.12,1.16,1.2,1.25,1.3]; AY=[i/10 for i in range(11)]; AX=[i/10 for i in range(11)]
def solve(fs,yb,zmax=1.3):
    P=prot(fs); T=rects(yb)
    if not P: return (1.0,0.5,0.5,0)
    best=None
    for z in ZS:
        if z>zmax: break
        for ay in AY:
            for ax in ([0.5] if z==1.0 else AX):
                ok=True; cut=0
                for zz in (1.0,1.04):
                    s=z*zz; ox=(1080*s-1080)*ax; oy=(1920*s-1920)*ay
                    for x0,y0,x1,y1 in P:
                        a=(x0*s-ox,y0*s-oy,x1*s-ox,y1*s-oy)
                        den=x0>=0 and x1<=1080 and y0>=0 and y1<=1920      # so conta rosto que estava inteiro no quadro neutro
                        if den and (a[0]<-0.1*(a[2]-a[0]) or a[2]>1080+0.1*(a[2]-a[0]) or a[1]<0 or a[3]>1920): cut+=1
                        for t in T:
                            if a[0]<t[2] and a[2]>t[0] and a[1]<t[3]+10 and a[3]>t[1]-10: ok=False
                if ok:
                    c=(cut>0, z, abs(ay-0.5)+abs(ax-0.5))
                    if best is None or c<best[0]: best=(c,(z,ay,ax,cut))
        if best and not best[0][0]: break
    return best[1] if best else None
if __name__=='__main__':
    for yb in [200,230,260]+list(range(950,1400,50)):
        res=[solve(r['faces'],yb) for r in R]
        n1=sum(1 for x in res if x and x[0]==1.0 and not x[3]); n2=sum(1 for x in res if x and 1.0<x[0]<=1.12 and not x[3]); n3=sum(1 for x in res if x and x[0]>1.12 and not x[3])
        bad=[(r['n'][-8:],r['ss']) for r,x in zip(R,res) if not x or x[3]]
        print(yb,'sem zoom',n1,'zoom<=1.12',n2,'zoom<=1.3',n3,'sem solucao',len(bad),bad[:8])
