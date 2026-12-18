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

gradients = """
float2 dx = ddx(grid);
float2 dy = ddy(grid);
"""

pixel_grid = """
float2 rate = max(abs(dx)+abs(dy),0.0001);
float2 cell = floor(grid);
float2 shift = frac(grid)-0.5;
float2 samplePoint = cell + 0.5 + sign(shift)*0.5*saturate(1.0-(1.0-2.0*abs(shift))/rate);
float fade = 1.0-smoothstep(0.42,1.18,max(rate.x,rate.y));
float2 uvCell = lerp(grid,samplePoint,fade);
float3 patch = Texture2DSampleGrad(Pattern,PatternSampler,uvCell/48.0,dx/48.0,dy/48.0).rgb;
float2 fleckUV = uvCell.yx/13.0;
float2 chips = Texture2DSampleGrad(Pattern,PatternSampler,fleckUV,dx.yx/13.0,dy.yx/13.0).rg;
float patina = 0.65*patch.r+0.35*chips.r;
float grain = patch.g*0.52+chips.g*0.48;
float levels = saturate(0.49+(patina-0.5)*1.95+(grain-0.5)*1.25);
levels = lerp(levels,round(levels*5.0)*0.2,0.82*fade);
"""

trail = """
float2 p = Pos.xy*0.01;
float distanceToTrail = abs(p.y-2.8*sin(0.152*p.x)+1.4*sin(0.305*p.x));
float influence = (1-smoothstep(7.5,14.0,abs(p.x-15.0)))*(1-smoothstep(4.0,9.0,distanceToTrail));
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
float3 surface = lerp(soil,moss,smoothstep(1.23,1.86,edge));
return lerp(Original.rgb,surface,influence);
"""

stone = """
float3 n = abs(Surface);
float2 plane = n.z>max(n.x,n.y) ? Pos.xy : (n.x>n.y ? Pos.yz : Pos.xz);
float2 grid = plane*0.195;
""" + gradients + pixel_grid + """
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


def surface(name, texture, is_ground):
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
        inputs["Surface"] = lighting.node(mat, "PixelNormalWS", -1260, 270)
        glow = lighting.shader(mat, "Copper thread", {"Tint": tint, "Pos": pos}, gold, 520)
        lighting.connect(glow, P.MP_EMISSIVE_COLOR)
    lighting.connect(lighting.shader(mat, name, inputs, trail if is_ground else stone), P.MP_BASE_COLOR)
    roughness = lighting.node(mat, "Constant", -430, 330)
    roughness.set_editor_property("r", 0.94)
    lighting.connect(roughness, P.MP_ROUGHNESS)
    return lighting.finish(mat)


def shade(placed):
    label = "Arch_Shade"
    center = (14, forest.trail(14), 2)
    volume = placed.get(label)
    if not volume:
        volume = forest.spawn(u.PostProcessVolume, center)
        volume.set_actor_label(label)
        volume.set_folder_path("Amberwood/Light")
    volume.set_actor_scale3d(V(1, 1, 1))
    extent = volume.get_actor_bounds(False)[1]
    print("PW_ARCH Brush", extent)
    if min(extent.x, extent.y, extent.z) < 1:
        raise RuntimeError("Empty volume")
    volume.set_actor_scale3d(V(540/extent.x, 550/extent.y, 410/extent.z))
    volume.set_editor_property("unbound", False)
    volume.set_editor_property("blend_radius", 740.0)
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
        if name in ("SM_Valley", "SM_WayfarerArch"):
            if name in result:
                raise RuntimeError(name)
            result[name] = component
    if len(result) != 2:
        raise RuntimeError(str(result))
    return result


def apply(world):
    placed = actors(world)
    meshes = targets(world)
    shade(placed)
    texture = finish.surface_data()
    for key, name in [("SM_Valley", "M_ArchTrail"), ("SM_WayfarerArch", "M_ArchStone")]:
        mesh = meshes[key]
        mesh.modify()
        mesh.set_material(0, surface(name, texture, key == "SM_Valley"))
    location = (15.12, forest.trail(16)+2.57, forest.path_z(16)+1.97)
    lighting.local_light(placed, "Arch_Ember", u.PointLight, location, C(1, 0.324, 0.062, 1), 4.5, 365)
    lantern = placed["Lantern_7"].get_component_by_class(u.PointLightComponent)
    lantern.set_intensity(4.6)
    lantern.set_light_color(C(1, 0.32, 0.058, 1))
    placed["Sunbreak_1"].get_component_by_class(u.PointLightComponent).set_intensity(3.1)
    if not u.EditorLoadingAndSavingUtils.save_map(world, forest.target):
        raise RuntimeError(forest.target)


def check(world):
    placed = actors(world)
    meshes = targets(world)
    for key, name in [("SM_Valley", "M_ArchTrail"), ("SM_WayfarerArch", "M_ArchStone")]:
        mesh = meshes[key]
        if mesh.get_material(0).get_name() != name or mesh.get_collision_enabled() == u.CollisionEnabled.NO_COLLISION:
            raise RuntimeError(key)
    volume = placed["Arch_Shade"]
    if volume.get_editor_property("unbound") or volume.get_actor_bounds(False)[1].x < 500:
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
    if "-checkarch" not in u.SystemLibrary.get_command_line().lower():
        apply(level)
    check(level)
