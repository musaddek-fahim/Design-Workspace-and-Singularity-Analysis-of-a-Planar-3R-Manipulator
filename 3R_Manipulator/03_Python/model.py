"""3R arm model. SI units (metres, radians, seconds); column-vector transforms."""
from pathlib import Path
import json
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
L = np.array([0.25, 0.25, 0.10])
D = np.array([0.04, 0.03, 0.03])
LIMITS = np.deg2rad([[-180, 180], [-150, 150], [-180, 180]])
SEED = 4879

def wrap(a):
    return (np.asarray(a) + np.pi) % (2*np.pi) - np.pi

def dh(theta, a, d, alpha=0.0):
    c,s,ca,sa = np.cos(theta),np.sin(theta),np.cos(alpha),np.sin(alpha)
    return np.array([[c,-s*ca,s*sa,a*c],[s,c*ca,-c*sa,a*s],
                     [0,sa,ca,d],[0,0,0,1]],float)

def chain(q):
    T = np.eye(4); out = [T.copy()]
    for qi,li,di in zip(q,L,D):
        T = T @ dh(qi,li,di); out.append(T.copy())
    return out

def fk(q):
    """Vectorized [x,y,phi] with unwrapped summed orientation."""
    a = np.cumsum(np.asarray(q), axis=-1)
    return np.stack([np.sum(L*np.cos(a),axis=-1),
                     np.sum(L*np.sin(a),axis=-1), a[..., -1]],axis=-1)

def joints(q):
    """Origin, elbow, wrist and tool in XY, metres."""
    a=np.cumsum(q)
    return np.vstack([np.zeros(2),np.cumsum(np.column_stack([L*np.cos(a),L*np.sin(a)]),axis=0)])

def jacobian(q):
    a=np.cumsum(q)
    return np.vstack([-np.cumsum((L*np.sin(a))[::-1])[::-1],
                       np.cumsum((L*np.cos(a))[::-1])[::-1],np.ones(3)])

def geometric_jacobian(q):
    """Tool-point geometric Jacobian [vx,vy,vz,wx,wy,wz]."""
    pts=joints(q); J=np.zeros((6,3))
    for i in range(3):
        r=pts[-1]-pts[i]
        J[:,i]=[-r[1],r[0],0,0,0,1]
    return J

def ik(pose, elbow=1, enforce_limits=True):
    x,y,phi=np.asarray(pose,float)
    w=np.array([x-L[2]*np.cos(phi),y-L[2]*np.sin(phi)])
    c2=(w@w-L[0]**2-L[1]**2)/(2*L[0]*L[1])
    if abs(c2)>1+1e-12: raise ValueError('Position and orientation are unreachable')
    q2=np.arctan2(elbow*np.sqrt(max(0,1-np.clip(c2,-1,1)**2)),np.clip(c2,-1,1))
    q1=np.arctan2(w[1],w[0])-np.arctan2(L[1]*np.sin(q2),L[0]+L[1]*np.cos(q2))
    q=np.array([wrap(q1),q2,wrap(phi-q1-q2)])
    if enforce_limits and not within_limits(q): raise ValueError('Pose violates joint limits')
    return q

def within_limits(q, tol=1e-10):
    return bool(np.all((q>=LIMITS[:,0]-tol)&(q<=LIMITS[:,1]+tol)))

def radii(q2max=np.deg2rad(150), lengths=L):
    l1,l2,l3=lengths
    rwmin=np.sqrt(max(0,l1*l1+l2*l2+2*l1*l2*np.cos(q2max)))
    rwmax=l1+l2
    rmin=max(0,rwmin-l3,l3-rwmax)
    # General exact dexterous test: abs(r-l3)>=rwmin AND r+l3<=rwmax.
    return dict(wrist_min_m=rwmin,wrist_max_m=rwmax,reach_min_m=rmin,
                reach_max_m=rwmax+l3,dex_outer_m=rwmax-l3,
                dex_annulus_inner_m=l3+rwmin)

def pose_condition(q):
    # Normalize translations by a stated characteristic length of 0.5 m.
    return np.linalg.cond(np.diag([2.,2.,1.]) @ jacobian(q))

def save_json(path,data):
    Path(path).write_text(json.dumps(data,indent=2,allow_nan=False),encoding='utf-8')
