import bpy
import bmesh
import pathlib
import sys

# Godot's Blender importer asks Blender to calculate MikkTSpace tangents.
# Blender cannot calculate tangents for n-gons, so triangulate only faces
# with more than four vertices; preserve triangles and quads unchanged.
changed = 0
for obj in bpy.data.objects:
    if obj.type != "MESH":
        continue
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    ngons = [face for face in bm.faces if len(face.verts) > 4]
    if ngons:
        bmesh.ops.triangulate(
            bm,
            faces=ngons,
            quad_method="BEAUTY",
            ngon_method="BEAUTY",
        )
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(mesh)
        mesh.update()
        changed += len(ngons)
        print("TRIANGULATED_NGONS:", obj.name, len(ngons))
    bm.free()

bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print("BLEND_TANGENT_PREP_OK: n-gons triangulated =", changed)
