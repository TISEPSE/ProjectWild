import os
import sys
import unreal as u

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import BuildAmberwood as forest


def read(mesh):
    dm, outcome = u.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(
        mesh, u.DynamicMesh(), u.GeometryScriptCopyMeshFromAssetOptions(), u.GeometryScriptMeshReadLOD())
    if outcome != u.GeometryScriptOutcomePins.SUCCESS:
        raise RuntimeError(str(outcome))
    return dm


def inspect(dm):
    leaves = []
    kept = []
    for index in range(dm.get_triangle_count()):
        _, a, b, c, colored = dm.get_triangle_vertex_colors(index)
        valid, p, q, r = dm.get_triangle_positions(index)
        if not valid or not colored:
            raise RuntimeError(str(index))
        vertices = (p, q, r)
        green = all(color.g > color.r and color.g > color.b for color in (a, b, c))
        hanging = all(v.x < -45 and v.z <= 370.01 for v in vertices)
        if green and (hanging or min(v.z for v in vertices) > 380):
            leaves.append(index)
        else:
            kept.append(tuple(sorted((round(v.x, 3), round(v.y, 3), round(v.z, 3)) for v in vertices)))
    print("PW_STONE faces", len(kept), "leaves", len(leaves))
    if len(kept) != 780:
        raise RuntimeError("Unexpected arch geometry")
    return leaves, sorted(kept)


def run():
    mesh = u.load_asset(forest.art + "/SM_WayfarerArch")
    if mesh.get_num_sections(0) != 1 or mesh.get_num_lods() != 1:
        raise RuntimeError("Unexpected arch sections or LODs")
    material = mesh.get_material(0)
    dm = read(mesh)
    leaves, original = inspect(dm)
    if leaves and "-removearchleaves" in u.SystemLibrary.get_command_line().lower():
        for index in reversed(leaves):
            _, removed = dm.delete_triangle_from_mesh(index, True)
            if not removed:
                raise RuntimeError(str(index))
        dm.compact_mesh()
        if inspect(dm) != ([], original):
            raise RuntimeError("Changed retained faces")
        options = u.GeometryScriptCopyMeshToAssetOptions()
        options.enable_recompute_tangents = True
        _, outcome = u.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(
            dm, mesh, options, u.GeometryScriptMeshWriteLOD())
        if outcome != u.GeometryScriptOutcomePins.SUCCESS or inspect(read(mesh)) != ([], original):
            raise RuntimeError("Failed arch transfer")
        if mesh.get_material(0) != material:
            raise RuntimeError("Changed material")
        u.get_default_object(u.StaticMeshEditorSubsystem).enable_section_collision(mesh, True, 0, 0)
        if not forest.lib.save_loaded_asset(mesh, False):
            raise RuntimeError("Failed arch save")
    elif leaves:
        raise RuntimeError("Leaves still present")
    if not u.get_default_object(u.StaticMeshEditorSubsystem).is_section_collision_enabled(mesh, 0, 0):
        raise RuntimeError("Missing collision")
    print("PW_STONE Ready")


if __name__ == "__main__":
    run()
