"""The bought servos on their own (COTS: modelled for fit, no part drawings).

    python3.13 personal/backend/cad/export_servos.py   -> assembly_model/servos/{MG996R,MG90S,SG90}.step

Same models as in assembly_model/robot_assembly.step (visual.py). Local frame of every servo:
origin = tip of the output spline on the shaft axis, +Z = out of the spline, body along +X.
"""
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
import visual as V  # noqa: E402

OUT = os.path.join(ROOT, "assembly_model", "servos")
NAMES = ["case_and_mounting_tabs", "output_spline", "label", "lead_brown_gnd", "lead_red_vplus", "lead_orange_signal"]


def colour(h):
    h = h.lstrip("#")
    return cq.Color(*(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))


def export(name, items):
    asm = cq.Assembly(name=name)
    for (shape, col), part in zip(items, NAMES):
        asm.add(shape, name=f"{name}_{part}", color=colour(col))
    asm.export(os.path.join(OUT, name + ".step"))
    print("wrote", name)


def main():
    os.makedirs(OUT, exist_ok=True)
    export("MG996R", V.mg996r_vis())
    export("MG90S", V.micro_servo_vis(V.C["black"], V.C["brass"]))
    export("SG90", V.micro_servo_vis(V.C["sg90"], V.C["white"]))


if __name__ == "__main__":
    main()
