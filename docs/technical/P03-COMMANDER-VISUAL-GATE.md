# P03 — Commander visual development candidate
Status: WIP, NOT approved for gameplay or production. The approved V2 image remains the visual reference.
The base roster is preserved. This separate pass tests a near-neutral A-pose, continuous black visor,
a fitted exploration suit, shaped boots, articulated gloves, layered seam and pocket details, fabric
normal/basecolor maps, and interpolated joint weights.
Reproduce in Blender 4.3+:
1. blender -b --factory-startup -P commander_v3.py
2. blender -b --factory-startup -P add_textures.py
3. blender -b --factory-startup -P unify_cloth.py
4. blender -b --factory-startup -P render.py
Current GLB loads in Godot 4.8 Compatibility headless (one mesh, 17 bones, 10 surfaces).
Triangle count: 41,636 before LOD. Import PASS is not deformation, visual quality, or performance PASS.
Known visual gaps: silhouette still too mannequin-like, cloth drape lacks natural fold geometry,
belt clips into back fabric, helmet/shoulder contour needs refinement; hands need finger rig and
grip tests. Add authored retopology, cohesive materials/UV atlas, modular color patches, LOD0/1/2,
and neutral studio/game-lighting comparisons before extending to other eight roles.
Do not mark P03.02 or subsequent stages passed until visual and technical gates are actually met.
