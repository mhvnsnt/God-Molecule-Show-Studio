# God Molecule timeline files + masters landed Dec 24, 2026

Signed Muse Fringe.

Owner plain yes Dec 24 00:23 CST: "Yes, copy the 107 timeline files and land the masters batch". Done, merged, verified. Merged/landed is not owner-approved; Ep2 v3 verdict still pending. Ep1 posted YouTube cut untouched.

## 107 timeline files: copied 107/107

- PR #147 https://github.com/mhvnsnt/God-Molecule-Show-Studio/pull/147 merged, origin/main `812c59397fa5e5fcd25a47820e329a54d504d335` (commit `7e264772d278d9c190b9d72e76315720ffe3f005`, 113 changed files).
- 107/107 files, 386,323 bytes, each sha256 verified against LOCAL_ONLY_MANIFEST.json before copy, landed under `production/timeline-preservation-dec23/local-only-files/` preserving workspace-relative structure (god-molecule-ep1/, god-molecule-ep02-3d-dec22/, god-molecule-ep02-chunks-dec21/, god-molecule-ep02-cut-dec21/, proactivity/).
- Secret screen (filenames + content grep for key/token/password/credential/private-key patterns): 0 flagged, 0 excluded. No credential values committed.
- Also in PR #147: updated README.md, LOCAL_ONLY_MANIFEST.json (repo_path + copied status per file), BIG_MEDIA_MANIFEST.json (release asset + download URL per file, Ep2 v3 entries added), new MASTERS_RELEASE_MANIFEST.json, MANIFEST.sha256, AGENT_COMMS.md entry signed Muse Fringe.
- Origin/main readback: recursive tree 4,436 entries, not truncated; all 113 expected paths present with exact blob sha + size, 0 bad.

## Masters batch: 121 binaries landed as GitHub Release assets

- Release: https://github.com/mhvnsnt/God-Molecule-Show-Studio/releases/tag/masters-2026-12-24 (tag `masters-2026-12-24`, target main).
- Route reason, plain: git-lfs is not installed on this machine, and the Ep2 fulls (105-142MB) exceed GitHub's 100MB git file limit, so release assets are the landed binary home. Binaries are release assets, NOT git blobs in main; never claim otherwise. Repo + release together hold them; hashes/URLs in repo `production/timeline-preservation-dec23/MASTERS_RELEASE_MANIFEST.json`. Note the repo is public, so release assets are publicly downloadable like the repo itself.
- Count: 121 assets, 1,425,387,935 bytes total. By group: videos/finals/chunks 20 files 854,774,307 bytes; blends/GLBs/npz 19 files 174,553,170 bytes; audio stems 76 files 134,224,666 bytes; Ep2 v3 jitterfix 6 files 261,835,792 bytes.
- Includes: Ep1 coherent v2 final + gap-complete/quality-wave/character-fix cuts; Ep2 full v3 jitterfix (PR #144 candidate, NOT owner-approved) + v2 full + dec22/dec21 fulls/cards/cut; Ep2 chunks v3 (1/2/3/5/6, chunk4 unchanged v2), v2 (1-6), dec21 (2-6); 8 prop .blend + 7 prop .glb + Cape/Pantera cameo GLBs + curves .npz; all 76 audio stems (Ep1 Mars dry + God Voice mastered + mix, Kevin K2-01..21 + chant, SFX).
- Verify after upload: GitHub asset digest sha256 == local sha256 and size == local bytes for 121/121, 0 bad. Spot download check: K2-21 wav downloaded from release, sha256 `ffd4186ab842a32a1c477022b6da4236eaf1a4b65656375090f27d2e71aee37a` matches manifest.
- Audio asset names are path-slugged (e.g. `god-molecule-ep1-lines-mars_ep1_line01.wav`) so duplicate basenames (bell/growl/portal/wind) stay unique; manifest maps asset -> exact local path.

## What remains local-only and why

- Nothing from the 107 list or the BIG_MEDIA/v3 masters list remains local-only. Local copies kept on disk anyway (disk 61%, under 65% sweep line; masters never deleted).
- Not in this batch: source plates/inputs beyond the BIG_MEDIA list (e.g. Ep1 v2 chunk inputs, Ep2 raw plates named in the Dec 23 studio audit), marine/kevin-canonical local-active binaries from other lanes. Those need their own batch if owner wants them landed the same way.
- Ep2 Mars M2-01..30 + waiter W2-01..04 recordings still do not exist (owner records); Ep2 picture-complete, not fully voiced. Which local file is byte-identical to the posted YouTube Ep1 upload still not proven; posted cut untouched either way.

## Masters list (asset, bytes, sha256)

- `god-molecule-ep1-coherent-v2-dec20.mp4` 20428788 `162148c71123d9a4be6581e4f16120f6f22c1eeacc5005d4bd1d9db79b16e5fc` (from `~/workspace/your_files/god-molecule-ep1-coherent-v2-dec20.mp4`)
- `god-molecule-ep1-gap-complete-dec19.mp4` 20877035 `5129a9578f1f6a0c893e9da76b6c129c1181d5264ab7d0e61c4423a522c07375` (from `~/workspace/your_files/god-molecule-ep1-gap-complete-dec19.mp4`)
- `god-molecule-ep1-quality-wave-dec20.mp4` 30304398 `8ae64920e72c08b3a834689c6b794183bb9cbd42808aa23b76cabae771993ecf` (from `~/workspace/your_files/god-molecule-ep1-quality-wave-dec20.mp4`)
- `god-molecule-ep1-character-fix-wave-dec20.mp4` 27551364 `ea21667450a8627e3b1c69861b2ec123acb3079e5ffdbff1ca8513f8baa41dc4` (from `~/workspace/your_files/god-molecule-ep1-character-fix-wave-dec20.mp4`)
- `god-molecule-ep02-full-3d-v2-dec22-clean.mp4` 138632328 `259a7551efc41e6b6ed2b862c32306fa7537e93364e0e8fb96fecf8875de2e8b` (from `~/workspace/your_files/god-molecule-ep02-full-3d-v2-dec22-clean.mp4`)
- `god-molecule-ep02-full-3d-dec22-clean.mp4` 134181731 `3b39b5c43c087552ddc34b2300f7abd9167fb77be70526580f37b5a53cc3be78` (from `~/workspace/your_files/god-molecule-ep02-full-3d-dec22-clean.mp4`)
- `god-molecule-ep02-full-dec21-clean.mp4` 113879355 `3bd3a4ef94a78636e226c84076d96df09f811f22d77224b952ed6d70e1fd6b01` (from `~/workspace/your_files/god-molecule-ep02-full-dec21-clean.mp4`)
- `god-molecule-ep02-full-dec21-cards.mp4` 105872061 `752af68c73d9fb657d9f3e22a9081f27384847fbfc143d925c79e75c768f6ff6` (from `~/workspace/your_files/god-molecule-ep02-full-dec21-cards.mp4`)
- `god-molecule-ep02-cut-dec21-clean.mp4` 20479626 `68820a8a960b93458654eadeba18c675bd97c8acd09997f11179ec5a830f235c` (from `~/workspace/your_files/god-molecule-ep02-cut-dec21-clean.mp4`)
- `god-molecule-ep02-chunk1-3d-v2-dec22.mp4` 25361905 `26d92bb0c23a2f2dff4e87c40e46afa7d4ff642db3fb946860717ebf443ca0f9` (from `~/workspace/your_files/god-molecule-ep02-chunk1-3d-v2-dec22.mp4`)
- `god-molecule-ep02-chunk2-3d-v2-dec22.mp4` 23100242 `ebb47c6eef1f03629494436cebd1959c88b6e4ee0ce7d388403aeb194df2f249` (from `~/workspace/your_files/god-molecule-ep02-chunk2-3d-v2-dec22.mp4`)
- `god-molecule-ep02-chunk3-3d-v2-dec22.mp4` 28308933 `dc9ef7a8a15bfd051dd043a5484e41c26ccdebd25699bc167d469b379bd0a3a2` (from `~/workspace/your_files/god-molecule-ep02-chunk3-3d-v2-dec22.mp4`)
- `god-molecule-ep02-chunk4-3d-v2-dec22.mp4` 23117939 `edfbb1ba1505cb10904d83102394449b12ca2cc6f1ff6d2537afb64338f83f50` (from `~/workspace/your_files/god-molecule-ep02-chunk4-3d-v2-dec22.mp4`)
- `god-molecule-ep02-chunk5-3d-v2-dec22.mp4` 30062966 `b0f6b67b37dd428fa1a4cb08a8e9d67123767cd39e10fbb814274e0aa325a652` (from `~/workspace/your_files/god-molecule-ep02-chunk5-3d-v2-dec22.mp4`)
- `god-molecule-ep02-chunk6-3d-v2-dec22.mp4` 8684452 `5a8b4d17e694ac62f67728e4e1968a17d5645f7b5bd845f0dd08978a3eb9b24c` (from `~/workspace/your_files/god-molecule-ep02-chunk6-3d-v2-dec22.mp4`)
- `god-molecule-ep02-chunk2-dec21.mp4` 20460927 `1ec3ebe107644db62037dd087509ba09f666be52c1aaa3ef5b830f76fc05a47a` (from `~/workspace/your_files/god-molecule-ep02-chunk2-dec21.mp4`)
- `god-molecule-ep02-chunk3-dec21.mp4` 23651154 `6f8a2990a2d9ab41b1394df6395c4635e976e63b90815d76e8439c0c8bc49435` (from `~/workspace/your_files/god-molecule-ep02-chunk3-dec21.mp4`)
- `god-molecule-ep02-chunk4-dec21.mp4` 22320363 `6bd804e2e7e688f09ed43acfeb3be97cc6618a67f03419ebbed4f5fc8ce54428` (from `~/workspace/your_files/god-molecule-ep02-chunk4-dec21.mp4`)
- `god-molecule-ep02-chunk5-dec21.mp4` 29368387 `e474dd3ede9b2e7e98ba9b704567273ebccba80f09c2b5d671c5b13429653978` (from `~/workspace/your_files/god-molecule-ep02-chunk5-dec21.mp4`)
- `god-molecule-ep02-chunk6-dec21.mp4` 8130353 `2d7809011013c433750bab6832cb61f8d7620586f99f61af5e201538ddbfe007` (from `~/workspace/your_files/god-molecule-ep02-chunk6-dec21.mp4`)
- `concept-of-food.blend` 5109252 `aa7fc7eabad924faf1f473906c87ad736d2da33251f6e00772e484edba1ff406` (from `~/workspace/god-molecule-ep02-3d-dec22/props/concept-of-food.blend`)
- `ep02-props-master.blend` 39652120 `dbfbdc2ad9ab53937485d720d43ef4518f10825cc08037d1916960b6431ae181` (from `~/workspace/god-molecule-ep02-3d-dec22/props/ep02-props-master.blend`)
- `kevin-farm.blend` 17086544 `0de7b61010a58f6ba4b96c61cd18ed00e1e336a9a5162a296496ce425733cc19` (from `~/workspace/god-molecule-ep02-3d-dec22/props/kevin-farm.blend`)
- `living-restaurant.blend` 5651772 `5d8d61fc297203c7a2059010fdbc96b6f6639208dc7bf3914c35d85ebc477b4e` (from `~/workspace/god-molecule-ep02-3d-dec22/props/living-restaurant.blend`)
- `mars-head.blend` 11090312 `e575d9caf46f1eebe7b1f5f32374812ce6eb0c053ddf8529b0662f7e522a81ce` (from `~/workspace/god-molecule-ep02-3d-dec22/props/mars-head.blend`)
- `sandwich-mirage.blend` 8426208 `88a95b291b7934cc41b3619140af67c370d3f4cb005ae1a429f3f24f088d8f1c` (from `~/workspace/god-molecule-ep02-3d-dec22/props/sandwich-mirage.blend`)
- `service-bell.blend` 4144500 `1f2e60e5f6885b32f09519cbd3ace490fedf86efa7a47f59bcdbddb634c54ea1` (from `~/workspace/god-molecule-ep02-3d-dec22/props/service-bell.blend`)
- `vulture-waiter.blend` 9346340 `ce725a19d21816b825eabd0a9ae8a9735acc0b64a8e13bc2b7b1ea614c4631ab` (from `~/workspace/god-molecule-ep02-3d-dec22/props/vulture-waiter.blend`)
- `concept-of-food.glb` 565072 `2e0513cdecc8b4abd0b7cfc1d625992acd947c756407a1178df76325a864163e` (from `~/workspace/god-molecule-ep02-3d-dec22/props/concept-of-food.glb`)
- `kevin-farm.glb` 6077028 `b65f68b1beda0c91dad8661c4fdde64501fd660fcf15bdf76f6bcffd5c50b694` (from `~/workspace/god-molecule-ep02-3d-dec22/props/kevin-farm.glb`)
- `living-restaurant.glb` 869976 `be8ee0dc16ac6402b6c7bb21cece13b33cf158da21b96b68286362851e9a6a4d` (from `~/workspace/god-molecule-ep02-3d-dec22/props/living-restaurant.glb`)
- `mars-head.glb` 3794324 `b4fb3fa839b3339ec80ec0c072e3c37628506c3b6eb81dbc744669204aef30c2` (from `~/workspace/god-molecule-ep02-3d-dec22/props/mars-head.glb`)
- `sandwich-mirage.glb` 1670956 `aa79d34cfe372538dab95481c962d2064d22c75d372f4c3bca55af679aef0d10` (from `~/workspace/god-molecule-ep02-3d-dec22/props/sandwich-mirage.glb`)
- `service-bell.glb` 200224 `6590b4d0efcb6da13f3779cad2e733582cb6698a588567917fab071b886c65fe` (from `~/workspace/god-molecule-ep02-3d-dec22/props/service-bell.glb`)
- `vulture-waiter.glb` 1921388 `4ba9746249a648c780880d62ed17ca9e24f2ca69c43b3e45e8d026db781ffc74` (from `~/workspace/god-molecule-ep02-3d-dec22/props/vulture-waiter.glb`)
- `cape-jones-spawn-walkmasc-capecloth-frontfix.glb` 48276016 `1674299887f8eb84dd81cdcac9a885766fc2049ba8d326523d9b6e76e9cf4acd` (from `~/workspace/god-molecule-ep1/cameo/cape-jones-spawn-walkmasc-capecloth-frontfix.glb`)
- `classic_V6_warpfix.glb` 10065072 `4ed2503f24e1f33a6a114fe5ac0351fd383ff1c50aec73e3175271ac494fd13a` (from `~/workspace/god-molecule-ep1/cameo/pantera/classic_V6_warpfix.glb`)
- `curves_ep1.npz` 441032 `fb9fceaab47e667f187e55039136a885acbc42e3e11c5668c272a14959cea819` (from `~/workspace/god-molecule-ep1/fixed/curves_ep1.npz`)
- `curves_trim.npz` 165034 `52ecf6f0ef2ad16555c229cdd08a38f37ddcb6b0f567706181dd8d23c72bc053` (from `~/workspace/god-molecule-ep1/fixed/curves_trim.npz`)
- `god-molecule-ep1-lines-mars_back_scene.wav` 13622502 `a48db6632ba6630f23c2d5b36c7f16c2d337c7662c13c0c5116e0f8465b12751` (from `~/workspace/god-molecule-ep1/lines/mars_back_scene.wav`)
- `god-molecule-ep1-lines-mars_ep1_line01.wav` 576102 `5c8e10ec855e5a65a121f68e650131b6ea7adef955afad26aec00871b51e0d9c` (from `~/workspace/god-molecule-ep1/lines/mars_ep1_line01.wav`)
- `god-molecule-ep1-lines-mars_ep1_line02.wav` 2983782 `97679181a51ce700b6f540c8a69f7cbe83e38c1f4f64d197963af363dabb2711` (from `~/workspace/god-molecule-ep1/lines/mars_ep1_line02.wav`)
- `god-molecule-ep1-lines-mars_ep1_line03.wav` 4524582 `f018a2ac35046b561fa0c8c21025176ec095c94ab18b3455346871f2e1b658fd` (from `~/workspace/god-molecule-ep1/lines/mars_ep1_line03.wav`)
- `god-molecule-ep1-lines-mars_ep1_line04.wav` 593382 `cf036dffedc33d0d1fc2fc8ffa802f331130c7a04272a817cb41b4ca3f05818e` (from `~/workspace/god-molecule-ep1/lines/mars_ep1_line04.wav`)
- `god-molecule-ep1-lines-mars_ep1_line05.wav` 2900262 `5c052292cc51d9808dfb7c63e8cc82e6f200cbc27f4d106d9d2076ab396a2a73` (from `~/workspace/god-molecule-ep1/lines/mars_ep1_line05.wav`)
- `god-molecule-ep1-lines-mars_ep1_line06.wav` 1658982 `2f1a26ae3290b9730bb7e4f800af44b5a66d49190c2ad09f12873103009e717a` (from `~/workspace/god-molecule-ep1/lines/mars_ep1_line06.wav`)
- `god-molecule-ep1-lines-mars_ep1_line07.wav` 4550502 `5852c1fa3a283956d5b3612b83da87ab14ec34f09d15020ac2f9cb4e5c684c15` (from `~/workspace/god-molecule-ep1/lines/mars_ep1_line07.wav`)
- `god-molecule-ep1-lines-mars_ep1_line08.wav` 2672742 `dc3efe9b25c679b2a0d270be83f09cc563efa3c6e347f94c303e48e72098583b` (from `~/workspace/god-molecule-ep1/lines/mars_ep1_line08.wav`)
- `god-molecule-ep1-lines-mars_ep1_line09.wav` 1201062 `388b5d4507afd0deca7826278bccf67b38cffc1c19976b1c281f2d26b36576bd` (from `~/workspace/god-molecule-ep1/lines/mars_ep1_line09.wav`)
- `god-molecule-ep1-lines-mars_ep1_line10.wav` 1327782 `3ec0eb3ef35c4a3fdaab2084b8a9defe80b7e37e000a6c9467fa25419f778b25` (from `~/workspace/god-molecule-ep1/lines/mars_ep1_line10.wav`)
- `god-molecule-ep1-lines-mars_ep1_line11.wav` 1157862 `516d07c46bb096f3e937d348afefa567f427c7d3eea0bbac2871732c680fe130` (from `~/workspace/god-molecule-ep1/lines/mars_ep1_line11.wav`)
- `god-molecule-ep1-lines-mars_ep1_line12.wav` 1091622 `7249bdd1570c11e0ab302c90a7a5e51491f5ef81af69547ba29251db7e10a83b` (from `~/workspace/god-molecule-ep1/lines/mars_ep1_line12.wav`)
- `god-molecule-ep1-lines-mars_ep1_line13.wav` 1379622 `8454d6c3564518139d0839a7187fdbeb6cf076869efd93dda983676468dc33a6` (from `~/workspace/god-molecule-ep1/lines/mars_ep1_line13.wav`)
- `god-molecule-ep1-lines-mars_ep1_line14.wav` 746022 `36065e283c94e0a5e95790ff52c878b2b029a6e50e539c396eecc7482fd80398` (from `~/workspace/god-molecule-ep1/lines/mars_ep1_line14.wav`)
- `god-molecule-ep1-lines-mars_ep1_line15.wav` 1178022 `2df3d1561f1228dff03b194a5029bea0026af8b43e1d6dfb7b48708ed582cc13` (from `~/workspace/god-molecule-ep1/lines/mars_ep1_line15.wav`)
- `god-molecule-ep1-lines-mars_ep1_line16.wav` 1094502 `35cdd67591a7b08929c4ebbe9f3b2e54c074242423da33792fe5e03be7cccd7e` (from `~/workspace/god-molecule-ep1/lines/mars_ep1_line16.wav`)
- `god-molecule-ep1-lines-mars_ep1_line17.wav` 1195302 `f5279448295be91ad710a1b0c5fe3dadda5bb030b26cf9d9eebe0262a64b056c` (from `~/workspace/god-molecule-ep1/lines/mars_ep1_line17.wav`)
- `god-molecule-ep1-lines-mastered-mars_back_scene_godvoice2.wav` 14041542 `d06aba384265782a7bab4d483a83d082deaa80221bc242f5b6de3be9bf7cc293` (from `~/workspace/god-molecule-ep1/lines/mastered/mars_back_scene_godvoice2.wav`)
- `god-molecule-ep1-lines-mastered-mars_ep1_line01_godvoice2.wav` 995142 `30b3eb77a673240e03c6740c726a5fb7ec66be639b79b432937d45bd9d4a60ec` (from `~/workspace/god-molecule-ep1/lines/mastered/mars_ep1_line01_godvoice2.wav`)
- `god-molecule-ep1-lines-mastered-mars_ep1_line02_godvoice2.wav` 3402822 `83c50ee9543456eceaba9e6619e6c0360b06b08eb289c645face97ebd274ad9b` (from `~/workspace/god-molecule-ep1/lines/mastered/mars_ep1_line02_godvoice2.wav`)
- `god-molecule-ep1-lines-mastered-mars_ep1_line03_godvoice2.wav` 4943622 `498c71bd3e735b24b1d2c89a359cfa5eedbab7bde1ce976636c1892d37fb7ad2` (from `~/workspace/god-molecule-ep1/lines/mastered/mars_ep1_line03_godvoice2.wav`)
- `god-molecule-ep1-lines-mastered-mars_ep1_line04_godvoice2.wav` 1012422 `3738d9136a891d5b6f187dc6905f7c54bb045c9bf7fcbcb16cbedba2adba9135` (from `~/workspace/god-molecule-ep1/lines/mastered/mars_ep1_line04_godvoice2.wav`)
- `god-molecule-ep1-lines-mastered-mars_ep1_line05_godvoice2.wav` 3319302 `015a5e4c6e4046005e41fb664871995797eec2db6517cb2c77ae381be8f5fa6f` (from `~/workspace/god-molecule-ep1/lines/mastered/mars_ep1_line05_godvoice2.wav`)
- `god-molecule-ep1-lines-mastered-mars_ep1_line06_godvoice2.wav` 2078022 `9fdad78df96c2ef851c0f1a0540dee101d90ab8918e29d42594d3a5feeec1195` (from `~/workspace/god-molecule-ep1/lines/mastered/mars_ep1_line06_godvoice2.wav`)
- `god-molecule-ep1-lines-mastered-mars_ep1_line07_godvoice2.wav` 4969542 `1bb6e252b4eb5faa68a9108af978d8b0b2dd4a4d13e2393806918ddb1f775106` (from `~/workspace/god-molecule-ep1/lines/mastered/mars_ep1_line07_godvoice2.wav`)
- `god-molecule-ep1-lines-mastered-mars_ep1_line08_godvoice2.wav` 3091782 `9c964458722046fb6d27d5d25023b6f55f722064351361434fa3e8b54f32fa64` (from `~/workspace/god-molecule-ep1/lines/mastered/mars_ep1_line08_godvoice2.wav`)
- `god-molecule-ep1-lines-mastered-mars_ep1_line09_godvoice2.wav` 1620102 `5fb6e791c07920df4c5c9213560afa9f8266d169ec5679185730fc9f4e6bd63e` (from `~/workspace/god-molecule-ep1/lines/mastered/mars_ep1_line09_godvoice2.wav`)
- `god-molecule-ep1-lines-mastered-mars_ep1_line10_godvoice2.wav` 1746822 `e586cdb3c94a6df93a362051e224be0ea866d39153536795d7310620840fe157` (from `~/workspace/god-molecule-ep1/lines/mastered/mars_ep1_line10_godvoice2.wav`)
- `god-molecule-ep1-lines-mastered-mars_ep1_line11_godvoice2.wav` 1576902 `3a0f02e6da32fe4a8cad530df8d926a2e34be7d1190b2cebe3cbc8ba9e70dbac` (from `~/workspace/god-molecule-ep1/lines/mastered/mars_ep1_line11_godvoice2.wav`)
- `god-molecule-ep1-lines-mastered-mars_ep1_line12_godvoice2.wav` 1510662 `6cee30abec4e9b010e923b7202104d1123883fff41800370601f1dc360eb8a57` (from `~/workspace/god-molecule-ep1/lines/mastered/mars_ep1_line12_godvoice2.wav`)
- `god-molecule-ep1-lines-mastered-mars_ep1_line13_godvoice2.wav` 1798662 `76cce249667d0a6afbcf6c391b3db5993fe00b13d2fe070f1412798eef3241f1` (from `~/workspace/god-molecule-ep1/lines/mastered/mars_ep1_line13_godvoice2.wav`)
- `god-molecule-ep1-lines-mastered-mars_ep1_line14_godvoice2.wav` 1165062 `2c6807e2b1b083b1ee72dc8a272644a6dea45e7285b6ddb2670ad3e485dbf3cc` (from `~/workspace/god-molecule-ep1/lines/mastered/mars_ep1_line14_godvoice2.wav`)
- `god-molecule-ep1-lines-mastered-mars_ep1_line15_godvoice2.wav` 1597062 `4bb89319232d536528347ce887c6018671ef8c6dd3c05a160fb42ab6ded5f446` (from `~/workspace/god-molecule-ep1/lines/mastered/mars_ep1_line15_godvoice2.wav`)
- `god-molecule-ep1-lines-mastered-mars_ep1_line16_godvoice2.wav` 1513542 `77827de9f27d0c2a6c65747823cc82d7b6f00541703a42d79c8d5df309f901dd` (from `~/workspace/god-molecule-ep1/lines/mastered/mars_ep1_line16_godvoice2.wav`)
- `god-molecule-ep1-lines-mastered-mars_ep1_line17_godvoice2.wav` 1614342 `a1ededda3be562617a7f6b38f942479fcbd625811f221795359934c1163b2e39` (from `~/workspace/god-molecule-ep1/lines/mastered/mars_ep1_line17_godvoice2.wav`)
- `god-molecule-ep1-fixed-mix.wav` 29673678 `04cbe61d6b06a0f52e4fec0569a59abb19c4320979ef28bd3fbb4d87a4aa7926` (from `~/workspace/god-molecule-ep1/fixed/mix.wav`)
- `god-molecule-ep02-chunks-dec21-work-voice-K2-06.wav` 185388 `c9ac94c50f4a88a3d4061324da7dd8853feb907897ffca6d8476e6455f9a2211` (from `~/workspace/god-molecule-ep02-chunks-dec21/work/voice/K2-06.wav`)
- `god-molecule-ep02-chunks-dec21-work-voice-K2-07.wav` 96300 `7e3f614d1357c7257adc9a1f8a5ae2045c6a82a001273eb4f479faf02e74b47f` (from `~/workspace/god-molecule-ep02-chunks-dec21/work/voice/K2-07.wav`)
- `god-molecule-ep02-chunks-dec21-work-voice-K2-08.wav` 184364 `ff2d065c941d8782bb8f446c600448cfe2dffcf03902b8475964497a45311030` (from `~/workspace/god-molecule-ep02-chunks-dec21/work/voice/K2-08.wav`)
- `god-molecule-ep02-chunks-dec21-work-voice-K2-09.wav` 146476 `cd257c9b47870a63315c5749cd6b6ee1200ed5345040e567174da4609df88922` (from `~/workspace/god-molecule-ep02-chunks-dec21/work/voice/K2-09.wav`)
- `god-molecule-ep02-chunks-dec21-work-voice-K2-10.wav` 208940 `7444a4ae894dce28d5fa62dbedc47167d20522a96e4df06e03abad236f52f7d7` (from `~/workspace/god-molecule-ep02-chunks-dec21/work/voice/K2-10.wav`)
- `god-molecule-ep02-chunks-dec21-work-voice-K2-11.wav` 74796 `f124ed82c50cb7d35dd9219a630676ffc4d06313d9c17a07f2e0194818c377e2` (from `~/workspace/god-molecule-ep02-chunks-dec21/work/voice/K2-11.wav`)
- `god-molecule-ep02-chunks-dec21-work-voice-K2-12.wav` 191532 `44792470a2d203c115256fdbf33e70196a33e75c0e09872d20b6e41cdc3aaf85` (from `~/workspace/god-molecule-ep02-chunks-dec21/work/voice/K2-12.wav`)
- `god-molecule-ep02-chunks-dec21-work-voice-K2-13.wav` 89132 `437b84fcb853b9509efa4b6c2c336ce7d9186584970e5335517a9b4e878ac547` (from `~/workspace/god-molecule-ep02-chunks-dec21/work/voice/K2-13.wav`)
- `god-molecule-ep02-chunks-dec21-work-voice-K2-14.wav` 237612 `f0600bb8e9c5d73340ba7ae4eae8d28de356cda9a1443daa440b9a640f72aa94` (from `~/workspace/god-molecule-ep02-chunks-dec21/work/voice/K2-14.wav`)
- `god-molecule-ep02-chunks-dec21-work-voice-K2-15.wav` 123948 `33d8bba520a004539c28bb9d3867a8dd2d74df8134348515e9d217871ff7eef9` (from `~/workspace/god-molecule-ep02-chunks-dec21/work/voice/K2-15.wav`)
- `god-molecule-ep02-chunks-dec21-work-voice-K2-16.wav` 112684 `81df8796319af16695a803a548f83890863945b0901320a798be6faef54fbb93` (from `~/workspace/god-molecule-ep02-chunks-dec21/work/voice/K2-16.wav`)
- `god-molecule-ep02-chunks-dec21-work-voice-K2-17.wav` 200748 `99ce35397687835eb5c3e6d29d64b7ef763802df3d8bd382eaf68f8bf22afd32` (from `~/workspace/god-molecule-ep02-chunks-dec21/work/voice/K2-17.wav`)
- `god-molecule-ep02-chunks-dec21-work-voice-K2-18.wav` 159788 `864738055adba6660256a7ae053441654bbee2509fe2dd3455a29e256332a6d1` (from `~/workspace/god-molecule-ep02-chunks-dec21/work/voice/K2-18.wav`)
- `god-molecule-ep02-chunks-dec21-work-voice-K2-19.wav` 195628 `ccd7d708fffe9dc51ea542f7f319d2813e8c8cf0fe19560de177774ea644487b` (from `~/workspace/god-molecule-ep02-chunks-dec21/work/voice/K2-19.wav`)
- `god-molecule-ep02-chunks-dec21-work-voice-K2-20.wav` 107564 `9922055d0741dad0c5cafc467997f893abc005a4822e086a91ee1a25cec66bda` (from `~/workspace/god-molecule-ep02-chunks-dec21/work/voice/K2-20.wav`)
- `god-molecule-ep02-chunks-dec21-work-voice-K2-21.wav` 73772 `ffd4186ab842a32a1c477022b6da4236eaf1a4b65656375090f27d2e71aee37a` (from `~/workspace/god-molecule-ep02-chunks-dec21/work/voice/K2-21.wav`)
- `god-molecule-ep02-chunks-dec21-work-voice-K2-CHANT.wav` 94252 `a71f4f0fa5892cfa0338e33e8723e11e2b2869bf94fd8c76974bf9f3e05b013e` (from `~/workspace/god-molecule-ep02-chunks-dec21/work/voice/K2-CHANT.wav`)
- `god-molecule-ep02-chunks-dec21-work-sfx-bell.wav` 192044 `58124fdd595f92845cfbac5731b3367dfeb37f43eb61d11890938919abc14850` (from `~/workspace/god-molecule-ep02-chunks-dec21/work/sfx/bell.wav`)
- `god-molecule-ep02-chunks-dec21-work-sfx-building.wav` 326444 `8d896df61f6dc15dd46b6a2d2573b8cbe2d3497bf6a63c9378150d7609ab6e42` (from `~/workspace/god-molecule-ep02-chunks-dec21/work/sfx/building.wav`)
- `god-molecule-ep02-chunks-dec21-work-sfx-chime.wav` 192044 `e58a30c0725e1aa32fe6a155cc44d7806adf1b4a0f2643444f785af83f46aa0d` (from `~/workspace/god-molecule-ep02-chunks-dec21/work/sfx/chime.wav`)
- `god-molecule-ep02-chunks-dec21-work-sfx-crunch.wav` 249644 `7c307b403267f8bc70c25e222eb9ef984cc862803f12e76232052ced805012c5` (from `~/workspace/god-molecule-ep02-chunks-dec21/work/sfx/crunch.wav`)
- `god-molecule-ep02-chunks-dec21-work-sfx-eating.wav` 403244 `fdc09c9ca8daf02c1fa0802445916b19ffae60ce0f162b14ecd421a5b9fecc92` (from `~/workspace/god-molecule-ep02-chunks-dec21/work/sfx/eating.wav`)
- `god-molecule-ep02-chunks-dec21-work-sfx-glass.wav` 153644 `efd7239447079e96ef231ea49ccb906a71cce8186f655de3c197e7cc5d9c24ff` (from `~/workspace/god-molecule-ep02-chunks-dec21/work/sfx/glass.wav`)
- `god-molecule-ep02-chunks-dec21-work-sfx-growl.wav` 153644 `51a636f1ce1730b5c234f3fda58d6077cc496d2c260e98f0002e4de8fdf87783` (from `~/workspace/god-molecule-ep02-chunks-dec21/work/sfx/growl.wav`)
- `god-molecule-ep02-chunks-dec21-work-sfx-growth.wav` 307244 `55fed82cb53e6c78c3fd8cf9044f52680e792c3bcf536b27509258110a574dc2` (from `~/workspace/god-molecule-ep02-chunks-dec21/work/sfx/growth.wav`)
- `god-molecule-ep02-chunks-dec21-work-sfx-paper.wav` 134444 `24dc1ef35aaf557f2428b9ea0a9834e4a2460208cd6364ada2ee17458f3c4bf5` (from `~/workspace/god-molecule-ep02-chunks-dec21/work/sfx/paper.wav`)
- `god-molecule-ep02-chunks-dec21-work-sfx-phone.wav` 288044 `af270ac940a2b0ef512f43392fb268365fd608f1ed05b1cf42f5eecccb8627bd` (from `~/workspace/god-molecule-ep02-chunks-dec21/work/sfx/phone.wav`)
- `god-molecule-ep02-chunks-dec21-work-sfx-portal.wav` 288044 `02a2ad2ff171ed6903e89ad2531c3b9090f991ed2d08a17ca4ab0f2b5119ba38` (from `~/workspace/god-molecule-ep02-chunks-dec21/work/sfx/portal.wav`)
- `god-molecule-ep02-chunks-dec21-work-sfx-vulture.wav` 172844 `c1848d1646fc08ab68abd25a8f9ac9b06ecc1a0cc67bb5ebac080e9e783632e4` (from `~/workspace/god-molecule-ep02-chunks-dec21/work/sfx/vulture.wav`)
- `god-molecule-ep02-chunks-dec21-work-sfx-wind.wav` 768044 `d66ca7ef9c783c5816209c3fe53b902aa01af2ad7cdaa13128b12cb81e6d9138` (from `~/workspace/god-molecule-ep02-chunks-dec21/work/sfx/wind.wav`)
- `god-molecule-ep02-cut-dec21-work-voice-K2-01.wav` 224300 `671b9203d14459ac2f85d7ff29096068ecb1182edc197cc37cfa7212df089141` (from `~/workspace/god-molecule-ep02-cut-dec21/work/voice/K2-01.wav`)
- `god-molecule-ep02-cut-dec21-work-voice-K2-02.wav` 93228 `1177e66d25fff901766228fb2fd15dc1bc619723c979c6836ecb10006110ac0c` (from `~/workspace/god-molecule-ep02-cut-dec21/work/voice/K2-02.wav`)
- `god-molecule-ep02-cut-dec21-work-voice-K2-03.wav` 127020 `2df7858ff396e00941330b13009a421bbe0b4de988abd123e52acb9424241d61` (from `~/workspace/god-molecule-ep02-cut-dec21/work/voice/K2-03.wav`)
- `god-molecule-ep02-cut-dec21-work-voice-K2-04.wav` 64556 `54dd442fb6a6a24ca2570c273f37d9f60423bf1fd6151a87e331a482ba65c4b6` (from `~/workspace/god-molecule-ep02-cut-dec21/work/voice/K2-04.wav`)
- `god-molecule-ep02-cut-dec21-work-voice-K2-05.wav` 75820 `7ac90b064059d7c57c9b91df4c663f37aee78f47c1f591ebe7270b7299afad63` (from `~/workspace/god-molecule-ep02-cut-dec21/work/voice/K2-05.wav`)
- `god-molecule-ep02-cut-dec21-work-sfx-bell.wav` 192044 `58124fdd595f92845cfbac5731b3367dfeb37f43eb61d11890938919abc14850` (from `~/workspace/god-molecule-ep02-cut-dec21/work/sfx/bell.wav`)
- `god-molecule-ep02-cut-dec21-work-sfx-growl.wav` 153644 `51a636f1ce1730b5c234f3fda58d6077cc496d2c260e98f0002e4de8fdf87783` (from `~/workspace/god-molecule-ep02-cut-dec21/work/sfx/growl.wav`)
- `god-molecule-ep02-cut-dec21-work-sfx-portal.wav` 288044 `02a2ad2ff171ed6903e89ad2531c3b9090f991ed2d08a17ca4ab0f2b5119ba38` (from `~/workspace/god-molecule-ep02-cut-dec21/work/sfx/portal.wav`)
- `god-molecule-ep02-cut-dec21-work-sfx-wind.wav` 768044 `d66ca7ef9c783c5816209c3fe53b902aa01af2ad7cdaa13128b12cb81e6d9138` (from `~/workspace/god-molecule-ep02-cut-dec21/work/sfx/wind.wav`)
- `god-molecule-ep02-full-3d-v3-jitterfix-dec23-clean.mp4` 142475077 `c6e8fba8586c20f1ce524a2003eacd98ea04f63b0863f80de8c2ecaf95a60f34` (from `~/workspace/your_files/god-molecule-ep02-full-3d-v3-jitterfix-dec23-clean.mp4`)
- `god-molecule-ep02-chunk1-3d-v3-jitterfix-dec23.mp4` 25870346 `2979e51736f79f2cf4250a697946cac43838daafcd308e3c4e8f09a2e7522ee6` (from `~/workspace/your_files/god-molecule-ep02-chunk1-3d-v3-jitterfix-dec23.mp4`)
- `god-molecule-ep02-chunk2-3d-v3-jitterfix-dec23.mp4` 25614569 `a43f0b994fda2fa924cd0188dab5681c0218ab9efbef064b93e638f3d255334d` (from `~/workspace/your_files/god-molecule-ep02-chunk2-3d-v3-jitterfix-dec23.mp4`)
- `god-molecule-ep02-chunk3-3d-v3-jitterfix-dec23.mp4` 30460113 `b6ec4244508839b18caeaa7f487700085a12b0d06f118f3fbef41ac94ea1c51a` (from `~/workspace/your_files/god-molecule-ep02-chunk3-3d-v3-jitterfix-dec23.mp4`)
- `god-molecule-ep02-chunk5-3d-v3-jitterfix-dec23.mp4` 29379894 `9d02f52059da7d07ff548eb74ecfc0832fa951f314f0c400c7033ff7e0111e62` (from `~/workspace/your_files/god-molecule-ep02-chunk5-3d-v3-jitterfix-dec23.mp4`)
- `god-molecule-ep02-chunk6-3d-v3-jitterfix-dec23.mp4` 8035793 `3ca69d803eaf61999bd9c459a4420cc0ae3ae892dbb46a64661605df1540d48d` (from `~/workspace/your_files/god-molecule-ep02-chunk6-3d-v3-jitterfix-dec23.mp4`)

## Ranked next

1. Owner verdict on Ep2 v3 jitterfix full (landed above, candidate only until he says approved).
2. Owner records Mars M2-01..09 + waiter W2-01..04 first, then remaining Mars lines; drop into existing slots, land recordings as a follow-up release batch.
3. Land remaining source plates/inputs + other lanes' local-active binaries (marine GLBs, Kevin canonical blend/GLB) as release batch 2, same digest-verify route.
4. Kevin Rhubarb lip plate + farm chant animation, then final Ep2 assembly/cards and owner verdict.

Signed Muse Fringe.

