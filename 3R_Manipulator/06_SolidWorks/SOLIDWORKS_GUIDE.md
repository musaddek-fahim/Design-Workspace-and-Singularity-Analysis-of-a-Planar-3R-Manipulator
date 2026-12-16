# SolidWorks import and motion setup

## What is supplied and what has been verified

The STEP models contain valid boundary-representation solids. All twelve individual parts were imported back through OpenCascade and checked for validity and volume agreement. Three positioned STEP assemblies, four rigid multibody group STEP files, twelve separate part STEP files and STL previews are provided.

SolidWorks was not available during project creation. No native SLDPRT or SLDASM file, SolidWorks screenshot, native mate solution or SolidWorks Motion result is claimed as completed. The supplied Windows automation is an unexecuted conversion aid. The delivered MP4 and plots were generated in Python from the same CAD geometry and kinematics.

## Fastest way to open the model

1. In SolidWorks, choose File > Open and select `02_CAD/assembly_design_pose.step`.
2. Confirm millimetres. Run Import Diagnostics and inspect the imported solids. The centre distances must be 250, 250 and 100 mm.
3. Save the result in native SolidWorks format. A STEP assembly may import differently depending on 3D Interconnect and STEP import settings. If it imports as a multibody part, use the four-group procedure below when you need articulation.
4. Open `assembly_extended_singularity.step` and `assembly_interior_singularity.step` to inspect those configurations directly.

## Reproducible native conversion with Python on Windows

Install `pywin32` and `numpy` in your Windows Python environment. Start SolidWorks and locate your actual `.asmdot` assembly template. Run:

```powershell
py -m pip install pywin32 numpy
py solidworks_build.py --assembly-template "C:\your_template_folder\Assembly.asmdot"
```

The script imports `ground`, `link1`, `link2` and `link3` from `02_CAD/rigid_groups`, saves each as a multibody SLDPRT, inserts them into an assembly, applies the 30°, 60°, -45° design pose and fixes the components. The output folder must be empty. Existing native files are never overwritten. The log records actual SaveAs status. API behavior and templates can differ by installation; this path has not been executed here.

STEP conversion preserves solid geometry, not the original CadQuery feature history. The editable parametric source is `03_Python/build_cad.py`. Rebuild in Python after changing design dimensions, or create native sketches and extrudes from the supplied dimensioned layout if a SolidWorks feature tree is required.

## Articulated assembly with three rotary degrees of freedom

Use the four rigid-group parts. Fix `ground`. Float the other three parts. Remove temporary fixed constraints on them before mating. Components in the group files already have their correct local z coordinates; each group's origin is at its proximal joint XY position with z = 0.

| Joint | Concentric surfaces | Axial relation | Free rotation |
|---|---|---|---|
| J1 | Ground shoulder shaft Ø12 and link1 proximal hole Ø13 | Link1 lower face z34 coincident with shoulder washer top z34 | q1 about +z |
| J2 | Link1 elbow shaft Ø12 and link2 proximal hole Ø13 | Link2 lower face z64 coincident with elbow spacer top z64 | q2 about +z |
| J3 | Link2 wrist shaft Ø12 and link3 proximal hole Ø13 | Link3 lower face z94 coincident with wrist spacer top z94 | q3 about +z |

For each pair use one concentric mate and one coincident planar-face mate. Leave **Lock rotation** off. Check that exactly three independent rotations remain. J1 and J3 represent full revolutions; ±180° is an angle representation, not an artificial discontinuity. Apply an elbow limit of -150° to +150°. Depending on angle-mate conventions, you may need reference planes and an angular offset to represent signed angles. Check q2 = 0 with links 1 and 2 aligned in the same direction.

Rigid group membership intentionally combines each plate with the shaft and spacer attached to its distal end. The ground group includes the stationary shoulder support. This produces four kinematic bodies even though the CAD model contains twelve separate parts.

## SolidWorks motion reproduction

1. In the articulated assembly create an Animation or Motion Study. Actual Motion Analysis availability depends on your license.
2. Use three rotary motion drivers. Define each relative joint rotation about +z, counterclockwise viewed from above. The local link orientations are q1, q2 and q3; do not mistakenly drive joints 2 and 3 with cumulative angles.
3. `motor_joint_1.csv` to `motor_joint_3.csv` contain time and **absolute relative-joint angle** for the eight-second tracing benchmark. To use a displacement-from-start driver, subtract each column's first angle before importing. Choose degrees, not radians. Set the initial pose to the first row before applying displacement profiles.
4. The full 12-second sequence is in `04_Results/data/demonstration_trajectory.csv`, with angles in radians. It includes a smooth approach to the extended singularity.
5. Depending on the SolidWorks version, motion function builders may require a text table, different delimiters, or point entry. Treat the CSV as source data and inspect the preview before solving. The files are not native Motion Study documents.
6. Compare the tool reference point at local (100,0,100) mm in `link3` against the Python trajectory. Select or construct this reference point; the top of the tool adapter is at z116 and is not the mathematical tool reference.
7. Check that the traced circle has centre (320,0) mm, radius 40 mm and constant orientation 0°. At final extension the reference must be (600,0,100) mm.

## Geometry assumptions

This is a concept model. It omits detailed bearings, shaft retention, drive motors, cabling, manufacturing tolerances, load rating and contact dynamics. Shaft-to-hole clearance is nominal. The software elbow limit is not a modeled hard stop. Layered links reduce overlap but do not establish a globally collision-free workspace. Python checked 41 poses on the delivered demonstration and found no positive cross-group interference volume. Run additional collision and structural checks before fabrication.
