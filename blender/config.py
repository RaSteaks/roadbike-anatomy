import json
from pathlib import Path
from math import radians, sin, cos, sqrt, tan
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / 'public'
BUILDS = json.loads((ROOT/'content/builds.json').read_text())
# Drawing coordinates in mm, +X forward, -Y drive side. Meshes and transforms
# are converted once at the Blender boundary. glTF exports Y up.
BSD, TYRE = 622, 28
R = BSD / 2 + TYRE
STACK, REACH, DROP, STAY = 565, 390, 70, 410
HTA, STA, OFFSET = radians(73), radians(73.5), 45
CRANK, BAR, ROTORS = 172.5, 400, (140, 160)
# Lateral position of the rotor-side spoke seats. All front shells share
# the 160 mm caliper envelope, even with different flange diameters.
FRONT_FLANGE = 20
BB = Vector((0, 0, R-DROP))
REAR = Vector((-sqrt(STAY**2 - DROP**2), 0, R))
# The 130 mm QR rear end brings the dropout, cassette and hanger inboard
# together. The tyre, bottom bracket and chainrings stay on their datums.
QR_INSET = (142-130)/2
# Lower threaded eye of the replaceable hanger, relative to the rear axle.
HANGER_EYE = Vector((-14, -80, -34))
HEAD = BB + Vector((REACH, 0, STACK))
STEER = Vector((-cos(HTA), 0, sin(HTA)))
CROWN = HEAD - STEER * 143
FRONT = Vector((REACH + (STACK-DROP)/tan(HTA)+OFFSET/sin(HTA), 0, R))
SEAT = Vector((-cos(STA), 0, sin(STA)))
TOP = BB + SEAT*536
CLAMP = BB + SEAT*707 + Vector((-10, 0, 0))
STEM = HEAD + STEER*45
BARS = STEM + Vector((106, 0, 6))
ARM = Vector((sin(.69), 0, -cos(.69)))*CRANK
CATEGORIES = {
    'frameset': (0, 0, 45), 'wheelset': (0, 0, -180),
    'groupset': (-25, -310, -190), 'cockpit': (280, 0, 265),
    'saddle': (-90, 0, 325), 'pedals': (235, -460, -320)
}
