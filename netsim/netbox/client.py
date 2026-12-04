"""Minimal NetBox REST client (standard library only)."""
import json
import os
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def env():
    out = {}
    with open(os.path.join(ROOT, ".netbox.env")) as f:
        for line in f:
            if "=" in line:
                k, v = line.strip().split("=", 1)
                out[k] = v
    return out


class NetBox:
    def __init__(self, token=None):
        e = env()
        self.url = e["NB_URL"]
        self.token = token or e.get("NB_TOKEN")
        if not self.token:
            self.token = self._provision(e)

    def _provision(self, e):
        r = self._req("POST", "/api/users/tokens/provision/",
                      {"username": "admin", "password": e["NB_ADMIN_PASSWORD"]}, auth=False)
        with open(os.path.join(ROOT, ".netbox.env"), "a") as f:
            f.write(f"NB_TOKEN={r['key']}\n")
        return r["key"]

    def _req(self, method, path, body=None, auth=True, timeout=300):
        url = path if path.startswith("http") else self.url + path
        req = urllib.request.Request(url, method=method,
                                     data=json.dumps(body).encode() if body is not None else None)
        req.add_header("Content-Type", "application/json")
        req.add_header("Accept", "application/json")
        if auth:
            req.add_header("Authorization", f"Token {self.token}")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = r.read()
                return json.loads(data) if data else None
        except urllib.error.HTTPError as err:
            raise RuntimeError(f"{method} {path}: {err.code} {err.read()[:500].decode(errors='replace')}")

    def get(self, path, **params):
        q = urllib.parse.urlencode(params, doseq=True)
        return self._req("GET", path + ("?" + q if q else ""))

    def post(self, path, body):
        return self._req("POST", path, body)

    def bulk(self, path, objs, chunk=500):
        out = []
        for i in range(0, len(objs), chunk):
            out += self.post(path, objs[i:i + chunk])
        return out

    def count(self, path):
        return self.get(path, limit=1)["count"]
