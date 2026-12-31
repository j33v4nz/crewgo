"""Opt-in project memory. Run from the Git root on macOS or Linux."""
import fcntl
import json
import os
from pathlib import Path
import stat
import subprocess
import sys

FILE = Path(".crewgo/lessons.jsonl")
LIMIT = 512 * 1024
FIELDS = {"trigger", "adjustment", "check", "outcome"}


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def validate(record):
    if not isinstance(record, dict) or set(record) != FIELDS:
        raise ValueError("unexpected fields")
    if any(not isinstance(v, str) or not v.strip() or len(v) > 240
           or not v.isprintable() for v in record.values()):
        raise ValueError("expected short printable strings")
    if record["outcome"] not in ("confirmed", "retired", "helped", "neutral", "hurt"):
        raise ValueError("unknown outcome")
    return record


def summarize(records):
    active = {}
    for row in records:
        key = row["trigger"], row["adjustment"]
        outcome = row["outcome"]
        if outcome == "confirmed":
            active.setdefault(key, {**row, "helped": 0, "neutral": 0})
        elif outcome in ("retired", "hurt"):
            active.pop(key, None)
        elif key in active:
            active[key][outcome] += 1
    return active


def run(write):
    if Path(git("rev-parse", "--show-toplevel")) != Path.cwd():
        raise ValueError("run at the project root")
    if FILE.parent.is_symlink() or FILE.is_symlink() or git("ls-files", "--", str(FILE)):
        raise ValueError("unsafe memory location")
    git("check-ignore", "-q", "--", str(FILE))
    new = validate(json.load(sys.stdin)) if write else None
    if write:
        FILE.parent.mkdir(mode=0o700, exist_ok=True)
    elif not FILE.exists():
        return []
    directory = os.open(FILE.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        flags = os.O_RDWR | os.O_APPEND | os.O_CREAT if write else os.O_RDONLY
        fd = os.open(FILE.name, flags | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600, dir_fd=directory)
    finally:
        os.close(directory)
    with os.fdopen(fd, "r+b" if write else "rb") as stream:
        fcntl.flock(fd, (fcntl.LOCK_EX if write else fcntl.LOCK_SH) | fcntl.LOCK_NB)
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > LIMIT:
            raise ValueError("unsafe or oversized memory")
        data = stream.read(LIMIT + 1)
        records = [validate(json.loads(line)) for line in data.splitlines()]
        active = summarize(records)
        if write:
            key = new["trigger"], new["adjustment"]
            if new["outcome"] == "confirmed" and key in active:
                return "already active"
            if new["outcome"] != "confirmed" and key not in active:
                raise ValueError("no active lesson")
            line = (b"\n" if data and not data.endswith(b"\n") else b"")
            line += json.dumps(new).encode() + b"\n"
            if len(data) + len(line) > LIMIT:
                raise ValueError("memory full")
            stream.write(line)
            return "recorded"
        return list(active.values())


if __name__ == "__main__":
    if sys.argv[1:] not in (["list"], ["record"]):
        sys.exit("usage: lessons.py list | record < event.json")
    try:
        print(json.dumps(run(sys.argv[1] == "record")))
    except (OSError, ValueError, subprocess.CalledProcessError, RecursionError) as error:
        sys.exit("Memory unavailable: " + str(error))
