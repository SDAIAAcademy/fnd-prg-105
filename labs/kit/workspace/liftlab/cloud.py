"""liftcloud: a local stand-in for the course's training cloud tenancy.

    uv run liftcloud --help

The Day 4 labs run on the tenancy your trainer provides. This stand-in runs the same steps on
your laptop, so that every lab has a reference state, a solution that runs anywhere, and a
fallback when the tenancy is unreachable. It keeps its state in .liftcloud/ in the workspace.

What it models: buckets of objects in Region A (in the Kingdom) or Region B (outside it);
roles with policies (deny by default, an explicit deny wins); images in a registry, addressed by
a tag that can move and a digest that cannot; virtual machines that run a command from an image
under a role; a meter on the course's training price sheet; a spending cap; and the company's
own placement rule (its classes follow the four levels of the national Data Classification
Policy by the company's own decision): restricted data is stored only in Region A and never in a
public bucket, and secret or top-secret data is not stored in the training tenancy at all.

What it does not model: networks, real isolation, real container images. "image push" packs the
build context (minus what .containerignore excludes) into an archive; "vm run --image" unpacks
that archive into a folder of its own and runs the command there, on this computer, as a
stand-in for running the image on the machine. A real container engine (Podman, Docker) builds
the same container file into a real image.
"""
from __future__ import annotations

import argparse
import datetime as dt
import fnmatch
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

from .common import now, prices, sar, workspace

CLASSES = ("public", "restricted", "secret", "top-secret")
CAP_SAR = 5.00


def _root() -> Path:
    r = workspace() / ".liftcloud"
    r.mkdir(exist_ok=True)
    return r


def _load() -> dict:
    p = _root() / "state.json"
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return {"resources": {}, "objects": {}, "cap_sar": CAP_SAR}


def _save(st: dict) -> None:
    (_root() / "state.json").write_text(json.dumps(st, indent=2) + "\n", encoding="utf-8")


def _t(iso: str) -> dt.datetime:
    return dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))


def _age_hours(r: dict, until: str | None = None) -> float:
    end = _t(until or r.get("deleted") or now())
    return max(0.0, (end - _t(r["created"])).total_seconds() / 3600) + r.get("simulated_age_h", 0.0)


def cost_of(r: dict, st: dict | None = None, until: str | None = None) -> float:
    p = prices()
    h = _age_hours(r, until)
    month = h / p["hours_per_month"]
    k = r["kind"]
    if k == "vm":
        rate = p["vm"][r["size"]]["per_hour"] * p["region_factor"][r["region"]]
        return round(max(h, p["vm_minimum_seconds"] / 3600) * rate, 6)
    if k == "disk":
        return round(r["gib"] * month * p["block_disk_per_gib_month"], 6)
    if k == "image":
        return round(r["mib"] / 1024 * month * p["registry_per_gib_month"], 6)
    if k == "bucket":
        objs = (st or _load())["objects"].get(r["name"], {})
        gib = sum(o["bytes"] for o in objs.values()) / 2**30
        req = r.get("puts", 0) / 1000 * p["object_requests"]["put_per_1000"] + r.get("gets", 0) / 1000 * p["object_requests"]["get_per_1000"]
        return round(gib * month * p["object_storage_per_gib_month"] * p["region_factor"][r["region"]] + req, 6)
    return 0.0


def monthly_if_left(r: dict, st: dict) -> float:
    """What the resource costs per month if nobody deletes it."""
    p = prices()
    k = r["kind"]
    if k == "vm":
        return round(p["hours_per_month"] * p["vm"][r["size"]]["per_hour"] * p["region_factor"][r["region"]], 2)
    if k == "disk":
        return round(r["gib"] * p["block_disk_per_gib_month"], 2)
    if k == "image":
        return round(r["mib"] / 1024 * p["registry_per_gib_month"], 4)
    if k == "bucket":
        gib = sum(o["bytes"] for o in st["objects"].get(r["name"], {}).values()) / 2**30
        return round(gib * p["object_storage_per_gib_month"] * p["region_factor"][r["region"]], 4)
    return 0.0


def live(st: dict) -> dict:
    return {n: r for n, r in st["resources"].items() if not r.get("deleted")}


def spent(st: dict) -> float:
    return round(sum(cost_of(r, st) for r in st["resources"].values()), 6)


def state() -> dict:
    """The stand-in tenancy as it stands: resources (deleted ones kept, with their cost) and objects."""
    return _load()


def meter_total() -> float:
    """What the tenancy has cost so far, deleted resources included: money spent stays spent."""
    return spent(_load())


def cap() -> float:
    """The tenancy's spending cap in SAR."""
    return _load().get("cap_sar", CAP_SAR)


def _new(st: dict, name: str, kind: str, **fields) -> dict:
    if name in live(st):
        raise SystemExit(f"refused: a {live(st)[name]['kind']} named {name} already exists")
    if spent(st) >= st.get("cap_sar", CAP_SAR):
        raise SystemExit(f"refused: the tenancy's spending cap of {sar(st.get('cap_sar', CAP_SAR))} is reached; delete something first")
    r = {"name": name, "kind": kind, "created": now(), **fields}
    st["resources"][name] = r
    return r


# ------------------------------------------------------------------ policies

def decide(policy: dict, action: str, resource: str) -> str:
    """allow or deny. Deny by default; an explicit deny wins over any allow."""
    allowed = False
    for s in policy.get("statements", []):
        if any(fnmatch.fnmatchcase(action, a) for a in s.get("actions", [])) and \
           any(fnmatch.fnmatchcase(resource, x) for x in s.get("resources", [])):
            if s.get("effect") == "deny":
                return "deny"
            if s.get("effect") == "allow":
                allowed = True
    return "allow" if allowed else "deny"


def _placement_rule(st: dict, bucket: str, cls: str) -> str | None:
    b = live(st).get(bucket)
    if not b or b["kind"] != "bucket":
        return f"refused: no bucket named {bucket}"
    if cls not in CLASSES:
        return f"refused: --class must be one of {', '.join(CLASSES)}"
    if cls in ("secret", "top-secret"):
        return (f"refused by the company's placement rule: data classified {cls} is not stored in the "
                "training tenancy at all")
    if cls == "restricted" and b["region"] != "A":
        return ("refused by the company's placement rule: data classified restricted is stored only in "
                f"Region A; bucket {bucket} is in Region {b['region']}")
    if cls == "restricted" and b.get("public"):
        return f"refused by the company's placement rule: restricted data never goes into a public bucket ({bucket})"
    return None


def _store_object(st: dict, bucket: str, key: str, data: bytes, cls: str) -> None:
    path = _root() / "objects" / bucket / key
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    st["objects"].setdefault(bucket, {})[key] = {"bytes": len(data), "class": cls,
                                                 "sha256": hashlib.sha256(data).hexdigest()[:16]}
    st["resources"][bucket]["puts"] = st["resources"][bucket].get("puts", 0) + 1


class Client:
    """What a job running on a liftcloud machine uses to reach object storage. It acts as the
    role the machine was given (LIFTCLOUD_ROLE) and writes each decision to the run log."""

    def __init__(self):
        self.role = os.environ.get("LIFTCLOUD_ROLE")
        if not self.role:
            raise SystemExit("no role: run this through 'liftcloud vm run', which gives the machine its role")
        self.log_path = os.environ.get("LIFTCLOUD_RUNLOG")

    def _check(self, action: str, resource: str) -> None:
        st = _load()
        role = live(st).get(self.role)
        verdict = decide(role["policy"], action, resource) if role else "deny"
        if self.log_path:
            with open(self.log_path, "a", encoding="utf-8") as f:
                f.write(json.dumps({"at": now(), "event": "access", "role": self.role, "action": action,
                                    "resource": resource, "decision": verdict}) + "\n")
        if verdict != "allow":
            raise PermissionError(f"denied: {action} on {resource} for role {self.role}")

    def list(self, bucket: str, prefix: str = "") -> list[str]:
        self._check("object:list", f"{bucket}/{prefix}*")
        return sorted(k for k in _load()["objects"].get(bucket, {}) if k.startswith(prefix))

    def get(self, bucket: str, key: str) -> bytes:
        self._check("object:get", f"{bucket}/{key}")
        st = _load()
        st["resources"][bucket]["gets"] = st["resources"][bucket].get("gets", 0) + 1
        _save(st)
        return (_root() / "objects" / bucket / key).read_bytes()

    def put(self, bucket: str, key: str, data: bytes, cls: str = "internal") -> None:
        self._check("object:put", f"{bucket}/{key}")
        st = _load()
        why = _placement_rule(st, bucket, cls)
        if why:
            raise PermissionError(why)
        _store_object(st, bucket, key, data, cls)
        _save(st)

    def delete(self, bucket: str, key: str) -> None:
        self._check("object:delete", f"{bucket}/{key}")
        st = _load()
        st["objects"].get(bucket, {}).pop(key, None)
        (_root() / "objects" / bucket / key).unlink(missing_ok=True)
        _save(st)


# ------------------------------------------------------------------ commands

def cmd_bucket(a, st):
    if a.op == "create":
        _new(st, a.name, "bucket", region=a.region, public=a.public)
        print(f"bucket {a.name} created in Region {a.region}{' (public read)' if a.public else ''}")
    else:
        objs = st["objects"].get(a.name, {})
        if objs and not a.force:
            raise SystemExit(f"refused: bucket {a.name} holds {len(objs)} objects; add --force to delete them too")
        _delete(st, a.name)


def cmd_put(a, st):
    why = _placement_rule(st, a.bucket, a.cls)
    if why:
        raise SystemExit(why)
    _store_object(st, a.bucket, a.key, Path(a.file).read_bytes(), a.cls)
    print(f"put {a.bucket}/{a.key} ({Path(a.file).stat().st_size / 2**20:.2f} MiB, {a.cls})")


def cmd_ls(a, st):
    for k, o in sorted(st["objects"].get(a.bucket, {}).items()):
        if k.startswith(a.prefix or ""):
            print(f"{a.bucket}/{k}  {o['bytes'] / 2**10:.1f} KiB  {o['class']}")


def cmd_role(a, st):
    if a.op == "create":
        pol = json.loads(Path(a.policy).read_text(encoding="utf-8"))
        _new(st, a.name, "role", policy=pol)
        print(f"role {a.name} created with {len(pol.get('statements', []))} statements")
    else:
        _delete(st, a.name)


def cmd_simulate(a, st):
    pol = json.loads(Path(a.policy).read_text(encoding="utf-8"))
    tests = json.loads(Path(a.tests).read_text(encoding="utf-8"))
    tests = [t for t in tests if "action" in t]  # entries without an action are notes
    bad = 0
    for t in tests:
        got = decide(pol, t["action"], t["resource"])
        ok = got == t["expect"]
        bad += not ok
        print(f"{'ok  ' if ok else 'FAIL'}  {t['action']:<14} {t['resource']:<40} expected {t['expect']:<5} got {got}")
    print(f"{len(tests) - bad} of {len(tests)} as expected")
    return 0 if bad == 0 else 1


def _ignored(rel: str, patterns: list[str]) -> bool:
    parts = rel.split("/")
    for p in patterns:
        p = p.strip().rstrip("/")
        if not p or p.startswith("#"):
            continue
        if fnmatch.fnmatchcase(rel, p) or any(fnmatch.fnmatchcase(x, p) for x in parts) or rel.startswith(p + "/"):
            return True
    return False


def _pack(context: Path) -> tuple[bytes, list[dict]]:
    """The build context as an uncompressed archive, minus what .containerignore (or
    .dockerignore) excludes, with fixed timestamps so the same files give the same digest."""
    pats: list[str] = ["__pycache__"]
    for name in (".containerignore", ".dockerignore"):
        if (context / name).exists():
            pats += (context / name).read_text(encoding="utf-8").splitlines()
            break
    files = []
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.PAX_FORMAT) as tar:
        for p in sorted(context.rglob("*")):
            rel = p.relative_to(context).as_posix()
            if not p.is_file() or _ignored(rel, pats):
                continue
            data = p.read_bytes()
            if p.suffix in (".py", ".txt", ".md", ".json", ".toml", "") or p.name.startswith("."):
                data = data.replace(b"\r\n", b"\n")  # the same digest on every system
            info = tarfile.TarInfo(rel)
            info.size, info.mtime, info.mode = len(data), 0, 0o644
            tar.addfile(info, io.BytesIO(data))
            files.append({"path": rel, "bytes": len(data)})
    return buf.getvalue(), files


def cmd_image(a, st):
    if a.op == "push":
        src = Path(a.context)
        if not src.is_dir():
            raise SystemExit(f"refused: no folder {a.context} to push")
        archive, files = _pack(src)
        digest = "sha256:" + hashlib.sha256(archive).hexdigest()
        mib = len(archive) / 2**20
        reg = _root() / "registry"
        reg.mkdir(exist_ok=True)
        (reg / (digest.split(":")[1] + ".tar")).write_bytes(archive)
        old = live(st).get(a.ref)
        if old and old["kind"] == "image":
            if old["digest"] == digest:
                print(f"{a.ref} is already {digest[:19]}...: nothing new to push")
                return 0
            # the tag moves to the new digest; the old image stays in the registry, untagged, and is still billed
            st["resources"][f"{a.ref}@{old['digest'][7:19]}"] = {**old, "name": f"{a.ref}@{old['digest'][7:19]}", "untagged": True}
            del st["resources"][a.ref]
            print(f"tag {a.ref} moved from {old['digest'][:19]}... to {digest[:19]}...; the old image stays in the registry, untagged")
        _new(st, a.ref, "image", digest=digest, mib=round(mib, 3), files=files)
        print(f"pushed {a.ref} {digest[:19]}... {mib:.2f} MiB, {len(files)} files")
        return 0
    if a.op == "inspect":
        r = live(st).get(a.ref)
        if not r or r["kind"] != "image":
            raise SystemExit(f"refused: no image {a.ref} in the registry")
        print(f"{a.ref}  {r['digest']}  {r['mib']:.2f} MiB")
        for f in r.get("files", []):
            note = "   <- a secrets file" if Path(f["path"]).name in (".env",) else ""
            print(f"  {f['bytes'] / 2**10:10.1f} KiB  {f['path']}{note}")
        return 0
    _delete(st, a.ref)


def cmd_vm(a, st):
    if a.op == "create":
        if a.size not in prices()["vm"]:
            raise SystemExit(f"refused: no size {a.size}; sizes: {', '.join(prices()['vm'])}")
        if a.region not in prices()["vm"][a.size]["region"]:
            raise SystemExit(f"refused: size {a.size} is not offered in Region {a.region}")
        if a.role and a.role not in live(st):
            raise SystemExit(f"refused: no role named {a.role}")
        _new(st, a.name, "vm", size=a.size, region=a.region, role=a.role, runs=0)
        _new(st, f"{a.name}-disk", "disk", gib=20, region=a.region, attached_to=a.name)
        print(f"vm {a.name} ({a.size}) running in Region {a.region} with role {a.role or 'none'}; boot disk {a.name}-disk 20 GiB")
        return 0
    if a.op == "run":
        vm = live(st).get(a.name)
        if not vm or vm["kind"] != "vm":
            raise SystemExit(f"refused: no machine named {a.name}")
        image = live(st).get(a.image) if a.image else None
        if a.image and not image:
            raise SystemExit(f"refused: no image {a.image} in the registry")
        cmd = list(a.command)
        if not cmd:
            raise SystemExit("give the command to run after --")
        if cmd and cmd[0] in ("python", "python3"):
            cmd[0] = sys.executable  # the workspace's Python, on every system
        log = Path(a.log)
        env = dict(os.environ, LIFTCLOUD_ROLE=vm.get("role") or "", LIFTCLOUD_VM=a.name, LIFTCLOUD_RUNLOG=str(log.resolve()))
        cwd = None
        if image:
            # the machine runs what was pushed, not the working folder: unpack the image's archive
            cwd = _root() / "run" / a.name
            shutil.rmtree(cwd, ignore_errors=True)
            cwd.mkdir(parents=True)
            with tarfile.open(_root() / "registry" / (image["digest"].split(":")[1] + ".tar")) as tar:
                for m in tar.getmembers():
                    if m.isfile() and ".." not in Path(m.name).parts:
                        target = cwd / m.name
                        target.parent.mkdir(parents=True, exist_ok=True)
                        target.write_bytes(tar.extractfile(m).read())
        start = now()
        with log.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"at": start, "event": "run_start", "vm": a.name, "size": vm["size"], "region": vm["region"],
                                "role": vm.get("role"), "image": a.image, "digest": image["digest"] if image else None,
                                "command": " ".join(a.command)}) + "\n")  # the command as given: no path of this machine
        _save(st)
        code = subprocess.call(cmd, env=env, cwd=cwd)
        st = _load()
        st["resources"][a.name]["runs"] = st["resources"][a.name].get("runs", 0) + 1
        st["resources"][a.name]["last_run"] = now()
        end = now()
        secs = (_t(end) - _t(start)).total_seconds()
        with log.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"at": end, "event": "run_end", "vm": a.name, "exit_code": code, "seconds": round(secs, 2)}) + "\n")
        _save(st)
        print(f"run on {a.name} ended with exit code {code} after {secs:.1f} s; log: {log.name}")
        return code
    if a.op == "delete":
        _delete(st, a.name)
        if not a.keep_disk and f"{a.name}-disk" in live(st):
            _delete(st, f"{a.name}-disk")
        return 0


def _delete(st: dict, name: str) -> None:
    r = live(st).get(name)
    if not r:
        raise SystemExit(f"refused: nothing named {name}")
    r["deleted"] = now()
    if r["kind"] == "bucket":
        shutil.rmtree(_root() / "objects" / name, ignore_errors=True)
    for other in live(st).values():
        if other.get("attached_to") == name:
            other["attached_to"] = None
    print(f"deleted {r['kind']} {name} after {_age_hours(r):.2f} h, cost {sar(cost_of(r, st))}")


def _flags(r: dict, st: dict) -> list[str]:
    f = []
    if r["kind"] == "vm" and not r.get("runs"):
        f.append("idle: never ran a job")
    if r["kind"] == "disk" and not r.get("attached_to"):
        f.append("unattached")
    if r["kind"] == "bucket" and r.get("public"):
        f.append("public read")
    if r["kind"] == "bucket" and not st["objects"].get(r["name"]):
        f.append("empty")
    if r["kind"] == "image" and r.get("untagged"):
        f.append("untagged: no tag points to it")
    if r.get("owner"):
        f.append(f"left by {r['owner']}")
    return f


def cmd_inventory(a, st):
    rows = live(st)
    if not rows:
        print("nothing is running")
        return 0
    for n, r in rows.items():
        where = f"Region {r['region']}" if "region" in r else "global"
        print(f"{r['kind']:<7}{n:<22}{where:<10}age {_age_hours(r):7.1f} h  so far {sar(cost_of(r, st)):>12}  "
              f"per month if left {sar(monthly_if_left(r, st)):>11}  {'; '.join(_flags(r, st))}")
    return 0


def cmd_meter(a, st):
    for n, r in st["resources"].items():
        print(f"{r['kind']:<7}{n:<22}{'deleted' if r.get('deleted') else 'live':<8}{sar(cost_of(r, st)):>12}")
    total = spent(st)
    cap = st.get("cap_sar", CAP_SAR)
    print(f"total {sar(total)} of a cap of {sar(cap)} ({100 * total / cap:.1f}%)")
    if total >= 0.8 * cap:
        print("warning: 80% of the spending cap is used")
    return 0


def cmd_scenario(a, st):
    if a.name != "idle":
        raise SystemExit("the only scenario is: idle")
    old = {"simulated_age_h": 8.0, "owner": "an earlier project"}
    _new(st, "old-batch-vm", "vm", size="s4", region="B", role=None, runs=0, **old)
    _new(st, "scratch-disk", "disk", gib=200, region="B", attached_to=None, **old)
    _new(st, "tmp-export", "bucket", region="B", public=True, **old)
    _store_object(st, "tmp-export", "export/tagged_sample.jsonl", b'{"note_id": "N-000001", "category": "POWER"}\n' * 400, "internal")
    print("loaded: three resources an earlier project left behind; run 'liftcloud inventory'")


def cmd_teardown(a, st):
    names = list(live(st)) if a.all else a.names
    deleted = []
    for n in names:
        r = live(st).get(n)
        if not r:
            continue
        _delete(st, n)
        deleted.append({"name": n, "kind": r["kind"], "region": r.get("region"), "hours": round(_age_hours(r), 3),
                        "cost_sar": cost_of(r, st)})
    remaining = [{"name": n, "kind": r["kind"]} for n, r in live(st).items()]
    rec = {"at": now(), "tenancy": "training tenancy (local stand-in)", "deleted": deleted, "remaining": remaining,
           "total_cost_sar": spent(st)}
    if a.record:
        Path(a.record).write_text(json.dumps(rec, indent=2) + "\n", encoding="utf-8")
        print(f"teardown record written: {Path(a.record).name}; {len(deleted)} deleted, {len(remaining)} remaining")
    return 0 if not remaining else 3


def cmd_reset(a, st):
    shutil.rmtree(_root(), ignore_errors=True)
    print("the stand-in tenancy is empty again")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="liftcloud", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("bucket"); b.add_argument("op", choices=["create", "delete"]); b.add_argument("name")
    b.add_argument("--region", choices=["A", "B"], default="A"); b.add_argument("--public", action="store_true"); b.add_argument("--force", action="store_true")
    p = sub.add_parser("put"); p.add_argument("bucket"); p.add_argument("key"); p.add_argument("file"); p.add_argument("--class", dest="cls", required=True)
    l = sub.add_parser("ls"); l.add_argument("bucket"); l.add_argument("prefix", nargs="?")
    r = sub.add_parser("role"); r.add_argument("op", choices=["create", "delete"]); r.add_argument("name"); r.add_argument("--policy")
    s = sub.add_parser("simulate"); s.add_argument("--policy", required=True); s.add_argument("--tests", required=True)
    i = sub.add_parser("image"); i.add_argument("op", choices=["push", "inspect", "delete"]); i.add_argument("ref")
    i.add_argument("--context", default="job")
    v = sub.add_parser("vm"); v.add_argument("op", choices=["create", "run", "delete"]); v.add_argument("name")
    v.add_argument("--size", default="s2"); v.add_argument("--region", choices=["A", "B"], default="A"); v.add_argument("--role")
    v.add_argument("--image"); v.add_argument("--log", default="run_log.jsonl"); v.add_argument("--keep-disk", action="store_true")
    sub.add_parser("inventory"); sub.add_parser("meter")
    sc = sub.add_parser("scenario"); sc.add_argument("op", choices=["load"]); sc.add_argument("name")
    t = sub.add_parser("teardown"); t.add_argument("names", nargs="*"); t.add_argument("--all", action="store_true"); t.add_argument("--record")
    sub.add_parser("reset")
    argv = list(sys.argv[1:] if argv is None else argv)
    rest = argv[argv.index("--") + 1:] if "--" in argv else []
    argv = argv[:argv.index("--")] if "--" in argv else argv
    a = ap.parse_args(argv)
    a.command = rest  # what "vm run NAME ... -- COMMAND" runs on the machine
    st = _load()
    fn = {"bucket": cmd_bucket, "put": cmd_put, "ls": cmd_ls, "role": cmd_role, "simulate": cmd_simulate, "image": cmd_image,
          "vm": cmd_vm, "inventory": cmd_inventory, "meter": cmd_meter, "scenario": cmd_scenario, "teardown": cmd_teardown,
          "reset": cmd_reset}[a.cmd]
    code = fn(a, st) or 0
    if a.cmd not in ("reset", "simulate") and not (a.cmd == "vm" and a.op == "run") and not (a.cmd == "image" and a.op == "inspect"):
        _save(st)
    return code


if __name__ == "__main__":
    sys.exit(main())
