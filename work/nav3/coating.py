"""Non-colour naval skin data shared by all Navigator instances."""
import bpy
from pathlib import Path
master=None

def material_finish(m,shader,v,directory):
    global master
    R,G,B,mt,rough,inc=v
    if inc>=.4:
        return
    if master is None:
        master=bpy.data.images.load(str(Path(directory)/'hull.png'),check_existing=False)
        master.name='NAV   /   pressure skin   RGBA 4K'
        master.colorspace_settings.name='Non-Color'
        master.alpha_mode='CHANNEL_PACKED'
        master.pack()
        master.filepath='//textures/hull.png'
    nodes,links=m.node_tree.nodes,m.node_tree.links
    def node(kind,title,x,y):
        n=nodes.new('ShaderNode'+kind)
        n.label=title
        n.location=(x,y)
        return n
    coords=node('TexCoord','Local metres',-1450,230)
    sc=node('VectorMath','20.48 m panel field',-1240,230)
    sc.operation='SCALE'
    sc.inputs['Scale'].default_value=1./20.48
    links.new(coords.outputs['Object'],sc.inputs[0])
    tx=node('TexImage','Skin   /   value · height · roughness · marks',-1020,230)
    tx.image=master;tx.projection='BOX';tx.projection_blend=.18
    tx.extension='REPEAT';tx.interpolation='Linear'
    links.new(sc.outputs[0],tx.inputs['Vector'])
    sep=node('SeparateColor','Linear masks',-710,230)
    links.new(tx.outputs['Color'],sep.inputs[0])
    def scaled(source,scale,offset,label,x,y):
        n=node('Math',label,x,y);n.operation='MULTIPLY_ADD'
        n.inputs[1].default_value=scale;n.inputs[2].default_value=offset
        links.new(source,n.inputs[0]);return n.outputs[0]
    tag=node('MixRGB','Alloy and enamel',-310,402)
    is_color=max(R,G,B)-min(R,G,B)>.23
    is_gold=R>B+.225 and mt>.42
    is_dark=max(R,G,B)<.17
    lum=.2126*R+.7152*G+.0722*B
    alloy=not is_color and not is_dark and (mt>.25 or lum<.56)
    if is_gold: mt=max(.83,mt)
    if alloy:
        mt=max(.76,mt)
        rough=min(.349,rough*.83)
    if not is_color and lum>.53 and mt<.32:
        mt=.58;rough=.397
    raw=[float(max(q,0.))**2.2 for q in [R,G,B]]
    if alloy:
        raw=[v*.84+e*(.044+.18*lum) for v,e in zip(raw,(.73,.92,1.))]
    elif is_color and not is_gold:
        raw=[.57*c+.225*lum**2.2 for c in raw]
    elif lum>.57:raw=[.58*c for c in raw]
    tag.blend_type='MULTIPLY'
    tag.inputs[0].default_value=1.;tag.inputs[1].default_value=(*raw,1.)
    links.new(scaled(sep.outputs[0],1.66,.13,'Panel variation',-530,428),tag.inputs[2])
    ink=node('MixRGB','Maintenance stencils',-65,451)
    links.new(tag.outputs[0],ink.inputs[1])
    ink.inputs[2].default_value=(.53,.613,.63,1.) if lum<.585 else (.017,.037,.059,1.)
    links.new(scaled(tx.outputs['Alpha'],.67,0.,'Wear',-535,650),ink.inputs[0])
    shader.location=(380,250)
    for n in nodes:
        if n.type=='OUTPUT_MATERIAL':n.location=(738,225)
    links.new(ink.outputs[0],shader.inputs['Base Color'])
    shader.inputs['Metallic'].default_value=mt
    if 'Anisotropic IOR Level' in shader.inputs:
        shader.inputs['Anisotropic IOR Level'].default_value=.27 if alloy else .08
    links.new(scaled(sep.outputs[2],.72,rough-.36,'Machining',-291,35),shader.inputs['Roughness'])
    bump=node('Bump','Recessed seams and raised fasteners',-96,-178)
    bump.inputs['Strength'].default_value=.56
    bump.inputs['Distance'].default_value=.033
    links.new(sep.outputs[1],bump.inputs['Height'])
    links.new(bump.outputs['Normal'],shader.inputs['Normal'])
    shader.inputs['Emission Strength'].default_value=inc*(.065 if not is_color else .119)
    m.diffuse_color=tuple(raw)+(1.,)
    m.roughness=rough;m.metallic=mt

