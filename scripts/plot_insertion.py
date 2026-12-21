"""Plot analytic J3 acceleration and the clearance at saved insertion poses."""
import numpy as np

from check_insertion import calculate, elbow, insertion, model_path
from plot_style import plt, save, theme


def draw(rows, delta, times, q, dark):
    bg, ink, sub, grid, blue, orange, teal = theme(dark)
    fig = plt.figure(figsize=(11.5, 7.5), facecolor=bg)
    fig.text(.045, .929, "하강 경로 보정과 삽입 여유", fontsize=20, weight="bold", color=ink)
    fig.text(.952, .93, "UR3   /   베어링 조립", color=sub, ha="right", fontsize=13)
    ax = fig.add_axes([.105, .564, .83, .25], facecolor=bg)
    bot = fig.add_axes([.105, .123, .83, .245], facecolor=bg)
    for axis, label in [(ax, "팔꿈치 각가속도 (°/s²)"), (bot, "원래 경로의 반경 여유 (mm)")]:
        axis.spines[:].set_visible(False)
        axis.tick_params(colors=sub, length=0, pad=8)
        axis.text(0, 1.13, label, transform=axis.transAxes, color=ink, weight="bold", fontsize=14)
        axis.grid(axis="y", color=grid)
        axis.set_xlabel("해석 시간 (s)", color=sub, labelpad=6)
    for k in (0, 1):
        t, _, acc = elbow(k, times, q, delta)
        for y, label, color, style in zip(acc, ("원래 경로", "중간점 보정안"), (blue, orange), ("--", "-")):
            ax.plot(t, y, style, color=color, lw=2.5, label=None if k else label)
    ax.set(ylim=(-380, 340), xlim=(14.25, 16.05), yticks=(-300, -150, 0, 150, 300))
    ax.set_xticks([14.25, 14.45, 14.65, 14.85, 15.05, 15.25, 15.45, 15.65, 15.85, 16.05])
    ax.axvline(15.05, color=sub, lw=1, ls=":")
    ax.text(14.39, -337, "−322.6°/s²", color=orange, weight="bold")
    ax.legend(loc="lower right", bbox_to_anchor=(1, 1.03), ncol=2, frameon=False,
              labelcolor=ink, borderaxespad=0)
    t, depth, _, gap = insertion(rows)
    keep = depth >= -5
    j = np.flatnonzero(keep)[0]
    bot.set(xlim=(15.62, 16.55), ylim=(2, 4.05), yticks=(2, 2.5, 3, 3.5, 4))
    bot.set_xticks([15.66, 15.8, 15.95, 16.1, 16.25, 16.4, 16.55])
    bot.text(1, 1.13, "폭 10 mm 가정   ·   진입부 확대", color=sub,
             transform=bot.transAxes, ha="right")
    bot.plot(t[keep], gap[keep], ".-", color=teal, lw=2.2, ms=7)
    bot.scatter(t[j], gap[j], color=orange, s=65, zorder=5)
    bot.text(15.715, 2.22, f"최소 {gap[j]:.3f} mm", color=orange, weight="bold")
    bot.text(16.50, 3.25, f"가이드 구간 {gap[-1]:.3f} mm", ha="right", color=teal)
    bot.axvline(16.50, color=sub, lw=1, ls=":")
    save(fig, "insertion", dark)


if __name__ == "__main__":
    original, change, _, _ = calculate()
    _, ts, _, angles = model_path()
    for mode in (False, True):
        draw(original, change, ts, angles, mode)
