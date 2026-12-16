"""Exact symbolic derivation and independent identity checks using SymPy."""
import sympy as s
from model import ROOT,save_json
q1,q2,q3=s.symbols('q_1 q_2 q_3', real=True)
l1,l2,l3=s.symbols('L_1 L_2 L_3', positive=True)
d1,d2,d3=s.symbols('d_1 d_2 d_3', real=True)
q=[q1,q2,q3];L=[l1,l2,l3];D=[d1,d2,d3]
def A(t,l,d):return s.Matrix([[s.cos(t),-s.sin(t),0,l*s.cos(t)],[s.sin(t),s.cos(t),0,l*s.sin(t)],[0,0,1,d],[0,0,0,1]])
As=[A(*v) for v in zip(q,L,D)];A12=s.simplify(As[0]*As[1]);T=s.simplify(A12*As[2])
f=s.Matrix([T[0,3],T[1,3],q1+q2+q3]);J=s.simplify(f.jacobian(q));det=s.trigsimp(s.expand_trig(J.det()))
assert s.trigsimp(det-l1*l2*s.sin(q2))==0
J6=s.zeros(6,3);J6[0,:]=J[0,:];J6[1,:]=J[1,:];J6[5,:]=J[2,:]
null=s.Matrix([l2,-(l1+l2),l1]);assert s.simplify(J.subs(q2,0)*null)==s.zeros(3,1)
Tinv=s.eye(4);Tinv[:3,:3]=T[:3,:3].T;Tinv[:3,3]=-T[:3,:3].T*T[:3,3]
assert all(s.trigsimp(s.expand_trig(x))==0 for x in T*Tinv-s.eye(4))
results={'A1':As[0],'A2':As[1],'A3':As[2],'A1_A2':A12,'R_T_H':T,'H_T_R':Tinv,'pose':f,'J_pose':J,'J_geometric':J6,'det_J':l1*l2*s.sin(q2),'extended_elbow_null_vector':null}
text=[];tex=[r'\documentclass{article}',r'\usepackage{amsmath,amssymb,geometry}',r'\geometry{margin=20mm}',r'\begin{document}',r'\section*{Exact symbolic derivation of the planar 3R arm}']
for name,value in results.items():
    text.extend([name,str(value),'']);tex.extend([r'\subsection*{'+name.replace('_',' ')+r'}',r'\[',s.latex(value),r'\]'])
tex.append(r'\end{document}')
(ROOT/'04_Results/data/symbolic_matrices.txt').write_text('\n'.join(text))
(ROOT/'07_Documentation/symbolic_derivation.tex').write_text('\n'.join(tex))
save_json(ROOT/'04_Results/data/symbolic_verification.json',{'sympy_version':s.__version__,'determinant_identity':True,'singular_null_vector':True,'inverse_transform_identity':True,'status':'PASS'})
print('PASS: symbolic determinant, inverse transform and singular null-space identities')
