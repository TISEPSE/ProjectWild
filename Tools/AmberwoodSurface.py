import os
import bpy
import numpy as np


size = 1024
rng = np.random.default_rng(4097)
y, x = np.indices((size, size), dtype=np.float32) / size


def field(u, v, nx, ny):
    lattice = rng.random((ny, nx), dtype=np.float32) - 0.5
    px, py = u*nx, v*ny
    i, j = np.floor(px).astype(np.int32), np.floor(py).astype(np.int32)
    a, b = px-i, py-j
    i, j = i % nx, j % ny
    k, l = (i+1) % nx, (j+1) % ny
    low = lattice[j,i]*(1-a-b) + lattice[j,k]*a + lattice[l,i]*b
    high = lattice[l,k]*(a+b-1) + lattice[j,k]*(1-b) + lattice[l,i]*(1-a)
    return np.where(a+b < 1, low, high).astype(np.float32)


def strokes(layer, count, lengths, aspect, tilt, contrast):
    for _ in range(count):
        cx, cy = rng.integers(size, size=2)
        length = rng.uniform(*lengths)
        width = max(0.9, length*rng.uniform(*aspect))
        angle = rng.uniform(-tilt, tilt)
        ux, uy = np.cos(angle), np.sin(angle)
        dx = int(abs(ux)*length + abs(uy)*width + 1)
        dy = int(abs(uy)*length + abs(ux)*width + 1)
        yy, xx = np.ogrid[-dy:dy+1, -dx:dx+1]
        a = (ux*xx + uy*yy)/length
        b = (uy*xx - ux*yy)/width
        mask = np.clip((1-np.abs(a)*0.92-np.abs(b))*4,0,1)
        mask *= np.clip((0.93-np.abs(a))*9,0,1)
        layer[(yy+cy) % size, (xx+cx) % size] += mask*rng.uniform(-contrast,contrast)


def surface():
    warp = field(x,y,7,7)
    u = x + 0.065*warp + 0.013*field(x,y,37,33)
    v = y + 0.054*field(x,y,6,6)
    stone = 0.5+0.54*field(u,v,8,7)+0.4*field(u,v,18,22)+0.19*field(u,v,54,51)
    stone = 0.62*stone + 0.38*np.round(stone*8)/8
    strokes(stone, 2300, (3,24), (0.18,0.65), np.pi, 0.14)
    soil = 0.5+0.33*field(x,y,25,32)+0.27*field(x,y,86,103)+0.19*field(x,y,260,312)
    strokes(soil, 5200, (2,18), (0.17,0.51), 0.77, 0.24)
    strokes(soil, 13500, (1,5), (0.34,0.87), np.pi, 0.43)
    grain = x + 0.048*field(x,y,7,3) + 0.015*field(x,y,18,6) + 0.004*field(x,y,42,19)
    grain += 0.005*np.sin(2*np.pi*(3*y + 2*x))
    fiber = field(grain,y,29,6)
    ridges = (grain*17 + 0.33*fiber) % 1
    bark = 0.50+0.44*fiber + 0.29*field(grain,y,63,12) + 0.17*field(grain,y,135,20)
    bark += 0.16*np.clip(1-abs(ridges-0.19)*9,0,1)
    bark -= 0.33*np.clip(1-abs(ridges-0.08)*11,0,1)
    bark += 0.08*field(x,y,235,65)
    return np.clip(np.stack([stone, soil, bark, np.ones_like(soil)], axis=-1),0,1)


if __name__ == "__main__":
    image = bpy.data.images.new("T_Woodland", width=size, height=size, alpha=False)
    image.colorspace_settings.name = "Non-Color"
    image.pixels.foreach_set(surface().astype(np.float32).ravel())
    image.file_format = "TARGA_RAW"
    image.filepath_raw = os.path.abspath(os.path.join(os.path.dirname(__file__), "../Saved/T_Woodland.tga"))
    image.save()
    print("PW_SURFACE", image.filepath_raw)
