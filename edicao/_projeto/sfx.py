import numpy as np, soundfile as sf
SR=48000; DUR=8.0; N=int(SR*DUR); t=np.arange(N)/SR; rng=np.random.default_rng(7)
out=np.zeros(N)
def add(sig,at,g):
    i=int(at*SR); j=min(N,i+len(sig)); out[i:j]+=g*sig[:j-i]
def stft_band(x,fc_of_t,bw=0.35):
    n=1024;h=256;w=np.hanning(n);y=np.zeros(len(x)+n)
    f=np.fft.rfftfreq(n,1/SR)
    for s in range(0,len(x)-n,h):
        X=np.fft.rfft(x[s:s+n]*w); fc=fc_of_t((s+n/2)/SR)
        m=np.exp(-0.5*(np.log((f+1)/fc)/bw)**2); y[s:s+n]+=np.fft.irfft(X*m)*w
    return y[:len(x)]/1.5
def env(n,a,r):
    e=np.ones(n); ka=int(a*SR); kr=int(r*SR); e[:ka]=np.linspace(0,1,ka); e[-kr:]*=np.linspace(1,0,kr); return e
# whoosh
def whoosh(d,f0,f1,up=True):
    n=int(d*SR); x=rng.standard_normal(n)
    y=stft_band(x,lambda tt:f0*(f1/f0)**(tt/d),0.5)
    e=np.sin(np.pi*np.linspace(0,1,n))**(1.5 if up else 2.5); return y*e/np.abs(y).max()
# pop
def pop():
    n=int(0.18*SR); tt=np.arange(n)/SR; f=900*np.exp(-tt*18)+380
    s=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*28); s[:60]+=rng.standard_normal(60)*0.3; return s
def thump():
    n=int(0.6*SR); tt=np.arange(n)/SR; f=95*np.exp(-tt*5)+38
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*7)*np.minimum(1,tt*400)
def ding():
    n=int(1.6*SR); tt=np.arange(n)/SR
    s=sum(a*np.sin(2*np.pi*f*tt)*np.exp(-tt*d) for f,a,d in ((1318.5,1,3.2),(1975.5,0.5,4.5),(2637,0.25,6),(659.3,0.35,2.5)))
    return s*np.minimum(1,tt*300)/1.6
def horn():
    n=int(0.13*SR); tt=np.arange(n)/SR
    b=(np.sign(np.sin(2*np.pi*415*tt))*0.5+np.sign(np.sin(2*np.pi*523*tt))*0.5)
    b=stft_band(np.concatenate([b,np.zeros(1024)]),lambda x:900,0.9)[:n]*env(n,0.01,0.03)
    return np.concatenate([b,np.zeros(int(0.07*SR)),b])
# motor
def speed(x):
    a=np.clip((x-0.45)/1.1,0,1); b=np.clip((x-1.55)/3.95,0,1)
    return np.where(x<1.55,np.sin(np.pi*a),np.sin(np.pi*b))*(x>0.45)
sp=speed(t); idle=((t>0.1)&(t<5.9)).astype(float)
f0=48+60*sp; ph=2*np.pi*np.cumsum(f0)/SR
eng=sum(np.sin(k*ph)/k for k in range(1,9))*(0.6+0.4*np.sin(ph*0.5))
eng=stft_band(eng+0.3*rng.standard_normal(N),lambda x:220+300*speed(np.array([x]))[0],0.9)
eng*=np.convolve(idle,np.ones(4800)/4800,'same')*(0.35+0.65*sp)
out+=0.35*eng/np.abs(eng).max()
add(horn(),0.05,0.35)
add(thump(),0.15,0.55); add(pop(),0.25,0.4)
add(thump(),1.4,0.5); add(pop(),1.5,0.4)
add(whoosh(1.6,250,2400),1.7,0.45); add(whoosh(1.9,2600,300,False),3.5,0.4)
riser=stft_band(rng.standard_normal(int(1.4*SR)),lambda x:600*(5**(x/1.4)),0.25); riser*=np.linspace(0,1,len(riser))**2/np.abs(riser).max()
add(riser,3.85,0.18)
add(ding(),5.2,0.4); add(pop(),5.2,0.35)
out=out/np.abs(out).max()*0.5  # pico -6 dBFS
sf.write('sfx_mapa.wav',np.stack([out,out],1),SR)
print('ok')
