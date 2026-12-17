import subprocess,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
SRC='/tmp/claude-0/s/952569266837/scratchpad/v9_dl/v.mov'; FONT='/home/user/editor-sansao-pereira/assets/fonts/InstrumentSans.ttf'; OUT=sys.argv[1]
T0,T1=0.75,53.3; LIME=(200,242,10)
def font(sz,w):
    f=ImageFont.truetype(FONT,sz); f.set_variation_by_name(w); return f
def shadow(im,blur,k):
    sh=Image.new('RGBA',im.size,(0,0,0,0)); sh.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(blur)).point(lambda v:min(255,int(v*k)))); return Image.alpha_composite(sh,im)
def cap(txt):
    im=Image.new('RGBA',(1920,1080),(0,0,0,0)); d=ImageDraw.Draw(im); f=font(52,'SemiBold'); ws=txt.split(); lines=[txt]
    if d.textlength(txt,font=f)>1250:
        k=min(range(1,len(ws)),key=lambda i:abs(d.textlength(' '.join(ws[:i]),font=f)-d.textlength(' '.join(ws[i:]),font=f))); lines=[' '.join(ws[:k]),' '.join(ws[k:])]
    y=975-(len(lines)-1)*33
    for ln in lines: d.text((960,y),ln,font=f,fill=(255,255,255,255),anchor='mm'); y+=66
    return shadow(im,11,0.8)
def hi(small,big):
    im=Image.new('RGBA',(1920,1080),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.text((100,400),small,font=font(46,'SemiBold'),fill=(255,255,255,255),anchor='ls')
    y=400
    for ln in big.split('\n'): y+=104; d.text((96,y),ln,font=font(104,'Bold'),fill=LIME+(255,),anchor='ls')
    return shadow(im,12,0.75)
CAPS=[(0.9,4.0,"olá, pastor Isaac! Deus ilumine e abençoe o senhor"),(4.7,7.95,"e todo o povo aí de Vila Marieta, todos os grupos"),(8.2,11.3,"graças a Deus, estaremos juntos neste domingo"),
 (11.85,15.6,"o domingo da novena do Pai-Nosso"),(15.6,18.85,"com o pão nosso, aquele pão para a gente consagrar"),(19.25,21.45,"e claro, nesse propósito de fé"),
 (22.1,24.6,"o propósito dos herdeiros de Deus, dos filhos de Deus"),(24.6,26.9,"estaremos buscando o Espírito Santo"),(27.45,30.5,"buscando o revestimento, o fortalecimento espiritual"),
 (30.9,33.6,"e quero pedir a todo o povo, todos os grupos"),(33.6,36.7,"que convidem familiares, pessoas afastadas"),(37.05,40.2,"pessoas novas, pessoas que querem ter uma experiência com Deus"),
 (40.6,42.1,"pessoas que querem se tornar filhos"),(42.35,45.3,"e aqueles que são filhos e querem tomar posse da herança de Deus"),(45.3,49.4,"estaremos nesses domingos, às 9h30 da manhã, juntos"),
 (49.75,51.3,"forte abraço para todos"),(51.55,53.05,"e até domingo!")]
HI=[(4.9,7.9,"para o povo de","Vila\nMarieta"),(13.9,18.8,"domingo da","novena do\nPai-Nosso"),(22.2,26.8,"propósito dos","herdeiros\nde Deus"),(33.7,40.1,"convide","familiares\ne amigos"),(45.5,49.4,"domingo","9h30")]
def lower():
    im=Image.new('RGBA',(1920,1080),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((100,762,107,856),3,fill=LIME+(255,))
    d.text((130,794),"Bispo",font=font(40,'SemiBold'),fill=(255,255,255,255),anchor='ls')
    d.text((128,852),"Sansão Pereira",font=font(64,'Bold'),fill=(255,255,255,255),anchor='ls')
    return shadow(im,12,0.75)
ins=[]
lower().save('vm/lt.png'); ins.append(('vm/lt.png',0.0,11.0,0.3))
for k,(a,b,t) in enumerate(CAPS): p=f'vm/c{k:02d}.png'; cap(t).save(p); ins.append((p,a-T0,b-T0,0.10))
for k,(a,b,s,g) in enumerate(HI): p=f'vm/h{k:02d}.png'; hi(s,g).save(p); ins.append((p,a-T0,b-T0,0.25))
D=T1-T0; args=['-ss',str(T0),'-t',f'{D:.3f}','-i',SRC]; ch='[0:v]fps=30,eq=contrast=1.05:saturation=1.08,unsharp=5:5:0.35,format=yuv420p[v0]'; cur='v0'
for j,(p,A,B,f) in enumerate(ins):
    args+=['-loop','1','-t',f'{D:.3f}','-i',p]
    ch+=f";[{j+1}:v]format=rgba,fade=t=in:st={A:.3f}:d={f}:alpha=1,fade=t=out:st={B-f:.3f}:d={f}:alpha=1[o{j}];[{cur}][o{j}]overlay=0:0:enable='between(t,{A:.3f},{B:.3f})'[v{j+1}]"; cur=f'v{j+1}'
subprocess.run(['ffmpeg','-nostdin','-v','error','-y']+args+['-filter_complex',ch,'-map',f'[{cur}]','-map','0:a','-af',f'highpass=f=80,loudnorm=I=-15:TP=-1.5,afade=t=in:d=0.05,afade=t=out:st={D-0.25:.3f}:d=0.25','-c:v','libx264','-preset','slow','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-t',f'{D:.3f}',OUT],check=True)
