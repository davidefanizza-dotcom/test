# Via Ancona - scena notturna con forme semplici
# Blender 4.2+ / 5.x. Apri Blender > Scripting > Apri questo file > Run Script.
# Crea: strada, case, marciapiede, muro con ringhiera, lampioni, alberi in fondo,
# macchina (Tipo SW semplificata), nuvole, cielo notte->giorno, camera animata.

import bpy, math, random

# ================= PARAMETRI =================
FPS = 24
FRAME_END = 480            # 20 s totali
RES = (1080, 1920)         # verticale
SEED = 7

STREET_LEN = 260.0         # lunghezza strada (m)
ROAD_HALF = 4.0            # carreggiata: da -4 a +4 m
SIDEWALK_W = 2.0           # marciapiede sinistro
HOUSE_FRONT_X = -7.0       # facciata case

CAR_X = -2.75              # macchina vicino al marciapiede sinistro
CAR_Y0 = 0.0               # davanti alla casa 45
CAR_GO = 60                # frame in cui la macchina parte
CAR_ACCEL_S = 3.0          # secondi di accelerazione dolce
CAR_SPEED_KMH = 20.0       # velocita' normale, non veloce

CAM_LENS = 35.0            # Sony FX3 full frame, 35 mm
CAM_H = 1.2
CAM_BACK = 6.0             # distanza dietro il centro della macchina
CAM_UNDER_Z = -1.5         # partenza sotto la strada
RISE_END = 48              # fine salita dal sottosuolo
FOLLOW_START = 72          # la camera inizia a seguire a passo d'uomo
WALK_SPEED = 1.4           # m/s
SKY_START = 240            # inizio salita in cielo
SKY_RISE_END = 400         # fine salita
SKY_HEIGHT = 320.0         # quota finale
CLOUD_Z = (40.0, 110.0)    # strato di nuvole che copre la citta'
DAY_START = 380            # notte -> giorno solo quando si vede solo cielo
DAY_END = 430
FORWARD_SPEED = 25.0       # m/s in avanti nel cielo (frame finali)

random.seed(SEED)

# ================= SCENA VUOTA =================
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = FPS
scene.frame_start, scene.frame_end = 1, FRAME_END
scene.render.resolution_x, scene.render.resolution_y = RES

# ================= HELPER =================
def principled(m):
    return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')

def mat(name, color, rough=0.6, metal=0.0, emit=None, strength=0.0, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = principled(m)
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if coat and 'Coat Weight' in b.inputs:
        b.inputs['Coat Weight'].default_value = coat
    if emit:
        key = 'Emission Color' if 'Emission Color' in b.inputs else 'Emission'
        b.inputs[key].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = strength
    return m

def noisy(m, scale, c1, c2):
    """Aggiunge variazione di colore (sporco, toppe) a un materiale."""
    nt = m.node_tree
    b = principled(m)
    tex = nt.nodes.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = scale
    tex.inputs['Detail'].default_value = 8
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (*c1, 1)
    ramp.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(tex.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    return m

def box(name, loc, size, m, bevel=0.0, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(m)
    if bevel:
        bv = o.modifiers.new('Bevel', 'BEVEL')
        bv.width, bv.segments = bevel, 3
    if parent:
        o.parent = parent
    return o

def cyl(name, loc, r, depth, m, rot=(0, 0, 0), verts=24, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth,
                                        location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    bpy.ops.object.transform_apply(rotation=True)
    o.data.materials.append(m)
    if parent:
        o.parent = parent
    return o

def blob(name, loc, size, m, sub=2):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = size
    o.data.materials.append(m)
    d = o.modifiers.new('Irregolare', 'DISPLACE')
    t = bpy.data.textures.new(name + '_tex', 'CLOUDS')
    t.noise_scale = 0.6
    d.texture, d.strength = t, 0.35
    return o

def arr(o, count, offset):
    a = o.modifiers.new('Array', 'ARRAY')
    a.count = count
    a.use_relative_offset = False
    a.use_constant_offset = True
    a.constant_offset_displace = offset
    return o

def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)

# ================= MATERIALI =================
M = {
    'asphalt': noisy(mat('Asfalto', (0.25, 0.24, 0.23), 0.85), 2.5, (0.17, 0.165, 0.16), (0.30, 0.29, 0.27)),
    'ground': mat('Terreno', (0.05, 0.05, 0.045), 1.0),
    'black': mat('Sottosuolo', (0, 0, 0), 1.0),
    'sidewalk': noisy(mat('Marciapiede', (0.4, 0.39, 0.37), 0.9), 6, (0.32, 0.31, 0.29), (0.45, 0.44, 0.42)),
    'curb': mat('Cordolo', (0.5, 0.5, 0.48), 0.8),
    'white': noisy(mat('Intonaco bianco', (0.8, 0.8, 0.77), 0.8), 3, (0.68, 0.67, 0.63), (0.85, 0.85, 0.82)),
    'beige': noisy(mat('Tufo beige', (0.62, 0.52, 0.36), 0.85), 4, (0.55, 0.45, 0.30), (0.68, 0.58, 0.42)),
    'brownwall': mat('Intonaco marrone', (0.35, 0.27, 0.22), 0.8),
    'shutter': mat('Persiane marroni', (0.12, 0.07, 0.045), 0.6),
    'iron': mat('Ferro', (0.15, 0.15, 0.15), 0.5, metal=0.8),
    'concrete': noisy(mat('Cemento', (0.5, 0.49, 0.46), 0.9), 3, (0.40, 0.39, 0.36), (0.55, 0.54, 0.51)),
    'pole': mat('Palo', (0.45, 0.45, 0.45), 0.4, metal=0.7),
    'lamp': mat('Lampada', (1, 0.8, 0.5), 0.3, emit=(1, 0.65, 0.3), strength=40),
    'walllamp': mat('Applique', (1, 0.9, 0.7), 0.3, emit=(1, 0.75, 0.45), strength=8),
    'leaf': mat('Foglie', (0.03, 0.07, 0.02), 0.9),
    'leaf2': mat('Foglie scure', (0.015, 0.035, 0.01), 0.95),
    'trunk': mat('Tronco', (0.12, 0.08, 0.05), 0.9),
    'paint': mat('Carrozzeria bianca', (0.85, 0.85, 0.83), 0.25, coat=1.0),
    'glass': mat('Vetri scuri', (0.01, 0.01, 0.012), 0.05, metal=0.3),
    'tyre': mat('Gomma', (0.02, 0.02, 0.02), 0.9),
    'rim': mat('Cerchi', (0.3, 0.3, 0.32), 0.3, metal=1.0),
    'blackplastic': mat('Plastica nera', (0.02, 0.02, 0.02), 0.6),
    'taillight': mat('Fanali posteriori', (0.6, 0, 0), 0.2, emit=(1, 0.02, 0.01), strength=12),
    'headlight': mat('Fari', (1, 1, 1), 0.1, emit=(1, 0.95, 0.85), strength=20),
    'plate': mat('Targa', (0.9, 0.9, 0.9), 0.4, emit=(1, 1, 1), strength=0.6),
    'darkcar': mat('Auto parcheggiata', (0.06, 0.06, 0.07), 0.3),
}

# ================= TERRENO E SOTTOSUOLO =================
L0, L1 = -40.0, STREET_LEN + 40.0
mid, ln = (L0 + L1) / 2, L1 - L0
box('Terreno', (0, mid, -0.01), (300, ln + 200, 0.02), M['ground'])
box('Strada', (0, mid, 0.0), (ROAD_HALF * 2, ln, 0.02), M['asphalt'])
# Blocco nero sotto la strada: la camera parte qui dentro (tutto nero)
box('Sottosuolo nero', (0, mid, -25.05), (300, ln + 200, 50), M['black'])

# Marciapiede sinistro + cordolo
sw_x = -ROAD_HALF - SIDEWALK_W / 2
box('Marciapiede', (sw_x, mid, 0.075), (SIDEWALK_W, ln, 0.15), M['sidewalk'])
box('Cordolo', (-ROAD_HALF - 0.1, mid, 0.08), (0.2, ln, 0.16), M['curb'])

# Lato destro: banchina, muretto in cemento, ringhiera
box('Banchina destra', (ROAD_HALF + 0.5, mid, 0.05), (1.0, ln, 0.1), M['sidewalk'])
box('Muretto destro', (ROAD_HALF + 1.15, mid, 0.5), (0.3, ln, 1.0), M['concrete'])
for i, z in enumerate((1.35, 1.75)):
    box(f'Ringhiera barra {i}', (ROAD_HALF + 1.15, mid, z), (0.04, ln, 0.04), M['iron'])
post = box('Ringhiera montanti', (ROAD_HALF + 1.15, L0, 1.4), (0.04, 0.04, 0.8), M['iron'])
arr(post, int(ln / 0.15), (0, 0.15, 0))

# ================= LAMPIONI (lato destro) =================
y = -10.0
i = 0
while y < STREET_LEN:
    px = ROAD_HALF + 1.6
    cyl(f'Lampione {i}', (px, y, 4.0), 0.08, 8.0, M['pole'], verts=12)
    box(f'Braccio {i}', (px - 0.6, y, 7.95), (1.3, 0.08, 0.08), M['pole'])
    box(f'Testa {i}', (px - 1.2, y, 7.85), (0.5, 0.25, 0.1), M['lamp'])
    ld = bpy.data.lights.new(f'Luce lampione {i}', 'SPOT')
    ld.energy, ld.color = 1800, (1.0, 0.62, 0.32)
    ld.spot_size, ld.spot_blend = math.radians(120), 0.6
    if hasattr(ld, 'shadow_soft_size'):
        ld.shadow_soft_size = 0.3
    lo = bpy.data.objects.new(f'Luce lampione {i}', ld)
    lo.location = (px - 1.2, y, 7.7)
    scene.collection.objects.link(lo)
    y += 25.0
    i += 1

# ================= CASE (lato sinistro) =================
def house(idx, y0, w, beige_base):
    h = random.uniform(6.4, 7.4)
    d = 10.0
    cx = HOUSE_FRONT_X - d / 2
    box(f'Casa {idx}', (cx, y0, h / 2), (d, w - 0.3, h), M['white'])
    # cornicione tetto piano
    box(f'Cornicione {idx}', (HOUSE_FRONT_X + 0.15, y0, h - 0.1), (0.3, w - 0.3, 0.2), M['white'])
    # balcone primo piano
    box(f'Balcone {idx}', (HOUSE_FRONT_X + 0.7, y0, 3.3), (1.4, w * 0.8, 0.2), M['white'])
    box(f'Parapetto {idx}', (HOUSE_FRONT_X + 1.35, y0, 3.8), (0.1, w * 0.8, 0.8),
        M['beige'] if beige_base else M['white'])
    if random.random() < 0.35:
        box(f'Fascia marrone {idx}', (HOUSE_FRONT_X + 0.02, y0, 4.8), (0.05, w * 0.6, 2.0), M['brownwall'])
    # finestre con persiane (2 piani x 2)
    for fz in (1.6, 4.7):
        for fy in (-w * 0.25, w * 0.25):
            box(f'Persiana {idx}', (HOUSE_FRONT_X + 0.03, y0 + fy, fz), (0.06, 1.2, 1.5), M['shutter'])
    box(f'Portone {idx}', (HOUSE_FRONT_X + 0.03, y0, 1.15), (0.06, 1.0, 2.2), M['shutter'])
    # muretto di cinta sul marciapiede con cancello
    wall_m = M['beige'] if beige_base else M['white']
    fx = -ROAD_HALF - SIDEWALK_W - 0.15
    seg = (w - 1.6) / 2
    for s in (-1, 1):
        box(f'Muretto {idx}', (fx, y0 + s * (0.8 + seg / 2), 0.65), (0.3, seg, 1.3), wall_m)
        box(f'Ringhiera casa {idx}', (fx, y0 + s * (0.8 + seg / 2), 1.6), (0.04, seg, 0.6), M['iron'])
        box(f'Pilastro {idx}', (fx, y0 + s * 0.8, 0.9), (0.4, 0.4, 1.8), M['white'])
    box(f'Cancello {idx}', (fx, y0, 0.85), (0.04, 1.2, 1.6), M['iron'])
    # applique accesa
    box(f'Applique {idx}', (HOUSE_FRONT_X + 0.1, y0 + 0.9, 2.5), (0.12, 0.2, 0.2), M['walllamp'])
    # cespuglio in giardino
    if random.random() < 0.5:
        blob(f'Cespuglio {idx}', (fx - 1.5, y0 + random.uniform(-w / 3, w / 3), 1.3),
             (1.4, 1.6, 1.3), M['leaf'])

y = -25.0
idx = 0
while y < STREET_LEN - 10:
    w = random.uniform(10.0, 13.0)
    house(idx, y + w / 2, w, beige_base=(idx == 2 or random.random() < 0.2))
    y += w
    idx += 1

# Case basse in fondo a destra (rosa), oltre il muretto
for k in range(3):
    box(f'Palazzina destra {k}', (14 + k * 2, STREET_LEN - 40 + k * 14, 4.5), (10, 12, 9),
        mat(f'Intonaco rosa {k}', (0.7, 0.55, 0.45), 0.85))

# ================= FONDO STRADA: alberi =================
# Pino (coni sovrapposti)
px, py = ROAD_HALF + 4, STREET_LEN - 12
cyl('Pino tronco', (px, py, 6), 0.25, 12, M['trunk'], verts=10)
for j in range(6):
    bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=2.6 - j * 0.35, depth=3.0,
                                    location=(px, py, 4.5 + j * 2.0))
    c = bpy.context.object
    c.name = f'Pino chioma {j}'
    c.data.materials.append(M['leaf'])
# Palma
qx, qy = -ROAD_HALF - 4, STREET_LEN - 25
cyl('Palma tronco', (qx, qy, 4.5), 0.25, 9, M['trunk'], verts=10)
for j in range(9):
    a = j / 9 * math.tau
    bpy.ops.mesh.primitive_cube_add(size=1, location=(qx + math.cos(a) * 1.4, qy + math.sin(a) * 1.4, 8.9),
                                    rotation=(0, math.radians(20), a))
    f = bpy.context.object
    f.name = f'Palma foglia {j}'
    f.scale = (3.0, 0.5, 0.05)
    f.data.materials.append(M['leaf'])
# Macchia verde in fondo
for j in range(14):
    blob(f'Alberi fondo {j}', (random.uniform(-25, 25), STREET_LEN + random.uniform(8, 30),
                               random.uniform(2.5, 5)),
         (random.uniform(3, 6), random.uniform(3, 5), random.uniform(3, 5)), M['leaf2'])
# Muro di fine strada
box('Muro fondo', (0, STREET_LEN + 4, 0.8), (30, 0.3, 1.6), M['concrete'])

# Auto parcheggiate lontane (sul lato sinistro, fuori dal tragitto)
for k, yy in enumerate((140, 165, 185)):
    box(f'Auto parcheggiata {k}', (CAR_X, yy, 0.75), (1.75, 4.2, 1.1), M['darkcar'], bevel=0.15)

# ================= MACCHINA (Tipo SW semplificata) =================
car = bpy.data.objects.new('Tipo', None)
scene.collection.objects.link(car)
car.location = (CAR_X, CAR_Y0, 0)
P = car
box('Scocca', (0, 0, 0.68), (1.79, 4.55, 0.72), M['paint'], bevel=0.12, parent=P)
box('Abitacolo', (0, -0.25, 1.28), (1.62, 2.9, 0.5), M['paint'], bevel=0.1, parent=P)
box('Lunotto', (0, -1.72, 1.25), (1.4, 0.04, 0.42), M['glass'], parent=P)
box('Parabrezza', (0, 1.22, 1.25), (1.45, 0.04, 0.45), M['glass'], parent=P)
for s in (-1, 1):
    box('Vetri laterali', (s * 0.815, -0.25, 1.3), (0.02, 2.6, 0.38), M['glass'], parent=P)
    box('Barre tetto', (s * 0.62, -0.25, 1.56), (0.05, 2.6, 0.05), M['blackplastic'], parent=P)
    box('Fanale posteriore', (s * 0.63, -2.27, 0.98), (0.42, 0.04, 0.13), M['taillight'], parent=P)
    box('Faro', (s * 0.63, 2.27, 0.85), (0.4, 0.04, 0.12), M['headlight'], parent=P)
box('Paraurti posteriore', (0, -2.26, 0.4), (1.8, 0.1, 0.22), M['blackplastic'], parent=P)
box('Targa', (0, -2.29, 0.72), (0.52, 0.02, 0.12), M['plate'], parent=P)
box('Terzo stop', (0, -1.75, 1.5), (0.5, 0.03, 0.04), M['taillight'], parent=P)
wheels = []
for sx in (-1, 1):
    for sy in (-1, 1):
        w = cyl('Ruota', (sx * 0.8, sy * 1.38, 0.32), 0.32, 0.22, M['tyre'],
                rot=(0, math.radians(90), 0), parent=P)
        cyl('Cerchio', (sx * 0.12, 0, 0), 0.2, 0.02, M['rim'],
            rot=(0, math.radians(90), 0), verts=10, parent=w)
        wheels.append(w)
# luci della macchina
for s, (name, col, en, y_, rot_x) in enumerate((('Luce fari', (1, 0.95, 0.85), 400, 2.4, math.radians(85)),
                                                ('Luce stop', (1, 0.05, 0.02), 3, -2.4, math.radians(-85)))):
    ld = bpy.data.lights.new(name, 'SPOT')
    ld.energy, ld.color, ld.spot_size = en, col, math.radians(70)
    lo = bpy.data.objects.new(name, ld)
    lo.location = (0, y_, 0.8)
    lo.rotation_euler = (rot_x, 0, 0)
    lo.parent = car
    scene.collection.objects.link(lo)

# Animazione macchina: ferma, accelerazione dolce, poi velocita' costante
v = CAR_SPEED_KMH / 3.6
acc = v / CAR_ACCEL_S
for f in range(1, FRAME_END + 1):
    t = max(0.0, (f - CAR_GO) / FPS)
    dist = 0.5 * acc * t * t if t < CAR_ACCEL_S else 0.5 * acc * CAR_ACCEL_S ** 2 + v * (t - CAR_ACCEL_S)
    car.location.y = CAR_Y0 + dist
    car.keyframe_insert('location', index=1, frame=f)
    for w in wheels:
        w.rotation_euler.x = -dist / 0.32
        w.keyframe_insert('rotation_euler', index=0, frame=f)

# ================= NUVOLE (coprono la citta' durante la salita) =================
cl = box('Nuvole', (0, STREET_LEN / 2, sum(CLOUD_Z) / 2),
         (5000, 5000, CLOUD_Z[1] - CLOUD_Z[0]), M['black'])
cl.data.materials.clear()
cm = bpy.data.materials.new('Nuvole volume')
cm.use_nodes = True
nt = cm.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
out = nt.nodes.new('ShaderNodeOutputMaterial')
vol = nt.nodes.new('ShaderNodeVolumePrincipled')
vol.inputs['Color'].default_value = (0.9, 0.92, 0.95, 1)
# leggero bagliore arancio delle luci della citta' sulle nuvole di notte
vol.inputs['Emission Color'].default_value = (1.0, 0.6, 0.35, 1)
vol.inputs['Emission Strength'].default_value = 0.004
tex = nt.nodes.new('ShaderNodeTexNoise')
tex.inputs['Scale'].default_value = 0.012
tex.inputs['Detail'].default_value = 6
coord = nt.nodes.new('ShaderNodeTexCoord')
nt.links.new(coord.outputs['Object'], tex.inputs['Vector'])
ramp = nt.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position = 0.42
ramp.color_ramp.elements[0].color = (0.06, 0.06, 0.06, 1)   # foschia leggera ovunque
ramp.color_ramp.elements[1].position = 0.6
ramp.color_ramp.elements[1].color = (0.6, 0.6, 0.6, 1)
nt.links.new(tex.outputs['Fac'], ramp.inputs['Fac'])
nt.links.new(ramp.outputs['Color'], vol.inputs['Density'])
nt.links.new(vol.outputs['Volume'], out.inputs['Volume'])
cl.data.materials.append(cm)

# ================= CIELO: notte -> giorno =================
world = bpy.data.worlds.new('Cielo')
scene.world = world
world.use_nodes = True
wn = world.node_tree
for n in list(wn.nodes):
    wn.nodes.remove(n)
wout = wn.nodes.new('ShaderNodeOutputWorld')
bg = wn.nodes.new('ShaderNodeBackground')
tc = wn.nodes.new('ShaderNodeTexCoord')
sep = wn.nodes.new('ShaderNodeSeparateXYZ')
wn.links.new(tc.outputs['Generated'], sep.inputs['Vector'])

def gradient(c_low, c_high):
    m = wn.nodes.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    rgba = [s for s in m.inputs if s.type == 'RGBA']
    rgba[0].default_value = (*c_low, 1)
    rgba[1].default_value = (*c_high, 1)
    wn.links.new(sep.outputs['Z'], m.inputs[0])
    return m, next(s for s in m.outputs if s.type == 'RGBA')

night, night_out = gradient((0.012, 0.018, 0.04), (0.002, 0.004, 0.015))
day, day_out = gradient((0.75, 0.85, 1.0), (0.2, 0.42, 0.95))
mix = wn.nodes.new('ShaderNodeMix')
mix.data_type = 'RGBA'
rgba = [s for s in mix.inputs if s.type == 'RGBA']
wn.links.new(night_out, rgba[0])
wn.links.new(day_out, rgba[1])
wn.links.new(next(s for s in mix.outputs if s.type == 'RGBA'), bg.inputs['Color'])
wn.links.new(bg.outputs['Background'], wout.inputs['Surface'])
fac = mix.inputs[0]
fac.default_value = 0.0
fac.keyframe_insert('default_value', frame=DAY_START)
fac.default_value = 1.0
fac.keyframe_insert('default_value', frame=DAY_END)

# Luna / sole
sd = bpy.data.lights.new('Luna-Sole', 'SUN')
sun = bpy.data.objects.new('Luna-Sole', sd)
scene.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), 0, math.radians(30))
sd.color, sd.energy = (0.6, 0.7, 1.0), 0.3
sd.keyframe_insert('energy', frame=DAY_START)
sd.keyframe_insert('color', frame=DAY_START)
sd.color, sd.energy = (1.0, 0.97, 0.92), 4.0
sd.keyframe_insert('energy', frame=DAY_END)
sd.keyframe_insert('color', frame=DAY_END)

# ================= CAMERA =================
cd = bpy.data.cameras.new('FX3 35mm')
cd.lens, cd.sensor_width = CAM_LENS, 35.6
cd.clip_end = 5000
cam = bpy.data.objects.new('Camera', cd)
scene.collection.objects.link(cam)
scene.camera = cam

cam_y0 = CAR_Y0 - CAM_BACK
for f in range(1, FRAME_END + 1):
    x, yv = CAR_X, cam_y0
    # 1) salita dal sottosuolo nero fino dietro la macchina
    z = CAM_UNDER_Z + (CAM_H - CAM_UNDER_Z) * smooth((f - 1) / (RISE_END - 1))
    tilt = 87.0
    # 2) segue la macchina a passo d'uomo (partenza dolce)
    if f > FOLLOW_START:
        tf = (f - FOLLOW_START) / FPS
        yv += WALK_SPEED * (tf - 0.5 * min(tf, 1.0) ** 2 if tf < 1 else tf - 0.5)
    # 3) salita dritta in cielo: solo verso l'alto, guardando il cielo
    if f > SKY_START:
        tf = (SKY_START - FOLLOW_START) / FPS
        yv = cam_y0 + WALK_SPEED * (tf - 0.5)
        s = (f - SKY_START) / (SKY_RISE_END - SKY_START)
        z = CAM_H + SKY_HEIGHT * (smooth(s) if s < 1 else 1 + (s - 1) * 0.05)
        tilt = 87.0 + 33.0 * smooth((f - SKY_START) / 45)
        # 4) avanti nel cielo, solo quando si vede solo cielo
        if f > DAY_START:
            tf2 = (f - DAY_START) / FPS
            yv += FORWARD_SPEED * tf2 * smooth(tf2 / 1.5)
            tilt -= 10.0 * smooth((f - DAY_START) / 60)
    cam.location = (x, yv, z)
    cam.rotation_euler = (math.radians(tilt), 0, 0)
    cam.keyframe_insert('location', frame=f)
    cam.keyframe_insert('rotation_euler', frame=f)

# ================= RENDER =================
engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
scene.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in engines else 'BLENDER_EEVEE'
ee = scene.eevee
for attr, val in (('volumetric_end', 3000.0), ('volumetric_tile_size', '8'),
                  ('use_shadows', True), ('use_raytracing', True), ('taa_render_samples', 64)):
    if hasattr(ee, attr):
        try:
            setattr(ee, attr, val)
        except Exception:
            pass
scene.render.use_motion_blur = True
try:
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass
scene.view_settings.exposure = 0.3
scene.render.filepath = '//render/via_ancona_'
scene.frame_set(1)
print('Scena Via Ancona pronta.')
