"""Plot the archived simulation samples of J2 torque around the lift command."""
from cycle_torque import analyze
from plot_style import plt, save, theme


def draw(dark):
    _, data, peak, rms = next(row for row in analyze() if row[0] == "J2_Shoulder")
    start = 1.95  # screw_hold ends in data/joint_table.csv
    if not data[peak-1][0] < start < data[peak][0]:
        raise ValueError("Check lift timing against the saved trajectory")
    bg, ink, sub, grid, blue, orange, teal = theme(dark)
    fig = plt.figure(figsize=(11.5, 4.55), facecolor=bg)
    fig.text(.04, .875, "어깨 관절 J2  ·  스크류를 들기 전후", fontsize=19, weight="bold", color=ink)
    fig.text(.96, .88, "출력축 토크 (N·m)", fontsize=13, color=sub, ha="right")
    ax = fig.add_axes([.085, .193, .865, .605], facecolor=bg)
    ax.set(xlim=(1.5, 2.40), ylim=(24, 62), yticks=[30, 40, 50, 60])
    ax.set_xticks([1.5, 1.65, 1.8, start, 2.1, 2.25, 2.4])
    ax.tick_params(length=0, colors=sub, pad=8)
    ax.set_xlabel("해석 시간 (s)", color=sub, labelpad=7)
    ax.spines[:].set_visible(False)
    ax.grid(axis="y", color=grid)
    ax.axvline(start, color=sub, lw=1.1, ls="--")
    ax.text(start+.018, 33.2, "1.950 s  상승 시작", color=sub, fontsize=12)
    ax.axhline(rms, color=teal, ls=(0, (6, 4)), lw=1.7)
    ax.text(2.385, rms+1.4, f"18.5초 전체 RMS  {rms:.3f}", ha="right", color=teal,
            fontsize=12, weight="bold", bbox=dict(facecolor=bg, edgecolor="none", pad=1.5))
    ax.plot(*zip(*data), color=blue, lw=2.3, marker="o", ms=3.6)
    for index, x, y, c in [(peak-1, 1.775, 53.7, blue), (peak, 2.122, 57.6, orange)]:
        point = data[index]
        ax.scatter(*point, color=c, edgecolor=bg, s=85, zorder=4)
        ax.annotate(f"{point[0]:.3f} s  ·  {point[1]:.3f}", point, xytext=(x,y),
                    color=c, ha="center", weight="bold", fontsize=13,
                    arrowprops=dict(arrowstyle="-", color=c, lw=1.2, shrinkB=6))
    save(fig, "shoulder-lift", dark)


if __name__ == "__main__":
    for mode in (False, True):
        draw(mode)
