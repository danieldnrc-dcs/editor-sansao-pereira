"""Transcreve com tempo por palavra. Uso: transcribe.py <WORK> "<nomes e termos do vídeo>" video1 [video2 ...]
Grava <WORK>/audio/<nome>.json e imprime os trechos e as palavras numeradas (os índices vão no projeto.json)."""
import json,os,subprocess,sys,wave
import numpy as np, mlx_whisper
W,prompt,*takes=sys.argv[1:]; takes=[os.path.abspath(t) for t in takes]; os.chdir(W)
for t in takes:
    n=os.path.splitext(os.path.basename(t))[0].replace(" ","_")
    r0=subprocess.run(["ffmpeg","-y","-v","error","-i",t,"-vn","-ac","1","-ar","16000","-c:a","pcm_s16le",f"audio/{n}.wav"])
    if r0.returncode: print("=====",n,"(sem áudio)"); continue
    with wave.open(f"audio/{n}.wav") as w: a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
    r=mlx_whisper.transcribe(a,path_or_hf_repo="mlx-community/whisper-large-v3-turbo",language="pt",word_timestamps=True,initial_prompt=prompt,condition_on_previous_text=False)
    json.dump(r,open(f"audio/{n}.json","w"),ensure_ascii=False)
    print("=====",n,f"-> audio/{n}.json")
    for s in r["segments"]: print(f"[{s['start']:6.2f}-{s['end']:6.2f}] {s['text'].strip()}")
    ws=[x for s in r["segments"] for x in s["words"]]; o=[]
    for i,x in enumerate(ws):
        g=x["start"]-ws[i-1]["end"] if i else 0; o.append(("\n" if g>0.3 else "")+f"{i}:{x['word'].strip()}[{x['start']:.1f}]")
    print(" ".join(o))
