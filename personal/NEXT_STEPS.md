# Next steps: resume, portfolio, and parts for the arm

## 1. Resume and portfolio

### Resume entry

**Can-Flipping Robot Arm** | Arduino, CadQuery (Python CAD), LTspice/ngspice, 3D printing (PETG) | [GitHub](https://github.com/jackpham-rgb/can-flip-arm-arduino) | Fall 2026

- Designed and built a 4-servo robot arm that picks up a soda can, flips it 180°, and sets it down 90° away and 5 in out in 9.2 s on one button press; about $60 in parts.
- Modelled every part parametrically in Python (CadQuery) and wrote a collision sweep (313 poses x 36 parts) that flags any part overlap in every pose of the motion (it found a 1 mm claw-to-base graze at the end of the flip).
- Simulated the servo power rail in LTspice/ngspice from the real firmware motion profile (min 5.72 V in a normal run, logic rail held at 5.00 V during a stall), which let me drop the planned buck converter.
- Diagnosed undersized prints (holes ~1 mm small) with a printed tolerance gauge, and fixed two field failures by redesign (screw-post wall 2.3 → 6.8 mm, servo bracket 4 → 8 mm with a gusset).
- Wrote the firmware (Arduino) and browser-based calibration tools (Web Serial), plus drawings, a BOM and a 22-step assembly manual.

Pick 3 to 4 bullets to fit one page. Lead with the result, then the method, then a number. If a line has to go, cut the tools line first, not the numbers.

**Skills line to add:** CadQuery / parametric CAD, SolidWorks / Fusion (STEP), Arduino (C++), LTspice / ngspice, Python (numpy, matplotlib), 3D printing (PETG, tolerance calibration), GD&T-style drawings, BOM.

**Be ready to explain every line yourself** in an interview: what you decided, why, and what you'd change. Interviewers go deep on one bullet.

### Portfolio page (same order as a short video)

1. **Hero:** `assets/full_run.gif` with one sentence on what it does.
2. **The problem and constraints:** one button, no human input after start, a budget.
3. **Design choices:** the concept comparison and why this one (from `school/`).
4. **Three engineering stories** (the part people remember):
   - *Prints didn't fit:* tolerance gauge, then calibrated hole sizes.
   - *The servo "only went one way":* horn on the wrong spline tooth, so I made the "set the number first, then fit the horn" method and a calibration page.
   - *No buck converter:* the simulation showed the adapter at 5.8 V was enough. Simpler and cheaper.
5. **Verification:** collision sweep, power simulation, bench test, then the real run.
6. **Downloads:** link the GitHub repo (CAD, STL, firmware, manual).
7. **Next:** the 6-axis arm plan (`ROBOT_ARM_PLAN.md`), which shows you know where it goes next.

### Interview story (STAR, about 1 minute)

- **Situation:** build a robot that flips a can with one button, on a student budget.
- **Task:** I owned the mechanical design, the electronics and the firmware.
- **Action:** CAD in Python with automated collision checks, power simulation before wiring, a tolerance gauge when prints didn't fit, redesigns after two parts failed.
- **Result:** it works reliably in 9.2 s, and the repo has everything someone needs to build one.

### Where to post it

- GitHub: pin the repo on your profile.
- LinkedIn: a post with the GIF and 3 lines (problem, one lesson, link).
- Portfolio site: add it as a project card next to AccessiSound.
- Handshake / applications: put the GitHub link in the project line.

## 2. Parts: what goes into the 6-axis arm, what stays free

The can-flipper stays in one piece for showing (portfolio, interviews) until the arm's first joints work. Then strip what the arm needs. Details and the joint layout are in `ROBOT_ARM_PLAN.md`.

| Part | Take for the arm? | Use there | Otherwise |
|---|---|---|---|
| MG996R | **Yes** | J1 base yaw | — |
| Base + 6807 bearing + turret plate | **Yes** | J1 joint as it is (proven) | — |
| 2 x MG90S | **Yes** | J4 wrist roll, J6 tool roll | — |
| SG90 + geared claw | **Yes** | Tool #1 on the tool changer | — |
| 4 x LM6UU + 2 x 6 mm rods | Later | A linear rail (7th axis) | Free for other projects |
| Spine, carriage, lift link, top cap | No | The arm's links are new | Keep the can-flipper showable, or scrap later |
| Electronics tray | No | | Reuse for any bench project |
| Arduino Uno | Maybe | Servo slave, until a PCA9685 + ESP32 replaces it | Free for other projects |
| Half breadboard, jumpers | No (use screw terminals) | | Free |
| 1000 µF capacitor | **Yes** | On the servo bus | — |
| Button, LED | **Yes** | E-stop / start, status light | — |
| 9 V battery + clip | No | | Free |
| LIZVOR adapter (2 A) | No (too small) | | Free: bench supply |
| Screws (#6, #8), washers | **Yes** | General hardware | — |
| CR-6 SE printer | Tool | Prints the arm | Upgrade path in `public_notes/hardware_printer_cr6se.md` |
| CAD, checks, firmware code | **Yes** | Starting point for the arm's model, torque and collision checks | — |

**Still needed for the arm** (see the plan's shopping list): 1 to 2 strong servos (25 to 35 kg·cm) or a scavenged stepper for the shoulder, a PCA9685, 608 bearings, GT2 belt and pulleys, springs, a 5 to 6 V 10 A supply (an old PC power supply works), and AS5600 encoders.
