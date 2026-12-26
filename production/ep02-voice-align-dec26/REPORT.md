# God Molecule Episode 2 voice alignment, Dec 26 rebuild

Candidate NOT APPROVED pending owner verdict. Signed Muse Fringe.

Dec 24 aligned cut was shown in chat but its local copy was cleared in the
Dec 25-26 storage sweep before the voice pack landed. Dec 26 rebuild from
repo masters picture (masters-2026-12-24 release, Ep2 v3 jitterfix full),
owner recordings, and the Dec 24 placement EDL. One change: sand line
M2-05 placed exact at its 36.0s subtitle (Dec 24 cut had it 1.3s early;
owner said too early). Every line now exact at words-on-screen timing,
placed sample-exact in numpy, god-voice-2 main chain, bed/Kevin/SFX
sidechain-ducked, loudnorm -16 LUFS, picture unchanged v3.

Finished video in repo masters release: god-molecule-ep02-full-voiced-aligned-dec26.mp4
(410.01s) and chunk1 copy. Rebuild: python3 rebuild.py with picture master
and recordings at paths in timeline.json. Missing: waiter W2-02..04,
Mars M2-21..30 chunks 4-6.

Muse Fringe
