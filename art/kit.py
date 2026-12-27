"""Shared Blender parts: materials, screens and period hardware."""

import json
import math
import random
from itertools import pairwise
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

FOG = (0.022, 0.026, 0.42)


def reset(width, height, samples, seed=7):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    random.seed(seed)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for device in prefs.devices:
        device.use = device.type == "OPTIX"
    scene.cycles.device = "GPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.seed = 3
    scene.cycles.max_bounces = 5
    scene.cycles.filter_width = 0.9
    scene.cycles.sample_clamp_indirect = 4
    scene.render.use_persistent_data = True
    scene.render.resolution_x, scene.render.resolution_y = width, height
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Standard"
    scene.world = bpy.data.worlds.new("World")
    scene.world.use_nodes = True
    return scene


def ambient(color, strength):
    node = bpy.context.scene.world.node_tree.nodes["Background"]
    node.inputs[0].default_value = (*color, 1)
    node.inputs[1].default_value = strength


def material(name, color, rough=0.55, metal=0.0, noise=0.0, scale=6.0, bump=0.0, fog=None, emit=0.0):
    """Principled surface with optional grime, bump and distance fog (near, far, amount)."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    new, link = tree.nodes.new, tree.links.new
    bsdf = tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit:
        bsdf.inputs["Emission Color"].default_value = (*color, 1)
        bsdf.inputs["Emission Strength"].default_value = emit
    if noise or bump:
        coord = new("ShaderNodeTexCoord")
        tex = new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = scale
        tex.inputs["Detail"].default_value = 8
        tex.inputs["Roughness"].default_value = 0.65
        link(coord.outputs["Object"], tex.inputs["Vector"])
        if noise:
            ramp = new("ShaderNodeValToRGB")
            ramp.color_ramp.elements[0].position = 0.36
            ramp.color_ramp.elements[1].position = 0.62
            ramp.color_ramp.elements[0].color = (*[c * (1 - noise) for c in color], 1)
            ramp.color_ramp.elements[1].color = (*color, 1)
            link(tex.outputs[0], ramp.inputs[0])
            link(ramp.outputs[0], bsdf.inputs["Base Color"])
        if bump:
            node = new("ShaderNodeBump")
            node.inputs["Strength"].default_value = bump
            node.inputs["Distance"].default_value = 0.08
            link(tex.outputs[0], node.inputs["Height"])
            link(node.outputs[0], bsdf.inputs["Normal"])
    if fog:
        add_fog(mat, *fog)
    return mat


def add_fog(mat, near, far, amount):
    tree = mat.node_tree
    new, link = tree.nodes.new, tree.links.new
    out = tree.nodes["Material Output"]
    source = out.inputs[0].links[0].from_socket
    camera = new("ShaderNodeCameraData")
    ramp = new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value = near
    ramp.inputs["From Max"].default_value = far
    ramp.inputs["To Max"].default_value = amount
    haze = new("ShaderNodeEmission")
    haze.inputs[0].default_value = (*FOG, 1)
    mix = new("ShaderNodeMixShader")
    link(camera.outputs["View Distance"], ramp.inputs["Value"])
    link(ramp.outputs[0], mix.inputs[0])
    link(source, mix.inputs[1])
    link(haze.outputs[0], mix.inputs[2])
    link(mix.outputs[0], out.inputs[0])


def screen_material(name, image, strength, cells=1):
    """Emissive tube. A film strip image advances one cell at a time."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    new, link = tree.nodes.new, tree.links.new
    uv = new("ShaderNodeTexCoord")
    mapping = new("ShaderNodeMapping")
    mapping.name = "strip"
    mapping.inputs["Scale"].default_value = (1 / cells, 1, 1)
    tex = new("ShaderNodeTexImage")
    tex.image = image
    tex.interpolation = "Closest"
    link(uv.outputs["UV"], mapping.inputs[0])
    link(mapping.outputs[0], tex.inputs[0])
    bsdf = tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.004, 0.004, 0.012, 1)
    bsdf.inputs["Roughness"].default_value = 0.12
    link(tex.outputs[0], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = strength
    return mat


def show(mat, sequence, cells):
    """Key a strip cell for every frame, without interpolation."""
    socket = mat.node_tree.nodes["strip"].inputs["Location"]
    last = None
    for frame, cell in enumerate(sequence):
        if cell != last:
            socket.default_value[0] = cell / cells
            socket.keyframe_insert("default_value", index=0, frame=frame)
            last = cell
    step(mat.node_tree)


def step(block):
    for layer in block.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for key in curve.keyframe_points:
                        key.interpolation = "CONSTANT"


def mesh(name, build, mats, bevel=0.0, smooth=False):
    data = bpy.data.meshes.new(name)
    bm = bmesh.new()
    build(bm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(data)
    bm.free()
    for mat in mats:
        data.materials.append(mat)
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    if smooth:
        data.polygons.foreach_set("use_smooth", [True] * len(data.polygons))
    if bevel:
        mod = obj.modifiers.new("bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        mod.limit_method = "ANGLE"
    return obj


def block(bm, center, size, mat=0, taper=(1, 1)):
    """Box. `taper` shrinks the +Y face in X and Z."""
    x, y, z = center
    w, d, h = (s / 2 for s in size)
    verts = []
    for sy, tx, tz in ((-1, 1, 1), (1, *taper)):
        for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            verts.append(bm.verts.new((x + sx * w * tx, y + sy * d, z + sz * h * tz)))
    a, b = verts[:4], verts[4:]
    faces = [a, b[::-1]] + [[a[i], b[i], b[(i + 1) % 4], a[(i + 1) % 4]] for i in range(4)]
    for face in faces:
        bm.faces.new(face).material_index = mat


def crt(shell, dark, tube, led, foot=True):
    """A 1.3 wide tube monitor facing -Y, resting on z=0."""
    lift = 0.12 if foot else 0

    def body(bm):
        z = lift + 0.55
        block(bm, (0, -0.40, z + 0.46), (1.30, 0.22, 0.12))
        block(bm, (0, -0.40, z - 0.43), (1.30, 0.22, 0.20))
        for side in (-1, 1):
            block(bm, (side * 0.585, -0.40, z + 0.035), (0.13, 0.22, 0.75))
        block(bm, (0, -0.16, z), (1.30, 0.34, 1.06))
        block(bm, (0, 0.30, z + 0.02), (1.20, 0.62, 0.96), 0, (0.72, 0.68))
        block(bm, (0, -0.335, z + 0.035), (1.06, 0.03, 0.80), 1)
        for i in range(5):
            block(bm, (0, 0.05 + i * 0.1, z + 0.49 - i * 0.022), (0.7, 0.035, 0.02), 1)
        for i in range(3):
            block(bm, (0.30 + i * 0.09, -0.515, z - 0.43), (0.05, 0.03, 0.05), 1)
        block(bm, (0.565, -0.515, z - 0.43), (0.045, 0.03, 0.04), 2)
        if foot:
            block(bm, (0, 0, 0.06), (0.8, 0.7, 0.12), 1)

    obj = mesh("crt", body, [shell, dark, led], 0.022)

    def glass(bm):
        n = 8
        uv = bm.loops.layers.uv.new("UV")
        grid = {}
        for i in range(n + 1):
            for j in range(n + 1):
                u, v = i / n, j / n
                a, b = 2 * u - 1, 2 * v - 1
                # Rounded tube corners and a gentle forward bulge.
                pinch = 1 - 0.045 * (a * a * b * b) - 0.02 * (b * b if abs(a) == 1 else 0)
                grid[i, j] = bm.verts.new(
                    (
                        0.52 * a * pinch,
                        -0.36 - 0.075 * (1 - a * a) * (1 - b * b),
                        lift + 0.585 + 0.375 * b * pinch,
                    )
                )
        for i in range(n):
            for j in range(n):
                face = bm.faces.new([grid[i, j], grid[i + 1, j], grid[i + 1, j + 1], grid[i, j + 1]])
                for loop, (p, q) in zip(face.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                    loop[uv].uv = (p / n, q / n)

    face = mesh("tube", glass, [tube], smooth=True)
    face.parent = obj
    return obj


def desktop(shell, dark, led):
    """A desktop case, 1.4 wide and lying flat."""

    def body(bm):
        block(bm, (0, 0, 0.21), (1.40, 1.2, 0.42))
        block(bm, (0.34, -0.61, 0.28), (0.56, 0.03, 0.15), 1)
        block(bm, (0.34, -0.63, 0.28), (0.40, 0.03, 0.03), 0)
        block(bm, (0.34, -0.61, 0.11), (0.56, 0.03, 0.10), 1)
        for i in range(7):
            block(bm, (-0.58 + i * 0.06, -0.61, 0.13), (0.028, 0.03, 0.14), 1)
        block(bm, (-0.55, -0.61, 0.30), (0.07, 0.03, 0.05), 2)

    return mesh("desktop", body, [shell, dark, led], 0.018)


def keyboard(shell, key):
    def body(bm):
        block(bm, (0, 0, 0.05), (1.5, 0.55, 0.10))
        for row in range(5):
            for col in range(15):
                if row == 0 and 3 < col < 10:
                    continue
                block(bm, (-0.66 + col * 0.094, -0.20 + row * 0.095, 0.115), (0.075, 0.075, 0.06), 1)
        block(bm, (-0.05, -0.20, 0.115), (0.56, 0.075, 0.06), 1)

    return mesh("keyboard", body, [shell, key], 0.008)


def cable(points, radius, mat, name="cable"):
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = "3D"
    data.bevel_depth = radius
    data.bevel_resolution = 1
    data.resolution_u = 6
    spline = data.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for point, co in zip(spline.bezier_points, points):
        point.co = co
        point.handle_left_type = point.handle_right_type = "AUTO"
    data.materials.append(mat)
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    return obj


def sag(a, b, drop, n=9):
    a, b = Vector(a), Vector(b)
    return [a.lerp(b, i / (n - 1)) - Vector((0, 0, drop * (1 - (2 * i / (n - 1) - 1) ** 2))) for i in range(n)]


def beam(bm, a, b, size, mat=0):
    """Square bar between two points."""
    a, b = Vector(a), Vector(b)
    axis = b - a
    turn = axis.to_track_quat("Y", "Z").to_matrix().to_4x4()
    before = set(bm.verts)
    block(bm, (0, 0, 0), (size, axis.length, size), mat)
    fresh = [v for v in bm.verts if v not in before]
    bmesh.ops.transform(bm, matrix=Matrix.Translation((a + b) / 2) @ turn, verts=fresh)


def pylon(steel, height=12.0, width=2.4, size=0.09):
    """Lattice power pylon. Returns the object and its insulator tips."""
    tips = []

    def body(bm):
        def corner(t, sx, sy):
            half = width / 2 * (1 - t) ** 1.5 + 0.16
            return Vector((sx * half, sy * half, t * height))

        rings = 11
        stops = [1 - (1 - i / rings) ** 1.25 for i in range(rings + 1)]
        for lo, hi in pairwise(stops):
            for sx, sy, ex, ey in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
                beam(bm, corner(lo, sx, sy), corner(hi, sx, sy), size * 1.3)
                beam(bm, corner(lo, sx, sy), corner(hi, ex, ey), size * 0.7)
                beam(bm, corner(lo, ex, ey), corner(hi, sx, sy), size * 0.7)
                beam(bm, corner(hi, sx, sy), corner(hi, ex, ey), size * 0.7)
        for t, reach in ((0.62, 2.7), (0.77, 2.2), (0.92, 1.6)):
            z = t * height
            for side in (-1, 1):
                end = Vector((side * reach, 0, z))
                root = width / 2 * (1 - t) ** 1.5 + 0.16
                for sy in (-1, 1):
                    beam(bm, (side * root, sy * root, z - 0.12), end, size)
                    beam(bm, (side * root, sy * root, z + 0.62), end, size * 0.8)
                    beam(bm, (side * reach * 0.55, 0, z - 0.05), (side * root, sy * root, z + 0.55), size * 0.6)
                beam(bm, end, end - Vector((0, 0, 0.6)), size * 1.6)
                tips.append(end - Vector((0, 0, 0.62)))

    return mesh("pylon", body, [steel]), tips


def place(obj, loc, rot=(0, 0, 0), scale=1.0):
    obj.location = loc
    obj.rotation_euler = [math.radians(r) for r in rot]
    obj.scale = (scale,) * 3
    return obj


def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def lamp(kind, loc, target, color, energy, size=1.0):
    data = bpy.data.lights.new(kind, kind)
    data.color, data.energy = color, energy
    if kind == "SUN":
        data.angle = size
    elif kind == "AREA":
        data.size = size
    else:
        data.shadow_soft_size = size
    obj = bpy.data.objects.new(kind, data)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    aim(obj, target)
    return obj


def camera(loc, lens, shift=(0, 0), rot=(90, 0, 0)):
    data = bpy.data.cameras.new("camera")
    data.lens = lens
    data.shift_x, data.shift_y = shift
    data.clip_end = 400
    obj = bpy.data.objects.new("camera", data)
    bpy.context.collection.objects.link(obj)
    place(obj, loc, rot)
    bpy.context.scene.camera = obj
    return obj


class Tubes:
    """Screen materials cut from the film strips written by tubes.py."""

    def __init__(self, folder, frames):
        self.folder, self.frames, self.made = Path(folder), frames, {}
        self.cells = json.loads((self.folder / "cells.json").read_text())

    def tube(self, name, strength, sequence=None):
        if name not in self.made:
            image = bpy.data.images.load(str(self.folder / f"{name}.png"), check_existing=True)
            mat = screen_material(name, image, strength, self.cells[name])
            if sequence:
                show(mat, sequence, self.cells[name])
            self.made[name] = mat
        return self.made[name]

    def cycle(self, name, hold, start=0):
        return [((f // hold) + start) % self.cells[name] for f in range(self.frames)]


def blob(center, size, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, location=center)
    obj = bpy.context.object
    obj.scale = size
    obj.rotation_euler = [math.radians(r) for r in rot]
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return obj


def cat(frames, blink=52):
    """Black cat with a blink and a tail that swings once per loop."""
    fur = material("fur", (0.004, 0.004, 0.014), 0.7)
    eyes = material("eyes", (0.16, 1.0, 0.05), emit=5)
    root = bpy.data.objects.new("cat", None)
    bpy.context.collection.objects.link(root)
    parts = [
        blob((0, 0.05, 0.27), (0.23, 0.26, 0.30), fur),
        blob((0, -0.05, 0.50), (0.155, 0.17, 0.24), fur),
        blob((0, -0.12, 0.78), (0.19, 0.17, 0.165), fur),
        blob((-0.07, -0.20, 0.17), (0.05, 0.06, 0.19), fur),
        blob((0.07, -0.20, 0.17), (0.05, 0.06, 0.19), fur),
    ]
    for side in (-1, 1):
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.095, depth=0.21, location=(side * 0.11, -0.10, 0.96))
        ear = bpy.context.object
        ear.rotation_euler = (0, math.radians(side * 13), math.radians(45))
        ear.data.materials.append(fur)
        lid = blob((side * 0.075, -0.275, 0.80), (0.036, 0.02, 0.042), eyes)
        for f, z in ((0, 0.042), (blink - 1, 0.042), (blink, 0.004), (blink + 2, 0.004), (blink + 3, 0.042)):
            lid.scale.z = z
            lid.keyframe_insert("scale", index=2, frame=f)
        parts += [ear, lid]
    tail = cable([(0.16, 0.2, 0.08)] + [(0.3, 0.2, 0.1)] * 4, 0.045, fur, "tail")
    points = tail.data.splines[0].bezier_points
    for f in range(0, frames + 1, 3):
        a = 2 * math.pi * f / frames
        for k, point in enumerate(points):
            t = k / (len(points) - 1)
            swing = math.sin(a - 2.2 * t) * 0.22 * t
            point.co = (0.16 + 0.42 * t + swing, 0.2, 0.08 + 0.62 * t**1.6 + 0.05 * math.sin(2 * a) * t)
            for field in ("co", "handle_left", "handle_right"):
                point.keyframe_insert(field, frame=f)
    parts.append(tail)
    for part in parts:
        part.parent = root
    return root


def cartridge(shell, dark, label):
    """Game cartridge, 1.0 wide, standing on z=0 with its label facing -Y."""

    def body(bm):
        block(bm, (0, 0, 0.52), (1.0, 0.20, 0.96))
        block(bm, (0, 0, 1.06), (0.84, 0.20, 0.14))
        block(bm, (0, 0, 0.03), (0.74, 0.14, 0.06), 1)
        for side in (-1, 1):
            for i in range(3):
                block(bm, (side * 0.455, -0.105, 0.20 + i * 0.07), (0.055, 0.02, 0.03), 1)
        for i in range(5):
            block(bm, (0, -0.105, 0.965 + i * 0.032), (0.5, 0.02, 0.014), 1)

    obj = mesh("cartridge", body, [shell, dark], 0.022)

    def sticker(bm):
        uv = bm.loops.layers.uv.new("UV")
        corners = [(-0.40, 0.13), (0.40, 0.13), (0.40, 0.91), (-0.40, 0.91)]
        face = bm.faces.new([bm.verts.new((x, -0.108, z)) for x, z in corners])
        for loop, at in zip(face.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            loop[uv].uv = at

    mesh("sticker", sticker, [label]).parent = obj
    return obj
