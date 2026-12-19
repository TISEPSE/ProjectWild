import os
import sys
import unreal as u
from collections import defaultdict
from math import floor

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import BuildAmberwood as forest
import AmberwoodLight as lighting

prefix = "/Game/ProjectWild/Maps/Amberwood/L_Undergrowth_"
cell_width = 1000
origin = -1200
margin = 3950
rock_distance = 6200.0
fern_sizes = (1.0, 0.22, 0.11)
fern_range = (5000, 6200)
fern_count = 138


def visibility_range(comp):
    if comp.static_mesh.get_name() == "SM_Fern":
        return fern_range
    shrub = comp.static_mesh.get_name() == "SM_Hazel"
    return (2400, 3650) if shrub else (2000, 3550)


def refresh_visibility(world, check=False):
    volumes = [v for v in u.GameplayStatics.get_all_actors_of_class(world, u.LevelStreamingVolume)
               if v.get_actor_label().startswith("UndergrowthVolume_")]
    if len(volumes) != 9:
        raise RuntimeError("Unexpected streaming volumes")
    rocks = [a.static_mesh_component for a in u.GameplayStatics.get_all_actors_of_class(world, u.StaticMeshActor)
             if a.static_mesh_component.static_mesh and a.static_mesh_component.static_mesh.get_name() == "SM_MossStone"]
    if not rocks:
        raise RuntimeError("Missing rocks")
    for rock in rocks:
        if check:
            if rock.get_editor_property("ld_max_draw_distance") != rock_distance:
                raise RuntimeError(rock.get_path_name())
        else:
            rock.modify()
            rock.set_editor_property("ld_max_draw_distance", rock_distance)
    print("PW_ROCKS", len(rocks))
    for index in range(len(volumes)):
        stream = u.GameplayStatics.get_streaming_level(world, prefix + str(index))
        initial = abs(origin + (index + 0.5)*cell_width) < cell_width/2 + margin
        for key in ("initially_loaded", "initially_visible"):
            if check:
                if stream.get_editor_property(key) != initial:
                    raise RuntimeError(key)
            else:
                stream.modify()
                stream.set_editor_property(key, initial)
    for volume in volumes:
        extent = volume.get_actor_bounds(False)[1].x
        if check:
            if abs(extent - (cell_width/2 + margin)) > 1:
                raise RuntimeError(f"Unexpected volume extent {extent}")
            continue
        scale = volume.get_actor_scale3d()
        scale.x *= (cell_width/2 + margin) / extent
        volume.modify()
        volume.set_actor_scale3d(scale)
    if not check and not u.EditorLoadingAndSavingUtils.save_map(world, forest.target):
        raise RuntimeError(forest.target)
    plants = 0
    for index in range(len(volumes)):
        path = prefix + str(index)
        cell = u.EditorLoadingAndSavingUtils.load_map(path)
        batches = u.GameplayStatics.get_all_actors_of_class(cell, u.WildFoliageBatch)
        if not batches:
            raise RuntimeError(path)
        for batch in batches:
            comp = batch.instances
            plants += comp.get_instance_count()
            if check:
                distances = tuple(comp.get_editor_property("instance_" + key + "_cull_distance")
                                  for key in ("start", "end"))
                if distances != visibility_range(comp) or distances[1] >= margin:
                    raise RuntimeError(f"{path} unexpected distances {distances}")
            else:
                comp.modify()
                comp.set_cull_distances(*visibility_range(comp))
        if not check and not u.EditorLoadingAndSavingUtils.save_map(cell, path):
            raise RuntimeError(path)
        print("PW_VISIBILITY", index, len(batches))
    if check:
        for path in ("Finish/M_OakBark", "Finish/M_OakCrown", "Atmosphere/M_Hazel"):
            if not u.load_asset(forest.art + "/" + path).get_editor_property("dithered_lod_transition"):
                raise RuntimeError(path)
        print("PW_VERIFIED", plants)
        return
    for shrub in (False, True):
        lighting.vegetation(shrub)
    for name in ("M_OakBark", "M_OakCrown"):
        mat = u.load_asset(forest.art + "/Finish/" + name)
        mat.set_editor_property("dithered_lod_transition", True)
        lighting.finish(mat)


def collect(world):
    groups = defaultdict(lambda: defaultdict(list))
    plants = []
    for actor in u.GameplayStatics.get_all_actors_of_class(world, u.StaticMeshActor):
        comp = actor.static_mesh_component
        name = comp.static_mesh.get_name()
        if not name.startswith(("SM_WildGrass", "SM_Fern", "SM_Hazel")):
            continue
        if comp.get_collision_enabled() != u.CollisionEnabled.NO_COLLISION:
            raise RuntimeError("Unexpected blocking plant " + name)
        transform = actor.get_actor_transform()
        index = floor((transform.translation.x - origin) / cell_width)
        groups[index][name].append(transform)
        plants.append(actor)
    if not plants:
        raise RuntimeError("Expected unbatched Amberwood plants")
    return groups, plants


def make_volume(index, center):
    volume = forest.actors.spawn_actor_from_class(u.LevelStreamingVolume, u.Vector(center,0,400))
    volume.set_actor_label("UndergrowthVolume_" + str(index))
    volume.set_folder_path("Amberwood/Streaming")
    volume.set_editor_property("streaming_usage", u.StreamingVolumeUsage.SVB_LOADING_AND_VISIBILITY)
    extent = volume.get_actor_bounds(False)[1]
    volume.set_actor_scale3d(u.Vector((cell_width/2+margin)/extent.x, 3200/extent.y, 2400/extent.z))
    return volume


def make_batch(index, center, name, transforms, materials):
    actor = forest.actors.spawn_actor_from_class(u.WildFoliageBatch, u.Vector(center,0,0))
    actor.set_actor_label("Cell_" + str(index) + "_" + name)
    comp = actor.instances
    mesh = u.load_asset(forest.art + "/" + name)
    comp.set_static_mesh(mesh)
    shrub = name == "SM_Hazel"
    comp.set_material(0, materials[shrub])
    comp.set_cull_distances(*visibility_range(comp))
    comp.add_instances(transforms, False, True, False)
    if comp.get_instance_count() != len(transforms):
        raise RuntimeError(name)
    return actor


def shrub_levels():
    mesh = u.load_asset(forest.art + "/SM_Hazel")
    mat = u.load_asset(lighting.folder + "/M_Hazel")
    plant_levels(mesh, mat, "Hazel", [forest.hazel(i) for i in range(3)], (1.0, 0.31, 0.17))


def plant_levels(mesh, mat, name, sources, sizes):
    subsystem = u.get_default_object(u.StaticMeshEditorSubsystem)
    options = u.StaticMeshReductionOptions()
    options.auto_compute_lod_screen_size = False
    settings = []
    for size in sizes:
        reduction = u.StaticMeshReductionSettings()
        reduction.screen_size = size
        reduction.percent_triangles = 1.0
        settings.append(reduction)
    options.reduction_settings = settings
    subsystem.set_lods_with_notification(mesh, options, True)
    for index, source in enumerate(sources):
        dynamic = u.DynamicMesh()
        source.append(dynamic, 0)
        dynamic.set_per_face_normals()
        edit = u.GeometryScriptCopyMeshToAssetOptions()
        edit.enable_recompute_tangents = True
        edit.replace_materials = index == 0
        edit.new_materials = [mat]
        edit.new_material_slot_names = [name]
        lod = u.GeometryScriptMeshWriteLOD()
        lod.lod_index = index
        _, result = u.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dynamic, mesh, edit, lod, False)
        if result != u.GeometryScriptOutcomePins.SUCCESS or mesh.get_num_sections(index) != 1:
            raise RuntimeError("Failed to build " + name + " level " + str(index))
        print("PW_" + name.upper(), index, len(source.f))
    lighting.save(mesh)


def fern_levels():
    mesh = u.load_asset(forest.art + "/SM_Fern")
    sources = forest.fern_levels()
    bounds = mesh.get_bounding_box()
    for axis in "xyz":
        values = [getattr(v, axis) for v in sources[0].v]
        if abs(min(values)-getattr(bounds.min, axis)) > 0.1 or abs(max(values)-getattr(bounds.max, axis)) > 0.1:
            raise RuntimeError(f"Fern bounds mismatch {axis} {min(values)} {max(values)} {bounds}")
    mat = lighting.vegetation(fern=True)
    plant_levels(mesh, mat, "Fern", sources, fern_sizes)
    return mat


def fern_batches(world, path):
    return [b for b in u.GameplayStatics.get_all_actors_of_class(world, u.WildFoliageBatch)
            if b.instances.static_mesh.get_name() == "SM_Fern" and b.get_path_name().startswith(path + ".")]


def make_fern_batch(transforms, mat):
    actor = forest.actors.spawn_actor_from_class(u.WildFoliageBatch, u.Vector(0, 0, 0))
    actor.set_actor_label("Ferns")
    actor.set_folder_path("Amberwood/Foliage")
    comp = actor.instances
    comp.set_static_mesh(u.load_asset(forest.art + "/SM_Fern"))
    comp.set_material(0, mat)
    comp.set_cast_shadow(True)
    comp.set_cull_distances(*fern_range)
    comp.add_instances(transforms, False, True, False)
    if comp.get_instance_count() != len(transforms) or not actor.get_path_name().startswith(forest.target + "."):
        raise RuntimeError("Failed to place the ferns in the main level")
    return actor


def move_ferns():
    world = u.EditorLoadingAndSavingUtils.load_map(forest.target)
    if fern_batches(world, forest.target):
        raise RuntimeError("Ferns already in the main level")
    transforms = []
    for index in range(9):
        path = prefix + str(index)
        cell = u.EditorLoadingAndSavingUtils.load_map(path)
        batches = fern_batches(cell, path)
        for batch in batches:
            comp = batch.instances
            for instance in range(comp.get_instance_count()):
                transform = comp.get_instance_transform(instance, True)
                transforms.append(transform[-1] if isinstance(transform, tuple) else transform)
        if batches:
            if not forest.actors.destroy_actors(batches) or not u.EditorLoadingAndSavingUtils.save_map(cell, path):
                raise RuntimeError(path)
        print("PW_FERN_CELL", index, len(batches))
    if len(transforms) != fern_count:
        raise RuntimeError(f"Unexpected fern count {len(transforms)}")
    world = u.EditorLoadingAndSavingUtils.load_map(forest.target)
    make_fern_batch(transforms, u.load_asset(lighting.folder + "/M_Fern"))
    if not u.EditorLoadingAndSavingUtils.save_map(world, forest.target):
        raise RuntimeError(forest.target)


def update_ferns(check):
    mat = u.load_asset(lighting.folder + "/M_Fern") if check else fern_levels()
    world = u.EditorLoadingAndSavingUtils.load_map(forest.target)
    batches = fern_batches(world, forest.target)
    if len(batches) != 1:
        raise RuntimeError(f"Expected one fern batch in the main level, found {len(batches)}")
    comp = batches[0].instances
    if not check:
        comp.modify()
        comp.set_material(0, mat)
        comp.set_cast_shadow(True)
        comp.set_cull_distances(*fern_range)
        if not u.EditorLoadingAndSavingUtils.save_map(world, forest.target):
            raise RuntimeError(forest.target)
    distances = tuple(comp.get_editor_property("instance_" + key + "_cull_distance") for key in ("start", "end"))
    if comp.get_material(0) != mat or distances != fern_range or not comp.cast_shadow or comp.get_collision_enabled() != u.CollisionEnabled.NO_COLLISION:
        raise RuntimeError(f"Unexpected fern batch {distances}")
    total = comp.get_instance_count()
    for index in range(9):
        path = prefix + str(index)
        if fern_batches(u.EditorLoadingAndSavingUtils.load_map(path), path):
            raise RuntimeError("Ferns left in " + path)
    mesh = u.load_asset(forest.art + "/SM_Fern")
    sizes = list(u.get_default_object(u.StaticMeshEditorSubsystem).get_lod_screen_sizes(mesh))
    triangles = [mesh.get_num_triangles(i) for i in range(len(sizes))]
    if total != fern_count or triangles != [888, 576, 360]:
        raise RuntimeError(f"Unexpected fern count or geometry {total} {triangles}")
    if any(abs(a-b) > 0.001 for a, b in zip(sizes, fern_sizes)):
        raise RuntimeError(f"Unexpected fern thresholds {sizes}")
    if not mat.get_editor_property("dithered_lod_transition") or not mat.get_editor_property("dither_opacity_mask"):
        raise RuntimeError(f"Fern verification failed {total} {sizes}")
    print("PW_FERNS", total, distances, sizes, triangles)


def detail_levels():
    shrub_levels()
    oak_levels()


def oak_levels():
    subsystem = u.get_default_object(u.StaticMeshEditorSubsystem)
    for name in ["Oak0", "Oak1", "Oak2", "Oak3"]:
        mesh = u.load_asset(forest.art + "/SM_" + name)
        sizes = [1.0, 0.52, 0.29]
        options = u.StaticMeshReductionOptions()
        options.auto_compute_lod_screen_size = False
        reductions = []
        for size, fraction in zip(sizes, [1.0, 0.52, 0.23]):
            reduction = u.StaticMeshReductionSettings()
            reduction.screen_size = size
            reduction.percent_triangles = fraction
            reductions.append(reduction)
        options.reduction_settings = reductions
        subsystem.set_lods_with_notification(mesh, options, True)
        if subsystem.get_lod_count(mesh) != 3:
            raise RuntimeError(name)
        for lod in range(3):
            if mesh.get_num_sections(lod) != 2:
                raise RuntimeError("Missing oak sections")
            for section, solid in enumerate([True, False]):
                if subsystem.is_section_collision_enabled(mesh, lod, section) != solid:
                    subsystem.enable_section_collision(mesh, solid, lod, section)
        lighting.save(mesh)
        print("PW_LOD", name, list(subsystem.get_lod_screen_sizes(mesh)))


def convert(world):
    groups, plants = collect(world)
    materials = {kind: lighting.vegetation(kind) for kind in (False, True)}
    ferns = [t for meshes in groups.values() for t in meshes.pop("SM_Fern", [])]
    make_fern_batch(ferns, fern_levels())
    volumes = {}
    for index in sorted(groups):
        center = origin + (index+0.5)*cell_width
        volumes[index] = make_volume(index, center)
    for index, meshes in sorted(groups.items()):
        center = origin + (index+0.5)*cell_width
        path = prefix + str(index)
        if u.EditorAssetLibrary.does_asset_exist(path):
            stream = u.EditorLevelUtils.add_level_to_world(world, path, u.LevelStreamingDynamic)
        else:
            stream = u.EditorLevelUtils.create_new_streaming_level(u.LevelStreamingDynamic, path)
        if not stream:
            raise RuntimeError(path)
        stream.set_editor_property("editor_streaming_volumes", [volumes[index]])
        initial = abs(volumes[index].get_actor_location().x) < cell_width/2+margin
        stream.set_editor_property("initially_loaded", initial)
        stream.set_editor_property("initially_visible", initial)
        u.EditorLevelUtils.make_level_current(stream)
        for name, transforms in sorted(meshes.items()):
            batch = make_batch(index, center, name, transforms, materials)
            if batch.get_level() != stream.get_loaded_level():
                raise RuntimeError("Wrong level " + batch.get_level().get_path_name())
        print("PW_CELL", index, len(meshes), initial, volumes[index].get_actor_bounds(False)[1].x)
    all_batches = u.GameplayStatics.get_all_actors_of_class(world, u.WildFoliageBatch)
    count = sum(a.instances.get_instance_count() for a in all_batches)
    if count != len(plants):
        raise RuntimeError("Instance count mismatch " + str(count))
    if not forest.actors.destroy_actors(plants):
        raise RuntimeError("Could not replace the original plants")
    if not u.EditorLoadingAndSavingUtils.save_dirty_packages(True, False):
        raise RuntimeError("Could not save sublevels")
    print("PW_BATCHED", count, len(all_batches), len(groups))


if __name__ == "__main__":
    level = u.EditorLoadingAndSavingUtils.load_map(forest.target)
    if not level:
        raise RuntimeError(forest.target)
    if "-fernpersistent" in u.SystemLibrary.get_command_line().lower():
        move_ferns()
        update_ferns(True)
    elif "-checkferns" in u.SystemLibrary.get_command_line().lower():
        update_ferns(True)
    elif "-fernonly" in u.SystemLibrary.get_command_line().lower():
        update_ferns(False)
    elif "-checkvisibility" in u.SystemLibrary.get_command_line().lower():
        refresh_visibility(level, check=True)
    elif "-visibilityonly" in u.SystemLibrary.get_command_line().lower():
        refresh_visibility(level)
    elif "-hazelonly" in u.SystemLibrary.get_command_line().lower():
        lighting.vegetation(True)
        shrub_levels()
    else:
        if "-detailsonly" in u.SystemLibrary.get_command_line().lower():
            lighting.vegetation(False)
            lighting.vegetation(True)
        else:
            convert(level)
        detail_levels()
    print("PW_DETAILS", "Ready")
