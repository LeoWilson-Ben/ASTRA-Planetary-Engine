from math import *
from itertools import product
import random
palette={
 'white':(.87,.87,.83,.25,.33,0), 'ivory':(.73,.72,.655,.32,.42,0),
 'grey':(.47,.512,.54,.53,.4,0),'steel':(.46,.49,.51,.84,.265,0),
 'dark':(.228,.262,.284,.64,.40,0),'black':(.104,.115,.135,.36,.44,0),
 'red':(.78,.155,.065,.32,.36,0),'orange':(1,.4,.047,.36,.32,0),
 'gold':(.93,.605,.199,.77,.32,0),'glass':(.04,.14,.20,.63,.09,0),
 'light':(.82,.94,1,.05,.18,7),'amber':(1,.515,.14,.0,.18,5),
 'signal':(1,.12,.017,.12,.2,12),'blue':(.18,.69,1,0,.22,5),
 'concrete':(.46,.462,.433,.05,.77,0),'road':(.21,.235,.24,.07,.68,0)}
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,k):return tuple(x*k for x in a)
def normalize(v):return mul(v,1/max(1e-10,hypot(*v)))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def basis(a,b):
 z=normalize(sub(b,a));x=normalize(cross((0,0,1) if abs(z[2])<.999 else (0,1,0),z));y=cross(z,x)
 return (x,y,z)
class Geometry:
 def __init__(self):
  self.verts=[];self.faces=[];self.mats=[];self.smooth=[]
 def mesh(self,verts,faces,mat,smooth=False):
  off=len(self.verts);self.verts.extend(verts)
  ff=[tuple(off+j for j in f) for f in faces]
  self.faces.extend(ff);self.mats.extend([mat]*len(ff));self.smooth.extend([smooth]*len(ff))
 def _block(self,p,axes,mat,b=0):
  if b<=0:
   vs=[tuple(p[i]+a*axes[0][i]+c*axes[1][i]+d*axes[2][i] for i in range(3)) for a,c,d in product([-1,1],repeat=3)]
   self.mesh(vs,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],mat);return
  l=[hypot(*axis) for axis in axes];b=min(b,.85*min(l))
  if b<1.e-7:return
  vs=[];fs=[];ids={}
  for s in product([-1,1],repeat=3):
   for k in range(3):
    ids[s,k]=len(vs)
    vs.append(tuple(p[i]+sum(s[j]*axes[j][i]*(1 if j==k else 1-b/l[j]) for j in range(3)) for i in range(3)))
   fs.append([ids[s,k] for k in range(3)])
  for k in range(3):
   i=(k+1)%3;j=(k+2)%3
   def idx(x,y,z,axis):
    s=[0]*3;s[i]=x;s[j]=y;s[k]=z;return ids[tuple(s),axis]
   for z in [-1,1]:
    fs.append([idx(x,y,z,k) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]])
   for x,y in product([-1,1],repeat=2):
    fs.append([idx(x,y,-1,i),idx(x,y,1,i),idx(x,y,1,j),idx(x,y,-1,j)])
  for f in fs:
   N=cross(sub(vs[f[1]],vs[f[0]]),sub(vs[f[2]],vs[f[0]]))
   if sum(x*y for x,y in zip(N,sub(vs[f[0]],p)))<0:f.reverse()
  self.mesh(vs,fs,mat)
 def box(self,pos,size,mat,rot=0,bevel=0):
  c=cos(rot);s=sin(rot);x,y,z=mul(size,.5)
  self._block(pos,((x*c,x*s,0),(-y*s,y*c,0),(0,0,z)),mat,bevel)
 def beam(self,a,b,width,mat,depth=None):
  x,y,z=basis(a,b)
  self._block(mul(add(a,b),.5),(mul(x,width*.5),mul(y,(depth or width)*.5),mul(sub(b,a),.5)),mat)
 def cyl(self,a,b,r,mat,n=12,r2=None):
  x,y,z=basis(a,b);r2=r if r2 is None else r2
  vs=[]
  for p,R in ((a,max(.00005,r)),(b,max(.00005,r2))):
   for i in range(n):
    u=R*cos(tau*i/n);v=R*sin(tau*i/n)
    vs.append(tuple(p[j]+u*x[j]+v*y[j] for j in range(3)))
  self.mesh(vs,[(i,(i+1)%n,n+(i+1)%n,i+n) for i in range(n)],mat,n>=10)
  self.mesh(vs,[tuple(reversed(range(n))),tuple(range(n,n*2))],mat)
 def torus(self,pos,r,minor,mat,n=48,m=8):
  vs=[];fs=[]
  for i in range(n):
   for j in range(m):
    R=r+minor*cos(tau*j/m)
    vs.append(add(pos,(R*cos(tau*i/n),R*sin(tau*i/n),minor*sin(tau*j/m))))
    u=(i+1)%n;v=(j+1)%m
    fs.append((i*m+j,u*m+j,u*m+v,i*m+v))
  self.mesh(vs,fs,mat,True)

