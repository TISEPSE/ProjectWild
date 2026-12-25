import argparse
import csv
import json
import math
import re
from pathlib import Path
from statistics import fmean


budget = 1000 / 120
columns = [
    "FrameTime", "GameThreadTime", "RenderThreadTime", "RHIThreadTime", "GPUTime",
    "PhysicalUsedMB", "LevelStreaming/NumLevelsLoading",
    "LevelStreaming/NumLevelsMakingVisible", "LevelStreaming/NumLevelsMakingInvisible",
    "LevelStreaming/NumLevelsPendingPurge",
    "View/PosX", "View/ForwardX", "GPUMem/LocalUsedMB",
]


def read_frames(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream)
        header = next(rows)
        indices = [header.index(name) for name in columns]
        events = header.index("EVENTS")
        for row in rows:
            if not row:
                continue
            if row[0] == "[HasHeaderRowAtEnd]" or (row[events] == "EVENTS" and row[indices[0]] == "FrameTime"):
                break
            values = [float(row[i]) for i in indices]
            if values[0] <= 0 or not all(math.isfinite(v) for v in values):
                raise ValueError(f"Invalid frame at line {rows.line_num}")
            yield (*values, row[events])


def summary(frames):
    times = sorted(frame[0] for frame in frames)
    memory = [frame[5] for frame in frames]
    return {
        "frames": len(times), "seconds": round(sum(times)/1000, 3),
        "fps": round(1000/fmean(times), 2),
        "gpu_ms": round(fmean(frame[4] for frame in frames), 3),
        "p99_ms": times[math.ceil(0.99*len(times))-1], "max_ms": times[-1],
        "over_budget": sum(t > budget for t in times),
        "over_16_67": sum(t > 1000/60 for t in times),
        "physical_mb_start_peak_end": [round(x, 1) for x in (memory[0], max(memory), memory[-1])],
        "gpu_local_mb_peak": round(max(frame[12] for frame in frames), 1),
    }


def frame_budget(frames):
    timings = {"game": 1, "render": 2, "rhi": 3, "gpu": 4}
    slow = [i for i, frame in enumerate(frames) if frame[0] > budget]
    spans = []
    for i in slow:
        if not spans or spans[-1][1] != i:
            spans.append((i, i + 1))
        else:
            spans[-1] = (spans[-1][0], i + 1)

    def describe(span):
        start, end = span
        rows = frames[start:end]
        nearby = frames[max(0, start - 1):end + 1]
        return {
            "first_index": start, "frames": end - start,
            "duration_ms": round(sum(row[0] for row in rows), 3),
            "peak_ms": round(max(row[0] for row in rows), 3),
            "nearby_peak_ms": {
                name: round(max(row[column] for row in nearby), 3)
                for name, column in timings.items()
            },
            "start_x_m": round(rows[0][10] / 100, 2),
            "end_x_m": round(rows[-1][10] / 100, 2),
        }

    def peak_time(span):
        return max(row[0] for row in frames[span[0]:span[1]])

    return {
        "over_percent": round(100 * len(slow) / len(frames), 4),
        "over_runs": len(spans),
        "longest_runs": [describe(span) for span in sorted(spans, key=lambda s: s[1] - s[0], reverse=True)[:5]],
        "worst_run": describe(max(spans, key=peak_time)) if spans else None,
        "same_row_over": {
            name: sum(frames[i][column] > budget for i in slow)
            for name, column in timings.items()
        },
    }


def check_forest_log(path, capture, laps):
    text = path.read_text(encoding="utf-8-sig")
    outputs = re.findall(r"LogCsvProfiler: Display: Capture Ended\. Writing CSV to file\s*:\s*([^\r\n]+)", text)
    if len(outputs) != 1 or outputs[0].strip().replace("\\", "/").split("/")[-1] != capture.name:
        raise ValueError("Forest log does not match the capture")
    for line in text.splitlines():
        if "L_Undergrowth_" in line and re.search(r"fail|error|unable|could not|couldn't|not found|missing", line, re.I):
            raise ValueError("Undergrowth streaming error in forest log")
    if not re.search(r"Test Completed\. Result=\{Success\}.*ProjectWild\.Forest\.Traverse", text):
        raise ValueError("Missing successful forest traversal")
    pattern = r"Forest cells loaded (\d+)/(\d+), visible batches (\d+), plants (\d+)"
    checks = [tuple(map(int, row)) for row in re.findall(pattern, text)]
    if len(checks) != 2 * laps + 1:
        raise ValueError("Missing or extra round-trip checkpoints")
    for index, row in enumerate(checks):
        loaded, total, batches, plants = row
        if total != 9 or loaded != 6 + index % 2 or not 0 < batches < plants or row != checks[index % 2]:
            raise ValueError(f"Inconsistent Amberwood checkpoint {index}: {row}")
    return {"checkpoints": len(checks), "entrance": checks[0], "mill": checks[1]}


def collection_scopes(path):
    phases = {
        "PyUtil::CollectGarbage": "python_ms",
        "FRealtimeGC_PerformReachabilityAnalysis": "reachability_ms",
        "GatherUnreachableObjects": "gather_ms",
    }
    scopes = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream)
        if not {"ThreadName", "TimerName", "StartTime", "EndTime", "Duration"}.issubset(rows.fieldnames or []):
            raise ValueError("Missing timing columns in Insights export")
        for row in rows:
            name = row["TimerName"]
            if row["ThreadName"] != "GameThread" or (name not in phases and name != "ConditionalCollectGarbage"):
                continue
            start = float(row["StartTime"])
            end = float(row["EndTime"])
            duration = float(row["Duration"])*1000
            if not all(math.isfinite(x) for x in (start, end, duration)) or end < start or duration < 0:
                raise ValueError(f"Invalid timing event at line {rows.line_num}")
            if name == "ConditionalCollectGarbage":
                scopes.append({"start_s": start, "end_s": end, "total_ms": round(duration, 3)})
            elif scopes and scopes[-1]["start_s"] <= start and end <= scopes[-1]["end_s"]:
                key = phases[name]
                scopes[-1][key] = round(scopes[-1].get(key, 0) + duration, 3)
    return [scope for scope in scopes if "reachability_ms" in scope]


def collection_intervals(frames):
    markers = re.compile(r"\bForestGC(Start|End)##(\d+(?:\.\d+)?)")
    pending = None
    intervals = []
    unmatched = 0
    for index, frame in enumerate(frames):
        for kind, stamp in markers.findall(frame[-1]):
            time = float(stamp)
            if kind == "Start":
                if pending is not None:
                    unmatched += 1
                pending = index, time
                continue
            if pending is None:
                unmatched += 1
                continue
            first, begin = pending
            pending = None
            if time < begin:
                raise ValueError("Non-monotonic collection markers")
            window = frames[max(0, first - 2):index + 3]
            intervals.append({
                "start_s": begin,
                "interval_s": round(begin - intervals[-1]["start_s"], 4) if intervals else None,
                "elapsed_ms": round(1000 * (time - begin), 3),
                "marker_frames": index - first + 1,
                "peak_frame_ms": max(row[0] for row in window),
                "peak_game_ms": max(row[1] for row in window),
                "over_budget": sum(row[0] > budget for row in window),
            })
    return {"intervals": intervals, "unmatched_markers": unmatched + int(pending is not None)}


def incomplete_route_message(frames, message="Unexpected order of route markers"):
    last_x = frames[-1][10]
    duration = 0.0
    for frame in reversed(frames):
        if abs(frame[10] - last_x) > 1:
            break
        duration += frame[0]
    if duration >= 1000:
        message += f". Final camera X stayed within 1 cm of {last_x / 100:.2f} m for {duration / 1000:.2f} s"
    return message


def analyze(path):
    frames = list(read_frames(path))
    if not frames or "csvprofile stop" not in frames[-1][-1].lower():
        raise ValueError("Missing complete csvprofile capture")
    turns, returns, gc, streaming = [], [], [], []
    for i, frame in enumerate(frames):
        events = frame[-1]
        if "ForestGCStart" in events or "ForestGCEnd" in events or re.search(r"\bGC##", events):
            gc.append(i)
        if "ForestMill" in events:
            turns.append(i)
        if "ForestReturn" in events:
            returns.append(i)
        if any(frame[6:9]):
            streaming.append(i)
    boundaries = [0, *returns, len(frames)]
    if (turns or returns) and (len(turns) != len(returns)+1 or any(not a < t < b for a, t, b in zip(boundaries, turns, boundaries[1:]))):
        raise ValueError(incomplete_route_message(frames))
    if turns and abs(frames[-1][10]) > 100:
        raise ValueError(incomplete_route_message(frames, "Missing final return to the entrance"))
    markers = {"gc": gc, "turn": turns+returns, "stream": streaming}
    windows = {key: {j for i in ids for j in range(max(0, i-2), min(len(frames), i+3))}
               for key, ids in markers.items()}
    windows["outside"] = set(range(len(frames))).difference(*windows.values())

    def peak(i):
        frame = frames[i]
        return [i, *[round(v, 2) for v in frame[:5]], [k for k, ids in windows.items() if i in ids],
                round(frame[10]/100, 2), "out" if frame[11] >= 0 else "back"]

    def compare_passes():
        if len(returns) < 1:
            return []
        elapsed = []
        time = 0.0
        for frame in frames:
            time += frame[0] / 1000
            elapsed.append(time)
        offset = elapsed[returns[0]]
        result = []
        for start, turn in zip(boundaries, turns):
            origin = elapsed[start] if start else 0
            indices = [i for i in range(start, turn) if 32 <= elapsed[i] - origin + offset < 35]
            if not indices:
                continue
            worst = max(indices, key=lambda i: frames[i][0])
            result.append({
                "time_s": round(elapsed[worst], 4),
                "peak": peak(worst),
                "frames": len(indices),
                "over_budget": sum(frames[i][0] > budget for i in indices),
                "near_stream": sum(i in windows["stream"] for i in indices),
                "near_gc": sum(i in windows["gc"] for i in indices),
                "same_position_max_ms": [
                    max((frames[j][0] for j in range(a, b)
                         if abs(frames[j][10] - frames[worst][10]) <= 100), default=None)
                    for a, b in zip(boundaries, turns)
                ]
            })
        return result

    def route_sections():
        sections = {}
        for lap, (start, end) in enumerate(zip(boundaries, boundaries[1:])):
            for index in range(start, end):
                frame = frames[index]
                metre = math.floor(frame[10] / 100)
                if metre not in sections:
                    sections[metre] = {leg: [[] for _ in boundaries[1:]] for leg in ("out", "back")}
                sections[metre]["out" if frame[11] >= 0 else "back"][lap].append(index)

        def measure(indices):
            slow = [i for i in indices if frames[i][0] > budget]
            return {
                "frames": len(indices),
                "over_budget": len(slow),
                "near_stream": sum(i in windows["stream"] for i in slow),
                "peak_ms": round(max(frames[i][0] for i in indices), 3) if indices else None,
            }

        return [
            {"x_start_m": metre, **{leg: [measure(ids) for ids in laps] for leg, laps in legs.items()}}
            for metre, legs in sorted(sections.items())
        ]

    def same_section():
        worst = max(frames, key=lambda frame: frame[0])
        for start, end in zip(boundaries, boundaries[1:]):
            nearby = [f[0] for f in frames[start:end] if abs(f[10]-worst[10]) <= 100 and f[11]*worst[11] > 0]
            yield max(nearby, default=None)

    arch = [frame for frame in frames if 1400 <= frame[10] < 1800]
    return {
        "file": path.name, "total": summary(frames),
        "frame_budget": frame_budget(frames),
        "first_frame_ms": frames[0][0],
        "after_first_frame": summary(frames[1:]) if len(frames) > 1 else None,
        "arch_x_14_18m": summary(arch) if arch else None,
        "collections": collection_intervals(frames),
        "laps": [summary(frames[a:b]) for a, b in zip(boundaries, boundaries[1:])],
        "after_first": summary(frames[returns[0]:]) if returns else None,
        "windows": {k: {"frames": len(ids), "over_budget": sum(frames[i][0] > budget for i in ids),
                        "over_16_67": sum(frames[i][0] > 1000/60 for i in ids)}
                    for k, ids in windows.items()},
        "pending_levels_peak": max(frame[9] for frame in frames),
        "route_sections_by_lap": route_sections(),
        "peak_fields": ["index", "frame_ms", "game_ms", "render_ms", "rhi_ms", "gpu_ms", "near", "x_m", "leg"],
        "worst_section_max_ms_by_lap": list(same_section()),
        "second_outbound_32_35s_by_lap": compare_passes(),
        "gc_peaks": [peak(max(range(max(0, i-2), min(len(frames), i+3)), key=lambda j: frames[j][0])) for i in gc],
        "slowest": [peak(i) for i in sorted(range(len(frames)), key=lambda j: -frames[j][0])[:8]],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--insights", type=Path, help="GameThread timing events CSV for a single capture")
    parser.add_argument("--forest-log", type=Path, help="Check Amberwood round-trip sectors against the Unreal log")
    args = parser.parse_args()
    if (args.insights or args.forest_log) and len(args.files) != 1:
        parser.error("Use one capture per log or Insights export")
    for file in args.files:
        try:
            result = analyze(file)
            if args.forest_log:
                result["forest"] = check_forest_log(args.forest_log, file, len(result["laps"]))
            if args.insights:
                result["trace_collections"] = collection_scopes(args.insights)
                if not result["trace_collections"]:
                    parser.error("No complete reachability analysis found in the trace export")
        except (OSError, ValueError) as error:
            parser.error(str(error))
        print(json.dumps(result, ensure_ascii=False))
