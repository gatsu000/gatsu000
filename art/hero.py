"""Hero: a slab sword driven into a hill of dead monitors. Run through Blender."""

import argparse
import math
import random
import sys
from itertools import pairwise
from pathlib import Path

import bpy
from mathutils import Matrix, Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit

parser = argparse.ArgumentParser()
parser.add_argument("--tubes", required=True)
parser.add_argument("--out", required=True)
parser.add_argument("--frames", type=int, default=60)
parser.add_argument("--only", type=int)
parser.add_argument("--part", default="0/1", help="render every n-th frame, as offset/n")
parser.add_argument("--samples", type=int, default=96)
parser.add_argument("--look", choices=["final", "clay", "wire"], default="final")
parser.add_argument("--scale", type=int, default=100)
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
FRAMES = args.frames
W, H = 600, 584

scene = kit.reset(W, H, args.samples)
scene.render.resolution_percentage = args.scale
kit.ambient((0.05, 0.07, 0.55), 0.35)
fog = (15, 62, 0.93)

shells = [
    kit.material("beige", (0.62, 0.62, 0.70), 0.5, noise=0.35, scale=3, fog=fog),
    kit.material("grey", (0.38, 0.40, 0.52), 0.5, noise=0.4, scale=3, fog=fog),
    kit.material("navy", (0.07, 0.08, 0.26), 0.4, noise=0.4, scale=3, fog=fog),
    kit.material("black", (0.022, 0.022, 0.05), 0.35, noise=0.3, scale=3, fog=fog),
]
pale = kit.material("pale", (0.80, 0.80, 0.86), 0.45, noise=0.2, scale=2.5)
dark = kit.material("dark", (0.012, 0.012, 0.035), 0.4)
rubber = kit.material("rubber", (0.008, 0.008, 0.025), 0.5)
steel = kit.material("steel", (0.012, 0.014, 0.07), 0.7, fog=(24, 90, 0.8))
led_g = kit.material("led_g", (0.10, 0.9, 0.05), emit=9)
led_r = kit.material("led_r", (1.0, 0.03, 0.02), emit=9)

rack = kit.Tubes(args.tubes, FRAMES)
tube, cycle = rack.tube, rack.cycle


# The hill. Hardware sits on its surface, mostly facing the viewer.
def hill(x, y):
    r = math.hypot(x / 13.0, (y - 3.2) / 8.0)
    return 6.0 * max(0.0, 1 - r**1.3) - 1.9 + 0.25 * noise.noise((x * 0.6, y * 0.6, 4))


def ground(bm):
    n, grid = 60, {}
    for i in range(n + 1):
        for j in range(n + 1):
            x, y = -32 + 64 * i / n, -9 + 64 * j / n
            grid[i, j] = bm.verts.new((x, y, hill(x, y) - 0.35))
    for i in range(n):
        for j in range(n):
            bm.faces.new([grid[i, j], grid[i + 1, j], grid[i + 1, j + 1], grid[i, j + 1]])


kit.mesh("ground", ground, [kit.material("soil", (0.02, 0.022, 0.09), 0.8, fog=fog)], smooth=True)

rand = random.Random(20)
SWORD = Vector((0.55, 1.6, 0))
busy = []
stock = {}
for shell in shells:
    for led, tint in ((led_g, "g"), (led_r, "r")):
        stock[shell.name, tint] = (shell, led)


def clone(kind, make):
    """Share mesh data between copies of the same model."""
    if kind not in stock:
        obj = make()
        stock[kind] = obj
        return obj
    copy = stock[kind].copy()
    bpy.context.collection.objects.link(copy)
    for child in stock[kind].children:
        kid = child.copy()
        kid.parent = copy
        bpy.context.collection.objects.link(kid)
    return copy


pool = ["static", "blue", "off", "off", "off", "stop", "bars", "test", "scope", "scroll", "off", "off", "off"]
speed = {"static": 1, "blue": 2, "test": 7, "scope": 2, "scroll": 5}
tries = 0
while len(busy) < 330 and tries < 16000:
    tries += 1
    x, y = rand.uniform(-12.5, 12.5), rand.uniform(-6.4, 7.5)
    z = hill(x, y)
    if z < -1.75 and rand.random() < 0.6:
        continue
    size = rand.uniform(0.75, 1.25)
    if any((x - a) ** 2 + ((y - b) * 1.1) ** 2 < (0.52 * (size + s)) ** 2 for a, b, s in busy):
        continue
    if y < -2.4 and abs(x) < 7.0:
        continue
    busy.append((x, y, size))
    turn = rand.gauss(0, 24)
    tilt = (rand.gauss(-4, 11), rand.gauss(0, 13), turn)
    shell = rand.choice([0, 0, 1, 1, 2, 3])
    roll = rand.random()
    if roll < 0.74:
        name = rand.choice(pool)
        power = {"off": 0, "static": 1.5, "blue": 1.3, "bars": 1.5}.get(name, 1.9)
        seq = cycle(name, speed[name]) if name in speed else None
        led = led_r if name == "off" else led_g
        obj = clone(
            ("crt", shell, name),
            lambda shell=shell, name=name, power=power, seq=seq, led=led: kit.crt(
                shells[shell], dark, tube(name, power, seq), led
            ),
        )
        kit.place(obj, (x, y, z - 0.25 * size), tilt, size)
    elif roll < 0.9:
        obj = clone(("case", shell), lambda shell=shell: kit.desktop(shells[shell], dark, led_g))
        kit.place(obj, (x, y, z - 0.05), (tilt[0], tilt[1] + rand.choice([0, 0, 88]), turn), size)
    else:
        obj = clone(("keys", shell), lambda shell=shell: kit.keyboard(shells[shell], shells[rand.choice([0, 3])]))
        kit.place(obj, (x, y, z + 0.25), (rand.uniform(15, 50), tilt[1], turn), size)

# The name, one tube per letter.
glitch = {0: (8, [1, 2]), 1: (33, [2, 3, 4]), 2: (20, [3, 1]), 3: (46, [2, 4]), 4: (34, [4, 3, 2])}
for i, (x, z, yaw, lean, scale) in enumerate(
    [
        (-4.62, -0.42, 9, 2, 1.80),
        (-2.27, -0.22, 3, -3, 1.72),
        (0.08, -0.36, -2, 1.5, 1.80),
        (2.42, -0.20, -4, -2, 1.72),
        (4.75, -0.44, -9, 3, 1.82),
    ]
):
    start, burst = glitch[i]
    seq = [0] * FRAMES
    for k, cell in enumerate(burst):
        for f in (start + 2 * k, start + 2 * k + 1):
            seq[f % FRAMES] = cell
    obj = kit.crt(pale, dark, tube(f"name{i}", 1.55, seq), led_g)
    kit.place(obj, (x, -3.7, z), (0, lean, yaw), scale)

# Three monitors in the front row carry the page links.
for i, (name, x) in enumerate([("repos", -4.05), ("stars", 0.0), ("source", 4.05)]):
    obj = kit.crt([shells[1], pale, shells[1]][i], dark, tube(name, 1.35), led_g)
    kit.place(obj, (x, -5.6, -2.78), (-5, [1.5, -1, 2][i], [6, 0, -6][i]), 1.92)
for i, (x, y, z, rot, kind) in enumerate(
    [
        (-2.05, -5.3, -2.35, (8, -4, 14), "case"),
        (2.05, -5.2, -2.35, (6, 5, -12), "case"),
        (-6.5, -5.0, -2.3, (4, 6, 25), "case"),
        (6.6, -4.9, -2.4, (4, -6, -22), "case"),
        (-2.0, -5.5, -1.82, (24, 3, -7), "keys"),
        (2.1, -5.4, -1.82, (24, -3, 9), "keys"),
    ]
):
    if kind == "case":
        obj = kit.desktop(shells[i % 2], dark, led_g)
    else:
        obj = kit.keyboard(shells[0], shells[3])
    kit.place(obj, (x, y, z), rot, 1.15)


# The sword: one crude slab of iron, wider than it needs to be.
iron = kit.material("iron", (0.030, 0.034, 0.10), 0.36, 0.6, noise=0.75, scale=1.1, bump=0.30)
edge = kit.material("edge", (0.62, 0.66, 0.82), 0.25, 0.7, noise=0.5, scale=2.4, bump=0.3)
wrap = kit.material("wrap", (0.035, 0.03, 0.08), 0.8, noise=0.5, scale=9, bump=0.5)
cloth = kit.material("cloth", (0.95, 0.03, 0.03), 0.75, noise=0.35, scale=2, bump=0.2)
blade_len, half, thick = 10.4, 1.52, 0.24


def blade(bm):
    """Rows from tip to guard: bevelled edge, flat, flat, bevelled edge."""
    rows = 90
    rnd = random.Random(5)
    chips = [
        (rnd.uniform(0.12, 0.96), rnd.choice((-1, 1)), rnd.uniform(0.05, 0.17), rnd.uniform(0.008, 0.02))
        for _ in range(15)
    ]
    loops = []
    for i in range(rows + 1):
        t = i / rows
        z = t * blade_len
        w = {}
        for side in (-1, 1):
            reach = half * (0.96 + 0.04 * t)
            # A slanted chisel tip that leaves one shoulder higher.
            point = 1.35 if side < 0 else 2.1
            if z < point:
                reach = side * (-0.35 + (side * reach + 0.35) * (z / point)) if z else -0.35 * side
            bite = 0.018 * noise.noise((z * 3, side * 9, 1))
            for at, s, depth, span in chips:
                if s == side:
                    bite -= depth * max(0, 1 - abs(t - at) / span)
            w[side] = side * reach + side * bite if z >= point else side * reach
        inner = 0.30
        a, b = w[-1], w[1]
        gap = b - a
        ia, ib = a + min(inner, gap * 0.45), b - min(inner, gap * 0.45)
        profile = [(a, 0), (ia, -thick), (ib, -thick), (b, 0), (ib, thick), (ia, thick)]
        loops.append([bm.verts.new((px, py, z)) for px, py in profile])
    for lo, hi in pairwise(loops):
        for k in range(6):
            face = bm.faces.new([lo[k], lo[(k + 1) % 6], hi[(k + 1) % 6], hi[k]])
            face.material_index = 0 if k in (1, 4) else 1
    bm.faces.new(loops[0][::-1])
    bm.faces.new(loops[-1])


def hilt(bm):
    top = blade_len
    kit.block(bm, (0, 0, top + 0.14), (4.1, 0.72, 0.44), 0)
    for side in (-1, 1):
        kit.block(bm, (side * 1.98, 0, top + 0.02), (0.40, 0.80, 0.78), 0)
        for z in (0.45, 1.0):
            kit.block(bm, (side * 0.95, -thick - 0.03, top - z), (0.17, 0.10, 0.17), 1)
    kit.block(bm, (0, -thick - 0.02, top - 0.72), (2.4, 0.05, 1.12), 0)
    kit.block(bm, (0, -0.34, top + 0.33), (4.1, 0.06, 0.07), 1)
    for i in range(12):
        z = top + 0.42 + i * 0.225
        kit.block(bm, (0, 0, z), (0.40 - 0.03 * (i % 2), 0.40, 0.20), 2)
    kit.block(bm, (0, 0, top + 3.18), (0.62, 0.62, 0.36), 0)
    kit.block(bm, (0, 0, top + 3.42), (0.40, 0.40, 0.22), 1)


pose = (
    Matrix.Translation(SWORD + Vector((-0.75, 0, 0.0)))
    @ Matrix.Rotation(math.radians(7), 4, "Y")
    @ Matrix.Rotation(math.radians(-16), 4, "Z")
    @ Matrix.Scale(1.0, 4)
)
for obj in (
    kit.mesh("blade", blade, [iron, edge]),
    kit.mesh("hilt", hilt, [iron, edge, wrap], 0.035),
):
    obj.matrix_world = pose

# A torn cloth tied under the pommel, moving on a seamless loop.
nx, ny = 30, 6


def ribbon(phase, length, seed):
    points = []
    for i in range(nx + 1):
        t = i / nx
        for j in range(ny + 1):
            v = j / ny - 0.5
            sway = math.sin(5.2 * t - phase + seed) * 0.34 * t + math.sin(9.5 * t - 2 * phase + seed) * 0.09 * t
            width = 0.52 * (1 - 0.5 * t) * (1 + 0.25 * math.sin(3 * t + seed))
            points.append(
                Vector(
                    (
                        length * t,
                        -0.25 + 0.5 * math.sin(4.1 * t - phase + v + seed) * t,
                        -0.30 * length * t**1.4 + sway + v * width,
                    )
                )
            )
    return points


for length, seed in ((3.7, 0.0), (2.7, 1.9)):

    def flat(bm, length=length, seed=seed):
        verts = [bm.verts.new(p) for p in ribbon(0, length, seed)]
        rnd = random.Random(int(seed * 10))
        torn = [rnd.randint(0, 6) for _ in range(ny)]
        for i in range(nx):
            for j in range(ny):
                if i < nx - torn[j]:
                    a = i * (ny + 1) + j
                    bm.faces.new([verts[a], verts[a + ny + 1], verts[a + ny + 2], verts[a + 1]])

    obj = kit.mesh("ribbon", flat, [cloth], smooth=True)
    obj.location = pose @ Vector((0.1, 0, blade_len + 2.95))
    obj.shape_key_add(name="Basis")
    steps = 20
    for k in range(steps):
        key = obj.shape_key_add(name=f"p{k}")
        for point, co in zip(key.data, ribbon(2 * math.pi * k / steps, length, seed)):
            point.co = co
        for f in range(FRAMES):
            d = abs(((f / FRAMES * 2 * steps) - k + steps / 2) % steps - steps / 2)
            key.value = max(0.0, 1 - d)
            key.keyframe_insert("value", frame=f)

# Cat on the last monitor.
kit.place(kit.cat(FRAMES), (4.95, -3.65, 1.60), (0, 0, 14), 1.7)

# Power lines run off into the haze and down to the sword.
steel_far = kit.material("steel_far", (0.012, 0.014, 0.07), 0.7, fog=(18, 80, 0.9))
towers = []
beacon = kit.material("beacon", (1.0, 0.03, 0.02), emit=9)
glow = beacon.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
for f, power in ((0, 9), (FRAMES // 2, 0.4)):
    glow.default_value = power
    glow.keyframe_insert("default_value", frame=f)
kit.step(beacon.node_tree)
for x, y, z, height, yaw in (
    (-13.0, 17, -2.5, 17.5, 24),
    (13.4, 21, -2.5, 18.5, -20),
    (-24, 44, -2.5, 19, 20),
    (25, 48, -2.5, 19, -20),
):
    obj, tips = kit.pylon(steel_far, height, 3.0, 0.10)
    kit.place(obj, (x, y, z), (0, 0, yaw))
    bpy.context.view_layer.update()
    towers.append([obj.matrix_world @ t for t in tips])
    kit.mesh("beacon", lambda bm, pos=(x, y, z + height + 0.2): kit.block(bm, pos, (0.34, 0.34, 0.34)), [beacon])
for a, b in ((0, 2), (1, 3)):
    for p, q in zip(towers[a], towers[b]):
        kit.cable(kit.sag(p, q, 2.4), 0.045, steel_far)
for a, off in ((0, Vector((-34, -26, 3))), (1, Vector((34, -26, 3)))):
    for p in towers[a]:
        kit.cable(kit.sag(p, p + off, 3.0), 0.05, steel_far)
grip = pose @ Vector((0, 0, blade_len + 0.2))
spark = kit.material("spark", (0.35, 1.0, 0.18), emit=14)
for tower, side, tips in ((0, -1, slice(1, 6, 2)), (1, 1, slice(0, 5, 2))):
    for k, p in enumerate(towers[tower][tips]):
        path = kit.sag(p, grip + Vector((side * 1.95, 0.1, 0.1 * k)), 1.6 + 0.8 * k, 60)
        kit.cable(path[::6] + path[-1:], 0.040, steel_far)
        # Current runs down each line once per loop.
        for trail in range(3):
            dot = kit.blob((0, 0, 0), (0.13 - 0.03 * trail,) * 3, spark)
            begin = (k * 17 + (9 if side > 0 else 0)) % FRAMES
            for f in range(FRAMES):
                t = ((f - begin) % FRAMES) / 26 - 0.035 * trail
                on = 0 <= t < 1
                dot.location = path[int((t if on else 0) ** 1.4 * 59)]
                dot.hide_render = not on
                dot.keyframe_insert("location", frame=f)
                dot.keyframe_insert("hide_render", frame=f)
            kit.step(dot)

# Loose cabling across the hill.
for i in range(26):
    x, y = rand.uniform(-7, 7), rand.uniform(-2.8, 3)
    pts = []
    for k in range(7):
        pts.append((x, y, hill(x, y) + rand.uniform(0.35, 1.0)))
        x += rand.uniform(-0.9, 0.9)
        y += rand.uniform(-0.8, 0.3)
        y = max(y, -3.0)
    kit.cable(pts, rand.choice([0.03, 0.045, 0.06]), rubber)

# City on the horizon.
city = kit.material("city", (0.008, 0.009, 0.06), 0.8, fog=(30, 130, 0.93))


def skyline(bm):
    rnd = random.Random(8)
    for layer, (y, top) in enumerate(((74, 11), (62, 7))):
        x = -80
        while x < 80:
            w = rnd.uniform(2.2, 5)
            h = top * rnd.uniform(0.5, 1.25) + 6 * math.exp(-(((abs(x) - 28) / 12) ** 2))
            kit.block(bm, (x, y, h / 2 - 3), (w, 3, h))
            if rnd.random() < 0.3:
                kit.block(bm, (x, y, h - 1.5), (0.18, 0.18, 4))
            for zi in range(int(h / 0.9)):
                for xi in range(int(w / 0.8)):
                    if rnd.random() < 0.13:
                        kit.block(bm, (x - w / 2 + 0.5 + xi * 0.8, y - 1.55, zi * 0.9 - 2), (0.26, 0.05, 0.30), 1)
            x += w + rnd.uniform(-0.4, 0.9)


kit.mesh("skyline", skyline, [city, kit.material("window", (0.30, 0.38, 1.0), emit=0.55)])

# Moonlight from behind, a cold key from the front left, tube spill from below.
kit.lamp("SUN", (6, 30, 22), (0, 0, 2), (0.50, 0.58, 1.0), 4.2, 0.03)
kit.lamp("AREA", (-11, -9, 11), (0, 0, 3), (0.42, 0.50, 1.0), 1500, 5)
kit.lamp("AREA", (9, -10, 2), (1, 0, 4), (0.12, 0.16, 1.0), 520, 4)
kit.lamp("AREA", (-3.2, -1.6, 1.6), (0.5, 1.6, 6.5), (0.18, 1.0, 0.10), 150, 1.4)
kit.lamp("AREA", (3.6, 4.0, 6.0), (0.6, 1.6, 7.0), (0.85, 0.90, 1.0), 260, 1.6)

kit.camera((0, -19.5, 2.4), 36.5, (0, 0.118))

if args.look != "final":
    # Working views for the making-of picture.
    override = bpy.data.materials.new("override")
    override.use_nodes = True
    tree = override.node_tree
    bsdf = tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.42, 0.43, 0.50, 1)
    bsdf.inputs["Roughness"].default_value = 0.8
    if args.look == "wire":
        line = tree.nodes.new("ShaderNodeWireframe")
        line.use_pixel_size = True
        line.inputs[0].default_value = 0.7
        ink = tree.nodes.new("ShaderNodeEmission")
        paint = tree.nodes.new("ShaderNodeMix")
        paint.data_type = "RGBA"
        paint.inputs[6].default_value = (0.004, 0.005, 0.07, 1)
        paint.inputs[7].default_value = (0.09, 0.54, 0.024, 1)
        tree.links.new(line.outputs[0], paint.inputs[0])
        tree.links.new(paint.outputs[2], ink.inputs[0])
        tree.links.new(ink.outputs[0], tree.nodes["Material Output"].inputs[0])
        scene.cycles.use_denoising = False
    else:
        kit.lamp("AREA", (-9, -16, 14), (0, 0, 3), (1, 1, 1), 3200, 7)
        kit.ambient((0.5, 0.52, 0.62), 0.5)
    scene.view_layers[0].material_override = override

out = Path(args.out)
out.mkdir(parents=True, exist_ok=True)
frames = (
    [args.only] if args.only is not None else range(int(args.part.split("/")[0]), FRAMES, int(args.part.split("/")[1]))
)
for f in frames:
    scene.frame_set(f)
    scene.render.filepath = str(out / f"{f:03d}.png")
    bpy.ops.render.render(write_still=True)
