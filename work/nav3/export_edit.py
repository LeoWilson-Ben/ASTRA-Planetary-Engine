"""Read evaluated, local meshes from the first scene of the supplied .blend."""
import bpy,sys,os
from pathlib import Path
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P));os.chdir(P)
from world import *
scene=next(s for s in bpy.data.scenes if s.name.startswith('01'))
bpy.context.window.scene=scene
cache=P/'cache';cache.mkdir(exist_ok=True)
def read(c,key,d,typ):
 a=np.empty(len(c)*d,typ)
 c.foreach_get(key,a)
 return a.reshape(-1,d)
def params(m):
 p=next((a for a in m.node_tree.nodes if a.type=='BSDF_PRINCIPLED'),None) if m and m.use_nodes else None
 if p is None:return (.41,.43,.45,.3,.45,0.)
 c=p.inputs['Base Color'].default_value
 return tuple(max(0.,x)**(1/2.2) for x in c[:3])+tuple(p.inputs[x].default_value for x in ['Metallic','Roughness','Emission Strength'])
for stage_index,fr in ((0,70),(1,1711),(3,3840)):
 scene.frame_set(fr)
 for key in models(stage_index):
  ob=next(x for x in scene.objects if x.type=='MESH' and x.name==key+'  01')
  ob.hide_viewport=False;bpy.context.view_layer.update()
  ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
  me=ev.to_mesh();tr=me.loop_triangles
  arr=np.empty((len(tr),3,12),'f')
  arr[:,:,:3]=read(me.vertices,'co',3,'f')[read(tr,'vertices',3,'i')]
  arr[:,:,3:6]=read(me.corner_normals,'vector',3,'f')[read(tr,'loops',3,'i')]
  arr[:,:,6:]=np.array([params(x) for x in me.materials],'f')[read(tr,'material_index',1,'i')[:,0],None,:]
  assert len(tr) and np.isfinite(arr).all()
  arr.tofile(cache/(key+'.bin'));print('EXPORT',key,len(tr),flush=True)
  ev.to_mesh_clear()

