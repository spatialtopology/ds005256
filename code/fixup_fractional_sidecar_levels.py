#!/usr/bin/env python3
"""Describe values of task-fractional _events.tsv columns in task-fractional_events.json

Done in the sidecar only, without modifying _events.tsv files:

- value: add falsebelief/falsephoto levels (task-tomsaxe), which were missing,
  and fix the (truncated and outdated) description of `duration` which
  referred to non-existing rating_falsebelief/rating_falsephoto trial types.
- question: values (e.g. 'reaching?') contain '?', which is not allowed by the
  nameClass of the HED placeholder Organizational-property/Control-variable/#.
  So instead of a placeholder, describe the values as categorical Levels with
  HED annotation per level, where the trailing '?' is dropped.

Usage: fixup_fractional_sidecar_levels.py {value|question} [sidecar.json]
"""
import json
import sys

what = sys.argv[1]
fname = sys.argv[2] if len(sys.argv) > 2 else "task-fractional_events.json"

QUESTIONS = [
    "admiring?", "argument?", "both-hands?", "competing?", "healthy?",
    "helping?", "lifting?", "looking-at-camera?", "looking-to-side?",
    "open-mouth?", "pressing-button?", "proud?", "reaching?", "self-doubt?",
    "self-protection?", "smiling?",
]

with open(fname) as f:
    d = json.load(f)

if what == "value":
    d["duration"]["Description"] = (
        "a. For task-tomsaxe event_type 'stimulus', duration refers to the presentation "
        "of falsebelief and falsephoto stories. "
        "b. For task-tomsaxe event_type 'response', duration refers to the response time "
        "to answer the true/false question which followed the falsebelief or falsephoto story."
    )
    value = d["value"]
    value["LongName"] = (
        "For task-memory, the levels of study items and test items; "
        "for task-tomsaxe, the type of the story"
    )
    value["Levels"].update({
        "falsebelief": "task-tomsaxe: a story about a false belief held by a character "
                       "(requires theory of mind reasoning)",
        "falsephoto": "task-tomsaxe: a story about an outdated physical representation "
                      "(e.g., a photograph or map), serving as a non-social control",
    })
    value["HED"].update({
        "falsebelief": "(Condition-variable/false-belief, Action/Think/Judge)",
        "falsephoto": "(Condition-variable/false-photo, Action/Think/Judge)",
    })
elif what == "question":
    q = d["question"]
    q["Description"] = (
        "Short code of the question which was asked for the block of task-tomspunt trials"
    )
    q["Levels"] = {v: f"Block question: {v}" for v in QUESTIONS}
    q["HED"] = {
        v: f"Organizational-property/Control-variable/{v.rstrip('?')}" for v in QUESTIONS
    }
else:
    raise ValueError(f"Unknown fixup {what!r}")

with open(fname, "w") as f:
    json.dump(d, f, indent=2)
    f.write("\n")
