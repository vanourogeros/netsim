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

from . import topo as T
from . import faults as F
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
        link = self.sc["link"]
        netem = f"rate {link['rate_mbit']}mbit limit {link['queue_pkts']}"
        if link.get("delay_ms"):
            netem = f"delay {link['delay_ms']}ms " + netem
        for name, n in self.topo["nodes"].items():
            cmds = []
            for ifn in n["interfaces"]:
                # no segmentation offload: counters and samples see real packets
                cmds += [f"ip link set {ifn} mtu {link['mtu']}",
                         f"ethtool -K {ifn} tso off gso off gro off >/dev/null",
                         f"tc qdisc replace dev {ifn} root netem {netem}"]
            if n["role"] == "host":
                cmds += [f"ip addr add {n['interfaces']['eth1']['ip']} dev eth1",
                         f"ip route add 10.0.0.0/8 via {n['gateway']}"]
            else:
                cmds += ["sysctl -qw net.ipv4.ip_forward=1 net.ipv4.fib_multipath_hash_policy=1 "
                         "net.ipv4.conf.all.rp_filter=0",
                         f"sysctl -qw net.ipv4.fib_multipath_hash_seed={n['ecmp_hash_seed']} || true"]
            dexec(self.topo, name, " && ".join(cmds))

    def converge(self, timeout=120):
        routers = {k: n for k, n in self.topo["nodes"].items() if n["role"] != "host"}
        hosts = [n for n in self.topo["nodes"].values() if n["role"] == "host"]
        deadline = time.time() + timeout
        while time.time() < deadline and not self.stop.is_set():
            ok = True
            for name, n in routers.items():
                p = dexec(self.topo, name, "vtysh -c 'show bgp ipv4 unicast summary json'", check=False)
                try:
                    peers = json.loads(p.stdout).get("peers", {})
                except ValueError:
                    peers = {}
                want = sum(1 for i in n["interfaces"].values() if i["kind"] == "fabric")
                if sum(1 for q in peers.values() if q.get("state") == "Established") != want:
                    ok = False
                    break
            if ok:
                first = next(k for k, n in self.topo["nodes"].items() if n["role"] == "host")
                ips = " ".join(h["ip"] for h in hosts[1:])
                if dexec(self.topo, first, f"fping -q -r 1 {ips}", check=False).returncode == 0:
                    self.stamp("converged")
                    return
            time.sleep(1)
        raise RuntimeError("BGP did not converge")

    def snapshot_rib(self):
        rib = {}
        for name, n in self.topo["nodes"].items():
            if n["role"] != "host":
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
            self.col.start_exporters()
            self.traffic = Traffic(self.topo, self.sc, self.seed, self.dir, self.log)
            self.traffic.start_servers()
            self.traffic.start()
            self.stamp("traffic_start")
            self.inj = F.Injector(self.topo, self.sc, self.gt, self.col, self.log,
                                  lambda: write_json(self.gt_path, self.gt))
            self.inj.start(self.traffic.t0)
            self.phase("running")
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
    F.validate(sc.get("faults", []), topo)
    rng = random.Random(f"ecmp-{seed}")
    for n in topo["nodes"].values():
        if n["role"] != "host":
            n["ecmp_hash_seed"] = rng.getrandbits(31)
    clab = T.write_lab(topo, f"{run_dir}/lab")

    def out(cmd):
        try:
            return subprocess.run(cmd, capture_output=True, text=True).stdout.strip()
        except OSError:
            return None
    hosts = {k: n for k, n in topo["nodes"].items() if n["role"] == "host"}
    gt = {
        "run_id": run_id, "backend": "emulation", "status": "running", "error": None,
        "seed": seed, "duration_s": duration,
        "scenario": sc,
        "topology": topo,
        # Scenario faults; the controller adds t_applied/t_reverted and the
        # commands it ran. Empty for a baseline run.
        "faults": [dict(f, index=i) for i, f in enumerate(sc.get("faults", []))],
        "placement": {
            "hosts": {k: {"leaf": n["leaf"], "leaf_if": n["interfaces"]["eth1"]["peer_if"], "ip": n["ip"]}
                      for k, n in hosts.items()},
            "collector": {"address": topo["mgmt"]["gateway"], "syslog_udp": T.SYSLOG_PORT,
                          "netflow_udp": T.NETFLOW_PORT, "network": "management (out of band)"},
            "flow_exporters": {k: sorted(n["interfaces"]) for k, n in topo["nodes"].items()
                               if n["role"] != "host"},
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
