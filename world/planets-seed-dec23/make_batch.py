#!/usr/bin/env python3
"""Proof batch: 10,000 planets spread across the whole exact range
(index = i * 1,850,000 for i in 0..9999, so galaxies 0..1849 are all
sampled), generated twice, hashes must match. Plus edge cases, biome
distribution, and 12 diverse render picks."""
import collections, gzip, hashlib, json, pathlib
import planet_seed as ps

ROOT = pathlib.Path(__file__).resolve().parent
STRIDE = 1_850_000
indices = [i * STRIDE for i in range(10_000)]
assert indices[-1] <= ps.MAX_INDEX

def run(write=False):
    h = hashlib.sha256()
    biomes = collections.Counter()
    ringed = inhabited = 0
    grav, temp = [], []
    f = gzip.open(ROOT / "batch_10000.jsonl.gz", "wt") if write else None
    for i in indices:
        r = ps.generate(i)
        line = ps.canonical_bytes(r)
        h.update(line + b"\n")
        if f:
            f.write(line.decode() + "\n")
        biomes[r["biome"]] += 1
        ringed += r["ringed"]
        inhabited += bool(r["inhabitants"])
        grav.append(r["physics"]["gravity_ms2"])
        temp.append(r["physics"]["temperature_c"])
    if f:
        f.close()
    return h.hexdigest(), biomes, ringed, inhabited, grav, temp

h1, biomes, ringed, inhabited, grav, temp = run(write=True)
h2, *_ = run(write=False)

# diverse render picks: first scattered index per wanted biome + ringed
want = ["lush", "ocean", "fungal", "crystal", "ember", "frost",
        "jungle", "desert", "violet_ocean", "toxic", "storm", "barren"]
picks, seen = [], set()
probe = [6 + i * 977_777 for i in range(4000)] + [ps.MAX_INDEX]
for i in probe:
    r = ps.generate(i)
    if r["biome"] in want and r["biome"] not in seen:
        seen.add(r["biome"])
        picks.append({"index": i, "name": r["name"], "biome": r["biome"],
                      "ringed": r["ringed"],
                      "address_code": r["address"]["address_code"]})
    if len(picks) == len(want):
        break

edges = {}
for i in (0, 5, 6, ps.MAX_INDEX - 1, ps.MAX_INDEX):
    r = ps.generate(i)
    edges[str(i)] = {"name": r["name"], "biome": r["biome"],
                     "human_number": r["human_number"],
                     "address_code": r["address"]["address_code"]}
try:
    ps.generate(ps.TOTAL)
    rejected = False
except ValueError:
    rejected = True

# registry index demo: pinned six + render picks discovered
idx = ps.DiscoveryIndex(ROOT / "discovery_index.jsonl")
for i in range(6):
    idx.discover(i, by="pinned registry")
for p in picks:
    idx.discover(p["index"], by="proof batch Dec 23")

sample = [ps.generate(i) for i in [0, 1, 2, 3, 4, 5, 6, ps.MAX_INDEX]
          + [p["index"] for p in picks]]
(ROOT / "sample_records.json").write_text(json.dumps(sample, indent=1))

proof = {
    "total_planets_exact": ps.TOTAL,
    "index_range": f"0..{ps.MAX_INDEX}",
    "human_number_range": f"1..{ps.TOTAL}",
    "batch": {"count": 10000, "stride": STRIDE,
              "first_index": indices[0], "last_index": indices[-1],
              "sha256_run1": h1, "sha256_run2": h2,
              "identical": h1 == h2,
              "file": "batch_10000.jsonl.gz"},
    "biome_distribution_in_batch": dict(sorted(biomes.items())),
    "ringed_in_batch": ringed, "inhabited_in_batch": inhabited,
    "gravity_ms2_min_max": [min(grav), max(grav)],
    "temperature_c_min_max": [min(temp), max(temp)],
    "edges": edges,
    "index_18500000001_rejected": rejected,
    "render_picks": picks,
    "discovery_index_entries": len(idx.entries),
}
(ROOT / "proof/batch_proof.json").write_text(json.dumps(proof, indent=1))
print(json.dumps(proof, indent=1))
assert h1 == h2 and rejected and len(picks) == 12
