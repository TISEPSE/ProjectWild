from pathlib import Path
import unreal as u

folder = "/Game/ProjectWild/Audio/Amberwood"
level = "/Game/ProjectWild/Maps/L_Amberwood"
clips = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir())) / "FieldAudio" / "Clips"
check = "-checkaudio" in u.SystemLibrary.get_command_line().lower()


def sound(name, loop=False):
    path = folder + "/" + name
    if not u.EditorAssetLibrary.does_asset_exist(path):
        if check:
            raise RuntimeError(path)
        task = u.AssetImportTask()
        task.set_editor_property("filename", str(clips / (name + ".wav")))
        task.set_editor_property("destination_path", folder)
        task.set_editor_property("automated", True)
        task.set_editor_property("save", True)
        u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    wave = u.load_asset(path)
    if not isinstance(wave, u.SoundWave):
        raise RuntimeError(path)
    if wave.get_editor_property("looping") != loop:
        if check:
            raise RuntimeError(path)
        wave.set_editor_property("looping", loop)
        if not u.EditorAssetLibrary.save_loaded_asset(wave, False):
            raise RuntimeError(path)
    return wave


world = u.EditorLoadingAndSavingUtils.load_map(level)
actors = u.GameplayStatics.get_all_actors_of_class(world, u.AmberwoodAudio)
if len(actors) > 1 or (check and not actors):
    raise RuntimeError("Expected one audio actor")
forest = sound("ForestEdge", True)
gravel = [sound("Gravel" + str(i)) for i in range(1, 7)]
grass = [sound("Grass" + str(i)) for i in range(1, 7)]
if actors:
    actor = actors[0]
    if actor.get_editor_property("forest") != forest or list(actor.get_editor_property("gravel")) != gravel or list(actor.get_editor_property("grass")) != grass:
        raise RuntimeError("Unexpected audio references")
else:
    actor = u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.AmberwoodAudio, u.Vector(0, 0, 0))
    actor.set_actor_label("AmberwoodAudio")
    actor.set_editor_property("forest", forest)
    actor.set_editor_property("gravel", gravel)
    actor.set_editor_property("grass", grass)
    if not u.EditorLoadingAndSavingUtils.save_map(world, level):
        raise RuntimeError(level)
print("PW_AUDIO Ready", len(gravel), len(grass), check)
