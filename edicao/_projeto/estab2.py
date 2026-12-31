# mede o tremor de cada candidato e escolhe a janela mais firme perto do ponto indicado
import subprocess,json,re,ast,numpy as np,cv2,sys
from concurrent.futures import ThreadPoolExecutor
S='/tmp/claude-0/s/952569266837/scratchpad'
src=open(S+'/edicao/permanecer.py').read()
P=ast.literal_eval(re.search(r"P=(\{.*?\})\n",src,re.S).group(1).replace("S+","'%s'+"%S) if False else "{}")
P={'pn':S+'/perm_dl/%s','vm':S+'/vm2_dl/BM5B%s.MP4','vs':S+'/vs_dl/IMG_%s.MOV','v2':S+'/vs_dl2/IMG_%s.MOV','dr':S+'/drive/IMG_%s.MOV','d2':S+'/drive2/IMG_%s.MOV','d3':S+'/drive3/IMG_%s.MOV','ea':S+'/ea_dl/IMG_%s.MOV','es':S+'/es_dl/IMG_%s.MOV','bf':S+'/bf2_dl/IMG_%s.MOV'}
P['up']=S+'/perm_up/%s'
CAND=json.load(open(sys.argv[1])); SAI=sys.argv[2]
def probe(p):
    r=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=r_frame_rate:format=duration','-of','json',p],capture_output=True,text=True)
    j=json.loads(r.stdout); a,b=j['streams'][0]['r_frame_rate'].split('/'); return float(j['format']['duration']),float(a)/float(b)
def an(c):
    k,n,ss=c[:3]; p=P[k]%n; du,fps=probe(p); f60=fps>50
    L=1.25 if f60 else 2.0                      # material de origem necessario (60p entra em camera lenta)
    a=max(0,ss-1.6); b=min(du,ss+1.6+L)
    if b-a<L: L=max(0.6,b-a-0.02)
    W,H=90,160; r=subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',f'{a:.3f}','-t',f'{b-a:.3f}','-i',p,'-vf',f'fps=15,scale={W}:{H},format=gray','-f','rawvideo','-'],capture_output=True).stdout
    fr=np.frombuffer(r,np.uint8).reshape(-1,H,W).astype(np.float32)
    if len(fr)<4: return dict(k=k,n=n,ss=ss,best=ss,score=99,L=L,f60=f60,du=du)
    win=cv2.createHanningWindow((W,H),cv2.CV_32F)
    mv=np.array([np.hypot(*cv2.phaseCorrelate(fr[i],fr[i+1],win)[0]) for i in range(len(fr)-1)])   # px/quadro a 90px de largura
    acc=np.abs(np.diff(mv,prepend=mv[0]))                                                         # tranco = mudanca brusca
    sh=np.array([cv2.Laplacian(f,cv2.CV_32F).var() for f in fr]); sh=sh/np.percentile(sh,90)
    nw=max(2,int(round(L*15))); best=None
    for s0 in range(0,len(mv)-nw+2):
        m=mv[s0:s0+nw-1]; sc=np.percentile(m,80)+1.5*acc[s0:s0+nw-1].mean()+0.8*max(0,0.75-sh[s0:s0+nw].mean())
        sc+=0.12*abs((a+s0/15)-ss)          # leve preferencia por ficar perto do momento escolhido
        if best is None or sc<best[0]: best=(sc,a+s0/15,np.percentile(m,80))
    return dict(k=k,n=n,ss=ss,best=round(best[1],2),score=round(float(best[0]),2),mov=round(float(best[2]),2),L=round(L,2),f60=f60,du=round(du,2))
with ThreadPoolExecutor(6) as e: R=list(e.map(an,CAND))
json.dump(R,open(SAI,'w'))
for r in sorted(R,key=lambda r:-r['score']): print(r['k'],r['n'][-12:],r['ss'],'->',r['best'],'score',r['score'],'mov',r.get('mov'),'60p' if r['f60'] else '')
