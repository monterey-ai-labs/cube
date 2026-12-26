"""Blender 5.3 + Cycles. Run with blender -b --python-exit-code 1 -P tools/cubefilm/render.py."""
import bpy as b,os
from pathlib import Path
base=Path('.local/cubefilm').resolve()
assets=Path('.local/cubefilm').resolve()
out=assets/os.environ.get('OUT','frames')
out.mkdir(exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
stage=b.context.scene
r=stage.render
r.engine='CYCLES'
prefs=b.context.preferences.addons['cycles'].preferences
if os.environ.get('CPU')!='1':
    prefs.compute_device_type='METAL'
    prefs.refresh_devices()
    for d in prefs.devices:d.use=d.type=='METAL'
    stage.cycles.device='GPU'
if os.environ.get('CPU')=='1':
    stage.cycles.device='CPU'
    if hasattr(stage.cycles,'denoising_use_gpu'):stage.cycles.denoising_use_gpu=False
    r.threads_mode='FIXED'
    r.threads=int(os.environ.get('THREADS',10))
stage.cycles.samples=int(os.environ.get('SPP',4))
stage.cycles.use_adaptive_sampling=False
stage.cycles.use_denoising=True
stage.cycles.denoiser='OPENIMAGEDENOISE'
stage.cycles.max_bounces=3
stage.cycles.diffuse_bounces=1
stage.cycles.glossy_bounces=2
stage.cycles.sample_clamp_indirect=4
stage.cycles.blur_glossy=1.2
r.resolution_x=int(os.environ.get('W',1056))
r.resolution_y=int(r.resolution_x*9/16)
r.resolution_percentage=100
r.image_settings.file_format='JPEG'
r.image_settings.quality=99
r.image_settings.color_mode='RGB'
r.image_settings.compression=10
r.use_persistent_data=True
r.fps=24
stage.view_settings.view_transform='AgX'
stage.view_settings.look='AgX - Medium High Contrast'
stage.view_settings.exposure=float(os.environ.get('EV','-.4'))
wo=stage.world=b.data.worlds.new('Atelier')
wo.use_nodes=True
nodes=wo.node_tree.nodes
env=nodes.new('ShaderNodeTexEnvironment')
env.image=b.data.images.load(str(base/'art_studio.hdr'))
wo.node_tree.links.new(env.outputs['Color'], nodes['Background'].inputs['Color'])
nodes['Background'].inputs[1].default_value=.22
def walnut():
    m=b.data.materials.get('Walnut studio')
    if m:return m
    m=b.data.materials.new('Walnut studio')
    m.use_nodes=True
    bs=m.node_tree.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value=.39
    tex=m.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image=b.data.images.load(str(base/'natural_walnut_veneer_Diffuse.jpg'))
    tex.projection='BOX'
    tex.projection_blend=.2
    tc=m.node_tree.nodes.new('ShaderNodeTexCoord')
    m.node_tree.links.new(tc.outputs['Generated'],tex.inputs[0])
    m.node_tree.links.new(tex.outputs[0],bs.inputs['Base Color'])
    return m
src=Path('tools/cubefilm/robot.py')
import sys
sys.path.insert(0,str(src.resolve().parent))
scene_vars={'walnut':walnut}
exec(compile(src.read_text(),str(src),'exec'),scene_vars)
# Cache bevel geometry once, including the 3,960 individual fixed facelets.
b.context.view_layer.update()
dg=b.context.evaluated_depsgraph_get()
for ob in list(stage.objects):
    if ob.type=='MESH' and ob.modifiers:
        evaluated=ob.evaluated_get(dg)
        static=b.data.meshes.new_from_object(evaluated)
        ob.modifiers.clear()
        ob.data=static
for frame in ([int(i) for i in os.environ['FRAMES'].split(',')] if 'FRAMES' in os.environ else range(int(os.environ.get('START',0)),int(os.environ.get('END',216)))):
    stage.frame_set(frame)
    scene_vars['pose'](frame)
    b.context.view_layer.update()
    r.filepath=str(out/f'{frame:04d}.jpg')
    b.ops.render.render(write_still=True)
    print('Finished',frame,flush=True)
