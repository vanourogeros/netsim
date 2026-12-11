"""Run controller: owns one emulation run from deploy to teardown.

Started detached by `./lab up`; progress is in runs/<id>/state.json and
run.log, ground truth in runs/<id>/ground_truth.json.
"""
import json
import os
import platform
import random
import signal
import subprocess
import sys
import threading
import time
import traceback
from concurrent.futures import ThreadPoolExecutor

from . import topo as T
from . import faults as F
from ..agent import vtysh as V
from .collect import Collectors
from .traffic import Traffic
from .util import dexec, run, write_json

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class Run:
    def __init__(self, run_dir):
        self.dir = run_dir
        self.gt_path = f"{run_dir}/ground_truth.json"
        with open(self.gt_path) as f:
            self.gt = json.load(f)
        self.sc, self.seed, self.topo = self.gt["scenario"], self.gt["seed"], self.gt["topology"]
        self.logf = open(f"{run_dir}/run.log", "a", buffering=1)
        self.stop = threading.Event()
        self.col = self.traffic = self.inj = None
        self.deployed = False

    def log(self, msg):
        self.logf.write(f"{time.strftime('%Y-%m-%dT%H:%M:%S')} {msg}\n")

    def phase(self, name, error=None):
        self.log(f"phase: {name}" + (f" ({error})" if error else ""))
        write_json(f"{self.dir}/state.json",
                   {"phase": name, "pid": os.getpid(), "error": error, "ts": time.time()})

    def stamp(self, key):
        self.gt["timestamps"][key] = round(time.time(), 3)
        write_json(self.gt_path, self.gt)

    # ------------------------------------------------------------------ steps
    def network(self):
        m = self.topo["mgmt"]
        run(["docker", "network", "rm", m["network"]], check=False)
        run(["docker", "network", "create", "--subnet", m["subnet"], "--gateway", m["gateway"],
             "-o", "com.docker.network.bridge.name=br-netsim", m["network"]])

    def deploy(self):
        self.stamp("deploy_start")
        self.deployed = True
        run(["containerlab", "deploy", "-t", self.gt["lab"]["clab_topology"], "--reconfigure"],
            timeout=600, cwd=f"{self.dir}/lab")
        run(["chown", "-R", f"{os.getuid()}:{os.getgid()}", f"{self.dir}/lab"], check=False)
        self.stamp("deploy_done")

    def configure(self):
        """Run every node's boot script (generated, in /etc/gwos) in parallel."""
        names = list(self.topo["nodes"])
        with ThreadPoolExecutor(len(names)) as pool:
            res = list(pool.map(lambda n: dexec(self.topo, n, "sh /etc/gwos/boot.sh",
                                                check=False, timeout=120), names))
        bad = [(n, r.stderr.strip()[-300:]) for n, r in zip(names, res) if r.returncode]
        if bad:
            raise RuntimeError(f"boot failed: {bad}")

    def converge(self, timeout=None):
        """Converged when every host reaches every other host. On timeout the
        unreachable pairs are logged."""
        hosts = {k: n for k, n in self.topo["nodes"].items() if n["role"] == "host"}
        timeout = timeout or 120 + 4 * len(self.topo["nodes"])
        deadline = time.time() + timeout
        bad = {}

        def check(h):
            ips = [x["ip"] for k, x in hosts.items() if k != h]
            p = dexec(self.topo, h, "fping -r 1 -t 300 " + " ".join(ips), check=False, timeout=60)
            return h, [l.split()[0] for l in p.stdout.splitlines() if "unreachable" in l]
        with ThreadPoolExecutor(min(16, len(hosts))) as pool:
            while time.time() < deadline and not self.stop.is_set():
                bad = {h: u for h, u in pool.map(check, hosts) if u}
                if not bad:
                    self.stamp("converged")
                    return
                time.sleep(2)
        raise RuntimeError(f"network did not converge in {timeout}s; unreachable: {bad}")

    def snapshot(self, label):
        """Capture every allowlisted vtysh command on every FRR router."""
        out_dir = f"{self.dir}/snapshots/{label}"
        os.makedirs(out_dir, exist_ok=True)
        down = {f["target"] for f in (self.inj.active.values() if self.inj else [])
                if f["type"] == "node_down"}
        cmds = V.commands(self.topo)

        def one(name):
            ts = round(time.time(), 3)
            res = {}
            for c in cmds:
                if name in down:
                    res[c] = {"rc": 255, "stdout": "", "stderr": "ssh: connect to host: Connection timed out"}
                    continue
                p = dexec(self.topo, name, f"vtysh -c '{c}'", check=False, timeout=30)
                res[c] = {"rc": p.returncode, "stdout": p.stdout, "stderr": p.stderr}
            write_json(f"{out_dir}/{name}.json", {"node": name, "ts": ts, "commands": res})
        routers = [k for k, n in self.topo["nodes"].items() if n["role"] in F.FRR_ROLES]
        with ThreadPoolExecutor(len(routers)) as pool:
            list(pool.map(one, routers))
        # intended config as it stands now (faults may edit it later)
        run(["cp", "-r", f"{self.dir}/lab/config", f"{out_dir}/config"], check=False)
        run(["chown", "-R", f"{os.getuid()}:{os.getgid()}", out_dir], check=False)
        self.gt["timestamps"][f"snapshot_{label}"] = round(time.time(), 3)
        write_json(self.gt_path, self.gt)
        self.log(f"snapshot {label}: {len(routers)} routers x {len(cmds)} commands")

    def snapshot_rib(self):
        rib = {}
        for name, n in self.topo["nodes"].items():
            if n["role"] in F.FRR_ROLES:
                rib[name] = json.loads(dexec(self.topo, name, "vtysh -c 'show ip route json'").stdout)
        write_json(f"{self.dir}/ground_truth/rib.json", rib)

    # ------------------------------------------------------------------- main
    def main(self):
        signal.signal(signal.SIGTERM, lambda *_: self.stop.set())
        signal.signal(signal.SIGINT, lambda *_: self.stop.set())
        error = None
        try:
            self.phase("network")
            self.network()
            self.col = Collectors(self.topo, self.sc, self.dir, self.log)
            self.col.start_receivers()
            self.phase("deploy")
            self.deploy()
            self.phase("configure")
            self.configure()
            self.col.start_pollers()
            self.phase("converge")
            self.converge()
            self.snapshot_rib()
            self.traffic = Traffic(self.topo, self.sc, self.seed, self.dir, self.log)
            self.traffic.start_servers()
            self.traffic.start()
            self.stamp("traffic_start")
            self.inj = F.Injector(self.topo, self.sc, self.gt, self.col, self.log,
                                  lambda: write_json(self.gt_path, self.gt))
            self.inj.start(self.traffic.t0)
            self.phase("running")
            t_an = self.gt.get("analysis_at_s")
            if self.gt.get("incidents"):
                # one snapshot per incident, at the moment its ticket is picked up
                for inc in self.gt["incidents"]:
                    if self.stop.wait(max(0, self.traffic.t0 + inc["analysis_at_s"] - time.time())):
                        break
                    self.snapshot(f"incident-{inc['index']}")
                rest = self.traffic.t0 + self.gt["duration_s"] - time.time()
                self.stop.wait(max(0, rest))
            elif t_an is not None and (self.gt["duration_s"] is None or t_an < self.gt["duration_s"]):
                if not self.stop.wait(max(0, self.traffic.t0 + t_an - time.time())):
                    self.snapshot("analysis")
                rest = None if self.gt["duration_s"] is None else self.traffic.t0 + self.gt["duration_s"] - time.time()
                self.stop.wait(None if rest is None else max(0, rest))
            else:
                self.stop.wait(self.gt["duration_s"])
        except Exception as e:
            error = f"{type(e).__name__}: {e}"
            self.log(traceback.format_exc())
        self.phase("stopping", error)
        self.stamp("traffic_stop")
        self.gt["counts"] = {}

        def destroy():
            if self.deployed:
                run(["containerlab", "destroy", "-t", self.gt["lab"]["clab_topology"], "--cleanup"],
                    check=False, timeout=300, cwd=f"{self.dir}/lab")
                run(["chown", "-R", f"{os.getuid()}:{os.getgid()}", f"{self.dir}/lab"], check=False)
            run(["docker", "network", "rm", self.topo["mgmt"]["network"]], check=False)
        steps = [("faults", lambda: self.inj and self.inj.shutdown()),
                 ("traffic", lambda: self.traffic and self.gt["counts"].update(
                      traffic_flows=self.traffic.shutdown())),
                 ("collectors", lambda: self.col and self.gt["counts"].update(self.col.shutdown())),
                 ("destroy", destroy)]
        for name, step in steps:      # every step runs even if an earlier one failed
            try:
                step()
            except Exception as e:
                error = error or f"teardown {name}: {e!r}"
                self.log(traceback.format_exc())
        self.gt["status"] = "failed" if error else "complete"
        self.gt["error"] = error
        self.stamp("end")
        try:
            os.unlink(f"{ROOT}/runs/.active")
        except OSError:
            pass
        self.phase("failed" if error else "done", error)
        return 1 if error else 0


def abort(run_dir):
    """Clean up after a controller that died: destroy the lab, mark the run aborted."""
    gt_path = f"{run_dir}/ground_truth.json"
    with open(gt_path) as f:
        gt = json.load(f)
    run(["containerlab", "destroy", "-t", gt["lab"]["clab_topology"], "--cleanup"],
        check=False, timeout=300, cwd=f"{run_dir}/lab")
    run(["chown", "-R", f"{os.getuid()}:{os.getgid()}", f"{run_dir}/lab"], check=False)
    run(["docker", "network", "rm", gt["topology"]["mgmt"]["network"]], check=False)
    gt.update(status="aborted", error="run controller died before teardown")
    gt["timestamps"]["end"] = round(time.time(), 3)
    write_json(gt_path, gt)
    write_json(f"{run_dir}/state.json", {"phase": "failed", "pid": None, "error": gt["error"],
                                         "ts": time.time()})
    try:
        os.unlink(f"{ROOT}/runs/.active")
    except OSError:
        pass


def expand_incidents(sc):
    """Lay the scenario's incidents end to end on one timeline and merge their
    faults into sc["faults"]. Each incident's faults are reverted when it ends,
    and the network gets a settle gap before the next one."""
    out, t = [], sc.get("incidents_start_s", 30)
    faults = list(sc.get("faults", []))
    for k, inc in enumerate(sc.get("incidents", [])):
        an = inc["ticket"].get("analysis_at_s", inc["ticket"]["at_s"])
        length = inc.get("length_s", an + 15)
        idx = []
        for f in inc["faults"]:
            f = dict(f, at_s=t + f["at_s"], incident=k)
            end = t + length
            f["duration_s"] = min(f["duration_s"], end - f["at_s"]) if f.get("duration_s") else end - f["at_s"]
            idx.append(len(faults))
            faults.append(f)
        out.append({"index": k, "name": inc["name"], "t_start_s": t, "analysis_at_s": t + an, "t_end_s": t + length,
                    "ticket": dict(inc["ticket"], at_s=t + inc["ticket"]["at_s"], analysis_at_s=t + an),
                    "ticket_variants": inc.get("ticket_variants", {}), "grading": inc["grading"],
                    "replicates": inc.get("replicates"), "fault_indexes": idx})
        t += length + inc.get("settle_s", sc.get("settle_s", 45))
    if out:
        sc["faults"] = faults
    return out


def prepare(scenario_path, seed, duration, run_id=None):
    """Create runs/<id>/ with ground truth and lab files. Returns run dir."""
    with open(scenario_path) as f:
        sc = json.load(f)
    now = time.time()
    run_id = run_id or f"{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime(now))}-{sc['name']}-s{seed}"
    run_dir = f"{ROOT}/runs/{run_id}"
    if os.path.exists(run_dir):
        sys.exit(f"run already exists: {run_dir}")
    os.makedirs(f"{run_dir}/lab")
    os.makedirs(f"{run_dir}/ground_truth")
    topo = T.build(sc)
    incidents = expand_incidents(sc)
    if incidents:
        duration = incidents[-1]["t_end_s"] + 20
    from .background import generate as gen_background
    faults = list(sc.get("faults", [])) + gen_background(sc, topo, seed)
    F.validate(faults, topo)
    rng = random.Random(f"ecmp-{seed}")
    for n in topo["nodes"].values():
        if n["role"] in ("spine", "leaf"):
            n["ecmp_hash_seed"] = rng.getrandbits(31)
    clab = T.write_lab(topo, sc, f"{run_dir}/lab")

    def out(cmd):
        try:
            return subprocess.run(cmd, capture_output=True, text=True).stdout.strip()
        except OSError:
            return None
    hosts = {k: n for k, n in topo["nodes"].items() if n["role"] == "host"}
    gt = {
        "run_id": run_id, "backend": "emulation", "status": "running", "error": None,
        "seed": seed, "duration_s": duration,
        # several incidents on one network: each has its own window, ticket, rubric and snapshot
        "incidents": incidents,
        # when the troubleshooting agent looks at the network (seconds after traffic
        # start): telemetry is cut off here and vtysh output is captured here
        "analysis_at_s": (sc.get("ticket") or {}).get("analysis_at_s", (sc.get("ticket") or {}).get("at_s")),
        "scenario": sc,
        "topology": topo,
        # Scenario faults; the controller adds t_applied/t_reverted and the
        # commands it ran. Empty for a baseline run.
        # incident faults, then generated background ones ("background": true)
        "faults": [dict(f, index=i) for i, f in enumerate(faults)],
        "placement": {
            "hosts": {k: {"site": n.get("site"), "ip": n["ip"],
                          "attached_to": [[i["peer"], i["peer_if"]] for i in n["interfaces"].values()]}
                      for k, n in hosts.items()},
            "collector": {"address": topo["mgmt"]["gateway"], "syslog_udp": T.SYSLOG_PORT,
                          "netflow_udp": T.NETFLOW_PORT, "network": "management (out of band)"},
            "flow_exporters": {k: sorted(T.link_ifs(n)) for k, n in topo["nodes"].items()
                               if n.get("exports_flows")},
            "flow_direction": "ingress", "flow_sampling": sc["flows"]["sampling"],
            "counter_nodes": sorted(topo["nodes"]),
            "probe_sources": sorted(hosts), "probe_targets": sc["probes"]["targets"],
            "traffic_endpoints": sorted(hosts),
        },
        "timestamps": {"created": round(now, 3)},
        "lab": {"clab_topology": clab, "image": T.IMAGE},
        "versions": {
            "image_id": out(["sudo", "-n", "docker", "image", "inspect", "-f", "{{.Id}}", T.IMAGE]),
            "containerlab": out(["containerlab", "version", "--short"]),
            "kernel": platform.release(),
            "git_commit": out(["git", "-C", ROOT, "rev-parse", "-q", "--verify", "HEAD"]) or None,
            "git_dirty": bool(out(["git", "-C", ROOT, "status", "--porcelain", "--", ":!runs"])),
        },
    }
    write_json(f"{run_dir}/ground_truth.json", gt)
    return run_dir


if __name__ == "__main__":
    sys.exit(Run(sys.argv[1]).main())
