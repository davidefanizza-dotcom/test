# Tre animazioni con forme semplici (render Workbench, veloce)
# Blender 4.2+ / 5.x: Scripting > apri file > Run Script.
# Crea 3 scene nello stesso file:
#   1_Mezzo_vicino_case   - un furgone passa davanti alle case (camera ferma)
#   2_Consegna_oggetto    - una persona passa un oggetto all'altra
#   3_Mezzo_camera_cielo  - un'auto va dritta tra le case, la camera sale lenta in cielo
# Per renderizzare: scegli la scena in alto a destra > Render > Render Animation.

import bpy, bmesh, math

FPS = 24
RES = (1080, 1920)            # verticale
RES_PERCENT = 50              # 50% = 540x960 (metti 100 per Full HD)
DAY_SKY = (0.45, 0.65, 0.95)

# ---------- helper ----------
def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)

def col(name, rgb):
    m = bpy.data.materials.get(name)
    if not m:
        m = bpy.data.materials.new(name)
        m.diffuse_color = (*rgb, 1)
    return m

def obj(sc, name, kind, size, loc, color, parent=None, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    if kind == 'cube':
        bmesh.ops.create_cube(bm, size=1)
    elif kind == 'sphere':
        bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=0.5)
    else:  # cilindro con asse Z
        bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.5, radius2=0.5, depth=1)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(col(*color))
    o = bpy.data.objects.new(name, me)
    o.scale, o.location, o.rotation_euler = size, loc, rot
    sc.collection.objects.link(o)
    if parent:
        o.parent = parent
    return o

def empty(sc, name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None)
    e.location = loc
    sc.collection.objects.link(e)
    if parent:
        e.parent = parent
    return e

def new_scene(name, frames, sky=DAY_SKY):
    sc = bpy.data.scenes.new(name)
    sc.render.fps, sc.frame_start, sc.frame_end = FPS, 1, frames
    sc.render.resolution_x, sc.render.resolution_y = RES
    sc.render.resolution_percentage = RES_PERCENT
    sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading
    sh.light, sh.color_type, sh.background_type = 'STUDIO', 'MATERIAL', 'WORLD'
    sh.show_shadows, sh.show_cavity, sh.show_specular_highlight = True, True, False
    w = bpy.data.worlds.new(name + '_cielo')
    w.color = sky
    sc.world = w
    sc.render.filepath = f'//render/{name}/frame_'
    return sc

def camera(sc, loc, rot_deg, lens=35):
    cd = bpy.data.cameras.new(sc.name + '_cam')
    cd.lens, cd.sensor_width, cd.clip_end = lens, 35.6, 5000
    c = bpy.data.objects.new(sc.name + '_camera', cd)
    c.location = loc
    c.rotation_euler = [math.radians(a) for a in rot_deg]
    sc.collection.objects.link(c)
    sc.camera = c
    return c

def key(o, f, *paths):
    for p in paths:
        o.keyframe_insert(p, frame=f)

ROAD = ('Strada', (0.15, 0.15, 0.15))
SIDEWALK = ('Marciapiede', (0.45, 0.45, 0.42))
GRASS = ('Terreno', (0.25, 0.35, 0.2))
HOUSE = ('Casa', (0.88, 0.87, 0.83))
HOUSE2 = ('Casa beige', (0.8, 0.7, 0.5))
ROOF = ('Tetto', (0.55, 0.3, 0.2))
DARK = ('Finestre', (0.1, 0.1, 0.12))
BLACK = ('Gomme', (0.03, 0.03, 0.03))
RED = ('Fanali', (1, 0.05, 0.02))
VAN = ('Furgone', (0.95, 0.95, 0.95))
CAR = ('Auto', (0.2, 0.35, 0.8))
TREE = ('Alberi', (0.15, 0.4, 0.15))

def house(sc, x, y, w, d, h, color, facing, axis='y'):
    """Casa a cubo con tetto piatto, porta e finestre sul lato strada.
    w = misura lungo x, d = lungo y. facing = +1/-1: la facciata guarda
    verso +axis o -axis (axis = 'y' oppure 'x')."""
    obj(sc, 'Casa', 'cube', (w, d, h), (x, y, h / 2), color)
    obj(sc, 'Cornicione', 'cube', (w + 0.3, d + 0.3, 0.25), (x, y, h + 0.1), ROOF)
    if axis == 'y':
        fy = y + facing * (d / 2 + 0.02)
        place = lambda off, z, sx, sz: obj(sc, 'Facciata', 'cube', (sx, 0.05, sz), (x + off, fy, z), DARK)
        span = w
    else:
        fx = x + facing * (w / 2 + 0.02)
        place = lambda off, z, sx, sz: obj(sc, 'Facciata', 'cube', (0.05, sx, sz), (fx, y + off, z), DARK)
        span = d
    place(0, 1.05, 1.0, 2.1)                       # porta
    for off in (-span / 3, span / 3):
        for z in (1.5, h - 1.6):
            place(off, z, 1.1, 1.2)                # finestre

def vehicle(sc, name, length, width, height, color, van=False):
    root = empty(sc, name)
    obj(sc, name + ' scocca', 'cube', (length, width, height * 0.55), (0, 0, 0.35 + height * 0.275),
        color, root)
    if van:
        obj(sc, name + ' cassone', 'cube', (length * 0.7, width, height * 0.5),
            (-length * 0.15, 0, 0.35 + height * 0.8), color, root)
        obj(sc, name + ' vetro', 'cube', (0.05, width * 0.85, height * 0.3),
            (length * 0.36, 0, 0.35 + height * 0.75), DARK, root)
    else:
        obj(sc, name + ' abitacolo', 'cube', (length * 0.55, width * 0.9, height * 0.4),
            (-length * 0.05, 0, 0.35 + height * 0.75), DARK, root)
    for s in (-1, 1):
        obj(sc, name + ' fanale', 'cube', (0.05, 0.35, 0.15), (-length / 2 - 0.02, s * width * 0.35, 0.8),
            RED, root)
    wheels = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            w = obj(sc, name + ' ruota', 'cyl', (0.66, 0.66, 0.25),
                    (sx * length * 0.32, sy * width / 2, 0.33), BLACK, root, rot=(math.radians(90), 0, 0))
            wheels.append(w)
    return root, wheels

def drive(root, wheels, positions, axis):
    """positions: lista (frame, distanza). Muove lungo l'asse dato e gira le ruote."""
    base = root.location.copy()
    for f, d in positions:
        loc = base.copy()
        loc[axis] += d
        root.location = loc
        key(root, f, 'location')
        for w in wheels:
            w.rotation_euler = (math.radians(90), d / 0.33, 0)
            key(w, f, 'rotation_euler')

# ======================================================================
# 1) MEZZO CHE PASSA VICINO ALLE CASE (camera ferma sul marciapiede)
# ======================================================================
S1_FRAMES = 192                       # 8 s
S1_SPEED_KMH = 30.0
sc = new_scene('1_Mezzo_vicino_case', S1_FRAMES)
obj(sc, 'Terreno', 'cube', (400, 200, 0.02), (0, 0, -0.02), GRASS)
obj(sc, 'Strada', 'cube', (400, 7, 0.02), (0, 0, 0), ROAD)
obj(sc, 'Marciapiede vicino', 'cube', (400, 2, 0.15), (0, -4.5, 0.075), SIDEWALK)
obj(sc, 'Marciapiede case', 'cube', (400, 2, 0.15), (0, 4.5, 0.075), SIDEWALK)
x = -60.0
i = 0
while x < 60:
    w = 9 + (i % 3)
    house(sc, x + w / 2, 10, w - 0.6, 9, 6 + (i % 2) * 1.2, HOUSE if i % 3 else HOUSE2, -1)
    x += w
    i += 1
van, vw = vehicle(sc, 'Furgone', 5.5, 2.1, 2.4, VAN, van=True)
van.location = (-45, 1.8, 0)
v = S1_SPEED_KMH / 3.6
drive(van, vw, [(f, v * (f - 1) / FPS) for f in range(1, S1_FRAMES + 1)], axis=0)
camera(sc, (6, -6.5, 1.6), (87, 0, 62), lens=28)   # vista di 3/4 lungo la strada

# ======================================================================
# 2) DUE PERSONE: UNA PASSA UN OGGETTO ALL'ALTRA
# ======================================================================
S2_FRAMES = 144                       # 6 s
sc = new_scene('2_Consegna_oggetto', S2_FRAMES, sky=(0.75, 0.75, 0.75))
obj(sc, 'Pavimento', 'cube', (30, 30, 0.02), (0, 0, -0.01), ('Pavimento', (0.6, 0.58, 0.55)))
obj(sc, 'Parete', 'cube', (30, 0.2, 6), (0, 4, 3), ('Parete', (0.82, 0.8, 0.76)))

ARM_LEN, SHOULDER_Z = 0.65, 1.42
def person(name, x, facing, shirt):
    """facing = +1 guarda verso +x, -1 verso -x. Ritorna l'empty della spalla verso la camera."""
    root = empty(sc, name, (x, 0, 0))
    skin, pants = ('Pelle', (0.85, 0.65, 0.5)), ('Pantaloni', (0.15, 0.18, 0.3))
    for s in (-1, 1):
        obj(sc, name + ' gamba', 'cyl', (0.16, 0.16, 0.85), (0, s * 0.1, 0.425), pants, root)
    obj(sc, name + ' busto', 'cube', (0.25, 0.45, 0.62), (0, 0, 1.17), shirt, root)
    obj(sc, name + ' testa', 'sphere', (0.24, 0.24, 0.28), (0, 0, 1.68), skin, root)
    obj(sc, name + ' naso', 'cube', (0.06, 0.04, 0.05), (facing * 0.12, 0, 1.68), skin, root)
    shoulders = {}
    for s in (-1, 1):
        sh = empty(sc, name + ' spalla', (0, s * 0.29, SHOULDER_Z), root)
        obj(sc, name + ' braccio', 'cube', (0.1, 0.1, ARM_LEN), (0, 0, -ARM_LEN / 2), shirt, sh)
        obj(sc, name + ' mano', 'sphere', (0.1, 0.1, 0.1), (0, 0, -ARM_LEN), skin, sh)
        shoulders[s] = sh
    return root, shoulders[-1]        # braccio dal lato camera (y negativo)

A, armA = person('Persona A', -0.62, +1, ('Maglia A', (0.8, 0.25, 0.2)))
B, armB = person('Persona B', 0.62, -1, ('Maglia B', (0.2, 0.45, 0.75)))
gift = obj(sc, 'Oggetto', 'cube', (0.2, 0.15, 0.15), (0, 0, 0), ('Oggetto', (1.0, 0.8, 0.1)))

def hand_pos(person_root, shoulder, angle_deg):
    a = math.radians(angle_deg)
    sx, sy = person_root.location.x, shoulder.location.y
    return (sx - math.sin(a) * ARM_LEN, sy, SHOULDER_Z - math.cos(a) * ARM_LEN)

# angoli spalla (attorno a Y): A verso +x = negativo, B verso -x = positivo
REST_A, REST_B, REACH = -8.0, 8.0, 72.0
GIVE_START, MEET, HANDOVER, BACK_END = 24, 60, 76, 112
for f in range(1, S2_FRAMES + 1):
    up = smooth((f - GIVE_START) / (MEET - GIVE_START))          # A allunga il braccio
    b_up = smooth((f - (GIVE_START + 14)) / (MEET - GIVE_START - 14))   # B allunga poco dopo
    a_down = smooth((f - HANDOVER) / (BACK_END - HANDOVER))      # A ritira il braccio
    b_back = smooth((f - HANDOVER) / (BACK_END - HANDOVER))      # B porta l'oggetto a se'
    angA = REST_A + (-REACH - REST_A) * up * (1 - a_down)
    angB = REST_B + (REACH - REST_B) * b_up - (REACH - 35.0) * b_back
    armA.rotation_euler = (0, math.radians(angA), 0)
    armB.rotation_euler = (0, math.radians(angB), 0)
    key(armA, f, 'rotation_euler')
    key(armB, f, 'rotation_euler')
    ha, hb = hand_pos(A, armA, angA), hand_pos(B, armB, angB)
    t = smooth((f - (HANDOVER - 6)) / 12)                       # passaggio di mano
    gift.location = [ha[k] + (hb[k] - ha[k]) * t for k in range(3)]
    gift.location.z += 0.06
    key(gift, f, 'location')
# ripresa ravvicinata di 3/4 dall'alto su mani e oggetto, volti fuori campo
from mathutils import Vector
S2_CAM, S2_TARGET, S2_LENS = Vector((0.8, -0.9, 1.6)), Vector((0.0, -0.29, 1.0)), 35
c2 = camera(sc, tuple(S2_CAM), (0, 0, 0), lens=S2_LENS)
c2.rotation_euler = (S2_TARGET - S2_CAM).to_track_quat('-Z', 'Y').to_euler()

# ======================================================================
# 3) MEZZO DRITTO TRA LE CASE, CAMERA CHE SALE LENTAMENTE IN CIELO
# ======================================================================
S3_FRAMES = 288                       # 12 s
S3_SPEED_KMH = 30.0
CAM_FOLLOW = 0.6                      # la camera avanza al 60% della velocita' dell'auto
RISE_START, RISE_HEIGHT = 48, 140.0
TILT_FROM, TILT_TO = 86.0, 122.0
sc = new_scene('3_Mezzo_camera_cielo', S3_FRAMES)
obj(sc, 'Terreno', 'cube', (600, 800, 0.02), (0, 300, -0.02), GRASS)
obj(sc, 'Strada', 'cube', (7, 800, 0.02), (0, 300, 0), ROAD)
for s in (-1, 1):
    obj(sc, 'Marciapiede', 'cube', (2, 800, 0.15), (s * 4.5, 300, 0.075), SIDEWALK)
    y = -30.0
    i = 0
    while y < 600:
        d = 9 + (i % 3)
        house(sc, s * 11, y + d / 2, 9, d - 0.6, 6 + ((i + (s > 0)) % 2) * 1.5,
              HOUSE if (i + (s > 0)) % 3 else HOUSE2, -s, axis='x')
        if i % 4 == 0:
            obj(sc, 'Albero', 'sphere', (3, 3, 3.5), (s * 6.2, y + 2, 3.2), TREE)
            obj(sc, 'Tronco', 'cyl', (0.3, 0.3, 2), (s * 6.2, y + 2, 1), ('Tronco', (0.35, 0.22, 0.12)))
        y += d
        i += 1
car, cw = vehicle(sc, 'Auto', 4.4, 1.8, 1.5, CAR)
car.rotation_euler = (0, 0, math.radians(90))   # muso verso +y
car.location = (1.6, 0, 0)
v = S3_SPEED_KMH / 3.6
ACC_S = 2.0                           # parte dopo 0,5 s e accelera dolce in 2 s
def dist(f):
    t = max(0.0, (f - 12) / FPS)
    return 0.5 * (v / ACC_S) * t * t if t < ACC_S else 0.5 * v * ACC_S + v * (t - ACC_S)
drive(car, cw, [(f, dist(f)) for f in range(1, S3_FRAMES + 1)], axis=1)
cam = camera(sc, (1.6, -7, 1.5), (TILT_FROM, 0, 0))
for f in range(1, S3_FRAMES + 1):
    s = (f - RISE_START) / (S3_FRAMES - RISE_START)
    z = 1.5 + RISE_HEIGHT * smooth(s) ** 1.6
    y = -7 + dist(f) * CAM_FOLLOW
    tilt = TILT_FROM + (TILT_TO - TILT_FROM) * smooth(s * 1.3)
    cam.location = (1.6, y, z)
    cam.rotation_euler = (math.radians(tilt), 0, 0)
    key(cam, f, 'location', 'rotation_euler')

# rimuovi la scena vuota iniziale, se c'e'
for s in list(bpy.data.scenes):
    if s.name == 'Scene' and len(s.objects) == 0 and len(bpy.data.scenes) > 1:
        try:
            bpy.data.scenes.remove(s)
        except Exception:
            pass
print('Animazioni pronte:', [s.name for s in bpy.data.scenes])
