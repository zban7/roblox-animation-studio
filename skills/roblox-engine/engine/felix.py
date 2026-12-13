"""Opt-in defaults and Blender finishing pass for narrative R6 shorts."""
import random


def defaults(spec):
    if 'production' not in spec:
        return spec
    if spec['production'] != 'felix-v1':
        raise ValueError('Unknown production preset. Use felix-v1 or omit production.')
    return {'fps': 30, 'frame': [1080, 1920], 'auto_acting': True,
            'auto_faces': True, 'breathe': True, **spec}


def animate_decal(obj, end):
    """Ease the graphic into and out of a switch without stacking opaque decals."""
    from space import fcurves_of
    curve = next((c for c in fcurves_of(obj) if c.data_path == 'hide_render'), None)
    if curve is None:
        return
    events = sorted({round(p.co.x) for p in curve.keyframe_points if 0 < p.co.x <= end})
    base = obj.scale.z
    keys = {}
    for t in events:
        if curve.evaluate(t - 1) == curve.evaluate(t):
            continue
        opening = curve.evaluate(t) < .5
        for offset, factor in enumerate((.82, .94, 1.0)):
            f = t + offset if opening else t - 1 - offset
            if 0 <= f <= end:
                keys[f] = min(keys.get(f, 1.), factor)
    for f, factor in sorted(keys.items()):
        obj.scale.z = base * factor
        obj.keyframe_insert('scale', index=2, frame=f)
    obj.scale.z = base


def glints(scene, origin, seed):
    import bpy
    from mathutils import Vector
    rng = random.Random(seed)
    mesh = bpy.data.meshes.new('Felix glint')
    vertices = [(1,0,0), (0,1,0), (-1,0,0), (0,-1,0), (0,0,1), (0,0,-1)]
    mesh.from_pydata(vertices, [], [(i, (i+1)%4, 4) for i in range(4)] +
                     [((i+1)%4, i, 5) for i in range(4)])
    mesh.update()
    mat = bpy.data.materials.new('Felix warm dust')
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    light = nodes.new('ShaderNodeEmission')
    light.inputs['Color'].default_value = (1, .72, .29, 1)
    light.inputs['Strength'].default_value = 2.5
    mat.node_tree.links.new(light.outputs[0], nodes.get('Material Output').inputs['Surface'])
    mesh.materials.append(mat)
    for _ in range(48):
        obj = bpy.data.objects.new('VFX Felix glint', mesh)
        scene.collection.objects.link(obj)
        obj.visible_shadow = False
        obj.location = origin + Vector((rng.uniform(-3, 3), rng.uniform(-1, 3), rng.uniform(-1, 1.6)))
        obj.scale = (rng.uniform(.003, .009),) * 3
        obj.keyframe_insert('location', frame=0)
        obj.location.z += rng.uniform(.06, .32)
        obj.keyframe_insert('location', frame=scene.frame_end)


def finish(scene, hero, libraries, seed):
    scene.frame_set(0)
    for lib in libraries.values():
        for obj in lib.values():
            animate_decal(obj, scene.frame_end)
    glints(scene, hero.head_mesh.matrix_world.translation.copy(), seed)
    scene.frame_set(0)
