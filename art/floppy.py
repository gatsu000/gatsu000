"""Blank project card: a floppy disk standing on the desk."""

import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit

kit.reset(600, 170, 128)
kit.ambient((0.05, 0.07, 0.5), 0.35)
wood = kit.material("wood", (0.10, 0.11, 0.34), 0.5, noise=0.5, scale=1.5)
wall = kit.material("wall", (0.03, 0.035, 0.20), 0.9, noise=0.25, scale=0.8)
shell = kit.material("shell", (0.025, 0.03, 0.62), 0.4, noise=0.15, scale=3)
metal = kit.material("metal", (0.75, 0.77, 0.85), 0.3, 0.6)
paper = kit.material("paper", (0.85, 0.86, 0.90), 0.8)
line = kit.material("line", (0.19, 0.24, 0.50), 0.8)
stripe = kit.material("stripe", (0.09, 0.54, 0.024), 0.8)


def disk(bm):
    kit.block(bm, (0, 0, 1.0), (2.0, 0.12, 2.0))
    kit.block(bm, (0.08, -0.07, 1.68), (1.10, 0.03, 0.62), 1)
    kit.block(bm, (0.32, -0.09, 1.70), (0.26, 0.02, 0.46), 0)
    kit.block(bm, (0, -0.065, 0.62), (1.56, 0.02, 1.10), 2)
    kit.block(bm, (0, -0.075, 1.08), (1.56, 0.02, 0.18), 4)
    for i in range(3):
        kit.block(bm, (0, -0.078, 0.78 - 0.24 * i), (1.24, 0.01, 0.045), 3)


kit.place(kit.mesh("disk", disk, [shell, metal, paper, line, stripe], 0.03), (-3.7, 0, 0.1), (-9, 0, 17))
kit.mesh("table", lambda bm: kit.block(bm, (0, 0, -0.1), (30, 5, 0.4)), [wood])
kit.mesh("wall", lambda bm: kit.block(bm, (0, 2.4, 4), (40, 0.2, 14)), [wall])
kit.lamp("AREA", (-7, -7, 6), (-3, 0, 1), (0.65, 0.72, 1.0), 700, 3)
kit.lamp("AREA", (6, -5, 5), (0, 0, 1), (0.2, 0.25, 1.0), 200, 3)
kit.camera((0, -16, 1.75), 48, (0, -0.02))
bpy.context.scene.render.filepath = sys.argv[-1]
bpy.ops.render.render(write_still=True)
