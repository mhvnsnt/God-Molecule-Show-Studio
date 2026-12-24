# God Molecule episode timeline registry (Dec 23, 2026)

Signed Muse Fringe. Machine version: episode_timeline_registry.json.

## Canon locks
- Mars floating head, no body ever
- Double Mars head is a feature, occasional only (owner Dec23 21:51 CST), default one Mars
- Square crops permanently banned, clean alpha only
- Exact subtitles, no em dash, outline only no strip/box
- Mars voice owner recordings only, never TTS
- Kevin Kokoro am_michael locked (Ep2 speed 0.95)
- Ep1 posted YouTube https://youtu.be/S7nCM2DOVkI untouched

## EP1 God Molecule Episode 1

Status: posted YouTube untouched; coherent v2 is the editable assembly of record in repo (PR #62)

Local final: `~/workspace/your_files/god-molecule-ep1-coherent-v2-dec20.mp4` duration 254.0s

Render: {"width": 854, "height": 480, "fps": 24, "video": "H.264 crf27 maxrate 900k", "audio": "AAC 96k", "faststart": true}

Repo paths:
- `episode1-dec20/coherent-v2/TIMELINE_COHERENT_V2_DEC20.md`
- `episode1-dec20/coherent-v2/build_coherent_v2.py`
- `episode1-dec20/coherent-v2/b1.ass`
- `episode1-dec20/coherent-v2/b2.ass`
- `episode1-dec20/coherent-v2/b3.ass`
- `episode1-dec20/coherent-v2/b4.ass`
- `episode1-dec20/coherent-v2/b5.ass`
- `episode1-dec20/coherent-v2/MANIFEST.txt`
- `episode1-dec20/coherent-v2/SYSTEMS_PULL_REGISTRY.md`
- `docs/SCIENCE_CHECK_PROMO_EP1.md`
- `docs/GOD-MOLECULE-EPISODE-INDEX-AND-WRITTEN-LINES-2026-12-19.md`

| Start | Dur | Segment | Lines/content |
|---|---|---|---|
| 0:00.0 | 2.5 | Title card | God Molecule only |
| 0:02.5 | 14.6 | gapA3d chunk01 | 01-02 Ah, okay... Before anyone panics, this is still my face. |
| 0:17.1 | 17.2 | gapA3d chunk02 | 03 consciousness room, different rooms, weather systems |
| 0:34.3 | 14.3 | gapA3d chunk03 | 04-05 climate in here, mouth, construction |
| 0:48.6 | 14.9 | gapA3d chunk04 | 06-07 infrastructure, systems |
| 1:03.5 | 18.9 | gapA3d chunk05 | 07-08 architecture, swallowed a god/guy named Kevin (wording uncertain, see transcript note) |
| 1:22.4 | 15.8 | gapB3d chunk01 clean + b1.ass | 09-11 mayor, that happens sometimes, used to be a thought |
| 1:38.2 | 15.2 | gapB3d chunk04 Kevin clean + b4.ass | Kevin: Hey. Hi. I'm Kevin... rent is zero, view is mostly thoughts |
| 1:53.4 | 15.1 | gapB3d chunk02 clean + b2.ass | 12-14 over occupancy, rent is still due, pay the price |
| 2:08.5 | 15.0 | gapB3d chunk03 clean + b3.ass | 15-17 furniture, Hey Kevin chill out, This is God Molecule |
| 2:23.5 | 42.0 | planets fly ps5gate clean | no dialogue |
| 3:05.5 | 16.4 | gapB3d chunk05 back clean + b5.ass | Oh... oh shit, my fucking back... I don't have a back? And I am God... |
| 3:21.9 | 18.0 | gapC chunk01 | Leonida city, hero ship, music only |
| 3:39.9 | 18.0 | gapC chunk02 | Western Heart arena, Cape and Pantera, music only |
| 3:57.9 | 16.0 | gapC chunk03 | Cape dance, seeded surface world, music only, ends 4:13.9 |

Mars dialogue 01-17:
1. Ah, okay.
2. Okay. Before anyone panics, this is still my face.
3. I used to think consciousness was a room. Turns out the room has different rooms, and the rooms have weather systems.
4. Oh, there's a climate in here.
5. When I open my mouth, I'm not expressing myself. I'm doing construction.
6. Do you see this? It's called infrastructure.
7. This right here, this is what we call systems. I like to call this over here, architecture. Yes.
8. Also, I might have swallowed a god named Kevin in 2019. We're still mapping out that district.
9. He's the mayor of that area. He owns it.
10. Yeah, that happens sometimes.
11. This used to be a thought.
12. We're over occupancy.
13. If I'm the dreamer, the rent is still due.
14. It's time to pay the price.
15. Stop looking at me like that. You're furniture.
16. Hey, Kevin. Chill out.
17. This is God Molecule.

Back scene full text: Oh shit, my fucking back. Oh God, I forgot I don't have a back. And I am God. Fuck. Why does it feel like I have a fucking back? It never feels like anyone else has my back. God damn it, it sucks.

Audio: {"mars": "owner recorded lines ~/workspace/god-molecule-ep1/lines/mars_ep1_line01..17.wav + mars_back_scene.wav, God Voice chain inside chunks, no remix in coherent v2", "kevin": "Kokoro am_michael approved, inside Kevin chunk", "music": "beds inside whole cuts"}

Rigs/worlds: Mars floating head rig; Kevin static_v6_approved (only Kevin rig, PR #78); Leonida city plate/system; Western Heart arena Cape+Pantera; seeded surface world; planets fly

Rebuild: `python3 episode1-dec20/coherent-v2/build_coherent_v2.py  # after restoring local chunk media listed in BIG_MEDIA_MANIFEST.json; script is in repo, chunk media is local-only big media`

## EP2 THE CUSTOMER IS ALWAYS RIGHT

Status: 6:50 picture built, 3D v2 (PR #113 full, #114 flat-to-3D, #115 v2 square-crop fix); Mars M2-01..30 + waiter W2-01..04 owner recordings owed, silent exact subtitle slots in cut; script draft pending owner approval, connective dialogue not canon until approved

Local final: `~/workspace/your_files/god-molecule-ep02-full-3d-v2-dec22-clean.mp4` duration 410.01s

Render: {"width": 854, "height": 480, "fps": 24, "chunks": "72x5+50=410s", "props": "Blender 4.0.2 headless Eevee AgX, 48-frame alpha loops 854x480, VP9 alpha WebM"}

Repo paths:
- `docs/episodes/ep02-the-customer-is-always-right/EP02_SCRIPT_THE_CUSTOMER_IS_ALWAYS_RIGHT.md`
- `docs/episodes/ep02-the-customer-is-always-right/EP02_STORYBOARD.png`
- `episode1-dec20/ep02-cut/timeline.json`
- `episode1-dec20/ep02-cut/ep02-clean.ass`
- `episode1-dec20/ep02-cut/src/build_ep02.py`
- `episode1-dec20/ep02-cut/src/assemble_ep02.py`
- `episode1-dec20/ep02-chunks/timeline.json`
- `episode1-dec20/ep02-chunks/src/build_chunks.py`
- `episode1-dec20/ep02-chunks/src/assemble_full.py`
- `episode1-dec20/ep02-3d-dec22/build_props.py`
- `episode1-dec20/ep02-3d-dec22/rerender_3d.py`
- `episode1-dec20/ep02-3d-v2-dec22/rerender_3d_v2.py`
- `episode1-dec20/ep02-3d-v2-dec22/gate_no_square_crop.py`
- `episode1-dec20/ep02-3d-v2-dec22/OFFICIAL_RIGS.md`
- `episode1-dec20/ep02-voice-dec22/RECORDING_SHEET_EP02.md`
- `episode1-dec20/ep02-voice-dec22/voice_registry_ep02.json`

| Chunk | Dur | Scenes | Mars |
|---|---|---|---|
| 1 | 72 | 1-2 desert, soup law | M2-01..09 |
| 2 | 72 | 3 desert sandwich glass teeth + 4a living restaurant lawsuit waiter intro | M2-10..16 |
| 3 | 72 | 4b wait + 5a Kevin farm rise MUNCH chant | M2-17..20 |
| 4 | 72 | 5b finders keepers fence + 6 manager window | M2-21..25 |
| 5 | 72 | 7 concept of food atoms to molecule umbrella | M2-26..28 |
| 6 | 50 | 8 Void anti-ending ritual Oh, hey silence growl bell | M2-29..30 |

Subtitle cues (exact, per chunk):
### chunk1
- 0:00:03.00->0:00:04.90 Dialogue: 0,0:00:03.00,0:00:04.90,Sub,Oh, hey.
- 0:00:05.60->0:00:12.30 Dialogue: 0,0:00:05.60,0:00:12.30,Sub,They say the customer is always right. But who is the customer\Nof existence? I am. And I would like to speak to the manager of reality.
- 0:00:13.10->0:00:17.30 Dialogue: 0,0:00:13.10,0:00:17.30,Sub,...I will wait. I am very good at waiting. I invented waiting.\NBefore me, everything just happened immediately and nobody appreciated it.
- 0:00:25.80->0:00:30.47 Dialogue: 0,0:00:25.80,0:00:30.47,Sub,Okay. New place. Quick question. Where is the food part of this place?
- 0:00:31.10->0:00:32.70 Dialogue: 0,0:00:31.10,0:00:32.70,Sub,This is a desert, Kevin.
- 0:00:33.40->0:00:35.34 Dialogue: 0,0:00:33.40,0:00:35.34,Sub,Right. And the food part is...
- 0:00:36.00->0:00:41.00 Dialogue: 0,0:00:36.00,0:00:41.00,Sub,There is no food part. There is sand, and the idea of sand, and\Nunder that, more sand that is shy.
- 0:00:41.80->0:00:44.45 Dialogue: 0,0:00:41.80,0:00:44.45,Sub,I am so hungry I could eat a concept.
- 0:00:45.20->0:00:49.00 Dialogue: 0,0:00:45.20,0:00:49.00,Sub,Hunger is the body remembering it was once empty. I will fix this.
- 0:00:49.80->0:00:51.14 Dialogue: 0,0:00:49.80,0:00:51.14,Sub,What about soup?
- 0:00:51.70->0:00:53.60 Dialogue: 0,0:00:51.70,0:00:53.60,Sub,Soup is the only honest food.
- 0:00:54.40->0:00:58.40 Dialogue: 0,0:00:54.40,0:00:58.40,Sub,I do not know what that means either. I just felt it was true\Nwhen I said it.
- 0:00:59.20->0:01:00.78 Dialogue: 0,0:00:59.20,0:01:00.78,Sub,Then fix it with soup.
- 0:01:01.60->0:01:07.20 Dialogue: 0,0:01:01.60,0:01:07.20,Sub,No. Soup must come to you. That is the law of soup. We will do\Nthis properly. We will do this like a customer.
### chunk2
- 0:00:04.60->0:00:08.00 Dialogue: 0,0:00:04.60,0:00:08.00,Sub,Desert sandwich. Very on-theme.
- 0:00:09.60->0:00:13.50 Dialogue: 0,0:00:09.60,0:00:13.50,Sub,Munch. Munch. ...It is crunchy in a way that feels permanent.
- 0:00:18.30->0:00:21.90 Dialogue: 0,0:00:18.30,0:00:21.90,Sub,You see? You are becoming transparent. That is growth.
- 0:00:22.90->0:00:25.00 Dialogue: 0,0:00:22.90,0:00:25.00,Sub,My teeth are windows now.
- 0:00:26.50->0:00:29.90 Dialogue: 0,0:00:26.50,0:00:29.90,Sub,Then look through them and tell me what you see.
- 0:00:30.90->0:00:34.80 Dialogue: 0,0:00:30.90,0:00:34.80,Sub,I see... my own tongue. From the front. I do not like it.
- 0:00:35.90->0:00:39.50 Dialogue: 0,0:00:35.90,0:00:39.50,Sub,Noted. The customer has spoken. We escalate.
- 0:00:44.60->0:00:47.70 Dialogue: 0,0:00:44.60,0:00:47.70,Sub,Unauthorized existence. It is suing you.
- 0:00:49.50->0:00:52.10 Dialogue: 0,0:00:49.50,0:00:52.10,Sub,It cannot sue me. I made it.
- 0:00:53.00->0:00:57.40 Dialogue: 0,0:00:53.00,0:00:57.40,Sub,It says you made it without asking it. It says that is the whole case.
- 0:00:58.50->0:01:01.10 Dialogue: 0,0:00:58.50,0:01:01.10,Sub,...That is a strong case.
- 0:01:02.40->0:01:05.80 Dialogue: 0,0:01:02.40,0:01:05.80,Sub,I serve who waits.
- 0:01:07.50->0:01:09.40 Dialogue: 0,0:01:07.50,0:01:09.40,Sub,We are waiting.
- 0:01:09.70->0:01:11.80 Dialogue: 0,0:01:09.70,0:01:11.80,Sub,Then you are being served.
### chunk3
- 0:00:00.50->0:00:02.10 Dialogue: 0,0:00:00.50,0:00:02.10,Sub,How long is the wait?
- 0:00:03.80->0:00:08.00 Dialogue: 0,0:00:03.80,0:00:08.00,Sub,You are in it. This is the wait. Enjoy the wait.
- 0:00:09.10->0:00:12.30 Dialogue: 0,0:00:09.10,0:00:12.30,Sub,I would like to speak to the manager.
- 0:00:13.40->0:00:18.40 Dialogue: 0,0:00:13.40,0:00:18.40,Sub,The manager is also waiting. Everyone here is waiting. That is the menu.
- 0:00:26.30->0:00:30.30 Dialogue: 0,0:00:26.30,0:00:30.30,Sub,I am still hungry, but now I am hungry in a building shape.
- 0:00:31.50->0:00:36.10 Dialogue: 0,0:00:31.50,0:00:36.10,Sub,The customer has spoken again. We escalate further.\NWe go to the source. We go to the farm.
- 0:00:41.60->0:00:46.00 Dialogue: 0,0:00:41.60,0:00:46.00,Sub,Munch. Munch. Munch. Munch.
- 0:00:47.50->0:00:49.40 Dialogue: 0,0:00:47.50,0:00:49.40,Sub,Oh no. I am in season.
- 0:00:51.10->0:00:54.70 Dialogue: 0,0:00:51.10,0:00:54.70,Sub,You see? The problem has been diversified.
- 0:00:55.70->0:01:00.70 Dialogue: 0,0:00:55.70,0:01:00.70,Sub,Now there are hundreds of me and we are all still hungry.\NYou made more problem.
- 0:01:01.90->0:01:08.50 Dialogue: 0,0:01:01.90,0:01:08.50,Sub,I made more customer. The customer is always right. Now we are\Nright hundreds of times. Reality has to listen now. It is outnumbered.
### chunk4
- 0:00:00.50->0:00:03.10 Dialogue: 0,0:00:00.50,0:00:03.10,Sub,Finders keepers is the oldest law.
- 0:00:04.30->0:00:09.70 Dialogue: 0,0:00:04.30,0:00:09.70,Sub,That is... actually the oldest law. Older than gravity.\NGravity had to find something first.
- 0:00:10.70->0:00:13.10 Dialogue: 0,0:00:10.70,0:00:13.10,Sub,Do not encourage me. Them. Us.
- 0:00:20.50->0:00:25.50 Dialogue: 0,0:00:20.50,0:00:25.50,Sub,The farm is not the answer. The farm is a question with\Noveralls. We go higher. We go to the idea itself.
- 0:00:31.60->0:00:39.60 Dialogue: 0,0:00:31.60,0:00:39.60,Sub,Manager of reality. This is the customer. I have a complaint\Nabout hunger. It is everywhere. It is in my Kevin. It is in hundreds\Nof my Kevin. It is in the paper now.
- 0:00:46.50->0:00:50.70 Dialogue: 0,0:00:46.50,0:00:50.70,Sub,That was my stomach. In your head. It sounds important in there.
- 0:00:51.90->0:00:56.50 Dialogue: 0,0:00:51.90,0:00:56.50,Sub,Everything sounds important in there. That is the problem with headquarters.
- 0:00:57.60->0:01:03.60 Dialogue: 0,0:00:57.60,0:01:03.60,Sub,The manager is not answering. So the customer will handle it.\NThe customer will order the concept itself.
### chunk5
- 0:00:05.10->0:00:08.50 Dialogue: 0,0:00:05.10,0:00:08.50,Sub,Oh. Oh, it is looking at us like we are the menu.
- 0:00:09.70->0:00:15.70 Dialogue: 0,0:00:09.70,0:00:15.70,Sub,Concepts are high in fiber and low in meaning. Terrible macros.\NBut this one is honest. Watch.
- 0:00:43.10->0:00:47.20 Dialogue: 0,0:00:43.10,0:00:47.20,Sub,It ate everything and I am still here. That feels like winning.
- 0:00:48.50->0:00:53.50 Dialogue: 0,0:00:48.50,0:00:53.50,Sub,You are the customer. The concept could not eat the customer.\NThat would be bad business.
- 0:00:54.50->0:00:56.80 Dialogue: 0,0:00:54.50,0:00:56.80,Sub,So I am safe because I am right?
- 0:00:58.20->0:01:04.60 Dialogue: 0,0:00:58.20,0:01:04.60,Sub,You are safe because you are the one who is hungry. Hunger is\Nthe receipt. Nobody eats the receipt.
### chunk6
- 0:00:08.50->0:00:10.10 Dialogue: 0,0:00:08.50,0:00:10.10,Sub,I am still hungry.
- 0:00:12.50->0:00:17.10 Dialogue: 0,0:00:12.50,0:00:17.10,Sub,Hunger is the body way of saying the episode is over.
- 0:00:26.60->0:00:28.50 Dialogue: 0,0:00:26.60,0:00:28.50,Sub,Oh, hey.

Audio: {"mars": "M2-01..30 owner records, never TTS, God Voice post", "kevin": "K2-01..21 + K2-CHANT Kokoro am_michael 0.95 complete; K2-01..05 wavs in repo, K2-06..21+chant wavs local-only hashed in manifest", "waiter": "W2-01..04 owner records with Mars chunk1, no AI waiter", "music_sfx": "Nosferatu synth bed ducked loudnorm; SFX wavs local hashed"}

Rigs/worlds: Kevin static_v6_approved instanced farm (21 actual mesh); Mars floating head, corner circular ombre distant in v2; OFFICIAL living restaurant house rig locked; OFFICIAL vulture waiter rig locked; desert sandwich mirage, service bell, concept-of-food, Kevin farm props (Blender/GLB local hashed)

Rebuild: `python3 episode1-dec20/ep02-chunks/src/build_chunks.py ; python3 episode1-dec20/ep02-3d-v2-dec22/rerender_3d_v2.py ; gate: python3 episode1-dec20/ep02-3d-v2-dec22/gate_no_square_crop.py  # builders in repo, prop blends/GLBs + chunk media local-only hashed`

## Big media local-only (hashes)

Full ffprobe in BIG_MEDIA_MANIFEST.json. NOT in repo.

- `~/workspace/your_files/god-molecule-ep1-coherent-v2-dec20.mp4` 20428788 bytes sha256 `162148c71123d9a4be6581e4f16120f6f22c1eeacc5005d4bd1d9db79b16e5fc`
- `~/workspace/your_files/god-molecule-ep1-gap-complete-dec19.mp4` 20877035 bytes sha256 `5129a9578f1f6a0c893e9da76b6c129c1181d5264ab7d0e61c4423a522c07375`
- `~/workspace/your_files/god-molecule-ep1-quality-wave-dec20.mp4` 30304398 bytes sha256 `8ae64920e72c08b3a834689c6b794183bb9cbd42808aa23b76cabae771993ecf`
- `~/workspace/your_files/god-molecule-ep1-character-fix-wave-dec20.mp4` 27551364 bytes sha256 `ea21667450a8627e3b1c69861b2ec123acb3079e5ffdbff1ca8513f8baa41dc4`
- `~/workspace/your_files/god-molecule-ep02-full-3d-v2-dec22-clean.mp4` 138632328 bytes sha256 `259a7551efc41e6b6ed2b862c32306fa7537e93364e0e8fb96fecf8875de2e8b`
- `~/workspace/your_files/god-molecule-ep02-full-3d-dec22-clean.mp4` 134181731 bytes sha256 `3b39b5c43c087552ddc34b2300f7abd9167fb77be70526580f37b5a53cc3be78`
- `~/workspace/your_files/god-molecule-ep02-full-dec21-clean.mp4` 113879355 bytes sha256 `3bd3a4ef94a78636e226c84076d96df09f811f22d77224b952ed6d70e1fd6b01`
- `~/workspace/your_files/god-molecule-ep02-full-dec21-cards.mp4` 105872061 bytes sha256 `752af68c73d9fb657d9f3e22a9081f27384847fbfc143d925c79e75c768f6ff6`
- `~/workspace/your_files/god-molecule-ep02-cut-dec21-clean.mp4` 20479626 bytes sha256 `68820a8a960b93458654eadeba18c675bd97c8acd09997f11179ec5a830f235c`
- `~/workspace/your_files/god-molecule-ep02-chunk1-3d-v2-dec22.mp4` 25361905 bytes sha256 `26d92bb0c23a2f2dff4e87c40e46afa7d4ff642db3fb946860717ebf443ca0f9`
- `~/workspace/your_files/god-molecule-ep02-chunk2-3d-v2-dec22.mp4` 23100242 bytes sha256 `ebb47c6eef1f03629494436cebd1959c88b6e4ee0ce7d388403aeb194df2f249`
- `~/workspace/your_files/god-molecule-ep02-chunk3-3d-v2-dec22.mp4` 28308933 bytes sha256 `dc9ef7a8a15bfd051dd043a5484e41c26ccdebd25699bc167d469b379bd0a3a2`
- `~/workspace/your_files/god-molecule-ep02-chunk4-3d-v2-dec22.mp4` 23117939 bytes sha256 `edfbb1ba1505cb10904d83102394449b12ca2cc6f1ff6d2537afb64338f83f50`
- `~/workspace/your_files/god-molecule-ep02-chunk5-3d-v2-dec22.mp4` 30062966 bytes sha256 `b0f6b67b37dd428fa1a4cb08a8e9d67123767cd39e10fbb814274e0aa325a652`
- `~/workspace/your_files/god-molecule-ep02-chunk6-3d-v2-dec22.mp4` 8684452 bytes sha256 `5a8b4d17e694ac62f67728e4e1968a17d5645f7b5bd845f0dd08978a3eb9b24c`
- `~/workspace/your_files/god-molecule-ep02-chunk2-dec21.mp4` 20460927 bytes sha256 `1ec3ebe107644db62037dd087509ba09f666be52c1aaa3ef5b830f76fc05a47a`
- `~/workspace/your_files/god-molecule-ep02-chunk3-dec21.mp4` 23651154 bytes sha256 `6f8a2990a2d9ab41b1394df6395c4635e976e63b90815d76e8439c0c8bc49435`
- `~/workspace/your_files/god-molecule-ep02-chunk4-dec21.mp4` 22320363 bytes sha256 `6bd804e2e7e688f09ed43acfeb3be97cc6618a67f03419ebbed4f5fc8ce54428`
- `~/workspace/your_files/god-molecule-ep02-chunk5-dec21.mp4` 29368387 bytes sha256 `e474dd3ede9b2e7e98ba9b704567273ebccba80f09c2b5d671c5b13429653978`
- `~/workspace/your_files/god-molecule-ep02-chunk6-dec21.mp4` 8130353 bytes sha256 `2d7809011013c433750bab6832cb61f8d7620586f99f61af5e201538ddbfe007`

## Blends/GLBs local-only

- `~/workspace/god-molecule-ep02-3d-dec22/props/concept-of-food.blend` 5109252 bytes sha256 `aa7fc7eabad924faf1f473906c87ad736d2da33251f6e00772e484edba1ff406`
- `~/workspace/god-molecule-ep02-3d-dec22/props/ep02-props-master.blend` 39652120 bytes sha256 `dbfbdc2ad9ab53937485d720d43ef4518f10825cc08037d1916960b6431ae181`
- `~/workspace/god-molecule-ep02-3d-dec22/props/kevin-farm.blend` 17086544 bytes sha256 `0de7b61010a58f6ba4b96c61cd18ed00e1e336a9a5162a296496ce425733cc19`
- `~/workspace/god-molecule-ep02-3d-dec22/props/living-restaurant.blend` 5651772 bytes sha256 `5d8d61fc297203c7a2059010fdbc96b6f6639208dc7bf3914c35d85ebc477b4e`
- `~/workspace/god-molecule-ep02-3d-dec22/props/mars-head.blend` 11090312 bytes sha256 `e575d9caf46f1eebe7b1f5f32374812ce6eb0c053ddf8529b0662f7e522a81ce`
- `~/workspace/god-molecule-ep02-3d-dec22/props/sandwich-mirage.blend` 8426208 bytes sha256 `88a95b291b7934cc41b3619140af67c370d3f4cb005ae1a429f3f24f088d8f1c`
- `~/workspace/god-molecule-ep02-3d-dec22/props/service-bell.blend` 4144500 bytes sha256 `1f2e60e5f6885b32f09519cbd3ace490fedf86efa7a47f59bcdbddb634c54ea1`
- `~/workspace/god-molecule-ep02-3d-dec22/props/vulture-waiter.blend` 9346340 bytes sha256 `ce725a19d21816b825eabd0a9ae8a9735acc0b64a8e13bc2b7b1ea614c4631ab`
- `~/workspace/god-molecule-ep02-3d-dec22/props/concept-of-food.glb` 565072 bytes sha256 `2e0513cdecc8b4abd0b7cfc1d625992acd947c756407a1178df76325a864163e`
- `~/workspace/god-molecule-ep02-3d-dec22/props/kevin-farm.glb` 6077028 bytes sha256 `b65f68b1beda0c91dad8661c4fdde64501fd660fcf15bdf76f6bcffd5c50b694`
- `~/workspace/god-molecule-ep02-3d-dec22/props/living-restaurant.glb` 869976 bytes sha256 `be8ee0dc16ac6402b6c7bb21cece13b33cf158da21b96b68286362851e9a6a4d`
- `~/workspace/god-molecule-ep02-3d-dec22/props/mars-head.glb` 3794324 bytes sha256 `b4fb3fa839b3339ec80ec0c072e3c37628506c3b6eb81dbc744669204aef30c2`
- `~/workspace/god-molecule-ep02-3d-dec22/props/sandwich-mirage.glb` 1670956 bytes sha256 `aa79d34cfe372538dab95481c962d2064d22c75d372f4c3bca55af679aef0d10`
- `~/workspace/god-molecule-ep02-3d-dec22/props/service-bell.glb` 200224 bytes sha256 `6590b4d0efcb6da13f3779cad2e733582cb6698a588567917fab071b886c65fe`
- `~/workspace/god-molecule-ep02-3d-dec22/props/vulture-waiter.glb` 1921388 bytes sha256 `4ba9746249a648c780880d62ed17ca9e24f2ca69c43b3e45e8d026db781ffc74`
- `~/workspace/god-molecule-ep1/cameo/cape-jones-spawn-walkmasc-capecloth-frontfix.glb` 48276016 bytes sha256 `1674299887f8eb84dd81cdcac9a885766fc2049ba8d326523d9b6e76e9cf4acd`
- `~/workspace/god-molecule-ep1/cameo/pantera/classic_V6_warpfix.glb` 10065072 bytes sha256 `4ed2503f24e1f33a6a114fe5ac0351fd383ff1c50aec73e3175271ac494fd13a`
- `~/workspace/god-molecule-ep1/fixed/curves_ep1.npz` 441032 bytes sha256 `fb9fceaab47e667f187e55039136a885acbc42e3e11c5668c272a14959cea819`
- `~/workspace/god-molecule-ep1/fixed/curves_trim.npz` 165034 bytes sha256 `52ecf6f0ef2ad16555c229cdd08a38f37ddcb6b0f567706181dd8d23c72bc053`

## Honest gaps ranked

- 1. 107 local-only timeline/edit/subtitle/script/builder text files (hashes in LOCAL_ONLY_MANIFEST.json) were NOT copied into repo in this pack: an execution-risk check on the inventory output prohibited copying/moving that content into a repository without owner plain yes. They remain local-only; content is at risk if disk is lost. Next: owner yes, then copy batched and verify origin/main.
- 2. Final/chunk videos, prop .blend/.glb, Kevin K2-06..21 wavs, SFX and Ep1 Mars wavs are local-only big media (hashes+paths in manifests), not in repo. Repo alone cannot re-render bit-identical episodes without restoring them or rebuilding from repo builders + re-pulled assets.
- 3. Ep2 Mars M2-01..30 and waiter W2-01..04 recordings do not exist yet (owner records); Ep2 is picture-complete with silent subtitle slots, not fully voiced.
- 4. Which local file is byte-identical to the posted YouTube Ep1 upload is not proven in repo records; coherent v2 hash matches its repo MANIFEST.txt, posted cut stays untouched either way.
- 5. Kevin Rhubarb phoneme lip plate and farm chant mouth/arms still owed (REMAINING_BATCHES.md); nextcut plate square inset pre-existing defect named in v2 report.

Signed Muse Fringe.
