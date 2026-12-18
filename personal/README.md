# personal/ (offline backup, not part of the public repo)

Everything behind the can-flipping robot that readers don't need, kept for the next project: turning this
hardware into a full robotic arm (more joints, inverse kinematics, a real controller). The plan: `ROBOT_ARM_PLAN.md`.

| Folder | What | Useful for the arm project |
|---|---|---|
| `backend/cad/` | CadQuery source for every part (`model.py`, `as_built.py`, `export.py`, `export_servos.py`, `export_electronics.py`), checks, drawings, print prep | Start the arm's CAD from `model.py`; servo models and the collision sweep (`check.py`) carry over |
| `backend/mech/`, `backend/tools/` | Mechanics checks (torque, jam, tip-over), manual / report generators, firmware build + tests | Torque and tip-over checks for longer links |
| `backend/ee/`, `EE/` | Power analysis, LTspice / ngspice (as built: adapter 5.8 V, no buck) | Re-size the supply for more servos |
| `firmware/` | Firmware experiments beyond the run program | |
| `moved_from_public/` | Leftovers taken out of the public folders (unused animation, Fusion sequence data) | |
| `NEXT_STEPS.md` | Resume bullets, portfolio layout, which parts go into the arm | |
| `public_notes/` | The docs taken out of the public repo: wiring list, bench test, calibration record, BOM.md, printer guide (CR-6 SE to A1 level), check reports, single drawing sheets, manual pages | Reference |
| `school/` | ME 2331/L hand-in: report, RTM, concepts, decision matrices | |
| `journal/`, `journal_drafts/` | Design notes and drafts | Lessons learned |
| `media/` | Concept animations, renders, videos | |
| `old_print/` | Earlier plates, settings, tolerance gauge, calibration G-code | Tolerance gauge for the new printer |
| `cad_versions/`, `archive/` | Old CAD iterations, retired pages | |

Lessons to carry over: holes printed ~1 mm small until calibrated; set a servo number first, then fit the horn;
servo numbers are pulse widths, not true angles; keep the logic supply separate from the servo supply; join the grounds.
