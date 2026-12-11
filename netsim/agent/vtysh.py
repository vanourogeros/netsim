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


ISIS_MPLS = [
    "show isis neighbor",
    "show isis neighbor detail",
    "show isis interface",
    "show isis database",
    "show mpls ldp neighbor",
    "show mpls ldp binding",
    "show mpls table",
    "show bgp summary",
    "show bgp ipv4 unicast",
    "show bgp neighbors",
]


def commands(topo):
    kind = topo.get("kind")
    return COMMON + (OSPF if kind == "sdwan" else ISIS_MPLS if kind == "backbone" else BGP)


def normalize(cmd):
    return " ".join(cmd.strip().lower().split())
