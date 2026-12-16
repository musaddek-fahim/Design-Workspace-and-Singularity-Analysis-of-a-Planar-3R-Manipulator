# Design-Workspace-and-Singularity-Analysis-of-a-Planar-3R-Manipulator

A computational and CAD-based study of a three-revolute-joint (3R) robotic manipulator designed for orientation-controlled inspection and trajectory tracing in a horizontal plane.

## Project Overview

This project develops and analyzes a planar 3R robotic arm with three rotational joints and link lengths of 250 mm, 250 mm, and 100 mm.

The study focuses on the manipulator's kinematic behavior, reachable and dexterous workspaces, Jacobian formulation, singularity conditions, and trajectory planning. Mathematical derivations are supported by Python-based numerical analysis, 3D CAD models, and motion simulation.

## Project Objectives

- Develop forward and inverse kinematic models.
- Derive and validate the manipulator Jacobian.
- Determine reachable and dexterous workspace boundaries.
- Identify and classify singular configurations.
- Analyze the effect of joint limits and link dimensions.
- Plan and simulate a circular trajectory.
- Develop 3D CAD assemblies and motion demonstrations.

## Technical Specifications

| Parameter | Specification |
|---|---|
| Manipulator type | Planar 3R |
| Degrees of freedom | 3 |
| Joint configuration | Revolute-Revolute-Revolute |
| Link lengths | 250, 250, 100 mm |
| Elbow joint limits | -150° to +150° |
| Maximum reachable radius | 600 mm |
| Dexterous workspace | 229.41–400 mm |
| Simulation duration | 12 seconds |
| Trajectory | Circular path tracing |

## Methodology

1. Denavit-Hartenberg parameter formulation.
2. Forward and inverse kinematic derivation.
3. Analytical and geometric Jacobian development.
4. Reachable and dexterous workspace computation.
5. Singularity and velocity analysis.
6. Trajectory planning using a quintic time law.
7. Python-based numerical verification.
8. CAD modeling and motion visualization.

## Tools and Technologies

- Python 3.12
- NumPy
- Matplotlib
- SymPy
- CadQuery
- SolidWorks-compatible STEP models
- CSV-based simulation data

## Project Results

- Calculated the reachable workspace with an outer radius of 600 mm and an inner radius of approximately 29.41 mm.
- Established a dexterous workspace annulus between approximately 229.41 mm and 400 mm.
- Identified full-pose singularity conditions within the selected joint limits.
- Generated a 200,000-sample workspace analysis.
- Simulated an 8-second circular tracing trajectory followed by a 4-second transition toward full extension.
- Achieved a maximum position reconstruction residual of approximately 1.79 × 10⁻¹⁶ m.
- Passed numerical verification of forward kinematics, inverse kinematics, and Jacobian calculations.

## Repository Structure

- `01_Report/` – Project report in PDF and DOCX formats.
- `02_CAD/` – STEP assemblies and bill of materials.
- `03_Python/` – Kinematic models, analytical scripts, and simulation code.
- `04_Results/` – Numerical data, plots, and validation outputs.
- `05_Simulation/` – Motion animation, video, and simulation frames.
- `06_SolidWorks/` – SolidWorks handoff scripts, joint motion data, and documentation.

## How to Run

1. Install Python 3.12.
2. Install the required dependencies using:

   `pip install -r requirements.txt`

3. Navigate to the `03_Python` directory.
4. Execute:

   `python run_all.py`

To skip animation generation:

`python run_all.py --skip-animation`

## Contributors

**Mir Al Musaddek Fahim**

**Jobaer Mozumdar**

Department of Mechanical and Production Engineering  
Islamic University of Technology (IUT)

Course: ME 4879 – Robotics  
Project Date: September 2026

## Notes

The CAD geometry is supplied in STEP format for SolidWorks import. Native SolidWorks conversion, rotary mates, and Motion Study execution were not verified as part of this project.

The simulation uses prescribed ideal joint motion and does not model actuator dynamics, friction, structural deformation, or feedback control.
