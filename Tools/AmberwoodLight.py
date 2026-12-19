import os
import random
import sys
import unreal as u
from math import cos, sin, radians

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import BuildAmberwood as forest

V = u.Vector
C = u.LinearColor
M = u.MaterialEditingLibrary
P = u.MaterialProperty
assets = u.EditorAssetLibrary
folder = forest.art + "/Atmosphere"


def save(asset):
    if not assets.save_loaded_asset(asset, False):
        raise RuntimeError(asset.get_name())


def material(name, domain=None, additive=False, directory=None):
    directory = directory or folder
    path = directory + "/" + name
    if assets.does_asset_exist(path):
        mat = u.load_asset(path)
        M.delete_all_material_expressions(mat)
    else:
        mat = forest.tools.create_asset(name, directory, u.Material, u.MaterialFactoryNew())
    if domain:
        mat.set_editor_property("material_domain", domain)
    else:
        mat.set_editor_property("two_sided", True)
        if name in ("M_OakBark", "M_OakCrown"):
            mat.set_editor_property("dithered_lod_transition", True)
    if additive:
        mat.set_editor_property("blend_mode", u.BlendMode.BLEND_ADDITIVE)
        mat.set_editor_property("shading_model", u.MaterialShadingModel.MSM_UNLIT)
    return mat


def node(mat, kind, x, y):
    return M.create_material_expression(mat, getattr(u, "MaterialExpression" + kind), x, y)


def connect(source, prop):
    if not M.connect_material_property(source, "", prop):
        raise RuntimeError(str(prop))


def shader(mat, label, inputs, code, y=0, scalar=False):
    expr = node(mat, "Custom", -430, y)
    bindings = []
    for key in inputs:
        binding = u.CustomInput()
        binding.set_editor_property("input_name", key)
        bindings.append(binding)
    expr.set_editor_property("description", label)
    expr.set_editor_property("output_type", u.CustomMaterialOutputType.CMOT_FLOAT1 if scalar else u.CustomMaterialOutputType.CMOT_FLOAT3)
    expr.set_editor_property("inputs", bindings)
    expr.set_editor_property("code", code)
    for key, source in inputs.items():
        if not M.connect_material_expressions(source, "", expr, key):
            raise RuntimeError(key)
    return expr


def finish(mat):
    M.recompile_material(mat)
    save(mat)
    return mat


def sun_filter():
    mat = material("M_Sunbreak", u.MaterialDomain.MD_LIGHT_FUNCTION)
    inputs = {"Coords": node(mat, "TextureCoordinate", -850, 0), "Clock": node(mat, "Time", -850, 200)}
    mask = shader(mat, "Sun through leaves", inputs, """
float2 p = Coords * 6.2831853;
float2 sway = 0.023 * sin(Clock * float2(0.71,0.93) + p.yx);
float2 q = p + sway + 0.075 * sin(p.yx*3 + p);
float a = sin(4*q.x + 2*q.y) + sin(5*q.y - 3*q.x);
float b = sin(11*q.x + 7*q.y) * sin(9*q.y - q.x);
float c = sin(17*q.y - 12*q.x + a) * cos(15*q.x + 2*q.y + b);
return 0.055 + 0.69 * smoothstep(-0.82,1.14,a*0.6+b+c*0.42);
""", scalar=True)
    connect(mask, P.MP_EMISSIVE_COLOR)
    return finish(mat)


def vegetation(shrub=False, fern=False):
    mat = material("M_Fern" if fern else "M_Hazel" if shrub else "M_MeadowBreeze")
    mat.set_editor_property("used_with_instanced_static_meshes", True)
    tint = node(mat, "VertexColor", -880, -400)
    connect(tint, P.MP_BASE_COLOR)
    bounce = "float3(0.125,0.127,0.085)" if shrub else "float3(0.042,0.043,0.022)"
    fill = shader(mat, "Leaf bounce", {"Tint": tint}, "return Tint.rgb * " + bounce + ";", -400)
    connect(fill, P.MP_EMISSIVE_COLOR)
    rough = node(mat, "Constant", -440, -205)
    rough.set_editor_property("r", 0.94 if shrub else 0.87)
    connect(rough, P.MP_ROUGHNESS)
    pivot = node(mat, "TransformPosition", -860, 0)
    pivot.set_editor_property("transform_source_type", u.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_INSTANCE)
    pivot.set_editor_property("transform_type", u.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD)
    if not M.connect_material_expressions(node(mat, "Constant3Vector", -1280, 0), "", pivot, ""):
        raise RuntimeError("Missing plant pivot")
    inputs = {"Pivot": pivot, "Pos": node(mat, "WorldPosition", -860, 405),
              "Fade": node(mat, "PerInstanceFadeAmount", -860, 220),
              "Seed": node(mat, "PerInstanceRandom", -860, 810)}
    mat.set_editor_property("dithered_lod_transition", shrub or fern)
    transition = """
float keep = smoothstep(0.035 + Seed*0.10, 0.86 + Seed*0.14, Fade);
"""
    if shrub:
        sink = shader(mat, "Distant shrub", inputs, transition + """
return (Pivot-Pos)*(1-keep);
""")
        connect(sink, P.MP_WORLD_POSITION_OFFSET)
        return finish(mat)
    if fern:
        mat.set_editor_property("blend_mode", u.BlendMode.BLEND_MASKED)
        mat.set_editor_property("dither_opacity_mask", True)
        mask = shader(mat, "Fern distance", {key: inputs.pop(key) for key in ("Fade", "Seed")},
                      transition + "return keep;", 510, True)
        connect(mask, P.MP_OPACITY_MASK)
        transition = "float keep = 1.0;\n"
    inputs["Clock"] = node(mat, "Time", -860, 630)
    sway = shader(mat, "Sheltered breeze", inputs, transition + """
float2 p = Pos.xy * 0.01;
float height = saturate((Pos.z-Pivot.z) * 0.021);
float wave = sin(dot(p,float2(1.05,0.63)) - Clock*1.56);
float gust = sin(dot(p,float2(0.31,-0.48)) - Clock*0.72);
float bend = height*height * (1.7*wave + 1.15*gust + 0.53*sin(3.9*p.y-Clock*2.35));
return (Pivot-Pos)*(1-keep) + keep*float3(0.84*bend,0.62*bend,-0.032*bend*bend);
""")
    connect(sway, P.MP_WORLD_POSITION_OFFSET)
    return finish(mat)


def lanterns():
    mat = material("M_AmberGlass")
    tint = node(mat, "VertexColor", -860, -350)
    connect(tint, P.MP_BASE_COLOR)
    inputs = {"Tint": tint, "Pos": node(mat, "WorldPosition", -860, 0), "Clock": node(mat, "Time", -860, 230),
              "Pivot": node(mat, "ActorPositionWS", -860, 430)}
    glow = shader(mat, "Warm glass", inputs, """
float glass = smoothstep(0.77,0.9,Tint.r) * smoothstep(0.22,0.35,Tint.g) * (1-smoothstep(0.16,0.25,Tint.b));
float wave = 0.985 + 0.035*sin(Clock*2.7 + Pos.x*0.005) + 0.02*sin(Clock*4.3);
return glass * step(Pos.z-Pivot.z,750.0) * wave * float3(0.82,0.34,0.046);
""")
    connect(glow, P.MP_EMISSIVE_COLOR)
    return finish(mat)


def pollen_material():
    mat = material("M_SunlitPollen", additive=True)
    seed = node(mat, "VertexColor", -1000, -250)
    uv = node(mat, "TextureCoordinate", -1000, -65)
    clock = node(mat, "Time", -1000, 115)
    inputs = {"Seed": seed, "Coords": uv, "Clock": clock,
              "Pos": node(mat, "WorldPosition", -1000, 320),
              "Eye": node(mat, "CameraPositionWS", -1000, 555)}
    drift = shader(mat, "Drift in the clearing", inputs, """
float2 corner = 2*Coords-1;
float3 center = Pos - float3(0,corner*2);
float phase = Seed.r * 6.28318 + center.x*0.003;
float t = Clock * (0.36 + 0.29*Seed.g);
float3 drift = float3(34*sin(t+phase), 47*cos(0.77*t+phase), 27*sin(1.25*t+phase));
float3 ray = normalize(Eye-center-drift);
float3 side = normalize(float3(ray.y,-ray.x,0.0001));
float3 vertical = cross(side,ray);
float size = 0.9+1.27*Seed.b;
return drift + (side*corner.x + vertical*corner.y)*size - float3(0,corner*2);
""", 175)
    connect(drift, P.MP_WORLD_POSITION_OFFSET)
    light = shader(mat, "Soft pollen", {"Seed": seed, "Coords": uv, "Clock": clock,
                                         "Pivot": node(mat, "ActorPositionWS", -1350, -265),
                                         "Range": node(mat, "PixelDepth", -1000, -470)}, """
float2 p = Coords*2-1;
float d = dot(p,p);
float falloff = saturate(1-d);
float core = falloff*falloff*(0.14+0.86*exp2(-9*d));
float fade = smoothstep(120,285,Range)*(1-smoothstep(1000,1750,Range));
float glint = 0.51 + 0.38*sin(Clock*(0.53+0.85*Seed.g)+6.28318*Seed.r+0.006*Pivot.x);
return float3(0.94,0.61,0.2) * core * fade * glint;
""", -310)
    connect(light, P.MP_EMISSIVE_COLOR)
    return finish(mat)


def pollen_mesh(mat):
    path = folder + "/SM_Pollen"
    if assets.does_asset_exist(path):
        return u.load_asset(path)
    rng = random.Random(871)
    vertices, colors, uv, faces = [], [], [], []
    for i in range(25):
        x, y, z = rng.uniform(-155,155), rng.uniform(-200,200), rng.uniform(-102,165)
        color = C(rng.random(), rng.random(), rng.random(), 1)
        start = len(vertices)
        for a,b in [(0,0), (1,0), (1,1), (0,1)]:
            vertices.append(V(x, y + 4*a - 2, z + 4*b - 2))
            colors.append(color)
            uv.append(u.Vector2D(a,b))
        faces.extend([u.IntVector(start, start+1, start+2), u.IntVector(start, start+2, start+3)])
    buf = u.GeometryScriptSimpleMeshBuffers()
    buf.set_editor_property("vertices", vertices)
    buf.set_editor_property("vertex_colors", colors)
    buf.set_editor_property("uv0", uv)
    buf.set_editor_property("triangles", faces)
    dm = u.DynamicMesh()
    dm.append_buffers_to_mesh(buf, material_id=0)
    dm.set_per_face_normals()
    options = u.GeometryScriptCreateNewStaticMeshAssetOptions()
    options.enable_collision = False
    mesh, result = u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, path, options)
    if not mesh:
        raise RuntimeError(str(result))
    mesh.set_material(0, mat)
    save(mesh)
    return mesh


def pollen(placed):
    mesh = pollen_mesh(pollen_material())
    for i, (x, offset, _) in enumerate(breaks):
        name = "Pollen_" + str(i)
        y = forest.trail(x) + offset
        location = (x + 0.87, y + 0.55, forest.ground(x, y) + 1.85)
        actor = placed.get(name)
        if not actor:
            actor = forest.place(mesh, location, solid=False, shadow=False)
            actor.set_actor_label(name)
            actor.set_folder_path("Amberwood/Light")
        else:
            actor.set_actor_location(V(*(100*v for v in location)), False, True)
        comp = actor.static_mesh_component
        comp.set_editor_property("bounds_scale", 1.5)
        comp.set_editor_property("ld_max_draw_distance", 2100.0)


def component(world, cls, kind):
    return u.GameplayStatics.get_actor_of_class(world, cls).get_component_by_class(kind)


def daylight(world):
    sun = component(world, u.DirectionalLight, u.DirectionalLightComponent)
    sun.get_owner().set_actor_rotation(u.Rotator(pitch=-52, yaw=-145), False)
    sun.set_light_color(C(1, 0.755, 0.49, 1))
    sun.set_intensity(5.15)
    sky = component(world, u.SkyLight, u.SkyLightComponent)
    sky.set_editor_property("real_time_capture", False)
    sky.set_intensity(1.38)
    sky.set_light_color(C(0.96, 0.94, 0.94, 1))
    fog = component(world, u.ExponentialHeightFog, u.ExponentialHeightFogComponent)
    fog.set_editor_property("fog_density", 0.061)
    fog.set_editor_property("fog_height_falloff", 0.12)
    fog.set_editor_property("fog_inscattering_luminance", C(0.152, 0.143, 0.116, 1))
    fog.set_editor_property("start_distance", 360.0)
    pp = u.GameplayStatics.get_actor_of_class(world, u.PostProcessVolume)
    settings = pp.get_editor_property("settings")
    values = {"auto_exposure_bias": -1.16, "auto_exposure_speed_up": 1.6,
              "auto_exposure_speed_down": 1.05, "bloom_intensity": 0.25,
              "vignette_intensity": 0.23, "color_contrast": u.Vector4(1, 1, 1, 1.025),
              "color_saturation": u.Vector4(1, 1, 1, 0.92)}
    for key, value in values.items():
        settings.set_editor_property("override_" + key, True)
        settings.set_editor_property(key, value)
    pp.set_editor_property("settings", settings)


def local_light(placed, name, cls, location, color, strength, radius, pitch=0, yaw=0):
    actor = placed.get(name)
    if not actor:
        actor = forest.spawn(cls, location, pitch, yaw)
        actor.set_actor_label(name)
        actor.set_folder_path("Amberwood/Light")
    light = actor.get_component_by_class(u.PointLightComponent)
    light.set_mobility(u.ComponentMobility.MOVABLE)
    actor.set_actor_location_and_rotation(V(*(100*v for v in location)), u.Rotator(pitch=pitch, yaw=yaw), False, True)
    light.set_cast_shadows(False)
    light.set_editor_property("use_inverse_squared_falloff", False)
    light.set_editor_property("light_falloff_exponent", 2.0)
    light.set_editor_property("attenuation_radius", radius)
    light.set_editor_property("max_draw_distance", 3450 if pitch else 1750)
    light.set_editor_property("max_distance_fade_range", 630 if pitch else 415)
    light.set_light_color(color)
    light.set_intensity(strength)
    return light


breaks = [(4.1, -0.75, 4.7), (10.3, 0.85, 5.3), (16.3, -1.2, 4.1),
          (23.5, 0.53, 5.6), (29.4, -1.1, 4.8), (36.2, 0.65, 4.2), (45.2, -0.6, 3.4)]


def pools(placed):
    mask = sun_filter()
    angle = radians(35)
    for i, (x, offset, power) in enumerate(breaks):
        y = forest.trail(x) + offset
        location = (x + 3.45*cos(angle), y + 3.45*sin(angle), forest.ground(x, y) + 4.42)
        light = local_light(placed, "Sunbreak_" + str(i), u.SpotLight, location, C(1, 0.72, 0.36, 1), power, 1020, -52, -145)
        light.set_editor_property("inner_cone_angle", 11.5)
        light.set_editor_property("outer_cone_angle", 29.0)
        light.set_editor_property("light_function_material", mask)
    for x, side in [(7,-1), (27,1), (37,-1), (57,-1)]:
        y = forest.trail(x) + 2.23*side
        location = (x, y - 0.76*side, forest.ground(x, y) + 1.89)
        local_light(placed, "Lantern_" + str(x), u.PointLight, location, C(1, 0.395, 0.085, 1), 1.45, 277)


def check(world):
    actors = u.GameplayStatics.get_all_actors_of_class(world, u.Actor)
    for prefix, total in [("Pollen_", len(breaks)), ("Sunbreak_", len(breaks)), ("Lantern_", 4)]:
        group = [a for a in actors if a.get_actor_label().startswith(prefix)]
        if len(group) != total:
            raise RuntimeError(prefix + " count " + str(len(group)))
        for actor in group:
            if prefix == "Pollen_":
                comp = actor.static_mesh_component
                if comp.get_collision_enabled() != u.CollisionEnabled.NO_COLLISION or comp.get_editor_property("cast_shadow"):
                    raise RuntimeError(actor.get_actor_label())
            else:
                light = actor.get_component_by_class(u.PointLightComponent)
                if light.get_editor_property("cast_shadows") or light.get_editor_property("max_draw_distance") <= 0:
                    raise RuntimeError(actor.get_actor_label())
                if prefix == "Sunbreak_" and not light.get_editor_property("light_function_material"):
                    raise RuntimeError(actor.get_actor_label())
    print("PW_CHECK", "Light and pollen settings verified")


def apply(world):
    placed = {a.get_actor_label(): a for a in u.GameplayStatics.get_all_actors_of_class(world, u.Actor)}
    daylight(world)
    pools(placed)
    pollen(placed)
    breeze = vegetation()
    if assets.does_asset_exist(folder + "/M_Hazel"):
        vegetation(True)
    glass = lanterns()
    count = 0
    for actor in u.GameplayStatics.get_all_actors_of_class(world, u.StaticMeshActor):
        mesh = actor.static_mesh_component
        if mesh.static_mesh.get_name().startswith(("SM_WildGrass", "SM_Fern")):
            mesh.set_material(0, breeze)
            count += 1
        elif mesh.static_mesh.get_name() in ("SM_Wayside", "SM_Windmill"):
            mesh.set_material(0, glass)
    print("PW_BREEZE", count, "individual plants")


if __name__ == "__main__":
    level = u.EditorLoadingAndSavingUtils.load_map(forest.target)
    if not level:
        raise RuntimeError(forest.target)
    if "-checkamberwood" in u.SystemLibrary.get_command_line().lower():
        check(level)
    else:
        apply(level)
        check(level)
        if not u.EditorLoadingAndSavingUtils.save_map(level, forest.target):
            raise RuntimeError(forest.target)
        print("PW_SAVED", forest.target)
