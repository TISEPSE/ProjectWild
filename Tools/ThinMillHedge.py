import os
import sys
import unreal as u

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from BuildAmberwood import trail

level = "/Game/ProjectWild/Maps/Amberwood/L_Undergrowth_5"
remove = {(4075, 319), (4193, 448)}
resize = {(4171, 486): 0.83, (4509, 476): 0.72}


def load_border():
    world = u.EditorLoadingAndSavingUtils.load_map(level)
    if not world:
        raise RuntimeError(level)
    actors = u.GameplayStatics.get_all_actors_of_class(world, u.WildFoliageBatch)
    shrub, = [a for a in actors if a.instances.static_mesh.get_name() == "SM_Hazel"]
    mesh = shrub.instances
    if mesh.get_collision_enabled() != u.CollisionEnabled.NO_COLLISION:
        raise RuntimeError("Unexpected shrub collision")
    border = {}
    for index in range(mesh.get_instance_count()):
        transform = mesh.get_instance_transform(index, world_space=True)
        p = transform.translation
        if 0 < p.y - trail(p.x / 100) * 100 < 600:
            border[round(p.x), round(p.y)] = index, transform
    return world, mesh, border


def thin():
    world, mesh, border = load_border()
    if remove & border.keys():
        if len(border) != 7 or not remove.union(resize).issubset(border):
            raise RuntimeError(f"Unexpected mill border {list(border)}")
        mesh.modify()
        for key, scale in resize.items():
            index, transform = border[key]
            transform.scale3d = u.Vector(scale, scale, scale)
            if not mesh.update_instance_transform(index, transform, True, True, True):
                raise RuntimeError(str(key))
        for index in sorted((border[key][0] for key in remove), reverse=True):
            if not mesh.remove_instance(index):
                raise RuntimeError(str(index))
        if not u.EditorLoadingAndSavingUtils.save_map(world, level):
            raise RuntimeError(level)


def verify():
    world, mesh, border = load_border()
    if len(border) != 5 or remove & border.keys() or mesh.get_instance_count() != 34:
        raise RuntimeError("Unexpected shrub count")
    for key, scale in resize.items():
        if abs(border[key][1].scale3d.z - scale) > 0.001:
            raise RuntimeError(str(key))
    print("PW_HEDGE", level, len(border), mesh.get_instance_count(), "nonblocking")


if __name__ == "__main__":
    thin()
    verify()
