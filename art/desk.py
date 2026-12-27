"""The desk: the green cat on its tube beside a shelf of eight cartridges."""

import argparse
import random
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit

parser = argparse.ArgumentParser()
parser.add_argument("--tubes", required=True)
parser.add_argument("--out", required=True)
parser.add_argument("--narrow", action="store_true")
parser.add_argument("--frames", type=int, default=40)
parser.add_argument("--only", type=int)
parser.add_argument("--part", default="0/1")
parser.add_argument("--samples", type=int, default=64)
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
FRAMES = args.frames

scene = kit.reset(*((400, 520) if args.narrow else (600, 340)), args.samples)
kit.ambient((0.05, 0.07, 0.5), 0.30)
rand = random.Random(4)
rack = kit.Tubes(args.tubes, FRAMES)

pale = kit.material("pale", (0.72, 0.72, 0.80), 0.45, noise=0.2, scale=2.5)
grey = kit.material("grey", (0.36, 0.38, 0.50), 0.5, noise=0.3, scale=3)
navy = kit.material("navy", (0.05, 0.06, 0.24), 0.4, noise=0.3, scale=3)
black = kit.material("black", (0.018, 0.018, 0.045), 0.35, noise=0.3, scale=3)
dark = kit.material("dark", (0.012, 0.012, 0.035), 0.4)
wood = kit.material("wood", (0.10, 0.11, 0.34), 0.5, noise=0.5, scale=1.5)
wall = kit.material("wall", (0.045, 0.05, 0.26), 0.9, noise=0.25, scale=0.8)
led = kit.material("led", (0.10, 0.9, 0.05), emit=9)

names = ["linux", "git", "bash", "python", "source", "kde", "cs", "terry"]
cases = [grey, black, black, navy, grey, pale, pale, navy]

if args.narrow:
    shelf_x, shelf_z, tube_x, tube_z = 0.0, (-0.1, -2.55), 0.0, 2.92
    size, pitch, wide = 1.66, 1.86, 8.2
else:
    shelf_x, shelf_z, tube_x, tube_z = 2.1, (2.72, 0.12), -4.15, 0.12
    size, pitch, wide = 1.72, 1.94, 8.3

kit.mesh("wall", lambda bm: kit.block(bm, (0, 2.2, 2), (40, 0.2, 30)), [wall])
if not args.narrow:
    kit.mesh("table", lambda bm: kit.block(bm, (0, 0, -0.1), (30, 4.4, 0.42)), [wood], 0.03)
    planks = shelf_z[:1]
else:
    planks = (tube_z, *shelf_z)
for z in planks:
    kit.mesh("plank", lambda bm, z=z: kit.block(bm, (shelf_x, 0.75, z - 0.11), (wide, 2.7, 0.22)), [wood], 0.03)
if not args.narrow:
    for side in (-1, 1):
        kit.mesh(
            "upright",
            lambda bm, side=side: kit.block(bm, (shelf_x + side * wide / 2, 0.75, 2.6), (0.2, 2.7, 5.4)),
            [wood],
            0.03,
        )

for i, name in enumerate(names):
    image = bpy.data.images.load(str(Path(args.tubes) / f"label-{name}.png"))
    sticker = kit.screen_material(f"label-{name}", image, 0.55)
    tex = next(n for n in sticker.node_tree.nodes if n.type == "TEX_IMAGE")
    bsdf = sticker.node_tree.nodes["Principled BSDF"]
    sticker.node_tree.links.new(tex.outputs[0], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.45
    obj = kit.cartridge(cases[i], dark, sticker)
    x = shelf_x + (i % 4 - 1.5) * pitch
    kit.place(obj, (x, 0.0, shelf_z[i // 4] + 0.01), (-4, 0, rand.uniform(-5, 5)), size)

# The computer. The screen cat blinks once, then looks up for a moment.
face = [0] * FRAMES
for f in (12, 13, 30, 31, 32):
    face[f % FRAMES] = 1
grow = 2.12 if args.narrow else 2.25
base = kit.desktop(pale, dark, led)
kit.place(base, (tube_x, 0.55, tube_z), (0, 0, 7), grow * 0.98)
tube = kit.crt(pale, dark, rack.tube("cat", 1.7, face), led)
kit.place(tube, (tube_x, 0.55, tube_z + 0.42 * grow * 0.98), (0, 0, 7), grow)
if not args.narrow:
    keys = kit.keyboard(pale, grey)
    kit.place(keys, (tube_x + 0.05, -1.45, tube_z), (0, 0, 4), 1.75)
    kit.cable(
        [(tube_x + 1.2, -1.1, 0.2), (tube_x + 1.75, -0.6, 0.2), (tube_x + 1.6, 0.4, 0.2), (tube_x + 1.2, 1.2, 0.3)],
        0.05,
        dark,
    )
    pet = kit.cat(FRAMES, blink=22)
    kit.place(pet, (tube_x + 0.35, 0.35, tube_z + 0.42 * grow * 0.98 + 1.2 * grow), (0, 0, 14), 1.45)
else:
    kit.place(kit.cat(FRAMES, blink=22), (2.75, 0.1, tube_z), (0, 0, 14), 1.75)
    stack = kit.desktop(grey, dark, led)
    kit.place(stack, (-3.0, 0.9, tube_z + 0.945), (0, 90, 8), 1.35)

kit.lamp("AREA", (-7, -8, 9), (0, 0, 2), (0.62, 0.68, 1.0), 900, 4)
kit.lamp("AREA", (8, -6, 6), (2, 0, 2), (0.20, 0.25, 1.0), 420, 3)
kit.lamp("AREA", (tube_x, -1.2, tube_z + 2.2), (tube_x + 1, -4, tube_z - 1), (0.2, 1.0, 0.1), 45, 1.5)


# Moonlight through a window behind the viewer lands on the wall and shelf.
def window(bm):
    y = -16
    kit.block(bm, (-60 - 2.6, y, 0), (120, 0.1, 160))
    kit.block(bm, (60 + 2.6, y, 0), (120, 0.1, 160))
    kit.block(bm, (0, y, 60 + 3.4), (120, 0.1, 120))
    kit.block(bm, (0, y, -60 - 3.4), (120, 0.1, 120))
    for x in (-0.9, 0.9):
        kit.block(bm, (x, y, 0), (0.22, 0.1, 8))
    kit.block(bm, (0, y, 0.6), (8, 0.1, 0.22))


blind = kit.mesh("blind", window, [dark])
blind.visible_camera = False
target = (0.4, 2.0, 5.2) if args.narrow else (-0.9, 2.0, 4.4)
blind.location = (target[0] - 8.0, 0, target[2] + 9.0)
kit.lamp("SUN", (target[0] - 8.0, -16, target[2] + 9.0), target, (0.60, 0.70, 1.0), 2.1, 0.012)
kit.lamp("AREA", (0, 1.6, 9), (0, 1.9, 0), (0.25, 0.32, 1.0), 260, 5)

if args.narrow:
    kit.camera((0, -21, 1.6), 74, (0, 0.022))
else:
    kit.camera((0.12, -21, 3.0), 56.5, (0, -0.004))

out = Path(args.out)
out.mkdir(parents=True, exist_ok=True)
start, jump = map(int, args.part.split("/"))
for f in [args.only] if args.only is not None else range(start, FRAMES, jump):
    scene.frame_set(f)
    scene.render.filepath = str(out / f"{f:03d}.png")
    bpy.ops.render.render(write_still=True)
