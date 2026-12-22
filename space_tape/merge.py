"""Attach Hydra speakers onto Whisper cues.

For each Whisper cue [start, end, text], pick the Hydra region that covers
the midpoint. That is the whole diarizer: you are reading who X thought was
unmuted, not guessing voices.
"""

from __future__ import annotations

from bisect import bisect_left


def attach_speakers(cues: list[dict], regions: list[dict]) -> list[dict]:
    out: list[dict] = []
    ends = [region["end"] for region in regions]
    for cue in cues:
        start = float(cue.get("start") or 0)
        end = float(cue.get("end") or start)
        mid = (start + end) / 2
        # Look up each cue independently. A later region may follow a gap.
        j = bisect_left(ends, mid)
        speaker = "unknown"
        if j < len(regions) and regions[j]["start"] <= mid:
            speaker = regions[j]["speaker"]
        if speaker in ("silence", None, ""):
            speaker = "unknown"
        out.append({**cue, "start": start, "end": end, "speaker": speaker})
    return out
