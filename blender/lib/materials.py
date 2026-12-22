import bpy

# sRGB swatches, metallic and perceptual roughness
FINISH = {
    'paint': ('b6ced1', .58, .24), 'edge': ('e1edeb', .46, .22),
    'ink': ('1a2935', .55, .3), 'carbon': ('28343f', .42, .34),
    'rim': ('202b35', .35, .32), 'rubber': ('171b20', .02, .72),
    'tread': ('25282b', .04, .61), 'tan': ('ad8254', .12, .59),
    'alloy': ('727f8e', .76, .28), 'steel': ('c1cdd5', .81, .235),
    'machined': ('c5c8cb', .82, .27),
    'dark': ('394656', .73, .29), 'black': ('0d141c', .35, .37),
    'gold': ('d89a53', .69, .29), 'copper': ('b66a42', .63, .32),
    'red': ('e74e30', .37, .27), 'blue': ('357e9d', .55, .25),
    'leather': ('242930', .05, .54), 'foam': ('566373', .18, .58),
    'screen': ('85b1b2', .2, .18), 'yellow': ('f4bd37', .22, .33),
}


def material(key):
    name = 'RBA.' + key
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    hex_color, metal, rough = FINISH[key]
    rgba = [((v/255+.055)/1.055)**2.4 for v in bytes.fromhex(hex_color)] + [1]
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = rgba
    mat.use_nodes = True
    shader = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    shader.inputs['Base Color'].default_value = rgba
    shader.inputs['Metallic'].default_value = mat.metallic = metal
    shader.inputs['Roughness'].default_value = mat.roughness = rough
    if key in ('paint', 'carbon', 'rim'):
        shader.inputs['Clearcoat'].default_value = .4
    return mat
