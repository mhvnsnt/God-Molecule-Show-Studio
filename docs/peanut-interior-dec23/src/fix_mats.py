import bpy
def setmat(name,color,alpha=None):
    m=bpy.data.materials[name]; bs=m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=(*color,1)
    if alpha is not None:
        bs.inputs['Alpha'].default_value=alpha
        try: m.surface_render_method='BLENDED'
        except Exception: pass
setmat('Brain_Pink',(0.82,0.28,0.32))
_bs=bpy.data.materials['Brain_Pink'].node_tree.nodes['Principled BSDF']
if 'Emission Color' in _bs.inputs: _bs.inputs['Emission Color'].default_value=(0.45,0.10,0.12,1)
if 'Emission Strength' in _bs.inputs: _bs.inputs['Emission Strength'].default_value=0.55
setmat('Skull_Bone',(0.85,0.78,0.62),alpha=0.22)
setmat('Interior_Throat',(0.24,0.045,0.055))
setmat('Interior_Palate',(0.55,0.18,0.16))
bpy.ops.wm.save_as_mainfile(filepath='/home/hatch/workspace/god-molecule-interior-dec23/rig/peanut_interior_rig.blend')
print('MATS DONE')
