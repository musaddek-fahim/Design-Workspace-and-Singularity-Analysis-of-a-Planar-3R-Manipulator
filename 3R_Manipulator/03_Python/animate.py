"""Render actual CAD tessellation along the verified Python trajectory.
Requires FFmpeg for MP4. PNG keyframes are always produced; GIF is also exported.
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, FFMpegWriter, PillowWriter
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from model import *
from build_cad import make_parts,mesh,COLORS
S=ROOT/'05_Simulation'

def main():
    raw=np.loadtxt(ROOT/'04_Results/data/demonstration_trajectory.csv',delimiter=',',skiprows=1)
    frames=np.linspace(0,len(raw)-1,241,dtype=int);data=raw[frames]
    fig=plt.figure(figsize=(12.8,7.2),facecolor='white');ax=fig.add_axes([.02,.13,.62,.77],projection='3d');ax2=fig.add_axes([.70,.22,.27,.56])
    fig.suptitle('Planar 3R manipulator | CAD motion demonstration',fontsize=16,y=.96)
    fig.text(.055,.055,'Kinematic simulation • metres, seconds and degrees • no actuator or contact dynamics',fontsize=10,color='#444444')
    ax.set(xlim=(-80,650),ylim=(-300,300),zlim=(0,160),xlabel='x (mm)',ylabel='y (mm)',zlabel='z (mm)');ax.set_box_aspect((1.25,1,.35));ax.view_init(30,-62);ax.tick_params(labelsize=8)
    parts=[]
    for name,g,shape,_,_ in make_parts():
        v,f=mesh(shape);tri=v[f];normal=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);normal/=np.maximum(np.linalg.norm(normal,axis=1)[:,None],1e-12)
        color=np.array(COLORS[g]) if not any(s in name for s in ['shaft','washer','adapter']) else np.array([.57,.61,.65])
        intensity=.6+.4*np.abs(normal@np.array([.3,.4,.866]));poly=Poly3DCollection(tri,facecolors=intensity[:,None]*color,edgecolors='none');ax.add_collection3d(poly);parts.append((g,v,f,poly))
    angle=np.linspace(0,2*np.pi,200);cx=.32+.04*np.cos(angle);cy=.04*np.sin(angle)
    ax.plot(cx*1000,cy*1000,np.full_like(cx,100),'--',color='#b04030',lw=1.5)
    ax2.plot(cx,cy,'--',color='#b04030',lw=1.4,label='Commanded circle');line,=ax2.plot([],[],color='#245a81',lw=2,label='Tool trajectory');tip,=ax2.plot([],[],'o',color='#328475')
    ax2.set(xlim=(.25,.63),ylim=(-.1,.1),xlabel='x (m)',ylabel='y (m)',title='Tool path at z = 0.100 m');ax2.set_aspect('equal');ax2.grid(alpha=.2);ax2.legend(fontsize=8,loc='lower right')
    status=fig.text(.70,.82,'',fontsize=11,va='top');bottom=fig.text(.70,.13,'',fontsize=10,va='top')
    poses=fk(data[:,1:])
    def update(i):
        t=data[i,0];q=data[i,1:];p=joints(q)*1000;aa=np.cumsum(q)
        placements={'ground':(0,0,0),'link1':(0,0,aa[0]),'link2':(*p[1],aa[1]),'link3':(*p[2],aa[2])}
        for g,v,f,poly in parts:
            x,y,a=placements[g];R=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
            vv=v@R.T+np.array([x,y,0]);poly.set_verts(vv[f])
        line.set_data(poses[:i+1,0],poses[:i+1,1]);tip.set_data([poses[i,0]],[poses[i,1]])
        rank=np.linalg.matrix_rank(jacobian(q),tol=1e-10)
        status.set_text(('Orientation-controlled tracing' if t<=8 else 'Approach to full extension')+f'\nTime  {t:5.2f} s\nq = {np.rad2deg(q).round(1)}°')
        bottom.set_text(f'Planar pose Jacobian rank: {rank} / 3\n|det J| = {abs(np.linalg.det(jacobian(q))):.5f} m²'+('\nSINGULAR: radial velocity unavailable' if rank<3 else ''))
        return []
    for idx,tag in [(0,'01_start'),(40,'02_tracing'),(100,'03_tracing'),(160,'04_circle_complete'),(210,'05_near_extension'),(240,'06_singular')]:
        update(idx);fig.savefig(S/'frames'/f'{tag}.png',dpi=160)
    ani=FuncAnimation(fig,update,frames=len(data),interval=50,blit=False)
    ani.save(str(S/'cad_motion.mp4'),writer=FFMpegWriter(fps=20,codec='libx264',bitrate=2200,extra_args=['-pix_fmt','yuv420p']),dpi=100)
    # A smaller preview keeps the ZIP convenient to download.
    ani2=FuncAnimation(fig,lambda j:update(j*2),frames=121,interval=100,blit=False)
    ani2.save(str(S/'cad_motion_preview.gif'),writer=PillowWriter(fps=10),dpi=65)
    plt.close(fig);print('Saved CAD MP4, GIF and six keyframes.')

if __name__=='__main__':main()
