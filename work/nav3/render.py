"""Offline HDR renderer. Run Blender build.py first."""
from world import *
import subprocess,time,argparse
from PIL import Image,ImageFont,ImageDraw
os.chdir(P);sys.path.insert(0,str(P.parent/'lib'))
import moderngl as gl
from sparks import Sparks
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import cv2
a=argparse.ArgumentParser()
a.add_argument('--height',type=int,default=540)
a.add_argument('--ms',type=int,default=0)
a.add_argument('--samples',type=int,default=1)
a.add_argument('--cloud',type=int,default=2)
a.add_argument('--frames',type=float,nargs='+',default=[])
a.add_argument('--play',type=int,nargs=2)
a.add_argument('--name',default='test')
a.add_argument('--clean',action='store_true')
a.add_argument('--pt',action='store_true')
a.add_argument('--plate',action='store_true')
a=a.parse_args()
h=a.height;w=int(round(h*16/9));size=(w,h);S=4096 if h>=1080 else 2048
ctx=gl.create_standalone_context(require=450)
print(ctx.info['GL_RENDERER'],size,flush=True)
times=a.frames or [f/60 for f in range(*a.play)]
needed=set(stage(t) for t in times)
if any(42.02<=t<42.6 for t in times):needed.add(2)
def src(f):return Path(f).read_text(encoding='utf-8-sig')+'\n'
common='#version 450\n'+src('common.glsl')+"""
uniform int scene;uniform float actual;
uniform sampler2D daymap,watermap,cloudmap,lightmap,heightmap,cloud63map;
"""
fs="""#version 450
out vec2 uv;
void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0.,1.);}"""
def screen(code):return ctx.program(vertex_shader=fs,fragment_shader=common+code)
solid=ctx.program(vertex_shader=src('mesh.vert'),fragment_shader=common+src('solid.glsl'))
shadow=ctx.program(vertex_shader=src('mesh.vert'),fragment_shader='#version 450\nvoid main(){}')
volume=screen(src('volume.glsl'))
orbit=src('orbit.glsl') if needed & {2,3,4} and Path('orbit.glsl').is_file() else 'vec3 orbit(vec2 u,float t){return vec3(.004);} vec2 orbSun(float t){return vec2(.3,.4);}\n'
comp=screen(orbit+src('minefx.glsl')+src('mix.glsl'))
grade=screen(src('grade.glsl'))
progs=[solid,volume,comp,grade]
def send(p,**kw):
 for k,v in kw.items():
  if k not in p:continue
  if isinstance(v,np.ndarray) and v.ndim==2:p[k].write(np.ascontiguousarray(v.T,dtype='f').tobytes())
  else:p[k].value=v
maps=[]
def bind(tx,k,u):
 maps.append(tx);tx.use(u)
 for p in progs:send(p,**{k:u})
 return tx
if needed & {2,3,4}:
 for i,key in enumerate(['day','water','clouds','lights','height','cloud63']):
  root=P/'earth'
  im=Image.open(root/(key+('.png' if i else '.jpg'))).convert('L' if i else 'RGB')
  tx=ctx.texture(im.size,1 if i else 3,im.tobytes());tx.repeat_y=False;tx.build_mipmaps()
  bind(tx,key.rstrip('s')+'map',i)
def title():
 im=Image.new('RGBA',(2304,360),(0,0,0,0));draw=ImageDraw.Draw(im)
 draw.rectangle((4,48,25,330),fill=(234,25,36,255))
 for y,size,txt,f in [(4,186,'领航员国际空间站','simkai.ttf'),(229,72,'THE NAVIGATION PLATFORM INTERNATIONAL SPACE STATION','ARIALNB.TTF')]:
  font=Path('C:/Windows/Fonts')/f
  if not font.is_file():font=Path('C:/Windows/Fonts/arial.ttf')
  face=ImageFont.truetype(str(font),size)
  draw.text((56,y),txt,font=face,fill=(243,246,243,255),stroke_width=1)
 tx=ctx.texture(im.size,4,im.tobytes());tx.build_mipmaps();tx.repeat_x=tx.repeat_y=False
 return tx
if 3 in needed:
 bind(title(),'legend',12)
 with Image.open(P/'hull.png') as im:
  assert im.size==(4096,4096) and im.mode=='RGBA'
  sheet=ctx.texture(im.size,4,im.tobytes())
  sheet.build_mipmaps()
  sheet.anisotropy=8.
  bind(sheet,'hull',16)
nt=ctx.texture3d((128,128,128),4,Path('weather.bin').read_bytes());nt.build_mipmaps();bind(nt,'weather',6)
def target(size,typ='f2'):
 t=ctx.texture(size,4,dtype=typ);t.repeat_x=t.repeat_y=False
 return t
sm=bind(ctx.depth_texture((S,S)),'shadowTex',7);sm.compare_func='<=';sm.filter=(gl.LINEAR,gl.LINEAR)
sbuf=ctx.framebuffer(depth_attachment=sm)
geo=bind(target(size),'objects',8)
depth=bind(ctx.depth_texture(size),'zmap',9);depth.compare_func='';depth.repeat_x=depth.repeat_y=False;depth.filter=(gl.NEAREST,gl.NEAREST)
gb=ctx.framebuffer([geo],depth)
mb=gb if not a.ms else ctx.framebuffer([ctx.renderbuffer(size,4,samples=a.ms,dtype='f2')],ctx.depth_renderbuffer(size,samples=a.ms))
vol=bind(target((w//a.cloud,h//a.cloud)),'plume',10);vb=ctx.framebuffer([vol])
hdr=bind(target(size),'film',11);hdr.build_mipmaps(max_level=8);hb=ctx.framebuffer([hdr])
out=ctx.framebuffer([target(size,'f1')]);quads=[ctx.vertex_array(p,[]) for p in [volume,comp,grade]]
sparks=Sparks(ctx)
pttex=bind(target((1280,720) if min(needed)>0 else (960,540)),'pathLit',13)
plateTex=bind(ctx.texture((1280,720),3),'sourcePlate',14)
plateTex.repeat_x=plateTex.repeat_y=False
objs={}
for j in needed:
 for k in models(j):
  buf=ctx.buffer((P/'cache'/(k+'.bin')).read_bytes())
  objs[k]=(ctx.vertex_array(solid,[(buf,'3f 3f 3f 3f','pos','norm','albedo','properties')]),ctx.vertex_array(shadow,[(buf,'3f 36x','pos')]))
def sample(t,j,n):
 k=stage(t);eye,rot,fov,L=view(t);inst=instances(t)
 shift=(0.,0.) if n==1 else (((j*.75487766)%1.-.42)/w,((j*.56984029)%1.-.42)/h)
 lights=[(0,0,0)]*2
 if k==0:
  import mine
  lights=mine.headlights(t)
 for p in progs:send(p,T=original(t),actual=t,scene=k,cam=tuple(eye),rot=rot,fov=fov,L=tuple(L),shift=shift,res=size,weight=1./n,head1=lights[0],head2=lights[1],titles=int(not a.clean))
 if inst:
  ctx.enable_only(gl.DEPTH_TEST)
  origin,width=focus(t)
  if k==3:
   origin=(0.,0.,min(0.,eye[2]-36.))
   width=170.+84.*ease(t,57.8,60.3)
  sx=norm(np.cross((0,0,1),L));sy=np.cross(L,sx)
  mat=np.eye(4);mat[:3,:3]=np.diag([2/width,2/width,-1./max(600,width)])@np.stack([sx,sy,L])
  mat[:3,3]=-mat[:3,:3]@np.array(origin)
  sbuf.use();sbuf.clear(depth=1.);send(shadow,matrix=mat)
  for key,p,R in inst:
   send(shadow,offset=p,model=np.asarray(R));objs[key][1].render()
  mb.use();mb.clear(0,0,0,0,depth=1.)
  M=np.eye(4);M[:3,:3]=rot.T;M[:3,3]=-rot.T@eye
  pr=np.zeros((4,4));pr[0,0]=9/16/fov;pr[1,1]=1./fov;pr[:2,2]=-np.array(shift)
  pr[2,2]=-1.000012;pr[2,3]=-.24000144;pr[3,2]=-1.
  send(solid,matrix=pr@M,sunM=mat,extent=float(width))
  for key,p,R in inst:
   send(solid,offset=p,model=np.asarray(R));objs[key][0].render()
  if mb is not gb:ctx.copy_framebuffer(gb,mb)
  ctx.disable(gl.DEPTH_TEST)
 if k<2:vb.use();quads[0].render(vertices=3)
 if k in (1,3):
  gb.use();sparks.weight=1.;sparks.draw(k,t if k==1 else original(t),eye,rot,fov,shift,size,depth)
 hb.use()
 if j==0:hb.clear()
 ctx.enable(gl.BLEND);ctx.blend_func=gl.ONE,gl.ONE;quads[1].render(vertices=3);ctx.disable(gl.BLEND)
def frame(i):
 T=i/60.;n=a.samples
 global pttex
 k=stage(T)
 send(comp,withPT=int(a.pt and k in [0,1,3]))
 send(grade,withPlate=int(a.plate and k==4))
 if a.pt and k in [0,1,3]:
  path='light/bounce_%05d.exr'%(i+1)
  if not Path(path).is_file():raise RuntimeError('Missing Cycles pass: '+path)
  field=cv2.imread(path,cv2.IMREAD_UNCHANGED)
  assert field is not None
  size2=(field.shape[1],field.shape[0])
  if pttex.size!=size2:
   pttex.release()
   pttex=bind(target(size2),'pathLit',13)
  field=cv2.cvtColor(field,cv2.COLOR_BGRA2RGBA)
  pttex.write(np.ascontiguousarray(field[::-1],dtype=np.float16).tobytes())
 if a.plate and k==4:
  frameData=cv2.imread('migration/%04d.png'%(i-4038))
  if frameData is None:raise RuntimeError('Prepare 60 fps plates with migrate.py first')
  plateTex.write(np.ascontiguousarray(frameData[::-1,:,::-1]).tobytes())
 if 45.35<T<51.75:n=min(a.samples,5)
 elif stage(T) in (2,4):n=1
 elif 61.5<T<67.3 and n>1:n=min(6,n)
 elif n>=3 and (2.65<T<4 or 7<T<8 or 9<T<11 or 14<T<20.9 or 55.15<T<60.5):n+=2
 dt=.54 if T<8 or T>=60.4 else .465
 if k==3:dt=.365+.104*ease(T,59.71,61.51)
 for j in range(n):
  t=max(0.,T+((j+.5)/n-.5)*dt/60)
  sample(t if stage(t)==stage(T) else T,j,n)
 hdr.build_mipmaps(max_level=8)
 out.use();quads[2].render(vertices=3)
 return out.read(components=4,alignment=1)
for t in a.frames:
 b=time.time();buf=frame(round(t*60));print('STILL',t,round(time.time()-b,3),flush=True)
 Image.frombytes('RGBA',size,buf).convert('RGB').transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(f'{a.name}{t:05.2f}.jpg',quality=97,subsampling=0)
if a.play:
 start,end=a.play
 pipe=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{w}x{h}','-r','60','-i','pipe:0','-an','-vf','vflip,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','h264_nvenc','-preset','p6','-profile:v','high','-tune','hq','-rc','vbr','-cq','15','-b:v','90M','-maxrate','150M','-bufsize','220M','-g','120','-bf','3','-spatial_aq','1','-aq-strength','7','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-movflags','+faststart',a.name+'.mp4'],stdin=subprocess.PIPE)
 tic=time.time()
 for i in range(start,end):
  pipe.stdin.write(frame(i))
  if (i-start)%60==0:print('Frame',i,'/',end,'elapsed',round(time.time()-tic,2),flush=True)
 pipe.stdin.close();assert pipe.wait()==0
 print('Done',round(time.time()-tic,2),flush=True)
