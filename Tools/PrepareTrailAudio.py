import hashlib
import math
import wave
from array import array
from pathlib import Path

root = Path(__file__).resolve().parents[1] / "Saved" / "FieldAudio"
output = root / "Clips"
rate = 48000
sources = {
    "0510": "346f52d1529a960a849d480aba5de9fb0819936aeb85238c58cdb90a504bdbb8",
    "0854": "cc34d25dda9c0cba1cb881bba0ab837e3cdb12d0aef1fcbeeb51705af7d0353d",
    "0905": "a7857cc17c02b24d24ed45e033da2876080caa4eac1f831f245c8398813c3e32",
}


def read(code, channels, start, duration):
    path = root / (code + ".wav")
    if hashlib.sha256(path.read_bytes()).hexdigest() != sources[code]:
        raise ValueError(path)
    with wave.open(str(path)) as stream:
        if stream.getparams()[:3] != (channels, 2, rate):
            raise ValueError(path)
        stream.setpos(start * rate)
        return array("h", stream.readframes(duration * rate))


def save(name, pcm, channels, target):
    rms = math.sqrt(sum(x * x for x in pcm) / len(pcm))
    gain = target / rms
    if channels == 1:
        samples = array("h", (round(27000 * math.tanh(x * gain / 27000)) for x in pcm))
    else:
        samples = array("h", (round(x * gain) for x in pcm))
    with wave.open(str(output / (name + ".wav")), "wb") as stream:
        stream.setparams((channels, 2, rate, 0, "NONE", "not compressed"))
        stream.writeframes(samples.tobytes())
    measured = math.sqrt(sum(x * x for x in samples) / len(samples))
    print(name, len(samples) / rate / channels, round(measured), max(map(abs, samples)))


def footsteps(code, name, starts):
    source = read(code, 1, 0, 10)
    for index, seconds in enumerate(starts):
        begin = round(seconds * rate)
        clip = source[begin:begin + 18240]
        for i, sample in enumerate(clip):
            clip[i] = round(sample * min(1, i / 480, (len(clip) - i - 1) / 4320))
        save(name + str(index + 1), clip, 1, 3000)


def forest():
    source = read("0905", 2, 6, 42)
    overlap = 4 * rate
    loop = source[2 * overlap:]
    for i in range(overlap):
        angle = math.pi * 0.5 * i / (overlap - 1)
        for channel in (0, 1):
            j = 2 * (i - overlap) + channel
            loop[j] = round(loop[j] * math.cos(angle) + source[2 * i + channel] * math.sin(angle))
    save("ForestEdge", loop, 2, 1050)


if __name__ == "__main__":
    output.mkdir(exist_ok=True)
    footsteps("0510", "Gravel", [0.24, 1.14, 3.92, 4.77, 6.62, 8.42])
    footsteps("0854", "Grass", [0.24, 1.31, 3.20, 5.00, 6.79, 7.72])
    forest()
