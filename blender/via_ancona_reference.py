# Via Ancona - REFERENCE solo cubi (render Workbench, veloce)
# Blender 4.2+ / 5.x: Scripting > apri file > Run Script, poi Render > Render Animation.

import bpy, math

# ================= PARAMETRI =================
FPS, FRAME_END = 24, 480          # 20 s
RES = (540, 960)                  # verticale (alza a 1080x1920 se serve)
STREET_LEN = 260.0
ROAD_HALF = 4.0
CAR_X0, CAR_X1 = -2.75, 0.0       # dal marciapiede al centro strada
CAR_GO = 60                       # frame di partenza
CAR_STEER_DIST = 18.0             # metri per arrivare al centro
CAR_SPEED_KMH, CAR_ACCEL_S = 20.0, 3.0
CAM_H, CAM_BACK, CAM_UNDER_Z = 1.2, 6.0, -1.5
RISE_END = 48                     # fine salita dal sottosuolo
FOLLOW_START = 72                 # la camera segue a passo d'uomo
WALK = 1.4
UP_START, UP_END, UP_HEIGHT = 120, 430, 170.0   # salita lenta verso l'alto
TILT_START, TILT_END = 150, 290   # la camera alza lo sguardo al cielo
CLOUD_Z = (50.0, 58.0)            # strato nuvole che copre la citta'
DAY_START, DAY_END = 395, 440     # notte -> giorno (si vede solo cielo)
FORWARD_START, FORWARD_SPEED = 420, 12.0

def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps, sc.frame_start, sc.frame_end = FPS, 1, FRAME_END
sc.render.resolution_x, sc.render.resolution_y = RES

mats = {}
def col(name, rgb):
    if name not in mats:
        m = bpy.data.materials.new(name)
        m.diffuse_color = (*rgb, 1)
        mats[name] = m
    return mats[name]

def cube(name, loc, size, color, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name, o.scale = name, size
    o.data.materials.append(col(*color))
    if parent:
        o.parent = parent
    return o

ROAD = ('Strada', (0.12, 0.12, 0.12))
WALK_C = ('Marciapiede', (0.35, 0.35, 0.33))
WHITE = ('Case', (0.85, 0.85, 0.82))
BEIGE = ('Tufo', (0.7, 0.6, 0.42))
WALL = ('Muro', (0.55, 0.55, 0.52))
POLE = ('Lampioni', (0.4, 0.4, 0.4))
LAMP = ('Luce', (1.0, 0.8, 0.4))
GREEN = ('Alberi', (0.1, 0.3, 0.1))
CAR = ('Macchina', (0.95, 0.95, 0.95))
GLASS = ('Vetri', (0.05, 0.05, 0.07))
RED = ('Fanali', (1.0, 0.05, 0.02))
BLACK = ('Nero', (0.0, 0.0, 0.0))
CLOUD = ('Nuvole', (0.75, 0.75, 0.78))

L0, L1 = -40.0, STREET_LEN + 40.0
mid, ln = (L0 + L1) / 2, L1 - L0

# Strada, marciapiedi, sottosuolo nero
cube('Terreno', (0, mid, -0.02), (300, ln + 200, 0.02), ('Terreno', (0.08, 0.09, 0.07)))
cube('Strada', (0, mid, 0), (ROAD_HALF * 2, ln, 0.02), ROAD)
cube('Sottosuolo', (0, mid, -25.031), (300, ln + 200, 50), BLACK)
cube('Marciapiede', (-ROAD_HALF - 1, mid, 0.075), (2, ln, 0.15), WALK_C)
cube('Muretto destro', (ROAD_HALF + 1.15, mid, 0.5), (0.3, ln, 1.0), WALL)
cube('Ringhiera', (ROAD_HALF + 1.15, mid, 1.5), (0.05, ln, 0.6), POLE)

# Lampioni a destra
y = -10.0
while y < STREET_LEN:
    cube('Palo', (ROAD_HALF + 1.6, y, 4), (0.15, 0.15, 8), POLE)
    cube('Lampada', (ROAD_HALF + 0.6, y, 7.9), (1.4, 0.3, 0.15), LAMP)
    y += 25.0

# Case a sinistra (cubi) con muretti
y, i = -25.0, 0
while y < STREET_LEN - 10:
    w = 11.0 + (i * 7 % 3)
    h = 6.5 + (i * 5 % 3) * 0.4
    cy = y + w / 2
    cube(f'Casa {i}', (-12, cy, h / 2), (10, w - 0.4, h), WHITE)
    cube(f'Balcone {i}', (-6.3, cy, 3.3), (1.4, w * 0.8, 0.2), WHITE)
    cube(f'Muretto {i}', (-6.15, cy, 0.65), (0.3, w - 0.4, 1.3), BEIGE if i == 2 else WHITE)
    y += w
    i += 1

# Fondo strada: alberi e palazzine
cube('Pino', (ROAD_HALF + 4, STREET_LEN - 12, 7), (3, 3, 14), GREEN)
cube('Palma', (-ROAD_HALF - 4, STREET_LEN - 25, 5), (2.5, 2.5, 10), GREEN)
cube('Alberi fondo', (0, STREET_LEN + 18, 4), (50, 20, 8), GREEN)
cube('Palazzine destra', (16, STREET_LEN - 25, 4.5), (10, 40, 9), ('Rosa', (0.75, 0.6, 0.5)))

# Strato di nuvole (copre la citta' quando la camera sale)
cube('Nuvole', (0, mid, sum(CLOUD_Z) / 2), (4000, 4000, CLOUD_Z[1] - CLOUD_Z[0]), CLOUD)

# Macchina (cubi)
car = bpy.data.objects.new('Tipo', None)
sc.collection.objects.link(car)
cube('Scocca', (0, 0, 0.65), (1.8, 4.5, 0.7), CAR, car)
cube('Abitacolo', (0, -0.3, 1.25), (1.6, 2.8, 0.5), GLASS, car)
for s in (-1, 1):
    cube('Fanale', (s * 0.63, -2.27, 0.9), (0.4, 0.05, 0.15), RED, car)
    for sy in (-1, 1):
        cube('Ruota', (s * 0.8, sy * 1.4, 0.32), (0.25, 0.64, 0.64), BLACK, car)

# Animazione macchina: parte, si sposta verso il centro, poi dritta
v = CAR_SPEED_KMH / 3.6
acc = v / CAR_ACCEL_S
def car_dist(f):
    t = max(0.0, (f - CAR_GO) / FPS)
    if t < CAR_ACCEL_S:
        return 0.5 * acc * t * t
    return 0.5 * acc * CAR_ACCEL_S ** 2 + v * (t - CAR_ACCEL_S)
def car_x(d):
    return CAR_X0 + (CAR_X1 - CAR_X0) * smooth(d / CAR_STEER_DIST)
for f in range(1, FRAME_END + 1):
    d = car_dist(f)
    car.location = (car_x(d), d, 0)
    slope = (car_x(d + 0.5) - car_x(d - 0.5)) if d > 0.5 else 0.0
    car.rotation_euler = (0, 0, -math.atan(slope))
    car.keyframe_insert('location', frame=f)
    car.keyframe_insert('rotation_euler', frame=f)

# Camera
cd = bpy.data.cameras.new('FX3 35mm')
cd.lens, cd.sensor_width, cd.clip_end = 35, 35.6, 6000
cam = bpy.data.objects.new('Camera', cd)
sc.collection.objects.link(cam)
sc.camera = cam
for f in range(1, FRAME_END + 1):
    # x: segue la macchina verso il centro strada
    x = car_x(car_dist(f))
    # y: ferma, poi passo d'uomo, poi avanti nel cielo alla fine
    y = -CAM_BACK
    if f > FOLLOW_START:
        tf = (f - FOLLOW_START) / FPS
        y += WALK * (tf - 0.5 * tf * tf if tf < 1 else tf - 0.5)
    if f > FORWARD_START:
        tf = (f - FORWARD_START) / FPS
        y += FORWARD_SPEED * tf * smooth(tf / 1.5)
    # z: sale dal nero, poi lentamente verso l'alto
    z = CAM_UNDER_Z + (CAM_H - CAM_UNDER_Z) * smooth((f - 1) / (RISE_END - 1))
    if f > UP_START:
        z = CAM_H + UP_HEIGHT * smooth((f - UP_START) / (UP_END - UP_START)) ** 1.5
    tilt = 87.0 + 30.0 * smooth((f - TILT_START) / (TILT_END - TILT_START))
    cam.location = (x, y, z)
    cam.rotation_euler = (math.radians(tilt), 0, 0)
    cam.keyframe_insert('location', frame=f)
    cam.keyframe_insert('rotation_euler', frame=f)

# Cielo notte -> giorno (colore di sfondo del Workbench)
world = bpy.data.worlds.new('Cielo')
sc.world = world
world.color = (0.01, 0.015, 0.05)
world.keyframe_insert('color', frame=DAY_START)
world.color = (0.45, 0.65, 0.95)
world.keyframe_insert('color', frame=DAY_END)

# Render Workbench
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light, sh.color_type = 'STUDIO', 'MATERIAL'
sh.background_type = 'WORLD'
sh.show_shadows, sh.show_cavity = True, True
sh.show_specular_highlight = False
sc.render.filepath = '//reference/frame_'
print('Reference Via Ancona pronta.')
