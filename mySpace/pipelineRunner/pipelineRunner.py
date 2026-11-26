#!/usr/bin/env python3
"""pipelineRunner — declare now, execute later.

A pipeline is a node graph saved as JSON, the same data a visual node editor
(LiteGraph.js / Node-RED style) would save: nodes with a type and settings, and
links between them. Some nodes are *conditions* ("whenOnline", "whenCharging",
"whenIdle"): a job that reaches one waits in a queue on disk until the condition
is true, so nothing ever waits on you.

    python pipelineRunner.py run examples/screenRecordingToYouTube.json
    python pipelineRunner.py queue            # what is waiting, and for what

Run it from Termux (and with termux-job-scheduler / cron to keep it going):
    pkg install python ffmpeg termux-api
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

STATE = Path(os.environ.get("MYSPACE_STATE", Path.home() / ".mySpace")) / "pipelines"
QUEUE = STATE / "queue.json"
SEEN = STATE / "seen.json"


# ---------------------------------------------------------------- conditions
def isOnline() -> bool:
    try:
        socket.create_connection(("1.1.1.1", 443), timeout=3).close()
        return True
    except OSError:
        return False


def isCharging() -> bool:
    if shutil.which("termux-battery-status"):
        try:
            status = json.loads(subprocess.run(["termux-battery-status"], capture_output=True,
                                               text=True, timeout=10).stdout)
            return status.get("plugged", "UNPLUGGED") != "UNPLUGGED"
        except (subprocess.SubprocessError, json.JSONDecodeError):
            return False
    for supply in Path("/sys/class/power_supply").glob("*/status"):
        if supply.read_text().strip() in {"Charging", "Full"}:
            return True
    return False


def isIdle() -> bool:
    try:
        return float(Path("/proc/loadavg").read_text().split()[0]) < 1.0
    except OSError:
        return True


CONDITIONS = {"whenOnline": isOnline, "whenCharging": isCharging, "whenIdle": isIdle}


# ---------------------------------------------------------------- actions
def mediaDuration(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", str(path)], capture_output=True, text=True).stdout
    return float(out.strip() or 0)


def trimEnd(path: Path, settings: dict) -> Path:
    """Cut the last N seconds (default 10) without re-encoding. Original untouched."""
    seconds = float(settings.get("seconds", 10))
    keep = max(0.0, mediaDuration(path) - seconds)
    target = path.with_name(f"{path.stem}.trimmed{path.suffix}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(path), "-t", f"{keep:.3f}",
                    "-c", "copy", str(target)], check=True)
    return target


def copyTo(path: Path, settings: dict) -> Path:
    """Copy into a folder (e.g. a Google Drive / Syncthing synced folder)."""
    folder = Path(settings["folder"]).expanduser()
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / path.name
    shutil.copy2(path, target)
    return target


def audioPackage(path: Path, settings: dict) -> Path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "audioPipeline"))
    import audioPipeline
    return audioPipeline.buildPackage(path, speaker=settings.get("speaker"),
                                      transcribeSpeech=settings.get("speech", True))


def outbox(path: Path, settings: dict) -> Path:
    """Hand a finished file to a destination that needs an account (YouTube,
    Telegram): writes a job card next to the file with the declared settings.
    The uploader for that destination picks it up. Declared before the render, so
    the decision is already made."""
    card = path.with_name(path.name + ".outbox.json")
    card.write_text(json.dumps({"file": str(path), "destination": settings.get("destination"),
                                "settings": settings.get("settings", {}),
                                "declaredAt": settings.get("declaredAt")}, indent=2))
    return path


ACTIONS = {"trimEnd": trimEnd, "copyTo": copyTo, "audioPackage": audioPackage, "outbox": outbox}


# ---------------------------------------------------------------- graph
def loadJson(path: Path, default):
    return json.loads(path.read_text()) if path.exists() else default


def saveJson(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2))


def nextNodes(pipeline: dict, nodeId: str) -> list[str]:
    return [link["to"] for link in pipeline["links"] if link["from"] == nodeId]


def advance(pipeline: dict, job: dict, log=print) -> list[dict]:
    """Move one job as far as it can go; branches stopped by a false condition
    come back as waiting jobs (re-checked on the next run)."""
    nodes = {node["id"]: node for node in pipeline["nodes"]}
    frontier = [(job["at"], Path(job["file"]))]
    waiting = []
    while frontier:
        nodeId, file = frontier.pop()
        node = nodes[nodeId]
        kind = node["type"]
        if kind in CONDITIONS and not CONDITIONS[kind]():
            waiting.append({"pipeline": pipeline["name"], "at": nodeId, "file": str(file),
                            "waitingFor": kind, "since": job.get("since", time.time())})
            continue
        if kind in ACTIONS:
            file = ACTIONS[kind](file, node.get("settings", {}))
            log(f"  {kind}: {file}")
        frontier += [(child, file) for child in nextNodes(pipeline, nodeId)]
    return waiting


def newFiles(pipeline: dict) -> list[tuple[str, Path]]:
    """Trigger nodes: {"type": "newFile", "settings": {"folder": ..., "pattern": "*.mp4"}}."""
    seen = set(loadJson(SEEN, []))
    found = []
    for node in pipeline["nodes"]:
        if node["type"] != "newFile":
            continue
        folder = Path(node["settings"]["folder"]).expanduser()
        for file in sorted(folder.glob(node["settings"].get("pattern", "*"))):
            key = hashlib.sha1(f"{pipeline['name']}:{file}".encode()).hexdigest()
            if file.is_file() and key not in seen and ".trimmed" not in file.name:
                found.append((node["id"], file))
                seen.add(key)
    saveJson(SEEN, sorted(seen))
    return found


def run(pipelinePath: Path, log=print) -> None:
    pipeline = json.loads(pipelinePath.read_text())
    queue = loadJson(QUEUE, [])
    still = [job for job in queue if job["pipeline"] != pipeline["name"]]
    jobs = [job for job in queue if job["pipeline"] == pipeline["name"]]
    jobs += [{"pipeline": pipeline["name"], "at": nodeId, "file": str(file)}
             for nodeId, file in newFiles(pipeline)]
    for job in jobs:
        log(f"{pipeline['name']}: {Path(job['file']).name} at {job['at']}")
        still += advance(pipeline, job, log)
    saveJson(QUEUE, still)
    for job in still:
        log(f"  waiting: {Path(job['file']).name} for {job['waitingFor']}")


def main() -> None:
    parser = argparse.ArgumentParser(description="declare now, execute later")
    sub = parser.add_subparsers(dest="command", required=True)
    runner = sub.add_parser("run")
    runner.add_argument("pipelines", nargs="+", type=Path)
    runner.add_argument("--every", type=float, help="keep running, checking every N seconds")
    sub.add_parser("queue")
    arguments = parser.parse_args()
    if arguments.command == "queue":
        print(json.dumps(loadJson(QUEUE, []), indent=2))
        return
    while True:
        for path in arguments.pipelines:
            run(path)
        if not arguments.every:
            break
        time.sleep(arguments.every)


if __name__ == "__main__":
    main()
