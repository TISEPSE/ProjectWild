import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import fmean, median

from AnalyzeForest import read_frames, summary


def settings(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.reader(stream):
            if row and row[0] == "[HasHeaderRowAtEnd]":
                break
        else:
            raise ValueError(f"{path.name}: missing capture metadata")
    values = dict(zip(row[::2], row[1::2]))
    keys = ("engineversion", "config", "cpu", "gpu", "gpudriver", "rhiname", "shaderplatform",
            "systemresolution.resx", "systemresolution.resy", "vsyncenabled", "raytracing")
    result = {key: values[f"[{key}]"] for key in keys}
    flags = values["[commandline]"].lower().split()
    if "-usefixedtimestep" in flags or "-profileforest" not in flags:
        raise ValueError(f"{path.name}: expected a real-time forest profile")
    result["flags"] = [flag for flag in ("-forestpad", "-nosound", "-disablepython") if flag in flags]
    return result, "-noscreenmessages" in flags


def sample(path):
    config, quiet = settings(path)
    frames = list(read_frames(path))
    if not frames or "csvprofile stop" not in frames[-1][-1].lower():
        raise ValueError(f"{path.name}: truncated run")
    groups = defaultdict(list)
    lap = 0
    returning = False
    for frame in frames:
        if "ForestMill" in frame[-1]:
            if returning:
                raise ValueError(f"{path.name}: missing return")
            returning = True
        if "ForestReturn" in frame[-1]:
            if not returning:
                raise ValueError(f"{path.name}: missing mill")
            returning = False
            lap += 1
        metre = math.floor(frame[10] / 100)
        if 1 <= metre < 55 and frame[4] > 0:
            groups[lap, returning, metre].append(frame[4])
    expected = {(i, leg, x) for i in range(lap + 1) for leg in (False, True) for x in range(1, 55)}
    if not returning or frames[-1][10] > 100 or set(groups) != expected:
        raise ValueError(f"{path.name}: incomplete path")
    return config, quiet, summary(frames), {key: median(group) for key, group in groups.items()}


def compare(reference, candidate):
    first, quiet_a, a, left = sample(reference)
    second, quiet_b, b, right = sample(candidate)
    differences = [key for key in first if first[key] != second[key]]
    if differences or left.keys() != right.keys():
        raise ValueError("Incompatible runs: " + (", ".join(differences) or "lap count"))
    delta = {key: right[key] - left[key] for key in left}
    return {
        "files": [reference.name, candidate.name],
        "no_screen_messages": [quiet_a, quiet_b],
        "totals": [a, b],
        "matched_sections": len(delta),
        "gpu_mean_delta_ms": round(fmean(delta.values()), 4),
        "gpu_median_delta_ms": round(median(delta.values()), 4),
        "gpu_slower_sections": sum(value > 0 for value in delta.values()),
        "gpu_delta_ms_by_leg": {
            name: round(fmean(v for (_, leg, _), v in delta.items() if leg == returning), 4)
            for name, returning in (("out", False), ("back", True))
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("reference", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(compare(args.reference, args.candidate), indent=2))
    except (OSError, KeyError, ValueError) as error:
        parser.error(str(error))
