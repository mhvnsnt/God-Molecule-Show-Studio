#!/usr/bin/env python3
"""Gate: vendor third-party wiring resolves. Signed Muse Fringe.
Run: python3 -m unittest vendor/third-party/test_vendor_registry.py
(or python3 vendor/third-party/test_vendor_registry.py from repo root)"""
import json, os, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import vendor_registry as vr

class VendorWiringGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reg = vr.load_registry(); cls.man = vr.load_manifest()
    def test_counts_exact(self):
        self.assertEqual(sum(p["files"] for p in self.reg["packs"]), self.man["files_count"])
        self.assertEqual(sum(p["bytes"] for p in self.reg["packs"]), self.man["bytes"])
        self.assertEqual(len(self.man["files"]), self.man["files_count"])
        self.assertEqual(sum(f["size"] for f in self.man["files"]), self.man["bytes"])
    def test_every_pack_wired(self):
        for p in self.reg["packs"]:
            for k in ("id","source","license","consumer","tar_asset","tar_sha256","entrypoints","runtime"):
                self.assertTrue(p.get(k), (p.get("id"), k))
            self.assertEqual(len(p["tar_sha256"]), 64)
            cfg = vr.load_consumer_config(p["consumer"], ROOT)
            self.assertIn(p["id"], cfg["packs"], p["id"])
            self.assertTrue(all(vr.resolve_entrypoints(p, self.man).values()), p["id"])
    def test_no_secret_or_git_internals(self):
        for f in self.man["files"]:
            for held in ("nms_artifact_priv.pem","password-screen.png","artifact_key.txt","TOKEN_CARRIER_ATTEMPT","nms_artifact_pub.pem","wwe-aurora-sbos.yml"):
                self.assertNotIn(held, f["member"])
            self.assertNotIn("/.git/", "/" + f["member"])
    def test_license_files_preserved(self):
        lic = [f for f in self.man["files"] if "licen" in f["member"].lower()
               or "notice" in f["member"].lower()]
        self.assertGreaterEqual(len(lic), 30)
    def test_residual_packs_wired(self):
        ids={p["id"] for p in self.reg["packs"]}
        for rid in ("god-molecule-ep02-voice-dec24-pylibs","god-molecule-wave4d-turbo-int8",
                    "god-molecule-gta-nms-dec20-residual","god-molecule-wave4c-chatterbox-tokenizer"):
            self.assertIn(rid, ids)
            p=[x for x in self.reg["packs"] if x["id"]==rid][0]
            self.assertEqual(p["release"], "vendor-residuals-dec25-2026-12-25")
            self.assertEqual(vr.fetch_plan(p, self.reg)["release"], p["release"])
    def test_loader_enumerates_consumers(self):
        consumers = {p["consumer"] for p in self.reg["packs"]}
        self.assertEqual(consumers, {"world/vendor-packs.json", "tools/vendor-packs.json",
                                     "production/ep02-voice-dec24/vendor-packs.json"})
        for c in consumers:
            self.assertTrue(vr.packs_for_consumer(c, self.reg))

    def test_nms_clean115_exact(self):
        pack=[p for p in self.reg["packs"] if p["id"]=="god-molecule-nms-gamepass-dec20-clean115"]
        self.assertEqual(len(pack),1); pack=pack[0]
        members=[f for f in self.man["files"] if f["pack"]==pack["id"]]
        self.assertEqual(len(members),115)
        self.assertEqual(sum(f["size"] for f in members),15167432)
        self.assertEqual(pack["files"],115); self.assertEqual(pack["bytes"],15167432)
        self.assertTrue(all(vr.resolve_entrypoints(pack,self.man).values()))
        self.assertEqual(vr.fetch_plan(pack,self.reg)["release"],"vendor-nms-gamepass-dec25-2026-12-25")

    def test_nested_git_bundles_exact22(self):
        bundles = vr.git_bundles(self.reg)
        self.assertEqual(len(bundles), 22)
        self.assertEqual(sum(b["internal_files"] for b in bundles), 1323)
        self.assertEqual(sum(b["internal_bytes"] for b in bundles), 1116187784)
        self.assertEqual(sum(1 for b in bundles if b["kind"] == "bundle"), 11)
        self.assertEqual(sum(1 for b in bundles if b["kind"] == "tar"), 11)
        cfg = vr.load_consumer_config("tools/vendor-packs.json", ROOT)
        self.assertIn("nested-git-bundles-dec26", cfg["packs"])
        man = {g["git_dir"]: g for g in self.man["git_registry"]}
        for b in bundles:
            self.assertEqual(b["release"], "vendor-gitbundles-dec26-2026-12-26")
            self.assertEqual(len(b["asset_sha256"]), 64)
            self.assertEqual(man[b["git_dir"]]["bundle_sha256"], b["asset_sha256"])
            self.assertEqual(vr.git_bundle_fetch_plan(b, self.reg)["asset"], b["asset"])
            self.assertNotIn("nms-gamepass", b["git_dir"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
