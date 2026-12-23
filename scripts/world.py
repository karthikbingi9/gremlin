"""Run inside Blender 4.3+. Render original first-person voxel footage."""
import bpy
import json
import math
import random
import sys
from pathlib import Path
from mathutils import Vector

folder = Path(sys.argv[sys.argv.index('--')+1]).resolve()
story = json.loads((folder/'story.json').read_text())
rng = random.Random(story['seed'])
# Cliff, canopy, river, stepping stones and atmosphere
palettes = {
    'emerald canyon': '496c50 47bf60 1aabc8 e2aa53 87d9ff',
    'cherry blossom': '795873 ff93bf 7ad9e0 ffe4dc ffd8dd',
    'frost peaks': '6286ac e4ffff 41bde7 b7ddff d4edff',
    'lava ruins': '46354c 953729 ff5611 e49339 ff9760',
    'golden mesa': 'ba5734 d98b29 3ca598 ffda72 ffc397',
    'sky islands': '6965ad 50cac1 a1dafd ffbad8 bddfff',
}
variations = {
    'emerald canyon': '254447 85d574 2cb8af d9d490 ffa882',
    'cherry blossom': '544f86 f6bbe9 596eb4 d7b7fb 7976c7',
    'frost peaks': '485a94 b7ecff 398bce e9d6fc 788ee5',
    'lava ruins': '292739 bd4326 ff8218 b87f68 ae4054',
    'golden mesa': 'ab492b fb8135 366698 ffce8e ed7988',
    'sky islands': '806896 ceeac4 a1dafd edb6ae ffd5a9',
}
alternate = story.get('variant', 0)
rock, leaf, river, stone, sky = (variations if alternate else palettes)[story['biome']].split()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 8
scene.render.use_persistent_data = True
scene.cycles.max_bounces = 0
scene.cycles.use_denoising = False
scene.render.resolution_x, scene.render.resolution_y = 1080, 1920
scene.render.resolution_percentage = 100
scene.render.fps = 30
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = str(folder/'world')+'/'
scene.frame_start = 1
scene.frame_end = int(story['frames'])
scene.world = bpy.data.worlds.new('Day')
scene.world.use_nodes = True


def rgb(code):
    return tuple((x/255)**2.2 for x in bytes.fromhex(code))+(1,)


scene.world.node_tree.nodes['Background'].inputs[0].default_value = rgb(sky)
scene.world.node_tree.nodes['Background'].inputs[1].default_value = 1.2
scene.use_nodes = True
scene.view_layers[0].use_pass_mist = True
scene.world.mist_settings.start = 6
scene.world.mist_settings.depth = 38
scene.world.mist_settings.falloff = 'LINEAR'
tree = scene.node_tree
layers = tree.nodes.get('Render Layers')
fog = tree.nodes.new('CompositorNodeMixRGB')
fog.inputs[2].default_value = rgb(sky)
tree.links.new(layers.outputs['Mist'], fog.inputs[0])
tree.links.new(layers.outputs['Image'], fog.inputs[1])
tree.links.new(fog.outputs[0], tree.nodes.get('Composite').inputs[0])
bpy.ops.object.light_add(type='SUN', rotation=(.45, -.6, .3))
bpy.context.object.data.energy = 3
vertices, faces, colors = [], [], []


def box(x, y, z, w, d, h, color):
    base = len(vertices)
    vertices.extend((x+i*w/2, y+j*d/2, z+k*h/2)
                    for k in (-1, 1) for j in (-1, 1) for i in (-1, 1))
    for face in [(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]:
        faces.append(tuple(base+i for i in face))
        colors.append(color)


def lane(i):
    return height*math.sin(i*bend)


bend = rng.uniform(.6,.9)
height = rng.uniform(.85,1.35)
period = 32
for i in range(scene.frame_end//period+16):
    x, y = lane(i), 4*i
    box(x,y,-.51,2.8,2.8,.84,rock)
    for a in range(-2,3):
        for b in range(-2,3):
            tile = rng.choice([stone]*6+[leaf]) if a or b else 'fff584'
            box(x+a*.56,y+b*.56,-.06,.56,.56,.12,tile)
    if i%(5 if alternate else 7) == 2:
        for j in range(7):
            box(x+(lane(i+1)-x)*j/7,y+j*4/7,-.15,2,.54,.24,'995631')
    if story['biome'] != 'sky islands':
        box(0,y,-7,25,4,.5,river)
    for side in (-1,1):
        u = side*rng.randint(6,9)
        high = rng.randint(0,7)
        depth = 2 if story['biome']=='sky islands' else high+9
        box(u,y,high-depth/2,4,4,depth,rock)
        box(u,y,high,4,4,.5,leaf)
        if rng.random() < (.8 if alternate else .5):
            box(u,y,high+1, .65,.65,2,'683828')
            box(u,y,high+2.6,3,3,2,leaf)
            box(u,y,high+4,2,2,1,leaf)
        if i%4==1:
            box(side*3.6,y,-1,.35,.35,6,'66391e')
            box(side*3.6,y,2,.7,.7,.9,'ffcf52')
            box(side*3.6,y,2.5,.85,.85,.2,'66391e')

mesh = bpy.data.meshes.new('Blocks')
mesh.from_pydata(vertices, [], faces)
world = bpy.data.objects.new('Course', mesh)
scene.collection.objects.link(world)
palette = sorted(set(colors))
for code in palette:
    mat = bpy.data.materials.new(code)
    mat.diffuse_color = rgb(code)
    mesh.materials.append(mat)
for face, code in zip(mesh.polygons, colors):
    face.material_index = palette.index(code)
bpy.ops.object.camera_add()
cam = scene.camera = bpy.context.object
cam.data.lens = 14
for frame in range(1,scene.frame_end+1):
    i, phase = divmod((frame-1)/period,1)
    x = lane(i)+(lane(i+1)-lane(i))*phase
    cam.location = (x,4*(i+phase),1.65+4.8*phase*(1-phase))
    cam.rotation_euler = Vector((height*bend*math.cos((i+phase)*bend)/4,1,-.41)).to_track_quat('-Z','Y').to_euler()
    cam.keyframe_insert(data_path='location', frame=frame)
    cam.keyframe_insert(data_path='rotation_euler', frame=frame)
