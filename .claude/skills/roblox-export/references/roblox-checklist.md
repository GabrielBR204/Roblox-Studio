# Roblox Studio Import Checklist

## Before export (Blender)
- [ ] `roblox_validate.py` → RESULT: PASS
- [ ] Unit System `None` (studs) or `Metric` (meters) noted for the importer
- [ ] One material per mesh; procedural shaders baked to images
- [ ] Normal map OpenGL; roughness and metalness as separate grayscale maps
- [ ] No UCX_ or LOD1+ objects in the selection
- [ ] FBX: Apply Scalings = FBX Unit Scale, Z Forward, Y Up, Add Leaf Bones off

## Importer
- [ ] Scale Unit matches the Blender workflow (Stud / Meter)
- [ ] World Forward `Front`, World Up `Top`
- [ ] Rig Type correct (No Rig / Custom / R15)
- [ ] No warnings left in the Import Preview

## After import (Studio)
- [ ] Size vs default Part (4×1×2 studs); door ≈ 7 studs tall
- [ ] Pivot where expected (Model → Pivot)
- [ ] No black or missing faces (normals, backfaces)
- [ ] SurfaceAppearance: ColorMap, NormalMap, RoughnessMap, MetalnessMap assigned
- [ ] AlphaMode set (Overlay / Transparency) where alpha is used
- [ ] CollisionFidelity set per MeshPart; decorative parts CanCollide/CanTouch off
- [ ] Anchored on static geometry
- [ ] Rigged: Bones present in MeshPart, pose deforms correctly
- [ ] Animation (if any) imported in Animation Editor and plays
