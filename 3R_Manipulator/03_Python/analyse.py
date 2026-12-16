"""Reproduce workspace, exact boundaries, singularity plots, IK motion and checks."""
import argparse, json, platform
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Wedge
from model import *
F=ROOT/'04_Results/figures'; DATA=ROOT/'04_Results/data'; SIM=ROOT/'05_Simulation'
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'savefig.dpi':220,'font.family':'DejaVu Sans'})
COL=['#245a81','#c47b25','#328475']

def savefig(fig,name):
    fig.savefig(F/(name+'.png'),bbox_inches='tight',facecolor='white')
    fig.savefig(F/(name+'.svg'),bbox_inches='tight',facecolor='white')
    plt.close(fig)

def equal(ax,lim=.66):
    ax.set_aspect('equal');ax.set_xlim(-lim,lim);ax.set_ylim(-lim,lim)
    ax.set_xlabel('x (m)');ax.set_ylabel('y (m)');ax.grid(alpha=.18)

def draw_arm(ax,q,label=None):
    p=joints(q)
    for i in range(3): ax.plot(p[i:i+2,0],p[i:i+2,1],'-o',color=COL[i],lw=4,ms=6)
    ax.plot(*p[-1],'ko',ms=4)
    if label: ax.set_title(label)
    return p

def workspace(n):
    rng=np.random.default_rng(SEED);q=rng.uniform(LIMITS[:,0],LIMITS[:,1],(n,3)); p=fk(q)
    np.savez_compressed(DATA/'workspace_samples.npz',q_rad=q,pose=p)
    r=radii();a=np.linspace(0,2*np.pi,720)
    fig,axs=plt.subplots(1,2,figsize=(10.5,4.6))
    axs[0].scatter(p[:,0],p[:,1],s=.15,c='#4a86a8',alpha=.3,rasterized=True)
    for rr in [r['reach_min_m'],r['reach_max_m']]:axs[0].plot(rr*np.cos(a),rr*np.sin(a),'k',lw=1)
    equal(axs[0]);axs[0].set_title(f'Reachable workspace | {n:,} samples')
    axs[1].add_patch(Wedge((0,0),r['dex_outer_m'],0,360,width=r['dex_outer_m']-r['dex_annulus_inner_m'],facecolor='#b7d9ce',label='All planar orientations'))
    for rr in [r['reach_min_m'],r['reach_max_m']]:axs[1].add_patch(Circle((0,0),rr,fill=False,color='gray',lw=1))
    axs[1].plot(.32+.04*np.cos(a),.04*np.sin(a),color='#9b342e',lw=2,label='Drawing path')
    equal(axs[1]);axs[1].set_title('Exact dexterous workspace');axs[1].legend(loc='lower left',fontsize=8)
    fig.tight_layout();savefig(fig,'workspace')
    fig,ax=plt.subplots(figsize=(6.8,5))
    ax.add_patch(Wedge((0,0),.6,0,360,width=.2,facecolor='#efd4be',alpha=.8,label='Singular pose positions: q2 = 0'))
    for rr in [r['reach_min_m'],.6]:ax.add_patch(Circle((0,0),rr,fill=False,color='black',lw=1))
    pts=[]
    for q3 in np.linspace(-np.pi,np.pi,19):
        qs=np.column_stack([a,np.zeros(len(a)),np.full(len(a),q3)])
        pp=fk(qs);ax.plot(pp[:,0],pp[:,1],color='#b77946',alpha=.35,lw=.5)
    for qq,lab in [(np.deg2rad([0,0,0]),'Outer boundary'),(np.deg2rad([70,0,90]),'Interior pose')]:
        pp=draw_arm(ax,qq);ax.annotate(lab,pp[-1],xytext=(-65,10),textcoords='offset points',fontsize=9)
    equal(ax);ax.legend(loc='lower left',fontsize=8);ax.set_title('Pose singularity locus in position space')
    savefig(fig,'singular_workspace')
    # Joint-limit sensitivity: analytic, with comparison sample clouds.
    fig,axs=plt.subplots(1,3,figsize=(10.5,3.4))
    sensitiv=[]
    for ax,deg in zip(axs,[120,150,180]):
        lim=LIMITS.copy();lim[1]=np.deg2rad([-deg,deg]);qq=rng.uniform(lim[:,0],lim[:,1],(35000,3));pp=fk(qq)
        ax.scatter(pp[:,0],pp[:,1],s=.18,alpha=.3,color='#4a86a8');equal(ax);ax.set_title(f'Elbow limit ±{deg}°')
        rr=radii(np.deg2rad(deg));sensitiv.append({'elbow_limit_deg':deg,**rr})
    fig.tight_layout();savefig(fig,'joint_limit_comparison')
    save_json(DATA/'workspace_boundaries.json',{'baseline':r,'joint_limit_cases':sensitiv,'sample_count':n,'seed':SEED})
    # Numerical dexterous check independently uses wrist inequalities, with IK spot checks below.
    radii_grid=np.linspace(0,.6,601);phis=np.linspace(-np.pi,np.pi,1440,endpoint=False)
    R=np.sqrt(radii_grid[:,None]**2+L[2]**2-2*radii_grid[:,None]*L[2]*np.cos(phis))
    fraction=np.mean((R>=r['wrist_min_m']-1e-12)&(R<=r['wrist_max_m']+1e-12),axis=1)
    np.savetxt(DATA/'orientation_coverage.csv',np.c_[radii_grid,fraction],delimiter=',',header='radius_m,feasible_orientation_fraction_1440_angles',comments='')
    return q,p,r

def singularity_figures():
    fig,axs=plt.subplots(1,2,figsize=(10,3.5))
    deg=np.linspace(-150,150,601)
    axs[0].plot(deg,.0625*np.abs(np.sin(np.deg2rad(deg))),color=COL[0]);axs[0].set(xlabel='q2 (degrees)',ylabel='|det J| (m²)',title='Planar pose manipulability')
    d=np.r_[np.linspace(.05,5,120),np.linspace(5,150,300)]
    cond=[pose_condition(np.deg2rad([30,x,0])) for x in d]
    axs[1].semilogy(d,cond,color=COL[1]);axs[1].set(xlabel='q2 (degrees)',ylabel='Condition number of normalized J',title='Approach to the extended elbow')
    for ax in axs:ax.grid(alpha=.2)
    fig.tight_layout();savefig(fig,'singularity_metrics')
    fig,axs=plt.subplots(1,3,figsize=(10,3.5))
    for ax,qq,title in zip(axs,[[0,90,0],[0,10,0],[0,0,0]],['Regular pose','Near singularity','Fully extended']):
        q=np.deg2rad(qq);u,s,v=np.linalg.svd(jacobian(q)[:2]);a=np.linspace(0,2*np.pi,300)
        ellipse=u@np.diag(s)@np.array([np.cos(a),np.sin(a)])
        ax.plot(ellipse[0],ellipse[1],color=COL[0],lw=2)
        ax.set_aspect('equal');ax.set_xlim(-.75,.75);ax.set_ylim(-.75,.75);ax.grid(alpha=.2)
        ax.set(xlabel='vx (m/s)',ylabel='vy (m/s)',title=title+'\nq = '+str(qq)+'°')
    fig.tight_layout();savefig(fig,'velocity_ellipses')

def motion():
    t=np.linspace(0,8,801);u=t/8;s=10*u**3-15*u**4+6*u**5
    sd=(30*u**2-60*u**3+30*u**4)/8
    a=2*np.pi*s;ad=2*np.pi*sd
    poses=np.c_[.32+.04*np.cos(a),.04*np.sin(a),np.zeros_like(a)]
    vel=np.c_[-.04*np.sin(a)*ad,.04*np.cos(a)*ad,np.zeros_like(a)]
    q=np.array([ik(p) for p in poses]);qd=np.array([np.linalg.solve(jacobian(qi),vi) for qi,vi in zip(q,vel)])
    det=np.array([np.linalg.det(jacobian(qi)) for qi in q]);cond=np.array([pose_condition(qi) for qi in q])
    errs=np.linalg.norm(fk(q)[:,:2]-poses[:,:2],axis=1)
    arr=np.c_[t,q,qd,poses,det,cond]
    np.savetxt(DATA/'drawing_trajectory.csv',arr,delimiter=',',header='time_s,q1_rad,q2_rad,q3_rad,q1dot_rad_s,q2dot_rad_s,q3dot_rad_s,x_m,y_m,phi_rad,detJ_m2,normalized_condition',comments='')
    for i in range(3):np.savetxt(ROOT/f'06_SolidWorks/motor_joint_{i+1}.csv',np.c_[t,np.rad2deg(q[:,i])],delimiter=',',header='time_s,absolute_joint_angle_deg',comments='')
    ts=np.linspace(0,4,401);us=ts/4;ss=10*us**3-15*us**4+6*us**5
    qs=(1-ss[:,None])*q[-1];all_t=np.r_[t,8+ts[1:]];all_q=np.vstack([q,qs[1:]])
    np.savetxt(DATA/'demonstration_trajectory.csv',np.c_[all_t,all_q],delimiter=',',header='time_s,q1_rad,q2_rad,q3_rad',comments='')
    fig,axs=plt.subplots(2,2,figsize=(10,6))
    axs[0,0].plot(poses[:,0],poses[:,1],'k--',lw=2,label='Command');act=fk(q);axs[0,0].plot(act[:,0],act[:,1],color=COL[2],label='FK of IK solution');axs[0,0].set_aspect('equal');axs[0,0].set(xlabel='x (m)',ylabel='y (m)',title='40 mm radius drawing path');axs[0,0].legend(fontsize=8)
    for i in range(3):
        axs[0,1].plot(t,np.rad2deg(q[:,i]),label=f'q{i+1}',color=COL[i]);axs[1,0].plot(t,np.rad2deg(qd[:,i]),label=f'q{i+1}',color=COL[i])
    axs[0,1].set(xlabel='Time (s)',ylabel='Joint angle (degrees)',title='Joint positions');axs[0,1].legend(fontsize=8)
    axs[1,0].set(xlabel='Time (s)',ylabel='Joint rate (degrees/s)',title='Joint velocities')
    axs[1,1].plot(t,cond,color=COL[0]);axs[1,1].set(xlabel='Time (s)',ylabel='Normalized condition number',title='Dexterity along the drawing path')
    for ax in axs.flat:ax.grid(alpha=.2)
    fig.tight_layout();savefig(fig,'drawing_results')
    results={'duration_s':8,'sample_dt_s':.01,'circle_center_m':[.32,0],'circle_radius_m':.04,
             'max_position_residual_m':float(errs.max()),'max_orientation_residual_rad':float(np.max(np.abs(wrap(fk(q)[:,2])))),
             'q_min_deg':np.rad2deg(q.min(axis=0)).tolist(),'q_max_deg':np.rad2deg(q.max(axis=0)).tolist(),
             'max_abs_qdot_deg_s':np.rad2deg(np.max(np.abs(qd),axis=0)).tolist(),
             'minimum_abs_detJ_m2':float(np.min(abs(det))),'maximum_normalized_condition':float(cond.max()),
             'all_joint_limits_satisfied':all(within_limits(qi) for qi in all_q)}
    save_json(DATA/'simulation_summary.json',results)
    return all_t,all_q,results

def verify(q,p,r):
    checks={};maxT=maxJ=maxGeo=0.;rng=np.random.default_rng(42)
    for qi in q[:300]:
        T=chain(qi)[-1];pp=fk(qi)
        expected=np.array([[np.cos(pp[2]),-np.sin(pp[2]),0,pp[0]],[np.sin(pp[2]),np.cos(pp[2]),0,pp[1]],[0,0,1,.1],[0,0,0,1]])
        maxT=max(maxT,float(abs(T-expected).max()));eps=1e-6
        fd=np.column_stack([(fk(qi+eps*np.eye(3)[i])-fk(qi-eps*np.eye(3)[i]))/(2*eps) for i in range(3)])
        maxJ=max(maxJ,float(abs(fd-jacobian(qi)).max()));maxGeo=max(maxGeo,float(abs(geometric_jacobian(qi)[[0,1,5]]-jacobian(qi)).max()))
        assert np.max(abs(T[:3,:3].T@T[:3,:3]-np.eye(3)))<1e-12
        assert abs(np.linalg.det(jacobian(qi))-.0625*np.sin(qi[1]))<1e-12
    checks.update(fk_matrix_max_error=maxT,jacobian_finite_difference_max_error=maxJ,geometric_jacobian_max_error=maxGeo)
    assert maxT<1e-12 and maxJ<1e-8 and maxGeo<1e-12
    pr=np.linalg.norm(p[:,:2],axis=1);assert pr.min()>=r['reach_min_m']-1e-12 and pr.max()<=r['reach_max_m']+1e-12
    checks['sampled_radius_min_m']=float(pr.min());checks['sampled_radius_max_m']=float(pr.max())
    for qi in [np.deg2rad([0,0,0]),np.deg2rad([30,0,80]),np.deg2rad([0,180,20])]:assert np.linalg.matrix_rank(jacobian(qi),tol=1e-10)==2
    assert np.linalg.matrix_rank(jacobian(np.deg2rad([30,0,80]))[:2])==2
    assert np.linalg.matrix_rank(jacobian(np.zeros(3))[:2])==1
    # At the inner workspace boundary a joint stop, not rank loss, limits motion.
    qi=np.deg2rad([-75,150,105]);assert abs(np.linalg.norm(fk(qi)[:2])-r['reach_min_m'])<1e-12
    assert np.linalg.matrix_rank(jacobian(qi))==3
    # Independent IK reconstruction for both elbow branches across 200 random reachable poses.
    maxIK=0.
    for pp in p[:200]:
        for branch in [-1,1]:
            qi=ik(pp,branch);diff=fk(qi)-pp;diff[2]=wrap(diff[2]);maxIK=max(maxIK,float(np.max(abs(diff))))
    assert maxIK<1e-10;checks['ik_roundtrip_max_error']=maxIK
    # All sampled orientations at interior dexterous radii are feasible; points outside have witnesses of failure.
    for rad in [.23,.3,.39]:
        for phi in np.linspace(-np.pi,np.pi,73): ik([rad,0,phi])
    for pp in [[.2,0,0],[.41,0,np.pi]]:
        try: ik(pp)
        except ValueError: pass
        else: raise AssertionError('Expected unreachable orientation')
    checks['status']='PASS';checks['python']=platform.python_version();checks['numpy']=np.__version__;checks['matplotlib']=matplotlib.__version__
    save_json(DATA/'verification.json',checks)
    return checks

def kinematic_diagram():
    fig=plt.figure(figsize=(8,5));ax=fig.add_axes([.09,.12,.54,.82]);q=np.deg2rad([30,60,-45]);p=draw_arm(ax,q)
    for i,(pt,angle) in enumerate(zip(p,[0,q[0],sum(q[:2]),sum(q)])):
        for off,col,lab in [(0,'#ab3a3a','x' if i==0 else ('n' if i==3 else f'x{i}')),(np.pi/2,'#278252','y' if i==0 else ('o' if i==3 else f'y{i}'))]:
            vec=.048*np.array([np.cos(angle+off),np.sin(angle+off)]);ax.arrow(*pt,*vec,width=.0017,head_width=.009,color=col,length_includes_head=True);ax.text(*(pt+vec*1.18),lab,color=col,fontsize=10)
        ax.annotate(['O0 / J1','O1 / J2','O2 / J3','O3 / H'][i],pt,xytext=[(-40,-18),(-65,-18),(-62,-3),(12,-5)][i],textcoords='offset points',fontsize=9)
    for i in range(3):ax.text(*(np.mean(p[i:i+2],axis=0)+[[.012,-.04],[.016,-.018],[.04,-.01]][i]),f'L{i+1} = {int(L[i]*1000)} mm',fontsize=10)
    ax.set_aspect('equal');ax.set(xlim=(-.10,.43),ylim=(-.08,.57),xlabel='x (m)',ylabel='y (m)');ax.grid(alpha=.18)
    fig.text(.69,.60,'All joint axes: +z\n(out of the page)\n\nFrame heights\nO0: 0 mm\nO1: 40 mm\nO2: 70 mm\nH: 100 mm',fontsize=10,ha='left',va='top')
    savefig(fig,'kinematic_frames')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--samples',type=int,default=200000);args=ap.parse_args()
    for d in [F,DATA,SIM]:d.mkdir(parents=True,exist_ok=True)
    q,p,r=workspace(args.samples);singularity_figures();t,qq,summary=motion();checks=verify(q,p,r);kinematic_diagram()
    print(json.dumps({'simulation':summary,'verification':checks},indent=2))
