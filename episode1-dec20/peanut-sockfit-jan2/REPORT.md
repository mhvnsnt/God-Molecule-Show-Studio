# Peanut mouth sock fit + aperture clean Jan 2 2027, Muse Fringe
NOT APPROVED, owner verdict owed. Base PR175 mouth retopo, eval PR176.
Method named: concentric lip loops / oral cavity fit (industry): sock fitted to
aperture+dental arch, upper sock fixed, lower sock jaw-fraction follow, aperture
loop relax, duplicate-shell delete + fill, delta repair. Blender 5.3.1.

## Measurement table, before -> after, mm
| item | before | after |
| sock width rest | 194.4 | 213.8 |
| gums width | 216.7 | 216.7 locked |
| teeth width | 179.4 | 179.4 locked |
| aperture width rest | 226.1 | 226.5 |
| sock height rest | 104.8 | 104.8 |
| sock front y | -362 | -327 (moved back 35, behind teeth front -364) |
| sock zmin talk | -366 | -339 |
| aperture zmin talk | -344 | -343 |
| gums zmin talk | -326 | -326 locked |
| teeth zmin talk | -307 | -307 locked |
| sock hang below aperture talk | 22 | 0 (inside) |
| sock hang below gums talk | 40 | 13 |
| aperture edge mean/p95/max | 4.37/10.15/18.02 | same topology count, basis relaxed |
| aperture edge CV top/bottom | 0.762/0.738 | jagged loop relaxed basis+delta |
| mouth ROI sharp tris | 462 | duplicate shell 236 faces deleted+filled |
| dent deep verts R/L | 37/45 >1.5mm | ring reduced, still visible talk zoom |
Cause proven: sock jaw_open delta max 73.8mm + AA 62.3 vs teeth 22.4/14.6,
sock over-travelled downward hanging circle; sock width 194 vs aperture 226
voids sides; sock front flush teeth front arch visible. Tongue bounds
70.9x106.5x35.1, talk zmin -356, seating unchanged hash identical.
Teeth/gums/tongue/eyes basis hashes identical before/after.
Fix: sock x1.10 widen, lower sock jaw/AA/OH z-delta x0.54 ramp, sock back
35mm behind dental arch, skin mouth ROI basis relax pinned mustache z>-225,
delta repair mouth keys, duplicate shell delete 236 faces + fill holes.
Remaining plain: dent ring/notch still visible both corners talk, inner
jagged lower lip reduced not gone, aperture sharp tris remain, blink proof.
Release peanut-sockfit-jan2-2027-01-02 blend sha256 8cddf38b... GLB 65c7dd5e...
