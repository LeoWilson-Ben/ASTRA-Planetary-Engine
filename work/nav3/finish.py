# This file runs inside build.py, sharing scene, cache and animation definitions.
# A sphere and a light cage expose the two orbital tracks in the viewport.
# The final limb and cloud illumination use orbit.glsl.
import re
sts=(P/'orbit.glsl').read_text(encoding='utf-8-sig')
keys=np.array([[float(z) for z in v.split(',')] for v in re.findall(r'vec4\(([^()]+)\)',sts.split('const vec4 otrack')[1].split(');')[0])])
assert len(keys)==21
def orbit_params(t):
 if t>=55.30:
  d=t-55.3
  return (649.35-5.14*d-.720*d*d)/720,353/720,266/720
 index=max(0,min((t-30)*2,19.99999));i=int(index);s=index-i
 a,b,c,d=keys[max(0,i-1)],keys[i],keys[i+1],keys[min(20,i+2)]
 w=b+.5*s*(c-a+s*(2*a-5*b+4*c-d+s*(3*(b-c)+d-a)))
 if t>=39.6:
  h=min(t-40,3.3)
  r=max(.045,.475*exp(-h*1.4+.391*h*h/(1+.275*h)))
  y=.631-.012*h-.073*ease(h,.25,2.7)
  q=ease(t,39.6,40.12)
  w=w*(1-q)+np.array([y,r,0,.04])*q
 y,r,s,_=w;cx=8/9+r*s-.081*ease(t,39.2,41.1)+.027*ease(t,41.6,44)
 cx-=.086*ease(t,43.04,45.35)*(1-ease(t,45.91,48.18))
 return cx-.037*ease(t,44,47)-.062*ease(t,47,51.5)-.243*ease(t,51,54.9),y-r-.029*ease(t,44,47)-.041*ease(t,47,51.5)+.002*ease(t,51,54.9),r
bpy.ops.mesh.primitive_uv_sphere_add(segments=192,ring_count=96,radius=1)
sphere=bpy.context.object
sphere.name='Earth   /   dynamic viewport proxy'
sc.collection.objects.unlink(sphere);layers[2].objects.link(sphere)
m=bpy.data.materials.new('Earth   •   NASA  Blue Marble');m.use_nodes=True
nd=m.node_tree.nodes;ln=m.node_tree.links
tex=nd.new('ShaderNodeTexImage');tex.location=(-480,60)
folder=P/'earth'
tex.image=bpy.data.images.load(str(folder/'day.jpg'));tex.image.pack()
b=nd.get('Principled BSDF');ln.new(tex.outputs['Color'],b.inputs['Base Color']);ln.new(tex.outputs['Color'],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=.21
sphere.data.materials.append(m);sphere.rotation_mode='XYZ'
vis(sphere,1,False);vis(sphere,2557,True)
for f in range(2557,N+1):
 t=(f-1)/60
 x,y,r=orbit_params(t-12.)
 eye,M,fo,l=view(t)
 t=t-12.
 # Match the top of the limb at extreme close approach.
 z=5400.
 h=2*z*fo
 radius=h*r/sqrt(1.+(r*2*fo)**2)
 yoff=(y-.5)*h
 if r>.65:
  theta=atan((y+r-.5)*2*fo)
  yoff=z*tan(theta)-radius/max(cos(theta),.15)
 sphere.location=eye+M@np.array([(x-8/9)*h,yoff,-z])
 sphere.scale=(radius,)*3
 sphere.rotation_euler=(1.54,.1,2.86+(t-33)*.03) if t<55.3 else (1.53,-.55+(t-55.3)*.044,3.94)
 for k in ('location','scale','rotation_euler'):sphere.keyframe_insert(k,frame=f)
# Glancing earth bounce on the pressure hull. Two narrow banks are visible
# to glossy paths as moving patterns in the brushed panels.
def bank(name,xyz,aim,size,power,tint):
 data=bpy.data.lights.new(name,'AREA');data.shape='RECTANGLE';data.size=size[0];data.size_y=size[1]
 data.energy=power;data.color=tint;data.spread=radians(147)
 ob=obj(name,data,layers[3]);ob.location=xyz
 ob.rotation_quaternion=(mathutils.Vector(aim)-mathutils.Vector(xyz)).to_track_quat('-Z','Y')
 vis(ob,1,False);vis(ob,3310,True);vis(ob,4039,False)
bank('NAV   /   Earth limb',(-75,-57,-172),(0,0,-172),(28,401),39000,(.42,.81,1.))
bank('NAV   /   Aft reflection',(50,15,-150),(0,0,-150),(11,409),13980,(.52,.9,1.))
bank('NAV   /   Sunward rim',(-78,108,49),(-5,0,2),(191,20),59700,(.84,.972,1.))
bank('NAV   /   Forward bounce',(48,-126,70),(0,0,14),(160,38),29700,(.35,.676,1.))
bank('NAV   /   Docking apron',(-4,-19,64),(0,0,12),(31,4),2290,(1.,.799,.58))
# Packed stem tracks and linked review print.
sc.render.engine='CYCLES';sc.cycles.device="GPU";sc.cycles.samples=96;sc.cycles.use_denoising=True
sc.render.filepath='//previews/blocking_'
txt=bpy.data.texts.new('README   •   ASTRA')
txt.write("""ASTRA  /  行星发动机 · 迁徙
01  三维布景与运镜  |  02  成片审看与分轨
使用数字键盘 0 进入相机，时间线标记可快速定位各段。单位与太阳位置随段落切换。
本工程用于三维资产编辑和检查运镜。地球为动态占位球，地表与空间站为实例化实模。
雾、雪、云海、火幕、阵列、行星尾流、光学后期与片内站名由配套 GPU 程序制作。
使用 F12 可查看 Blender 场景布局。查看成片请切换到 02 场景，在视频序列编辑器预览，
或直接打开同一目录的 ASTRA_Navigator_4K60.mp4。音轨一为素材剪辑，二为新增音效。
03  领航员号金属材质分层\n主轴、前舱和环体已使用打包的四通道船体贴图。请切换到材质预览或渲染模式查看。\nR 反照率   G 高度   B 粗糙度   A 表面标记。配套着色器进一步处理反射、辉光与运动模糊。
""")
for ar in bpy.context.screen.areas:
 if ar.type=='VIEW_3D':
  sp=ar.spaces.active;sp.region_3d.view_perspective='CAMERA';sp.overlay.show_overlays=False
  sp.clip_end=50000;sp.clip_start=.1;sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True
bpy.ops.object.select_all(action='DESELECT')
sc.frame_set(273)
review=bpy.data.scenes.new('02   /   审看   ·   4K 60');review.use_fake_user=True
review.render.fps=60;review.frame_start=1;review.frame_end=N;review.render.resolution_x=3840;review.render.resolution_y=2160;review.render.resolution_percentage=100
review.render.use_sequencer=True;review.view_settings.view_transform='Standard'
seq=review.sequence_editor_create()
for i,(name,f) in enumerate([('参考音轨剪辑   /   Source edit','music.wav'),('机械与大气   /   Sound design','fx.wav')],1):
 if (P/f).exists():
  stream=seq.strips.new_sound(name,str(P/f),i,1)
  stream.sound.pack();assert stream.sound.packed_file
  stream.sound.filepath='//Stems/'+f
  print('STEM',f,stream.frame_final_duration,flush=True)
  assert stream.frame_final_duration==N
for mark in sc.timeline_markers:review.timeline_markers.new(mark.name,frame=mark.frame)
mp=OUT/'ASTRA_Navigator_4K60.mp4'
if mp.exists():
 v=seq.strips.new_movie('ASTRA    /    4K 60',str(mp),3,1);v.filepath='//'+mp.name;assert v.frame_final_duration==N
review.frame_set(1);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'ASTRA_Navigator.blend'),compress=True)
