from pathlib import Path
import sys
import unreal as u

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
import AmberwoodLight as lighting

folder = "/Game/ProjectWild/Art/Sprites/Goblin"
task = u.AssetImportTask()
task.set_editor_properties(dict(filename=str(Path(__file__).resolve().parents[1] / "SourceArt/Goblin/T_Goblin.png"),
                                destination_path=folder, automated=True, replace_existing=True, save=True))
u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
sheet = u.load_asset(folder + "/T_Goblin")
sheet.set_editor_properties(dict(filter=u.TextureFilter.TF_NEAREST, mip_gen_settings=u.TextureMipGenSettings.TMGS_NO_MIPMAPS,
                                 compression_settings=u.TextureCompressionSettings.TC_EDITOR_ICON))
u.EditorAssetLibrary.save_loaded_asset(sheet)
if not u.EditorAssetLibrary.does_asset_exist(folder + "/M_Goblin"):
    mat = lighting.material("M_Goblin", directory=folder)
    mat.set_editor_properties(dict(blend_mode=u.BlendMode.BLEND_MASKED, shading_model=u.MaterialShadingModel.MSM_UNLIT, two_sided=True))
    texture = lighting.node(mat, "TextureObject", -930, -420)
    texture.set_editor_property("texture", sheet)
    cell = lighting.node(mat, "VectorParameter", -930, -180)
    cell.set_editor_property("parameter_name", "Cell")
    uv = lighting.node(mat, "TextureCoordinate", -930, 40)
    result = lighting.shader(mat, "Goblin", dict(Sheet=texture, Cell=cell, UV=uv),
        "return Texture2DSampleLevel(Sheet, SheetSampler, (Cell.xy + clamp(UV,0.011,0.989))/8.0, 0);")
    result.set_editor_property("output_type", u.CustomMaterialOutputType.CMOT_FLOAT4)
    for channels, prop in (("rgb", u.MaterialProperty.MP_EMISSIVE_COLOR), ("a", u.MaterialProperty.MP_OPACITY_MASK)):
        mask = lighting.node(mat, "ComponentMask", -160, 220 if channels == "a" else 0)
        for channel in "rgba":
            mask.set_editor_property(channel, channel in channels)
        if not lighting.M.connect_material_expressions(result, "", mask, ""):
            raise RuntimeError(channels)
        lighting.connect(mask, prop)
    lighting.finish(mat)
print("PW_GOBLIN imported")
