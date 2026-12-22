"""Attach Hydra speakers onto Whisper cues.

For each Whisper cue [start, end, text], pick the Hydra region that covers
the midpoint. That is the whole diarizer: you are reading who X thought was
unmuted, not guessing voices.
"""

from __future__ import annotations

from bisect import bisect_left


def attach_speakers(cues: list[dict], regions: list[dict]) -> list[dict]:
    out: list[dict] = []
    # A clock jump can leave Hydra regions reversed or overlapping.
    ordered = all(r["start"] <= r["end"] for r in regions) and all(
        left["end"] <= right["start"] for left, right in zip(regions, regions[1:])
    )
    ends = [region["end"] for region in regions] if ordered else []
    for cue in cues:
        start = float(cue.get("start") or 0)
        end = float(cue.get("end") or start)
        mid = (start + end) / 2
        # Preserve the first covering region, including on shared boundaries.
        if ordered:
            j = bisect_left(ends, mid)
            match = regions[j] if j < len(regions) and regions[j]["start"] <= mid else None
        else:
            match = next((r for r in regions if r["start"] <= mid <= r["end"]), None)
        speaker = match["speaker"] if match else "unknown"
        if speaker in ("silence", None, ""):
            speaker = "unknown"
        out.append({**cue, "start": start, "end": end, "speaker": speaker})
    return out
