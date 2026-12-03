"""The V3 robot as one plain GLB (lift level) for the website's 3D viewer; the site's scripts/robocore/glb_web.py then
merges materials, decimates and Draco-compresses it.
    Blender -b --python <ABS>/tools/export_glb.py -- <out.glb>"""
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import scene
out = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
objs = scene.build(verbose=True)
scene.set_lift(0)
# glTF reads plain Principled inputs only: give linked base colours (the FR-4 edge/face mix) a flat value
for m in bpy.data.materials:
    if not m.use_nodes:
        continue
    p = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if p and p.inputs['Base Color'].is_linked:
        for l in list(p.inputs['Base Color'].links):
            m.node_tree.links.remove(l)
        p.inputs['Base Color'].default_value = (0.012, 0.040, 0.016, 1) if m.get('rc_fr4') else p.inputs['Base Color'].default_value
# web copy: leave out what can't be seen at web size (tiny board parts, the line sensor under the frame, the motors'
# insides, bearings and inserts sunk in their pockets)
import re
HIDDEN = re.compile(r'RoboCore_LineSensor|Bearing 683ZZ|625ZZ|spacer|Heat-set insert|Nut ISO|Gear shaft|Magnet|Hall Effect|'
                    r'DG01D-E motor with encoder:\d+ >> (Part [1-4]|PCB|Srew)')
dropped = 0
for ob in list(bpy.context.scene.objects):
    if ob.type != 'MESH':
        continue
    path = ob.get('rc_path', '')
    if HIDDEN.search(path) or (path.startswith('RoboCore_V2 board') and max(ob.dimensions) < 0.0025):
        bpy.data.objects.remove(ob, do_unlink=True); dropped += 1
print('DROPPED', dropped, 'hidden or tiny parts', flush=True)
for ob in bpy.context.scene.objects:            # bake the parent transforms (the KiCad board hangs under an empty)
    if ob.type == 'MESH' and ob.data.users > 1:
        ob.data = ob.data.copy()                  # one mesh per part: glb_web.py decimates part by part
    ob.select_set(ob.type == 'MESH')
# CAD meshes are mostly flat faces split into many triangles: dissolve those first (no change of shape), so the web
# script's collapse pass only has to thin out the curved parts instead of tearing the flat ones
import math
def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)
before = sum(tris(o) for o in bpy.context.selected_objects)
for ob in bpy.context.selected_objects:
    if tris(ob) < 400:
        continue
    bpy.context.view_layer.objects.active = ob
    m = ob.modifiers.new('planar', 'DECIMATE')
    m.decimate_type = 'DISSOLVE'; m.angle_limit = math.radians(1.0); m.delimit = {'NORMAL', 'MATERIAL'}
    bpy.ops.object.modifier_apply(modifier='planar')
    tri = ob.modifiers.new('tri', 'TRIANGULATE'); tri.quad_method = 'BEAUTY'; tri.ngon_method = 'BEAUTY'
    bpy.ops.object.modifier_apply(modifier='tri')
# small on screen: thin the board and the screws hard here, so the printed parts keep their shape in glb_web.py
for ob in bpy.context.selected_objects:
    path = ob.get('rc_path', '')
    ratio = 0.12 if path.startswith('RoboCore_V2 board') else 0.25 if re.search(r'Screw|MG90S', path) else None
    if ratio and tris(ob) > 600:
        bpy.context.view_layer.objects.active = ob
        m = ob.modifiers.new('thin', 'DECIMATE'); m.ratio = ratio
        bpy.ops.object.modifier_apply(modifier='thin')
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30))   # flat faces stay flat after the dissolve, fillets stay round
print('TRIS before', before, 'after planar dissolve and thinning', sum(tris(o) for o in bpy.context.selected_objects), flush=True)
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_apply=True, export_yup=True,
                          export_materials='EXPORT', export_draco_mesh_compression_enable=False)
print('WROTE', out)
