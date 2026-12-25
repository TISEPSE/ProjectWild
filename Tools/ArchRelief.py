from pathlib import Path
from struct import pack


def build():
    folder = Path(__file__).resolve().parents[1] / "Saved"
    source = (folder / "T_Woodland.tga").read_bytes()
    if source[:18] != pack("<BBB9xHHBB", 0, 0, 2, 1024, 1024, 24, 0):
        raise ValueError("Expected the raw TGA produced by AmberwoodSurface.py")
    size = 64
    heights = []
    for y in range(size):
        for x in range(size):
            samples = [source[20 + 3 * ((1023 - 16*y - j)*1024 + 16*x + i)]
                       for i in range(16) for j in range(16)]
            heights.append(sum(samples) / (255 * len(samples)))

    def height(x, y):
        return heights[(y % size)*size + x % size]

    def channel(value):
        return round(255 * min(1, max(0, value)))

    data = bytearray(pack("<BBB9xHHBB", 0, 0, 2, size, size, 24, 0))
    for y in reversed(range(size)):
        for x in range(size):
            l, r = height(x-1, y), height(x+1, y)
            t, b = height(x, y-1), height(x, y+1)
            cavity = max(0, (l + r + t + b) / 4 - height(x, y))
            data.extend((channel(cavity * 5), channel(0.5 + t - b), channel(0.5 + l - r)))
    (folder / "T_ArchRelief.tga").write_bytes(data)


if __name__ == "__main__":
    build()
