"""The bought servos on their own, simple (COTS: no part drawings).

    python3.13 personal/backend/cad/export_servos.py   -> assembly_model/servos/{MG996R,MG90S,SG90}.step

Each: case, mounting tabs with holes, output boss + spline (with the horn screw hole), and the cable where it
leaves the case. Local frame: origin = spline tip on the shaft axis, +Z out of the spline, body along +X.
"""
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
from model import box, cyl, micro_servo_local, mg996r_local  # noqa: E402

OUT = os.path.join(ROOT, "assembly_model", "servos")


def col(h):
    return cq.Color(*(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))


def export(name, body, spline_hole_r, cable, body_col):
    body = body.cut(cyl(0, 0, spline_hole_r, -6, 0.1))               # horn screw hole in the spline
    asm = cq.Assembly(name=name)
    asm.add(body, name=name + "_body", color=col(body_col))
    asm.add(cable, name=name + "_cable", color=col("#e4892a"))
    asm.export(os.path.join(OUT, name + ".step"))


def main():
    os.makedirs(OUT, exist_ok=True)
    # MG996R: case x -10.2..30.5, bottom z -42.9; flat 3-wire cable out of the far end face, 4 mm above the bottom
    export("MG996R", mg996r_local(), 1.2, box(30.5, 45.5, -2.1, 2.1, -39.7, -38.3), "#222326")
    # MG90S / SG90: case x -5.95..16.85, bottom z -32.7; cable out of the far end face, 6 mm above the bottom
    micro_cable = box(16.85, 31.85, -1.8, 1.8, -27.2, -26.0)
    export("MG90S", micro_servo_local(), 0.8, micro_cable, "#222326")
    export("SG90", micro_servo_local(), 0.8, micro_cable, "#22346e")
    print("servos written to", OUT)


if __name__ == "__main__":
    main()
