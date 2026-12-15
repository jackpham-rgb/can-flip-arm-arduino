# Next project: a DIY 6-axis robotic arm from what I already have

Goal: a desktop 6-axis arm, built mostly from the can-flipper's parts and scavenged spare parts, with a camera on it and, later, swappable tool heads. Approach it the way a mechanical engineer of the steam era would: get the mechanism right first (load paths, balance, leverage, stiffness), so the motors only have to do the small job left over. A good mechanism makes a weak motor look strong. A bad one makes a strong motor look weak.

![Concept, side view](arm_concept.png)

*Concept side view (`backend/arm/concept.py`): motor low with a belt, counterbalance spring, parallelogram elbow drive, camera on the wrist, tool changer.*

![Pick and place](arm_concept.gif)

*Pick and place, side view (`backend/arm/animate.py`). Physics rules the script checks on every frame:*
- *links are rigid: lengths never change, and the elbow drive is a true parallelogram (its rod stays exactly the upper-arm length)*
- *the belt stays on both pulleys, and the motor pulley turns 3 times for each shoulder turn*
- *the spring only stretches between two fixed points and never gets shorter than its solid length*
- *the can moves only while it's gripped and otherwise rests on the table*
- *the fingers close onto the can's sides and never pass into it*
- *speeds ease in and out, and the loop ends where it starts, so nothing jumps*

The same rule goes for the real design: nothing appears, grows or shrinks out of nowhere. Every part has a mass in the torque table and a place in the collision check.

---

## 1. Engineering principles (do these before choosing motors)

| Principle | What it means for the arm | Where it comes from |
|---|---|---|
| **Balance the dead weight** | Most shoulder torque is the arm holding *itself* up. Cancel it with a counterweight or a spring, and the motor only moves the payload and accelerates the arm. | Beam engines and drawbridges were counterweighted. The Anglepoise desk lamp balances its arm with springs at every angle. |
| **Keep heavy things near the base** | Every gram at the wrist costs torque at the shoulder (mass × distance). Put the motors low and send motion up through belts, links or cables. | Watt's parallel motion, locomotive valve gear, cranes with the winch at the bottom. |
| **Bearings carry loads, motors carry torque** | A servo's output shaft is not a bearing. Each joint gets its own bearing for the bending and axial loads; the motor only turns it. | Every mill shaft had separate bearings and couplings. I already did this on the turntable (6807 bearing). |
| **Trade speed for force with mechanical advantage** | A 3:1 belt reduction triples torque and cuts backlash at the output by 3. A worm gear also locks itself, so the joint holds with the power off. | Gear trains, winches, the screw jack. |
| **Use linkages instead of a motor on every joint** | A parallelogram linkage drives the elbow from a motor at the base and keeps the wrist level automatically. | Watt's linkage, steam-hammer guides, the palletising robots that still use it. |
| **Stiffness before strength** | A 0.5° wobble at the shoulder is 2.6 mm at 300 mm reach. Size links for deflection, not for breaking: short links, deep sections, triangles. | Bridge trusses, the box-section beam. |
| **Exact constraint** | Don't over-constrain (two bearings fighting each other bind). Locate parts with exactly the contacts they need. This is also the basis of the tool changer (section 6). | Maxwell and Kelvin kinematic mounts. |
| **Design for adjustment** | Slots, eccentric pins and set screws, so the printed parts' ±0.3 mm errors can be tuned out. | I learned this with the horns: set the number first, then fit the horn. |
| **Factor of safety** | Size each servo to run at **no more than 1/3 of its stall torque** in the worst pose. Servos near stall overheat and jitter. | The can-flipper's checks used the same idea (crank 7x margin). |

## 2. What I have and how to reuse it

| Part (from the can-flipper) | Reuse in the arm | Notes |
|---|---|---|
| MG996R (9.4 kg·cm stall at 5 V) | **J1 base yaw**, on the existing turret and 6807 bearing | Yaw carries no gravity load, so the MG996R is ideal here |
| Base, turret plate, 6807 bearing | **J1 as it is** | Already a proper bearing-supported rotary joint |
| 2 x MG90S (1.8 kg·cm) | **J4 wrist roll, J6 tool roll** | Roll joints carry almost no gravity torque |
| SG90 + geared claw | **First tool head** (gripper) | Becomes tool #1 on the tool changer |
| 4 x LM6UU + 2 x 6 mm rods | A **linear Z axis or a rail** (7th axis), or rods as pivot pins | LM6UU are linear bearings: don't use them for rotation |
| Arduino Uno | **Servo slave** (reads joint angles over USB serial, drives the servos) | Too little memory and speed for inverse kinematics and camera work; the planner runs on a laptop or a Raspberry Pi |
| 1000 µF capacitor, button, LED | Rail buffer, E-stop / start, status | Keep the separate logic supply and the joined grounds |
| LIZVOR adapter (2 A) | **Not enough** for 6 servos | Two MG996Rs stalling draw ~5 A. See the power section |
| CR-6 SE | Prints everything | Tune it first (`public_notes/hardware_printer_cr6se.md`) |
| CadQuery model, `check.py`, mech checks | The arm's CAD and its collision / torque checks | `backend/cad/`, `backend/mech/` carry over directly |
| ESP32-CAM (from AccessiSound v2, if I still have it) | **Camera** on the wrist, Wi-Fi stream | Or an old phone with an IP-webcam app, or a USB webcam |

## 3. Where to find more parts (free or nearly free)

| Source | What to pull out |
|---|---|
| Dead 3D printers, scanners, inkjet printers | NEMA 17 steppers, GT2 belts and pulleys, 8 mm rods, linear bearings, end stops, 12/24 V power supplies, stepper drivers |
| Old PC (ATX power supply) | **5 V at 20 A or more**: an ideal servo supply. Short the green wire to ground to switch it on; add a fuse per branch |
| DVD / CD drives | Small steppers with lead screws (precise linear motion, small parts) |
| Skateboards, fidget spinners | **608 bearings** (8 x 22 x 7 mm): cheap, strong joint bearings |
| Office chairs, car hatch struts | Gas springs for the shoulder counterbalance |
| Bicycles | Brake / shifter cables and housing (Bowden cables, to drive joints remotely), bearings, chain and sprockets |
| Garage door / screen door springs, pen springs | Extension springs for counterbalancing |
| Old laptop or phone | The vision computer, or the camera |
| Fishing line (braided, 20 kg+) | Tendon drives and capstans |

## 4. The arm layout I'd start with

| Joint | Motion | Actuator (first build) | Mechanism | Worst static torque* |
|---|---|---|---|---|
| J1 | Base yaw | MG996R (have) | Direct, on the 6807 turret | ~0 (inertia only) |
| J2 | Shoulder pitch | 35 kg·cm servo **or** a scavenged NEMA 17 | **3:1 GT2 belt + spring counterbalance** | 8.0 kg·cm → ~2 kg·cm with balance |
| J3 | Elbow pitch | MG996R (buy 1 more) | Motor **at the shoulder**, driven by a parallelogram link or a belt | 3.2 kg·cm (34 % of stall) |
| J4 | Wrist roll | MG90S (have) | Direct | ~0.1 kg·cm |
| J5 | Wrist pitch | MG996R or a 20 kg·cm servo | Direct; short tool | 0.7 kg·cm |
| J6 | Tool roll | MG90S (have) | Direct, through the tool changer | ~0 |
| Tool | Gripper | SG90 claw (have) | Existing geared fingers | — |

\* Worked example, arm straight out horizontally, 150 mm upper arm + 150 mm forearm, torque = mass (kg) x distance (cm):
- Shoulder: 100 g tool and payload at 30 cm (3.0) + 80 g wrist and camera at 30 cm (2.4) + 60 g forearm at 22.5 cm (1.35) + 55 g elbow motor at 15 cm (0.83) + 60 g upper arm at 7.5 cm (0.45) = **8.0 kg·cm**. That's 85 % of an MG996R's stall torque, so the shoulder needs either balance or reduction. With a counterbalance spring sized for the arm's own weight, the motor sees about 2 to 3 kg·cm.
- Elbow: 100 g at 15 cm (1.5) + 80 g at 15 cm (1.2) + 60 g at 7.5 cm (0.45) = **3.2 kg·cm**, 34 % of an MG996R. OK.
- Moving the elbow motor from the elbow to the shoulder (the parallelogram) removes its 0.83 kg·cm from the shoulder load, and lets J3's motor be counterbalanced too.

Re-run this table in Python (`backend/mech/`) for every design change, and keep every joint at or under 1/3 of stall.

**Counterbalance in practice:** a spring from a point above the shoulder pivot to a point on the upper arm, with the spring's effective zero length at the pivot ("zero-length spring" trick: anchor it with a cable over a pulley so the spring stretches from zero), balances the arm at every angle. Tune it with the arm unpowered: it should stay wherever you leave it.

**Feedback:** hobby servos only know their own pot. For repeatability, add an AS5600 magnetic encoder (about $2) on the output of J2 and J3. Then a scavenged stepper or a continuous-rotation motor behind a belt reduction can run closed loop.

## 5. Camera

- **Eye-in-hand:** mount it after J5, looking along the tool, offset to the side so the tool doesn't block it. It sees exactly where the tool goes, but it moves with the arm.
- **Fixed overhead camera** (later, as a second view): sees the whole workspace and the arm.
- **Calibration:** print ArUco markers, use OpenCV to calibrate the camera (lens distortion), then do a hand-eye calibration to find where the camera sits relative to the tool. This turns pixels into millimetres in the arm's frame.
- **Cables:** run the camera and servo leads through hollow joint shafts where possible, otherwise as a service loop with 1.5 x the joint's travel. Strain-relieve at every joint. On the can-flipper, cable routing was its own design job: plan it in CAD from the start this time.
- **Weight:** the camera sits at the end of the lever. An ESP32-CAM is ~10 g; a USB webcam without its housing is ~20 to 30 g. Count it in the torque table.

## 6. Tool changer (future head swapping)

Design it like an engineer's fixture, not a clip:

- **Location: kinematic coupling.** 3 steel balls on the wrist plate sit in 3 V-grooves on the tool plate, 120° apart (a Maxwell coupling). Six contact points fix all six degrees of freedom exactly once, so the tool returns to the same place within a few hundredths of a millimetre every time.
- **Clamping:** 2 to 4 neodymium magnets for preload. For heavier tools, a cam or twist-lock driven by J6 itself (rotate to lock, like a bayonet), so no extra motor is needed.
- **Signals and power:** spring-loaded pogo pins on the wrist, flat pads on the tool. Plan 6 pins: V+, GND, servo signal, and 3 spare (an I2C bus for tool ID and sensors).
- **Tool rack:** a fixed holder in the workspace. The arm drives the tool into its slot, the slot holds the tool while the arm pulls away.
- **First tools:** the SG90 claw (have), a suction cup with a small pump, a pen holder (drawing tests calibration), a camera-only "inspection" head.

## 7. Power and control

| Item | Plan |
|---|---|
| Servo supply | 5 to 6 V, **at least 10 A** (scavenged ATX power supply, or a 6 V 10 A brick). One fuse per MG996R branch. Thick wires to a bus bar, not a breadboard |
| Logic supply | Separate, as on the can-flipper. Grounds joined at one point |
| Servo driver | PCA9685 16-channel board (~$5): I2C, takes the pulse timing off the microcontroller |
| Controller | Laptop or Raspberry Pi runs inverse kinematics and vision (Python: `ikpy` or my own IK; OpenCV), sends joint angles to an ESP32 or the Uno over serial |
| Safety | A real E-stop that cuts the servo supply (not just software); soft joint limits in code; slow speeds until the counterbalance is tuned |

## 8. Minimal shopping list

Only what can't be scavenged. Prices are rough.

| Item | Why | About |
|---|---|---|
| 1 to 2 x 25 to 35 kg·cm metal-gear servos | Shoulder (if not using a stepper) and elbow | $15 to $25 each |
| PCA9685 board | Drives all servos cleanly | $5 |
| 10-pack of 608 bearings | Every pitch joint gets a real bearing | $8 |
| GT2 belt and pulleys (if not scavenged) | Shoulder reduction | $10 |
| 2 x AS5600 encoders + magnets | Closed loop on J2 and J3 | $5 |
| Extension springs (assortment) | Counterbalance | $8 |
| 6 mm steel balls, 6 x 3 mm magnets, pogo pins | Tool changer | $10 |
| Fuses, wire, bus bar, E-stop switch | Power safety | $15 |

## 9. Build order

1. **Desk study:** CadQuery model of the arm, a torque table in Python for the worst poses, a reach map. Decide the link lengths (shorter is stiffer and needs less torque).
2. **J1 to J3, no wrist:** build the planar arm with the counterbalance. Test: unpowered, it stays where you leave it. Measure deflection with a dial indicator or calipers at full reach.
3. **Wrist J4 to J6** and the gripper as a fixed tool.
4. **Control:** PCA9685, inverse kinematics, joint limits, slow moves. Repeat a point 20 times and measure the scatter (repeatability).
5. **Camera:** mount, calibrate, hand-eye calibration, pick up a can the camera finds.
6. **Tool changer:** kinematic coupling, magnets, pogo pins, a rack with 2 tools.
7. **Upgrade the weak joint** that the measurements point to, not the one that seems weak.

## 10. Lessons from the can-flipper to keep

- Calibrate the printer before printing structure: my first holes were 1 mm small.
- Servo numbers are pulse widths, not true angles. Set the number first, then fit the horn.
- A servo that hums at rest is pushing into something.
- Keep the logic supply separate from the servo supply and always join the grounds.
- Plan the cables in CAD, not at the end.
- Check every pose for collisions (`check.py` sweep), not just home and target.

## 11. How it compares

Figures are approximate (from memory of public listings and project pages); check current prices before buying anything.

| Arm | Axes | Reach / payload | Drive | Cost | Open source | Camera / AI |
|---|---|---|---|---|---|---|
| **Mine (this plan)** | 6 + gripper, swappable tools | ~300 mm / ~100 g | Servos, belt reduction, counterbalance, motors near the base | ~$75 to $130 on top of the parts I have | Yes (mine) | Eye-in-hand camera, OpenCV |
| MeArm | 4 | ~150 mm / ~20 g | 4 x SG90, direct | ~$50 | Yes | No |
| LeRobot SO-100 / SO-101 | 5 + gripper | ~300 mm / ~200 g | Serial bus servos, direct | ~$120 to $250 per arm | Yes | Cameras, imitation learning (Hugging Face) |
| BCN3D Moveo | 5 + gripper | ~450 mm / ~0.5 kg | NEMA 17 steppers, belts, planetary gears | ~$400 in parts | Yes | No |
| Thor | 6 | ~450 mm / ~0.75 kg | Steppers, belts, gears | ~$350 to $500 in parts | Yes | No |
| PAROL6 | 6 | ~440 mm / ~1 kg | Steppers + planetary gearboxes | ~$1,000 kit | Yes | Add-on |
| Annin AR4 | 6 | ~630 mm / ~2 kg+ | Steppers with encoders, gearboxes | ~$2,000+ | Yes | Add-on vision |
| myCobot 280 | 6 | 280 mm / 250 g | Integrated servo joints | ~$600 to $900 | Partly | Camera add-ons |
| Dobot Magician | 4 | 320 mm / 500 g | Steppers, parallelogram | ~$1,500 | No | Add-on |
| UFactory Lite 6 | 6 | 440 mm / 600 g | Harmonic-style joints | ~$3,500 | No | Add-on |

**Where mine wins:** cost (mostly scavenged), the counterbalance and parallelogram (most hobby servo arms put every motor at its joint and fight gravity, which is why they sag and jitter), and the tool changer, which almost none of the hobby arms have.

**Where it loses:** payload and reach (hobby servos, PETG links), accuracy (servo pots and backlash: a few mm at the tip until encoders are added), and speed. The stepper arms (Moveo, Thor, PAROL6, AR4) are stiffer and stronger but cost 5 to 20 times more and need more work.

**What to borrow from them:**
- From **SO-100/101**: the leader-follower setup (a second, passive arm you move by hand, recording the motions) and their open training tools for camera-based learning.
- From **Dobot / palletisers**: the parallelogram, which keeps the tool level for free.
- From **PAROL6 / AR4**: encoders on every joint and proper gearboxes once the servo version reaches its limits.

## 12. The DUM-E idea (the workshop arm in Iron Man), desk version

DUM-E is fiction, but it's a good brief for what makes a workshop arm useful and likeable. A desk version of the *idea* (my own design, not a copy of the movie prop):

| DUM-E trait | Real equivalent for my arm | Feasible? |
|---|---|---|
| Watches you work and reacts | Camera + face / hand tracking (OpenCV, MediaPipe): the arm turns toward you | Yes, phase 5 |
| Hands you tools | Fixed tool tray at known positions + gripper; "hand me the screwdriver" by voice or a button per tool | Yes, with a tray of known slots |
| Holds things for you (the "third hand") | Hold-position mode: the counterbalance plus self-locking joints let it hold a part steady while you solder | Yes, the counterbalance makes this easy |
| Expressive body language | Small "gesture" moves: nod (J5), shake (J4), look up when called | Yes, cheap and makes it feel alive |
| Responds to voice | Wake word + a few commands on the laptop (offline speech recognition) | Yes |
| Moves around the shop on a base | Out of scope; maybe a rail later using the LM6UU + 6 mm rods as a linear axis | Later |
| Fire extinguisher duty | No: keep a real extinguisher on the wall | No |
| Large, strong arm | No: desk scale, ~100 g payload, safe around hands | By design |

Safety first for anything that works next to my hands: low payload, slow default speeds, soft joint limits, and a hardware E-stop.

## 13. When it's off: folded, standing, or a lamp

![Idle modes](arm_idle.png)

*Idle modes (`backend/arm/idle.py`, same rigid geometry and spring checks as the animation; the script also checks that the folded claw really rests on its pad).*

| Mode | How it holds with the power off | Design needs |
|---|---|---|
| **Folded** | Mechanically: the claw sits on a rubber pad on a cradle built into the base, so the weight goes into the base, not the servos | A cradle with a locating V or pins so it always parks in the same place; the parked pose doubles as the "home" calibration reference |
| **Standing** | The counterbalance spring cancels the arm's weight, and joint friction holds it where it is (an Anglepoise lamp works the same way) | Spring sized for this pose; a little friction at each pitch joint (a wave washer or felt pad); a worm drive on J2 makes it fully self-locking |
| **Lamp** | Same as standing; the lamp head weighs less than the claw, so the balance still holds | A lamp head on the tool changer: LED disc (5 V, about 1 to 3 W, warm white, high CRI), a shade and heat sink, powered through the pogo pins. The arm can aim the light at what the camera sees |

Rules: every idle pose must pass the same spring-length and collision checks as the working poses, the arm must stay balanced (or rest on something) with the power cut, and it must reach each idle pose by a planned slow move, never by dropping.

The spring check already caught one bad pose: an upright "standing" pose would have crushed the spring below its solid length, so standing leans slightly forward.

## 14. The look

A desk arm is in view all day, so it has to look like a designed object, not a pile of parts. Principles:

- **Form follows the load.** Make the links deepest where the bending moment is highest (at the shoulder and elbow roots) and taper them toward the tip. The shape then explains itself and saves weight where it counts.
- **Show the mechanism on purpose.** The belt, spring and parallelogram are the arm's character (like a steam engine's valve gear). Put them behind a clear or smoked cover, not hidden and not exposed to fingers.
- **Hide everything else:** cables inside the links or in a single sleeve, fasteners countersunk or under caps, no breadboards or loose boards in sight.
- **One family of shapes:** one fillet radius (for example 3 mm everywhere), one wall style, round joints with the same cap design at every axis.
- **Two colours plus metal:** for example matte warm grey for the structure, one accent colour on the moving tool and the joint caps, and the steel of the shafts and balls. Print the structure in matte PETG or PLA+ with the layer lines running along the link.
- **Proportion:** keep the upper arm and forearm the same length, and the base wide and low (it also keeps the centre of gravity inside the footprint). The folded pose should read as one neat silhouette.
- **A face:** the camera on the wrist is the arm's "eye". Give it a ring light or a status LED, so it's clear when it's looking, listening or asleep (dim breathing light when parked).
- **Quiet:** belt drives and slow, eased moves are quieter than servos snapping to positions; a quiet arm feels more finished.

Sketch the look in CAD early, at full size, and print a cheap low-infill mock-up of the links before committing to the final parts.
