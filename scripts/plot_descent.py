"""Plot sampled horizontal distances. The trial is kinematic only."""
import numpy as np
from check_descent import calculate
from plot_style import plt, save, theme


def draw(rows, dark):
    bg, ink, sub, grid, blue, orange, teal = theme(dark)
    time = rows[:, 0]
    fig = plt.figure(figsize=(11.5, 7), facecolor=bg)
    fig.text(.045, .922, "베어링 하강 중 수평 편차", fontsize=20, weight="bold", color=ink)
    fig.text(.952, .924, f"목표 높이 차 107 mm   ·   {len(rows)}개 시점",
             fontsize=13, color=sub, ha="right")
    top = fig.add_axes([.094, .555, .85, .248], facecolor=bg)
    bot = fig.add_axes([.094, .142, .85, .248], facecolor=bg, sharex=top)
    for ax in (top, bot):
        ax.spines[:].set_visible(False)
        ax.tick_params(colors=sub, length=0, pad=8)
        ax.set_axisbelow(True)
        ax.set(xlim=(14.25, 16.05), ylim=(-.12, 3.62), yticks=(0, 1, 2, 3))
        ax.grid(axis="y", lw=.8, color=grid)
        ax.axvline(15.05, color=sub, ls=(0, (4, 5)), lw=1.1, alpha=.7)
    top.tick_params(labelbottom=False)
    for ax, label in [(top, "베어링 중심과 스크류 중심 사이 거리 (mm)"),
                      (bot, "파지점과 목표 축 사이 거리 (mm)")]:
        ax.text(0, 1.13, label, transform=ax.transAxes, color=ink, weight="bold", fontsize=14)
    top.text(1, 1.13, "RecurDyn 저장 좌표", transform=top.transAxes, ha="right", color=sub)
    top.plot(time, rows[:, 10], ".-", color=blue, lw=2.1, ms=5)
    for block in (rows[time <= 15.05], rows[time > 15.05]):
        peak = block[np.argmax(block[:, 10])]
        top.scatter(peak[0], peak[10], color=orange, s=54, zorder=4)
        top.annotate(f"{peak[10]:.3f} mm", peak[[0, 10]], xytext=(24, 10),
                     textcoords="offset points", color=orange, va="center", weight="bold",
                     bbox=dict(fc=bg, ec="none", pad=1.5))
    bot.plot(time, rows[:, 11], color=blue, lw=2.2, label="원래 경로")
    bot.plot(time, rows[:, 12], color=teal, lw=2.5, label="중간점 보정안")
    bot.legend(loc="lower right", bbox_to_anchor=(1, 1.04), ncol=2, frameon=False,
               labelcolor=ink, borderaxespad=0, handlelength=1.8)
    bot.set_xticks([14.25, 14.45, 14.65, 14.85, 15.05, 15.25, 15.45, 15.65, 15.85, 16.05])
    bot.set_xlabel("해석 시간 (s)", color=sub, labelpad=10)
    save(fig, "descent", dark)


if __name__ == "__main__":
    data = calculate()[0]
    for mode in (False, True):
        draw(data, mode)
