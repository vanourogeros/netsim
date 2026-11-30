"""Read-only vtysh commands an agent may run, and how they are captured.

The emulator captures every allowlisted command on every FRR router at the
analysis time (runs/<id>/snapshots/<label>/<node>.json); the agent tool
serves those outputs. A simulator has to produce the same files.
"""
COMMON = [
    "show interface brief",
    "show interface",
    "show ip route",
    "show ip route summary",
    "show running-config",
    "show watchfrr",
]
OSPF = [
    "show ip ospf",
    "show ip ospf neighbor",
    "show ip ospf neighbor detail",
    "show ip ospf interface",
    "show ip ospf database",
]
BGP = [
    "show bgp summary",
    "show bgp ipv4 unicast",
]


def commands(topo):
    return COMMON + (OSPF if topo["kind"] == "sdwan" else BGP)


def normalize(cmd):
    return " ".join(cmd.strip().lower().split())
