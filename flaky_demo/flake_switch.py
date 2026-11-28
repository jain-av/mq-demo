"""Which demo flake, if any, fires in this build.

A flake fires only on the queue's draft, on its first attempt, so one rerun
always clears it. A PR picks its flake with a note under flaky_demo/notes/
named <kind>__<anything>.py; a draft with no note gets the index refresh lag.
"""

import os
import subprocess

_NOTES = "flaky_demo/notes/"


def _draft_kinds() -> set[str]:
    try:
        changed = subprocess.run(
            ["git", "diff", "--name-only", "HEAD^1", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.split()
    except (OSError, subprocess.CalledProcessError):
        changed = []
    kinds = {
        path[len(_NOTES) :].split("__", 1)[0]
        for path in changed
        if path.startswith(_NOTES) and "__" in path
    }
    return kinds or {"refresh"}


def armed(kind: str) -> bool:
    if os.environ.get("FLAKE_ARMED") != "1":
        return False
    if not os.environ.get("HEAD_REF", "").startswith("mq-bot-"):
        return False
    if os.environ.get("RUN_ATTEMPT", "1") != "1":
        return False
    return kind in _draft_kinds()
