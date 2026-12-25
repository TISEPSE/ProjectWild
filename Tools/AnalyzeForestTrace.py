import argparse
import csv
import json
import re
from bisect import bisect_left
from collections import defaultdict
from pathlib import Path
from statistics import median

from AnalyzeForest import budget


def compare_waits(frames, spans):
    groups = {"within_budget": [], "over_budget": []}
    ordered = sorted(spans)
    index = 0
    for ms, left, right in frames:
        while index < len(ordered) and ordered[index][1] <= left:
            index += 1
        last = index
        longest = 0
        while last < len(ordered) and ordered[last][0] < right:
            start, end = ordered[last]
            longest = max(longest, 1000 * (min(right, end) - max(left, start)))
            last += 1
        groups["over_budget" if ms > budget else "within_budget"].append(longest)
    return {key: {"frames": len(values), "at_least_4ms": sum(v >= 4 for v in values),
                  "median_ms": round(median(values), 4) if values else None}
            for key, values in groups.items()}


def peak_overlaps(events, left, right):
    overlaps = {}
    for name, spans in events.items():
        if name.startswith("AutomationTest "):
            continue
        overlap = max((min(right, end) - max(left, start) for start, end in spans
                       if start < right and end > left), default=0)
        if overlap >= 0.0001:
            overlaps[name] = round(1000 * overlap, 4)
    return dict(sorted(overlaps.items(), key=lambda item: -item[1]))


def read_trace(path):
    events = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream)
        if next(rows, []) != ["ThreadName", "TimerName", "StartTime", "EndTime", "Duration", "Depth"]:
            raise ValueError("Unexpected Insights export columns")
        for thread, name, begin, finish, _, _ in rows:
            if thread in ("Game Frames", "Rendering Frames") or thread.startswith("GPU"):
                continue
            if name in ("SceneRender", "RenderTranslucency") and not thread.startswith("RenderThread"):
                continue
            start = float(begin)
            end = float(finish)
            if end == float("inf"):
                continue
            if not 0 <= start <= end < float("inf"):
                raise ValueError(f"Invalid event at line {rows.line_num}")
            events[name].append((start, end))
    return events


def analyze_trace(path, log, window_start=32, window_end=35):
    text = log.read_text(encoding="utf-8-sig")
    match = re.search(r"Forest endpoint .*?time ([0-9.]+) s", text)
    if not match or not re.search(r"Test Completed\. Result=\{Success\}.*ProjectWild\.Forest\.Traverse", text):
        raise ValueError("Missing successful traversal")
    duration = float(match[1])
    if not 0 <= window_start < window_end <= duration:
        raise ValueError(f"Window must be inside the traversal (0 to {duration} s)")
    events = read_trace(path)
    (marker, _), = events["AutomationTest ProjectWild.Forest.Traverse"]
    ticks = sorted(a for a, _ in events["FEngineLoop_UpdateTimeAndHandleMaxTickRate"])
    start = bisect_left(ticks, marker)
    if start == len(ticks) or ticks[-1] < ticks[start] + duration:
        raise ValueError("Incomplete frame timeline")
    origin = ticks[start]
    frames = [(1000 * (b - a), a, b) for a, b in zip(ticks[start:], ticks[start+1:])
              if b <= origin + duration]
    window = [row for row in frames if window_start <= row[2] - origin < window_end]
    if not window:
        raise ValueError("No complete frame ends in this window")
    peak, left, right = max(window)
    slow = [b for ms, _, b in frames if ms > budget]
    changes = [(a, b) for name in ("AddToWorld", "RemoveFromWorld", "UWorld::AddToWorld", "UWorld::RemoveFromWorld")
               for a, b in events[name] if origin <= a < origin + duration]
    if not changes:
        raise ValueError("No streaming events")

    def interval(name):
        spans = events[name]
        costs = [1000 * (b-a) for a, b in spans if window_start <= a-origin < window_end]
        overlap = [1000 * (min(right, b) - max(left, a)) for a, b in spans if a < right and b > left]
        return {
            "median_ms": round(median(costs), 4) if costs else None,
            "max_ms": round(max(costs), 4) if costs else None,
            "longest_overlap_ms": round(max(overlap, default=0), 4),
        }

    occlusion = "GPUBound_WaitingForGPUForOcclusionQueries_SeeGPUTrack"
    if not events[occlusion]:
        raise ValueError("Missing GPU occlusion waits")
    timers = [
        "Sync_RenderingThread", "SceneRender", "WaitForVisibilityTasks",
        occlusion, "RenderTranslucency",
        "UpdateCoreCsvStats_BeginFrame", "UpdateCoreCsvStats_EndFrame",
    ]
    return {
        "trace": path.name, "start_s": origin, "frames": len(frames),
        "fps": round(len(frames) / (frames[-1][2] - origin), 2),
        "over_budget": len(slow), "max_ms": round(max(frames)[0], 4),
        "sector_events": len(changes),
        "over_budget_near_sector": sum(any(a-1/60 <= t <= b+1/60 for a, b in changes) for t in slow),
        "slowest_frames": [{"end_s": round(b-origin, 5), "ms": round(ms, 4),
                            "overlap_ms": peak_overlaps(events, a, b)}
                           for ms, a, b in sorted(frames, reverse=True)[:5]],
        "window_s": [window_start, window_end],
        "window_sector_s_ms": sorted((round(a-origin, 4), round(1000*(b-a), 4))
                                     for a, b in changes if window_start <= a-origin < window_end),
        "window_frames": len(window),
        "window_over_budget": sum(ms > budget for ms, _, _ in window),
        "peak_s": round(right-origin, 5), "peak_ms": round(peak, 4),
        "occlusion_waits": compare_waits(frames, events[occlusion]),
        "window_timers": {name: interval(name) for name in timers},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("events", type=Path)
    parser.add_argument("log", type=Path)
    parser.add_argument("--window", nargs=2, type=float, default=(32, 35), metavar=("START", "END"))
    args = parser.parse_args()
    try:
        print(json.dumps(analyze_trace(args.events, args.log, *args.window), indent=2))
    except ValueError as error:
        parser.error(str(error))
