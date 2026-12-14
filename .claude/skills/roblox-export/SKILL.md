---
name: roblox-export
description: Roblox Studio-specific Blender export for stud scale, FBX/glTF settings, 20k-triangle MeshParts, SurfaceAppearance PBR maps, CollisionFidelity, and R15/custom rigs via MCP.
license: MIT
metadata:
  version: "1.0.0"
  domain: blender
  role: specialist
  triggers: Roblox, Roblox Studio, Roblox export, MeshPart, SurfaceAppearance, stud, studs, R15, UGC, Roblox FBX, Roblox import, 3D Importer, CollisionFidelity
  related-skills: export-pipeline, asset-optimization, collision-proxy, materials, texture-workflow, rigging, lowpoly-style
---

# Roblox Export

Blender → Roblox Studio 3D Importer. Model in studs, export FBX (or glTF), import as MeshParts with SurfaceAppearance.

Facts below follow the Roblox Creator Docs as of Dec 2026 (Importer, Blender, Specifications, Texture Specifications, SurfaceAppearance, Collisions). Re-check them if an import behaves differently.

## When to Use

- Props, buildings, vehicles or environment kits going into a Roblox place
- Rigged meshes (custom rigs, R15 bodies) for Roblox
- Any asset that will become a MeshPart

## Pre-Flight

1. `asset-optimization` PASS
2. Run `references/roblox_validate.py` through MCP; fix every `FAIL`
3. `collision-proxy` only if an invisible collision MeshPart is planned (see Collision)
4. Apply all transforms (Ctrl+A → All Transforms); origin where the Roblox pivot should be

## Scale (most common failure)

Roblox works in studs. Since June 16, 2026 the importer converts metric units at **25:7 studs per meter** (1 stud = 0.28 m, 1 m ≈ 3.571 studs).

| Workflow | Blender | Importer → Scale Unit |
|----------|---------|-----------------------|
| **Recommended** (Roblox docs) | Scene → Units → Unit System = `None`; 1 Blender unit = 1 stud | `Stud` |
| Real-world meters | Unit System = `Metric`, model at real size | `Meter` |

Reference sizes in studs: default Part `4×1×2`, door ≈ `7` tall (2 m), R15 avatar ≈ `5` tall.
Need the pre-2026 meter behavior (1 m = 20 studs)? Importer `Scale Factor = 5.6`.

## Formats

| Case | Format | Why |
|------|--------|-----|
| Static mesh, props, kits | FBX or glTF/GLB | Both carry hierarchy, PBR textures, vertex colors |
| Rigged / animated | FBX | Most tested path for rigs and animation |
| Geometry only | OBJ | No rig, no hierarchy, basic only |

glTF needs no extra scale settings. FBX does.

## Blender FBX Export Settings

```
Include:   Limit to → Selected Objects
Transform: Scale 1.00
           Apply Scalings → FBX Unit Scale
           Forward → Z Forward
           Up → Y Up
Geometry:  Smoothing → Face   (or Normals Only if custom normals are authored)
Armature:  Add Leaf Bones → OFF
Bake Animation: OFF for static meshes
```

`Apply Scalings: FBX Unit Scale` is the Roblox-recommended option. The alternatives (Transform Scale 0.01 / Unit Scale 0.01) break re-import into Blender.

## Studio Importer Settings

| Setting | Value |
|---------|-------|
| Import Only As Model | ON (one Model with MeshParts) |
| Insert Using Scene Position | ON if Blender placement matters, else OFF |
| Set Pivot to Scene Origin | ON (default) |
| World Forward / World Up | `Front` / `Top` |
| Scale Unit | `Stud` (or `Meter`, see Scale) |
| Merge Meshes | OFF, except a static prop that must be one MeshPart |
| Anchored | ON for static world geometry |
| Make Double Sided | OFF; fix open geometry instead |
| Rig Type | `No Rig` static, `Custom` creature/NPC, `R15` avatar bodies |

Save these as an importer preset ("Save as new" → "Set as default").

## Mesh Limits

| Rule | Limit |
|------|-------|
| Triangles per mesh | **20,000** max (quad = 2 tris). Split above that |
| Topology | Quads where possible; **no N-gons** |
| Volume | Watertight, no exposed backfaces, non-zero volume |
| Materials | One per MeshPart. Split by material before export |
| Bone influences | Max **4** per vertex |
| Bones | Frozen: scale 1, rotation 0. Root joint at origin, no weights on root |
| Animation | One track per exported file |
| Avatar items (UGC) | Own, lower budgets: follow Roblox avatar specs and Avatar Setup |

## Materials → SurfaceAppearance

Roblox has no shader graph. Each MeshPart takes one SurfaceAppearance with these maps:

| Map | Format | Notes |
|-----|--------|-------|
| ColorMap | RGB(A) | Alpha used by AlphaMode |
| NormalMap | RGB | **OpenGL, tangent space only** (same as Blender). Flip green if from DirectX |
| RoughnessMap | 8-bit grayscale | Separate file, **not** packed ORM |
| MetalnessMap | 8-bit grayscale | Separate file |
| EmissiveMask | 8-bit grayscale | Tinted by EmissiveTint / EmissiveStrength |

- Bake every procedural node tree to images (`texture-workflow`); only images reach Roblox
- Keep all maps the same resolution as the ColorMap; use **1024×1024 max** for PBR maps
- Size by object: ~5 studs → 256, ~10 → 512, ~20 → 1024
- Files: `.png` (preferred), `.jpg`, `.tga`, `.bmp`
- AlphaMode: `Overlay` (default; shows MeshPart.Color through alpha), `Transparency` (cutouts: foliage, fences), `TintMask`, `Opaque` (beta)
- Pixel art: ResampleMode = `Pixelated`
- SurfaceAppearance cannot be changed by scripts at runtime: bake variants as separate SurfaceAppearances

## Collision

Roblox does **not** read UCX_/COL_ naming. Collision is a MeshPart property:

| CollisionFidelity | Use |
|-------------------|-----|
| Box | Small or non-interactive props (cheapest) |
| Hull | Convex-ish objects |
| Default | Concave objects with moderate detail |
| PreciseConvexDecomposition | Walkable complex geometry (most expensive) |

- Decorative detail: `CanCollide = false`, `CanTouch = false`, `CanQuery = false` where possible
- Custom collision: export a simple proxy as its own object (`COL_Name`), import it, set `Transparency = 1`, `CanCollide = true`; set the visual MeshPart `CanCollide = false`
- Never export UCX_ objects expecting Unreal behavior: they import as visible meshes

## LODs

Roblox generates mesh LOD itself (MeshPart `RenderFidelity`). **Export LOD0 only.** Delete `_LOD1+` objects before export; `lod-pipeline` is not needed for Roblox.

## Rigs & Animation

- Custom rig: armature + skinned mesh, FBX, Rig Type `Custom`; importer builds Bones inside the MeshPart
- R15 avatar: part and cage naming must match Roblox (`<Mesh>_InnerCage`, `<Mesh>_OuterCage`); do not delete cage vertices or edit cage UVs. Use Rig Type `R15` + Validate UGC Body
- Animation: import the FBX in Studio's Animation Editor (one clip per file), then publish

## Verify in Studio

See `references/roblox-checklist.md`.

## Constraints

### MUST DO
- Validate with `roblox_validate.py` before every export
- Measure against a default Part (4×1×2 studs) after import
- One material per mesh; bake to image maps
- Normal maps in OpenGL format
- Set CollisionFidelity deliberately on every MeshPart

### MUST NOT DO
- Export meshes over 20,000 triangles or with N-gons
- Pack roughness/metal into one ORM texture
- Rely on UCX_ naming or exported LOD chains
- Leave unapplied scale/rotation on meshes or bones
- Mix stud and meter workflows in one project without documenting it

## Reference Guide

| Topic | Reference | Load When |
|-------|-----------|----------|
| Studio import checklist | `references/roblox-checklist.md` | After every import |
| Pre-export validator | `references/roblox_validate.py` | Before every export (run via MCP) |
