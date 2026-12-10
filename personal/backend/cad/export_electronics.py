"""The bought electronics on their own, simple (COTS: no part drawings). No buck converter: the adapter
(set to 5.8 V) feeds the servos through a screw-terminal tip; the Uno runs on its own 9 V battery.

    python3.13 personal/backend/cad/export_electronics.py   -> assembly_model/electronics/*.step

Each model sits on z = 0 (its underside), mm. Mounting holes, connectors and leads are where they really are.
"""
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
from model import box, cyl  # noqa: E402

OUT = os.path.join(ROOT, "assembly_model", "electronics")


def col(h):
    return cq.Color(*(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))


def save(name, pieces):
    asm = cq.Assembly(name=name)
    for part, (shape, c) in pieces.items():
        asm.add(shape, name=f"{name}_{part}", color=col(c))
    asm.export(os.path.join(OUT, name + ".step"))


def uno():
    pcb = box(0, 68.6, 0, 53.3, 0, 1.6)
    for hx, hy in ((14.0, 2.5), (15.3, 50.7), (66.1, 7.6), (66.1, 35.5)):      # 4 x Ø3.2 mounting holes
        pcb = pcb.cut(cyl(hx, hy, 1.6, -1, 3))
    return {"pcb": (pcb, "#11808a"),
            "usb_b": (box(-6.2, 10.0, 38.0, 50.0, 1.6, 12.5), "#c9ced6"),       # USB-B, overhangs the left edge
            "dc_jack_9V": (box(-1.8, 11.9, 3.3, 12.2, 1.6, 12.6), "#222326"),   # 2.1 mm barrel jack (9 V battery clip)
            "digital_header_D0_D13": (box(18.0, 66.0, 48.3, 50.8, 1.6, 10.1), "#1a1a1a"),
            "power_analog_header": (box(27.0, 64.0, 0.0, 2.5, 1.6, 10.1), "#1a1a1a"),
            "atmega328": (box(30.0, 65.0, 20.0, 27.5, 1.6, 5.6), "#222326")}


def breadboard():
    # 400-point half breadboard with the far rail pair snapped off (one rail pair left), self-adhesive back
    bb = box(0, 82.5, 0, 46.0, 0, 8.5)
    return {"body": (bb.cut(box(1, 81.5, 21.5, 24.5, 6.0, 9)), "#efece3")}   # centre channel


def capacitor():
    return {"can": (cyl(0, 0, 5.0, 3, 19), "#2c6fd1"),                          # 1000 uF 16 V, 10 x 16
            "lead_plus": (cyl(2.5, 0, 0.3, -2, 3), "#c9ced6"), "lead_minus_striped": (cyl(-2.5, 0, 0.3, -2, 3), "#c9ced6")}


def battery_9v():
    return {"cell": (box(0, 26.5, 0, 17.5, 0, 46.0), "#222326"),
            "snap_terminals": (cyl(6.5, 8.75, 2.9, 46, 48.5).union(cyl(19.2, 8.75, 3.0, 46, 48.5)), "#c9ced6"),
            "clip_lead_to_barrel_plug": (box(12.0, 14.5, 7.5, 10.0, 48.5, 70.0), "#d42a2a")}


def terminal_tip():
    # adapter's DC plug into a 2-screw terminal block: + / - out to the breadboard rail and the MG996R
    body = box(0, 12.0, 0, 22.0, 0, 14.0).cut(cyl(6.0, 0, 3.0, 0, 14).translate((0, 0, 0)))
    return {"body": (body, "#222326"),
            "screws": (cyl(3.0, 15.0, 1.4, 14, 15.5).union(cyl(9.0, 15.0, 1.4, 14, 15.5)), "#c9ced6")}


def button():
    # 6 x 6 tactile switch, 4 legs on a 6.5 x 4.5 grid (straddles the breadboard gap)
    legs = None
    for x in (-3.25, 3.25):
        for y in (-2.25, 2.25):
            l = box(x - 0.35, x + 0.35, y - 0.15, y + 0.15, -3.5, 0)
            legs = l if legs is None else legs.union(l)
    return {"body": (box(-3, 3, -3, 3, 0, 3.5), "#222326"), "cap": (cyl(0, 0, 1.75, 3.5, 5.0), "#2f9e4f"),
            "legs": (legs, "#c9ced6")}


def led():
    return {"lens": (cyl(0, 0, 2.5, 1.0, 8.6), "#ff3b3b"), "rim": (cyl(0, 0, 2.9, 0, 1.0), "#ff3b3b"),
            "long_leg_plus": (cyl(1.27, 0, 0.25, -27, 0), "#c9ced6"), "short_leg_minus": (cyl(-1.27, 0, 0.25, -25, 0), "#c9ced6")}


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, fn in (("Arduino_Uno_R3", uno), ("half_breadboard", breadboard), ("capacitor_1000uF", capacitor),
                     ("battery_9V_with_clip", battery_9v), ("adapter_terminal_tip", terminal_tip),
                     ("start_button_6x6", button), ("status_LED_5mm", led)):
        save(name, fn())
    print("written to", OUT)


if __name__ == "__main__":
    main()
