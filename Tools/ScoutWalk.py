import unreal as u

root = "/Game/ProjectWild/Art/Sprites/Scout/"
faces = "Front FrontRight Right BackRight Back BackLeft Left FrontLeft".split()
order = [2, 5, 4, 3]
fps = 110 / (4 / 0.32)


def inspect(face):
    clip = u.load_asset(root + "FB_Scout_Walk_" + face)
    keys = list(clip.get_editor_property("key_frames"))
    sprites = [key.get_editor_property("sprite") for key in keys]
    indices = [int(sprite.get_name().split("_")[-1]) for sprite in sprites]
    for key, sprite, index in zip(keys, sprites, indices):
        if sprite.get_name() != f"SPR_Scout_{face}_{index}" or key.get_editor_property("frame_run") != 1:
            raise RuntimeError(face)
        if abs(sprite.get_editor_property("pixels_per_unreal_unit") - 0.32) > 0.0001:
            raise RuntimeError("Unexpected sprite scale")
    if sorted(indices) != sorted(order):
        raise RuntimeError(face)
    return clip, keys, indices, clip.get_editor_property("frames_per_second")


def update():
    clips = [inspect(face) for face in faces]
    for clip, keys, indices, rate in clips:
        print("PW_WALK", clip.get_name(), indices, rate)
        if indices == order and abs(rate - fps) < 0.0001:
            continue
        clip.modify()
        clip.set_editor_properties({"key_frames": [keys[indices.index(i)] for i in order],
                                    "frames_per_second": fps})
        if not u.EditorAssetLibrary.save_loaded_asset(clip):
            raise RuntimeError(clip.get_name())


if __name__ == "__main__":
    if "-verifywalk" not in u.SystemLibrary.get_command_line().lower():
        update()
    for face in faces:
        clip, keys, indices, rate = inspect(face)
        if indices != order or abs(rate - fps) > 0.0001:
            raise RuntimeError(face)
    print("PW_WALK verified", len(faces), order, fps)
