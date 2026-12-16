"""Optical controller mock in the shape of the research backbone's Ciena tools.

Outer tools: ciena_search_tools and ciena_call_tool(name, arguments). Operations:
list_network_constructs, list_tpes, search_tpes, get_tpe, search_fres, get_fre,
get_service_trail (which fails, as it did in production sampling).
Responses follow the fixtures: search/list `data` is an array, detail `data` is
an object, references are resolved by (type, id) in `included`.

The optical inventory comes from netsim/sim/inventory.py: every inter-site core
link is an optical service (FRE) between a client port (TPE) on the optical
node at each end. The controller names things its own way: nodes by a site
code and shelf, ports by shelf-slot-port, services by a label that only
sometimes mentions the circuit or the routers. That gap between the inventory
and the controller is deliberate; in production the mapping is partly in
engineers' heads.
"""
import random
import uuid

OPS = {
    "list_network_constructs": "List optical network elements (shelves). arguments: limit, offset",
    "list_tpes": "List termination points (ports) of one network construct. arguments: networkConstructId, limit, offset",
    "search_tpes": "Search termination points by text in name or label. arguments: query, limit",
    "get_tpe": "One termination point by id. arguments: id",
    "search_fres": "Search forwarding relationships (optical services) by text. arguments: query, limit",
    "get_fre": "One forwarding relationship by id, with its endpoints. arguments: id",
    "get_service_trail": "End-to-end trail of a service. arguments: id",
}


def _id(*parts):
    return str(uuid.uuid5(uuid.NAMESPACE_OID, "|".join(parts)))


class Ciena:
    def __init__(self, topo, inv, seed, down_links=()):
        rng = random.Random(f"ciena-{seed}")
        self.ncs, self.tpes, self.fres = {}, {}, {}
        code = {}
        for site, names in sorted(inv["optical"].items()):
            for nm in names:
                c = f"{rng.choice('ABCDEFGHJKLMNPRSTVW')}{rng.choice('AEIOU')}{rng.choice('BCDFGKLMNPRST')}{rng.randrange(1, 9)}"
                code[nm] = c
                self.ncs[_id("nc", nm)] = {"id": _id("nc", nm), "type": "networkConstructs", "attributes": {
                    "name": f"{c}-6500-{nm[-1].upper()}", "displayData": {"displayName": f"{c}-6500-{nm[-1].upper()}"},
                    "resourceType": "6500", "deviceType": "6500", "resourceState": "discovered",
                    "associationState": "GOA", "softwareVersion": "REL1500"}}

        def tpe(node, port, kind, label):
            tid = _id("tpe", node, port)
            shelf, slot = port.split("-")[-2], port.split("-")[-1]
            self.tpes[tid] = {"id": tid, "type": "tpes", "attributes": {
                "nativeName": f"{kind.upper()}-{shelf}-{slot}-1", "userLabel": label, "state": "IS",
                "structureType": "PTP", "layerTerminations": [{"layerRate": "OTU2" if kind == "line" else "ETHERNET",
                                                               "adminState": "ENABLED", "operationalState": "up"}]},
                "relationships": {"networkConstruct": {"data": {"type": "networkConstructs", "id": _id("nc", node)}}}}
            return tid
        for l in topo["links"]:
            o = l.get("optical")
            if not o:
                continue
            u = rng.random()      # how the service was labelled when it was provisioned
            label = l["circuit"] if u < 0.45 else f"{l['a']}-{l['b']} 10GE" if u < 0.7 else \
                f"{code[o['a_node']]}/{code[o['z_node']]} #{rng.randrange(100, 999)}"
            ca = tpe(o["a_node"], o["a_client"], "client", f"{l['a']} {l['a_if']}" if rng.random() < 0.6 else "")
            cz = tpe(o["z_node"], o["z_client"], "client", f"{l['b']} {l['b_if']}" if rng.random() < 0.6 else "")
            tpe(o["a_node"], o["a_line"], "line", "")
            tpe(o["z_node"], o["z_line"], "line", "")
            fid = _id("fre", l["circuit"])
            down = (l["a"], l["a_if"]) in down_links or (l["b"], l["b_if"]) in down_links
            self.fres[fid] = {"id": fid, "type": "fres", "attributes": {
                "userLabel": label, "serviceClass": "Transport Client", "layerRate": "ETHERNET",
                "adminState": "enabled", "operationState": "down" if down else "up",
                "directionality": "bidirectional", "networkRole": "FREAP", "protectionType": "unprotected"},
                "relationships": {"endPoints": {"data": [{"type": "tpes", "id": ca}, {"type": "tpes", "id": cz}]}}}

    def search_tools(self, query=None):
        q = (query or "").lower()
        return {"tools": [{"name": k, "description": v} for k, v in OPS.items() if q in k or q in v.lower() or not q]}

    @staticmethod
    def _page(rows, limit, offset):
        limit, offset = max(1, min(int(limit or 20), 100)), int(offset or 0)
        return {"meta": {"total": len(rows), "limit": limit, "offset": offset}, "data": rows[offset:offset + limit]}

    def call(self, name, arguments=None):
        a = arguments or {}
        if name == "list_network_constructs":
            return self._page(sorted(self.ncs.values(), key=lambda x: x["attributes"]["name"]), a.get("limit"), a.get("offset"))
        if name == "list_tpes":
            nc = a.get("networkConstructId") or a.get("id")
            rows = [t for t in self.tpes.values() if t["relationships"]["networkConstruct"]["data"]["id"] == nc]
            return self._page(rows, a.get("limit"), a.get("offset"))
        if name == "search_tpes":
            q = str(a.get("query", "")).lower()
            rows = [t for t in self.tpes.values() if q in (t["attributes"]["nativeName"] + " " + t["attributes"]["userLabel"]).lower()]
            return self._page(rows, a.get("limit"), a.get("offset"))
        if name == "get_tpe":
            t = self.tpes.get(a.get("id"))
            if not t:
                return {"errors": [{"code": "404", "title": "TPE not found"}]}
            return {"data": t, "included": [self.ncs[t["relationships"]["networkConstruct"]["data"]["id"]]]}
        if name == "search_fres":
            q = str(a.get("query", "")).lower()
            rows = [f for f in self.fres.values() if q in f["attributes"]["userLabel"].lower()]
            return self._page(rows, a.get("limit"), a.get("offset"))
        if name == "get_fre":
            f = self.fres.get(a.get("id"))
            if not f:
                return {"errors": [{"code": "404", "title": "FRE not found"}]}
            return {"data": f, "included": [self.tpes[e["id"]] for e in f["relationships"]["endPoints"]["data"]]}
        if name == "get_service_trail":
            return {"errors": [{"code": "500", "title": "trail computation failed", "detail": "response truncated"}]}
        return {"errors": [{"code": "400", "title": f"unknown operation {name}; use ciena_search_tools"}]}


class CienaStatic:
    """The same tool surface over a fixed object inventory (a run's ciena.json): network
    constructs, termination points, endpoints and services with typed references between
    them. Searches match display names, user labels and native names; detail reads return
    the object with its referenced endpoints (and their termination points) in `included`."""
    OPS = dict(OPS, **{
        "list_tpes": "List termination points of one network construct. arguments: networkConstruct.id, limit, offset",
        "search_tpes": "Search termination points by text in native name, user label or location. arguments: searchText, [networkConstruct.id], limit, offset",
        "get_tpe": "One termination point by id, with what it references. arguments: tpeId",
        "search_fres": "Search forwarding relationships (services, bundles, rings, links) by text in display name or user label. arguments: searchText, [serviceClass], [layerRate], limit, offset",
        "get_fre": "One forwarding relationship by id, with its endpoints. arguments: freId",
        "get_service_trail": "End-to-end trail of a service. arguments: freId"})

    def __init__(self, objs):
        self.by = {t: {o["id"]: o for o in objs.get(t, [])} for t in ("networkConstructs", "tpes", "endPoints", "fres")}

    def search_tools(self, query=None, pattern=None):
        import re
        rx = re.compile(pattern or query or ".", re.I)
        return {"tools": [{"name": k, "description": v} for k, v in self.OPS.items() if rx.search(k) or rx.search(v)]}

    @staticmethod
    def _text(o):
        a = o.get("attributes", {})
        loc = " ".join(str(v) for l in a.get("locations", []) for v in l.values())
        return " ".join(str(x) for x in (a.get("name", ""), a.get("nativeName", ""), a.get("userLabel", ""),
                                         (a.get("displayData") or {}).get("displayName", ""), loc)).lower()

    def _included(self, objs):
        out, seen = [], set()
        for o in objs:
            for rel in (o.get("relationships") or {}).values():
                data = rel.get("data")
                for r in (data if isinstance(data, list) else [data] if data else []):
                    if r["type"] == "endPoints" and (r["type"], r["id"]) not in seen and r["id"] in self.by["endPoints"]:
                        seen.add((r["type"], r["id"]))
                        out.append(self.by["endPoints"][r["id"]])
        return out

    @staticmethod
    def _page(rows, a):
        limit, offset = max(1, min(int(a.get("limit") or 20), 100)), int(a.get("offset") or 0)
        return rows[offset:offset + limit], {"total": len(rows), "limit": limit, "offset": offset}

    def call(self, name, arguments=None):
        a = arguments or {}
        q = str(a.get("searchText") or a.get("query") or a.get("name") or a.get("userLabel") or "").lower()
        nc = a.get("networkConstruct.id") or a.get("networkConstructId")
        if name == "list_network_constructs":
            rows, meta = self._page(sorted(self.by["networkConstructs"].values(), key=lambda o: o["attributes"]["name"]), a)
            return {"data": rows, "meta": meta}
        if name in ("list_tpes", "search_tpes"):
            rows = [t for t in self.by["tpes"].values() if (not nc or t["relationships"]["networkConstruct"]["data"]["id"] == str(nc))
                    and (name == "list_tpes" or q in self._text(t))]
            rows, meta = self._page(rows, a)
            return {"data": rows, "meta": meta}
        if name == "get_tpe":
            t = self.by["tpes"].get(str(a.get("tpeId") or a.get("id")))
            if not t:
                return {"errors": [{"code": "404", "title": "TPE not found"}]}
            inc = [self.by["networkConstructs"][t["relationships"]["networkConstruct"]["data"]["id"]]]
            srv = (t["relationships"].get("owningServerTpe") or {}).get("data")
            if srv:
                inc.append(self.by["tpes"][srv["id"]])
            return {"data": t, "included": inc}
        if name == "search_fres":
            rows = [f for f in self.by["fres"].values() if q in self._text(f)
                    and (not a.get("serviceClass") or f["attributes"].get("serviceClass", "").lower() == str(a["serviceClass"]).lower())
                    and (not a.get("layerRate") or f["attributes"].get("layerRate", "").lower() == str(a["layerRate"]).lower())]
            rows, meta = self._page(sorted(rows, key=lambda f: f["id"]), a)
            return {"data": rows, "included": self._included(rows), "meta": meta}
        if name == "get_fre":
            f = self.by["fres"].get(str(a.get("freId") or a.get("id")))
            if not f:
                return {"errors": [{"code": "404", "title": "FRE not found"}]}
            return {"data": f, "included": self._included([f])}
        if name == "get_service_trail":
            return {"errors": [{"code": "500", "title": "trail computation failed", "detail": "response truncated"}]}
        return {"errors": [{"code": "400", "title": f"unknown operation {name}; use ciena_search_tools"}]}
