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
grass_range = (2000, 3550)


def refresh_trail_readability(world, check):
    targets = u.GameplayStatics.get_all_actors_of_class(world, u.WildSpriteTarget)
    if len(targets) != 1:
        raise RuntimeError("Expected one Scout in Amberwood")
    visual = targets[0].get_component_by_class(u.PaperFlipbookComponent)
    tint = visual.get_editor_property("sprite_color")
    print("PW_SCOUT", tint)
    def matches(color):
        return all(abs(getattr(tint, key) - getattr(color, key)) < 0.001 for key in "rgba")
    if check:
        if not matches(forest.scout_tint):
            raise RuntimeError("Unexpected Scout tint")
        return
    if not matches(forest.scout_tint) and not matches(u.LinearColor(0.32, 0.28, 0.23, 1)):
        raise RuntimeError("Unexpected existing Scout tint")
    lighting.vegetation()
    if not matches(forest.scout_tint):
        targets[0].modify()
        visual.modify()
        visual.set_sprite_color(forest.scout_tint)
        if not u.EditorLoadingAndSavingUtils.save_map(world, forest.target):
            raise RuntimeError(forest.target)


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
        for batch in batches:
            comp = batch.instances
            plants += comp.get_instance_count()
            if check:
                distances = tuple(comp.get_editor_property("instance_" + key + "_cull_distance")
                                  for key in ("start", "end"))
                if distances != grass_range or distances[1] >= margin:
                    raise RuntimeError(f"{path} unexpected distances {distances}")
            else:
                comp.modify()
                comp.set_cull_distances(*grass_range)
        if not check and not u.EditorLoadingAndSavingUtils.save_map(cell, path):
            raise RuntimeError(path)
        print("PW_VISIBILITY", index, len(batches))
    if check:
        for path in ("Finish/M_OakBark", "Finish/M_OakCrown"):
            if not u.load_asset(forest.art + "/" + path).get_editor_property("dithered_lod_transition"):
                raise RuntimeError(path)
        print("PW_VERIFIED", plants)
        return
    lighting.vegetation()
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
        if not name.startswith("SM_WildGrass"):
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


def make_batch(index, center, name, transforms, material):
    actor = forest.actors.spawn_actor_from_class(u.WildFoliageBatch, u.Vector(center,0,0))
    actor.set_actor_label("Cell_" + str(index) + "_" + name)
    comp = actor.instances
    mesh = u.load_asset(forest.art + "/" + name)
    comp.set_static_mesh(mesh)
    comp.set_material(0, material)
    comp.set_cull_distances(*grass_range)
    comp.add_instances(transforms, False, True, False)
    if comp.get_instance_count() != len(transforms):
        raise RuntimeError(name)
    return actor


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
    material = lighting.vegetation()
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
            batch = make_batch(index, center, name, transforms, material)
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
    if "-trailreadability" in u.SystemLibrary.get_command_line().lower():
        refresh_trail_readability(level, False)
    elif "-checktrailreadability" in u.SystemLibrary.get_command_line().lower():
        refresh_trail_readability(level, True)
        refresh_visibility(level, check=True)
    elif "-checkvisibility" in u.SystemLibrary.get_command_line().lower():
        refresh_visibility(level, check=True)
    elif "-visibilityonly" in u.SystemLibrary.get_command_line().lower():
        refresh_visibility(level)
    else:
        if "-detailsonly" in u.SystemLibrary.get_command_line().lower():
            lighting.vegetation()
        else:
            convert(level)
        oak_levels()
    print("PW_DETAILS", "Ready")
