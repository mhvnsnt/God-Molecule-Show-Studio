"""Procedural planet fly / zoom proof (42s): seeded planets, ship travel,
surface exploration, held-layout city, nested molecular zoom, title.
Machinima / in-game feel: discovery HUD cards, ship billboard, camera moves.
Scored with Nosferatu bed. Usage: render_fly.py [all|segment A B OUT|mux]
"""
import math, os, subprocess, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
FPS = 24; DUR = 42.0; NF = int(DUR * FPS)
MUSIC = "/home/hatch/workspace/god-molecule-promo-v4/nosferatu-t01.mp3"
OUTDIR = os.path.join(HERE, "render_fly")
FINAL = "/home/hatch/workspace/your_files/god-molecule-procedural-planets-fly-dec19.mp4"
SHOT = 7.0  # 6 shots x 7s


def build():
    import planetgen as pg
    import scenes
    lush = pg.planet_spec(4217, "lush")
    sav = pg.planet_spec(9021, "savanna")
    crystal = pg.planet_spec(5150, "crystal"); crystal["ring"] = True
    violet = pg.planet_spec(7331, "violet_ocean")
    ember = pg.planet_spec(2718, "ember"); ember["ring"] = True; ember["moons"] = 0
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
    return shots, ember


def shot_frame(shots, ember, t):
    import planetgen as pg
    import scenes
    idx = min(int(t // SHOT), 5)
    local = t - idx * SHOT
    kind, scene, spec, sub = shots[idx]
    if kind.startswith("orbital"):
        img = scene.frame(local, SHOT, zoom=0.35 if kind == "orbital_trippy" else 0.12)
        if kind == "orbital_trippy":
            img = scenes.hue_shift(img, 70 * math.sin(local * 0.6), sat=1.25)
    elif kind.startswith("surface"):
        img = scene.frame(local)
        # ship cruising low over surface in first surface shot
        if kind == "surface":
            im = Image.fromarray(pg.to_uint8(img)).convert("RGBA")
            sx = 854 * (0.18 + 0.55 * (local / SHOT)); sy = 150 + math.sin(local * 0.9) * 12
            im.alpha_composite(pg.ship_sprite(200, bank=math.sin(local * 0.7) * 6),
                               (int(sx - 100), int(sy - 50)))
            img = np.asarray(im.convert("RGB")).astype(np.float32) / 255.0
    elif kind == "city":
        img = scene.frame(local, SHOT)
    else:  # nested molecular zoom: scale plate window inward via pan_zoom already; add title at end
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
    if spec is not None:
        img = scenes.discovery_card(img, spec, local, sub)
    elif kind == "city":
        fake = dict(name="Leonida City", family="city", seed=613, flora_kind="palm")
        img = scenes.discovery_card(img, fake, local, sub)
    elif kind == "nested":
        fake = dict(name="Molecular Layer", family="nested", seed=4242, flora_kind="atom")
        img = scenes.discovery_card(img, fake, local, sub)
    # crossfade to next shot
    remain = (idx + 1) * SHOT - t
    if idx < 5 and remain < 0.8:
        nxt = shot_frame_raw(shots, t + remain + 0.01)
        u = pg.smooth((0.8 - remain) / 0.8)
        img = img * (1 - u) + nxt * u
    return pg.to_uint8(img)


def shot_frame_raw(shots, t):
    """Next shot frame without its own crossfade (avoid recursion)."""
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
    elif kind == "city":
        img = scene.frame(local, SHOT)
    else:
        img = scene.frame(local, SHOT)
    return img


def render_segment(a, b, out):
    shots, ember = build()
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", "854x480", "-r", "24", "-i", "-", "-c:v", "libx264",
                           "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", out],
                          stdin=subprocess.PIPE)
    for i in range(a, b):
        ff.stdin.write(np.ascontiguousarray(shot_frame(shots, ember, i / FPS)).tobytes())
        if (i - a) % 96 == 0:
            print(f"fly seg {a}-{b} frame {i}", flush=True)
    ff.stdin.close(); ff.wait()
    print("fly segment done", a, b, flush=True)


def mux():
    segs = sorted(f for f in os.listdir(OUTDIR) if f.startswith("seg") and f.endswith(".mp4"))
    lst = os.path.join(OUTDIR, "concat.txt")
    open(lst, "w").write("".join(f"file '{os.path.join(OUTDIR, s)}'\n" for s in segs))
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst,
           "-ss", "12", "-i", MUSIC,
           "-filter_complex",
           "[1:a]aresample=48000,atrim=0:42,asetpts=PTS-STARTPTS,volume=0.85,"
           "afade=t=in:st=0:d=2,afade=t=out:st=38:d=4,alimiter=limit=0.94[aout]",
           "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
           "-t", str(DUR), "-movflags", "+faststart", FINAL]
    subprocess.run(cmd, check=True)
    print("final", FINAL)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode == "segment":
        render_segment(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    elif mode == "mux":
        mux()
    elif mode == "stills":
        shots, ember = build()
        os.makedirs("/tmp/gm_check/fly", exist_ok=True)
        for t in [3.0, 10.0, 17.0, 24.0, 31.0, 38.5]:
            Image.fromarray(shot_frame(shots, ember, t)).save(f"/tmp/gm_check/fly/fly_{t}.png")
            print("still", t)
    else:
        os.makedirs(OUTDIR, exist_ok=True)
        n = 4
        bounds = [round(i * NF / n) for i in range(n + 1)]
        env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
        procs = [subprocess.Popen([sys.executable, os.path.abspath(__file__), "segment",
                                   str(bounds[s]), str(bounds[s + 1]),
                                   os.path.join(OUTDIR, f"seg{s}.mp4")], env=env)
                 for s in range(n)]
        for p in procs:
            if p.wait() != 0:
                raise SystemExit("fly segment failed")
        mux()


if __name__ == "__main__":
    main()
