# transcreve janelas curtas definidas por pausas de energia -> tempos por frase
import sherpa_onnx,soundfile as sf,sys,numpy as np
d='sherpa-onnx-whisper-turbo/'
r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d+'turbo-encoder.int8.onnx',decoder=d+'turbo-decoder.int8.onnx',tokens=d+'turbo-tokens.txt',language='pt',task='transcribe',num_threads=6)
a,sr=sf.read(sys.argv[1],dtype='float32'); t0,t1=float(sys.argv[2]),float(sys.argv[3]); h=int(sr*0.02)
e=np.array([np.sqrt((a[i:i+h]**2).mean()) for i in range(0,len(a)-h,h)]); db=20*np.log10(e+1e-6); db=np.convolve(db,np.ones(5)/5,'same')
# corta nos minimos locais de energia, buscando janelas de 1.6-3.2 s
cuts=[t0]; 
while cuts[-1]<t1-3.4:
    lo=int((cuts[-1]+1.6)/0.02); hi=int((cuts[-1]+3.2)/0.02); k=lo+int(np.argmin(db[lo:hi])); cuts.append(k*0.02)
cuts.append(t1)
for x,y in zip(cuts,cuts[1:]):
    c=a[int(max(0,x-0.08)*sr):int((y+0.08)*sr)]; st=r.create_stream(); st.accept_waveform(sr,c); r.decode_stream(st); print(f'{x:6.2f}-{y:6.2f} [{db[int(x/0.02)]:.0f}dB] {st.result.text}')
