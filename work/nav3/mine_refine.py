"""Continuous camera corrections for the icefield sequence (metres and degrees)."""
import numpy as np
from math import atan2, radians, hypot, cos, sin

def pulse(t,a,b,c,d):
    if t<=a or t>=d:return 0.
    if b<=t<=c:return 1.
    u=(t-a)/(b-a) if t<b else (d-t)/(d-c)
    return u*u*(3.-2.*u)

def adjust(t,eye,target,roll,deg):
    # offset world-space position and line of sight independently.
    cam=np.array(eye,dtype=float)
    look=np.asarray(target)-cam
    az=atan2(look[0],look[1])
    el=atan2(look[2],hypot(look[0],look[1]))
    dist=hypot(*look)
    if 3.1<t<6.41:
        a=pulse(t,3.1,4.24,4.55,6.41)
        b=pulse(t,3.18,4.13,4.25,5.74)
        lateral=pulse(t,3.38,4.21,4.21,5.92)
        cam+=np.array((2.28*b+6.21*lateral,-10.55*a,3.66*a+3.01*b))
        az+=radians(1.1*a-1.72*b-7.29*lateral)
        el-=radians(.73*a+3.76*b)
        deg+=1.74*a
    if 10.45<t<14.42:
        f=pulse(t,10.45,12.27,12.46,14.42)
        el+=radians(2.37*f)
        deg+=5.28*f
        az-=radians(.84*f)
    if 15.7<t<20.25:
        a=pulse(t,15.73,17.62,17.62,19.54)
        h=pulse(t,15.98,17.76,17.76,19.74)
        c=pulse(t,16.2,17.6,17.6,19.51)
        f=pulse(t,16.08,17.44,17.82,19.35)
        cam+=np.array((-30.6*a,-53.41*a,37.94*h))
        az-=radians(15.54*c)
        el-=radians(17.71*c)
        deg+=16.16*f
        roll-=radians(5.6*c)
    if 19.46<t<22.7:
        a=pulse(t,19.46,20.72,20.86,22.7)
        cam+=np.array((-42.6*a,0.,-4.35*a))
        az+=radians(7.26*a)
        el+=radians(.04*a)
        roll-=radians(6.4*a)
    return cam,cam+dist*np.array((sin(az)*cos(el),cos(az)*cos(el),sin(el))),roll,deg

