# Flatness/atmosphere gate: current mountain-depth clean (before) vs env-quality (after)
import subprocess, numpy as np, json, sys
def frames(path, times=(2, 6, 10, 14)):
    out = []
    for t in times:
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", path,
                            "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           capture_output=True)
        a = np.frombuffer(r.stdout, np.uint8)
        # infer size from probe
        out.append(a)
    return out
def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                        "-show_entries", "stream=width,height", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    w, h = map(int, r.stdout.strip().split(","))
    return w, h
def metrics(path):
    w, h = probe(path)
    ms = []
    for a in frames(path):
        im = a[:w*h*3].reshape(h, w, 3).astype(float) / 255
        lum = im @ [0.299, 0.587, 0.114]
        mx, mn = im.max(2), im.min(2)
        sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
        # Hasler & Suesstrunk colorfulness
        rg = im[..., 0] - im[..., 1]; yb = 0.5 * (im[..., 0] + im[..., 1]) - im[..., 2]
        colorf = np.sqrt(rg.std()**2 + yb.std()**2) + 0.3 * np.sqrt(rg.mean()**2 + yb.mean()**2)
        gx = np.abs(np.diff(lum, axis=1)).mean(); gy = np.abs(np.diff(lum, axis=0)).mean()
        sky = im[:h//3]; ground = im[h//2:]
        ms.append(dict(lum_mean=float(lum.mean()), lum_std=float(lum.std()),
                       lum_p5=float(np.percentile(lum, 5)), lum_p95=float(np.percentile(lum, 95)),
                       sat_mean=float(sat.mean()), colorfulness=float(colorf),
                       edge_energy=float(gx + gy),
                       sky_lum=float(sky.mean()), sky_sat=float(sat[:h//3].mean()),
                       ground_lum_std=float(ground.std()),
                       highlight_frac=float((lum > 0.92).mean())))
    return {k: float(np.mean([m[k] for m in ms])) for k in ms[0]}
if __name__ == "__main__":
    res = {"before_current_mountain_depth": metrics(sys.argv[1]),
           "after_env_quality": metrics(sys.argv[2])}
    print(json.dumps(res, indent=1))
    json.dump(res, open("gate_metrics.json", "w"), indent=1)
