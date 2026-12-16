"""Parametric B-rep CAD using CadQuery/OpenCascade; units are millimetres.
STEP assemblies, rigid groups for SolidWorks, individual parts, meshes and drawings.
The model is a kinematic concept, not a manufacturing release.
"""
import csv,json,itertools
import numpy as np
import cadquery as cq
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from model import ROOT, L, joints,save_json
CAD=ROOT/'02_CAD';F=ROOT/'04_Results/figures'
COLORS={'ground':(.30,.34,.39),'link1':(.16,.39,.58),'link2':(.83,.53,.18),'link3':(.19,.56,.46)}

def cylinder(radius,z,height,x=0,y=0,hole=0):
    w=cq.Workplane('XY').workplane(offset=z).center(x,y).circle(radius)
    if hole:w=w.circle(hole)
    return w.extrude(height).val()

def link(length,width,z,thickness=12):
    r=width/2
    w=(cq.Workplane('XY').workplane(offset=z).moveTo(0,-r).lineTo(length,-r)
       .threePointArc((length+r,0),(length,r)).lineTo(0,r).threePointArc((-r,0),(0,-r)).close().extrude(thickness))
    for x in [0,length]:w=w.cut(cq.Workplane('XY').workplane(offset=z-1).center(x,0).circle(6.5).extrude(thickness+2))
    return w.val()

def make_parts():
    base=cq.Workplane('XY').box(140,140,12,centered=(True,True,False))
    for x,y in itertools.product([-55,55],repeat=2):base=base.cut(cq.Workplane('XY').center(x,y).circle(4.5).extrude(12))
    return [
      ('base_plate','ground',base.val(),'Aluminium concept','140 x 140 x 12; 4 holes diameter 9'),
      ('pedestal','ground',cylinder(35,12,20),'Aluminium concept','diameter 70 x 20'),
      ('shoulder_shaft','ground',cylinder(6,32,14),'Steel concept','diameter 12 x 14'),
      ('shoulder_washer','ground',cylinder(12,32,2,hole=6.5),'Steel concept','diameter 24 x 2; bore 13'),
      ('link_1','link1',link(250,36,34),'Aluminium concept','250 centres; width 36; thickness 12; holes 13'),
      ('elbow_shaft','link1',cylinder(6,34,44,x=250),'Steel concept','diameter 12 x 44'),
      ('elbow_spacer','link1',cylinder(12,46,18,x=250,hole=6.5),'Aluminium concept','diameter 24 x 18; bore 13'),
      ('link_2','link2',link(250,36,64),'Aluminium concept','250 centres; width 36; thickness 12; holes 13'),
      ('wrist_shaft','link2',cylinder(6,64,44,x=250),'Steel concept','diameter 12 x 44'),
      ('wrist_spacer','link2',cylinder(12,76,18,x=250,hole=6.5),'Aluminium concept','diameter 24 x 18; bore 13'),
      ('link_3','link3',link(100,28,94),'Aluminium concept','100 centres; width 28; thickness 12; holes 13'),
      ('tool_adapter','link3',cylinder(8,106,10,x=100).fuse(cylinder(6,96,10,x=100)),'Steel concept','diameter 16 cap; diameter 12 locating pin')]

def placements(q):
    p=joints(q)*1000;a=np.cumsum(q)
    return {'ground':(0,0,0),'link1':(0,0,float(np.rad2deg(a[0]))),
            'link2':(*p[1],float(np.rad2deg(a[1]))),'link3':(*p[2],float(np.rad2deg(a[2])))}

def posed(shape,placement):
    x,y,angle=placement
    return shape.rotate((0,0,0),(0,0,1),angle).translate((x,y,0))

def mesh(shape):
    v,f=shape.tessellate(.25,.2);return np.array([[p.x,p.y,p.z] for p in v]),np.array(f)

def render_cad(parts,q,name,exploded=False):
    fig=plt.figure(figsize=(9,5.5));ax=fig.add_subplot(111,projection='3d');pl=placements(q)
    allv=[]
    for j,(n,g,s,mat,desc) in enumerate(parts):
        sh=posed(s,pl[g]);v,faces=mesh(sh)
        if exploded:v[:,2]+={'ground':0,'link1':60,'link2':120,'link3':180}[g]
        tri=v[faces];normal=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);norm=np.linalg.norm(normal,axis=1);normal=normal/np.maximum(norm[:,None],1e-15)
        light=np.array([-.4,-.5,1]);light/=np.linalg.norm(light)
        intensity=.55+.45*np.abs(normal@light)
        color=np.array(COLORS[g]) if 'shaft' not in n and 'washer' not in n and 'adapter' not in n else np.array([.57,.61,.65])
        ax.add_collection3d(Poly3DCollection(tri,facecolors=np.clip(intensity[:,None]*color,0,1),edgecolors='none',linewidths=0))
        allv.append(v)
    v=np.vstack(allv);mins=v.min(axis=0);maxs=v.max(axis=0);center=(mins+maxs)/2;span=max(maxs[:2]-mins[:2])*1.10
    ax.set_xlim(center[0]-span/2,center[0]+span/2);ax.set_ylim(center[1]-span/2,center[1]+span/2);ax.set_zlim(0,maxs[2]+20)
    ax.set_box_aspect((1,1,.45 if exploded else .30));ax.view_init(elev=30,azim=-62)
    ax.set(xlabel='x (mm)',ylabel='y (mm)',zlabel='z (mm)');ax.tick_params(labelsize=8)
    ax.set_title(('Exploded concept assembly' if exploded else 'Solid CAD assembly')+' | q = '+str(np.round(np.rad2deg(q),1).tolist())+'°',fontsize=12)
    fig.tight_layout();fig.savefig(F/(name+'.png'),dpi=240,bbox_inches='tight');plt.close(fig)

def drawing():
    from matplotlib.patches import Circle,Rectangle,Arc
    fig,axs=plt.subplots(2,2,figsize=(10,6))
    for ax,(length,width,label) in zip(axs.flat,[(250,36,'Link 1 and Link 2'),(100,28,'Link 3'),(140,140,'Base plate')]):
        r=width/2
        if label=='Base plate':
            ax.add_patch(Rectangle((-70,-70),140,140,fill=False,lw=1.5))
            for x,y in itertools.product([-55,55],repeat=2):ax.add_patch(Circle((x,y),4.5,fill=False,lw=1.2))
            ax.annotate('',(-70,-85),(70,-85),arrowprops=dict(arrowstyle='<->'));ax.text(0,-100,'140 mm',ha='center')
            ax.text(0,85,'4 × Ø9 on 110 × 110 pattern',ha='center',fontsize=9);ax.set_xlim(-100,100);ax.set_ylim(-110,110)
        else:
            ax.plot([0,length],[-r,-r],'k');ax.plot([0,length],[r,r],'k');ax.add_patch(Arc((0,0),width,width,theta1=90,theta2=270));ax.add_patch(Arc((length,0),width,width,theta1=-90,theta2=90))
            for x in [0,length]:ax.add_patch(Circle((x,0),6.5,fill=False));ax.plot([x,x],[-r-5,r+5],color='gray',ls='-.',lw=.5)
            ax.annotate('',(0,-r-15),(length,-r-15),arrowprops=dict(arrowstyle='<->'));ax.text(length/2,-r-30,f'{length} mm centres',ha='center')
            ax.text(length/2,r+15,f'Width {width} mm | 2 × Ø13',ha='center',fontsize=9);ax.set_xlim(-30,length+30);ax.set_ylim(-r-45,r+40)
        ax.set_aspect('equal');ax.axis('off');ax.set_title(label+' | thickness 12 mm',fontsize=11)
    ax=axs[1,1];ax.axis('off');ax.text(0,1,'ASSEMBLY DATUMS',fontsize=12,weight='bold',va='top')
    ax.text(0,.82,'All dimensions in millimetres\nLink midplanes: z = 40, 70, 100\nRevolute shafts: diameter 12\nJoint axes: parallel to +z\nNominal shaft to bore diametral gap: 1\n\nConcept geometry only\nFits, bearings, drives and fasteners\nrequire detailed mechanical design.',va='top',fontsize=11,linespacing=1.5)
    fig.tight_layout();fig.savefig(F/'cad_dimensions.png',dpi=240,bbox_inches='tight');fig.savefig(CAD/'dimensioned_layout.svg',bbox_inches='tight');plt.close(fig)

def main():
    parts=make_parts();rows=[];groups={g:[] for g in COLORS}
    for n,g,s,mat,desc in parts:
        assert s.isValid() and len(s.Solids())==1 and s.Volume()>0,n
        cq.exporters.export(s,str(CAD/'parts'/f'{n}.step'));cq.exporters.export(s,str(CAD/'meshes'/f'{n}.stl'))
        again=cq.importers.importStep(str(CAD/'parts'/f'{n}.step')).val()
        assert again.isValid() and abs(again.Volume()-s.Volume())/s.Volume()<1e-7
        b=s.BoundingBox();rows.append({'part':n,'rigid_group':g,'quantity':1,'material_assumption':mat,'dimensions_mm':desc,'volume_mm3':s.Volume(),'bbox_x_mm':b.xlen,'bbox_y_mm':b.ylen,'bbox_z_mm':b.zlen})
        groups[g].append(s)
    for g,ss in groups.items():cq.exporters.export(cq.Compound.makeCompound(ss),str(CAD/'rigid_groups'/f'{g}.step'))
    with (CAD/'bill_of_materials.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    for tag,degs in [('design_pose',[30,60,-45]),('extended_singularity',[0,0,0]),('interior_singularity',[30,0,90])]:
        q=np.deg2rad(degs);pl=placements(q);ass=cq.Assembly(name='Planar_3R_'+tag)
        for n,g,s,_,_ in parts:ass.add(posed(s,pl[g]),name=n,color=cq.Color(*COLORS[g]))
        ass.save(str(CAD/f'assembly_{tag}.step'))
    render_cad(parts,np.deg2rad([30,60,-45]),'cad_assembly');render_cad(parts,np.deg2rad([30,60,-45]),'cad_exploded',True);drawing()
    # Interference sample checks across distinct rigid groups; touching faces have zero volume.
    traj=np.loadtxt(ROOT/'04_Results/data/demonstration_trajectory.csv',delimiter=',',skiprows=1)
    max_intersection=0;worst=None
    for idx in np.linspace(0,len(traj)-1,41,dtype=int):
        pl=placements(traj[idx,1:]);gs={g:cq.Compound.makeCompound([posed(s,pl[g]) for s in ss]) for g,ss in groups.items()}
        for ga,gb in itertools.combinations(gs,2):
            v=gs[ga].intersect(gs[gb]).Volume()
            if v>max_intersection:max_intersection=float(v);worst=[int(idx),ga,gb]
    validation={'cadquery_version':cq.__version__,'part_count':len(parts),'rigid_group_count':4,'all_parts_valid':True,
                'step_roundtrip_volume_relative_tolerance':1e-7,'interference_sample_count':41,
                'maximum_cross_group_intersection_mm3':max_intersection,'worst_sample':worst,
                'scope':'Sampled demonstration poses only; not an exhaustive collision-free workspace proof.',
                'solidworks_native_execution':'Not run; SolidWorks unavailable in build environment.'}
    save_json(ROOT/'04_Results/data/cad_validation.json',validation)
    print(json.dumps(validation,indent=2))

if __name__=='__main__':main()
