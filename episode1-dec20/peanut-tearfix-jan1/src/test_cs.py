import bpy, sys
bpy.ops.wm.open_mainfile(filepath='peanut_tearfix_v2.blend')
o=bpy.data.objects['Peanut']
m=o.modifiers.new('TearCorrectiveSmooth','CORRECTIVE_SMOOTH')
m.factor=0.7; m.iterations=25; m.vertex_group='mouth_roi'; m.use_pin_boundary=False
# move before WeightedNormal if present
print('modifiers',[x.name for x in o.modifiers])
bpy.ops.wm.save_as_mainfile(filepath='peanut_tearfix_v4.blend')
