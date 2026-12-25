import os
import sys
import unreal as u

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import BuildAmberwood as forest
import AmberwoodLight as lighting
import FinishAmberwood as finish

folder = finish.folder + "/Arch"
P = u.MaterialProperty
C = u.LinearColor
V = u.Vector

gradients = finish.gradients
pixel_grid = finish.pixel_grid

trail = """
float2 p = Pos.xy*0.01;
float distanceToTrail = abs(p.y-2.8*sin(0.152*p.x)+1.4*sin(0.305*p.x));
float influence = 1-smoothstep(4.0,9.0,distanceToTrail);
float2 grid = p*float2(13.0,15.0);
""" + gradients + """
[branch] if (influence <= 0.0) return Original.rgb;
""" + pixel_grid + """
float edge = distanceToTrail+0.60*(patina-0.5)+0.32*(grain-0.5);
float verge = smoothstep(0.54,1.82,edge);
float3 soil = lerp(float3(0.136,0.063,0.042),float3(0.461,0.235,0.093),levels);
soil = lerp(soil,Original.rgb,0.24);
soil *= lerp(1.12,0.54,verge);
float specks = smoothstep(0.62,0.76,grain)*fade;
soil += float3(0.16,0.106,0.047)*specks;
float3 moss = lerp(float3(0.021,0.046,0.029),float3(0.098,0.179,0.044),levels);
float vergeMask = max(smoothstep(1.23,1.86,edge),smoothstep(58.5,62.5,p.x+patina));
float3 surface = lerp(soil,moss,vergeMask);
float2 millRoots = (p-float2(71.3,1.82))*float2(0.39,0.49);
float shade = 1.0-smoothstep(0.26,1.58,dot(millRoots,millRoots)+0.26*(patina-0.5));
surface *= lerp(float3(1,1,1),float3(0.30,0.38,0.45),shade);
return lerp(Original.rgb,surface,influence);
"""

stone_plane = """
float3 n = abs(cross(ddx(Pos),ddy(Pos)));
float2 plane = n.z>max(n.x,n.y) ? Pos.xy : (n.x>n.y ? Pos.yz : Pos.xz);
float2 grid = plane*0.195;
""" + gradients

stone_detail = stone_plane + """
float rate = max(abs(dx.x)+abs(dy.x),abs(dx.y)+abs(dy.y));
float fade = 1.0-smoothstep(0.28,0.84,rate);
float2 cell = lerp(grid,floor(grid)+0.5,0.68*fade);
float3 mapData = Texture2DSampleGrad(Relief,ReliefSampler,cell/48.0,dx/48.0,dy/48.0).rgb;
float stoneMask = 1-max(step(Tint.r*1.12,Tint.g),step(Tint.g*1.32,Tint.r));
float2 slope = (mapData.rg-0.5)*0.46;
float3 offset = n.z>max(n.x,n.y) ? float3(slope,0) :
    (n.x>n.y ? float3(0,slope) : float3(slope.x,0,slope.y));
float row = frac((Pos.z-44.0)/52.0);
float block = step(44,Pos.z)*step(Pos.z,354)*step(abs(abs(Pos.y)-285),64);
float bottom = 1-smoothstep(0.0,0.095,row);
float top = smoothstep(0.88,0.965,row);
offset.z += block*0.17*(top-bottom);
float shade = 0.19*mapData.b + 0.16*block*max(bottom,top) + 0.12*(1-smoothstep(0,42,Pos.z));
return float4(offset*fade*stoneMask,1.0-saturate(shade)*stoneMask*fade);
"""

stone = stone_plane + pixel_grid + """
float h = Pos.z*0.01;
float3 slate = lerp(float3(0.037,0.048,0.072),float3(0.234,0.277,0.285),levels);
float3 tint = slate * (0.53+2.35*Tint.r);
float row = frac((h-0.44)/0.52);
float block = step(0.44,h)*step(h,3.3)*step(abs(abs(Pos.y)-285),64);
float crest = step(0.856,row)*block;
float foot = (1-step(0.105,row))*block;
tint *= 1.0 + crest*0.32 - foot*0.32;
float wet = 1.0-smoothstep(-0.2,1.25,h);
float stain = smoothstep(0.62,0.73,patina+0.09*(grain-0.5)+0.17*wet+0.075*crest);
float3 moss = lerp(float3(0.031,0.066,0.028),float3(0.125,0.236,0.047),levels);
tint = lerp(tint,moss,stain*0.85);
float ornament = max(step(Tint.r*1.12,Tint.g),step(Tint.g*1.32,Tint.r));
return lerp(tint,Tint.rgb*(0.66+0.55*levels),ornament);
"""

gold = """
float border = smoothstep(0.53,0.66,Tint.r)*smoothstep(0.38,0.50,Tint.g);
float diamond = step(193.0,Pos.z)*step(Pos.z,300.0);
return border*(0.24+diamond*1.48)*float3(1.0,0.373,0.054);
"""


mill = """
float2 grid = float2(atan2(Pos.y,-Pos.x+0.001)*53.47606, Pos.z/5.5);
""" + gradients + pixel_grid + """
float h = Pos.z*0.01;
float2 block = floor(uvCell);
float ashlar = step(0.78,Tint.g/max(Tint.r,0.001))*step(h,0.81);
float plaster = step(0.38,Tint.r)*step(0.65,Tint.g/max(Tint.r,0.001))*step(0.83,h)*step(h,10.15)*step(-350.0,Pos.x);
float2 masonry = float2(block.x+6.0*floor(block.y/6.0), block.y);
float2 course = frac(masonry/float2(12,6));
float split = step(course.y,0.01)+step(course.x,0.01);
float rim = step(0.82,course.y)*step(0.05,course.x);
float3 slate = lerp(float3(0.046,0.061,0.081),float3(0.262,0.295,0.306),levels);
slate *= 1.0+fade*(0.26*rim-0.42*saturate(split));
slate = lerp(slate,float3(0.065,0.126,0.033),smoothstep(0.52,0.71,patina-0.24*h));
float weather = saturate((1.85-h)*0.72+0.6*(patina-0.54));
float3 lime = Tint.rgb*lerp(float3(0.84,0.85,0.85),float3(1.12,1.09,1.02),levels);
lime *= lerp(1.0,float3(0.49,0.56,0.61),weather);
float band = step(87.0,block.y)*step(block.y,96.0);
float2 diamond = abs(float2(frac((block.x+0.5)/14.0)*14.0-7.0,block.y-91.5));
float inlay = step(abs(diamond.x+diamond.y-3.0),0.51);
float brass = saturate(inlay+step(4.0,diamond.y));
float3 ribbon = lerp(float3(0.31,0.044,0.019),float3(0.91,0.52,0.142),brass);
lime = lerp(lime,ribbon*(0.77+levels*0.37),band*fade);
float grainTint = 0.63+0.42*levels+0.42*patch.b;
float3 finish = lerp(Tint.rgb*grainTint,lime,plaster);
return lerp(finish,slate,ashlar);
"""

wayside = """
float3 n = abs(Surface);
float2 plane = n.z>max(n.x,n.y) ? Pos.xy : (n.x>n.y ? Pos.yz : Pos.xz);
float2 grid = plane*0.25;
""" + gradients + pixel_grid + """
float fiber = smoothstep(0.28,0.69,patch.b);
return Tint.rgb*float3(1.13,1.04,0.91)*(0.50+0.55*levels+0.44*fiber);
"""

window_glow = """
float glass = smoothstep(0.74,0.85,Tint.r)*smoothstep(0.29,0.38,Tint.g)*(1-smoothstep(0.14,0.2,Tint.b));
float window = step(300.0,Pos.z)*step(Pos.z,470.0);
float height = saturate((Pos.z-327.0)/118.0);
float3 amber = lerp(float3(1.84,0.76,0.12),float3(0.78,0.204,0.018),height);
float2 facing = Pos.xy/max(length(Pos.xy),1.0);
float panel = cos(6.0*atan2(facing.y,facing.x+0.0001));
float bounce = saturate((panel-0.16)*1.2)*saturate(1.0-abs(Pos.z-374.0)/138.0);
return window*glass*amber + bounce*bounce*float3(0.15,0.041,0.006);
"""

lantern_glow = """
float glass = smoothstep(0.77,0.9,Tint.r)*smoothstep(0.22,0.35,Tint.g)*(1-smoothstep(0.16,0.25,Tint.b));
float wave = 0.985 + 0.035*sin(Clock*2.7 + Pos.x*0.005) + 0.02*sin(Clock*4.3);
return glass*wave*float3(1.18,0.41,0.046);
"""

surfaces = {
    "SM_Valley": ("M_ArchTrail", trail, None),
    "SM_WayfarerArch": ("M_ArchStone", stone, gold),
    "SM_Windmill": ("M_MillHouse", mill, window_glow),
    "SM_Wayside": ("M_TrailTimber", wayside, lantern_glow)
}


def relief_texture():
    path = folder + "/T_ArchRelief"
    if not forest.lib.does_asset_exist(path):
        source = os.path.abspath(os.path.join(os.path.dirname(__file__), "../Saved/T_ArchRelief.tga"))
        if not os.path.isfile(source):
            raise RuntimeError("Run Tools/ArchRelief.py first")
        task = u.AssetImportTask()
        task.set_editor_property("filename", source)
        task.set_editor_property("destination_path", folder)
        task.set_editor_property("automated", True)
        task.set_editor_property("factory", u.TextureFactory())
        forest.tools.import_asset_tasks([task])
        if not task.get_objects():
            raise RuntimeError(path)
        texture = task.get_objects()[0]
        texture.set_editor_property("compression_settings", u.TextureCompressionSettings.TC_MASKS)
        texture.set_editor_property("srgb", False)
        lighting.save(texture)
    return u.load_asset(path)


def stone_relief(mat, pos, tint, texture):
    pattern = lighting.node(mat, "TextureObject", -1260, 850)
    pattern.set_editor_property("texture", texture)
    pattern.set_editor_property("sampler_type", u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    packed = lighting.shader(mat, "Stone relief", {"Relief": pattern, "Pos": pos, "Tint": tint}, stone_detail, 900)
    packed.set_editor_property("output_type", u.CustomMaterialOutputType.CMOT_FLOAT4)
    offset = lighting.node(mat, "ComponentMask", -210, 840)
    ao = lighting.node(mat, "ComponentMask", -210, 1100)
    for mask, channels in [(offset, "rgb"), (ao, "a")]:
        for channel in "rgba":
            mask.set_editor_property(channel, channel in channels)
        if not lighting.M.connect_material_expressions(packed, "", mask, ""):
            raise RuntimeError("Stone relief mask")
    tangent = lighting.node(mat, "Transform", 0, 840)
    tangent.set_editor_property("transform_source_type", u.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL)
    tangent.set_editor_property("transform_type", u.MaterialVectorCoordTransform.TRANSFORM_TANGENT)
    if not lighting.M.connect_material_expressions(offset, "", tangent, ""):
        raise RuntimeError("Stone tangent transform")
    normal = lighting.shader(mat, "Stone normal", {"Slope": tangent}, "return normalize(float3(Slope.xy,1.0));", 720)
    lighting.connect(normal, P.MP_NORMAL)
    lighting.connect(ao, P.MP_AMBIENT_OCCLUSION)


def surface(name, texture, code, emission):
    is_ground = code == trail
    relief = relief_texture() if code == stone else None
    mat = lighting.material(name, directory=folder)
    pattern = lighting.node(mat, "TextureObject", -1260, 0)
    pattern.set_editor_property("texture", texture)
    pattern.set_editor_property("sampler_type", u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    pos = lighting.node(mat, "WorldPosition" if is_ground else "LocalPosition", -1260, -270)
    tint = lighting.node(mat, "VertexColor", -1260, -520)
    inputs = {"Pattern": pattern, "Pos": pos, "Tint": tint}
    if is_ground:
        original = lighting.shader(mat, "Woodland", inputs, finish.floor_code, -480)
        original.set_editor_property("material_expression_editor_x", -820)
        inputs = {"Pattern": pattern, "Pos": pos, "Original": original}
    else:
        if code == stone:
            stone_relief(mat, pos, tint, relief)
        elif code != mill:
            inputs["Surface"] = lighting.node(mat, "PixelNormalWS", -1260, 270)
        emit_inputs = {"Tint": tint, "Pos": pos}
        if code == wayside:
            emit_inputs["Clock"] = lighting.node(mat, "Time", -1260, 550)
        glow = lighting.shader(mat, "Amber light", emit_inputs, emission, 520)
        lighting.connect(glow, P.MP_EMISSIVE_COLOR)
    lighting.connect(lighting.shader(mat, name, inputs, code), P.MP_BASE_COLOR)
    roughness = lighting.node(mat, "Constant", -430, 330)
    roughness.set_editor_property("r", 0.94)
    lighting.connect(roughness, P.MP_ROUGHNESS)
    return lighting.finish(mat)


def shade(placed):
    label = "Arch_Shade"
    center = (19, 0, 3)
    volume = placed.get(label)
    if not volume:
        volume = forest.spawn(u.PostProcessVolume, center)
        volume.set_actor_label(label)
        volume.set_folder_path("Amberwood/Light")
    volume.set_actor_location(V(*(100*v for v in center)), False, True)
    volume.set_actor_scale3d(V(1, 1, 1))
    extent = volume.get_actor_bounds(False)[1]
    print("PW_ARCH Brush", extent)
    if min(extent.x, extent.y, extent.z) < 1:
        raise RuntimeError("Empty volume")
    volume.set_actor_scale3d(V(1930/extent.x, 820/extent.y, 550/extent.z))
    volume.set_editor_property("unbound", False)
    volume.set_editor_property("blend_radius", 1460.0)
    volume.set_editor_property("priority", 5.0)
    settings = volume.get_editor_property("settings")
    for key, value in {
        "auto_exposure_bias": -1.72,
        "color_gain_shadows": u.Vector4(0.68, 0.91, 1.07, 0.92),
        "color_gain_midtones": u.Vector4(0.90, 0.98, 1.06, 1.0),
        "color_saturation": u.Vector4(1, 1, 1, 1.05)
    }.items():
        settings.set_editor_property("override_" + key, True)
        settings.set_editor_property(key, value)
    volume.set_editor_property("settings", settings)


def actors(world):
    return {a.get_actor_label(): a for a in u.GameplayStatics.get_all_actors_of_class(world, u.Actor)}


def targets(world):
    result = {}
    for actor in u.GameplayStatics.get_all_actors_of_class(world, u.StaticMeshActor):
        component = actor.static_mesh_component
        name = component.static_mesh.get_name() if component.static_mesh else ""
        if name in surfaces:
            if name in result:
                raise RuntimeError(name)
            result[name] = component
    if result.keys() != surfaces.keys():
        raise RuntimeError(str(result))
    return result


def apply(world):
    placed = actors(world)
    meshes = targets(world)
    shade(placed)
    texture = finish.surface_data()
    for key, (name, code, emission) in surfaces.items():
        mesh = meshes[key]
        if mesh.get_material(0).get_name() == name and key == "SM_WayfarerArch":
            continue
        mesh.modify()
        mesh.set_material(0, surface(name, texture, code, emission))
    location = (15.12, forest.trail(16)+2.57, forest.path_z(16)+1.97)
    lighting.local_light(placed, "Arch_Ember", u.PointLight, location, C(1, 0.324, 0.062, 1), 4.5, 365)
    for x, intensity in [(7, 4.6), (27, 4.4), (37, 4.2), (57, 5.2)]:
        lantern = placed["Lantern_" + str(x)].get_component_by_class(u.PointLightComponent)
        lantern.set_intensity(intensity)
        lantern.set_light_color(C(1, 0.32, 0.058, 1))
    placed["Sunbreak_1"].get_component_by_class(u.PointLightComponent).set_intensity(3.1)
    if not u.EditorLoadingAndSavingUtils.save_map(world, forest.target):
        raise RuntimeError(forest.target)


def check(world):
    placed = actors(world)
    meshes = targets(world)
    for key, (name, _, _) in surfaces.items():
        mesh = meshes[key]
        if mesh.get_material(0).get_name() != name or mesh.get_collision_enabled() == u.CollisionEnabled.NO_COLLISION:
            raise RuntimeError(key)
    volume = placed["Arch_Shade"]
    center, extent = volume.get_actor_bounds(False)
    if volume.get_editor_property("unbound") or abs(center.x-1900) > 2 or abs(extent.x-1930) > 2:
        raise RuntimeError("Local shade")
    lamp = placed["Arch_Ember"].get_component_by_class(u.PointLightComponent)
    if lamp.get_editor_property("cast_shadows") or lamp.get_editor_property("max_draw_distance") > 1800:
        raise RuntimeError("Local light")
    lighting.check(world)
    print("PW_ARCH Verified")


if __name__ == "__main__":
    level = u.EditorLoadingAndSavingUtils.load_map(forest.target)
    if not level:
        raise RuntimeError(forest.target)
    if "-stonerelief" in u.SystemLibrary.get_command_line().lower():
        surface("M_ArchStone", finish.surface_data(), stone, gold)
    elif "-checkarch" not in u.SystemLibrary.get_command_line().lower():
        apply(level)
    check(level)
