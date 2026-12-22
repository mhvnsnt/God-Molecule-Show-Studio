# Planet color presets Dec 21

Owner direction (Dec 21 22:58 CST): save each world as the default colors and the noncanonical colors; noncanonical only when we want to go noncanonical; worlds stay default at regular.

- Registry: `planet_color_presets.json` — all 6 planets (Luph-73, Simidr-19, Thokaor-23, Ylaeio-2, Lukaph-62, Ekmi-9), each with `regular` palette (default, from planet_presets.json physics-registry palette) and `noncanonical` palette (designed pink ground / green skies, scientific but cartoony, with mechanisms), `default_mode: regular`, `toggle_key: C`.
- Godot world: startup default is now regular (`color_mode := false`); key C toggles regular default <-> noncanonical intentional per planet; `--noncanonical` launch arg for proof renders; HUD shows active mode; telemetry records `planet_color_default_mode: regular` and active mode. Physics registry values unchanged in both modes.
- Proof: shots-all run in both modes, contact sheet default top / noncanonical bottom, eye-checked. Gate PASS: default regular, 6 planets, both palettes each, toggle mean-abs-diff 42.6-62.7 per planet.
- Honest defects unchanged from world v2: FFT ocean not executed on VM (Gerstner), Kevin static in this scene, flora flat close, water horizon striping. No GTA/NMS material held or claimed.
