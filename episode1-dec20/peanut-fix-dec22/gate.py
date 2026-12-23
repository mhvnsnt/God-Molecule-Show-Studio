from PIL import Image
import numpy as np, json, os
OUT='/home/hatch/workspace/god-molecule-peanut-fix-dec22/proof'
def white_roi(name):
    a=np.asarray(Image.open(f'{OUT}/{name}.png').convert('RGB')).astype(int)
    return int((a[110:190,30:355].min(2)>200).sum())
rest=white_roi('04_eyes_close'); blink=white_roi('03_blink_close')
gate={'eye_roi_white_rest':rest,'eye_roi_white_blink':blink,
      'blink_closure_pct':round(100*(1-blink/max(rest,1)),1)}
print(json.dumps(gate,indent=1))
json.dump(gate,open(f'{OUT}/white_gate.json','w'),indent=1)
