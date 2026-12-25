import os
import sys
import unreal as u

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import AmberwoodLight as lighting
import BuildAmberwood as forest
import ScoutWalk as walk
import StreamAmberwood as stream

folder = walk.root.rstrip("/")
name = "M_ScoutRim"
path = folder + "/" + name
P = u.MaterialProperty

code = """
float2 size = float2(384,288);
float2 p = UV * size;
float2 pixel = floor(p);
float2 cell = pixel - 48.0 * floor(pixel / 48.0);
float2 center = (pixel + 0.5) / size;
float4 ink = Texture2DSampleLevel(Sheet, SheetSampler, center, 0);
float side = dot(cross(float3(0,0,1), -ToEye), ToSun);
float dx = side < 0.0 ? -1.0 : 1.0;
float above = Texture2DSampleLevel(Sheet, SheetSampler, center - float2(0,1) / size, 0).a;
float beside = Texture2DSampleLevel(Sheet, SheetSampler, center + float2(dx,0) / size, 0).a;
above *= step(1.0, cell.y);
beside *= step(0.0, cell.x + dx) * step(cell.x + dx, 47.0);
float edge = max((1.0 - above) * saturate(ToSun.z), (1.0 - beside) * abs(side));
float2 footprint = fwidth(p);
float close = 1.0 - smoothstep(0.65, 1.4, max(footprint.x, footprint.y));
float backlight = smoothstep(0.03, 0.58, dot(-ToEye, ToSun)) * smoothstep(0.0, 0.2, ToSun.z);
float3 rim = float3(0.19, 0.118, 0.044) * (edge * backlight * close);
return float4((ink.rgb + rim) * Tint.rgb, ink.a);
"""


def build(sheet):
    mat = lighting.material(name, directory=folder)
    mat.set_editor_property("blend_mode", u.BlendMode.BLEND_MASKED)
    mat.set_editor_property("shading_model", u.MaterialShadingModel.MSM_UNLIT)
    texture = lighting.node(mat, "TextureObject", -930, -420)
    texture.set_editor_property("texture", sheet)
    tint = lighting.node(mat, "VertexColor", -930, -180)
    inputs = {
        "Sheet": texture,
        "Tint": tint,
        "UV": lighting.node(mat, "TextureCoordinate", -930, 40),
        "ToEye": lighting.node(mat, "CameraVectorWS", -930, 260),
        "ToSun": lighting.node(mat, "SkyAtmosphereLightDirection", -930, 480),
    }
    result = lighting.shader(mat, "Scout silhouette", inputs, code)
    result.set_editor_property("output_type", u.CustomMaterialOutputType.CMOT_FLOAT4)
    for channels, y in (("rgb", 0), ("a", 220)):
        mask = lighting.node(mat, "ComponentMask", -160, y)
        for channel in "rgba":
            mask.set_editor_property(channel, channel in channels)
        if not lighting.M.connect_material_expressions(result, "", mask, ""):
            raise RuntimeError(channels)
        if channels == "rgb":
            lighting.connect(mask, P.MP_EMISSIVE_COLOR)
        else:
            opacity = lighting.node(mat, "Multiply", 70, 220)
            if not lighting.M.connect_material_expressions(mask, "", opacity, "A"):
                raise RuntimeError("Mask alpha")
            if not lighting.M.connect_material_expressions(tint, "A", opacity, "B"):
                raise RuntimeError("Tint alpha")
            lighting.connect(opacity, P.MP_OPACITY_MASK)
    return lighting.finish(mat)


def run():
    world = u.EditorLoadingAndSavingUtils.load_map(forest.target)
    stream.refresh_trail_readability(world, True)
    actor = u.GameplayStatics.get_all_actors_of_class(world, u.WildSpriteTarget)[0]
    visual = actor.get_component_by_class(u.PaperFlipbookComponent)
    sheet = u.load_asset(walk.root + "T_Scout")
    if not sheet or (sheet.blueprint_get_size_x(), sheet.blueprint_get_size_y()) != (384, 288):
        raise RuntimeError("Unexpected Scout sheet")
    component = actor.get_component_by_class(u.DirectionalSpriteComponent)
    for action, count in (("Idle", 2), ("Walk", 4)):
        clips = component.get_editor_property(action.lower() + "_views")
        if len(clips) != len(walk.faces):
            raise RuntimeError(action)
        for face, clip in zip(walk.faces, clips):
            keys = clip.get_editor_property("key_frames")
            if len(keys) != count or clip.get_name() != "FB_Scout_" + action + "_" + face:
                raise RuntimeError(face)
            for key in keys:
                if key.get_editor_property("sprite").get_editor_property("source_texture") != sheet:
                    raise RuntimeError(face)
    current = visual.get_material(0)
    if "-applyscoutrim" in u.SystemLibrary.get_command_line().lower():
        if current.get_name() not in ("MaskedUnlitSpriteMaterial", name):
            raise RuntimeError(current.get_path_name())
        mat = build(sheet)
        if current != mat:
            actor.modify()
            visual.modify()
            visual.set_material(0, mat)
            if not u.EditorLoadingAndSavingUtils.save_map(world, forest.target):
                raise RuntimeError(forest.target)
    mat = u.load_asset(path)
    if not mat or visual.get_material(0) != mat or mat.get_editor_property("blend_mode") != u.BlendMode.BLEND_MASKED:
        raise RuntimeError("Scout material")
    for prop in (P.MP_EMISSIVE_COLOR, P.MP_OPACITY_MASK):
        if not lighting.M.get_material_property_input_node(mat, prop):
            raise RuntimeError(str(prop))
    print("PW_SCOUT_RIM Ready")


if __name__ == "__main__":
    run()
