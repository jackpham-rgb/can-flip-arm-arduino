"""Concept side view of the 6-axis arm (personal/arm_concept.png). Not to scale beyond the main lengths."""
import math, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch, Polygon

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "arm_concept.png")
L1, L2 = 150, 150                      # upper arm, forearm (mm)
a1, a2 = math.radians(60), math.radians(-35)   # shoulder, elbow (absolute)
S = (0, 95)                            # shoulder pivot
E = (S[0] + L1 * math.cos(a1), S[1] + L1 * math.sin(a1))
W = (E[0] + L2 * math.cos(a2), E[1] + L2 * math.sin(a2))

fig, ax = plt.subplots(figsize=(11, 7.2))
ink, steel, petg, acc = "#1f2329", "#9aa1aa", "#3d7be0", "#e4892a"

# base + turret (J1, reused from the can-flipper)
ax.add_patch(FancyBboxPatch((-80, 0), 160, 45, boxstyle="round,pad=2", fc="#c9ced6", ec=ink))
ax.add_patch(Rectangle((-28, 45), 56, 8, fc=steel, ec=ink))
ax.add_patch(FancyBboxPatch((-45, 53), 90, 30, boxstyle="round,pad=2", fc=petg, ec=ink, alpha=.9))
ax.text(0, 20, "base + 6807 bearing (reused)", ha="center", fontsize=8)
# shoulder tower
ax.add_patch(Polygon([(-30, 83), (30, 83), (14, S[1] + 8), (-14, S[1] + 8)], fc=petg, ec=ink, alpha=.9))

# shoulder motor low on the turret, 3:1 belt up to the shoulder
M = (-30, 68)
ax.add_patch(Circle(M, 6, fc=ink)); ax.add_patch(Circle(S, 18, fc="none", ec=acc, lw=2))
ax.plot([M[0] - 6, S[0] - 18], [M[1], S[1]], color=acc, lw=2); ax.plot([M[0] + 6, S[0] + 18], [M[1], S[1]], color=acc, lw=2)

# counterbalance spring: anchor above the shoulder to a point on the upper arm
A = (0, S[1] + 55)
P = (S[0] + 60 * math.cos(a1), S[1] + 60 * math.sin(a1))
ax.plot([S[0], A[0]], [S[1], A[1]], color=steel, lw=3)
n = 14; xs, ys = [], []
for i in range(n + 1):
    t = i / n; x = A[0] + (P[0] - A[0]) * t; y = A[1] + (P[1] - A[1]) * t
    off = 4 * (1 if i % 2 else -1) if 0 < i < n else 0
    dx, dy = P[1] - A[1], -(P[0] - A[0]); d = math.hypot(dx, dy)
    xs.append(x + off * dx / d); ys.append(y + off * dy / d)
ax.plot(xs, ys, color="#2f9e4f", lw=1.6)

# upper arm + parallelogram drive link for the elbow (elbow motor sits at the shoulder)
def bar(p, q, w, c):
    ang = math.atan2(q[1] - p[1], q[0] - p[0]); nx, ny = -math.sin(ang) * w / 2, math.cos(ang) * w / 2
    ax.add_patch(Polygon([(p[0] + nx, p[1] + ny), (q[0] + nx, q[1] + ny), (q[0] - nx, q[1] - ny), (p[0] - nx, p[1] - ny)], fc=c, ec=ink, alpha=.92))
bar(S, E, 22, petg)
r = 22; c1 = (S[0] + r * math.cos(a2 + math.pi / 2 + 0.6), S[1] + r * math.sin(a2 + math.pi / 2 + 0.6))
c2 = (E[0] + r * math.cos(a2 + math.pi / 2 + 0.6), E[1] + r * math.sin(a2 + math.pi / 2 + 0.6))
ax.plot([c1[0], c2[0]], [c1[1], c2[1]], color=ink, lw=2.2, ls=(0, (6, 2)))
bar(E, W, 18, petg)
for p in (S, E): ax.add_patch(Circle(p, 7, fc="white", ec=ink, lw=1.5))
ax.add_patch(Circle(S, 10, fc=ink)); ax.add_patch(Circle(c1, 3, fc=ink)); ax.add_patch(Circle(c2, 3, fc=ink))

# wrist: J4 roll, J5 pitch, tool changer, J6, gripper, camera
ax.add_patch(Rectangle((W[0] - 4, W[1] - 13), 22, 26, fc=ink))
T = (W[0] + 30, W[1] - 18)
ax.add_patch(Rectangle((W[0] + 18, W[1] - 28), 14, 30, fc="#22346e"))
ax.add_patch(Rectangle((T[0], T[1] - 22), 6, 30, fc=steel, ec=ink))
for k in (-12, 0, 6): ax.add_patch(Circle((T[0] + 3, T[1] + k), 2, fc="white", ec=ink))
ax.add_patch(Rectangle((T[0] + 6, T[1] - 18), 10, 22, fc="#22346e"))
ax.add_patch(Polygon([(T[0] + 16, T[1] + 2), (T[0] + 40, T[1] + 8), (T[0] + 40, T[1] + 3), (T[0] + 16, T[1] - 4)], fc="#e0a33d", ec=ink))
ax.add_patch(Polygon([(T[0] + 16, T[1] - 14), (T[0] + 40, T[1] - 20), (T[0] + 40, T[1] - 15), (T[0] + 16, T[1] - 8)], fc="#e0a33d", ec=ink))
cam = (W[0] + 6, W[1] + 18)
ax.add_patch(Rectangle(cam, 20, 12, fc="#2c6fd1", ec=ink)); ax.add_patch(Circle((cam[0] + 22, cam[1] + 6), 4, fc=ink))
ax.plot([cam[0] + 26, cam[0] + 120], [cam[1] + 6, cam[1] - 40], color="#2c6fd1", lw=.8, ls=":")
ax.plot([cam[0] + 26, cam[0] + 120], [cam[1] + 6, cam[1] - 75], color="#2c6fd1", lw=.8, ls=":")

# can as payload scale
ax.add_patch(Rectangle((W[0] + 85, 0), 33, 61, fc="#c0202a", ec=ink, alpha=.85))
ax.plot([-140, 430], [0, 0], color=ink, lw=1)

lab = dict(fontsize=8.5, color=ink)
def note(xy, txt, xyt):
    ax.annotate(txt, xy, xyt, arrowprops=dict(arrowstyle="-", color="#666", lw=.7), **lab)
note((0, 60), "J1 base yaw: MG996R (reused)", (-140, 125))
note(M, "J2 motor kept low:\nservo or scavenged NEMA 17,\n3:1 GT2 belt (orange)", (-140, 75))
note(((A[0] + P[0]) / 2, (A[1] + P[1]) / 2), "zero-length-style spring:\nholds the arm's own weight", (-140, 185))
note(c2, "parallelogram link: elbow (J3)\ndriven from the shoulder", (-20, 270))
note(W, "J4 wrist roll (MG90S)\nJ5 wrist pitch", (300, 250))
note((cam[0] + 10, cam[1] + 12), "eye-in-hand camera\n(ESP32-CAM / webcam)", (165, 285))
note((T[0] + 3, T[1] - 12), "tool changer: 3 balls in\n3 V-grooves + magnets + pogo pins", (330, 165))
note((T[0] + 30, T[1] - 15), "J6 tool roll + SG90 claw\n(tool #1, reused)", (330, 105))
note((W[0] + 100, 40), "empty can for scale", (330, 40))
ax.text(-140, 318, "DIY 6-axis desk arm: concept (side view)", fontsize=13, weight="bold")
ax.text(-140, 303, "Mechanism first: belt reduction, counterbalance, motors near the base, bearings at every joint. ~300 mm reach.", fontsize=9, color="#555")
ax.set_xlim(-145, 440); ax.set_ylim(-10, 330); ax.set_aspect("equal"); ax.axis("off")
fig.tight_layout(); fig.savefig(OUT, dpi=140)
print(os.path.abspath(OUT))
