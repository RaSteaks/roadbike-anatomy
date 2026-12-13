from lib.hierarchy import empty
from parts.saddle import build as make_saddle


def build():
    root=empty('SaddleLayers')
    make_saddle(root,True)
    return root
