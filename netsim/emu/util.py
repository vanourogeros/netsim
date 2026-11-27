"""Small helpers: privileged command execution and JSONL writers."""
import json
import os
import subprocess
import threading

SUDO = [] if os.geteuid() == 0 else ["sudo", "-n"]


def run(cmd, check=True, timeout=120, **kw):
    """Run a command (list) with sudo; return CompletedProcess with text output."""
    p = subprocess.run(SUDO + cmd, capture_output=True, text=True, timeout=timeout, **kw)
    if check and p.returncode != 0:
        raise RuntimeError(f"{' '.join(cmd)} -> {p.returncode}: {p.stderr.strip() or p.stdout.strip()}")
    return p


def container(topo, node):
    return f"clab-{topo['lab']}-{node}"


def dexec(topo, node, cmd, check=True, timeout=60, detach=False):
    """docker exec `cmd` (shell string) in a lab node."""
    args = ["docker", "exec"] + (["-d"] if detach else []) + [container(topo, node), "sh", "-c", cmd]
    return run(args, check=check, timeout=timeout)


class Jsonl:
    """Thread-safe append-only JSONL file, flushed per record."""

    def __init__(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.f = open(path, "a", buffering=1)
        self.lock = threading.Lock()
        self.n = 0

    def write(self, rec):
        line = json.dumps(rec, separators=(",", ":")) + "\n"
        with self.lock:
            self.f.write(line)
            self.n += 1

    def close(self):
        with self.lock:
            self.f.close()


def write_json(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f, indent=1)
    os.replace(tmp, path)
