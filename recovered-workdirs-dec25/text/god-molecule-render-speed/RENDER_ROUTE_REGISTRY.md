# God Molecule render route registry (Dec 19 2026, owner speed order verbatim in AGENTS.md)
Owner: Kaggle, Blender, Godot, GDevelop, top industry GPU, free/open pulled/wired into repo, stop outsourcing slow GPU/CPU, render in engine highest quality, faster without losing quality, increase quality. All cuts/scenes same high-level engine route.
## Verified on this VM Dec 19 21:06 CST
- Blender 5.3.1 ~/workspace/tools/blender-5.3.1-linux-x64/blender. Cycles CPU bench 320x180 16spp cube = 20.9s render (shared 1.5 CPU, 6GB RAM busy with parallel lanes). Eevee headless: no GPU/Vulkan on VM (prior verified), do not route hero shots there blind.
- Godot 4.7.2 stable ~/workspace/tools/godot/ headless launches. Route: realtime scenes, streaming/LOD/culling, Movie Maker frame capture for deterministic high-quality cuts.
- GDevelop: not installed on VM. Free/open, install route when 2D/UI scenes need it; not hero 3D route.
- Kaggle: no CLI/credentials on VM. Owner has free account; lawful route = owner-signed-in notebook GPU (T4/P100 free tier) for Blender Cycles GPU / splat training batches. Needs sign-in session, never claim wired until a job returns output.
- Other free GPU: Colab free, Hugging Face Spaces ZeroGPU, Lightning AI free credits. Same rule: verified job output before claimed.
## Fastest route per shot
1. Realtime world/city/planets/crowd/traffic: Godot in-engine capture.
2. Hero character closeups: Blender Cycles CPU low-sample + denoiser locally, Kaggle GPU batch when signed in.
3. Splat/nested: true splat rasterizer (held) + Godot dressing.
4. Assembly/mix: ffmpeg, God Voice chains, Nosferatu score.
Parallel lanes, small waves, video proof each wave. No slow outsourcing waits.
