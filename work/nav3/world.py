from pathlib import Path
from math import *
import numpy as np
import sys,os
P=Path(__file__).parent.resolve()
OUT=P.parent.parent/'outputs'/'ASTRA_Navigator'
sys.path.insert(0,str(P))
N=4686
def original(t):
 return t if t<=26.1 else max(26.1,t-12.)
def norm(v):return v/max(1e-9,np.linalg.norm(v))
def basis(eye,target,roll=0,up=(0,0,1)):
 b=norm(np.array(eye)-np.array(target));x=norm(np.cross(up,b));y=np.cross(b,x)
 return np.stack([x*cos(roll)+y*sin(roll),-x*sin(roll)+y*cos(roll),b],axis=1)
def ease(t,a,b):
 u=min(1,max(0,(t-a)/(b-a)));return u*u*(3-2*u)
def curve(t,keys):
 h=np.array(keys);i=max(0,min(len(h)-2,np.searchsorted(h[:,0],t)-1))
 def D(k):
  if k<0 or k>=len(h)-1:return 0.
  return (h[k+1,1:]-h[k,1:])/(h[k+1,0]-h[k,0])
 def tangent(k):
  l=D(k-1);r=D(k)
  return np.where(l*r>0,2*l*r/(l+r+1e-12),0.)
 dt=h[i+1,0]-h[i,0];u=np.clip((t-h[i,0])/dt,0,1)
 return h[i,1:]*(1-u)**2*(1+2*u)+h[i+1,1:]*u*u*(3-2*u)+dt*u*(1-u)*((1-u)*tangent(i)-u*tangent(i+1))
def stage(t):
 if t<24.25:return 0
 if t<42.6:return 1
 if t<55.15:return 2
 if t<67.30:return 3
 return 4
def reactor_cam(t):
 if t<38.8:
  x,y,z,a,b,c,r,v=curve(t,[
  (24.25,98,32,34,82,7,-18,-.20,66),
  (25.8,77,11,14,81,-22,-15,-.17,63),
  (27.5,64,-14,8,54,-43,-21,-.10,58),
  (29.1,45,-36,6,21,-16,-22,.04,54),
  (30.7,27,-28,4,6,-8,-21,.11,53),
  (32.6,7,-16,3,-1,0,-21,.101,55),
  (33.9,-6,-19,7,-1,2,-19,.019,56),
  (35.5,-21,-45,21,-4,2,-13,-.071,58),
  (37.05,-21,-82,41,-1,0,-1,-.074,60),
  (38.1,-17.05,-92.574,55.624,0,0,12,-.069,61),
  (38.8,-12.4,-94.657,68.771,0,0,11,-.03,60),
  (39.85,-5.89,-94.752,94.752,0,0,8,.012,59)])
  return np.array([x,y,z]),(a,b,c),r,v
 t=t-12.
 # Width dictated by the diameter of the luminous lip, not the base.
 a,d,aim,roll,deg=curve(t,[
 (24.25,18,104,29,-.10,65),(26.05,31,108,12,-.07,61),
 (26.8,36,117,11,-.03,60),(27.85,45,134,8,.012,59),
 (28.86,56,152,8,.048,58),(29.20,58,174,0,.053,57),
 (29.55,66,263,21,.04,56),(30.6,80,426,147,0,57)])
 a=radians(a);eye=np.array([6.2*(t-28.8),-d*cos(a),d*sin(a)])
 return eye,(0,0,aim),roll,deg
def stcam(t):
 # position, transverse aim as fraction of forward distance, local roll, vfov
 x,y,z,dx,dy,r,v=curve(t,[
 (43.15,21,-5,-369,-.05,.065,-.08,67),
 (43.5,22,-4,-324,-.12,.055,-.12,70),
 (44.5,21,-3.8,-225,-.23,.10,-.25,72),
 (45.05,11,-18,-164,-.1,.20,-.30,74),
 (45.65,-3,-21,-118,.15,.22,-.13,74),
 (46.33,-17,-10,-69,.21,.16,.09,74),
 (47.05,-17,-10,-20,.1,.055,.22,73),
 (47.58,-17,-10,21,-.04,0,.23,72),
 (47.98,-17,-10,55,.15,.04,.19,71),
 (48.65,-23,-12,94,-.096,-.066,.125,67),
 (49.45,-41,-15,132,-.16,-.033,.065,62),
 (50.6,-71,-16,159,-.12,.015,.035,58),
 (52.5,-160,-32,179,.21,.106,.009,50.8),
 (55.3,-231,-44,189,.43,.16,0,45.2)])
 eye=np.array((x,y,z));return eye,eye+np.array((dx,dy,-1.)),r,v
def view(t):
 k=stage(t)
 if k==0:
  import mine
  import mine_refine
  a,b,r,d=mine_refine.adjust(t,*mine.camera(t));sun=mine.sun(t)
 elif k==1:
  a,b,r,d=reactor_cam(t);sun=(.44,.62,.63)
 elif k==3:
  a,b,r,d=stcam(t-12.);sun=(-.83,.46,-.41)
 else:
  a,b,r,d=(0,0,415),(0,0,0),0,50;sun=(-.76,.42,-.34)
 return np.array(a,dtype=float),basis(a,b,r,(0,1,0) if k>=2 else (0,0,1)),tan(radians(d)*.5),norm(np.array(sun))
def models(k):
 if k==0:
  import mine
  return mine.models()
 if k==1:
  import reactor
  return {'crucible':reactor.build}
 if k==3:
  import platform3d
  return platform3d.models()
 return {}
def instances(t):
 k=stage(t)
 if k==0:
  import mine
  return mine.instances(t)
 if k==1:return [('crucible',(0.,0.,0.),np.eye(3))]
 if k==3:
  import platform3d
  return platform3d.instances(t-12.)
 return []
def focus(t):
 if stage(t)==0:
  import mine
  return mine.focus(t)
 if stage(t)==1:return (0.,0.,-13.),236.
 return (0.,0.,-86.),580.

