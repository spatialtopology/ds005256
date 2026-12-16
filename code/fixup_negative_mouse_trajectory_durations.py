#!/usr/bin/env python3
"""Interim fix of negative durations of *_mouse_trajectory events

See https://github.com/spatialtopology/spacetop-prep/issues/133 for the
analysis.  Negative durations have no meaning and originate from two bugs in
spacetop_prep/events/extract_trajectory_{faces,narratives,shortvideos}.m:

A. Participant clicked without moving the mouse, and the mouse moved only
   after the click (during post-response recording).  The search for the
   first movement scanned the whole recording, so motion onset > RT.
   There was no mouse trajectory before the response -> duration is set to
   n/a (https://github.com/spatialtopology/spacetop-prep/pull/114 would make
   both onset and duration n/a for narratives).  The (meaningless) onset is
   kept, since rows with onset n/a are grouped together by HED validation,
   leading to TAG_EXPRESSION_REPEATED errors when there are multiple of them
   in a file (that is also why rows with onset n/a were removed in 8a2400befb).

B. No response, mouse moved at a single sample: last movement (RT_adj) was
   computed as (l-1)/60 but first movement (motion onset) as l/60, giving
   duration of exactly -1/60.  Duration is set to 0, and onset to the end of
   the rating event (rating onset + duration == RT_adj).

Case B is identified as duration == -0.017 in task-faces/shortvideo with the
preceding rating duration being imputed (a multiple of 1/60 s), the rest is
case A.  Only rows with negative durations are modified; files are
rewritten preserving all other content verbatim.

Usage: fixup_negative_mouse_trajectory_durations.py FILE...
"""
import re
import sys
from collections import Counter

# trajectory trial_type -> trial_type of the rating event it belongs to
RATING_OF = {
    "rating_mouse_trajectory": "rating",
    "feeling_mouse_trajectory": "rating_feeling",
    "expectation_mouse_trajectory": "rating_expectation",
}


def is_frame_multiple(v, tol=0.06):
    """Whether value in seconds (rounded to ms) is a whole number of 1/60 s frames"""
    frames = v * 60
    return abs(frames - round(frames)) < tol


def fmt(v):
    return f"{round(v, 3):g}"


counts = Counter()
for fname in sys.argv[1:]:
    task = re.search(r"_task-([a-zA-Z0-9]+)_", fname).group(1)
    with open(fname) as f:
        lines = f.read().split("\n")
    header = lines[0].split("\t")
    i_onset, i_dur, i_tt = (header.index(c) for c in ("onset", "duration", "trial_type"))
    last_rating = {}  # rating trial_type -> (onset, duration) of last seen row
    changed = False
    for i, line in enumerate(lines[1:], 1):
        if not line:
            continue
        row = line.split("\t")
        tt = row[i_tt]
        if tt in RATING_OF.values():
            last_rating[tt] = (row[i_onset], row[i_dur])
            continue
        if tt not in RATING_OF:
            continue
        try:
            dur = float(row[i_dur])
        except ValueError:
            continue
        if dur >= 0:
            continue
        r_onset, r_dur = (float(x) for x in last_rating[RATING_OF[tt]])
        if (task in ("faces", "shortvideo") and abs(dur + 1 / 60) < 0.001
                and is_frame_multiple(r_dur)):
            case = "B"
            row[i_onset], row[i_dur] = fmt(r_onset + r_dur), "0"
        else:
            case = "A"
            row[i_dur] = "n/a"
        counts[(task, tt, case)] += 1
        lines[i] = "\t".join(row)
        changed = True
    if changed:
        with open(fname, "w") as f:
            f.write("\n".join(lines))

for k, n in sorted(counts.items()):
    print(*k, n)
