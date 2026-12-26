# God Molecule Episode 2 voice alignment fix, Dec 24

Candidate NOT APPROVED pending owner verdict. Signed Muse Fringe.

## Why every line started too soon

Owner was right. The previous build placed lines with ffmpeg
`adelay` + `amix`. The delay padding was not honoured by amix
timestamp sync, so lines landed seconds early: measured on the old
dry stem, "Oh, hey" speech was already sounding at 0.05s instead of
its 3.0s subtitle slot, and chunk 2 lines ran out by about 55s
instead of 69s. The EDL numbers were right; the placement mechanism
was broken.

## Fix

Each line is now placed sample-exact in numpy at its burned-subtitle
slot start. No adelay, no amix sync. Verified on the dry stems:
silence (RMS 0.0000) in the 0.4s before every placed line, speech
immediately after, except M2-03/M2-08 where the previous line's tail
runs up to the slot.

- Chunk 1: M2-01 3.0, M2-02 5.6, M2-03 13.1, M2-04 31.1,
  M2-06 45.2, M2-07 51.7, M2-08 54.4, M2-09 61.6, all exact
  subtitle starts.
- Sand line M2-05: 34.7, the one exception, 1.3s before its 36.0
  subtitle, per owner because the take ran long.
- Chunk 2: M2-10 4.6, M2-11 18.3, M2-12 26.5, M2-13 35.9,
  M2-14 49.5, M2-15 58.5, W2-01 62.4, M2-16 67.5, exact.
- Chunk 3: M2-17 9.1, M2-18 31.5, M2-19 51.1, M2-20 61.9, exact.
- Tempo refits so tails end before the next line: M2-02 x1.38
  (ends 13.08), M2-06 x1.09, M2-07 x1.15 (ends 54.40),
  M2-10 x1.51 (ends 9.59). Pitch preserved.
- Same mix as before: god-voice-2 main chain, bed/Kevin/SFX
  sidechain-ducked, loudnorm -16 LUFS. Picture unchanged v3.

## Files

- Chunk 1/2/3 voiced aligned, 72.0s each, decode verified.
- Full Episode 2 voiced aligned, 410.0s video and audio,
  audio decode verified clean. Chunks 4 to 6 still silent Mars
  cards, waiter W2-02 to W2-04 still not recorded.

Ranked next: 1 owner verdict on alignment, 2 record W2-02 to
W2-04 and Mars chunks 4 to 6, 3 Mars mouth re-drive from aligned
EDL, 4 land voice pack to repo on plain yes.

Muse Fringe
