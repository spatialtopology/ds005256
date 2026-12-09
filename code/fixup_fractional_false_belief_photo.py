#!/usr/bin/env python3
"""Describe false_belief/false_photo levels of `value` in task-fractional_events.json

Companion to renaming falsebelief/falsephoto -> false_belief/false_photo in
task-fractional (tomsaxe) _events.tsv files, harmonizing with the dominant
'_'-delimited codewords across the dataset.  Also fixes the (truncated and
outdated) description of `duration` which referred to non-existing
rating_falsebelief/rating_falsephoto trial types.
"""
import json
import sys

fname = sys.argv[1] if len(sys.argv) > 1 else "task-fractional_events.json"

with open(fname) as f:
    d = json.load(f)

d["duration"]["Description"] = (
    "a. For task-tomsaxe event_type 'stimulus', duration refers to the presentation "
    "of false_belief and false_photo stories. "
    "b. For task-tomsaxe event_type 'response', duration refers to the response time "
    "to answer the true/false question which followed the false_belief or false_photo story."
)

value = d["value"]
value["LongName"] = (
    "For task-memory, the levels of study items and test items; "
    "for task-tomsaxe, the type of the story"
)
value["Levels"].update({
    "false_belief": "task-tomsaxe: a story about a false belief held by a character "
                    "(requires theory of mind reasoning)",
    "false_photo": "task-tomsaxe: a story about an outdated physical representation "
                   "(e.g., a photograph or map), serving as a non-social control",
})
value["HED"].update({
    "false_belief": "(Condition-variable/false_belief, Action/Think/Judge)",
    "false_photo": "(Condition-variable/false_photo, Action/Think/Judge)",
})

with open(fname, "w") as f:
    json.dump(d, f, indent=2)
    f.write("\n")
