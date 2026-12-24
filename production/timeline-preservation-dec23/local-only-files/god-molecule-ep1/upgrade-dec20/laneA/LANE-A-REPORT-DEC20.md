# God Molecule exact upgrade lane A (Dec 20)
Steer: CONTEXT_AUDIT_DEC20 + owner corrections 01:05-01:08 CST. Double Mars head = FEATURE dimensional thought projection, kept exactly, upgraded around. Mars floating head, no body. Existing held rigs only (mars_rig/kevin_rig npz, raster3fast), no new art, no background swap/grade called upgrade.

Output: your_files/god-molecule-upgradeA-kevin-mars-traversal24-dec20.mp4 (23.46s, 1280x360 side-by-side, 24fps native, 563 frames, H264+AAC, faststart, decode OK, 6.9MB) + god-molecule-upgradeA-kevin-mars-traversal24-contact-dec20.png. Clean after-only chunk: god-molecule-ep1/upgrade-dec20/laneA/after.mp4 (854x480).
Scene/dialogue exact: Mars line08 swallowed Kevin/mapping district, line09 mayor, Kevin locked am_michael line. Mars God Voice 2 mastered, exact subtitles (guy named Kevin as scene subtitle; transcript god/guy owner ear-check still flagged).

Upgrades:
- Double-head projection KEPT: giant front Mars head re-rendered from same rig behind foreground profile Mars + Kevin, same lip sync, slow parallax vs foreground. Before side shows Lane B masked version for comparison.
- Traversal: camera tracks alongside with azimuth swing, characters translate/bob through starfield, 3 star depth layers + near streaks pass at depth-different rates, projection parallax slower. Not plate push-in.
- Phoneme native24: Rhubarb phonetic cues Mars line08+09 (63 cues, new) + Kevin held cues (47), sampled every 24fps frame, 35ms articulator smoothing. Was 12fps word-timed.
- Kevin shirt: weight fix in static-laneA/skin.bin (shirt-core arm weight feather-transferred to spine, 110-iteration Laplacian smoothing over shirt/shoulder band; core arm weight 0.0247->0.0133, shoulder edge weight-gradient mean 0.0256->0.0185) + arms held clear of shirt sides (measured forearm/shirt <8mm contacts 75->30 relaxed, 76->24 gesture at tested offset; shipped slightly softer offset for natural pose).

Honest remaining: shoulder gradient p95 rose (0.052->0.073, smoothing boundary), arms still somewhat stiff/out, starfield sparser than before plate, before side freezes last ~4s (19s source vs 23.4s after), Kevin gesture still brings forearm near shirt. Owner verdict pending. Next ranked: 1) owner verdict on arm pose/projection scale, 2) apply static-laneA weights + native24 cues to gapB3d Kevin chunk04 re-render, 3) feather smoothing boundary to fix p95, 4) denser starfield to match plate.
Build: render_laneA.py, mars_line08/09_rhubarb.json, shirt_metrics.json in this folder.
