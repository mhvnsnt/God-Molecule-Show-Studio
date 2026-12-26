#!/usr/bin/env python3
"""Vendor third-party registry loader for God Molecule. Signed Muse Fringe.

Wiring contract (owner Dec 25 2026 22:16 CST: wired up, never stubbed/unused):
every pack in REGISTRY.json names a consumer config (world/, tools/, or
production/ep02-voice-dec24/ vendor-packs.json), a release tar asset with
sha256, license/source, and entrypoint member paths. This loader is the
consumer-side resolver: pipelines import load_registry()/packs_for_consumer()/
resolve_entrypoints() instead of hard-coding vendor paths, and
verify_extracted() hash-checks an extracted vendor tree against MANIFEST.json.
Binaries that cannot run on the VM are pinned route + hash verify only,
labeled exact in REGISTRY.json runtime fields, never claimed running.
"""
import hashlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(os.path.dirname(HERE))

def load_registry(path=None):
    with open(path or os.path.join(HERE, "REGISTRY.json")) as f:
        return json.load(f)

def load_manifest(path=None):
    with open(path or os.path.join(HERE, "MANIFEST.json")) as f:
        return json.load(f)

def packs_for_consumer(consumer, registry=None):
    reg = registry or load_registry()
    return [p for p in reg["packs"] if p["consumer"] == consumer]

def load_consumer_config(consumer, repo_root=None):
    root = repo_root or REPO_ROOT
    with open(os.path.join(root, consumer)) as f:
        return json.load(f)

def resolve_entrypoints(pack, manifest=None):
    """Entrypoint member paths must exist in the manifest file map."""
    man = manifest or load_manifest()
    members = {f["member"] for f in man["files"]}
    return {ep: (ep in members) for ep in pack["entrypoints"]}

def fetch_plan(pack, registry=None):
    reg = registry or load_registry()
    return {"release": pack.get("release", reg["release"]), "asset": pack["tar_asset"],
            "tar_sha256": pack["tar_sha256"], "tar_bytes": pack["tar_bytes"],
            "command": "gh release download %s --repo %s --pattern %s" % (
                pack.get("release", reg["release"]), reg["repo"], pack["tar_asset"])}

def verify_extracted(root, manifest=None, limit=None):
    """Hash-check extracted vendor files under root (workspace-relative members)."""
    man = manifest or load_manifest()
    files = man["files"][:limit] if limit else man["files"]
    bad, missing = [], []
    for e in files:
        p = os.path.join(root, e["member"])
        if not os.path.isfile(p):
            missing.append(e["member"]); continue
        h = hashlib.sha256()
        with open(p, "rb") as f:
            for c in iter(lambda: f.read(1 << 20), b""):
                h.update(c)
        if h.hexdigest() != e["sha256"] or os.path.getsize(p) != e["size"]:
            bad.append(e["member"])
    return {"checked": len(files), "bad": bad, "missing": missing}

def git_bundles(registry=None):
    reg = registry or load_registry()
    return reg.get("git_bundles", [])

def git_bundle_fetch_plan(bundle, registry=None):
    reg = registry or load_registry()
    return {"release": bundle["release"], "asset": bundle["asset"],
            "asset_sha256": bundle["asset_sha256"], "asset_bytes": bundle["asset_bytes"],
            "kind": bundle["kind"], "git_dir": bundle["git_dir"], "restore": bundle["restore"],
            "command": "gh release download %s --repo %s --pattern %s" % (
                bundle["release"], reg["repo"], bundle["asset"])}

if __name__ == "__main__":
    reg = load_registry(); man = load_manifest()
    print("packs", len(reg["packs"]), "files", man["files_count"], "bytes", man["bytes"])
    for p in reg["packs"]:
        print(p["id"], p["files"], p["bytes"], "consumer", p["consumer"],
              "entrypoints", resolve_entrypoints(p, man))
