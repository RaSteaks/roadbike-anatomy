"""Dual-sided cable disc in the same rotor-local frame as the hydraulic brake."""
from math import tau
from lib.geom import X, Y, Z, Vector, curve, radial

# The outer housing stops on the fixed bridge. Only the inner wire runs
# to the clamp on the swinging, U-shaped yoke.
STOP = Vector((26,0,26))
CLAMP = Vector((-7,0,36))
AXIS = (STOP-CLAMP).normalized()
FERRULE = STOP+AXIS*12


def body(g):
    # Recess the inboard cheek to clear the front spoke envelope. The
    # central slot remains open through the entire swept rotor diameter.
    for s in (-1,1):
        p = Y*s*10
        g.ring(p,Y,15.4,10.8,7.4,'black',32,1.1)
        for x in (-17,17):
            g.tube([p+X*x-Z*6,p+X*x+Z*6,p+X*x+Z*12],
                   [(3.8,4),(4.6,6),(4.3,5)],'ink',14,Y)
            g.rod(p+X*x+Z*11,p+X*x+Z*11+Y*s*5,2.9,'alloy',12)
        g.tube([p+X*11+Z*5,p+X*17+Z*15,p+X*22+Z*22,STOP],
               [(4,6),(3.7,5),(3.7,4),(4,5)],'black',14,Y)
    for x in (-17,17):
        g.block(X*x+Z*12.8,(8,26,7.2),'ink',1.4)
    g.rod(-Y*14+Z*11.5,Y*14+Z*11.5,1.55,'steel',12)
    g.ring(Y*14+Z*11.5,Y,2.25,1.5,1.2,'dark',14,.15)


def stop(g):
    g.rod(STOP-AXIS*3,STOP+AXIS*5,5,'black',16)
    g.ring(STOP+AXIS*5,AXIS,3.5,1,8,'alloy',16,.18)
    g.ring(STOP+AXIS*9,AXIS,4.3,2.5,6,'dark',16,.35)
    for i in range(12):
        p = STOP+AXIS*7+radial(tau*i/12,AXIS)*4.2
        g.rod(p,p+AXIS*4,.34,'black',6)


def yoke(g):
    # Both lobes share one pivot axis, but the bridge clears the pad pin
    # above the rotor. Preserve the opening instead of a solid lever slab.
    for s in (-1,1):
        y = 15.2 if s<0 else 17.2
        p = Y*s*y
        g.ring(p,Y,11.9,6.6,3.2,'steel',32,.65)
        g.ring(p+Y*s*1.35,Y,8.4,3.1,1.3,'black',24,.2)
        g.rod(p+Y*s*1.6,p+Y*s*2,3.2,'dark',6)
        g.tube([p-X*2+Z*7,p-X*3+Z*15,p-X*5+Z*24,p-X*7+Z*29,
                CLAMP-Z*5+Y*s*11,CLAMP-Z*5+Y*s*4,CLAMP-Z*5],
               [(1.8,9),(1.7,6.8),(1.55,5.4),(1.65,5),(1.8,5),(1.9,5),(2,5)],
               'steel',16,Y)
    g.rod(CLAMP-Y*6,CLAMP+Y*6,5.1,'alloy',22)
    g.bolt(CLAMP+Y*6,Y,4.7,'steel')
    g.rod(CLAMP,CLAMP-AXIS*12,.79,'steel',10)
    g.rod(CLAMP-AXIS*10,CLAMP-AXIS*15,1.28,'alloy',12)


def shoe(g, side):
    # Use short ears and a red backing plate, without the tall hydraulic
    # cooling fins that would obstruct the cable yoke.
    g.block(Y*side*3,(25,13,2.3),'copper',1,Y)
    g.block(Y*side*4.7,(28,15.6,1.6),'red',.65,Y)
    g.block(Y*side*4.7+Z*8,(8,6,1.6),'red',.6,Y)
    g.ring(Y*side*4.7+Z*11.5,Y,4,1.7,1.6,'red',22,.32)
    g.tube(curve([Y*side*y+Z*z+X*x for x,y,z in
                 ((-9,2.4,7),(-6,2.5,9),(0,3,12),(6,2.5,9),(9,2.4,7))],2),
           .47,'steel',8)


def pressure_plate(g, side):
    p = Y*side
    g.rod(p*5.5,p*8.5,9.6,'alloy',24)
    g.ring(p*7.6,Y,10.5,8.9,3.5,'dark',24,.28)


def ramp(g, side, detail=False):
    p = Y*side
    g.ring(p*12.8,Y,10.6,4.4,3.6,'steel',24,.38)
    g.rod(p*10,p*15.5,4.45,'black',18)
    if detail:
        # Mirror the ramps so a single yoke rotation pushes the two
        # pressure plates in opposite directions along the disc axis.
        for i in range(3):
            a = tau*i/3
            g.tube([p*(11.3-j*.15)+radial(a+j*.10)*7 for j in range(6)],
                   (1.6,.55),'dark',12,radial(a))
