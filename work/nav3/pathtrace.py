"""Render scene-linear, camera-matched optical transport with Cycles and OptiX.
Args: zero-based start, end exclusive, pass height, samples.  No global preferences are written.
"""
import bpy,sys,os,time
from pathlib import Path
p=Path(__file__).resolve().parent
start,end,h,n=map(int,sys.argv[sys.argv.index('--')+1:])
folder=p/'light';folder.mkdir(exist_ok=True)
pref=bpy.context.preferences.addons['cycles'].preferences
pref.compute_device_type='OPTIX';pref.refresh_devices()
for d in pref.devices:d.use=d.type=='OPTIX'
assert any(d.use and d.type=='OPTIX' for d in pref.devices)
print('ACTIVE',[(x.name,x.type) for x in pref.devices if x.use],flush=True)
sc=next(x for x in bpy.data.scenes if x.name.startswith('01'))
bpy.context.window.scene=sc
sc.frame_set(start+1)
sc.render.engine='CYCLES';sc.cycles.device='GPU'
sc.render.use_persistent_data=True;sc.render.use_sequencer=False
sc.cycles.samples=n;sc.cycles.max_bounces=4;sc.cycles.glossy_bounces=3
sc.cycles.diffuse_bounces=2;sc.cycles.use_adaptive_sampling=False
sc.cycles.use_denoising=True;sc.cycles.denoiser='OPTIX'
sc.cycles.sample_clamp_indirect=7.;sc.cycles.sample_clamp_direct=42.
sc.cycles.use_animated_seed=False;sc.cycles.seed=765
sc.render.film_transparent=True
sc.render.resolution_x=round(h*16/9);sc.render.resolution_y=h;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='OPEN_EXR'
sc.render.image_settings.color_mode='RGBA';sc.render.image_settings.color_depth='16'
sc.render.image_settings.exr_codec='PXR24'
suns=[x.data for x in sc.objects if x.type=='LIGHT' and x.data.type=='SUN']
for ob in sc.objects:
 if ob.name.startswith('Earth'):ob.visible_camera=False;ob.visible_shadow=False
if start<1455:
 sc.world.color=(.27,.47,.78);suns[0].energy=7.5;suns[0].angle=.016
elif start<2556:
 sc.world.color=(.065,.103,.213);suns[0].energy=1.46;suns[0].angle=.037
else:
 sc.world.color=(.014,.026,.043);suns[0].energy=8.8;suns[0].angle=.017
def progress(scene,*args):
 if (scene.frame_current-1-start)%50==0:print('OPTIX',scene.frame_current-1,end,'s',round(time.perf_counter()-tic,2),flush=True)
bpy.app.handlers.render_write.append(progress)
sc.frame_start=start+1;sc.frame_end=end
sc.render.filepath=str(folder/'bounce_#####')
tic=time.perf_counter()
bpy.ops.render.render(animation=True,scene=sc.name)
print('DONE',end-start,time.perf_counter()-tic,flush=True)

