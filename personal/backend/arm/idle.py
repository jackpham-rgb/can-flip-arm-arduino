"""Idle modes of the arm concept (personal/arm_idle.png): folded on its cradle, standing, lamp.
Same rigid geometry as animate.py: 150 + 150 mm links, true parallelogram, spring between fixed points."""
import math, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon, FancyBboxPatch

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "arm_idle.png")
L1 = L2 = 150.0; S = np.array([0.0, 95.0]); A = S + [-45, 60]; PA = 60.0; RC, DELTA = 20.0, math.radians(110)
ink, petg, steel, warm = "#1f2329", "#3d7be0", "#9aa1aa", "#ffd27a"


def ik(w):
    d = w - S; r = math.hypot(*d); assert abs(L1 - L2) <= r <= L1 + L2
    a1 = math.atan2(d[1], d[0]) + math.acos((L1**2 + r**2 - L2**2) / (2 * L1 * r))
    e = S + L1 * np.array([math.cos(a1), math.sin(a1)])
    return a1, e


def bar(ax, p, q, w, c):
    ang = math.atan2(q[1] - p[1], q[0] - p[0]); n = np.array([-math.sin(ang), math.cos(ang)]) * w / 2
    ax.add_patch(Polygon([p + n, q + n, q - n, p - n], fc=c, ec=ink, zorder=2))


def panel(ax, title, sub, W, tool_ang, head):
    a1, E = ik(W)
    a2 = math.atan2(W[1] - E[1], W[0] - E[0])
    P = S + PA * np.array([math.cos(a1), math.sin(a1)]); assert np.linalg.norm(P - A) >= 35
    ax.plot([-120, 260], [0, 0], color=ink, lw=1)
    ax.add_patch(FancyBboxPatch((-80, 0), 160, 45, boxstyle="round,pad=2", fc="#c9ced6", ec=ink))
    ax.add_patch(FancyBboxPatch((80, 0), 42, 30, boxstyle="round,pad=2", fc="#c9ced6", ec=ink))      # cradle on the base
    ax.add_patch(Rectangle((84, 30), 34, 6, fc="#2f2f2f"))                                            # rubber pad
    ax.add_patch(FancyBboxPatch((-45, 53), 90, 30, boxstyle="round,pad=2", fc=petg, ec=ink))
    ax.add_patch(Polygon([(-30, 83), (30, 83), (14, 103), (-14, 103)], fc=petg, ec=ink))
    ax.plot([A[0], A[0]], [83, A[1]], color=steel, lw=3)
    d = P - A; L = np.linalg.norm(d); nr = np.array([-d[1], d[0]]) / L
    ax.plot(*zip(*[A + d * i / 14 + (4 * (1 if i % 2 else -1) if 0 < i < 14 else 0) * nr for i in range(15)]), color="#2f9e4f", lw=1.6)
    c = RC * np.array([math.cos(a2 + DELTA), math.sin(a2 + DELTA)])
    ax.plot(*zip(S + c, E + c), color="#555", lw=2, ls=(0, (6, 2)), zorder=1)
    bar(ax, S, E, 22, petg); bar(ax, E, W, 18, petg)
    for p in (S, E, W): ax.add_patch(Circle(p, 6, fc="white", ec=ink, zorder=3))
    u = np.array([math.cos(tool_ang), math.sin(tool_ang)]); n = np.array([-u[1], u[0]])
    base = W + 14 * u
    ax.add_patch(Polygon([W + 8 * n, base + 8 * n, base - 8 * n, W - 8 * n], fc="#22346e", ec=ink, zorder=3))
    if head == "claw":
        tips = [base + s_ * 10 * n + 48 * u for s_ in (-1, 1)]
        assert all(t[1] >= 36 - 1e-6 for t in tips), "claw would go through the pad"
        if title == "Folded":
            assert all(abs(t[1] - 36) < 0.5 for t in tips), "claw must rest on the pad"
        for s in (-1, 1):
            ax.plot(*zip(base + s * 10 * n, base + s * 10 * n + 48 * u), color="#e0a33d", lw=4, zorder=3)
    else:   # lamp head on the tool changer: LED disc in a shade
        tip = base + 26 * u
        ax.add_patch(Polygon([base + 6 * n, tip + 20 * n, tip - 20 * n, base - 6 * n], fc="#f2f2f0", ec=ink, zorder=3))
        k = tip[1] / -u[1]                                  # light stops at the table (y = 0)
        sp = math.tan(math.radians(22))
        ax.add_patch(Polygon([tip + 18 * n, tip + 18 * n + k * (u + sp * n), tip - 18 * n + k * (u - sp * n), tip - 18 * n],
                             fc=warm, ec="none", alpha=.35, zorder=0))
    ax.text(-115, 300, title, fontsize=11, weight="bold"); ax.text(-115, 284, sub, fontsize=8, color="#555")
    ax.set_xlim(-120, 260); ax.set_ylim(-8, 310); ax.set_aspect("equal"); ax.axis("off")


fig, axs = plt.subplots(1, 3, figsize=(15, 4.6))
panel(axs[0], "Folded", "claw rests on the cradle pad: no power needed", np.array([101.0, 98.0]), -math.pi / 2, "claw")
panel(axs[1], "Standing", "balanced by the spring: holds with power off", np.array([150.0, 250.0]), -math.pi / 2, "claw")
panel(axs[2], "Lamp", "LED head on the tool changer, like a desk lamp", np.array([175.0, 215.0]), math.radians(-60), "lamp")
fig.tight_layout(); fig.savefig(OUT, dpi=130); print(os.path.abspath(OUT))
