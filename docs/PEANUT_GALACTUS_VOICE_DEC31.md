# Peanut / Galactus voice chain, Dec 31 2026, Muse Fringe

Owner direction Dec 31 2026: Peanut's actor wants a deep Thanos-type vocal chain.
He introduces himself verbatim: "I am Galactus."
Character is referred to as Peanut, and also as Galactus; some people call him
Galactus and he may be called Galactus in the show. Model talk may still say Peanut.
Collision-jaw Dec22 video is the cleanest Peanut model video so far (owner Dec 31),
not perfectly clean; mouth topology rebuild ordered same day.

Chains in voice/chains/chains.json, recall by name:
- peanut-galactus: pitch 0.82 (about 3.4 semitones down, tempo unchanged),
  octave sub layer, formant/body layer, chest bass, parallel gravel saturation,
  short hall, compressor, limiter, loudnorm -16 LUFS.
- peanut-galactus-deep: pitch 0.74 (about 5.2 semitones), more sub/gravel/hall.

Status: CHAIN READY, WAITING ON ACTOR RECORDING. Example files use a placeholder
test voice only, not Peanut's voice. When the recording arrives, run:
python3 voice/chains/apply_chain.py peanut-galactus in.wav out.wav
then tune pitch/sub level to the real voice before locking.


LOCKED Dec 31 2026: owner picked the deep chain on the actor real recording. Canonical name: galactus. Run: python3 voice/chains/apply_chain.py galactus in.wav out.wav. Whole line uncut, breaths kept, unless owner says cut.
