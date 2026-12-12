"""Synchronous stereo sound edit for the ignition shot, 48 kHz / 78.1 s.

Supply only the minute-long reference video, or set IGNITION_A.
The same orchestral source is used for the entire film, including its coda.
The effects stem uses deterministic procedural synthesis. Stems are printed
through a shared master gain and add sample-for-sample to mix.wav at unity.

Requires FFmpeg, NumPy and SciPy. Output is in this script's directory.
"""
from pathlib import Path
import argparse
import os
import json
import subprocess
import numpy as np
from scipy import signal
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d, uniform_filter1d

P=Path(__file__).resolve().parent
SR=48000
cut=67.3
seconds=78.1
N=round(seconds*SR)
tau=2*np.pi
rng=np.random.default_rng(955701)
F=np.float32


def db(level):
    return 10**(level/20)


def rms(x):
    return np.sqrt(np.mean(x**2)+1e-17)


def unit(x):
    return np.asarray(x/rms(x),F)


def clock(d):
    return np.arange(round(SR*d),dtype=float)/SR


def ease(x):
    x=np.clip(x,0.,1.)
    return (x*x*(3.-2.*x)).astype(F)


def edge(t,incoming=.025,outgoing=.22):
    return ease(t/incoming)*ease((t[-1]-t)/outgoing)


def path(t,keys):
    x,y=zip(*keys)
    return np.interp(t,x,y).astype(F)


def filt(x,lo,hi,order=2,zero=False):
    sos=signal.butter(order,[lo,hi] if lo and hi else lo or hi,
         btype='bandpass' if lo and hi else 'highpass' if lo else 'lowpass',
         fs=SR,output='sos')
    fn=signal.sosfiltfilt if zero else signal.sosfilt
    return fn(sos,x,axis=0).astype(F)


def noise(t,lo,hi,order=2):
    return unit(filt(rng.standard_normal(len(t),dtype=F),lo,hi,order))


def wander(t,hz):
    k=int(hz*t[-1])+3
    return np.interp(t,np.arange(k)/hz,rng.normal(size=k)).astype(F)


def room(x,duration,low,hi,predelay):
    """Independent diffuse returns with six fixed early reflections."""
    t=clock(duration)
    direct=np.asarray(x,F)
    y=np.zeros((len(x),2),F)
    mono=direct.mean(axis=1) if direct.ndim==2 else direct
    for side in (0,1):
        ir=noise(t,low,hi)*ease((t-predelay)/.019)*np.exp(-6.4*t/duration)
        ir=(ir/np.linalg.norm(ir)).astype(F)
        for i,a in enumerate((.58,-.49,.41,.31,-.26,.17)):
            d=predelay+.006+i*.0167+rng.uniform(.0,.014)
            ir[round(SR*d)]+=a
        ir=filt(ir,low,hi,2)
        y[:,side]=signal.oaconvolve(mono,ir,mode='full')[:len(mono)]
    return y*(rms(mono)/rms(y))


def source(src):
    cmd=['ffmpeg','-nostdin','-hide_banner','-v','error','-i',str(src),
         '-map','0:a:0','-vn','-ar',str(SR),'-ac','2','-f','f32le','-']
    return np.frombuffer(subprocess.check_output(cmd),dtype='<f4').reshape(-1,2).copy()


def reprise(a,lo,hi,back):
    """Return to an earlier phrase using equal-power, eased edit handles."""
    i,j,k=(round(v*SR) for v in (lo,hi,back))
    assert j>i>=k and j<len(a)
    theta=ease(np.arange(j-i)/(j-i-1))[:,None]*(np.pi/2)
    overlap=np.cos(theta)*a[i:j]+np.sin(theta)*a[i-k:j-k]
    return np.concatenate((a[:i],overlap,a[j-k:]))


def edit(a):
    first=source(a)
    if len(first)<round(57.35*SR):
        raise ValueError('Please supply the minute-long orchestral reference.')
    t=np.arange(len(first))/SR
    first=filt(first,24,17600,2,True)
    # Leave headroom for machinery under the original sub-heavy low end.
    first-=.19*filt(first,0,85,2,True)
    first+=.052*filt(first,1160,6900,1,True)
    m=first.mean(axis=1)
    # If the input is mono, derive a quiet all-diffuse Side component.
    # The original is preserved on a mono fold-down.
    reflections=room(m,1.94,210,9200,.019)
    side=(reflections[:,1]-reflections[:,0])*.119
    first[:,0]-=side
    first[:,1]+=side
    ramp=path(t,[(0,.99),(3.9,1.02),(8,1.06),(14.6,1.03),(20,1.03),
            (24,.93),(27.8,.97),(29.32,.86),(31.76,.92),(33,.99),
            (38.7,1.04),(43,1),(50.6,1.03),(54.36,1.)])
    first*=(ramp*ease(t/.046))[:,None]
    # 375 ms pulse, two-bar / 3 s phrasing. Eight bars at the nozzle pass.
    # The G entrance coincides with the emergence from cloud at 25.3 s.
    full=reprise(first,25.128,25.362,12.)
    # On the dominant at source 54.2 s, resolve to the D entrance at 33.2 s.
    # The final nine-second rise now lands on the tonic at picture 75.2 s.
    out=reprise(full,66.01,66.40,21.)[:N]
    start=round(64*SR)
    end=out[start:]
    t=clock(seconds-64.)+64.
    # In the reprise relax the earlier fly-through sub-bass. Restore the
    # source's own low pedal underneath the last sustained orchestral chord.
    end-=filt(end,0,79,2,True)*(.53*ease((t-66.)/1.28))[:,None]
    end*=path(t,[(64,1),(66.3,.99),(69,.99),(72.7,1.052),
                 (74.9,.98),(75.33,1.02),(75.82,.91),(76.15,.64),
                 (76.38,.09),(76.48,0)])[:,None]
    tail=round(75.16*SR)
    bed=filt(first[round(54.16*SR):round(54.16*SR)+N-tail],0,89,2,True)
    out[tail:]+=bed*(.42*edge(clock(seconds-75.16),.17,2.29))[:,None]
    # The last chord continues through two staggered concert-hall decays.
    # Generate these from the very same performance before trimming the file.
    for d,lo,hi,pred,g in [(2.95,124,8710,.029,.23),(4.35,80,3090,.068,.32)]:
        wet=room(end,d,lo,hi,pred)
        width=.08*ease((t-65.2)/1.8)+.92*ease((t-75.15)/.99)
        end+=g*wet*width[:,None]
    return out


def fxtrack():
    bus=np.zeros((N,2),F)
    shift=0.

    def put(at,wave,level,pan=0.):
        if np.ndim(pan):
            pan=np.clip(pan,-.97,.97)
            p=np.sqrt(np.stack((1.-pan,1.+pan),axis=1))
        else:
            p=np.sqrt([1.-pan,1.+pan])
        i=round((at+shift)*SR)
        a=max(0,i)
        b=min(N,i+len(wave))
        if b<=a:return
        z=np.asarray(wave,F)*level
        bus[a:b]+=(z[:,None]*p)[a-i:b-i]

    def rush(hit,dur,amt,vel=1.,bright=1.,depth=1.):
        """Approach builds more slowly than the wake. Pitch follows velocity."""
        t=clock(dur)
        s=(t/dur-.604)*4.52
        p=vel*.84*np.tanh(s*1.9)
        prop=(1./(1.+s*s*1.58))**1.02
        k=tau*np.cumsum(177*depth*(1.-.56*np.tanh(s*2)))/SR
        fan=unit(noise(t,98,512)+.29*np.sin(k+.28*wander(t,11)))
        snap=.219*bright*noise(t,1157,5340)*np.exp(-4.63*s*s)
        plenum=noise(t,38,144,3)
        z=.63*plenum+.54*fan+.32*bright*noise(t,400,1280)+snap
        put(hit-.604*dur,z*prop*edge(t,.13*dur,.19*dur),amt,p)

    def contact(at,lvl,pan,root=104,tail=.6):
        """Bucket/rail impulse, followed by steel modes and loose grit."""
        t=clock(tail)
        d=t/tail
        z=noise(t,280,2220)*np.exp(-d*34)*.74
        z+=.39*noise(t,2110,7740)*np.exp(-d*72)
        z+=noise(t,76,310)*np.exp(-d*9)*.48
        for j,(ratio,decay,a) in enumerate([(1,7,.87),(2.17,6,.43),(3.47,12,.31),
                                        (5.18,11,.16),(9.84,14,.12)]):
            phi=root*ratio*(t+.0009*(1-np.exp(-t*190)))
            z+=a*np.sin(tau*phi+rng.uniform(0,1))*np.exp(-d*decay)
        put(at,z*edge(t,.0012,.23*tail),lvl,pan)

    def body(at,level,tail,hz=39.,punch=.5):
        t=clock(tail)
        q=t/tail
        sweep=tau*(t*hz+1.61*(1-np.exp(-t*36))+.052*wander(t,3))
        z=(np.sin(sweep)+.23*np.sin(2*sweep+.23))*np.exp(-3.72*q)
        z+=.52*noise(t,hz*.7,hz*2.71)*np.exp(-3.46*q)
        z+=punch*noise(t,82,650)*np.exp(-23*q)
        put(at,z*edge(t,.012,.17*tail),level)

    # Crosswinds at different elevations. The high bands drift on independent
    # trajectories while the low-frequency pressure field stays centred.
    t=clock(33.42)
    env=path(t,[(0,.57),(1,.77),(2.51,.61),(3.11,.29),(3.87,.56),
                (6.02,.42),(7.81,.53),(10,.32),(12,.58),(15,.77),(16.64,.36),
                (19.1,.69),(22.19,1.),(24.72,.88),(26,.41),(29,.48),(32,.05)])
    env*=edge(t,.17,1.7)
    for s in (-1,1):
        gust=(1+.32*wander(t,.91)+.115*wander(t,6.2))
        z=.72*noise(t,147,527)+.37*noise(t,510,1770)+.23*noise(t,2400,10600)
        put(0,z*env*gust,.019,s*.83)
    put(0,noise(t,35,106)*env,.019)

    # Close pass of the first loaded hauler. The alternator and reduction
    # gears follow the same shaft as the irregular cylinder firing cadence.
    t=clock(7.98)
    rpm=path(t,[(0,23),(1.21,27.2),(2.26,28.6),(2.85,22.8),
                (3.48,23.7),(4.29,25.6),(6,23.1),(8,18.34)])+.17*wander(t,7)
    fire=tau*np.cumsum(rpm.astype(float))/SR
    pan=path(t,[(0,.12),(1.6,.32),(2.4,.55),(3.18,.18),(4.56,.43),(7.5,.17)])
    size=path(t,[(0,1),(1.14,.94),(2.36,1.19),(2.96,.72),(3.38,1),
                 (4.56,.73),(5.61,.29),(7.9,.01)])*edge(t,.051,.63)
    machine=np.zeros_like(t)
    for i,w in ((2,1.),(3,.61),(4,.52),(5,.35),(7,.41),(9,.26),(11,.19),(17,.071)):
        machine+=w*np.sin(i*fire+.016*i*wander(t,11)+i*.65)
    fire_env=.35+.65*np.maximum(0,np.sin(fire))**4
    exhaust=noise(t,60,270)*fire_env+.25*noise(t,770,2480)*fire_env
    drive=.076*np.sin(26.177*fire+.31*np.sin(fire))
    put(0,(.69*unit(np.tanh(machine))+exhaust+drive)*size,.049,pan)
    put(0,noise(t,64,110)*size,.024,-.21)
    # Chains, packed ice and the pressure release as the camera passes a wheel.
    for j in range(47):
        k=.137*j+rng.uniform(-.012,.014)
        contact(k,rng.uniform(.009,.041)*(1.-.69*k/6.6),.46*np.sin(.54*j),rng.uniform(113,179),.174)
    for a0,d,amp,s in [(1.34,.59,.011,.6),(2.19,1.3,.013,-.49),(3.01,.83,.023,.66)]:
        t=clock(d)
        put(a0,noise(t,1170,6620)*edge(t,.057,d*.89),amp,s)
    rush(2.99,1.14,.081,-1,.7,.81)
    body(3.052,.086,1.15,46,.53)
    rush(3.57,.54,.036,1,1.14)
    rush(5.97,1.78,.032,-1,.65)

    # Conveyor support frames. Broken spacing prevents mechanical looping.
    for k,s in [(6.61,1),(7.92,-1),(8.58,1),(9.37,1),(10.32,-1),(11.35,1)]:
        rush(k,.54 if k<9 else .72,.042,s,.95)
        contact(k+.036,.046,s*.47,135,.47)
    for hit,dur,vel in [(7.38,3.15,-1),(11.92,2.71,1),(13.51,2.67,-1)]:
        rush(hit,dur,.037,vel,.54,.71)
    t=clock(8.52)
    grind=(.54*noise(t,76,228)+.23*noise(t,310,1100)+.16*noise(t,980,3580))
    pressure=path(t,[(0,.01),(1.75,.53),(2.81,.96),(3.24,.32),
                   (4.48,.56),(5.57,.87),(6.41,1.32),(7.09,.63),(8.45,.01)])
    put(9.91,grind*pressure*edge(t,.38,.31),.042,.69*np.sin(t))
    # Cutter teeth moving past the point of view and fragments falling away.
    for j in range(35):
        a=10.3+.214*j+rng.uniform(-.021,.021)
        h=.38+.32*np.exp(-((a-12.)/.89)**2)+.87*np.exp(-((a-16.)/.63)**2)
        contact(a,.061*h,.6*np.sin(a*1.37),rng.uniform(88,122),.41)
        if j%2==0:contact(a+.063,.022*h,.41,rng.uniform(171,241),.29)
    for j in range(165):
        a=rng.normal(16.16,.74)
        contact(a,rng.uniform(.004,.017),rng.uniform(-.87,.87),rng.uniform(230,447),.114)
    rush(15.22,1.03,.061,-1,.46)
    rush(16.08,1.36,.079,1,.78)
    body(15.89,.124,1.86,43,.71)
    body(16.54,.087,1.09,51,.37)
    rush(18.96,1.62,.056,-1,.63)
    # Gantries rush past faster until the air becomes opaque.
    for j,k in enumerate((19.84,20.27,20.66,21.,21.29,21.55,21.78,21.99,22.17,22.34,22.48)):
        rush(k,.37,.035,(-1)**j,.68,.86)
    rush(22.54,3.48,.065,1,.71,.62)
    rush(23.82,2.21,.041,-1,.5,.48)

    # Continuous turbulent ignition bed, seven overlapping ignition fronts,
    # an upward sweep of harmonics and a rapid loss of air at the far limb.
    shift=12.
    t=clock(14.23)
    envelope=path(t,[(0,.02),(1.34,.27),(2.12,.45),(2.79,.84),
          (3.74,.64),(4.92,.91),(5.95,1.06),(6.54,.51),(6.78,1.22),
          (7.63,1.07),(9.04,.61),(10.35,.38),(12.85,.07),(14.18,.01)])
    pressure=envelope*edge(t,.51,1.09)
    speed=path(t,[(0,32.),(2.1,42.),(5.87,56.),(6.52,44.),(8.63,77.),(11.9,102.)])
    phase=tau*np.cumsum(speed.astype(float)+.44*wander(t,8))/SR
    turbines=.49*np.sin(phase)+.21*np.sin(2.008*phase)+.15*np.sin(4.001*phase)
    turbines+=.21*noise(t,195,512)+.61*noise(t,35,86)
    put(22.79,pressure*turbines,.078)
    for s in (-1,1):
        turbulent=noise(t,64,256)*.67+noise(t,346,1270)*.39+noise(t,1720,6440)*.182
        mod=.96+.186*wander(t,26)+.13*wander(t,107)
        put(22.79,turbulent*mod*pressure,.044,s*.87)
        put(22.79,np.sin((8.6+s*.028)*phase+.15*wander(t,7))*pressure,.004,s*.69)
    for i in range(7):
        at=25.74+.327*i
        body(at,.057,1.54,rng.uniform(39,57),.37)
        rush(at+.28,1.15,.027,(-1)**i,.81,.64+i*.14)
    rush(29.38,2.04,.078,-1,.62)
    body(29.42,.162,2.71,35,.84)
    body(30.51,.104,2.11,44,.49)
    rush(31.15,2.49,.042,1,.41)
    rush(33.7,3.27,.028,-1,.34)
    # The high viewpoint retains a quiet, receding tonal impression.
    t=clock(9.47)
    tone=np.sin(tau*(146.83*t+1.28*np.sin(.49*t)))*.71+np.sin(tau*220.23*t)*.42
    put(31.21,(tone+.91*noise(t,71,310))*edge(t,2.11,5.94),.011)
    body(37.62,.058,2.26,34,.12)
    body(39.65,.047,2.36,40,.06)

    # Subjective structure-borne vibrations at the platform fly-through.
    for k,d,amt,s in [(43.36,.91,.031,1),(44.12,1.08,.022,-1),
           (45.36,1.33,.016,1),(46.72,1.06,.017,-1),
           (47.66,.76,.032,1),(48.26,.94,.023,-1),(49.37,1.52,.017,1)]:
        rush(k,d,amt,s,.24,.64)
        contact(k+.04,amt*.39,s*.42,72,.76)
    body(43.39,.078,1.54,43,.28)
    body(47.71,.076,1.24,47,.21)
    body(49.29,.058,2.63,37,.11)
    t=clock(8.5)
    signal_path=(np.sin(tau*(73.42*t-.148*np.cos(1.5*t)))+
                 .33*np.sin(tau*146.87*t)+.44*noise(t,66,196))
    put(43.5,signal_path*edge(t,1.77,4.38),.013)
    # A very light, diffuse tail as the broadside view replaces the platform.
    t=clock(10.8)
    for s in (-1,1):
        steam=noise(t,203,710)*.73+noise(t,1510,6420)*.27
        put(cut-shift,steam*(.9+.18*wander(t,1.4))*edge(t,2.42,2.77),.0064,s*.91)
    body(63.23,.043,2.19,36.82,.065)
    shift=0.

    # Close flight over the nozzle lip and radial supports. The cavity,
    # its pressure envelope and the shearing jet move on independent arcs.
    t=clock(16.68)
    h=t+22.74
    jet=path(h,[(22.74,0),(24.38,.33),(25.2,.81),(25.46,.96),
        (26.2,.65),(27.14,.93),(27.86,1.11),(28.92,.66),(29.7,.39),
        (30.4,.51),(32.8,.64),(33.98,.96),(34.52,.81),(35.29,1.05),
        (36.33,.69),(37.42,.38),(38.5,.14),(39.41,0)])*edge(t,.6,1.11)
    v=path(h,[(22,31),(25.21,37.11),(26.42,43.),(27.82,46.21),
       (28.64,36.9),(30.8,40.2),(33.1,45.),(34.64,54.9),(35.75,41.13),
       (37.2,36.9),(39.4,35.61)])
    ph=tau*np.cumsum(v.astype(float)+.58*wander(t,5.4))/SR
    core=.47*np.sin(ph)+.23*np.sin(1.996*ph)+.19*np.sin(3.012*ph+.26)
    core+=.59*noise(t,32,92,3)+.26*noise(t,103,284)
    put(22.74,core*jet,.069)
    bias=path(h,[(22,.2),(25.22,.03),(27.,.62),(28.36,-.24),
                  (29.2,-.69),(31.,-.38),(33.83,.65),(35.8,-.39),(39,.1)])
    breath=path(h,[(22,0),(25,.07),(25.76,.61),(27.,.68),(27.68,1),
               (28.7,.42),(29.52,.23),(31.67,.19),(33.07,.53),(34.72,1),
               (35.48,.49),(37.49,.1),(39,0)])
    for side in [-1,1]:
        air=noise(t,85,217,3)*.73+noise(t,245,780)*.47+noise(t,780,2320)*.24
        air*=1+.18*wander(t,14)+.095*wander(t,56)
        put(22.74,air*jet,.035,side*.71+bias*.36)
        hiss=noise(t,1940,7050)*(.69+.21*wander(t,11)+.15*wander(t,75))
        hiss+=noise(t,530,2240)*.84
        put(22.74,hiss*breath,.013,side*.53+bias*.64)
        ring=.67*np.sin(ph*(7.98+side*.018)+.55*wander(t,9))
        ring+=.33*np.sin(ph*(15.67-side*.025)+.42*wander(t,13))
        put(22.74,ring*jet,.0085,side*.69)
    # The first vista and arc over the hot edge. Doppler slope tracks the
    # nearest pass, then the metallic high band recedes behind the camera.
    rush(25.316,2.23,.055,1,.61,.69)
    body(25.334,.081,1.78,37,.48)
    rush(26.83,1.11,.044,-1,.78,.84)
    rush(27.744,1.55,.066,-1,.94,.67)
    body(27.81,.068,1.23,49,.32)
    # Two banks of structural ribs. Increasing spacing gives a perspective
    # cue as the line of flight swings from tangent to radial.
    for j,hit in enumerate((28.43,28.61,28.79,28.982,29.204,29.467,29.78,
                            30.17,30.606,31.135,31.748,32.434,33.19)):
        s=-1 if j<7 else 1
        amt=.44+.49*abs(np.cos(.729*j))
        rush(hit,.316+.032*j,.048*amt,s,.84,.95-j*.024)
        contact(hit+.026,.026*amt,s*.52,103+7*(j%3),.48)
        contact(hit+.065,.012*amt,s*.36,191+3*j,.28)
    body(29.806,.066,1.32,46,.21)
    body(31.307,.083,1.54,36.81,.37)
    # Three staggered exhaust sectors overlap at the core. At closest
    # approach the air thins briefly before the ascent pressure returns.
    for hit,d,amount,vel in [(33.192,1.52,.049,-1),(34.306,2.1,.075,1),
                             (35.418,1.13,.053,1),(36.22,2.6,.039,-1)]:
        rush(hit,d,amount,vel,.72,.60)
        body(hit+.036,amount*1.18,1.86,38.1,.33)
    t=clock(5.4)
    port=path(t,[(0,.09),(.92,.22),(1.79,.65),(2.44,1),
                 (2.83,.44),(3.35,.59),(4.19,.24),(5.4,.01)])
    sweep=tau*np.cumsum((345.-187.*np.tanh(2.43*(t-2.49)))+.78*wander(t,11))/SR
    tone=np.sin(sweep)+.44*np.sin(2.01*sweep+.21*wander(t,21))
    put(31.83,tone*port*edge(t,.46,1.),.012,.72*np.tanh((t-2.45)*1.96))
    bus+=room(bus,1.26,111,5300,.029)*.214
    return filt(bus,24,15000,2,True)


def measure(data):
    # Use FFmpeg's K weighting, absolute and relative gates and true-peak meter.
    line=['ffmpeg','-hide_banner','-nostats','-f','f32le','-ar',str(SR),'-ac','2',
          '-i','-','-af','loudnorm=I=-15:LRA=13:TP=-1.7:print_format=json',
          '-f','null','-']
    p=subprocess.run(line,input=np.ascontiguousarray(data,dtype=F).tobytes(),
                     capture_output=True,check=True)
    log=p.stderr.decode('utf8',errors='replace')
    result=json.loads(log[log.rfind('{'):log.rfind('}')+1])
    return tuple(float(result[k]) for k in ('input_i','input_tp','input_lra'))


def print_master(music,fx):
    for track in [music,fx]:
        centre=track.mean(axis=1)
        side=filt(.5*(track[:,0]-track[:,1]),108,0,2,True)
        track[:,0]=centre+side
        track[:,1]=centre-side
    t=clock(seconds)
    dry=music+fx
    overall=edge(t,.036,.62)
    dry*=overall[:,None]
    target=-15.14
    loudness,tp,span=measure(dry)
    print('Input mix I,TP,LRA:',loudness,tp,span,flush=True)
    gain=db(target-loudness)
    # One linked look-ahead envelope, with the limiter acting only on
    # occasional combined peaks. Leave an allowance for intersample peaks.
    for _ in range(3):
        peak=np.amax(np.abs(dry),axis=1)*gain
        peak=maximum_filter1d(peak,int(.039*SR))
        reduction=np.minimum(1.,db(-2.08)/np.maximum(.001,peak))
        transfer=gain*uniform_filter1d(reduction,int(.032*SR))
        mixed=dry*transfer[:,None]
        loudness,tp,span=measure(mixed)
        if abs(loudness-target)<.09:break
        gain*=db(target-loudness)
    factor=db(min(0.,-1.76-tp))
    transfer*=factor*overall
    def pcm(data):
        a=data*transfer[:,None]
        if not np.isfinite(a).all() or abs(a).max()>=1.:
            raise ValueError('Out of range stem')
        return np.rint(a.astype(float)*2147483647).astype(np.int32)
    m,f=pcm(music),pcm(fx)
    total=m.astype(np.int64)+f
    assert np.max(abs(total))<2147483647
    for name,track in [('music.wav',m),('fx.wav',f),('mix.wav',total.astype(np.int32))]:
        wave=track.astype(F)/2147483648.
        levels=measure(wave)
        print(name,track.shape,'I,TP,LRA',levels,'corr',round(np.corrcoef(wave.T)[0,1],3),flush=True)
        wavfile.write(P/name,SR,track)
    for a,b in [(0,3.75),(3.75,9.9),(9.9,18.1),(18.1,24.25),(24.25,25.3),
                (25.3,28.4),(28.4,33.2),(33.2,38.1),(38.1,41.43),(41.43,44.7),
                (44.7,52.),(52.,55.26),(55.26,61.5),(61.5,67.3),(67.3,72.3),
                (72.3,75.2),(75.2,76.5),(76.5,77.5),(77.5,78.1)]:
        s=slice(round(a*SR),round(b*SR))
        print('%6.2f - %6.2f  music %5.1f   fx %5.1f   mix %5.1f'%(a,b,*(
          20*np.log10(rms(x[s].astype(F)/2147483648.)) for x in (m,f,total))))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('long_clip',nargs='?',default=os.environ.get('IGNITION_A'))
    args=parser.parse_args()
    if not args.long_clip:
        parser.error('Supply the minute-long reference video path or set IGNITION_A.')
    print_master(edit(args.long_clip),fxtrack())
