import subprocess,sys,numpy as np,soundfile as sf
from concurrent.futures import ThreadPoolExecutor as P
D=sys.argv[1]; SR=48000; BEAT=.46875
T=[("29f30ae2",126.0),("00b44726",130.0),("4bfc7dbf",130.0),("9f5631ce",125.0)]
def dec(f,af,ch=2):
    return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-af",af,"-ac",str(ch),"-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).reshape(-1,ch)
def flux(m):
    H=480; n=(len(m)-2048)//H; F=np.lib.stride_tricks.sliding_window_view(m,2048)[::H][:n]*np.hanning(2048).astype(np.float32)
    return np.maximum(0,np.diff(np.log1p(50*np.abs(np.fft.rfft(F,axis=1))),axis=0)).sum(1)
def one(x):
    i,b=x; src=f"{D}/dl/{i}.mp3"
    # refine the tempo so the grid holds over the whole song
    o=flux(dec(src,"anull",1)[:,0]); o=o-o.mean(); tt=np.arange(len(o))*.01
    c=np.arange(b-.8,b+.8,.01); b=float(c[np.argmax([abs((o*np.exp(-2j*np.pi*v/60*tt)).sum()) for v in c])])
    y=dec(src,f"atempo={128/b:.6f}"); o=flux(y.mean(1)); tt=np.arange(len(o))*.01+.0213
    z=(o-o.mean())*np.exp(-2j*np.pi*tt/BEAT); ph=(-np.angle(z.sum())/(2*np.pi)*BEAT)%BEAT
    drift=[round(float(((-np.angle(q.sum())/(2*np.pi)*BEAT-ph+BEAT/2)%BEAT-BEAT/2)*1000)) for q in np.array_split(z,6)]
    # start on a bar where the loudness steps up and the next 48 s stay full
    nb=int((len(y)/SR-ph)/BEAT); r=np.array([np.sqrt((y[int((ph+k*BEAT)*SR):int((ph+(k+1)*BEAT)*SR)]**2).mean()) for k in range(nb)])
    best=max(range(0,max(1,nb-104)),key=lambda k:r[k:k+103].mean()/r.max()-.6*r[k:k+103].std()/r.max()+.25*(r[k:k+8].mean()-r[max(0,k-8):k+1].mean())/r.max())
    a=int((ph+best*BEAT)*SR); y=y[a:a+48*SR]; y=np.pad(y,((0,48*SR-len(y)),(0,0)))
    t=np.arange(len(y))/SR; K=[(0,1),(7.06,1),(7.1,0),(8.86,0),(8.9,1),(14.66,1),(14.7,0),(15.44,0),(15.47,.85),(18.7,.85),(18.76,.55),(21.3,.55),(21.35,0),(21.85,0),(21.9,.9),(26.2,.9),(26.25,0),(28.7,0),(28.75,.8),(33.7,.8),(33.75,1),(47.3,1),(47.98,0),(48,0)]
    y=y*np.interp(t,[k[0] for k in K],[k[1] for k in K])[:,None]; sf.write(f"{D}/fit_{i}.wav",y.astype(np.float32),SR,subtype="FLOAT")
    return i,"bpm %.2f"%b,"start %.1fs"%(a/SR),"drift ms",drift
with P(2) as p:
    for r in p.map(one,T): print(*r,flush=True)
