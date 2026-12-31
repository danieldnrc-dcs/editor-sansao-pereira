# detecta os rostos de cada plano (enquadramento neutro 1080x1920) ao longo do trecho usado -> perm6/rostos.json
import subprocess,json,sys,numpy as np,os
os.environ['GLOG_minloglevel']='3'
import mediapipe as mp
from concurrent.futures import ThreadPoolExecutor
S='/tmp/claude-0/s/952569266837/scratchpad'
P={'pn':S+'/perm_dl/%s','vm':S+'/vm2_dl/BM5B%s.MP4','vs':S+'/vs_dl/IMG_%s.MOV','v2':S+'/vs_dl2/IMG_%s.MOV','d2':S+'/drive2/IMG_%s.MOV','d3':S+'/drive3/IMG_%s.MOV','ea':S+'/ea_dl/IMG_%s.MOV','es':S+'/es_dl/IMG_%s.MOV','bf':S+'/bf2_dl/IMG_%s.MOV'}
P['up']=S+'/perm_up/%s'
EST={(r['k'],r['n'],r['ss']):r for r in json.load(open(S+'/perm4/estab.json'))}
SH=json.load(open(S+'/perm6/planos.json'))   # [k,n,ss,forcado]
def frames(s):
    k,n,ss,forc=s; r=EST.get((k,n,ss)); f60=r['f60'] if r else False
    t0=ss if (forc or not r) else r['best']; L=1.1 if f60 else 1.7
    raw=subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',f'{t0:.3f}','-t',f'{L:.3f}','-i',P[k]%n,'-vf','fps=6,scale=540:960:force_original_aspect_ratio=increase,crop=540:960','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,960,540,3)
with ThreadPoolExecutor(6) as e: FR=list(e.map(frames,SH))
det=mp.tasks.vision.FaceDetector.create_from_options(mp.tasks.vision.FaceDetectorOptions(base_options=mp.tasks.BaseOptions(model_asset_path=S+'/perm_tools/blaze_face_full_range.tflite'),min_detection_confidence=0.45))
det2=mp.tasks.vision.FaceDetector.create_from_options(mp.tasks.vision.FaceDetectorOptions(base_options=mp.tasks.BaseOptions(model_asset_path=S+'/perm_tools/blaze_face_short_range.tflite'),min_detection_confidence=0.5))
def run(d,im,ox,oy,sc):
    r=d.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(im)))
    return [[(b.origin_x*sc+ox)*2,(b.origin_y*sc+oy)*2,(b.origin_x+b.width)*sc*2+ox*2,(b.origin_y+b.height)*sc*2+oy*2,float(x.categories[0].score)] for x in r.detections for b in [x.bounding_box]]
def iou(a,b):
    x0=max(a[0],b[0]);y0=max(a[1],b[1]);x1=min(a[2],b[2]);y1=min(a[3],b[3]); i=max(0,x1-x0)*max(0,y1-y0)
    return i/((a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-i+1e-6)
OUT=[]
for s,fr in zip(SH,FR):
    per=[]
    for im in fr:
        bx=run(det,im,0,0,1)+run(det2,im,0,0,1)
        for oy in (0,210,420): bx+=run(det,im[oy:oy+540],0,oy,1)+run(det2,im[oy:oy+540],0,oy,1)
        bx.sort(key=lambda b:-b[4]); keep=[]
        for b in bx:
            if all(iou(b,k)<0.3 for k in keep): keep.append(b)
        per.append([[round(v,1) for v in b] for b in keep])
    OUT.append(dict(k=s[0],n=s[1],ss=s[2],faces=per))
    big=[b for f in per for b in f if b[2]-b[0]>=80]
    print(s[0],s[1][-12:],s[2],'quadros',len(per),'rostos>=80px:',len(big),'y',(round(min(b[1] for b in big)),round(max(b[3] for b in big))) if big else '-')
json.dump(OUT,open(S+'/perm6/rostos.json','w'))
