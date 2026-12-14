"""Self-check for roblox_validate.py. Needs Blender's Python: `python -m pip install bpy` (Python 3.11), then
python tests/test_roblox_validate.py"""
import pathlib

import bpy

SCRIPT = pathlib.Path(__file__).resolve().parent.parent / "references" / "roblox_validate.py"


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def run(objs):
    ns = {}
    exec(SCRIPT.read_text(), ns)  # runs the module-level report() too, which is fine
    return ns["validate"](objs)


def fails(results, name):
    return [m for lvl, n, m in results if lvl == "FAIL" and n == name]


def obj_from(name, verts, faces):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


fresh()
bpy.ops.mesh.primitive_cube_add()
good = bpy.context.object
good.name = "SM_Crate"
assert not fails(run([good]), "SM_Crate"), run([good])

bpy.ops.mesh.primitive_uv_sphere_add(segments=200, ring_count=100)
big = bpy.context.object
big.name = "SM_Big"
assert any("triangles" in m for m in fails(run([big]), "SM_Big"))

ngon = obj_from("SM_Ngon", [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0.5, 1.5, 0), (0, 1, 0)], [(0, 1, 2, 3, 4)])
assert any("N-gons" in m for m in fails(run([ngon]), "SM_Ngon"))

good.scale = (2, 2, 2)
assert any("scale" in m for m in fails(run([good]), "SM_Crate"))
good.scale = (1, 1, 1)

for i in range(2):
    good.data.materials.append(bpy.data.materials.new(f"MAT_{i}"))
good.data.polygons[0].material_index = 1
assert any("materials" in m for m in fails(run([good]), "SM_Crate"))
good.data.polygons[0].material_index = 0

bpy.ops.object.armature_add()
rig = bpy.context.object
bpy.ops.object.mode_set(mode="EDIT")
for i in range(4):
    rig.data.edit_bones.new(f"B{i}").tail = (0, 0, 1)
bpy.ops.object.mode_set(mode="OBJECT")
mod = good.modifiers.new("Armature", "ARMATURE")
mod.object = rig
for b in rig.data.bones:
    good.vertex_groups.new(name=b.name).add([0], 0.2, "REPLACE")
assert any("bone influences" in m for m in fails(run([good]), "SM_Crate"))
rig.scale = (0.5, 0.5, 0.5)
assert fails(run([good]), rig.name)

print("ALL OK")
