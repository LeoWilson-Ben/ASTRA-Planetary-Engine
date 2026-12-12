"""Build Blender meshes, baked animation and the per-stage triangle cache."""
import sys,os,gc,bpy,mathutils
from pathlib import Path
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P));os.chdir(P)
from world import *
from geo import Geometry,palette
bpy.ops.wm.read_factory_settings(use_empty=True)
flags=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bake='full' in flags
steps=[0,1,3] if bake else [int(x) for x in flags]
cache=P/'cache';cache.mkdir(exist_ok=True);OUT.mkdir(exist_ok=True,parents=True)
mats={}
def material(c,nav=False):
 if (c,nav) in mats:return mats[(c,nav)]
 v=palette[c] if isinstance(c,str) else c
 m=bpy.data.materials.new(c.title() if isinstance(c,str) else 'Finish %03d'%len(mats));m.use_nodes=True
 rgb=tuple(float(max(q,0.))**2.2 for q in v[:3])+(1.,)
 m.diffuse_color=rgb
 b=m.node_tree.nodes.get('Principled BSDF')
 for k,x in [('Base Color',rgb),('Metallic',v[3]),('Roughness',v[4]),('Emission Color',rgb),('Emission Strength',v[5])]:b.inputs[k].default_value=x
 if nav:
  from coating import material_finish
  m.name='NAV   /   '+m.name
  material_finish(m,b,v,P)
 mats[(c,nav)]=m
 return m
def read(arr,key,n,dtype):
 a=np.empty(len(arr)*n,dtype);arr.foreach_get(key,a)
 return a.reshape((-1,n))
def create(k,fn):
 g=Geometry();fn(g)
 me=bpy.data.meshes.new(k);me.from_pydata(g.verts,[],g.faces)
 keys=list(dict.fromkeys(g.mats));lut={key:i for i,key in enumerate(keys)}
 for key in keys:me.materials.append(material(key,k.startswith('Navigator_')))
 me.polygons.foreach_set('material_index',np.array([lut[q] for q in g.mats],'i'))
 me.polygons.foreach_set('use_smooth',np.array(g.smooth,'?'))
 del g;gc.collect();me.update()
 tr=me.loop_triangles;n=len(tr)
 arr=np.empty((n,3,12),'f')
 arr[:,:,:3]=read(me.vertices,'co',3,'f')[read(tr,'vertices',3,'i')]
 arr[:,:,3:6]=read(me.corner_normals,'vector',3,'f')[read(tr,'loops',3,'i')]
 arr[:,:,6:]=np.array([palette.get(key,key) for key in keys],'f')[read(tr,'material_index',1,'i')[:,0],None,:]
 assert np.isfinite(arr).all() and n>0,k
 arr.tofile(cache/(k+'.bin'));print('TRIS',k,n,'MATS',len(keys),flush=True)
 return me
meshes={k:create(k,fn) for j in steps for k,fn in models(j).items()}
if not bake:sys.exit(0)
sc=bpy.context.scene;sc.name='01   /   ASTRA   ·   点火'
sc.render.fps=60;sc.frame_start=1;sc.frame_end=N;sc.render.resolution_x=3840;sc.render.resolution_y=2160;sc.render.resolution_percentage=100
def layer(name):
 c=bpy.data.collections.new(name);sc.collection.children.link(c);return c
layers={j:layer(l) for j,l in enumerate(['01   冰原与矿坑   /   Quarry','02   喷口   /   Engine','03   轨道   /   Orbit proxy','04   领航员   /   Navigator','05   迁徙   /   Earth proxy'])}
def obj(name,data,coll=sc.collection):
 ob=bpy.data.objects.new(name,data);coll.objects.link(ob);ob.rotation_mode='QUATERNION';return ob
def quat(m):return mathutils.Matrix(m.tolist()).to_quaternion()
cam=obj('Camera  •  Master',bpy.data.cameras.new('Master'));sc.camera=cam;cam.data.clip_end=40000;cam.data.clip_start=.12
sun=obj('Sun  •  Key',bpy.data.lights.new('Sun','SUN'));sun.data.energy=4.5;sun.data.angle=.024
sc.world=bpy.data.worlds.new('Sky');sc.world.color=(.055,.084,.12)
def vis(ob,f,v):
 ob.hide_render=ob.hide_viewport=not v
 for k in ('hide_render','hide_viewport'):ob.keyframe_insert(k,frame=f)
def run():
 obmap={};last={};shown=set()
 for f in range(1,N+1):
  t=(f-1)/60.;s=stage(t);eye,rot,fov,L=view(t)
  cam.location=eye;cam.rotation_quaternion=quat(rot);cam.data.lens=cam.data.sensor_width*9/32/fov
  cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f);cam.data.keyframe_insert('lens',frame=f)
  sun.rotation_quaternion=mathutils.Vector(L).to_track_quat('Z','Y');sun.keyframe_insert('rotation_quaternion',frame=f)
  num={};now=set()
  for k,pos,r in instances(t):
   n=num.get(k,0);num[k]=n+1;key=(k,n)
   if key not in obmap:
    obmap[key]=obj(k+'  %02d'%(n+1),meshes[k],layers[s])
    if f>1:vis(obmap[key],1,False)
   ob=obmap[key];now.add(key)
   if key not in shown:vis(ob,f,True)
   q=quat(np.array(r));v=tuple(pos)+tuple(q)
   if v!=last.get(key):
    if key in last:
     ob.keyframe_insert('location',frame=f-1);ob.keyframe_insert('rotation_quaternion',frame=f-1)
    ob.location=pos;ob.rotation_quaternion=q;ob.keyframe_insert('location',frame=f);ob.keyframe_insert('rotation_quaternion',frame=f);last[key]=v
  for key in shown-now:vis(obmap[key],f,False)
  shown=now
  if f%600==0:print('ANIM',f,flush=True)
run()
for t,name in [(0,'01   雪原运载'),(7.7,'02   矿区'),(14.2,'03   斗轮掠过'),(18.5,'04   管廊'),(24.25,'05   云障'),(25.8,'06   喷口内壁'),(29.1,'06B  进能臂'),(32.6,'06C  核心深腔'),(38.1,'06D  七辐引擎'),(41.3,'07   穿焰'),(45.8,'08   推进阵列'),(51.8,'09   逆光'),(55.15,'10   站体穿越'),(61.23,'11   领航员'),(67.3,'12   流浪地球')]:sc.timeline_markers.new(name,frame=round(t*60)+1)
exec((P/'finish.py').read_text(encoding='utf8'))

