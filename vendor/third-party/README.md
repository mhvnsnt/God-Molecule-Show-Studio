# Vendor third-party packs Dec25 — Muse Fringe

Third-party/vendor material, **NOT owner work**. Owner Dec 25 22:14 CST verbatim: "Upload other people's stuff into my repos too".

Wiring order Dec 25 22:16 CST verbatim: "and all that stuff you're putting into God molecule wired up. All the stuff that's going into mendorfin wire it up. Don't just have it sitting in there stubbed or unused or unwired."

Release `vendor-thirdparty-dec25-2026-12-25`: 17 tar-per-dir assets, 9996 files / 1296432033 B, every tar digest sha256+size verified bad=[]. Attribution/license files preserved inside the tars; per-pack source/license/version/entrypoints in `REGISTRY.json`; every file member->sha256/size/tar in `MANIFEST.json`.

Wiring: `vendor_registry.py` is the loader/resolver (packs_for_consumer, resolve_entrypoints, fetch_plan, verify_extracted). Consumer configs `world/vendor-packs.json`, `tools/vendor-packs.json`, `production/ep02-voice-dec24/vendor-packs.json` enumerate the packs each area consumes. Gate `test_vendor_registry.py` proves counts exact, every pack wired to a consumer config, entrypoints resolve in the manifest, license files preserved, no secret/.git members. Run it from repo root: `python3 vendor/third-party/test_vendor_registry.py`.

Fetch a pack: `gh release download vendor-thirdparty-dec25-2026-12-25 --repo mhvnsnt/God-Molecule-Show-Studio --pattern <tar_asset>` then verify tar sha256 against REGISTRY.json and extracted files with verify_extracted(). Binaries that cannot run on the VM are pinned route + hash verify only, labeled exact per pack runtime field, never claimed running.

Excluded: secret `god-molecule-nms-gamepass-dec20` dir kept whole local, never read/uploaded. Nested `.git` internals not uploaded; repo URLs/HEADs in MANIFEST.json git_registry (secret dir excluded). Candidate NOT APPROVED; merged is not approved. Signed Muse Fringe.

## Residuals Dec25 late — Muse Fringe

Release `vendor-residuals-dec25-2026-12-25`: ep02-voice pylibs, wave4d turbo-int8 Whisper model, gta-nms residual runtimes, wave4c Chatterbox tokenizer source. Same registry/manifest/consumer/gate wiring; per-pack release field resolves fetch_plan. Credential-shaped files held local, named in MANIFEST.json residuals_held_local. Candidate NOT APPROVED.

## Nested .git bundles Dec26 — Muse Fringe

Owner Dec 26 07:58 CST verbatim: "Bundle the nested .git folders into the repo, then sweep local". Fresh yes Dec 26 09:39 CST verbatim: "Yes, bundle the 22 nested .git folders into the God Molecule repo despite the execution-risk check, then sweep local".

Release `vendor-gitbundles-dec26-2026-12-26`: 22 assets (11 git bundle --all full clones, 11 tar exact .git for partial/promisor clones), registry set 1,323 files / 1,116,187,784 B. Wired: REGISTRY.json git_bundles + MANIFEST.json git_registry bundle fields + vendor_registry.py git_bundles()/git_bundle_fetch_plan() + tools/vendor-packs.json consumer (nested-git-bundles-dec26) + gate test exact 22. Restore: bundle -> git clone <asset> <dir>; tar -> extract and move .git into place (partial clone exact as preserved, promisor remote in config). Secret scan configs + asset bytes hits 0; 9 NMS secret files and chimera secret .git held local untouched, never uploaded. Candidate NOT APPROVED; merged is not approved. Signed Muse Fringe.
