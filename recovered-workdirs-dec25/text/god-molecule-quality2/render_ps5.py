"""God Molecule planet fly, PS5-gate quality pass (42s, 854x480, 24fps).
Same 6 seeded shots as render_fly.py. Upgrades: hero ship with trail and
banking, bilinear sampling everywhere (no square texels), multi-octave
ground detail + slope rock + scatter, Leonida facade/rooftop/street
detail, lighting pass (god rays, bloom, ACES, hemisphere bounce).
Renders cards + clean versions in one pass. Nosferatu bed.
Usage: render_ps5.py [all|segment A B OUTCARDS OUTCLEAN|mux|stills]
"""
import math, os, subprocess, sys, time
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
FPS = 24; DUR = 42.0; NF = int(DUR * FPS); SHOT = 7.0
MUSIC = "/home/hatch/workspace/god-molecule-promo-v4/nosferatu-t01.mp3"
OUTDIR = os.path.join(HERE, "render_ps5")
FINAL_CARDS = "/home/hatch/workspace/your_files/god-molecule-planets-fly-ps5gate-cards-dec19.mp4"
FINAL_CLEAN = "/home/hatch/workspace/your_files/god-molecule-planets-fly-ps5gate-clean-dec19.mp4"
# per-shot sun position (frame fraction) + post strength
POST = {
    "orbital":        dict(sun_xy=(0.13, 0.16), rays=0.40, bloom=0.30),
    "surface":        dict(sun_xy=(0.78, 0.30), rays=0.55, bloom=0.30),
    "city":           dict(sun_xy=(0.80, 0.40), rays=0.65, bloom=0.38),
    "orbital_trippy": dict(sun_xy=(0.13, 0.16), rays=0.40, bloom=0.34),
    "surface2":       dict(sun_xy=(0.30, 0.30), rays=0.50, bloom=0.30),
    "nested":         dict(sun_xy=(0.82, 0.22), rays=0.25, bloom=0.42),
}


def build():
    import planetgen as pg
    import scenes
    lush = pg.planet_spec(4217, "lush")
    sav = pg.planet_spec(9021, "savanna")
    crystal = pg.planet_spec(5150, "crystal"); crystal["ring"] = True
    violet = pg.planet_spec(7331, "violet_ocean")
    shots = [
        ("orbital", scenes.Orbital(lush, cx=560, cy=235, r=195, ship=True), lush, ""),
        ("surface", pg.Surface(sav, horizon=0.46, speed=0.06, sun_x=0.78), sav, ""),
        ("city", scenes.LeonidaCity(), None, "held Leonida layout · 40,750 footprints"),
        ("orbital_trippy", scenes.Orbital(crystal, cx=470, cy=240, r=170), crystal,
         "Xavier colour pass · non-canon"),
        ("surface2", pg.Surface(violet, horizon=0.48, speed=0.04, sun_x=0.30), violet, ""),
        ("nested", scenes.Micro("atoms", 4242, ["#ffd97a", "#5fd4ff", "#ff9a5f", "#b79aff"],
                                "#081426", "#241040"), None, "nested zoom · molecular layer"),
    ]
    return shots


def raw_frame(shots, t):
    """Shot frame with post grade, no card, no crossfade."""
    import planetgen as pg
    import scenes
    idx = min(int(t // SHOT), 5)
    local = max(0.0, t - idx * SHOT)
    kind, scene, spec, sub = shots[idx]
    if kind.startswith("orbital"):
        img = scene.frame(local, SHOT, zoom=0.35 if kind == "orbital_trippy" else 0.12)
        if kind == "orbital_trippy":
            img = scenes.hue_shift(img, 70 * math.sin(local * 0.6), sat=1.25)
    elif kind.startswith("surface"):
        img = scene.frame(local)
        if kind == "surface":
            im = Image.fromarray(pg.to_uint8(img)).convert("RGBA")
            sx = 854 * (0.18 + 0.55 * (local / SHOT)); sy = 150 + math.sin(local * 0.9) * 12
            scenes.paste_ship(im, sx, sy, 285, bank=math.sin(local * 0.7) * 8, t=local)
            img = np.asarray(im.convert("RGB")).astype(np.float32) / 255.0
    elif kind == "city":
        img = scene.frame(local, SHOT)
    else:
        img = scene.frame(local, SHOT)
        if local > 4.2:
            a = pg.smooth((local - 4.2) / 1.6)
            im = Image.fromarray(pg.to_uint8(img)).convert("RGBA")
            from PIL import ImageDraw
            d = ImageDraw.Draw(im, "RGBA")
            d.text((60, 170), "GOD MOLECULE", font=pg.font(58),
                   fill=(255, 240, 214, int(255 * a)))
            d.text((64, 246), "PROCEDURAL WORLDS · EVERY LAYER A WORLD",
                   font=pg.font(22), fill=(170, 225, 255, int(255 * a)))
            img = np.asarray(im.convert("RGB")).astype(np.float32) / 255.0
    return scenes.post_grade(img, **POST[kind])


def frame_pair(shots, t):
    """(cards, clean) uint8 frames; crossfade applied to both."""
    import planetgen as pg
    import scenes
    idx = min(int(t // SHOT), 5)
    local = t - idx * SHOT
    kind, scene, spec, sub = shots[idx]
    img = raw_frame(shots, t)
    remain = (idx + 1) * SHOT - t
    if idx < 5 and remain < 0.8:
        nxt = raw_frame(shots, t + remain + 0.01)
        u = pg.smooth((0.8 - remain) / 0.8)
        img = img * (1 - u) + nxt * u
    clean = pg.to_uint8(img)
    if spec is not None:
        cards_img = scenes.discovery_card(img, spec, local, sub)
    elif kind == "city":
        fake = dict(name="Leonida City", family="city", seed=613, flora_kind="palm")
        cards_img = scenes.discovery_card(img, fake, local, sub)
    else:
        fake = dict(name="Molecular Layer", family="nested", seed=4242, flora_kind="atom")
        cards_img = scenes.discovery_card(img, fake, local, sub)
    return pg.to_uint8(cards_img), clean


def _ffmpeg_pipe(out):
    return subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", "854x480", "-r", "24", "-i", "-", "-c:v", "libx264",
         "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", out],
        stdin=subprocess.PIPE)


def render_segment(a, b, out_cards, out_clean):
    shots = build()
    fc = _ffmpeg_pipe(out_cards); fl = _ffmpeg_pipe(out_clean)
    t0 = time.time()
    for i in range(a, b):
        cards, clean = frame_pair(shots, i / FPS)
        fc.stdin.write(np.ascontiguousarray(cards).tobytes())
        fl.stdin.write(np.ascontiguousarray(clean).tobytes())
        if (i - a) % 96 == 0:
            print(f"ps5 seg {a}-{b} frame {i} {time.time()-t0:.0f}s", flush=True)
    for p in (fc, fl):
        p.stdin.close(); p.wait()
    print("ps5 segment done", a, b, f"{time.time()-t0:.0f}s", flush=True)


def mux_one(pattern, final):
    segs = sorted(f for f in os.listdir(OUTDIR) if f.startswith(pattern) and f.endswith(".mp4"))
    lst = os.path.join(OUTDIR, pattern + "concat.txt")
    open(lst, "w").write("".join(f"file '{os.path.join(OUTDIR, s)}'\n" for s in segs))
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst,
           "-ss", "12", "-i", MUSIC,
           "-filter_complex",
           "[1:a]aresample=48000,atrim=0:42,asetpts=PTS-STARTPTS,volume=0.85,"
           "afade=t=in:st=0:d=2,afade=t=out:st=38:d=4,alimiter=limit=0.94[aout]",
           "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
           "-t", str(DUR), "-movflags", "+faststart", final]
    subprocess.run(cmd, check=True)
    print("final", final)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode == "segment":
        render_segment(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5])
    elif mode == "mux":
        mux_one("cards", FINAL_CARDS); mux_one("clean", FINAL_CLEAN)
    elif mode == "stills":
        shots = build()
        os.makedirs("/tmp/gmq/new", exist_ok=True)
        for t in [3.0, 10.0, 17.0, 24.0, 31.0, 38.5]:
            t0 = time.time()
            cards, clean = frame_pair(shots, t)
            Image.fromarray(cards).save(f"/tmp/gmq/new/f_{t}.png")
            Image.fromarray(clean).save(f"/tmp/gmq/new/clean_{t}.png")
            print("still", t, f"{time.time()-t0:.1f}s", flush=True)
    else:
        os.makedirs(OUTDIR, exist_ok=True)
        n = 4
        bounds = [round(i * NF / n) for i in range(n + 1)]
        env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
        procs = [subprocess.Popen(
            [sys.executable, os.path.abspath(__file__), "segment",
             str(bounds[s]), str(bounds[s + 1]),
             os.path.join(OUTDIR, f"cards{s}.mp4"),
             os.path.join(OUTDIR, f"clean{s}.mp4")], env=env) for s in range(n)]
        for p in procs:
            if p.wait() != 0:
                raise SystemExit("ps5 segment failed")
        mux_one("cards", FINAL_CARDS); mux_one("clean", FINAL_CLEAN)


if __name__ == "__main__":
    main()
