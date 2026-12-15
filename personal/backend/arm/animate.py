"""Pick-and-place animation of the arm concept (personal/arm_concept.gif). Physics rules:
rigid links (lengths never change), a true parallelogram for the elbow drive, belt tangent to both pulleys with
the motor pulley turning 3x the shoulder, the spring only stretches between its two fixed points, the can only
moves while it is gripped and always rests on the table otherwise, the fingers never pass through the can."""
import math, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Rectangle, Circle, Polygon, FancyBboxPatch

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "arm_concept.gif")
L1 = L2 = 150.0; S = np.array([0.0, 95.0]); TOOL = 62.0          # wrist pivot to gripper centre (tool points down)
M = np.array([-30.0, 68.0]); RM, RS = 6.0, 18.0                   # belt: motor pulley, shoulder pulley (3:1)
A = S + [-45, 60]; PA = 60.0; SPRING_MIN = 35.0        # spring anchor behind the shoulder; never below its solid length
RC, DELTA = 20.0, math.radians(110)                   # parallelogram crank radius / offset
CAN_W, CAN_H = 66.0, 122.0; GRIP_Y = 95.0                         # 12 oz can; grip height of the gripper centre
PICK, PLACE = 250.0, 170.0
ink, petg, steel = "#1f2329", "#3d7be0", "#9aa1aa"


def ik(w):
    d = w - S; r = math.hypot(*d)
    assert abs(L1 - L2) <= r <= L1 + L2, "out of reach"
    c = (L1**2 + r**2 - L2**2) / (2 * L1 * r)
    a1 = math.atan2(d[1], d[0]) + math.acos(c)                    # elbow up
    e = S + L1 * np.array([math.cos(a1), math.sin(a1)])
    a2 = math.atan2(w[1] - e[1], w[0] - e[0])
    return a1, a2, e


# waypoints: (gripper centre x, y, finger opening 0..1, can attached?)
up = GRIP_Y + 70
def leg(src, dst):          # pick the can at src, set it down at dst, come back up over dst
    return [(src, up, 1, 0), (src, GRIP_Y, 1, 0), (src, GRIP_Y, 0, 0), (src, GRIP_Y, 0, 1), (src, up, 0, 1),
            (dst, up, 0, 1), (dst, GRIP_Y, 0, 1), (dst, GRIP_Y, 0, 0), (dst, GRIP_Y, 1, 0), (dst, up, 1, 0)]
path = leg(PICK, PLACE) + leg(PLACE, PICK) + [(PICK, up, 1, 0)]   # closed loop: the GIF restarts where it ends, can included
frames = []
for (x0, y0, o0, c0), (x1, y1, o1, c1) in zip(path, path[1:]):
    n = max(6, int(math.hypot(x1 - x0, y1 - y0) / 6))
    for i in range(n):
        t = 0.5 - 0.5 * math.cos(math.pi * i / n)                 # ease in / out: no instant jumps in speed
        frames.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, o0 + (o1 - o0) * t, c1 if c0 == c1 else c0))
a1_home = ik(np.array([path[0][0], path[0][1] + TOOL]))[0]

fig, ax = plt.subplots(figsize=(8, 5.6))
state = {"can_x": PICK, "can_y": 0.0, "lift": None}


def bar(p, q, w, c, z=2):
    ang = math.atan2(q[1] - p[1], q[0] - p[0]); n = np.array([-math.sin(ang), math.cos(ang)]) * w / 2
    ax.add_patch(Polygon([p + n, q + n, q - n, p - n], fc=c, ec=ink, alpha=.95, zorder=z))


def tangent_pts(c1, r1, c2, r2, side):
    d = c2 - c1; L = np.linalg.norm(d); u = d / L
    ang = math.acos((r1 - r2) / L) * side; rot = np.array([[math.cos(ang), -math.sin(ang)], [math.sin(ang), math.cos(ang)]])
    n = rot @ u
    return c1 + r1 * n, c2 + r2 * n


def draw(k):
    ax.clear()
    gx, gy, opn, attached = frames[k]
    G = np.array([gx, gy]); W = G + [0, TOOL]
    a1, a2, E = ik(W)
    # can: follows the gripper only while attached; otherwise rests on the table (y = 0)
    if attached:
        if state["lift"] is None: state["lift"] = (state["can_x"] - gx, state["can_y"] - gy)
        state["can_x"], state["can_y"] = gx + state["lift"][0], gy + state["lift"][1]
    else:
        state["lift"] = None; state["can_y"] = 0.0
    cx, cy = state["can_x"], state["can_y"]
    ax.plot([-150, 360], [0, 0], color=ink, lw=1)
    ax.add_patch(Rectangle((cx - CAN_W / 2, cy), CAN_W, CAN_H, fc="#c0202a", ec=ink, alpha=.85, zorder=1))
    # base, turret, tower
    ax.add_patch(FancyBboxPatch((-80, 0), 160, 45, boxstyle="round,pad=2", fc="#c9ced6", ec=ink))
    ax.add_patch(FancyBboxPatch((-45, 53), 90, 30, boxstyle="round,pad=2", fc=petg, ec=ink))
    ax.add_patch(Polygon([(-30, 83), (30, 83), (14, S[1] + 8), (-14, S[1] + 8)], fc=petg, ec=ink))
    # belt: external tangents, pulleys with marks turning 3:1
    for sd in (1, -1):
        p, q = tangent_pts(M, RM, S, RS, sd); ax.plot([p[0], q[0]], [p[1], q[1]], color="#e4892a", lw=2)
    ax.add_patch(Circle(M, RM, fc=ink)); ax.add_patch(Circle(S, RS, fc="none", ec="#e4892a", lw=2))
    am = 3 * (a1 - a1_home)
    ax.plot([M[0], M[0] + RM * math.cos(am)], [M[1], M[1] + RM * math.sin(am)], color="white", lw=1.5)
    # spring: fixed anchor A to a fixed point on the upper arm
    P = S + PA * np.array([math.cos(a1), math.sin(a1)])
    assert np.linalg.norm(P - A) >= SPRING_MIN, "spring would be shorter than its solid length"
    ax.plot([A[0], A[0]], [83, A[1]], color=steel, lw=3)        # post fixed to the turret
    n_coil = 14; d = P - A; L = np.linalg.norm(d); nrm = np.array([-d[1], d[0]]) / L
    pts = [A + d * i / n_coil + (4 * (1 if i % 2 else -1) if 0 < i < n_coil else 0) * nrm for i in range(n_coil + 1)]
    ax.plot(*zip(*pts), color="#2f9e4f", lw=1.6)
    # links + parallelogram: both cranks at the same absolute angle, rod length = L1 (rigid)
    cang = a2 + DELTA
    c1 = S + RC * np.array([math.cos(cang), math.sin(cang)]); c2 = E + RC * np.array([math.cos(cang), math.sin(cang)])
    assert abs(np.linalg.norm(c2 - c1) - L1) < 1e-6
    ax.plot(*zip(c1, c2), color="#555", lw=2.2, ls=(0, (6, 2)), zorder=1)   # drive rod: in its own plane, behind the arm
    bar(S, E, 22, petg)
    ax.plot(*zip(S, c1), color=ink, lw=3); ax.plot(*zip(E, c2), color=ink, lw=3)
    bar(E, W, 18, petg)
    for p_ in (S, E, W): ax.add_patch(Circle(p_, 6, fc="white", ec=ink, lw=1.5, zorder=3))
    # wrist (J5 keeps the tool pointing straight down), camera, gripper
    ax.add_patch(Rectangle((W[0] - 12, W[1] - 26), 24, 20, fc="#22346e", ec=ink, zorder=3))
    ax.add_patch(Rectangle((W[0] + 12, W[1] - 22), 16, 10, fc="#2c6fd1", ec=ink, zorder=3))
    ax.add_patch(Rectangle((W[0] - 18, W[1] - 32), 36, 6, fc=steel, ec=ink, zorder=3))
    gap = CAN_W / 2 + 2 + 18 * opn                                 # closed = touching the can, never inside it
    for s in (-1, 1):
        fx = W[0] + s * gap
        ax.plot([W[0] + s * 16, fx], [W[1] - 32, W[1] - 32], color="#e0a33d", lw=4, zorder=3)
        ax.plot([fx, fx], [W[1] - 32, G[1] - 15], color="#e0a33d", lw=4, zorder=3)
    ax.text(-145, 300, "Concept: pick and place (side view)", fontsize=11, weight="bold")
    ax.text(-145, 287, "rigid links, true parallelogram (rod behind the arm), 3:1 belt, can moves only when gripped", fontsize=8, color="#555")
    ax.set_xlim(-150, 360); ax.set_ylim(-8, 310); ax.set_aspect("equal"); ax.axis("off")


draw(0)
anim = FuncAnimation(fig, draw, frames=len(frames))
anim.save(OUT, writer=PillowWriter(fps=15))
print(os.path.abspath(OUT), len(frames), "frames")
