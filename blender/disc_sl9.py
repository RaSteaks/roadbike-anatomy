"""Fit the existing SL9 study to the published size 56 landmarks in millimetres."""
from math import sin, cos, radians, sqrt, tan

import numpy as np


def fit_sl9(scene):
    if scene.get('Size'):
        return
    # Interpolate in world space so fittings and projected lettering follow
    # the very same displacement field as the skin beneath them.
    def ramp(x):
        a = np.clip(x,0,1)
        return a*a*(3-2*a)

    original_rear = -sqrt(410**2-70**2)
    original_front = 390+495/tan(radians(73))+45/sin(radians(73))
    rear = -sqrt(410**2-72**2)
    front = rear+991
    for obj in scene.objects:
        if obj.type!='MESH':
            continue
        mesh = obj.data
        points = np.empty(len(mesh.vertices)*3,dtype=np.float32)
        mesh.vertices.foreach_get('co',points)
        origin = np.array(obj.matrix_world.translation)*1000
        xyz = points.reshape(-1,3)*1000 + origin
        x,_,z = xyz.T.copy()
        aft = ramp((-x-179)/155)
        fork = ramp((x-290)/90)
        head = fork*ramp((z-420)/210)
        seat = ramp((z-560)/140)*(1-ramp((x+85)/320))
        # Extend the lower head tube while retaining circular bearing lands.
        axis = (834-z)*sin(radians(73))+(x-390)*cos(radians(73))
        along = axis+14*ramp((axis-15)/110)
        dx = 5+along*cos(radians(73.5))-axis*cos(radians(73))
        dz = axis*sin(radians(73))-along*sin(radians(73.5))
        xyz[:,0] += aft*(rear-original_rear)+(fork-head)*(front-original_front)+head*dx+seat*7*cos(radians(73.5))
        xyz[:,2] += -2+2*(aft+fork-head)+head*dz-seat*7*sin(radians(73.5))
        points[:] = ((xyz-origin)/1000).ravel()
        mesh.vertices.foreach_set('co',points)
        mesh.update()
    scene['Size'] = '56 | landmarks fitted, sections estimated'
    scene['Geometry mm'] = 'Stack 565 / reach 395 / HT 157 / ST 494 / wheelbase 991 / CS 410 / drop 72'
