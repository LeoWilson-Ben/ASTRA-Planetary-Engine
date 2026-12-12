"""Build the 60 fps broadside image sequence from the silent reference.

Run python migrate.py next to side_source.mp4. To replace the source with
the same camera original before processing, use python migrate.py --copy PATH.
Only the compressed video stream is copied. All processing runs on the CPU.
Requires FFmpeg, FFprobe, NumPy and OpenCV with DIS optical flow.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess as sp
import time

import cv2 as cv
import numpy as np


ROOT=Path(__file__).resolve().parent
SRC=ROOT/'side_source.mp4'
DEST=ROOT/'migration'
W,H=1280,720
FRAMES=324
GRID=np.stack(np.meshgrid(np.arange(W,dtype=np.float32),
                           np.arange(H,dtype=np.float32)),axis=2)


def probe():
    info=json.loads(sp.check_output(['ffprobe','-v','error','-of','json',
                              '-show_streams',str(SRC)]))
    streams=info['streams']
    s=streams[0]
    if (len(streams)!=1 or s['codec_type']!='video' or
        (s['width'],s['height'])!=(W,H) or s['avg_frame_rate']!='30/1' or
        int(s['nb_frames'])!=FRAMES or s['color_space']!='bt709'):
        raise ValueError('Expected the silent 324-frame 1280x720 BT.709 source at 30 fps.')


def frames():
    # ffmpeg honours the BT.709 matrix in the H.264 stream. Never use an
    # RGB conversion which assumes BT.601, or apply any spatial rescaling.
    command=['ffmpeg','-nostdin','-v','error','-hwaccel','none','-threads','2',
             '-i',str(SRC),'-map','0:v:0','-an','-filter_threads','1',
             '-pix_fmt','bgr24','-fps_mode','passthrough','-f','rawvideo','-']
    with sp.Popen(command,stdout=sp.PIPE) as pipe:
        for i in range(FRAMES):
            data=pipe.stdout.read(W*H*3)
            if len(data)!=W*H*3:
                raise RuntimeError('Incomplete source frame %d'%i)
            yield np.frombuffer(data,dtype=np.uint8).reshape(H,W,3)
        if pipe.stdout.read(1) or pipe.wait():
            raise RuntimeError('Unexpected stream length or FFmpeg error.')


def smooth(x,r):
    return cv.GaussianBlur(x,(0,0),r)


def remap(x,coords,mode=cv.INTER_LINEAR):
    return cv.remap(x,coords,None,mode,borderMode=cv.BORDER_REPLICATE)


def mag2(f):
    return f[:,:,0]**2+f[:,:,1]**2


def matching_luma(x):
    # Open the shadows on the flow guide only. Attenuate compression noise
    # at the dark limb and between the moving blue exhaust trails.
    y=cv.cvtColor(x,cv.COLOR_BGR2GRAY)
    lut=np.uint8(np.rint(255.*(np.arange(256)/255.)**.76))
    return smooth(cv.LUT(y,lut),.62)


def reliable(flow,back,a,b):
    # Reject forward/backward cycle error, unstable changes of local
    # luminance and coordinates which have moved outside the other frame.
    dst=GRID+flow
    cycle=mag2(flow+remap(back,dst))
    err=smooth(cv.absdiff(a,remap(b,dst)).astype(np.float32),1.31)
    confidence=1./(1.+cycle/(.40+.052*mag2(flow))+.012*err**2)
    confidence[(dst[:,:,0]<0)|(dst[:,:,0]>W-1)|
               (dst[:,:,1]<0)|(dst[:,:,1]>H-1)]=0.
    return smooth(confidence,.88)


def interpolate(a,b,ga,gb,solver,last):
    f=solver.calc(ga,gb,None)
    r=solver.calc(gb,ga,None)
    ca=reliable(f,r,ga,gb)
    cb=reliable(r,f,gb,ga)
    # Invert both vector fields onto the half-time domain. Starting from
    # the symmetric estimate keeps the two samples aligned on thin jets.
    half=.25*(r-f)
    pa,pb=GRID+half,GRID-half
    for _ in range(2):
        pa=GRID-.5*remap(f,pa)
        pb=GRID-.5*remap(r,pb)
    wa=remap(ca,pa)
    wb=remap(cb,pb)
    # A soft confidence ratio avoids selecting the wrong side of a
    # disocclusion. Trust neither direction if the two fields both fail.
    ratio=(wa+.048)/(wa+wb+.096)
    trust=np.clip(np.maximum(wa,wb)*1.6,0.,1.)
    trust=trust*trust*(3.-2.*trust)
    x=remap(a,pa,cv.INTER_CUBIC).astype(np.float32)
    y=remap(b,pb,cv.INTER_CUBIC).astype(np.float32)
    warped=y+(x-y)*ratio[:,:,None]
    average=.5*(a.astype(np.float32)+b)
    middle=cv.convertScaleAbs(average+(warped-average)*trust[:,:,None])
    if not last:
        return middle,None
    # The requested frame at 10.7833 s has no next input sample. Continue
    # the final motion for 1/60 s where the last pair agrees. Stationary,
    # occluded and uncertain portions converge smoothly to the final frame.
    backward=r*np.clip(smooth(cb,1.44)*1.38,0.,1.)[:,:,None]
    backward*=np.minimum(1.,10./np.sqrt(.0001+mag2(backward)))[:,:,None]
    p=GRID+.5*backward
    for _ in range(2):
        p=GRID+.5*remap(backward,p)
    return middle,remap(b,p,cv.INTER_CUBIC)


def target(i):
    return DEST/('%04d.png'%i)


def store(i,img):
    ok=cv.imwrite(str(target(i)),img,[cv.IMWRITE_PNG_COMPRESSION,1,
                 cv.IMWRITE_PNG_STRATEGY,cv.IMWRITE_PNG_STRATEGY_FILTERED])
    if not ok:
        raise IOError('Cannot write %s'%target(i))


def build():
    DEST.mkdir(exist_ok=True)
    dis=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_MEDIUM)
    dis.setFinestScale(0)
    dis.setPatchStride(3)
    dis.setGradientDescentIterations(25)
    dis.setVariationalRefinementIterations(6)
    start=time.perf_counter()
    it=frames()
    a=next(it)
    store(0,a)
    ga=matching_luma(a)
    for i,b in enumerate(it,1):
        gb=matching_luma(b)
        mid,tail=interpolate(a,b,ga,gb,dis,i==FRAMES-1)
        store(2*i-1,mid)
        store(2*i,b)
        if tail is not None:
            store(2*i+1,tail)
        a,ga=b,gb
        if i%30==0 or i==FRAMES-1:
            print('Pair %03d/%03d   %.1f seconds'%(i,FRAMES-1,time.perf_counter()-start),
                  flush=True)


def check_motion(a,mid,b):
    # Independently track corners with Lucas-Kanade, not the DIS estimator
    # used to create the sequence. Exclude stationary and uncertain corners.
    a,mid,b=(cv.cvtColor(x,cv.COLOR_BGR2GRAY) for x in (a,mid,b))
    points=cv.goodFeaturesToTrack(a,maxCorners=750,qualityLevel=.0006,
                                  minDistance=7,blockSize=5)
    if points is None:
        return np.empty((0,2))
    def track(x,y,p):
        q,s,e=cv.calcOpticalFlowPyrLK(x,y,p,None,winSize=(15,15),maxLevel=2,
                                     criteria=(3,15,.005))
        return q[:,0]-p[:,0],(s.ravel()==1)&(e.ravel()<6.)
    half,s=track(a,mid,points)
    full,t=track(a,b,points)
    back,r=track(b,a,points+full[:,None,:])
    size=np.linalg.norm(full,axis=1)
    good=s&t&r&(size>.50)&(size<10.)&(np.linalg.norm(full+back,axis=1)<.32)
    v=full[good]
    w=half[good]
    return np.stack(((w*v).sum(1)/(v*v).sum(1),
                     np.linalg.norm(w-.5*v,axis=1)),axis=1)


def verify():
    files=sorted(DEST.glob('[0-9][0-9][0-9][0-9].png'))
    if files!=[target(i) for i in range(FRAMES*2)]:
        raise RuntimeError('Missing or extra frames in the numbered sequence.')
    def read(i):
        x=cv.imread(str(target(i)),cv.IMREAD_UNCHANGED)
        if x is None or x.shape!=(H,W,3) or x.dtype!=np.uint8:
            raise RuntimeError('Invalid frame %d'%i)
        return x
    def mae(a,b):
        return float(np.mean(cv.mean(cv.absdiff(a,b))[:3]))
    digest=hashlib.sha256()
    pair=[]
    tracks=[]
    for i,orig in enumerate(frames()):
        img=read(2*i)
        if not np.array_equal(orig,img):
            raise RuntimeError('Original frame %d has changed.'%i)
        digest.update(img)
        if i:
            pair.append((mae(a,img),mae(a,mid),mae(mid,img)))
            if (i-1)%5==0:
                tracks.append(check_motion(a,mid,img))
            if i==FRAMES-1:
                terminal=check_motion(a,read(2*i+1),img)
        a,mid=img,read(2*i+1)
    raw,left,right=np.asarray(pair).T
    steps=np.stack([left,right],axis=1).ravel()
    last=mae(a,mid)
    print('648 RGB PNGs checked. All 324 even frames match CPU decoding exactly.')
    print('BGR24 even frame SHA256:',digest.hexdigest())
    print('Mean absolute differences (8 bit): source %.4f, output %.4f; '
          'max %.4f -> %.4f'%(raw.mean(),steps.mean(),raw.max(),steps.max()))
    print('Median half-step ratio %.3f, P95 %.3f; final steps %.4f, %.4f, %.4f'%(
        *np.percentile(np.stack([left/raw,right/raw]),[50,95]),left[-1],right[-1],last))
    tracked=np.concatenate(tracks)
    print('Independent motion check, %d corners. Median position %.3f of the '
          'step, residual %.3f px, P90 %.3f px.'%(len(tracked),
          np.median(tracked[:,0]),*np.percentile(tracked[:,1],[50,90])))
    print('Final position relative to frame 644, in source steps: %.3f '
          '(target 1.5)'%np.median(terminal[:,0]))
    if min(steps.min(),last)<=0 or last>raw.max() or steps.max()>raw.max():
        raise RuntimeError('A repeated frame or a temporal discontinuity needs review.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--copy',type=Path,metavar='PATH')
    parser.add_argument('--threads',type=int,default=4)
    parser.add_argument('--verify-only',action='store_true')
    args=parser.parse_args()
    cv.ocl.setUseOpenCL(False)
    cv.setNumThreads(max(1,args.threads))
    if args.copy:
        sp.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(args.copy),
                '-map','0:v:0','-an','-c:v','copy',str(SRC)],check=True)
    probe()
    if not args.verify_only:
        build()
    verify()
