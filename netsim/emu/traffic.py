"""Seeded iperf3 background traffic between hosts.

The schedule is a pure function of (scenario, seed): Poisson arrivals, random
host pairs, fixed client ports, so the 5-tuple of every flow is ground truth.
"""
import json
import random
import threading
import time

from .util import Jsonl, dexec

BASE_PORT = 5201
BASE_CPORT = 20000


def schedule(sc, hosts, seed):
    """Yield planned flows forever, in start-time order (t = seconds from traffic start)."""
    cfg = sc["traffic"]
    rng = random.Random(f"traffic-{seed}")
    free_at = {}          # (dst, port) -> time the iperf3 server is free again
    t, i = 0.0, 0
    while True:
        t += rng.expovariate(cfg["arrival_rate_per_s"])
        src, dst = rng.sample(hosts, 2)
        focus = cfg.get("focus")          # {"host": "host2", "share": 0.3}: users of one site are busy
        if focus and focus["host"] in hosts and rng.random() < focus["share"]:
            other = rng.choice([h for h in hosts if h != focus["host"]])
            src, dst = (other, focus["host"]) if rng.random() < 0.6 else (focus["host"], other)
        proto = "udp" if rng.random() < cfg["udp_fraction"] else "tcp"
        dur = rng.expovariate(1 / cfg["mean_duration_s"])
        dur = round(min(max(dur, cfg["min_duration_s"]), cfg["max_duration_s"]))
        rate = rng.choice(cfg["rates_mbit"])
        port = next((p for p in range(BASE_PORT, BASE_PORT + cfg["server_ports"])
                     if free_at.get((dst, p), 0) <= t), None)
        if port is None:
            continue      # all servers on dst busy: this arrival is dropped (deterministically)
        free_at[(dst, port)] = t + dur + 5
        i += 1
        yield {"flow_id": i, "t_offset": round(t, 3), "src": src, "dst": dst, "proto": proto,
               "sport": BASE_CPORT + i % 40000, "dport": port,
               "duration_s": dur, "rate_mbit": rate}


class Traffic:
    def __init__(self, topo, sc, seed, run_dir, log):
        self.topo, self.sc, self.seed, self.log = topo, sc, seed, log
        self.hosts = sorted((k for k, n in topo["nodes"].items() if n["role"] == "host"),
                            key=lambda h: int(h[4:]))
        self.plan = Jsonl(f"{run_dir}/ground_truth/traffic.jsonl")
        self.results = Jsonl(f"{run_dir}/traffic_results.jsonl")
        self.stop = threading.Event()
        self.active = set()
        self.thread = None

    def start_servers(self):
        ports = range(BASE_PORT, BASE_PORT + self.sc["traffic"]["server_ports"])
        cmd = "; ".join(f"iperf3 -s -D -p {p}" for p in ports)
        for h in self.hosts:
            dexec(self.topo, h, cmd)

    def start(self):
        self.t0 = time.time()
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()
        return self.t0

    def _loop(self):
        for fl in schedule(self.sc, self.hosts, self.seed):
            if self.stop.wait(max(0, self.t0 + fl["t_offset"] - time.time())):
                return
            t = threading.Thread(target=self._client, args=(fl,), daemon=True)
            self.active.add(t)
            t.start()

    def _client(self, fl):
        nodes = self.topo["nodes"]
        fl = dict(fl, src_ip=nodes[fl["src"]]["ip"], dst_ip=nodes[fl["dst"]]["ip"],
                  t_start=round(time.time(), 3))
        self.plan.write(fl)
        cmd = (f"iperf3 -c {fl['dst_ip']} -p {fl['dport']} --cport {fl['sport']} "
               f"-t {fl['duration_s']} -b {fl['rate_mbit']}M -J --connect-timeout 3000"
               + (" -u" if fl["proto"] == "udp" else ""))
        res = {"flow_id": fl["flow_id"], "t_start": fl["t_start"]}
        try:
            p = dexec(self.topo, fl["src"], cmd, check=False, timeout=fl["duration_s"] + 30)
            j = json.loads(p.stdout or "{}")
            end = j.get("end", {})
            s = end.get("sum_sent") or end.get("sum") or {}
            r = end.get("sum_received") or {}
            res.update(error=j.get("error"), bytes_sent=s.get("bytes"),
                       bytes_received=r.get("bytes"), retransmits=s.get("retransmits"),
                       lost_packets=(end.get("sum") or {}).get("lost_packets"),
                       seconds=s.get("seconds"))
        except Exception as e:
            res["error"] = repr(e)
        res["t_end"] = round(time.time(), 3)
        self.results.write(res)
        self.active.discard(threading.current_thread())

    def shutdown(self):
        self.stop.set()
        for h in self.hosts:
            dexec(self.topo, h, "pkill -INT -f 'iperf3 -c'", check=False)
        for t in list(self.active):
            t.join(timeout=5)
        n = self.plan.n
        self.plan.close()
        self.results.close()
        return n
