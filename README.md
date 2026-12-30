# Robotic palletizing with the ABB IRB 4600

**Universiti Kebangsaan Malaysia · Manufacturing Automation · Group 8**  
Semester 1, 2026/2027 · Implementation of Robot Arm Simulation in Assembly Lines

[![Robotic palletizing in CoppeliaSim. Open the demonstration video.](Figures/Preview.jpg)](Project/Demo.mp4)

[**Watch the simulation**](Project/Demo.mp4) · [**Read the PDF**](Project/Report.pdf) · [**Download the scene**](Project/FloorPalletizer.ttt) · [**Review the Lua controller**](Project/Palletizer.lua) · [**Inspect the data**](Project/Reference-Run.csv)

[**Motion and speed plots**](#96-recorded-robot-motion) · [**Cycle comparison**](#91-cycle-time-analysis) · [**Download the motion log**](Analysis/Data/floor-motion.csv) · [**Reproduce the charts**](Analysis/README.md)

## Abstract

Can a single robot stack 12-can trays on a floor pallet in an average of 6–7 seconds per tray? Lowering the pallet by 365 mm increased the distance the tool had to descend. To recover time, we started lowering the tray during horizontal travel and fed the next tray while the arm was away from the conveyor.

In CoppeliaSim, the ABB IRB 4600 stacked **18 trays in two layers** and returned home in **116.70 s**. The mean cycle took **6.48 s**, meeting the target. Compared with the raised-pallet design, the revised cell saved 48.90 s per pallet. Shortening the outward and return paths accounted for 36.00 s of that saving. The simulation evaluated timing, geometry and control logic. Physical trials are still needed to assess vacuum grip, payload and safe operating speeds.

| Key performance indicator | Raised pallet | Floor pallet |
|---|---:|---:|
| Trays per pallet | 18 | 18 |
| Cans per pallet | 216 | 216 |
| Startup through final return | 165.60 s | **116.70 s** |
| Mean time per tray | 9.20 s | **6.48 s** |
| Equivalent rate | 391.30 trays/h | **555.27 trays/h** |

*[Tables 5 and 7 in the PDF](Project/Report.pdf) supply the baseline. The [18-row run log](Project/Reference-Run.csv) records the revised design. Both rates exclude pallet exchange and downtime.*

![Completed tray cycles over time for both designs](Figures/Motion/Completed-cycles.png)

The floor cell finished all 18 cycles while the raised cell had completed 12. Each step counts a return to the conveyor. We recorded both runs in CoppeliaSim, using the published floor scene and a [reconstruction of the earlier schedule](Analysis/README.md#what-the-raised-configuration-represents).

## Contents

| Background and design | Analysis and results |
|---|---|
| [Run the simulation](#run-the-simulation) | [6. Mathematical modelling](#60-mathematical-modelling) |
| [Repository structure](#repository-structure) | [7. Control system and programming](#70-control-system-and-programming) |
| [1. Introduction](#10-introduction) | [8. Simulation demonstration](#80-simulation-demonstration) |
| [2. Types of robotic arms](#20-types-of-robotic-arms) | [9. Results and discussion](#90-results-and-discussion) |
| [3. Manufacturing and automation](#30-manufacturing-and-automation) | [10. Advantages and challenges](#100-advantages-and-challenges) |
| [4. Case study and robot selection](#40-case-study-and-robot-selection) | [11. Recommendations](#110-recommendations) |
| [5. Simulation design and cell layout](#50-simulation-design-and-cell-layout) | [12. Conclusion](#120-conclusion) · [References](#references) |

## Run the simulation

1. Download the repository using **Code → Download ZIP** and extract it to a writable location. Alternatively, open the [scene file](Project/FloorPalletizer.ttt) and select **Download raw file**.
2. In **CoppeliaSim EDU 4.10.0**, choose **File → Open scene** and open `FloorPalletizer.ttt`. Keep the simulation time step at **50 ms**.
3. Press **Play**. Watch the status panel for the belt state, vacuum state, current layer and completed tray count.
4. The desktop scene pauses after the last return. Check for **18 / 18 trays**, two complete layers and **116.70 s** elapsed. Press **Stop** to reset.
5. Compare the new `floor_cycles.csv` beside the scene with the [reference CSV](Project/Reference-Run.csv). Each run overwrites the generated file. Save a copy before changing parameters.

The scene contains the controller. To test a change, edit the embedded **Palletizer** script in a copy of the scene. The standalone Lua file is provided for review.

## Repository structure

| File or directory | Purpose |
|---|---|
| [Project/FloorPalletizer.ttt](Project/FloorPalletizer.ttt) | Runnable floor-pallet cell with embedded Lua |
| [Project/Palletizer.lua](Project/Palletizer.lua) | Controller source, including motion, checks and logging |
| [Project/Reference-Run.csv](Project/Reference-Run.csv) | Target coordinates, event times and release residuals for each tray |
| [Project/Demo.mp4](Project/Demo.mp4) | Full run at normal speed with on-screen captions |
| [Project/Report.pdf](Project/Report.pdf) | 24-page report with 22 numbered equations, linked figures and two appendices |
| [Analysis/](Analysis/README.md) | Motion logger, six exported CSVs, validation checks and plotting script |
| [Figures/](Figures/) | Simulation views, animations, dimensioned diagrams and plots |

## 1.0 Introduction

### 1.1 Problem statement

A beverage line delivers every tray to the same pickup point. The destination changes on every cycle. The arm must reach the far corners, keep the package level and withdraw without striking neighbouring trays. Once the ninth tray is down, the next release must be one tray height higher.

The original cell used a raised pallet. The arm finished travelling horizontally before it descended and rose fully before returning. Removing the stand lowered the deck from 500 mm to 135 mm. We investigated whether overlapping parts of the motion could meet the cycle-time target despite the longer descent.

### 1.2 Objectives and evaluation criteria

| Objective | Evidence used to assess it |
|---|---|
| Place 216 cans in 18 transfers | Nine trays per layer, two aligned layers and 18 logged releases |
| Verify the arm model | Reconstruct pickup and first release from the six joint angles and check tool orientation |
| Meet the 6–7 s mean cycle target | Divide elapsed simulation time through the final return by 18 |
| Check placement and clearance | Evaluate centre error against 1 mm, verify orientation and review sampled intersections |

## 2.0 Types of robotic arms

Robot geometry determines which positions and orientations the tool can reach. The comparison follows the [International Federation of Robotics classification](https://ifr.org/img/worldrobotics/WR_Industrial_Robots_2023_Sources_and_Methods.pdf#page=17). The suitability assessments below apply to this layout.

| Configuration | How it moves | Implication for this task |
|---|---|---|
| Articulated | Rotary joints move the shoulder, elbow and wrist. | A six-axis arm can reach across the cell and keep the pad facing down as the base turns. |
| Cartesian or gantry | Three linear axes travel at right angles. | The rectangular grid is straightforward to program. An overhead frame would have to span both stations. |
| SCARA | Two parallel rotary joints provide planar reach, usually with a vertical slide. | A candidate for level transfers if the selected model covers the horizontal span and vertical stroke. |
| Delta or parallel | Several linked arms position a common platform. | A candidate for overhead picking. The complete tray load and low pallet corners would need to fit its operating envelope. |
| Cylindrical | Base rotation combines with radial and vertical slides. | The motion fits a radial layout. The slides must cover both the extended and retracted portions of the path. |

**Collaborative operation** describes how people and a robot share a task. It can use an articulated arm. The safety assessment must cover the tool, the load and potential trapping points as well as the robot. This project models an automated cell without people inside the working area. See the [OSHA technical manual on industrial robot systems](https://www.osha.gov/otm/section-4-safety-hazards/chapter-4).

## 3.0 Manufacturing and automation

### 3.1 Production methods

The same factory can use several production methods. A beverage line illustrates the distinction between material flow and individual handling operations. [OpenStax discusses production process choices](https://openstax.org/books/introduction-business-2e/pages/10-2-the-production-process-how-do-we-make-it).

| Method | Example | Relevance to the model |
|---|---|---|
| Job production | Fabricating a custom gripper | One design meets a specific handling need. |
| Batch production | Preparing one beverage recipe at a time | A product change can require a different tray or stacking pattern. |
| Mass production | Filling and packing identical cans | Repeated pack sizes allow a fixed pickup point and a regular grid. |
| Continuous processing | A stream of liquid passing through treatment equipment | The upstream flow can continue while downstream packages move in separate steps. |

The simulated station performs **discrete material handling**. The sensor stops one tray at a time and the controller counts completed transfers. Eighteen transfers form one pallet load.

### 3.2 Automation strategy

A manual station relies on an operator to lift and align trays. A semi-automated station might convey each tray to a person who stacks it. Here, the controller coordinates feeding, pickup, release and return automatically for one pallet.

The cell combines a **fixed** conveyor path with a **programmable** robot sequence. Changing the pitch or layer count requires corresponding changes to the program and clearance checks. A **flexible** version could identify different packs and select validated stacking patterns during production. The present run uses one product and one pattern. See [UTI’s overview of automation types](https://www.uti.edu/blog/robotics-and-automation/types-of-automation).

## 4.0 Case study and robot selection

### 4.1 Beverage manufacturing

At Bavaria Brewery, two conveyors supply wrapped packs to four robots that distribute them across lanes serving three palletizing stations. [Yaskawa reports 100,000 cans/h for the installation](https://www.yaskawa.za.com/use-cases/case/revolutionary-processes-in-the-beverage-industry-yaskawa_u434). The parallel stations make that figure unsuitable as a benchmark for one simulated arm.

The practical lesson is to have a package ready when the robot returns. Our single conveyor indexes the next tray while the robot places the current one. We compare this cell with its own raised-pallet baseline.

### 4.2 ABB IRB 4600-40/2.55 specifications

| Parameter | Selected variant | Design implication |
|---|---:|---|
| Rotary axes | 6 | Wrist motion can compensate for base rotation. |
| Nominal reach | 2.55 m | Provides an initial check on the layout. |
| Rated payload | 40 kg | The tool and loaded tray must be evaluated together against the load diagram. |
| Position repeatability | 0.06 mm | A manufacturer rating for repeated movements, distinct from numerical model error. |

*Sources include the [ABB robot family page](https://www.abb.com/global/en/areas/robotics/products/robots/articulated-robots/medium-robots/irb-4600) and the variant data in [Table 1 of the project report](Project/Report.pdf).*

### 4.3 Selection justification

The farthest tray centre lies at (−1420, −1580) mm. Its horizontal distance from the base is

```math
\rho_{\max}=\sqrt{1420^2+1580^2}=2124.34\ \mathrm{mm}\approx 2.124\ \mathrm{m}.
```

This distance is within the nominal reach. The wrist must also reach the required height with the tool vertical. Section 6 checks the geometry, and the controller checks each commanded joint position against the scene limits. The wrist compensation is particularly useful because a tray rotated during delivery could consume the narrow gaps between packages.

## 5.0 Simulation design and cell layout

### 5.1 System components

![Plan view with base at the origin, conveyor on the right, numbered pallet on the left and first transfer path](Figures/Layout.png)

*Figure 1. World coordinates in millimetres. The numbered positions show the filling order on layer 1. The second layer repeats the same horizontal targets. Equipment outlines are schematic.*

| Component | Model setting | Function |
|---|---|---|
| Dispenser | x = 1120 mm, y = 670 mm | Supplies subsequent trays after the previous pickup clears the belt |
| Conveyor and sensor | Surface at 820 mm, speed 0.60 m/s | Registers the tray at (1120, −1350) mm |
| Arm and pad | 160 mm pedestal, 240 mm tool | Picks from above and maintains a level orientation |
| Film-wrapped tray | 284 × 216 × 140 mm | Holds 12 cans in a 4 × 3 pattern |
| Wooden pallet | 950 × 780 mm, deck at 135 mm | Supports two layers of nine trays |

### 5.2 Working principle and packing geometry

The pad contacts the top of the tray at 960 mm, lifts it by 120 mm and moves it towards the assigned grid position. The final descent is vertical. The pad detaches above the tray centre and retraces the path to the pickup station.

A layer has three tray widths and two gaps along each axis. The 300 mm and 230 mm centre pitches leave 16 mm and 14 mm gaps respectively.

```math
\begin{aligned}
W &= 284+2(300)=884\ \mathrm{mm} \\
D &= 216+2(230)=676\ \mathrm{mm} \\
m_x &= (950-884)/2=33\ \mathrm{mm} \\
m_y &= (780-676)/2=52\ \mathrm{mm}
\end{aligned}
```

The positive margins show that the centred load fits the deck. The smaller clearance is the **14 mm gap between rows**, so tray rotation and sideways movement near release deserve particular attention.

### 5.3 Simulation software comparison

| Environment | Relevant capability | Role in a study like this |
|---|---|---|
| [CoppeliaSim](https://manual.coppeliarobotics.com/en/sim/simCheckProximitySensor.htm) | Scene scripting, joint control and sensor queries | Run the complete sequence and record events on one simulation clock |
| [RoboDK](https://robodk.com/doc/en/Robot-Programs.html) | Robot targets, paths and offline programming | Develop a robot program from station geometry |
| [MATLAB Robotics System Toolbox](https://www.mathworks.com/help/robotics/index.html) | Kinematics and trajectory analysis | Independently check joint solutions and trajectory profiles |
| [ROS 2 with Gazebo](https://gazebosim.org/docs/latest/ros2_integration/) | Exchange simulation and control data through ROS interfaces | Test a separate controller communicating with simulated devices |

We used CoppeliaSim because one scene could contain the arm, sensor, packages and embedded Lua controller. The table compares possible workflows. All reported cycle times come from CoppeliaSim.

## 6.0 Mathematical modelling

### 6.1 Denavit–Hartenberg parameters

The world origin is on the floor below the base axis. Positive z points upwards. The **tool centre point (TCP)** is the contact point on the vacuum pad. This equivalent standard Denavit–Hartenberg (DH) model follows the scene geometry. Each revolute joint turns about the previous z-axis.

| Joint i | θᵢ | dᵢ (mm) | aᵢ (mm) | αᵢ |
|---:|---|---:|---:|---:|
| 1 | q₁ | 655 | 175 | −90° |
| 2 | q₂ − 90° | 0 | 1095 | 0° |
| 3 | q₃ | 0 | 175 | −90° |
| 4 | q₄ | 1270 | 0 | 90° |
| 5 | q₅ | 0 | 0 | −90° |
| 6 | q₆ + 180° | 374.939 | 0 | 0° |

The first offset combines the 160 mm pedestal and 495 mm shoulder height. The last combines 134.939 mm from wrist to flange with the 240 mm tool. The angular offsets map the simulated joint readings to the DH frames. Calculations below use millimetres and radians, with degrees used for the tables. The [controller](Project/Palletizer.lua) uses metres and radians.

### 6.2 Homogeneous transformations

For link i, apply a rotation and translation along the previous z-axis, then a translation and rotation along the new x-axis.

```math
A_i=R_z(\theta_i)\,T_z(d_i)\,T_x(a_i)\,R_x(\alpha_i)
```

<details>
<summary><strong>Expand the transformation matrix and notation</strong></summary>

Let c and s denote the cosine and sine of the subscripted angle. The upper-left block gives the frame orientation. The last column gives the displacement in the preceding frame.

```math
A_i=
\begin{bmatrix}
c_{\theta_i}&-s_{\theta_i}c_{\alpha_i}&s_{\theta_i}s_{\alpha_i}&a_i c_{\theta_i}\\
s_{\theta_i}&c_{\theta_i}c_{\alpha_i}&-c_{\theta_i}s_{\alpha_i}&a_i s_{\theta_i}\\
0&s_{\alpha_i}&c_{\alpha_i}&d_i\\
0&0&0&1
\end{bmatrix}
```

For joint 1, the twist of −90° removes the cosine terms in the second column and places the shoulder at a height of 655 mm.

```math
A_1=
\begin{bmatrix}
\cos q_1&0&-\sin q_1&175\cos q_1\\
\sin q_1&0&\cos q_1&175\sin q_1\\
0&-1&0&655\\
0&0&0&1
\end{bmatrix}
```

</details>

### 6.3 Forward kinematics

Multiplying the link matrices in order gives the tool pose for a known joint vector. The three columns of R are the tool axes expressed in world coordinates, and p is the TCP position.

```math
{}^{0}T_{\mathrm{TCP}}(q)=A_1A_2A_3A_4A_5A_6=
\begin{bmatrix}R&p\\0&1\end{bmatrix},
\qquad p=\begin{bmatrix}x\\y\\z\end{bmatrix}
```

### 6.4 Inverse kinematics for the downward-facing pad

![Radial view of shoulder, elbow, wrist and tool at pickup, including effective arm lengths](Figures/Arm.png)

*Figure 2. The base first turns towards the target. In the resulting vertical plane, the shoulder, elbow and wrist form a triangle. The straight blue segment represents the effective forearm.*

For a target (x, y, z), move up from the TCP to the wrist centre and subtract the shoulder offsets. Here r and v are the horizontal and vertical distances from the shoulder to the wrist.

```math
\begin{aligned}
r&=\sqrt{x^2+y^2}-175,& v&=z+374.939-655\\
a&=1095,& b&=\sqrt{1270^2+175^2}\approx1282.000
\end{aligned}
```

The cosine rule gives the change in direction between the two effective links. A real solution requires the cosine value to lie between −1 and 1.

```math
D=\frac{r^2+v^2-a^2-b^2}{2ab},\qquad \delta=\arccos D
```

For the branch used by the controller, the following equations give the six joint angles.

```math
\begin{aligned}
q_1 &= \mathrm{atan2}(y,x)\\
q_2 &= \mathrm{atan2}(r,v)-\mathrm{atan2}(b\sin\delta,a+b\cos\delta)\\
q_3 &= \delta-\frac{\pi}{2}+\mathrm{atan2}(175,1270)\\
q_4 &= 0\\
q_5 &= \frac{\pi}{2}-q_2-q_3\\
q_6 &= q_1+\frac{\pi}{2}
\end{aligned}
```

The two-argument arctangent keeps the correct quadrant when the arm crosses from right to left. Axis 5 keeps the pad pointing down. Axis 6 compensates for the base turn so the tray edges remain parallel to the pallet.

### 6.5 Worked calculations

At pickup the top of the package is 820 + 140 = 960 mm above the floor. At the first placement it is 135 + 140 = 275 mm above the floor.

<details>
<summary><strong>Follow the pickup and first-release substitutions</strong></summary>

**Pickup at 1.90 s** uses (1120, −1350, 960) mm.

```math
\begin{aligned}
r &= \sqrt{1120^2+(-1350)^2}-175=1579.109\ \mathrm{mm}\\
v &= 960+374.939-655=679.939\ \mathrm{mm}\\
D &\approx 0.040374,\qquad \delta\approx87.686^\circ\\
q_1 &= \mathrm{atan2}(-1350,1120)\approx-50.320^\circ\\
q_5 &\approx90^\circ-18.540^\circ-5.532^\circ=65.928^\circ
\end{aligned}
```

**First release at 5.10 s** uses (−1420, −1120, 275) mm.

```math
\begin{aligned}
r &= \sqrt{(-1420)^2+(-1120)^2}-175=1633.535\ \mathrm{mm}\\
v &= 275+374.939-655=-5.061\ \mathrm{mm}\\
D &\approx-0.062006,\qquad \delta\approx93.555^\circ\\
q_1 &= \mathrm{atan2}(-1120,-1420)\approx-141.736^\circ\\
q_6 &\approx-141.736^\circ+90^\circ=-51.736^\circ
\end{aligned}
```

At release the wrist lies just below the shoulder. The negative value of v must be preserved in the shoulder calculation.

</details>

| Pose | q₁ | q₂ | q₃ | q₄ | q₅ | q₆ |
|---|---:|---:|---:|---:|---:|---:|
| Pickup | −50.320° | 18.540° | 5.532° | 0° | 65.928° | 39.680° |
| First release | −141.736° | 38.615° | 11.401° | 0° | 39.984° | −51.736° |

### 6.6 Kinematic verification

Substituting the unrounded joint solutions into the forward model gives these two poses, with translations in millimetres.

```math
T_{\mathrm{pick}}=
\begin{bmatrix}
0&1&0&1120\\1&0&0&-1350\\0&0&-1&960\\0&0&0&1
\end{bmatrix}
\qquad
T_{\mathrm{place}}=
\begin{bmatrix}
0&1&0&-1420\\1&0&0&-1120\\0&0&-1&275\\0&0&0&1
\end{bmatrix}
```

The third column points down in both matrices. The other two tool axes also remain fixed despite a 91.416° base turn. The [report, Section 6.6](Project/Report.pdf) records a TCP difference below 0.001 mm between the simulated and calculated positions at both poses. A separate forward substitution of the inverse solutions also reproduced the pickup and all 18 target poses from the CSV. This checks the consistency of the equations and frames. Physical positioning requires a separate measurement.

## 7.0 Control system and programming

### 7.1 Control flowchart

```mermaid
flowchart TD
    A([Start]) --> B[Initialise joints and feed the first tray]
    B --> C{Tray detected at pickup?}
    C -->|No| D{Registration limit reached?}
    D -->|No| E[Advance the belt one step]
    E --> C
    D -->|Yes| X[Stop with sensor error]
    C -->|Yes| F[Stop belt and calculate grid target]
    F --> G[Approach, attach and lift]
    G --> H{More trays to feed?}
    H -->|Yes| I[Start the next tray on the belt]
    H -->|No| J[Transfer and lower]
    I --> J
    J --> K[Detach and verify centre and orientation]
    K --> L[Return home and log the cycle]
    L --> M{18 trays complete?}
    M -->|No| C
    M -->|Yes| N([Pause with full pallet])
```

*Figure 3. Main controller sequence. Once started, the conveyor advances during arm motion. If the next tray is ready on return, the next approach begins immediately.*

### 7.2 Sensor and vacuum gripper

The Lua function `step()` advances the tray by at most 30 mm per 50 ms step and limits its final movement to the pickup coordinate. The [proximity sensor query](https://manual.coppeliarobotics.com/en/sim/simCheckProximitySensor.htm) confirms detection. The program checks registration to within 1 mm and stops on a missed detection at the limit.

The controller represents suction by [changing the tray’s parent](https://manual.coppeliarobotics.com/en/sim/simSetObjectParent.htm) while preserving its world pose. The following two calls occur at different points in [the controller](Project/Palletizer.lua).

```lua
sim.setObjectParent(held,tcp,true)  -- Attach at pickup
-- Lift, transfer and lower the tray
sim.setObjectParent(held,-1,true)   -- Release into the world frame
```

This rigid attachment allows a direct check of alignment. It omits pressure build-up, leaks, film deformation and slip.

### 7.3 Pallet coordinate calculation

For tray i from 1 to 18, k is the position within a layer. The row j and column c start at zero. The CSV displays them starting at one.

```math
\begin{aligned}
k&=(i-1)\bmod 9,& L&=1+\left\lfloor\frac{i-1}{9}\right\rfloor\\
j&=\left\lfloor\frac{k}{3}\right\rfloor,& c&=k\bmod 3\\
x&=-1420+300c,& y&=-1120-230j\\
z_{\mathrm{TCP}}&=135+140L,& z_{\mathrm{centre}}&=z_{\mathrm{TCP}}-70
\end{aligned}
```

| Tray | Layer | Row, column in CSV | TCP target (mm) | Centre height |
|---:|---:|---|---|---:|
| 1 | 1 | 1, 1 | (−1420, −1120, 275) | 205 mm |
| 9 | 1 | 3, 3 | (−820, −1580, 275) | 205 mm |
| 10 | 2 | 1, 1 | (−1420, −1120, 415) | 345 mm |
| 18 | 2 | 3, 3 | (−820, −1580, 415) | 345 mm |

### 7.4 Trajectory planning

Each motion component uses [fifth-order time scaling](https://modernrobotics.northwestern.edu/nu-gm-book-resource/9-1-and-9-2-point-to-point-trajectories-part-1-of-2/). For a segment starting at time t₀ with duration T, clamp the normalised time to the interval from 0 to 1.

```math
u=\min\left(1,\max\left(0,\frac{t-t_0}{T}\right)\right),\qquad
s(u)=10u^3-15u^4+6u^5
```

A coordinate follows the interpolation below. Both velocity and acceleration are zero at the endpoints of each component.

```math
p(t)=p_0+(p_f-p_0)s(u)
```

In `traverse()`, horizontal motion lasts 2.20 s. Lowering starts 1.65 s into the crossing and takes 1.05 s. The components overlap for 0.55 s. The last 0.50 s is vertical, which keeps the tray from moving sideways as it enters the grid. Return motion follows the same path in reverse.

```math
T_{\mathrm{cross}}=2.20+1.05-0.55=2.70\ \mathrm{s}
```

### 7.5 Conveyor synchronisation

![Timeline of arm motion and conveyor indexing, showing a 0.55 second overlap and 2.10 seconds of waiting time for the staged tray](Figures/Timing.png)

*Figure 4. A steady cycle begins with the current tray ready. The next feed starts 0.90 s later, immediately after lift. The initial feed and the final cycle without a new tray are exceptions.*

The next package travels from y = 670 mm to y = −1350 mm. At 0.60 m/s, the ideal feed time is 3.367 s. With 50 ms simulation steps, the controller needs 68 steps.

```math
T_{\mathrm{feed}}=0.05\left\lceil\frac{2.02}{0.60(0.05)}\right\rceil=3.40\ \mathrm{s}
```

The arm takes 2.70 + 0.10 + 2.70 = 5.50 s to deliver, release and return. The staged tray therefore waits **2.10 s** before the arm returns. The ideal continuous-time estimate in the PDF is approximately 2.13 s. Only the first feed adds time to the reference run.

## 8.0 Simulation demonstration

![The first tray of layer two moves from the belt to the pallet while the next tray advances](Figures/Transfer.gif)

*Figure 5. Tray 10 at normal speed, from 59.10 to 65.50 s. The arm returns to the first horizontal position with the pad 140 mm higher than on tray 1.*

| Pickup at the conveyor | Completed floor pallet |
|---|---|
| ![Pad contacting a tray at the conveyor sensor](Figures/Pickup.png) | ![Two stacked layers of nine trays each](Figures/Completed-Pallet.png) |

<details>
<summary><strong>Watch the complete pallet build from above at 8× speed</strong></summary>

![Overhead view of all 18 transfers in sequence](Figures/Sequence.gif)

*Figure 6. The overhead view follows the complete reference run. The last frame pauses briefly before the animation repeats.*

</details>

The [full demonstration video](Project/Demo.mp4) uses geometry and recorded motion from the simulation. The first 18 seconds introduce the station. The run then plays at normal speed. If GitHub does not display a player, select **Download raw file**.

| Video time | Event |
|---|---|
| 00:06 | Identify the arm, conveyor, dispenser and floor pallet. |
| 00:18 | Start the simulation clock and index the first tray. |
| 01:14 | Release tray 9 to finish the first layer. |
| 01:17 | Begin the first cycle on the second layer. |
| 02:12 | Release tray 18 and return home. |
| 02:16 | Compare the two designs. |

## 9.0 Results and discussion

### 9.1 Cycle time analysis

![Time for each cycle compared with the 6–7 second target band](Figures/Motion/Cycle-time.png)

The shaded band marks the 6–7 s target. The first cycle includes the initial feed. From tray 2 onwards, each floor cycle saves 2.70 s against the raised schedule. At tray 10 the tool changes height without lengthening the cycle. [Floor log](Analysis/Data/floor-cycles.csv) · [Reconstructed raised log](Analysis/Data/raised-cycles.csv)

The first tray starts 0.90 m from pickup, which adds 1.50 s of initial feeding. The first complete cycle therefore takes 7.90 s. Each of the remaining 17 cycles takes 6.40 s. The [reference run](Project/Reference-Run.csv) records the following milestones in simulation seconds.

| Tray | Pickup ready | Release | Return home | Cycle duration |
|---:|---:|---:|---:|---:|
| 1 | 1.50 | 5.10 | 7.90 | 7.90 |
| 9 | 52.70 | 56.30 | 59.10 | 6.40 |
| 10 | 59.10 | 62.70 | 65.50 | 6.40 |
| 18 | 110.30 | 113.90 | 116.70 | 6.40 |

```math
\begin{aligned}
T_{\mathrm{steady}}&=0.40+0.10+0.40+2.70+0.10+2.70=6.40\ \mathrm{s}\\
T_{\mathrm{pallet}}&=1.50+18(6.40)=116.70\ \mathrm{s}\\
\overline T&=\frac{116.70}{18}\approx6.48\ \mathrm{s/tray}
\end{aligned}
```

The mean meets the target even though the first cycle exceeds 7 s. The second layer takes the same programmed time as the first after startup. A shorter vertical distance changes the commanded motion profile while the duration remains fixed.

### 9.2 Throughput analysis

The final release occurs at **113.90 s**. The cell is ready for the next operation only after the release dwell and return at **116.70 s**. Both designs use this later endpoint. For N completed trays in T seconds, the hourly equivalent is

```math
Q=\frac{3600N}{T},\qquad Q_{\mathrm{floor}}=\frac{3600(18)}{116.70}\approx555.27\ \mathrm{trays/h}.
```

<details>
<summary><strong>Calculate the time reduction, throughput increase and effect of pallet exchange</strong></summary>

```math
\begin{aligned}
\text{Time reduction}&=\frac{165.60-116.70}{165.60}\times100\%=29.53\%\\
\text{Rate increase}&=\left(\frac{165.60}{116.70}-1\right)\times100\%=41.90\%
\end{aligned}
```

Rates are calculated from unrounded pallet times. The two percentages differ because throughput varies inversely with time. At 12 cans per tray, the floor design is equivalent to about 6,663 cans/h under the simulated conditions.

For an additional delay of d seconds per pallet, the effective rate becomes

```math
Q(d)=\frac{64800}{116.70+d}.
```

The zero-delay point uses the last return time. Each additional point uses the clock at a five-second checkpoint during a single idle period following that return.

</details>

![Equivalent hourly output with up to 60 seconds of simulated idle time](Figures/Motion/Exchange-delay.png)

A 15 s wait reduced the floor cell’s equivalent rate from **555.27 to 492.03 trays/h**. It would take 48.90 s of extra waiting on the floor cell alone to erase its time advantage over the raised cell with no wait. The simulation measures elapsed idle time without moving a replacement pallet. [Floor checkpoints](Analysis/Data/floor-idle.csv) · [Raised checkpoints](Analysis/Data/raised-idle.csv)

### 9.3 Placement accuracy

At release the controller measures the Euclidean distance between the simulated tray centre and its target. Use the centre height, 70 mm below the TCP, when forming the target. With coordinates in millimetres,

```math
e_i=\sqrt{(x_i-x_{t,i})^2+(y_i-y_{t,i})^2+(z_i-z_{t,i})^2}.
```

![Release residuals for all 18 trays. Tray 16 has the highest value at 0.39 micrometres.](Figures/Residuals.png)

*Figure 7. Each bar uses the logged `error_mm` value multiplied by 1000 to show micrometres. The two layers use the same scale.*

The mean logged residual is **0.00025 mm** and the maximum is **0.00039 mm** at tray 16. All 18 values are below the programmed 1 mm threshold. The controller also checks the tray orientation at release. These small distances describe numerical agreement under rigid attachment. They cannot predict ABB hardware repeatability, vacuum slip or the final position after a real tray settles.

![Tray centre errors in micrometres mapped to the two pallet layers](Figures/Motion/Placement-map.png)

Every row has its largest numerical error in the column farthest from the robot. The layer 2 maximum occurs at the same horizontal position as the layer 1 maximum, at x = −1420 mm and y = −1580 mm. This pattern describes the rigid model only.

### 9.4 Performance optimisation

| Operation | Raised pallet | Floor pallet | Saving over one pallet |
|---|---:|---:|---:|
| Approach and lift per tray | 1.40 s | 0.80 s | 10.80 s |
| Attach and release per tray | 0.30 s | 0.20 s | 1.80 s |
| Transfer and lower per tray | 3.70 s | 2.70 s | 18.00 s |
| Retract and return per tray | 3.70 s | 2.70 s | 18.00 s |
| Initial feed once per pallet | 1.80 s | 1.50 s | 0.30 s |
| **Total for 18 trays** | **165.60 s** | **116.70 s** | **48.90 s** |

![Time spent per pallet in four activities, with the largest reduction in the combined outward and return crossings](Figures/Savings.png)

*Figure 8. Per-pallet time by operation, derived from [Table 7 in Section 9.4 of the PDF](Project/Report.pdf). The two crossings together save 36.00 s, or 73.6% of the total saving.*

The belt speed increased from 0.50 to 0.60 m/s and the travel height fell from 1190 to 1080 mm. Feeding already fits inside the delivery and return interval, so increasing belt speed further would mainly increase waiting time at pickup. The next test should apply acceleration and payload constraints to the recorded path.

The comparison changes deck height, travel height, belt speed, dwell and motion timing together. It cannot isolate the effect of lowering the pallet. The runnable scene reproduces the revised design. The earlier design is documented in the PDF.

### 9.5 Collision and clearance analysis

The [report, Section 9.5](Project/Report.pdf) describes two separate checks. At 50 ms intervals, the arm showed no intersection with the 38 fixed equipment shapes tested. A second replay found no tray overlap greater than 0.1 mm across 2,337 samples. These checks cover sampled poses only. Contact between samples remains possible.

The [cycle log](Project/Reference-Run.csv) stores release and return events. It does not contain continuous clearance measurements. A follow-up should record the minimum separation along the path, especially as the tool retracts past trays on layer 2.

<details>
<summary><strong>Recalculate the main results from the CSV with Python 3</strong></summary>

Run from the repository root. This check uses only the Python standard library. It verifies every grid target and both timing endpoints before reporting the mean, rate and largest logged error.

```python
import csv
from math import isclose
from statistics import mean

with open("Project/Reference-Run.csv", newline="", encoding="utf-8-sig") as source:
    rows = list(csv.DictReader(source))

assert len(rows) == 18
for n, row in enumerate(rows):
    layer, slot = divmod(n, 9)
    j, c = divmod(slot, 3)
    target = (-1420 + 300*c, -1120 - 230*j, 275 + 140*layer)
    logged = tuple(round(1000 * float(row[k])) for k in ("x_m", "y_m", "top_m"))
    assert logged == target and int(row["tray"]) == n + 1
    assert isclose(float(row["release_s"]), 5.10 + 6.40*n)
    assert isclose(float(row["return_s"]), 7.90 + 6.40*n)

total = sum(float(row["cycle_s"]) for row in rows)
assert isclose(total, float(rows[-1]["return_s"]))
errors = [float(row["error_mm"]) for row in rows]
print(f"{total:.2f} s, {total/len(rows):.2f} s/tray, {3600*len(rows)/total:.2f} trays/h")
print(f"Mean {mean(errors):.5f} mm, max {max(errors):.5f} mm at tray {errors.index(max(errors))+1}")
```

</details>

### 9.6 Recorded robot motion

The [floor motion log](Analysis/Data/floor-motion.csv) contains **2,335 poses** from 0.00 to 116.70 s, including the starting pose. Each row records J1–J6 and the world coordinates of the vacuum pad. The controller sets the angles directly. These traces show the motion in the kinematic scene.

![Six measured joint angles across the first transfer](Figures/Motion/Joint-angles.png)

During the first cycle the tray was ready at 1.50 s, pickup occurred at 1.90 s and release at 5.10 s. The graph uses time from the ready signal. J4 stayed at 0° throughout all 18 cycles.

![Recorded height of the gripper for trays 1 and 10](Figures/Motion/Gripper-height.png)

The two trays share the same horizontal destination. The pad released tray 10 at **415 mm**, exactly one tray height above the first 275 mm release to the displayed precision. Both transfers took 6.40 s from ready signal to return.

<details>
<summary><strong>How the wrist keeps a tray aligned</strong></summary>

![J1 and J6 follow the same change with a fixed offset](Figures/Motion/Base-wrist.png)

The base turned 91.416° between pickup and the first release. The measured difference J6 − J1 stayed at 90° for all 2,335 samples. This agrees with the inverse solution in Section 6.

</details>

### 9.7 Joint speed and axis limits

![Angular velocities from successive joint readings during tray 1](Figures/Motion/Velocity.png)

We divided each change in angle by 0.05 s. The dashed J6 curve coincides with J1 because the angular offset is constant. The sign reverses as the robot retraces its path.

![Peak joint speeds over all trays compared with ABB maximum axis speeds](Figures/Motion/Speed-limits.png)

J1 and J6 reached **99.93°/s** over their fastest sampled intervals. J1 used the greatest proportion of its [ABB maximum](Analysis/README.md#rebuild-the-charts-from-the-included-logs), **57.1% of 175°/s**. This calculation averages motion over each interval. Faster changes between samples, acceleration, payload and grip still require testing.

### 9.8 Tool path and reach

![Three-dimensional gripper paths from the conveyor to all 18 releases](Figures/Motion/Tool-path.png)

The 18 outward paths share one pickup and nine horizontal targets. The return paths retrace the transfers, so the graph shows only pickup through release. Each vertical pair of dots marks a 140 mm layer change.

![Plan view of the nine destinations with a dashed nominal reach arc](Figures/Motion/Reach.png)

The farthest destination lies **2.124 m** from the base axis in plan view. The 2.55 m arc gives a distance reference. A horizontal distance alone cannot validate the required height or wrist orientation. The controller checks the joints against the scene limits, and the recorded tool position at all 18 releases was within 0.001 mm of its commanded point.

[Rebuild all 11 charts and inspect the assumptions](Analysis/README.md) · [Back to contents](#contents)

## 10.0 Advantages and challenges

| Aspect | Benefit | Limitation or implementation challenge |
|---|---|---|
| Handling | Moving 12 cans together reduces 216 individual lifts to 18 tray pickups. | A damaged wrap or skewed tray can interrupt the entire sequence. |
| Layout | Floor placement removes the raised support. | The tool must descend farther and clear neighbouring packages. |
| Cost | One programmable arm can serve all 18 targets. | A business case needs quotations for tooling, the vacuum supply, integration, safeguarding and downtime. |
| Maintenance | The event log separates registration, transfer and return delays. | Sensor contamination, worn seals and belt drift require inspection and fault recovery procedures. |
| Workforce | Automated lifting can reduce repetitive manual transfers. | Operators need training for setup, jam recovery and maintenance. |
| Safety | Simulation allows early review of interference without moving hardware. | A physical cell requires a task-specific risk assessment, protective measures and validation, including access during recovery. |

The [OSHA industrial robot systems manual](https://www.osha.gov/otm/section-4-safety-hazards/chapter-4) provides background on hazards and safeguarding. The simulation does not establish compliance or authorise operation of a physical cell.

## 11.0 Recommendations

1. **Validate the load and grip first.** Weigh the loaded tray and tool, locate the combined centre of mass and check the manufacturer’s load diagram. Test representative film and record seal failures and slip under controlled conditions.
2. **Check the complete trajectory.** Extend the 50 ms speed check to include acceleration and minimum separation. Refine the time step near the pallet and evaluate continuous collision checks before reducing any motion duration.
3. **Separate the design changes.** Hold the schedule constant while changing deck height, then vary travel height, overlap, belt speed and dwell individually. Compare elapsed time and clearance for every run.
4. **Test disturbances and recovery.** Vary tray offset, skew and arrival time. Record missed detections, failed pickups and recovery time. Report the variation over repeated runs.
5. **Measure sustained output.** Include pallet exchange, stops and rejected trays. Calculate accepted trays per operating hour and estimate cost per accepted pallet before making an investment decision.

## 12.0 Conclusion

The simulated IRB 4600 placed 18 trays in two aligned layers and returned home in **116.70 s**. The average of **6.48 s per tray** met the design target. Shorter crossings produced most of the **29.53% reduction in pallet time**. The next engineering decision is whether the tool can retain a loaded, film-wrapped tray through the planned motion while respecting the robot’s load and clearance limits.

## References

1. Group 8. [*Implementation of Robot Arm Simulation in Assembly Lines*](Project/Report.pdf). Universiti Kebangsaan Malaysia, Manufacturing Automation, Semester 1, 2026/2027. Supporting materials include the [Lua source](Project/Palletizer.lua) and [reference data](Project/Reference-Run.csv).
2. International Federation of Robotics. [*World Robotics 2023 – Industrial Robots, Sources and Methods*](https://ifr.org/img/worldrobotics/WR_Industrial_Robots_2023_Sources_and_Methods.pdf#page=17).
3. OpenStax. [*Introduction to Business*, Section 10.2](https://openstax.org/books/introduction-business-2e/pages/10-2-the-production-process-how-do-we-make-it). Universal Technical Institute. [*The 4 Main Types of Automation Explained*](https://www.uti.edu/blog/robotics-and-automation/types-of-automation).
4. Yaskawa. [*Revolutionary Processes in the Beverage Industry*](https://www.yaskawa.za.com/use-cases/case/revolutionary-processes-in-the-beverage-industry-yaskawa_u434).
5. ABB. [*ABB Robotics Product Range*, Rev. E, 2018, pp. 22–23](https://library.e.abb.com/public/abe8e5de1855487c8ca021dff92000d4/ABB-Robotic-product-range-brochure-2018-RevE.pdf). [IRB 4600 product family](https://www.abb.com/global/en/areas/robotics/products/robots/articulated-robots/medium-robots/irb-4600).
6. Denavit, J. and Hartenberg, R. S. (1955). A kinematic notation for lower-pair mechanisms based on matrices. *Journal of Applied Mechanics*, 22(2), 215–221.
7. Lynch, K. M. and Park, F. C. (2017). *Modern Robotics: Mechanics, Planning, and Control*. Cambridge University Press. [Point-to-point trajectories](https://modernrobotics.northwestern.edu/nu-gm-book-resource/9-1-and-9-2-point-to-point-trajectories-part-1-of-2/).
8. Coppelia Robotics. *CoppeliaSim User Manual*. [Proximity sensor query](https://manual.coppeliarobotics.com/en/sim/simCheckProximitySensor.htm) and [object parenting](https://manual.coppeliarobotics.com/en/sim/simSetObjectParent.htm).
9. Software documentation. [RoboDK robot programs](https://robodk.com/doc/en/Robot-Programs.html), [MathWorks Robotics System Toolbox](https://www.mathworks.com/help/robotics/index.html) and [Gazebo integration with ROS 2](https://gazebosim.org/docs/latest/ros2_integration/).
10. Occupational Safety and Health Administration. [*Industrial Robot Systems and Industrial Robot System Safety*, Technical Manual, Section IV, Chapter 4](https://www.osha.gov/otm/section-4-safety-hazards/chapter-4).

[**Download the PDF report**](Project/Report.pdf) · [**Open the video**](Project/Demo.mp4) · [**Back to contents**](#contents)
