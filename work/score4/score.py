from pathlib import Path
import numpy as np, subprocess as sp, json
from scipy.io import wavfile
from scipy.ndimage import minimum_filter1d,uniform_filter1d

P=Path(__file__).resolve().parent
import sys
nav=P.parent/'nav3'
S=48000
N=3748800
ix=lambda s:round(s*S)
f32=np.float32
def read(f):
    sr,x=wavfile.read(f)
    assert sr==S and x.dtype==np.int32
    return x
def insert(y,t,length):
    k=ix(t);d=ix(length);n=ix(.155)
    w=np.sin(np.linspace(0,np.pi/2,n))[:,None]**2
    return np.concatenate((y[:k],y[k:k+n]*(1-w)+y[k-d:k-d+n]*w,y[k-d+n:]))
def meter(x):
    proc=sp.run(['ffmpeg','-v','info','-nostats','-nostdin','-hide_banner','-f','f32le','-ar',str(S),'-ac','2','-i','pipe:0','-af','loudnorm=I=-14:LRA=13:TP=-1.5:print_format=json','-f','null','-'],input=np.asarray(x,'<f4').tobytes(),capture_output=True,check=True)
    tail=proc.stderr.decode('utf8',errors='replace')
    a=json.loads(tail[tail.rfind('{'):tail.rfind('}')+1])
    return tuple(float(a[k]) for k in ('input_i','input_tp','input_lra'))
def music():
    raw=read(Path(sys.argv[1]))
    assert raw.ndim==2 and raw.shape[1]==2
    ref=raw/(2.**31)
    print('Input music stem',meter(ref),flush=True)
    y=insert(ref,51.56,16*60/104)
    y=insert(y,26.225,16*.569566096)
    downbeat=ix(31.95)+ix(16*.569566096)
    target=ix(41.4)
    # Stretch only the buildup. Use the native attack and tail of the drop.
    rate=downbeat/target
    result=sp.run(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-f','f32le','-ar',str(S),'-ac','2','-i','pipe:0','-af',f'rubberband=tempo={rate:.12f}:channels=together:transients=crisp:pitchq=quality','-f','f32le','pipe:1'],input=y[:downbeat+ix(1.)].astype('<f4').tobytes(),capture_output=True)
    if result.returncode:raise RuntimeError(result.stderr)
    a=np.frombuffer(result.stdout,'<f4').reshape(-1,2).astype(float)
    # Preserve original startup and estimate small time offset at the splice.
    off=target-downbeat
    l=target-ix(.170); r=target-ix(.037)
    from scipy.signal import correlate
    margin=ix(.031)
    wall=a[l-margin:r+margin].mean(1); guide=y[l-off:r-off].mean(1)
    delay=int(np.argmax(correlate(wall,guide,mode='valid')))-margin
    print('Attack alignment',delay,'samples',flush=True)
    corrected=np.arange(target)+np.round(delay*np.clip((np.arange(target)/S-16.)/24.,0,1)).astype(int)
    if delay:
        # Apply a phase-continuous fractional delay with no skipped samples.
        pos=np.arange(target)+delay*np.clip((np.arange(target)/S-16.)/24.,0,1)
        a=np.stack([np.interp(pos,np.arange(len(a)),c) for c in a.T],1)
    out=np.zeros((N,2))
    out[:r]=a[:r]
    w=np.sin(np.linspace(0,np.pi/2,r-l))[:,None]**2
    out[l:r]=a[l:r]*(1-w)+y[l-off:r-off]*w
    out[r:]=y[r-off:N-off]
    out[-ix(.87):]*=np.cos(np.linspace(0,np.pi/2,ix(.87)))[:,None]**2
    assert np.all(out[target:target+S]==ref[ix(31.95):ix(31.95)+S])
    return out
def save():
    m=music()
    fx=read(nav/'fx.wav')
    f=fx/(2.**31)
    print('Music before trim',meter(m),'fx',meter(f),flush=True)
    # A slow, linked look-ahead gain leaves the existing FX track intact.
    amt=1.
    cap=10**(-2.36/20)
    direction=np.sign(m)
    free=(cap-direction*f)/np.maximum(abs(m),1e-9)
    clean=np.min(free,1)
    for step in range(3):
        g=uniform_filter1d(minimum_filter1d(np.minimum(clean,amt),ix(.054)),ix(.031))
        stem=m*g[:,None]
        l,p,dr=meter(stem+f)
        print('mix',l,p,dr,'gain',amt,flush=True)
        if abs(l+14.22)<.06:break
        amt*=10**((-14.22-l)/20)
    music32=np.rint(stem*(2.**31)).astype(np.int64)
    master=music32+fx
    assert len(master)==N and abs(master).max()<2**31 and abs(music32).max()<2**31
    wavfile.write(P/'music.wav',S,music32.astype(np.int32))
    wavfile.write(P/'master.wav',S,master.astype(np.int32))
    print('48kHz 78.10s',master.shape,flush=True)
if __name__=='__main__':save()
