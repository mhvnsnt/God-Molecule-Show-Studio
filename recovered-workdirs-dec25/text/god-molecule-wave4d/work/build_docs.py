import json, os, hashlib
BASE=os.path.expanduser("~/workspace/god-molecule-wave4d/work")
RT=os.path.join(BASE,"repo-tree")
tr=json.load(open(os.path.join(BASE,"transcript_raw.json")))
edl=json.load(open(os.path.join(BASE,"edl.json")))
tl=json.load(open(os.path.join(BASE,"promo_timeline.json")))
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda:f.read(1<<20),b''): h.update(c)
    return h.hexdigest()
def srt_time(t):
    ms=int(round(t*1000)); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
# SRT on promo sequence timeline (corrected owner script phrases)
with open(os.path.join(RT,"voice/mars/owner-lines/transcript.srt"),"w") as f:
    for i,s in enumerate(tl["subs"],1):
        f.write(f"{i}\n{srt_time(s['start'])} --> {srt_time(s['end'])}\n{s['text']}\n\n")
OWNER={
1:'"Oh yeah what the fuck is this? Oh hey, I didn\'t see you there. How long were you there? I was just busy working on a couple things. The universe is vast and expansive. Let me show you. So this is the inside of my head, and these are my thoughts, and those over there, those are my ideas — you don\'t want to mess with those."',
2:'"Oh shit. Don\'t tell me. He\'s right behind me, isn\'t he? My deepest, darkest fears. Yeah, let\'s just ignore that."',
3:'"Okay now that we\'ve gotten away from that and avoided that bullshit, back to what I was saying: the world is just worlds on top of worlds on top of thoughts on top of ideas on top of imagination, and it all starts with one little spark within an atom, on an atomic scale — the molecule."',
4:'"And all of this is just to tell you, I know nothing. What you\'re looking at right now, it\'s nothing. It doesn\'t exist. I\'m not real. But that doesn\'t change one thing. You are. And I know it."'}
md=[]
md.append("# Mars owner lines L1-L4 — transcript (Dec 19, 2026)\n")
md.append("Owner-recorded improvised PROMO lines (owner Dec19 04:57-04:58: labelled line1/2/3/4, "
          "lip-sync + scenes; PROMO scene, not Episode 1 — Ep1 reuses ALL promo scenes extended). "
          "Mars voice = owner recorded voice, never TTS-replaced. Kokoro Mars provisional "
          "(am_fenrir) is superseded for these lines.\n")
md.append(f"Transcription: {tr['model']}. Word timestamps in `transcript_whisper.json`; "
          "promo-timeline phrases in `promo_timeline.json`; subtitles `transcript.srt` "
          "(sequence timeline, corrected owner script).\n")
md.append("## Differences Whisper vs owner script (honest)\n")
md.append("- File split differs from script grouping: the \"inside of my head / thoughts / ideas\" "
          "passage is the START of the line-2 file, not the end of line 1. Line 1 ends at \"Let me show you.\"\n"
          "- Line 1 also contains an extra improvised \"Oh— oh, what?\" (~13.5s) before \"Oh, hey\" that is "
          "not in the owner script; kept in the promo cut and subtitles.\n"
          "- Quiet phrases Whisper VAD pass dropped/mis-timed (recovered from a raw no-VAD pass + energy "
          "anchors, kept in the edit, timings estimated): L1 opening \"what the fuck is this\", \"Oh, hey\", "
          "\"How long were you there\"; L2 \"Oh\" before \"shit\"; L4 \"I know\" (before \"nothing\"), "
          "\"But that doesn't\" (before \"change one thing\"), \"And\" (before \"I know it\").\n"
          "- Whisper mishears in one pass: \"vast and expensive\" for \"vast and expansive\" (VAD pass heard "
          "\"expansive\" correctly); \"Um, yeah\" vs owner \"Oh yeah\".\n"
          "- Non-speech/background stretches excluded from the master edit (see `edl.json` keep ranges): "
          "notably L1 ~4.8-13.3s background/working sounds and loud tails after final words (L4 ~33s).\n")
for ln in range(1,5):
    v=tr["lines"][str(ln)]
    md.append(f"\n## Line {ln} — `{v['file']}` (raw {v['duration']}s, mastered {edl[str(ln)]['mastered_duration']}s)\n")
    md.append(f"Owner script: {OWNER[ln]}\n")
    md.append("Whisper segments (raw timeline):\n")
    for s in v["segments"]:
        md.append(f"- [{s['start']:.2f}-{s['end']:.2f}] {s['text']}")
    md.append("\nPromo phrases (sequence timeline):\n")
    for s in tl["subs"]:
        if s["line"]==ln: md.append(f"- [{s['start']:.2f}-{s['end']:.2f}] {s['text']}")
open(os.path.join(RT,"voice/mars/owner-lines/TRANSCRIPT.md"),"w").write("\n".join(md)+"\n")

# manifest
files=[]
for root,_,fns in os.walk(os.path.join(RT,"voice/mars/owner-lines")):
    for fn in sorted(fns):
        p=os.path.join(root,fn); rel=os.path.relpath(p,RT)
        files.append({"path":rel,"bytes":os.path.getsize(p),"sha256":sha(p)})
manifest={"date":"2026-12-19","wave":"wave4D Mars owner voice promo",
 "mars_voice":"owner recorded voice; never TTS replace; Kokoro Mars provisional superseded for L1-L4",
 "kevin_voice_lock":"Kokoro am_michael speed 0.95 APPROVED, unchanged (voice/check_kevin_voice_gate.py)",
 "mastering":"pause-trim EDL (edl.json) -> HPF70 -> afftdn denoise -> de-ess -> EQ -> 3:1 compression -> "
             "cosmic convolution reverb 12% wet/45ms predelay (voice front) -> two-pass loudnorm -14 LUFS, "
             "limiter -1.5dBTP",
 "loudness":{str(i):edl[str(i)]["final_measure"] for i in range(1,5)},
 "sequence":{"duration_s":edl["sequence"]["duration"],"offsets":edl["sequence"]["offsets"],
             "final_measure":edl["sequence"]["final_measure"]},
 "files":files}
json.dump(manifest,open(os.path.join(RT,"voice/mars/owner-lines/manifest.json"),"w"),indent=1)

# voices.json updated
voices={"engine":"kokoro-82m-v1.0-int8-onnx","license":"Apache-2.0",
 "weights":{"model":"voice/kokoro/kokoro-v1.0.int8.onnx",
   "model_sha256":"6e742170d309016e5891a994e1ce1559c702a2ccd0075e67ef7157974f6406cb",
   "voices":"voice/kokoro/voices-v1.0.bin",
   "voices_sha256":"bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d"},
 "characters":{
  "kevin":{"voice":"am_michael","speed":0.95,"status":"APPROVED default","approved_by":"owner",
    "approved_at":"2026-12-19 04:43 CST",
    "owner_words":"That's works don't regress his voice or voice weights.",
    "lock":"Never re-download, replace, swap or regress Kevin voice/weights without owner ear pick. Candidate A/Bs (e.g. Chatterbox) are candidates only.",
    "ab_alternates_candidate_only":["am_puck","am_adam"]},
  "mars":{"voice":"owner recorded voice (L1-L4 promo lines, voice/mars/owner-lines/)",
    "status":"OWNER VOICE — never TTS replace these lines",
    "owner_at":"2026-12-19 04:56-04:58 CST",
    "superseded":"Kokoro provisional am_fenrir (ab bm_george/am_onyx) superseded for owner-recorded lines; "
                 "Kokoro Mars remains provisional candidate only for any future unrecorded lines, owner ear pick required"}}}
os.makedirs(os.path.join(RT,"voice"),exist_ok=True)
json.dump(voices,open(os.path.join(RT,"voice/voices.json"),"w"),indent=2)

# transcription manifest
tm={"model":"Whisper large-v3-turbo (OpenAI, MIT) via faster-whisper/CTranslate2 int8",
 "weights_repo":"Zoont/faster-whisper-large-v3-turbo-int8-ct2",
 "model_bin_bytes":814054531,
 "model_bin_sha256":"7482f978f9493b93b3d0bf68a148a1a62ca02547e8ee981358ff8ef2de8a9418",
 "stored_once":"~/workspace/god-molecule-wave4d/work/models/turbo-int8/ (814MB exceeds GitHub 100MB/file; "
               "manifest+hash landed in repo, weights held once on workspace, verify sha256 before use, "
               "re-pull from weights_repo only if missing)",
 "runtime":"faster-whisper 1.2.1, CPU int8, beam 5, word timestamps, Silero VAD + raw no-VAD recovery pass",
 "cpu_note":"shared 1.5-CPU VM under multi-lane contention: 63-167s per line VAD pass"}
json.dump(tm,open(os.path.join(RT,"voice/transcription/manifest.json"),"w"),indent=1)
open(os.path.join(RT,"voice/transcription/README.md"),"w").write(
 "# Transcription weights (stored once)\n\n"+json.dumps(tm,indent=1)+"\n")
print("docs ok",len(files),"files")
