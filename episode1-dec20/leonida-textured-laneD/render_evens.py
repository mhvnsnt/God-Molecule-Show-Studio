import lane_scenes, planetgen as pg, os
from PIL import Image
city=lane_scenes.LeonidaCity()
for i in range(4,31,2):
    t=i*0.6; out=f"plates_after/p{i:02d}.jpg"
    if os.path.exists(out): print("exists",i,flush=True); continue
    img=city.frame(3.0+t*0.62,18.0)
    im=Image.fromarray(pg.to_uint8(lane_scenes.post_grade(img,sun_xy=(0.80,0.40),rays=0.5,bloom=0.32)))
    im.save(out,quality=90); print("plate",i,"cars",city.last_cars,"peds",city.last_peds,flush=True)
print("EVENS DONE")
