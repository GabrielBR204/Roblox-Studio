"""Pre-export validator for Roblox Studio. Run inside Blender (via MCP execute code or the Text Editor).

Checks selected mesh objects (or every mesh if nothing is selected) against Roblox
MeshPart rules and prints FAIL / WARN / INFO lines. Fix every FAIL before exporting.
"""
import re

import bpy

MAX_TRIS = 20_000
MAX_INFLUENCES = 4
MAX_PBR_MAP = 1024
STUDS_PER_METER = 25 / 7  # importer ratio since June 2026


def _tri_count(obj, depsgraph):
    mesh = obj.evaluated_get(depsgraph).to_mesh()  # count after modifiers, as exported
    try:
        return sum(len(p.vertices) - 2 for p in mesh.polygons)
    finally:
        obj.evaluated_get(depsgraph).to_mesh_clear()


def _images(obj):
    for slot in obj.material_slots:
        mat = slot.material
        if mat and mat.use_nodes:
            for node in mat.node_tree.nodes:
                if node.type == "TEX_IMAGE" and node.image:
                    yield node.image


def _deform_bones(obj):
    for mod in obj.modifiers:
        if mod.type == "ARMATURE" and mod.object:
            return mod.object, {b.name for b in mod.object.data.bones if b.use_deform}
    return None, set()


def validate(objects=None):
    """Return a list of (level, object_name, message)."""
    if objects is None:
        objects = bpy.context.selected_objects or bpy.context.scene.objects
    meshes = [o for o in objects if o.type == "MESH"]
    depsgraph = bpy.context.evaluated_depsgraph_get()
    units = bpy.context.scene.unit_settings
    to_studs = 1.0 if units.system == "NONE" else units.scale_length * STUDS_PER_METER
    out = [("INFO", "-", f"unit system {units.system}: import with Scale Unit "
                         f"{'Stud' if units.system == 'NONE' else 'Meter'}")]
    if not meshes:
        out.append(("FAIL", "-", "no mesh objects to validate"))
    checked_rigs = set()

    for obj in meshes:
        n = obj.name
        tris = _tri_count(obj, depsgraph)
        if tris > MAX_TRIS:
            out.append(("FAIL", n, f"{tris} triangles > {MAX_TRIS}: split the mesh"))

        ngons = sum(1 for p in obj.data.polygons if len(p.vertices) > 4)
        if ngons:
            out.append(("FAIL", n, f"{ngons} N-gons: triangulate or re-topo them"))

        if any(abs(s - 1.0) > 1e-4 for s in obj.scale):
            out.append(("FAIL", n, f"scale {tuple(round(s, 4) for s in obj.scale)} not applied"))
        if any(abs(r) > 1e-4 for r in obj.rotation_euler):
            out.append(("WARN", n, "rotation not applied"))

        used = {p.material_index for p in obj.data.polygons}
        if len(used) > 1:
            out.append(("FAIL", n, f"{len(used)} materials: Roblox allows one per MeshPart, separate by material"))

        if n.upper().startswith("UCX_") or re.search(r"_LOD[1-9]\d*$", n, re.I):
            out.append(("WARN", n, "UCX_/LOD1+ object: Roblox ignores these conventions, do not export it"))

        if min(obj.dimensions) < 1e-6:
            out.append(("WARN", n, "zero thickness on an axis: Roblox meshes need volume"))

        for img in set(_images(obj)):
            w, h = img.size
            if max(w, h) > MAX_PBR_MAP:
                out.append(("WARN", n, f"image '{img.name}' is {w}x{h}: use <= {MAX_PBR_MAP} for SurfaceAppearance maps"))

        rig, bones = _deform_bones(obj)
        if rig:
            names = {g.index: g.name for g in obj.vertex_groups if g.name in bones}
            over = sum(1 for v in obj.data.vertices
                       if sum(1 for g in v.groups if g.group in names and g.weight > 0) > MAX_INFLUENCES)
            if over:
                out.append(("FAIL", n, f"{over} vertices with > {MAX_INFLUENCES} bone influences: Limit Total"))
            if rig.name not in checked_rigs:
                checked_rigs.add(rig.name)
                if any(abs(s - 1.0) > 1e-4 for s in rig.scale) or any(abs(r) > 1e-4 for r in rig.rotation_euler):
                    out.append(("FAIL", rig.name, "armature transforms not applied (scale 1, rotation 0)"))

        d = [round(x * to_studs, 2) for x in obj.dimensions]
        out.append(("INFO", n, f"{tris} tris, size ~{d[0]} x {d[2]} x {d[1]} studs (X x Y x Z in Roblox)"))
    return out


def report(results):
    for level, name, msg in results:
        print(f"{level:4} {name}: {msg}")
    fails = sum(1 for r in results if r[0] == "FAIL")
    print("RESULT:", "PASS" if not fails else f"{fails} FAIL")
    return not fails


report(validate())
