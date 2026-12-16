import json,subprocess,cv2
SRC='/tmp/claude-0/s/952569266837/scratchpad/perdao_dl/perdao.mp4'
def C(a,b,s,g): return (a,b,[["s",s],["g",g]])
CAPS=[C(2.09,4.97,"muitas são as pessoas que","têm dentro de si"),C(5.17,6.5,"um","ressentimento"),C(6.57,7.5,"um","trauma"),
 C(7.61,10.33,"uma mágoa,","nervosas"),C(10.53,12.1,"então você","que sabe"),C(12.79,15.6,"que alguém tem alguma","coisa contra você"),
 C(15.6,18.55,"ou você tem alguma","coisa contra alguém"),C(19.21,21.93,"tem pessoas que aparecem","manchas no corpo"),
 C(22.15,24.4,"tem pessoas que","têm câncer"),C(24.4,26.3,"pessoas que ficam","depressivas"),C(26.59,29.57,"ansiosas,","tudo por causa"),
 C(29.73,31.7,"por causa desse","tipo de sentimento")]
cas=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml'); cap=cv2.VideoCapture(SRC)
def face_cy(a,b):
    ys=[]
    for k in (0.25,0.5,0.75):
        cap.set(cv2.CAP_PROP_POS_MSEC,(a+(b-a)*k)*1000); ok,fr=cap.read()
        if not ok: continue
        g=cv2.cvtColor(fr,cv2.COLOR_BGR2GRAY); fs=[f for f in cas.detectMultiScale(g,1.1,5,minSize=(60,60)) if f[1]<900]
        if len(fs): x,y,w,h=max(fs,key=lambda f:f[2]*f[3]); ys.append(y+h+0.42*h+80)
    return int(min(max(sorted(ys)[len(ys)//2] if ys else 700,560),1000))
TT=[{"from":a,"to":b,"cy":face_cy(a,b),"step":0.1,"lines":ln} for a,b,ln in CAPS]
TT+=[{"from":0.0,"to":1.85,"cy":1330,"dark":True,"step":0.08,"lines":[["m","orai uns"],["o","pelos outros"]]},
     {"from":31.7,"to":34.3,"cy":1330,"dark":True,"step":0.12,"lines":[["m","o perdão"],["o","cura"]]},
     {"from":34.95,"to":38.3,"cy":1330,"dark":True,"step":0.12,"lines":[["m","o perdão"],["o","liberta"]]}]
P={"name":"perdao","main":SRC,"fps":"60000/1001","look":False,"titles":TT,"audio":{"lufs":-14}}
json.dump(P,open('projeto_perdao.json','w'),ensure_ascii=False,indent=1); print([t["cy"] for t in TT])
