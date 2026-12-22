#!/usr/bin/env python3
"""God Molecule lane D: planet colors registry + segmented recolor proof.
Source stills: world-v4 contact sheet surface column (existing material).
Method: luminance-preserving palette map per semantic zone (sky by height,
water/flora by source hue, ground = remainder). Designed, not hue-shift.
Canon: NONCANONICAL INTENTIONAL, pending owner verdict.
"""
import colorsys, hashlib, json, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HOME = os.path.expanduser("~")
SRC = f"{HOME}/workspace/your_files/god-molecule-world-v4-contact-dec21.jpg"
OUTDIR = f"{HOME}/workspace/god-molecule-planet-colors-dec21"
PACK = f"{OUTDIR}/pack"
YF = f"{HOME}/workspace/your_files"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def hx(h): return tuple(int(h[i:i+2], 16) / 255 for i in (1, 3, 5))
def hsv_of(h): return colorsys.rgb_to_hsv(*hx(h))

PLANETS = [
 dict(seed=20261, name="Luph-73", family="lush", g=0.97, air="N2/O2", weather="rain", ring=False,
   palette=dict(ground="#E86AA8", ground_shadow="#9E3A6E", sky_zenith="#14965E", sky_horizon="#8FE3A8",
     atmosphere_fog="#CFF7D8", water="#12B5C9", flora="#0E7A4D", flora_accent="#FFD23F",
     fauna_body="#FFF3D6", fauna_accent="#7A2E8F", fauna_eye="#1A1023"),
   sky_mech="Rayleigh scattering (N2/O2, blue) carved into a green window: ozone Chappuis band absorbs orange-red, trace NO2 + spore/pollen Mie haze absorbs blue-violet; what survives to the eye is green. Real version = pale mint at horizon (seen on Earth in severe storms); cartoon pushes it to full canopy green.",
   ground_mech="Pink ground: rhodochrosite (MnCO3) + rose-quartz sand + bacteriorhodopsin halophile mats in wet soil. Bacteriorhodopsin is a real purple-pink photosynthetic pigment (retinal-based, pre-chlorophyll Earth). Wet rain climate spreads the mats as ground cover, not patches.",
   water_mech="Cyan water: pure-water absorption (red absorbed first) + dissolved copper carbonate traces shifting blue toward teal.",
   flora_mech="Deep green flora keeps chlorophyll; yellow accent flowers read against pink ground (complementary pop).",
   exaggeration=2.6, src_water_hue=(0.48, 0.68)),
 dict(seed=20262, name="Simidr-19", family="savanna", g=0.84, air="N2/O2 + dust", weather="dust", ring=False,
   palette=dict(ground="#E87A8A", ground_shadow="#9E3A4A", sky_zenith="#3A9E3A", sky_horizon="#E8F2A0",
     atmosphere_fog="#F2E8B8", water="#1FA8A0", flora="#A85A12", flora_accent="#5A7A1E",
     fauna_body="#E8D8B0", fauna_accent="#8A3A1E", fauna_eye="#1A1023"),
   sky_mech="Dust Mie scattering: sub-micron iron-oxide dust forward-scatters and reddens direct sun, while the diffuse sky away from sun loses blue to dust absorption and red to ozone Chappuis -> yellow-green savanna sky. Dustier = greener-yellow, so weather drives sky color.",
   ground_mech="Peach-pink ground: hematite (Fe2O3) diluted in pale quartz sand = pink-orange, same pigment family as Mars red but washed out by rain seasons and pale parent rock.",
   water_mech="Teal waterholes: shallow water over pale pink sand mixes cyan absorption with pink bottom reflectance.",
   flora_mech="Amber dry grass (carotenoids after chlorophyll shutdown in dry season) + olive shrubs; amber on peach-pink separates by value, not hue.",
   exaggeration=2.2, src_water_hue=(0.45, 0.68)),
 dict(seed=20263, name="Thokaor-23", family="violet ocean", g=1.14, air="N2/O2 heavy, humid", weather="heavy rain", ring=False,
   palette=dict(ground="#C94F8E", ground_shadow="#6E2450", sky_zenith="#6FCF3A", sky_horizon="#D8F7A8",
     atmosphere_fog="#E8F7C9", water="#7A3AE0", flora="#12C9B0", flora_accent="#FF5A8A",
     fauna_body="#B8F7FF", fauna_accent="#FF5A8A", fauna_eye="#140A24"),
   sky_mech="Chartreuse sky: thick humid air (1.14g, deep Rayleigh column) + dense ozone layer absorbing orange-red (Chappuis) + water-vapour continuum absorbing deep red; blue is eaten by Mie rain haze, leaving lime green. Heaviest air of the six = most saturated green.",
   ground_mech="Magenta-pink shores: purple sulfur bacteria + rhodochrosite muds at the violet-ocean edge; ground is the ocean pigment's land cousin, designed as one family.",
   water_mech="Violet ocean (kept from world-v4 identity): retinal/bacteriorhodopsin plankton blooms absorb green, reflect red+blue = violet. Real halophile blooms turn lakes exactly this pink-violet.",
   flora_mech="Cyan-teal flora: phycocyanin-dominant photosynthesis (blue-green algae pigment) harvesting the green sky light the ocean rejects.",
   exaggeration=2.8, src_water_hue=(0.68, 0.92)),
 dict(seed=20264, name="Ylaeio-2", family="crystal", g=0.65, air="thin CO2/Ar/He", weather="thin, clear", ring=False,
   palette=dict(ground="#E87AA8", ground_shadow="#9E4470", sky_zenith="#0E8A6E", sky_horizon="#A8F2D0",
     atmosphere_fog="#D8F7EA", water="#3AC9E8", flora="#D95F9E", flora_accent="#8A6AE0",
     fauna_body="#E8F7FF", fauna_accent="#E86AA8", fauna_eye="#10202A"),
   sky_mech="Deep teal-green sky: thin air = weak Rayleigh (dark zenith like high altitude), plus permanent oxygen airglow at 557.7nm (the exact green of aurora) and argon emission lines; low gravity lets the airglow layer sit visible all day.",
   ground_mech="Pale rose crystal ground: rose quartz + kunzite (pink spodumene, manganese-tinted) crystal fields; pink is mineral, not soil, so it sparkles and stays clean in thin air.",
   water_mech="Icy cyan meltwater: pure-water red absorption, no plankton tint in thin cold air.",
   flora_mech="Pink crystal flora: kunzite/rose-quartz growths as the 'plants', lavender amethyst accent tips; flora and ground are one crystal family so the whole landmass reads pink against cyan water and teal-green sky.",
   exaggeration=2.0, src_water_hue=(0.48, 0.68)),
 dict(seed=20265, name="Lukaph-62", family="ember ringed", g=1.28, air="CO2/SO2", weather="ash", ring=True,
   palette=dict(ground="#D94F6A", ground_shadow="#7A1E2E", sky_zenith="#8AC91A", sky_horizon="#F2E86A",
     atmosphere_fog="#F7F2B8", water="#0E6E6E", flora="#F27A1A", flora_accent="#FFD23F",
     fauna_body="#2A1A12", fauna_accent="#FFD23F", fauna_eye="#FF3A2E"),
   sky_mech="Acid green-yellow sky: SO2 absorbs blue/UV strongly, sulfur aerosol Mie haze scatters yellow-green, CO2 column deepens it (1.28g). Same family as Venus yellow + sulfur chemistry, pushed green. Ash falls tint the horizon sulfur-yellow.",
   ground_mech="Ember pink-red ground: hematite ash + sulfur-stained basalt; pink-red is iron oxide at high concentration, darkened by fresh ash in shadow areas.",
   water_mech="Dark teal acid lakes: dissolved copper/iron sulfates (copper sulfate is blue, iron sulfate green) in acid water = deep teal, steaming edges.",
   flora_mech="Ember-orange flora: carotenoid-heavy heat flora, orange against pink-red ground separates by saturation + dark fauna silhouettes carry readability.",
   exaggeration=2.4, src_water_hue=(0.45, 0.68)),
 dict(seed=20266, name="Ekmi-9", family="frost ringed", g=0.72, air="N2/CH4", weather="snow", ring=True,
   palette=dict(ground="#F2A8C4", ground_shadow="#B86A8E", sky_zenith="#1FA88A", sky_horizon="#C9F7E8",
     atmosphere_fog="#E8F7F2", water="#1A5AC9", flora="#1E7A66", flora_accent="#E88AB0",
     fauna_body="#FFFFFF", fauna_accent="#3A6EA8", fauna_eye="#0A1420"),
   sky_mech="Mint-green sky: methane absorbs red (CH4 bands, why Neptune/Uranus are blue-green and Titan haze is orange); here cold N2/CH4 air with ice-crystal Mie scattering flips Titan orange to mint. Ring shadow bands cross the sky pale.",
   ground_mech="Pink snow: snow algae (Chlamydomonas nivalis, real 'watermelon snow' on Earth) blooms pink-red in the snowpack; designed as full pink snowfields, not patches. Coldest planet, softest pink.",
   water_mech="Deep blue melt lakes: pure-water absorption at depth, no sediment, strongest blue of the six against pink snow.",
   flora_mech="Frost-teal flora + pink coral accents: teal conifer-analogues with algae-pink new growth matching the snow.",
   exaggeration=2.3, src_water_hue=(0.48, 0.70)),
]

def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def recolor(crop, planet):
    """Segmented luminance-preserving palette map."""
    pal = planet["palette"]
    arr = np.asarray(crop).astype(np.float32) / 255.0
    h_img, w_img = arr.shape[:2]
    hsv = np.asarray(crop.convert("HSV")).astype(np.float32) / 255.0
    H, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    y = np.linspace(0, 1, h_img)[:, None] * np.ones((1, w_img), np.float32)
    lum = arr @ np.array([0.2126, 0.7152, 0.0722], np.float32)

    # --- zone weights (soft masks, designed segmentation) ---
    sky_w = 1.0 - smoothstep(0.30, 0.46, y)
    lo, hi = planet["src_water_hue"]
    water_hue = smoothstep(lo - 0.05, lo + 0.03, H) * (1 - smoothstep(hi - 0.03, hi + 0.05, H))
    water_w = water_hue * smoothstep(0.18, 0.35, S) * smoothstep(0.28, 0.42, y)
    flora_hue = smoothstep(0.13, 0.20, H) * (1 - smoothstep(0.42, 0.50, H))
    flora_w = flora_hue * smoothstep(0.15, 0.32, S) * (1 - smoothstep(0.55, 0.78, V)) * smoothstep(0.30, 0.44, y)
    if planet["seed"] == 20263:  # violet ocean: flora is teal in source
        flora_w = smoothstep(0.40, 0.47, H) * (1 - smoothstep(0.55, 0.62, H)) * smoothstep(0.2, 0.4, S) * smoothstep(0.30, 0.44, y)
    if planet["seed"] in (20265,):  # ember flora yellow-green in source
        flora_w = smoothstep(0.10, 0.16, H) * (1 - smoothstep(0.30, 0.38, H)) * smoothstep(0.25, 0.45, S) * smoothstep(0.34, 0.48, y)
    ground_w = np.clip(1.0 - sky_w - water_w - flora_w, 0, 1) * smoothstep(0.24, 0.38, y)
    # renormalize so every pixel is fully painted (no accidental leftover patches)
    tot = sky_w + water_w + flora_w + ground_w + 1e-6
    sky_w, water_w, flora_w, ground_w = [w / tot for w in (sky_w, water_w, flora_w, ground_w)]

    def zone_color(hexcol, v_lo=0.30, v_hi=1.0, s_scale=1.0):
        th, ts, tv = hsv_of(hexcol)
        v_new = v_lo + (v_hi - v_lo) * np.clip(V * 1.05, 0, 1)
        s_new = np.clip(ts * s_scale * (0.72 + 0.55 * S), 0, 1)
        # hsv->rgb vectorized
        i = np.floor(th * 6) % 6; f = th * 6 - np.floor(th * 6)
        p = v_new * (1 - s_new); q = v_new * (1 - f * s_new); t = v_new * (1 - (1 - f) * s_new)
        rgb = np.stack([v_new, t, p], -1) if i == 0 else np.stack([q, v_new, p], -1) if i == 1 else \
              np.stack([p, v_new, t], -1) if i == 2 else np.stack([p, q, v_new], -1) if i == 3 else \
              np.stack([t, p, v_new], -1) if i == 4 else np.stack([v_new, p, q], -1)
        return rgb.astype(np.float32)

    # sky: zenith->horizon gradient, cloud luminance detail preserved
    zen, hor = np.array(hx(pal["sky_zenith"]), np.float32), np.array(hx(pal["sky_horizon"]), np.float32)
    t = np.clip(y / 0.46, 0, 1)[..., None]
    sky_rgb = (zen[None, None, :] * (1 - t) + hor[None, None, :] * t)
    sky_rgb = np.clip(sky_rgb * (0.72 + 0.55 * lum[..., None]), 0, 1)
    # ground: shadow->base by value so terrain shading survives
    g_base, g_sh = np.array(hx(pal["ground"]), np.float32), np.array(hx(pal["ground_shadow"]), np.float32)
    gt = np.clip((V - 0.15) / 0.75, 0, 1)[..., None]
    ground_rgb = np.clip((g_sh[None, None, :] * (1 - gt) + g_base[None, None, :] * gt) * (0.82 + 0.38 * lum[..., None]), 0, 1)

    out = (sky_rgb * sky_w[..., None] + zone_color(pal["water"], 0.35, 1.0) * water_w[..., None]
           + zone_color(pal["flora"], 0.22, 0.78) * flora_w[..., None]
           + ground_rgb * ground_w[..., None])
    # atmospheric perspective: fog band at horizon (designed, kills hard pink stripe)
    fog = np.array(hx(pal["atmosphere_fog"]), np.float32)
    fog_w = (np.exp(-((y - 0.42) / 0.085) ** 2) * 0.52 * smoothstep(0.30, 0.42, y))[..., None]
    out = out * (1 - fog_w) + fog[None, None, :] * fog_w
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))

def metrics(before, after):
    def stats(im):
        hsv = np.asarray(im.convert("HSV")).astype(np.float32) / 255.0
        H, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
        h = H.shape[0]
        top, bot = slice(0, h // 3), slice(h * 55 // 100, h)
        green_top = float(((H[top] > 0.19) & (H[top] < 0.47) & (S[top] > 0.18)).mean())
        pink_bot = float((((H[bot] > 0.83) | (H[bot] < 0.045)) & (S[bot] > 0.18)).mean())
        return dict(mean_sat=round(float(S.mean()), 3), mean_val=round(float(V.mean()), 3),
                    green_sky_frac=round(green_top, 3), pink_ground_frac=round(pink_bot, 3),
                    sat_p90=round(float(np.percentile(S, 90)), 3))
    b, a = stats(before), stats(after)
    # sky vs ground colour distance (RGB euclidean, 0-441) + luminance contrast
    arr = np.asarray(after).astype(np.float32); h = arr.shape[0]
    sky_m = arr[:h//4].reshape(-1, 3).mean(0)
    # ground mean = pink-classified pixels in lower half (water-heavy frames
    # would otherwise measure sky-vs-water, not sky-vs-pink-ground)
    hsv_a = np.asarray(after.convert("HSV")).astype(np.float32) / 255.0
    pink_mask = ((hsv_a[..., 0] > 0.83) | (hsv_a[..., 0] < 0.045)) & (hsv_a[..., 1] > 0.18)
    pink_mask[:h//2] = False
    gnd_m = arr[pink_mask].mean(0) if pink_mask.sum() > 100 else arr[h*3//4:].reshape(-1, 3).mean(0)
    de = float(np.linalg.norm(sky_m - gnd_m))
    lum = lambda c: float(c @ np.array([0.2126, 0.7152, 0.0722]))
    ratio = (max(lum(sky_m), lum(gnd_m)) + 12.75) / (min(lum(sky_m), lum(gnd_m)) + 12.75)
    gate = dict(no_flatten_sat=a["mean_sat"] >= b["mean_sat"] * 0.92,
                green_sky=a["green_sky_frac"] >= 0.50, pink_ground=a["pink_ground_frac"] >= 0.22,
                sky_ground_separation=de >= 65)
    return b, a, dict(sky_ground_rgb_dist=round(de, 1), sky_ground_lum_ratio=round(ratio, 2),
                      gate=gate, gate_pass=all(gate.values()))

def contrast_ratio(h1, h2):
    def lum(h):
        c = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in hx(h)]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    l1, l2 = sorted([lum(h1), lum(h2)], reverse=True)
    return round((l1 + 0.05) / (l2 + 0.05), 2)

def main():
    os.makedirs(PACK, exist_ok=True)
    sheet = Image.open(SRC).convert("RGB")  # 1280x2520, 7 rows x 360, label ~28px
    rows, proofs = [], []
    for idx, p in enumerate(PLANETS):
        y0 = idx * 360
        crop = sheet.crop((640, y0, 1280, y0 + 332))  # surface still, existing material
        after = recolor(crop, p)
        b, a, m = metrics(crop, after)
        pal = p["palette"]
        rows.append(dict(seed=p["seed"], name=p["name"], family=p["family"], gravity_g=p["g"],
            atmosphere=p["air"], weather=p["weather"], ring=p["ring"], palette=pal,
            mechanisms=dict(sky=p["sky_mech"], ground=p["ground_mech"], water=p["water_mech"], flora=p["flora_mech"]),
            cartoony_exaggeration_factor=p["exaggeration"],
            readability=dict(fauna_vs_ground_contrast=contrast_ratio(pal["fauna_body"], pal["ground"]),
                             fauna_accent_vs_sky_contrast=contrast_ratio(pal["fauna_accent"], pal["sky_zenith"]),
                             note="Kevin/Mars silhouettes: keep dark outline + pale rim; fauna body chosen to contrast pink ground, accent to contrast green sky."),
            saturation_targets=dict(mean_sat_min=0.32, sat_p90_min=0.55, rule="no-flatten: recolored mean saturation >= 92% of world-v4 still; measured green-sky vs pink-ground pixel RGB dist >= 65 (horizon fog intentionally pale)"),
            measured=dict(before=b, after=a, **m),
            canon_status="NONCANONICAL INTENTIONAL - owner direction Dec 21 (pink ground, green skies, scientific but cartoony), pending owner verdict. Designed palettes, NOT the accidental pink patches killed in Godot PR #109."))
        proofs.append((p, crop, after))
        print(p["name"], "before", b, "after", a, m)

    # ---- contact sheet: before | after | swatches ----
    W, RH, HEAD = 1280, 292, 64
    sheet_out = Image.new("RGB", (W, HEAD + RH * 6), (12, 12, 18))
    d = ImageDraw.Draw(sheet_out)
    d.text((16, 10), "GOD MOLECULE - PLANET COLORS  pink ground / green sky, scientific but cartoony", font=ImageFont.truetype(BOLD, 21), fill=(255, 255, 255))
    d.text((16, 36), "NONCANONICAL INTENTIONAL - pending owner verdict  |  left: world-v4 still   middle: designed palette recolor   right: palette", font=ImageFont.truetype(REG, 15), fill=(200, 220, 200))
    keys = ["ground", "sky_zenith", "sky_horizon", "water", "flora", "flora_accent", "fauna_body", "fauna_accent"]
    for i, (p, before, after) in enumerate(proofs):
        y = HEAD + i * RH
        sheet_out.paste(before.resize((470, 244)), (8, y + 30))
        sheet_out.paste(after.resize((470, 244)), (486, y + 30))
        d.text((8, y + 6), f"{p['name']} seed {p['seed']} {p['family']}  {p['g']}g  {p['air']}  {p['weather']}" + ("  RINGED" if p["ring"] else ""),
               font=ImageFont.truetype(BOLD, 17), fill=(255, 230, 240))
        d.rectangle([490, y+34, 690, y+56], fill=(0,0,0)); d.text((496, y + 37), "AFTER - designed palette", font=ImageFont.truetype(BOLD, 14), fill=(160, 255, 190))
        sx = 968
        for j, k in enumerate(keys):
            yy = y + 30 + j * 30
            d.rectangle([sx, yy, sx + 44, yy + 24], fill=tuple(int(v * 255) for v in hx(p["palette"][k])), outline=(255, 255, 255))
            d.text((sx + 52, yy + 3), f"{k} {p['palette'][k]}", font=ImageFont.truetype(REG, 14), fill=(235, 235, 235))
    contact = f"{YF}/god-molecule-planet-colors-dec21-contact.jpg"
    sheet_out.save(contact, quality=88)
    print("contact", contact, sheet_out.size)

    # ---- proof mp4 frames (before -> wipe -> after hold, per planet) ----
    tmp = "/tmp/planet_colors_frames"; os.makedirs(tmp, exist_ok=True)
    n = 0
    for p, before, after in proofs:
        for phase in range(30):  # 30 frames @24fps = 1.25s per planet
            frame = Image.new("RGB", (1280, 720), (10, 10, 16)); fd = ImageDraw.Draw(frame)
            b = before.resize((1180, 612)); a = after.resize((1180, 612))
            if phase < 8:
                frame.paste(b, (50, 84)); label = "world-v4 still"
            elif phase < 16:
                wipe = int(1180 * (phase - 7) / 9)
                frame.paste(b, (50, 84)); frame.paste(a.crop((0, 0, wipe, 612)), (50, 84)); label = "designed palette wipe ->"
            else:
                frame.paste(a, (50, 84)); label = "PINK GROUND / GREEN SKY - designed"
            fd.text((50, 18), f"{p['name']}  seed {p['seed']}  {p['family']}  {p['g']}g  {p['air']}  {p['weather']}", font=ImageFont.truetype(BOLD, 30), fill=(255, 255, 255))
            fd.text((50, 54), label + "   |   NONCANONICAL INTENTIONAL, pending owner verdict", font=ImageFont.truetype(REG, 19), fill=(180, 255, 200))
            frame.save(f"{tmp}/f{n:04d}.jpg", quality=88); n += 1
    mp4 = f"{YF}/god-molecule-planet-colors-dec21-proof.mp4"
    os.system(f"ffmpeg -y -v error -framerate 24 -i {tmp}/f%04d.jpg -c:v libx264 -pix_fmt yuv420p -crf 23 -movflags +faststart {mp4}")
    os.system(f"rm -rf {tmp}")
    print("mp4", mp4, os.path.getsize(mp4))

    registry = dict(lane="God Molecule lane D - planet colors", date="2026-12-21",
        owner_direction="planet colors like pink ground, green skies, atmosphere scientific but cartoony, noncanonical intentional (Dec 21)",
        canon_status="NONCANONICAL INTENTIONAL pending owner verdict; designed palettes replace accidental pink patches (killed PR #109) with intentional designed color",
        method="segmented luminance-preserving palette map on world-v4 surface stills (sky gradient by height + cloud detail, water/flora by source hue, ground shadow->base by value); renderer preset = palette hex + mechanisms below",
        source_still=SRC, planets=rows)
    with open(f"{PACK}/planet_colors_registry.json", "w") as f: json.dump(registry, f, indent=2)
    with open(f"{OUTDIR}/planet_colors_registry.json", "w") as f: json.dump(registry, f, indent=2)
    print("gates:", [(r["name"], r["measured"]["gate_pass"]) for r in rows])

if __name__ == "__main__":
    main()
