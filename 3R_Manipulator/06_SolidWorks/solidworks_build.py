r"""Windows-only SolidWorks STEP-to-native assembly conversion.
NOT executed or validated against SolidWorks in the supplied build environment.
Run with SolidWorks open, no unsaved documents, and a valid assembly template:
  py solidworks_build.py --assembly-template "C:\path\Assembly.asmdot"
Requires: py -m pip install pywin32 numpy
Imports four rigid multibody groups; creates a positioned, fixed assembly.
For a freely articulated assembly, follow SOLIDWORKS_GUIDE.md to add mates.
"""
import argparse,json,sys,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
GROUPS=['ground','link1','link2','link3']

def transform_values(x,y,angle):
    # SolidWorks uses rows of the local basis (row-vector representation).
    c,s=math.cos(angle),math.sin(angle)
    return [c,s,0,-s,c,0,0,0,1,x,y,0,1,0,0,0]

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--assembly-template',type=Path,required=True);ap.add_argument('--output',type=Path,default=ROOT/'06_SolidWorks/native_output');args=ap.parse_args()
    if sys.platform!='win32':raise SystemExit('This conversion requires Windows with licensed SolidWorks installed.')
    if not args.assembly_template.is_file():raise SystemExit('Assembly template was not found.')
    import pythoncom
    import win32com.client as wc
    from win32com.client import VARIANT
    pythoncom.CoInitialize();sw=wc.Dispatch('SldWorks.Application');sw.Visible=True
    out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
    if any(out.glob('*.SLD*')):raise SystemExit('Output contains native files. Choose an empty output directory to prevent overwrites.')
    status={'native_imports':[],'assembly':None,'note':'Fixed display assembly; articulated mates are a separate manual setup.'}
    docs=[]
    for g in GROUPS:
        path=ROOT/'02_CAD/rigid_groups'/f'{g}.step';errors=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0)
        imp=sw.GetImportFileData(str(path))
        if imp is None:raise RuntimeError(f'No STEP import interface for {path}')
        doc=sw.LoadFile4(str(path),'',imp,errors)
        if doc is None:raise RuntimeError(f'STEP import failed for {g}; SolidWorks error {errors.value}')
        if doc.GetType()!=1:raise RuntimeError(f'{g} was not imported as a part. Import STEP as multibody part, disable 3D Interconnect if needed, then retry in a new output directory.')
        target=out/f'{g}.SLDPRT'
        err=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);warn=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0)
        ok=doc.Extension.SaveAs(str(target),0,1,None,err,warn)
        if not ok or not target.exists():raise RuntimeError(f'SaveAs failed for {target}; error {err.value}, warning {warn.value}')
        docs.append(doc);status['native_imports'].append({'file':str(target),'save_error':err.value,'save_warning':warn.value})
    ass=sw.NewDocument(str(args.assembly_template.resolve()),0,0.,0.)
    if ass is None:raise RuntimeError('Could not create assembly from the supplied template.')
    mathutil=sw.GetMathUtility()
    q1,q2,q3=map(math.radians,[30,60,-45]);x1=.25*math.cos(q1);y1=.25*math.sin(q1);x2=x1+.25*math.cos(q1+q2);y2=y1+.25*math.sin(q1+q2)
    places=[(0,0,0),(0,0,q1),(x1,y1,q1+q2),(x2,y2,q1+q2+q3)]
    for g,(x,y,a) in zip(GROUPS,places):
        comp=ass.AddComponent5(str(out/f'{g}.SLDPRT'),0,'',False,'',0.,0.,0.)
        if comp is None:raise RuntimeError(f'Failed to insert {g}. Keep all imported part documents open.')
        comp.Name2=g
        ass.ClearSelection2(True);comp.Select4(False,None,False);ass.UnfixComponent()
        tr=mathutil.CreateTransform(VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,transform_values(x,y,a)))
        comp.Transform2=tr
        ass.ClearSelection2(True);comp.Select4(False,None,False);ass.FixComponent()
    ass.ClearSelection2(True);ass.EditRebuild3();ass.ViewZoomtofit2()
    err=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);warn=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0)
    target=out/'Planar_3R_design_pose.SLDASM';ok=ass.Extension.SaveAs(str(target),0,1,None,err,warn)
    if not ok or not target.exists():raise RuntimeError(f'Assembly save failed: error {err.value}; warning {warn.value}')
    status['assembly']={'file':str(target),'save_error':err.value,'save_warning':warn.value}
    (out/'conversion_log.json').write_text(json.dumps(status,indent=2));print(f'Saved native imported parts and fixed assembly to {out}. See the guide for mates and motion.')

if __name__=='__main__':main()
