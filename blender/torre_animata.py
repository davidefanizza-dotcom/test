"""Torre di lastre che si avvita - animazione Blender (Cycles).
Uso:  blender -b -P torre_animata.py   (oppure: python torre_animata.py con il modulo bpy)
"""
import bpy, math, os

# ---------------- PARAMETRI ----------------
N_LASTRE   = 36          # numero di lastre
LATO       = 2.0         # lato lastra (m)
SPESSORE   = 0.12
GAP        = 0.06
TORSIONE   = 180         # gradi massimi di rotazione dell'onda
FRAMES     = 144         # 6 s a 24 fps
FPS        = 24
RES        = (1280, 720)
SAMPLES    = 48
OUT_DIR    = os.path.join(os.path.dirname(os.path.abspath(__file__)), "render")
# -------------------------------------------

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
scn.frame_start, scn.frame_end = 1, FRAMES
scn.render.fps = FPS

def node(nodes, tipo):
    return next(n for n in nodes if n.type == tipo)

def materiale(nome, colore, rough=0.25, metal=0.0, emiss=0.0):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    b = node(m.node_tree.nodes, 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*colore, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emiss:
        b.inputs['Emission Color'].default_value = (*colore, 1)
        b.inputs['Emission Strength'].default_value = emiss
    return m

# Pavimento riflettente
bpy.ops.mesh.primitive_plane_add(size=60)
pav = bpy.context.object
pav.data.materials.append(materiale("Pavimento", (0.02, 0.02, 0.025), rough=0.15))

# Lastre con bordi smussati e gradiente di colore
c1, c2 = (0.95, 0.35, 0.08), (0.10, 0.35, 0.95)
for i in range(N_LASTRE):
    t = i / (N_LASTRE - 1)
    z = SPESSORE / 2 + i * (SPESSORE + GAP)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, z))
    o = bpy.context.object
    o.name = f"Lastra_{i:02d}"
    o.scale = (LATO, LATO, SPESSORE)
    bev = o.modifiers.new("Bevel", 'BEVEL'); bev.width = 0.03; bev.segments = 3
    bpy.ops.object.shade_smooth()
    col = tuple(c1[k] * (1 - t) + c2[k] * t for k in range(3))
    o.data.materials.append(materiale(f"M_{i}", col, rough=0.3, metal=0.6))
    # onda di rotazione che sale lungo la torre, ciclica
    for f in range(1, FRAMES + 2, 3):
        fase = 2 * math.pi * (f - 1) / FRAMES - t * 2.5
        o.rotation_euler.z = math.radians(TORSIONE / 2) * math.sin(fase) * (0.3 + 0.7 * t)
        o.keyframe_insert("rotation_euler", index=2, frame=f)

ALTEZZA = N_LASTRE * (SPESSORE + GAP)

# Luci: key calda, rim fredda, fill
def luce(nome, pos, energia, colore, size):
    d = bpy.data.lights.new(nome, 'AREA'); d.energy = energia; d.color = colore; d.size = size
    o = bpy.data.objects.new(nome, d); o.location = pos; o.visible_camera = False
    scn.collection.objects.link(o)
    c = o.constraints.new('TRACK_TO'); c.target = bpy.data.objects["Lastra_18"]
    return o
luce("Key",  (6, -5, 8),  2500, (1.0, 0.85, 0.7), 4)
luce("Rim",  (-6, 6, 7),  3000, (0.5, 0.7, 1.0), 3)
luce("Fill", (-7, -6, 2), 600,  (1, 1, 1), 6).visible_glossy = False

# Mondo scuro
w = bpy.data.worlds.new("Mondo"); scn.world = w; w.use_nodes = True
node(w.node_tree.nodes, 'BACKGROUND').inputs['Color'].default_value = (0.005, 0.006, 0.01, 1)

# Camera che orbita lentamente attorno alla torre
target = bpy.data.objects.new("Target", None); target.location = (0, 0, ALTEZZA * 0.5)
scn.collection.objects.link(target)
pivot = bpy.data.objects.new("Pivot", None); scn.collection.objects.link(pivot)
cd = bpy.data.cameras.new("Cam"); cd.lens = 38
cd.dof.use_dof = True; cd.dof.focus_object = target; cd.dof.aperture_fstop = 2.8
cam = bpy.data.objects.new("Cam", cd); cam.location = (17, 0, ALTEZZA * 0.55)
cam.parent = pivot; scn.collection.objects.link(cam); scn.camera = cam
cam.constraints.new('TRACK_TO').target = target
pivot.rotation_euler.z = 0; pivot.keyframe_insert("rotation_euler", index=2, frame=1)
pivot.rotation_euler.z = math.radians(120); pivot.keyframe_insert("rotation_euler", index=2, frame=FRAMES)

# Render
r = scn.render
r.engine = 'CYCLES'; scn.cycles.device = 'CPU'
scn.cycles.samples = SAMPLES; scn.cycles.use_denoising = True
r.resolution_x, r.resolution_y = RES; r.resolution_percentage = 100
scn.view_settings.view_transform = 'AgX'; scn.view_settings.look = 'AgX - Punchy'
os.makedirs(OUT_DIR, exist_ok=True)
r.filepath = os.path.join(OUT_DIR, "frame_")
r.image_settings.file_format = 'PNG'

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "..", "torre_animata.blend"))
print("Scena pronta")
