import os
import random
import sys
from math import floor, pi
import unreal as u

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import BuildAmberwood as f
import AmberwoodLight as lighting
import StreamAmberwood as streaming

folder = f.art + "/Finish"
P = u.MaterialProperty


def surface_data():
    path = folder + "/T_Woodland"
    if not f.lib.does_asset_exist(path) or "-reimportwoodland" in u.SystemLibrary.get_command_line().lower():
        source = os.path.abspath(os.path.join(os.path.dirname(__file__), "../Saved/T_Woodland.tga"))
        if not os.path.isfile(source):
            raise RuntimeError("Run AmberwoodSurface.py in Blender first")
        task = u.AssetImportTask()
        task.set_editor_property("filename", source)
        task.set_editor_property("destination_path", folder)
        task.set_editor_property("automated", True)
        task.set_editor_property("replace_existing", True)
        task.set_editor_property("factory", u.TextureFactory())
        f.tools.import_asset_tasks([task])
        if not task.get_objects():
            raise RuntimeError(source)
        texture = task.get_objects()[0]
        texture.set_editor_property("compression_settings", u.TextureCompressionSettings.TC_MASKS)
        texture.set_editor_property("srgb", False)
        lighting.save(texture)
    return u.load_asset(path)


floor_code = """
float2 p = Pos.xy*0.01;
float3 broad = Texture2DSample(Pattern, PatternSampler, p*0.143).rgb;
float2 uv = float2(0.82*p.x+0.57*p.y,0.82*p.y-0.57*p.x);
float3 fine = Texture2DSample(Pattern, PatternSampler, uv*0.472).rgb;
float2 n = broad.rg - 0.5;
float2 grit = fine.rg - 0.5;
float track = abs(p.y-2.8*sin(0.152*p.x)+1.4*sin(0.305*p.x));
float rim = track + 0.43*n.x + 0.22*grit.y;
float edge = smoothstep(0.78,1.98,rim);
float earth = 1-smoothstep(1.38,1.96,rim-0.18*sin(0.86*p.x)-0.11*cos(1.72*p.x));
float worn = 1-smoothstep(0.12,0.57,abs(track-0.53+0.29*n.x));
float3 clay = lerp(float3(0.35,0.173,0.073),float3(0.52,0.305,0.143),saturate(0.21+0.45*worn+0.65*n.x));
clay = lerp(clay,float3(0.176,0.081,0.033),edge*0.84);
float3 meadow = lerp(Tint.rgb*0.78,float3(0.149,0.245,0.042),saturate(0.37+n.x+0.32*grit.x));
float3 paint = lerp(meadow,clay,earth);
float fleck = smoothstep(0.18,0.35,abs(grit.y))*sign(grit.y);
float variation = 1 + 0.55*n.x + 0.51*n.y + 0.38*grit.x + 0.72*grit.y + 0.16*fleck;
return paint * clamp(variation,0.47,1.43);
"""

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

rock_code = """
float3 n = abs(Surface);
float2 plane = n.z > max(n.x,n.y) ? World.xy : (n.x > n.y ? World.yz : World.xz);
float2 grid = plane*0.19;
""" + gradients + pixel_grid + """
float cover = smoothstep(0.52,0.68,Pos.z*0.006 + 0.53*(patina-0.28) + 0.68*(Tint.g-Tint.r));
cover = lerp(cover,round(cover*4)*0.25,0.8*fade);
float3 slate = lerp(float3(0.093,0.112,0.126),float3(0.34,0.33,0.264),levels);
float3 moss = lerp(float3(0.054,0.105,0.015),float3(0.255,0.37,0.054),levels);
float accent = 1.0 + fade*(0.17*step(0.72,chips.g)-0.23*step(chips.g,0.26));
float3 color = lerp(slate,moss,cover)*accent*lerp(0.52,1.12,saturate((Pos.z+3)*0.012));
float roughness = lerp(0.69 + 0.17 * levels, 0.96, cover);
float grazing = 1.0 - saturate(dot(Surface, ToEye));
float backlight = smoothstep(0.0, 0.62, dot(-ToEye, ToSun));
float sunward = smoothstep(0.05, 0.58, dot(Surface, ToSun));
float rim = grazing * grazing * backlight * sunward * (1.0 - cover);
color *= 1.0 + float3(0.24, 0.19, 0.12) * (rim * fade);
roughness -= 0.20 * rim;
return float4(color, lerp(0.93, roughness, fade));
"""

bark_code = """
float2 grid = float2(Pos.x*0.18+Pos.y*0.13,Pos.z*0.17);
""" + gradients + pixel_grid + """
float2 streakUV = float2(uvCell.x+0.32*patch.r,uvCell.y*0.29);
float fiber = Texture2DSampleGrad(Pattern,PatternSampler,streakUV/24,dx*float2(1,0.29)/24,dy*float2(1,0.29)/24).b;
float groove = lerp(fiber,round(fiber*5)*0.2,0.9*fade);
float3 wood = Tint.rgb*float3(1.22,1.12,0.93)*(0.35+0.89*groove+0.4*levels);
float moss = smoothstep(0.54,0.8,patina*1.14+0.27*levels-Pos.z*0.0024);
float3 patinaColor = float3(0.099,0.164,0.029)*(0.44+levels);
float3 color = lerp(wood,patinaColor,moss*0.88)*(0.77+0.27*saturate(Pos.z*0.0045));
float roughness = lerp(0.94 - 0.16 * saturate(groove), 0.96, moss);
return float4(color, lerp(0.93, roughness, fade));
"""

crown_code = """
float2 grid = float2(Pos.x+Pos.z*0.55,Pos.y+Pos.z*0.72)*0.095;
""" + gradients + pixel_grid + """
return Tint.rgb*(0.69+0.62*levels)*float3(1.0+0.08*(levels-0.5),1,1);
"""


def finish_material(texture, name, code, world=False):
    mat = lighting.material(name, directory=folder)
    pattern = lighting.node(mat, "TextureObject", -890, 210)
    pattern.set_editor_property("texture", texture)
    pattern.set_editor_property("sampler_type", u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    coords = lighting.node(mat, "WorldPosition" if world else "LocalPosition", -890, -50)
    inputs = {"Pattern": pattern, "Pos": coords, "Tint": lighting.node(mat, "VertexColor", -890, -290)}
    if code == rock_code:
        inputs["Surface"] = lighting.node(mat, "PixelNormalWS", -890, 510)
        inputs["World"] = lighting.node(mat, "WorldPosition", -890, 730)
        inputs["ToEye"] = lighting.node(mat, "CameraVectorWS", -890, 950)
        inputs["ToSun"] = lighting.node(mat, "SkyAtmosphereLightDirection", -890, 1170)
    surface = lighting.shader(mat, name, inputs, code)
    if code in (rock_code, bark_code):
        surface.set_editor_property("output_type", u.CustomMaterialOutputType.CMOT_FLOAT4)
        color = lighting.node(mat, "ComponentMask", -200, 0)
        rough = lighting.node(mat, "ComponentMask", -200, 270)
        for mask, channels in [(color, "rgb"), (rough, "a")]:
            for channel in "rgba":
                mask.set_editor_property(channel, channel in channels)
            if not lighting.M.connect_material_expressions(surface, "", mask, ""):
                raise RuntimeError(name)
    else:
        color = surface
        rough = lighting.node(mat, "Constant", -450, 323)
        rough.set_editor_property("r", 0.93)
    lighting.connect(color, P.MP_BASE_COLOR)
    lighting.connect(rough, P.MP_ROUGHNESS)
    return lighting.finish(mat)


def canopy_material(texture):
    mat = lighting.material("M_OakCrown", directory=folder)
    mat.set_editor_property("shading_model", u.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
    tint = lighting.node(mat, "VertexColor", -830, -170)
    pattern = lighting.node(mat, "TextureObject", -890, 210)
    pattern.set_editor_property("texture", texture)
    pattern.set_editor_property("sampler_type", u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    inputs = {"Pattern": pattern, "Pos": lighting.node(mat, "LocalPosition", -890, 0), "Tint": tint}
    leaves = lighting.shader(mat, "Oak leaves", inputs, crown_code, 300)
    lighting.connect(leaves, P.MP_BASE_COLOR)
    transmission = lighting.shader(mat, "Leaf transmission", {"Leaves": leaves},
                                   "return saturate(Leaves * float3(0.42,0.32,0.15));", 550)
    lighting.connect(transmission, P.MP_SUBSURFACE_COLOR)
    lighting.connect(lighting.shader(mat, "Skylight through foliage", {"Tint": tint},
                                     "return Tint.rgb * float3(0.061,0.069,0.035);"), P.MP_EMISSIVE_COLOR)
    rough = lighting.node(mat, "Constant", -430, 250)
    rough.set_editor_property("r", 0.96)
    lighting.connect(rough, P.MP_ROUGHNESS)
    return lighting.finish(mat)


def asset(name):
    mesh = u.load_asset(f.art + "/SM_" + name)
    if not mesh:
        raise RuntimeError(name)
    return mesh


def trail_height(vertices, x, y):
    row = floor((x+12)*2)
    column = floor((y-f.trail(x))/0.46+56)
    for i in [row, row-1, row+1]:
        for j in [column, column-1, column+1]:
            k = i*113+j
            a, c = vertices[k], vertices[k+114]
            for b in (vertices[k+113], vertices[k+1]):
                dx, dy = 100*x-a.x, 100*y-a.y
                bx, by = b.x-a.x, b.y-a.y
                cx, cy = c.x-a.x, c.y-a.y
                area = bx*cy-cx*by
                s, t = (dx*cy-dy*cx)/area, (dy*bx-dx*by)/area
                if min(s, t, 1-s-t) >= -0.00001:
                    return (a.z+s*(b.z-a.z)+t*(c.z-a.z))/100
    raise RuntimeError("Outside trail " + str((x, y)))


def meadow_sprig(mesh, p, a, height):
    stem = (0.079, 0.21, 0.045)
    mid = f.add(p, f.radial(0.055, a, height*0.58))
    top = f.add(p, f.radial(0.132, a, height))
    mesh.tube([p, mid, top], [0.009, 0.006, 0.004], stem, 3, False)
    for i in range(5):
        origin = f.mix(p, mid, 0.32+i*0.16)
        f.broad_leaf(mesh, origin, a+i*2.4, 0.142, 0.046, 0.061, 0.14, stem, 1)
    for i in range(3):
        angle = a+i*2.4
        bud = f.mix(mid, top, 0.46+i*0.27)
        for j in range(5):
            f.leaf(mesh, bud, angle+j*2*pi/5, 0.024, 0.048, 0.032, (0.29, 0.245, 0.66))
        f.leaf(mesh, bud, angle, 0.012, 0.014, 0.044, (0.94, 0.65, 0.17))


def trail_details(terrain):
    mesh = f.Mesh()
    rng = random.Random(574)
    pick = rng.uniform
    random.seed(418)

    def ground(x, y, offset=0):
        return (x, y, trail_height(terrain.v, x, y)+offset)

    for i in range(223):
        x = pick(-6, 65)
        side = rng.choice([-1, 1])
        y = f.trail(x)+side*(f.width(x)-1.51*rng.random()**2)
        for j in range(rng.randint(2, 5)):
            px, py = x+pick(-0.31, 0.31), y+pick(-0.17, 0.17)
            a = pick(0, 2*pi)
            r = pick(0.038, 0.117)*(1 if j == 0 else 0.61)
            if (i+j)%3 == 0:
                color = rng.choice([f.roof, (0.59, 0.27, 0.024), (0.27, 0.26, 0.048), f.timber])
                p = ground(px, py, 0.003)
                end = f.add(p, f.radial(2*r, a))
                rise = ground(*end[:2], 0.005)[2]-p[2]
                f.broad_leaf(mesh, p, a, 2*r, 0.65*r, rise, pick(-0.16, 0.16), color, 0)
            else:
                tint = f.mix((0.115, 0.104, 0.092), (0.38, 0.29, 0.19), rng.random())
                p = ground(px, py, -r*0.12)
                ring = len(mesh.v)
                for k in range(5):
                    mesh.point(f.add(p, f.radial(r*pick(0.65, 1.17), a+2*pi*k/5, -r*0.13)), f.mul(tint, 0.53))
                peak = mesh.point(f.add(p, f.radial(r*0.28, a, r*0.66)), f.mul(tint, 1.25))
                for k in range(5):
                    mesh.tri(ring+k, ring+(k+1)%5, peak)
        if i%6 == 0:
            y = f.trail(x)+side*pick(1.37, 1.99)
            p = ground(x, y, 0.009)
            q = ground(x+0.19, y+0.04, 0.012)
            mesh.tube([p, q, ground(x+0.39, y+0.16)], [0.019, 0.014, 0.006], f.wood, 4)
            mesh.tube([q, ground(x+0.32, y-0.045)], [0.011, 0.005], f.wood, 4)
        if i%5 == 0:
            y = f.trail(x)+side*pick(1.89, 2.45)
            for j in range(rng.randint(3, 6)):
                p = ground(x+pick(-0.27, 0.27), y+pick(-0.14, 0.14), -0.036)
                meadow_sprig(mesh, p, pick(0, 2*pi), pick(0.27, 0.58))
    return mesh


def check_trees():
    subsystem = u.get_default_object(u.StaticMeshEditorSubsystem)
    for index in range(4):
        mesh = asset("Oak" + str(index))
        sizes = list(subsystem.get_lod_screen_sizes(mesh))
        collision_lod = mesh.get_editor_property("lod_for_collision")
        flags = [[subsystem.is_section_collision_enabled(mesh, lod, section) for section in range(2)] for lod in range(3)]
        print("PW_TREE", index, sizes, collision_lod, flags)
        if subsystem.get_lod_count(mesh) != 3:
            raise RuntimeError(mesh.get_name())
        for lod in range(3):
            if mesh.get_num_sections(lod) != 2:
                raise RuntimeError(mesh.get_name())
        if collision_lod != 0 or flags[collision_lod] != [True, False]:
            raise RuntimeError(mesh.get_name() + " collision")


def check_canopy():
    mat = u.load_asset(folder + "/M_OakCrown")
    if mat.get_editor_property("shading_model") != u.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE:
        raise RuntimeError("Crown shading")
    if mat.get_editor_property("blend_mode") != u.BlendMode.BLEND_OPAQUE:
        raise RuntimeError("Crown opacity")
    for prop in ("two_sided", "dithered_lod_transition"):
        if not mat.get_editor_property(prop):
            raise RuntimeError(prop)
    for index in range(4):
        if asset("Oak" + str(index)).get_material(1) != mat:
            raise RuntimeError("Crown section")
    check_trees()
    print("PW_CANOPY Ready")


def check_rock():
    mat = u.load_asset(folder + "/M_Lichen")
    if not mat or asset("MossStone").get_material(0) != mat:
        raise RuntimeError("Rock material")
    if mat.get_editor_property("blend_mode") != u.BlendMode.BLEND_OPAQUE:
        raise RuntimeError("Rock opacity")
    for prop in (P.MP_BASE_COLOR, P.MP_ROUGHNESS):
        if not lighting.M.get_material_property_input_node(mat, prop):
            raise RuntimeError(str(prop))
    if lighting.M.get_material_property_input_node(mat, P.MP_EMISSIVE_COLOR):
        raise RuntimeError("Emissive rock")
    print("PW_ROCK Ready")


def surfaces():
    texture = surface_data()
    bark = finish_material(texture, "M_OakBark", bark_code)
    if "-roughnessonly" in u.SystemLibrary.get_command_line().lower():
        finish_material(texture, "M_Lichen", rock_code)
        check_trees()
        print("PW_ROUGHNESS Ready")
        return
    leaves = canopy_material(texture)
    if "-woodlandonly" in u.SystemLibrary.get_command_line().lower():
        finish_material(texture, "M_Lichen", rock_code)
        check_trees()
        print("PW_WOODLAND", "Ready")
        return
    for name, material in [("Valley", finish_material(texture, "M_ForestFloor", floor_code, True)),
                           ("MossStone", finish_material(texture, "M_Lichen", rock_code))]:
        mesh = asset(name)
        mesh.set_material(0, material)
        lighting.save(mesh)
    if "-materialsonly" in u.SystemLibrary.get_command_line().lower():
        check_trees()
        print("PW_SURFACES", "Materials")
        return
    random.seed(8721)
    terrain = f.valley(True)
    trees = [f.oak(i, True) for i in range(4)]
    for index, (trunk, crown) in enumerate(trees):
        trunk.save("Oak" + str(index), True, foliage=crown, materials=[bark, leaves])
    streaming.oak_levels()
    check_trees()
    trail_details(terrain).save("TrailDetails", materials=[f.material()])
    print("PW_SURFACES", "Ready")


if __name__ == "__main__":
    args = u.SystemLibrary.get_command_line().lower()
    if "-checkrock" in args:
        check_rock()
    elif "-rockonly" in args:
        finish_material(surface_data(), "M_Lichen", rock_code)
        check_rock()
    elif "-checkcanopy" in args:
        check_canopy()
    elif "-canopyonly" in args:
        canopy_material(surface_data())
        check_canopy()
    elif "-checktrees" in args:
        check_trees()
    else:
        surfaces()
